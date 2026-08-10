"""Cloudflare Workers AI client.

Two entry points:

- :func:`embed_batch` — calls ``@cf/google/embeddinggemma-300m`` for 768d
  text embeddings (§10 of ``docs/CARD_TO_KG.md``).
- :func:`chat_with_tools` — runs the Gemma 4 multi-turn tool-call loop
  against ``@cf/google/gemma-4-26b-a4b-it``.

Wire contract (verified 2026-05-27 against the live endpoint):

CF Workers AI exposes Gemma 4 via vLLM's OpenAI Chat Completions API. Tool
schemas must use the OpenAI envelope::

    {"type": "function", "function": {"name", "description", "parameters"}}

Tool calls come back **structured**, never inline. The thinking chain
(``message.reasoning``) is a separate field — there are no
``<|tool_call|>`` or ``<|channel|>`` markers embedded in ``content``.

Response shape::

    result.choices[0].message = {
        "role": "assistant",
        "content": str | None,         # null when only tool_calls
        "tool_calls": [
            {"id": str, "type": "function",
             "function": {"name": str, "arguments": str /* JSON */}},
            ...
        ] | None,
        "reasoning": str | None,       # Gemma 4 thinking chain
    }

The ``reasoning`` field is stripped from history between turns (Google
recommends this; it would inflate KV cache without benefit).

Auth: ``CLOUDFLARE_ACCOUNT_ID`` and ``CF_AI_TOKEN`` are loaded from
``.env`` via python-dotenv. (``CLOUDFLARE_API_TOKEN`` is accepted as a
legacy alias.)
"""

from __future__ import annotations

import json
import os
from typing import Any, Callable

import requests
from dotenv import load_dotenv
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

load_dotenv()

CF_API_BASE = "https://api.cloudflare.com/client/v4/accounts"
DEFAULT_EMBEDDING_MODEL = "@cf/google/embeddinggemma-300m"
DEFAULT_REASONING_MODEL = "@cf/google/gemma-4-26b-a4b-it"
EXPECTED_EMBED_DIM = 768

#: Seconds to wait for the *first byte* of a reasoning response.
#:
#: 60s was the original figure and it sits inside real turn latency: a
#: ``causal_chain`` prophecy turn measured 93s and a story cell timed out at
#: 98s (WS5, 2026-08-09). A read timeout below the p99 of a normal turn does
#: not protect anything — it converts slow-but-fine runs into retries, and
#: tenacity then spends the budget five times over. 180s is above every turn
#: observed so far with headroom; override with ``reasoning.read_timeout_s``.
DEFAULT_READ_TIMEOUT = 180.0

#: Seconds to wait for the TCP connect. Separate from the read timeout because
#: they fail for different reasons: a connect that hangs is a network problem,
#: a read that hangs is a model still thinking.
DEFAULT_CONNECT_TIMEOUT = 10.0


def _timeout(read: float | None = None) -> tuple[float, float]:
    """``(connect, read)`` as ``requests`` wants it."""
    return (DEFAULT_CONNECT_TIMEOUT, float(read if read else DEFAULT_READ_TIMEOUT))


class CFAPIError(RuntimeError):
    """Raised on non-recoverable CF responses (4xx other than 429)."""


class CFRetryableError(RuntimeError):
    """Raised on retryable CF responses (429, 5xx, transient network)."""


def _creds() -> tuple[str, str]:
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    token = os.environ.get("CF_AI_TOKEN") or os.environ.get("CLOUDFLARE_API_TOKEN")
    if not account_id or not token:
        raise CFAPIError(
            "CLOUDFLARE_ACCOUNT_ID and CF_AI_TOKEN must be set in env"
        )
    return account_id, token


def _post(model: str, payload: dict, timeout: float | tuple[float, float] = 60.0) -> dict:
    account_id, token = _creds()
    url = f"{CF_API_BASE}/{account_id}/ai/run/{model}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    if resp.status_code == 429 or 500 <= resp.status_code < 600:
        raise CFRetryableError(f"CF {resp.status_code}: {resp.text[:300]}")
    if resp.status_code >= 400:
        raise CFAPIError(f"CF {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    if not data.get("success", False):
        errors = data.get("errors") or []
        raise CFAPIError(f"CF response not success: {errors}")
    return data


@retry(
    retry=retry_if_exception_type(CFRetryableError),
    stop=stop_after_attempt(5),
    wait=wait_exponential_jitter(initial=1.0, max=30.0, jitter=2.0),
    reraise=True,
)
def _post_with_retry(
    model: str, payload: dict, timeout: float | tuple[float, float] = 60.0
) -> dict:
    return _post(model, payload, timeout=timeout)


def embed_batch(
    texts: list[str],
    model: str = DEFAULT_EMBEDDING_MODEL,
    batch_size: int = 16,
) -> list[list[float]]:
    """Embed ``texts`` in batches via CF Workers AI.

    Returns a parallel list of 768-dim float vectors. Asserts dimensionality
    on every response so a model swap surfaces as a hard failure rather
    than silent vector-space drift.
    """
    if not texts:
        return []
    out: list[list[float]] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        data = _post_with_retry(model, {"text": batch})
        result = data.get("result") or {}
        vectors = result.get("data") or result.get("embeddings")
        if vectors is None:
            raise CFAPIError(f"unexpected CF embedding response shape: {data}")
        if len(vectors) != len(batch):
            raise CFAPIError(
                f"CF returned {len(vectors)} vectors for {len(batch)} inputs"
            )
        for v in vectors:
            if len(v) != EXPECTED_EMBED_DIM:
                raise CFAPIError(
                    f"expected {EXPECTED_EMBED_DIM}-dim vector, got {len(v)}"
                )
            out.append([float(x) for x in v])
    return out


def strip_reasoning(message: dict) -> dict:
    """Drop the ``reasoning`` field from an assistant message.

    Used between turns of the agentic loop: Gemma 4's reasoning chain is
    internal state, not history. Passing it back to the model on the next
    turn would inflate KV cache without benefit (Google's prompt-formatting
    doc recommends stripping it).
    """
    if not isinstance(message, dict):
        return message
    return {k: v for k, v in message.items() if k != "reasoning"}


def _parse_chat_response(result: dict) -> tuple[str | None, list[dict], str | None]:
    """Extract ``(content, tool_calls, reasoning)`` from a CF chat completion.

    See module docstring for the verified wire contract. ``tool_calls`` is
    a normalized list of ``{"id", "name", "arguments"}`` dicts with
    ``arguments`` already JSON-decoded from the raw string form CF returns.
    """
    choices = result.get("choices") or []
    if not choices:
        return None, [], None
    msg = choices[0].get("message") or {}
    content = msg.get("content")
    reasoning = msg.get("reasoning")
    raw_calls = msg.get("tool_calls") or []
    calls: list[dict] = []
    for c in raw_calls:
        fn = c.get("function") or {}
        name = fn.get("name")
        if not name:
            continue
        args_raw = fn.get("arguments") or "{}"
        if isinstance(args_raw, str):
            try:
                args = json.loads(args_raw)
            except json.JSONDecodeError:
                args = {}
        else:
            args = args_raw or {}
        calls.append({"id": c.get("id"), "name": name, "arguments": args})
    return content, calls, reasoning


def chat_with_tools(
    messages: list[dict],
    tool_schemas: list[dict],
    model: str = DEFAULT_REASONING_MODEL,
    max_turns: int = 10,
    on_tool_call: Callable[[dict], dict] | None = None,
    tool_choice: str = "auto",
    max_tokens: int = 2048,
    read_timeout: float | None = None,
) -> dict:
    """Run the multi-turn Gemma 4 tool-call loop.

    ``read_timeout`` is seconds to wait for the model's first byte; ``None``
    uses :data:`DEFAULT_READ_TIMEOUT`. It is a parameter rather than a constant
    because turn latency scales with the packed context, and the trunk resolves
    it from ``reasoning.read_timeout_s``.

    Each turn POSTs the running ``messages`` and ``tool_schemas`` (OpenAI
    envelope) to CF. Tool calls in the response are dispatched via
    ``on_tool_call``; each response is appended as a ``role="tool"``
    message keyed by ``tool_call_id`` (OpenAI convention) and the loop
    continues. Termination: ``max_turns`` reached or a turn with no tool
    calls (``finish_reason != "tool_calls"``).

    Returns::

        {
            "final_message": str | None,  # last assistant content (no reasoning)
            "tool_call_log": list,        # each: {"turn", "call", "response"}
            "turn_count": int,
        }
    """
    if on_tool_call is None:
        raise ValueError("on_tool_call callback is required")

    running: list[dict] = list(messages)
    log: list[dict] = []
    final_text: str | None = None
    turn = 0
    for turn in range(1, max_turns + 1):
        payload: dict[str, Any] = {
            "messages": running,
            "max_tokens": max_tokens,
        }
        # CF Workers AI rejects an empty `tools` array — omit the field
        # entirely when there are no tools, but pass it (with tool_choice)
        # when there are.
        if tool_schemas:
            payload["tools"] = tool_schemas
            payload["tool_choice"] = tool_choice
        data = _post_with_retry(model, payload, timeout=_timeout(read_timeout))
        result = data.get("result") or {}
        content, calls, _reasoning = _parse_chat_response(result)
        final_text = content

        # Append the assistant turn WITHOUT the reasoning field — KV cache hygiene.
        assistant_msg: dict[str, Any] = {"role": "assistant", "content": content}
        if calls:
            assistant_msg["tool_calls"] = [
                {
                    "id": c["id"],
                    "type": "function",
                    "function": {
                        "name": c["name"],
                        "arguments": json.dumps(c["arguments"]),
                    },
                }
                for c in calls
            ]
        running.append(assistant_msg)

        if not calls:
            break

        for call in calls:
            response = on_tool_call(call)
            log.append({"turn": turn, "call": call, "response": response})
            running.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(response),
                }
            )

    return {
        "final_message": final_text,
        "tool_call_log": log,
        "turn_count": turn,
    }
