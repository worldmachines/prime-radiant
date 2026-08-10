"""Integration test for the Gemma 4 chat loop, single turn, no tool calls.

Skipped when CF credentials are unset.
"""

from __future__ import annotations

import os

import pytest

from prime_radiant.cf_workers import chat_with_tools


# ``live`` exempts this file from the suite-wide no-network guard in
# tests/conftest.py — it is one of the two tests that is *supposed* to go out.
pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        not (
            os.environ.get("CLOUDFLARE_ACCOUNT_ID")
            and (os.environ.get("CF_AI_TOKEN") or os.environ.get("CLOUDFLARE_API_TOKEN"))
        ),
        reason="CF credentials not configured",
    ),
]


def test_one_turn_no_tools() -> None:
    messages = [
        {"role": "system", "content": "Reply with the single word 'ok'."},
        {"role": "user", "content": "Are you online?"},
    ]
    captured: list[dict] = []

    def on_call(call: dict) -> dict:
        captured.append(call)
        return {"result": "noop"}

    out = chat_with_tools(
        messages=messages,
        tool_schemas=[],
        max_turns=2,
        on_tool_call=on_call,
    )
    assert out["turn_count"] >= 1
    assert isinstance(out["final_message"], str)
    # No tool schemas were passed, so the loop must not have fired any callbacks.
    assert captured == []
    assert out["tool_call_log"] == []
