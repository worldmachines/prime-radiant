"""End-to-end tests for ``prime_radiant.trunk.api.ask``.

Every run uses :class:`~prime_radiant.reasoning.adapter.FakeAdapter` against
the in-memory ``seeded_duckdb`` fixture — no provider is contacted. ``root``
is pinned to ``tmp_path`` so config lookup, digest artifacts and trace output
never touch the real project tree, and ``chdir`` keeps the ``cite_*`` claim
log inside the temp dir too.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk.api import HeadResult, TrunkError, ask
from prime_radiant.trunk.context import (
    ContextAssembler,
    ContextBundle,
    ContextSection,
    DigestContextAssembler,
    build_system_prompt,
)
from prime_radiant.trunk.digest import build_corpus_digest, render_jsonl
from prime_radiant.trunk.heads import get_head

_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    """Isolate cwd (cite_* claim log) and project root (config + traces)."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _cited_answer_script() -> FakeAdapter:
    """One retrieval call, one citation, then the answer — the canonical shape."""
    return FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 1500}, call_id="c1"),
            tool_turn("cite_machine", {"id": _VENICE, "year": 1500}, call_id="c2"),
            final_turn(f"Venice ({_VENICE}) dominated Mediterranean trade in 1500."),
        ]
    )


def _ask(sandbox: Path, conn, adapter, **kwargs) -> HeadResult:
    return ask("What was Venice doing in 1500?", conn=conn, adapter=adapter, root=sandbox, **kwargs)


# --- the happy path --------------------------------------------------------- #


def test_query_head_runs_end_to_end(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())

    assert result.head == "query"
    assert result.text.startswith("Venice")
    assert result.stop_reason == "final"
    assert result.turn_count == 3
    assert result.provider == "fake"


def test_result_carries_the_cited_card_ids(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())
    assert result.cited_card_ids == [_VENICE]
    assert result.cited is True


def test_trace_records_every_dispatched_call(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())

    assert [r.name for r in result.trace] == ["cards_active_at", "cite_machine"]
    assert [r.turn for r in result.trace] == [1, 2]
    # The tools really ran against the fixture DB.
    active = result.trace[0].response["result"]
    assert {c["id"] for c in active} >= {_VENICE, _CHURCH}
    assert result.trace[1].response["result"]["ack"] is True


def test_trace_jsonl_is_written(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())

    path = Path(result.trace_path)
    assert path.is_file()
    records = [json.loads(line) for line in path.read_text().splitlines()]
    kinds = [r["record"] for r in records]
    assert kinds[0] == "meta" and kinds[-1] == "final"
    assert kinds.count("tool_call") == 2
    assert records[0]["head"] == "query"
    assert records[-1]["cited_card_ids"] == [_VENICE]
    # Default location is <root>/data/08_reporting/traces/<trace_id>.jsonl.
    assert path.parent == sandbox / "data" / "08_reporting" / "traces"


def test_write_trace_can_be_disabled(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script(), write_trace=False)
    assert result.trace_path is None


def test_sidecar_separates_citations_from_queries(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())

    sidecar = result.sidecar
    assert [c["kind"] for c in sidecar["citations"]] == ["machine"]
    assert sidecar["citations"][0]["claim_id"]
    assert [q["tool"] for q in sidecar["queries"]] == ["cards_active_at"]
    assert sidecar["expected_fields"] == list(get_head("query").sidecar_fields)


def test_cite_tools_write_their_claim_log(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())
    log = Path(result.sidecar["citation_log"])
    assert log.is_file()
    claim = json.loads(log.read_text().splitlines()[0])
    assert claim["kind"] == "machine" and claim["id"] == _VENICE


# --- prompt assembly -------------------------------------------------------- #


def test_system_prompt_carries_head_prompt_and_corpus_index(sandbox, seeded_duckdb) -> None:
    adapter = _cited_answer_script()
    _ask(sandbox, seeded_duckdb, adapter)

    system = adapter.received[0]["messages"][0]["content"]
    assert system.startswith("You are the QUERY head")
    assert "CORPUS INDEX — 5 Machine Cards" in system
    assert _VENICE in system
    assert "reference year" in system


def test_all_seventeen_tools_are_offered(sandbox, seeded_duckdb) -> None:
    adapter = _cited_answer_script()
    _ask(sandbox, seeded_duckdb, adapter)

    tools = adapter.received[0]["tools"]
    assert len(tools) == 17
    assert {t["function"]["name"] for t in tools} >= {"cards_active_at", "cite_machine"}


def test_tool_responses_are_fed_back_to_the_model(sandbox, seeded_duckdb) -> None:
    adapter = _cited_answer_script()
    _ask(sandbox, seeded_duckdb, adapter)

    second_turn = adapter.received[1]["messages"]
    assert second_turn[-1]["role"] == "tool"
    assert second_turn[-1]["tool_call_id"] == "c1"
    assert _VENICE in second_turn[-1]["content"]


def test_pivot_year_reaches_the_prompt(sandbox, seeded_duckdb) -> None:
    adapter = _cited_answer_script()
    _ask(sandbox, seeded_duckdb, adapter, pivot_year=1600)
    assert "pivot year: 1600" in adapter.received[0]["messages"][0]["content"]


def test_digest_budget_is_honoured(sandbox, seeded_duckdb) -> None:
    adapter = _cited_answer_script()
    _ask(sandbox, seeded_duckdb, adapter, digest_char_budget=120)
    assert "omitted for length" in adapter.received[0]["messages"][0]["content"]


def test_digest_artifact_is_preferred_over_rebuilding(sandbox, seeded_duckdb) -> None:
    """When corpus_digest.jsonl exists, ask() uses it (and its manifest hash)."""
    digests = build_corpus_digest([{"id": "machine:from-artifact", "target": "sentinel function"}])
    artifact = sandbox / "data" / "08_reporting" / "corpus_digest.jsonl"
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_text(render_jsonl(digests), encoding="utf-8")

    adapter = FakeAdapter([final_turn("ok")])
    result = _ask(sandbox, seeded_duckdb, adapter)

    system = adapter.received[0]["messages"][0]["content"]
    assert "machine:from-artifact" in system
    assert _VENICE not in system
    assert result.corpus_manifest_hash
    assert result.context_provenance["corpus_index"] == "digest:artifact:corpus_digest.jsonl"


# --- the context seam (plan §16) -------------------------------------------- #


def test_default_assembler_is_the_digest_one(sandbox, seeded_duckdb) -> None:
    result = _ask(sandbox, seeded_duckdb, _cited_answer_script())
    assert result.context_assembler == "digest"
    assert result.context_provenance == {
        "run_context": "trunk.api",
        "corpus_index": "digest:duckdb:cards",
    }


def test_digest_assembler_satisfies_the_protocol() -> None:
    assert isinstance(DigestContextAssembler(), ContextAssembler)


def test_bundle_renders_sections_and_maps_provenance(sandbox, seeded_duckdb) -> None:
    # `root` is pinned so the assembler builds from the fixture DB rather than
    # picking up a corpus_digest.jsonl that happens to exist in the real tree.
    bundle = DigestContextAssembler(char_budget=5_000).assemble(
        "q", get_head("query"), seeded_duckdb, ref_year=2026, root=sandbox
    )
    assert [s.name for s in bundle.sections] == ["run_context", "corpus_index"]
    assert bundle.stats["card_count"] == 5
    assert bundle.char_count == len(bundle.sections[0].content) + len(bundle.sections[1].content)
    assert "RUN CONTEXT" in bundle.render() and _VENICE in bundle.render()


def test_a_custom_assembler_can_replace_the_digest_one(sandbox, seeded_duckdb) -> None:
    """The WS7 seam: swap what enters the window without touching ask()."""

    class PathPackerStub:
        name = "ontological-paths-stub"

        def assemble(self, question, head, db, **kwargs) -> ContextBundle:
            return ContextBundle(
                sections=(
                    ContextSection(
                        name="card_slices",
                        content="SLICES\nmachine:venice-1500-maritime-trade :: galley system",
                        source="kg:typed-path-walk",
                    ),
                ),
                corpus_manifest_hash="deadbeef",
                stats={"slices": 1},
            )

    adapter = _cited_answer_script()
    result = _ask(sandbox, seeded_duckdb, adapter, context_assembler=PathPackerStub())

    system = adapter.received[0]["messages"][0]["content"]
    assert "SLICES" in system
    assert "CORPUS INDEX" not in system
    assert result.context_assembler == "ontological-paths-stub"
    assert result.context_provenance == {"card_slices": "kg:typed-path-walk"}
    assert result.corpus_manifest_hash == "deadbeef"
    # The head still ran normally on top of the swapped context.
    assert result.cited_card_ids == [_VENICE]


def test_build_system_prompt_puts_the_head_prompt_first() -> None:
    bundle = ContextBundle(sections=(ContextSection("x", "CONTEXT BLOCK", "test"),))
    prompt = build_system_prompt(get_head("query"), bundle)
    assert prompt.startswith("You are the QUERY head")
    assert prompt.rstrip().endswith("CONTEXT BLOCK")


# --- loop control ----------------------------------------------------------- #


def test_loop_stops_at_max_turns(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter([tool_turn("cards_active_at", {"year": 1500}, call_id=f"c{i}") for i in range(3)])
    result = _ask(sandbox, seeded_duckdb, adapter, max_turns=3)

    assert result.stop_reason == "max_turns"
    assert result.turn_count == 3
    assert "no final answer" in result.text


def test_intermediate_prose_is_kept_when_the_cap_is_hit(sandbox, seeded_duckdb) -> None:
    from prime_radiant.reasoning.adapter import AssistantTurn, ToolCall

    chatty = AssistantTurn(
        content="Let me look that up.",
        tool_calls=(ToolCall(name="cards_active_at", arguments={"year": 1500}, id="c1"),),
    )
    result = _ask(sandbox, seeded_duckdb, FakeAdapter([chatty]), max_turns=1)
    assert result.text == "Let me look that up."
    assert result.stop_reason == "max_turns"


def test_tool_errors_do_not_stop_the_loop(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter(
        [
            tool_turn("cite_machine", {"id": "machine:does-not-exist"}, call_id="c1"),
            final_turn("I could not find that card in the corpus."),
        ]
    )
    result = _ask(sandbox, seeded_duckdb, adapter)

    assert result.stop_reason == "final"
    assert result.trace[0].ok is False
    # A rejected citation is not evidence.
    assert result.cited_card_ids == []
    assert result.cited is False


def test_unknown_tool_is_reported_to_the_model(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter(
        [tool_turn("summon_daemon", {}, call_id="c1"), final_turn("no such tool")]
    )
    result = _ask(sandbox, seeded_duckdb, adapter)
    assert result.trace[0].response["error"]["code"] == "unknown_tool"


def test_coupling_citation_contributes_both_endpoints(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter(
        [
            tool_turn(
                "cite_coupling",
                {"src": _VENICE, "dst": _CHURCH, "kind": "information"},
                call_id="c1",
            ),
            final_turn("Venice and the Church were coupled."),
        ]
    )
    result = _ask(sandbox, seeded_duckdb, adapter)
    assert result.cited_card_ids == [_VENICE, _CHURCH]


# --- head registry + argument validation ------------------------------------ #


def test_unbuilt_heads_name_their_missing_dependency(
    sandbox, seeded_duckdb, unbuilt_head
) -> None:
    """An unbuilt head refuses by naming the workstream it waits on.

    The example is a **fake** spec injected into the registry, not a real head
    that happens to be unbuilt today. Every real head this test used to name
    eventually landed and turned the assertion inside out — once into a live
    provider call. The registry is the thing under test; the head is a fixture.
    """
    with pytest.raises(NotImplementedError, match="WS-NEVER"):
        _ask(sandbox, seeded_duckdb, FakeAdapter([]), head=unbuilt_head)


def test_unknown_head_raises_value_error(sandbox, seeded_duckdb) -> None:
    with pytest.raises(ValueError, match="unknown head"):
        _ask(sandbox, seeded_duckdb, FakeAdapter([]), head="oracle")


def test_an_unknown_panel_lens_is_a_trunk_error(sandbox, seeded_duckdb) -> None:
    """WS6 is built (see tests/test_panel_head.py); the names are checked."""
    with pytest.raises(TrunkError, match="unknown lens"):
        _ask(sandbox, seeded_duckdb, FakeAdapter([]), panel=["astrological", "material"])


def test_query_head_rejects_a_register(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="does not take a register"):
        _ask(sandbox, seeded_duckdb, FakeAdapter([]), register="seldon")


def test_empty_question_is_rejected(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="non-empty"):
        ask("   ", conn=seeded_duckdb, adapter=FakeAdapter([]), root=sandbox)


def test_missing_corpus_db_is_a_clear_error(sandbox) -> None:
    with pytest.raises(TrunkError, match="corpus DuckDB not found"):
        ask("q", adapter=FakeAdapter([]), root=sandbox, db_path=sandbox / "nope.duckdb")
