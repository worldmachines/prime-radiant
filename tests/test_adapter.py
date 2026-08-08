"""Unit tests for the reasoning adapter seam (``prime_radiant.reasoning``).

No network: :class:`CFWorkersAdapter` is exercised with a monkeypatched
``chat_with_tools``, everything else runs on :class:`FakeAdapter`.
"""

from __future__ import annotations

import json

import pytest

from prime_radiant.reasoning.adapter import (
    AdapterError,
    AssistantTurn,
    CFWorkersAdapter,
    FakeAdapter,
    ReasoningAdapter,
    ToolCall,
    build_adapter,
    final_turn,
    tool_turn,
)


# --- wire types ------------------------------------------------------------- #


def test_tool_call_renders_openai_envelope() -> None:
    call = ToolCall(name="cards_active_at", arguments={"year": 1600}, id="c1")
    wire = call.to_wire()
    assert wire["type"] == "function"
    assert wire["id"] == "c1"
    assert wire["function"]["name"] == "cards_active_at"
    # arguments travel as a JSON *string*, per the OpenAI wire contract.
    assert json.loads(wire["function"]["arguments"]) == {"year": 1600}


def test_turn_with_no_tool_calls_is_final() -> None:
    assert final_turn("done").is_final is True
    assert tool_turn("cards_active_at", {"year": 1600}).is_final is False


def test_turn_to_message_is_assistant_shaped() -> None:
    turn = AssistantTurn(
        content="thinking out loud",
        tool_calls=(ToolCall(name="cite_machine", arguments={"id": "machine:x"}, id="c9"),),
    )
    message = turn.to_message()
    assert message["role"] == "assistant"
    assert message["content"] == "thinking out loud"
    assert len(message["tool_calls"]) == 1
    # The provider's thinking chain must never be carried forward.
    assert "reasoning" not in message


def test_final_turn_message_has_no_tool_calls_key() -> None:
    assert "tool_calls" not in final_turn("answer").to_message()


# --- FakeAdapter ------------------------------------------------------------ #


def test_fake_adapter_replays_script_in_order() -> None:
    adapter = FakeAdapter([tool_turn("cards_active_at", {"year": 1600}), final_turn("ok")])
    first = adapter.complete([{"role": "user", "content": "q"}])
    second = adapter.complete([{"role": "user", "content": "q"}])
    assert first.tool_calls[0].name == "cards_active_at"
    assert second.is_final and second.content == "ok"
    assert adapter.remaining == 0


def test_fake_adapter_records_what_it_was_asked() -> None:
    adapter = FakeAdapter([final_turn("ok")])
    adapter.complete(
        [{"role": "system", "content": "sys"}, {"role": "user", "content": "q"}],
        [{"type": "function", "function": {"name": "cards_active_at"}}],
    )
    received = adapter.received[0]
    assert [m["role"] for m in received["messages"]] == ["system", "user"]
    assert received["tools"][0]["function"]["name"] == "cards_active_at"


def test_fake_adapter_deep_copies_messages() -> None:
    adapter = FakeAdapter([final_turn("ok")])
    messages = [{"role": "user", "content": "q"}]
    adapter.complete(messages)
    messages[0]["content"] = "mutated"
    assert adapter.received[0]["messages"][0]["content"] == "q"


def test_fake_adapter_supports_callable_script_entries() -> None:
    adapter = FakeAdapter([lambda messages: final_turn(f"saw {len(messages)} messages")])
    turn = adapter.complete([{"role": "user", "content": "a"}, {"role": "user", "content": "b"}])
    assert turn.content == "saw 2 messages"


def test_fake_adapter_raises_when_script_exhausted() -> None:
    adapter = FakeAdapter([final_turn("ok")])
    adapter.complete([])
    with pytest.raises(AdapterError, match="exhausted"):
        adapter.complete([])


def test_fake_adapter_rejects_bad_script_entry() -> None:
    adapter = FakeAdapter([lambda _messages: "not a turn"])
    with pytest.raises(AdapterError, match="expected an AssistantTurn"):
        adapter.complete([])


# --- registry --------------------------------------------------------------- #


def test_build_adapter_defaults_to_cf_workers() -> None:
    adapter = build_adapter()
    assert isinstance(adapter, CFWorkersAdapter)
    assert adapter.provider == "cf_workers"
    assert adapter.model.startswith("@cf/")


def test_build_adapter_honours_model_override() -> None:
    adapter = build_adapter("cf_workers", model="@cf/some/other-model")
    assert adapter.model == "@cf/some/other-model"


def test_build_adapter_can_build_the_fake() -> None:
    adapter = build_adapter("fake", turns=[final_turn("ok")])
    assert isinstance(adapter, FakeAdapter)
    assert adapter.complete([]).content == "ok"


def test_build_adapter_rejects_unknown_provider() -> None:
    with pytest.raises(AdapterError, match="unknown reasoning provider"):
        build_adapter("gpt-9000")


def test_both_adapters_satisfy_the_protocol() -> None:
    assert isinstance(FakeAdapter([]), ReasoningAdapter)
    assert isinstance(CFWorkersAdapter(), ReasoningAdapter)


# --- CFWorkersAdapter (no network) ------------------------------------------ #


def test_cf_adapter_parses_a_single_turn(monkeypatch) -> None:
    captured: dict = {}

    def fake_chat_with_tools(**kwargs):
        captured.update(kwargs)
        return {
            "final_message": None,
            "tool_call_log": [
                {
                    "turn": 1,
                    "call": {"id": "c1", "name": "query_neighbors", "arguments": {"card_id": "machine:x"}},
                    "response": {},
                }
            ],
            "turn_count": 1,
        }

    monkeypatch.setattr(
        "prime_radiant.reasoning.adapter.chat_with_tools", fake_chat_with_tools
    )
    turn = CFWorkersAdapter(model="@cf/test/model").complete(
        [{"role": "user", "content": "q"}], [{"type": "function"}]
    )

    assert turn.is_final is False
    assert turn.tool_calls[0].name == "query_neighbors"
    assert turn.tool_calls[0].arguments == {"card_id": "machine:x"}
    # The adapter is single-turn by contract: the loop lives in the trunk.
    assert captured["max_turns"] == 1
    assert captured["model"] == "@cf/test/model"


def test_cf_adapter_returns_final_content(monkeypatch) -> None:
    monkeypatch.setattr(
        "prime_radiant.reasoning.adapter.chat_with_tools",
        lambda **_kwargs: {"final_message": "the answer", "tool_call_log": [], "turn_count": 1},
    )
    turn = CFWorkersAdapter().complete([{"role": "user", "content": "q"}])
    assert turn.is_final and turn.content == "the answer"


# --------------------------------------------------------------------------- #
# get_completer — the single-shot seam (WS1 miner et al.)                     #
# --------------------------------------------------------------------------- #


def test_get_completer_runs_prompt_through_configured_adapter() -> None:
    from prime_radiant.reasoning.adapter import final_turn, get_completer

    complete = get_completer(
        {"provider": "fake", "turns": [final_turn("  mined tensions  ")]}
    )
    assert complete("propose tensions for A x B") == "mined tensions"


def test_get_completer_ignores_unknown_cfg_keys() -> None:
    # build_miner passes its whole `miner` config block (enabled, max_pairs…);
    # get_completer must tolerate the extra keys.
    from prime_radiant.reasoning.adapter import final_turn, get_completer

    complete = get_completer(
        {
            "provider": "fake",
            "turns": [final_turn("ok")],
            "enabled": True,
            "max_pairs": 200,
        }
    )
    assert complete("p") == "ok"


def test_build_miner_wires_through_get_completer() -> None:
    from prime_radiant.ledger.tensions import build_miner
    from prime_radiant.reasoning.adapter import final_turn

    miner = build_miner(
        {
            "miner": {
                "enabled": True,
                "provider": "fake",
                "turns": [final_turn("[]")],
            }
        }
    )
    assert miner is not None
    assert miner.propose({"id": "a", "name": "A"}, {"id": "b", "name": "B"}) == []
