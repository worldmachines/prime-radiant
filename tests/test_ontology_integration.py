"""WS7 through the trunk: ``ask()`` with a PathContextAssembler.

Plan §16.2.4 — *the composer receives brief + path trace; its sidecar gains
``ontological_path`` (grammar id + bound node ids) so every prophecy records
which ontology produced its worldview* — and §17.1, which needs that entry to
render disclosure level 1 without re-running anything.

No network: every run drives ``FakeAdapter`` over the synthetic in-memory KG.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from prime_radiant.ontology.grammars import get_grammar
from prime_radiant.ontology.packer import PathContextAssembler
from prime_radiant.ontology.walker import walk
from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk.api import HeadResult, ask
from prime_radiant.trunk.context import DigestContextAssembler
from prime_radiant.trunk.heads import get_head
from tests.test_ontology_fixture import (  # noqa: F401 — fixtures
    JSC,
    VENICE,
    ontology_db,
    ontology_db_no_embeddings,
)


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    """Isolate cwd (the cite_* claim log) and project root (config + traces)."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _script() -> FakeAdapter:
    return FakeAdapter(
        [
            tool_turn("fetch_card_payload", {"card_id": VENICE}, call_id="c1"),
            tool_turn("cite_machine", {"id": VENICE, "year": 1500}, call_id="c2"),
            final_turn(
                f"Venetian trade volume compounds into the joint-stock company "
                f"[cite_machine:{VENICE}]."
            ),
        ]
    )


def _ask(sandbox: Path, conn, grammar: str = "causal_chain", **kwargs) -> HeadResult:
    return ask(
        "What is loading under Venetian trade?",
        head="query",
        conn=conn,
        adapter=_script(),
        root=sandbox,
        context_assembler=PathContextAssembler(grammar, char_budget=12_000),
        **kwargs,
    )


# --------------------------------------------------------------------------- #
# The seam holds: ask() is unchanged                                           #
# --------------------------------------------------------------------------- #


def test_ask_runs_end_to_end_with_a_path_assembler(sandbox, ontology_db) -> None:
    result = _ask(sandbox, ontology_db)
    assert result.head == "query"
    assert result.stop_reason == "final"
    assert result.turn_count == 3
    # The tools still ran against the same DB the walk read.
    assert [r.name for r in result.trace] == ["fetch_card_payload", "cite_machine"]
    assert result.cited_card_ids == [VENICE]


def test_result_records_which_assembler_ran(sandbox, ontology_db) -> None:
    result = _ask(sandbox, ontology_db)
    assert result.context_assembler == "path:causal_chain"
    assert result.corpus_manifest_hash


# --------------------------------------------------------------------------- #
# §16.2.4 — the ontological_path sidecar                                       #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "grammar", ["causal_chain", "tension_dialectic", "era_succession", "topography"]
)
def test_sidecar_carries_the_ontological_path(sandbox, ontology_db, grammar: str) -> None:
    result = _ask(sandbox, ontology_db, grammar=grammar)
    entry = result.sidecar["ontological_path"]
    assert entry["grammar"].startswith(grammar)
    assert "bound_nodes" in entry
    # The sidecar reports exactly what the walk bound — no more, no less.
    assert entry["bound_nodes"] == list(walk(get_grammar(grammar), ontology_db).bound_nodes)


def test_bound_nodes_are_real_card_or_node_uris(sandbox, ontology_db) -> None:
    result = _ask(sandbox, ontology_db)
    known = {
        row[0] for row in ontology_db.execute("SELECT uri FROM nodes").fetchall()
    }
    bound = result.sidecar["ontological_path"]["bound_nodes"]
    assert bound
    assert set(bound) <= known


def test_sidecar_keeps_the_query_heads_own_fields_too(sandbox, ontology_db) -> None:
    # The assembler contributes a key; it must not displace the head's.
    result = _ask(sandbox, ontology_db)
    assert {"citations", "queries", "citation_log", "expected_fields"} <= set(result.sidecar)
    assert result.sidecar["expected_fields"] == list(get_head("query").sidecar_fields)
    assert [c["kind"] for c in result.sidecar["citations"]] == ["machine"]


def test_head_parameters_win_over_assembler_keys(sandbox, ontology_db) -> None:
    """The merge order is a contract: an explicit head parameter is not lost."""
    result = _ask(sandbox, ontology_db, pivot_year=1700)
    assert result.sidecar["pivot_year"] == 1700
    assert result.sidecar["ontological_path"]["grammar"] == "causal_chain@v1"


def test_digest_assembler_adds_no_ontological_path(sandbox, ontology_db) -> None:
    # Regression guard on the surgical api.py change: the default path is
    # untouched, and a digest-assembled answer must not claim a grammar.
    result = ask(
        "What was Venice doing?",
        conn=ontology_db,
        adapter=_script(),
        root=sandbox,
        context_assembler=DigestContextAssembler(char_budget=4_000),
    )
    assert "ontological_path" not in result.sidecar
    assert result.context_assembler == "digest"


# --------------------------------------------------------------------------- #
# §17.1 — everything level 1 needs, without re-running anything                #
# --------------------------------------------------------------------------- #


def test_the_path_survives_the_trace_jsonl(sandbox, ontology_db) -> None:
    result = _ask(sandbox, ontology_db)
    records = [
        json.loads(line)
        for line in Path(result.trace_path).read_text(encoding="utf-8").splitlines()
    ]
    meta = records[0]
    assert meta["context_assembler"] == "path:causal_chain"
    assert "ontological_path" in meta["sidecar_keys"]
    # Provenance travels too — level 2 ("the material") reads it.
    assert any(
        source.startswith("ontology:causal_chain@v1")
        for source in meta["context_provenance"].values()
    )


def test_context_provenance_has_one_entry_per_context_item(sandbox, ontology_db) -> None:
    result = _ask(sandbox, ontology_db)
    provenance = result.context_provenance
    assert len(provenance) > 1
    assert "run_context" in provenance
    assert any(name.startswith("card:") for name in provenance)


def test_sidecar_renders_chains_a_reader_can_follow(sandbox, ontology_db) -> None:
    entry = _ask(sandbox, ontology_db).sidecar["ontological_path"]
    assert entry["chains"]
    assert all("→" in chain for chain in entry["chains"])
    assert entry["ranking_note"]
    assert entry["path_count"] == len(entry["paths"]) or entry["path_count"] > 0


# --------------------------------------------------------------------------- #
# What the model actually sees                                                 #
# --------------------------------------------------------------------------- #


def test_the_system_prompt_carries_the_path_and_the_head_prompt(
    sandbox, ontology_db
) -> None:
    adapter = _script()
    result = ask(
        "What is loading?",
        conn=ontology_db,
        adapter=adapter,
        root=sandbox,
        context_assembler=PathContextAssembler("causal_chain", char_budget=12_000),
    )
    assert result.text
    system = adapter.received[0]["messages"][0]["content"]
    assert system.startswith("You are the QUERY head")
    assert "ONTOLOGICAL PATH — causal_chain@v1" in system
    assert VENICE in system
    # The ranking rule is stated to the model, not just to the reader.
    assert "Ranking:" in system


def test_the_window_names_fewer_cards_than_a_flat_index_would(
    sandbox, ontology_db
) -> None:
    """§16.2.3's point: the ontology, not a flat index, chooses the window.

    Asserted as *cards named*, not as characters. On this six-card fixture a
    flat index is small in absolute terms — the claim that path context is
    cheaper only bites at corpus scale — but "only what the path bound gets
    in" holds at every scale, and is the property that actually matters.
    """
    path_bundle = PathContextAssembler("causal_chain", char_budget=60_000).assemble(
        "q", None, ontology_db, root=sandbox
    )
    digest_bundle = DigestContextAssembler(char_budget=60_000).assemble(
        "q", get_head("query"), ontology_db, root=sandbox
    )
    all_cards = [
        row[0] for row in ontology_db.execute("SELECT id FROM cards ORDER BY id").fetchall()
    ]
    in_path = {c for c in all_cards if c in path_bundle.render()}
    in_digest = {c for c in all_cards if c in digest_bundle.render()}

    assert in_digest == set(all_cards)  # the flat index shows everything
    assert in_path < in_digest  # the path shows a strict subset


def test_a_degraded_grammar_still_answers(sandbox, ontology_db_no_embeddings) -> None:
    result = _ask(sandbox, ontology_db_no_embeddings, grammar="topography")
    assert result.text
    entry = result.sidecar["ontological_path"]
    assert entry["degraded"] is True
    assert entry["fell_back_to_digest"] is True
    # The answer is still traceable to what it was shown.
    assert any(
        name == "corpus_index_fallback" for name in result.context_provenance
    )
