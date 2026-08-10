"""The reasoning adapter seam — one turn of an OpenAI Chat Completions loop.

Plan §2 invariant 4 (`docs/PLAN_TRUNK_AND_HEADS.md`): *the reasoning loop
speaks the OpenAI Chat Completions wire format through an adapter; Gemma is
the current default (decision C), and swapping models must never require
touching trunk or head logic.*

The contract is deliberately **single-turn**: messages in, one assistant
message out (content and/or ``tool_calls``). The multi-turn loop, tool
dispatch and citation bookkeeping all live in
:mod:`prime_radiant.trunk.api`, so a new provider only has to answer "given
this conversation and these tool schemas, what does the model say next?".

Two implementations ship here:

- :class:`CFWorkersAdapter` — wraps
  :func:`prime_radiant.cf_workers.chat_with_tools` (Gemma 4 via Cloudflare
  Workers AI). It drives that helper with ``max_turns=1`` so the helper does
  exactly one POST and hands back the parsed assistant turn; the trunk keeps
  ownership of dispatch (the no-op callback below is never allowed to touch
  the KG).
- :class:`FakeAdapter` — replays a scripted list of turns. Every test in this
  repo uses it; there are no live network calls in the suite.

Provider + model are configured in ``conf/base/parameters.yml`` under the
``reasoning:`` key and resolved by :mod:`prime_radiant.trunk.config`; this
module only knows how to *build* an adapter from an already-resolved name
(:func:`build_adapter`).
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Protocol, Sequence, runtime_checkable

from ..cf_workers import (
    DEFAULT_READ_TIMEOUT,
    DEFAULT_REASONING_MODEL,
    chat_with_tools,
)

# Gemma 4 emits a reasoning channel before content and hits
# finish_reason=length with truncated (or empty) content at 2048 on real
# corpus questions — observed live 2026-08-08 on the first CLI smoke.
DEFAULT_MAX_TOKENS = 6144


class AdapterError(RuntimeError):
    """Raised when an adapter cannot produce a turn (config or script error)."""


# --------------------------------------------------------------------------- #
# Wire types                                                                   #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class ToolCall:
    """One function call requested by the model.

    ``arguments`` is already JSON-decoded — the trunk hands it straight to
    :func:`prime_radiant.tools.dispatcher.dispatch`, which validates it
    against the tool's JSON Schema.
    """

    name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    id: str | None = None

    def to_wire(self) -> dict[str, Any]:
        """Render as an OpenAI ``assistant.tool_calls[]`` entry."""
        return {
            "id": self.id,
            "type": "function",
            "function": {
                "name": self.name,
                "arguments": json.dumps(self.arguments, ensure_ascii=False),
            },
        }


@dataclass(frozen=True)
class AssistantTurn:
    """One assistant message: prose, tool calls, or both.

    A turn with no tool calls terminates the loop — that is the head's final
    answer.
    """

    content: str | None = None
    tool_calls: tuple[ToolCall, ...] = ()

    @property
    def is_final(self) -> bool:
        return not self.tool_calls

    def to_message(self) -> dict[str, Any]:
        """Render as an OpenAI ``messages[]`` entry for the next turn.

        The provider's own thinking chain (Gemma's ``reasoning`` field) is
        never carried forward — ``cf_workers`` strips it, and adapters must
        not reintroduce it.
        """
        message: dict[str, Any] = {"role": "assistant", "content": self.content}
        if self.tool_calls:
            message["tool_calls"] = [c.to_wire() for c in self.tool_calls]
        return message


def tool_turn(name: str, arguments: dict[str, Any] | None = None, call_id: str | None = None) -> AssistantTurn:
    """Convenience constructor for a single-tool-call turn (tests, dry runs)."""
    return AssistantTurn(
        content=None,
        tool_calls=(ToolCall(name=name, arguments=arguments or {}, id=call_id or f"call-{name}"),),
    )


def final_turn(text: str) -> AssistantTurn:
    """Convenience constructor for a terminating prose turn."""
    return AssistantTurn(content=text, tool_calls=())


# --------------------------------------------------------------------------- #
# Protocol                                                                     #
# --------------------------------------------------------------------------- #


@runtime_checkable
class ReasoningAdapter(Protocol):
    """What the trunk needs from a reasoning model.

    Attributes
    ----------
    provider:
        Registry name (``cf_workers``, ``fake``, …) — recorded in traces so a
        run can be attributed to the model that produced it.
    model:
        Provider-specific model identifier.
    """

    provider: str
    model: str

    def complete(
        self,
        messages: Sequence[dict[str, Any]],
        tools: Sequence[dict[str, Any]] | None = None,
        *,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        tool_choice: str = "auto",
    ) -> AssistantTurn:
        """Return the model's next assistant turn for ``messages``."""
        ...


# --------------------------------------------------------------------------- #
# Implementations                                                              #
# --------------------------------------------------------------------------- #


def _noop_tool_callback(_call: dict[str, Any]) -> dict[str, Any]:
    """Placeholder callback for the single-turn CF call.

    ``chat_with_tools`` requires an ``on_tool_call``; with ``max_turns=1``
    the responses it produces are appended to a conversation copy that is
    immediately discarded. Returning an empty envelope keeps the adapter
    side-effect free — real dispatch happens in the trunk loop.
    """
    return {}


class CFWorkersAdapter:
    """Gemma 4 via Cloudflare Workers AI (decision C — the current default).

    Requires ``CLOUDFLARE_ACCOUNT_ID`` + ``CF_AI_TOKEN`` in the environment;
    :mod:`prime_radiant.cf_workers` raises ``CFAPIError`` when they are absent.

    ``read_timeout`` is how long one turn may take before the HTTP client gives
    up. It is a constructor argument rather than a constant because it is a
    property of the *deployment*, not of the adapter: a turn's latency scales
    with the packed context, and the trunk resolves the value from
    ``reasoning.read_timeout_s``.
    """

    provider = "cf_workers"

    def __init__(
        self,
        model: str | None = None,
        *,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        read_timeout: float = DEFAULT_READ_TIMEOUT,
    ) -> None:
        self.model = model or DEFAULT_REASONING_MODEL
        self.max_tokens = max_tokens
        self.read_timeout = float(read_timeout or DEFAULT_READ_TIMEOUT)

    def complete(
        self,
        messages: Sequence[dict[str, Any]],
        tools: Sequence[dict[str, Any]] | None = None,
        *,
        max_tokens: int | None = None,
        tool_choice: str = "auto",
    ) -> AssistantTurn:
        result = chat_with_tools(
            messages=list(messages),
            tool_schemas=list(tools or []),
            model=self.model,
            max_turns=1,
            on_tool_call=_noop_tool_callback,
            tool_choice=tool_choice,
            max_tokens=max_tokens or self.max_tokens,
            read_timeout=self.read_timeout,
        )
        # With max_turns=1 the log holds exactly the calls of the single turn,
        # in the order the model emitted them.
        calls = tuple(
            ToolCall(
                name=entry["call"]["name"],
                arguments=entry["call"].get("arguments") or {},
                id=entry["call"].get("id"),
            )
            for entry in result.get("tool_call_log") or []
        )
        return AssistantTurn(content=result.get("final_message"), tool_calls=calls)


class FakeAdapter:
    """Deterministic adapter that replays a scripted turn sequence.

    A script entry is either an :class:`AssistantTurn` or a callable taking
    the running message list and returning one — the callable form lets a
    scripted run react to what the tools actually returned (used by the CLI's
    ``--dry-run`` wiring check).

    Every call records the conversation it was handed (in ``received``) so
    tests can assert on prompt assembly — that the system prompt carried the
    corpus digest, that tool responses were fed back, and so on.
    """

    provider = "fake"

    def __init__(
        self,
        turns: Iterable[AssistantTurn | Any] | None = None,
        *,
        model: str = "fake-deterministic",
    ) -> None:
        self.model = model
        self._script: list[Any] = list(turns or [])
        self.received: list[dict[str, Any]] = []

    @property
    def remaining(self) -> int:
        return len(self._script)

    def complete(
        self,
        messages: Sequence[dict[str, Any]],
        tools: Sequence[dict[str, Any]] | None = None,
        *,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        tool_choice: str = "auto",
    ) -> AssistantTurn:
        self.received.append(
            {
                "messages": copy.deepcopy(list(messages)),
                "tools": [t for t in (tools or [])],
                "max_tokens": max_tokens,
                "tool_choice": tool_choice,
            }
        )
        if not self._script:
            raise AdapterError(
                "FakeAdapter script exhausted — the loop asked for more turns "
                f"than were scripted ({len(self.received)} requested)"
            )
        entry = self._script.pop(0)
        turn = entry(list(messages)) if callable(entry) else entry
        if not isinstance(turn, AssistantTurn):
            raise AdapterError(
                f"FakeAdapter script entry produced {type(turn).__name__}, "
                "expected an AssistantTurn"
            )
        return turn


# --------------------------------------------------------------------------- #
# Registry                                                                     #
# --------------------------------------------------------------------------- #

_FACTORIES: dict[str, Any] = {
    "cf_workers": CFWorkersAdapter,
    "cloudflare": CFWorkersAdapter,  # alias — parameters.yml already says "cloudflare" elsewhere
    "fake": FakeAdapter,
}


def build_adapter(
    provider: str = "cf_workers",
    model: str | None = None,
    **kwargs: Any,
) -> ReasoningAdapter:
    """Instantiate the adapter named ``provider``.

    Raises :class:`AdapterError` naming the registered providers when
    ``provider`` is unknown — a config typo should fail loudly rather than
    silently fall back to a default model.
    """
    factory = _FACTORIES.get(provider)
    if factory is None:
        raise AdapterError(
            f"unknown reasoning provider {provider!r}; registered: "
            f"{sorted(set(_FACTORIES))}"
        )
    if factory is FakeAdapter:
        # The fake takes a script, not a model name; callers that want a
        # scripted run construct it directly. Provider-specific knobs
        # (``read_timeout``) are dropped rather than raising, so the same
        # config block builds either provider.
        return FakeAdapter(kwargs.pop("turns", None), model=model or "fake-deterministic")
    kwargs.pop("turns", None)
    return factory(model=model, **kwargs)


# Single-shot prose completions get a higher ceiling than the loop default:
# Gemma 4 spends completion budget in its reasoning channel first, and at 2048
# it regularly hits finish_reason=length with EMPTY content on long prompts
# (observed live 2026-08-08 on full-card augmentation prompts).
COMPLETER_MAX_TOKENS = 6144


def get_completer(cfg: dict[str, Any] | None = None) -> Callable[[str], str]:
    """A plain ``complete(prompt) -> str`` callable over the configured adapter.

    The seam single-shot consumers use — notably the WS1 tension miner
    (:func:`prime_radiant.ledger.tensions.build_miner`) — so they can run a
    prompt without knowing about providers, messages, or tool plumbing.

    ``cfg`` keys honoured: ``provider`` (default ``cf_workers``), ``model``,
    ``max_tokens`` (default :data:`COMPLETER_MAX_TOKENS`), ``read_timeout_s``,
    ``turns`` (fake provider only). Unknown keys are ignored so a caller may
    pass its whole config block (e.g. the ledger's ``miner`` section).
    """
    cfg = cfg or {}
    adapter_kwargs: dict[str, Any] = {}
    if "turns" in cfg:
        adapter_kwargs["turns"] = cfg["turns"]
    if cfg.get("read_timeout_s"):
        adapter_kwargs["read_timeout"] = float(cfg["read_timeout_s"])
    adapter = build_adapter(
        cfg.get("provider", "cf_workers"), model=cfg.get("model"), **adapter_kwargs
    )
    max_tokens = cfg.get("max_tokens", COMPLETER_MAX_TOKENS)

    def complete(prompt: str) -> str:
        turn = adapter.complete(
            [{"role": "user", "content": prompt}], max_tokens=max_tokens
        )
        return (turn.content or "").strip()

    return complete


__all__ = [
    "AdapterError",
    "AssistantTurn",
    "CFWorkersAdapter",
    "COMPLETER_MAX_TOKENS",
    "DEFAULT_MAX_TOKENS",
    "DEFAULT_READ_TIMEOUT",
    "FakeAdapter",
    "ReasoningAdapter",
    "ToolCall",
    "build_adapter",
    "final_turn",
    "get_completer",
    "tool_turn",
]
