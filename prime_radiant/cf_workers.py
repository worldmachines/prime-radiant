"""Cloudflare Workers AI client.

Two entry points:

- :func:`embed_batch` — calls ``@cf/google/embeddinggemma-300m`` for 768d
  text embeddings (§10 of ``docs/CARD_TO_KG.md``).
- :func:`chat_with_tools` — runs the Gemma 4 multi-turn tool-call loop
  against ``@cf/google/gemma-4-26b-a4b-it``.

CF Workers AI wraps the Gemma 4 native tool-call protocol. The exact
wrapper is the open item in ``docs/CARD_TO_KG.md`` §17. This module
parses two response shapes defensively:

1.  CF "structured" output — ``result.tool_calls = [{name, arguments}, ...]``.
    This is what CF returns when the model is hosted with their function-call
    middleware on top.
2.  Gemma 4 native — tool calls embedded inline inside ``result.response``
    as ``<|tool_call|>{"name": "...", "arguments": {...}}<|tool_call|>``
    blocks plus channel separators ``<|channel|>thought...<|channel|>final``.

If a single response carries both, the structured list wins; the inline
fragments are stripped from the assistant message before it's appended to
the running ``messages`` history.

History pruning: :func:`strip_thinking_channel` removes the
``<|channel|>thought...`` segments from each assistant message *before*
it goes back to CF on the next turn, so the KV cache only retains the
visible-channel content and the tool-call envelope.

Auth: ``CLOUDFLARE_ACCOUNT_ID`` and ``CLOUDFLARE_API_TOKEN`` are loaded
from ``.env`` via python-dotenv.
"""

from __future__ import annotations

import json
import os
import re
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

_TOOL_CALL_RE = re.compile(
    r"<\|tool_call\|>\s*(\{.*?\})\s*<\|tool_call\|>",
    re.DOTALL,
)
_THINKING_CHANNEL_RE = re.compile(
    r"<\|channel\|>\s*(?:analysis|thought|thinking)\b.*?(?=<\|channel\|>|$)",
    re.DOTALL | re.IGNORECASE,
)


class CFAPIError(RuntimeError):
    """Raised on non-recoverable CF responses (4xx other than 429)."""


class CFRetryableError(RuntimeError):
    """Raised on retryable CF responses (429, 5xx, transient network)."""


def _creds() -> tuple[str, str]:
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    token = os.environ.get("CLOUDFLARE_API_TOKEN")
    if not account_id or not token:
        raise CFAPIError(
            "CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN must be set in env"
        )
    return account_id, token


def _post(model: str, payload: dict, timeout: float = 60.0) -> dict:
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
def _post_with_retry(model: str, payload: dict, timeout: float = 60.0) -> dict:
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


def strip_thinking_channel(message: str) -> str:
    """Strip Gemma 4 ``<|channel|>thought...`` blocks from ``message``.

    The model's visible-channel content is preserved. Tool-call envelopes
    are preserved. Used between turns to keep KV cache from inflating with
    accumulated chain-of-thought.
    """
    if not message:
        return message
    cleaned = _THINKING_CHANNEL_RE.sub("", message)
    cleaned = re.sub(r"<\|channel\|>\s*(?:final|response)\s*", "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def _parse_tool_calls(result: dict) -> tuple[str, list[dict]]:
    """Extract (visible_text, tool_calls) from a CF chat result.

    Handles both CF structured output (``result.tool_calls``) and Gemma 4
    inline ``<|tool_call|>`` blocks. Inline calls are stripped from the
    visible text in the returned tuple.
    """
    text = (result.get("response") or "").strip()
    structured = result.get("tool_calls") or []
    calls: list[dict] = []
    for c in structured:
        if "name" in c:
            args = c.get("arguments")
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}
            calls.append({"name": c["name"], "arguments": args or {}})

    inline_text = text
    for m in _TOOL_CALL_RE.finditer(text):
        try:
            payload = json.loads(m.group(1))
            if isinstance(payload, dict) and "name" in payload:
                calls.append(
                    {
                        "name": payload["name"],
                        "arguments": payload.get("arguments") or {},
                    }
                )
        except json.JSONDecodeError:
            continue
    inline_text = _TOOL_CALL_RE.sub("", inline_text).strip()
    return inline_text, calls


def chat_with_tools(
    messages: list[dict],
    tool_schemas: list[dict],
    model: str = DEFAULT_REASONING_MODEL,
    max_turns: int = 10,
    on_tool_call: Callable[[dict], dict] | None = None,
) -> dict:
    """Run the multi-turn Gemma 4 tool-call loop.

    Each turn POSTs the running ``messages`` and ``tool_schemas`` to CF.
    Any tool calls in the response are dispatched via ``on_tool_call``;
    the response is appended as a ``role="tool"`` message and the loop
    continues. Termination: ``max_turns`` reached, or the model emits a
    turn with no tool calls.

    Returns::

        {
            "final_message": str,   # last assistant text (no tool-call markup)
            "tool_call_log": list,  # each: {"turn": int, "call": dict, "response": dict}
            "turn_count": int,
        }
    """
    if on_tool_call is None:
        raise ValueError("on_tool_call callback is required")

    running: list[dict] = list(messages)
    log: list[dict] = []
    final_text = ""
    turn = 0
    for turn in range(1, max_turns + 1):
        payload = {"messages": running, "tools": tool_schemas}
        data = _post_with_retry(model, payload)
        result = data.get("result") or {}
        visible, calls = _parse_tool_calls(result)
        final_text = visible

        assistant_msg = {"role": "assistant", "content": visible}
        if calls:
            assistant_msg["tool_calls"] = calls
        running.append(assistant_msg)

        if not calls:
            break

        for call in calls:
            response = on_tool_call(call)
            log.append({"turn": turn, "call": call, "response": response})
            running.append(
                {
                    "role": "tool",
                    "name": call["name"],
                    "content": json.dumps(response),
                }
            )

        # KV cache hygiene — prune thinking from the assistant turn we just appended.
        assistant_msg["content"] = strip_thinking_channel(assistant_msg["content"])

    return {
        "final_message": final_text,
        "tool_call_log": log,
        "turn_count": turn,
    }
