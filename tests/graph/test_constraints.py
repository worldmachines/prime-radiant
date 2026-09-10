"""The Cypher side of the pilot, over the same five-card fixture corpus.

Every test here skips cleanly where the Ladybug wheel is unavailable, so CI on
another platform stays green rather than red — the pilot is an experiment, not
a dependency of the trunk.
"""

from __future__ import annotations

import pytest

from prime_radiant.graph import compare as compare_mod
from prime_radiant.graph import python_checks
from prime_radiant.graph.runner import (
    CONSTRAINTS_DIR,
    constraint_line_counts,
    list_constraints,
    run_constraints,
    run_one,
)

from .test_python_checks import EXPECTED

pytest.importorskip("ladybug")


def _keys(rows):
    return {compare_mod.row_key(r) for r in rows}


def test_one_cypher_file_per_python_check():
    """The suite is complete: every Python check has a same-named .cypher file."""
    assert {p.stem for p in list_constraints()} == set(python_checks.CHECKS)


def test_load_manifest_counts(fixture_triples, tmp_path):
    from prime_radiant.graph.loader import build_graph

    manifest = build_graph(fixture_triples, tmp_path / "m.lbug")
    counts = manifest["counts"]
    assert counts["Machine"] == 7  # 5 cards + 2 dangling targets, minted as stubs
    assert manifest["stub_machines"] == 2
    assert counts["COUPLES_TO"] == 7
    assert counts["CROSS_ERA_COUPLES_TO"] == 2
    assert counts["SUCCEEDS"] == 2
    assert manifest["ladybug_version"]


def test_relation_direction_column_is_carried(fixture_graph):
    """The one change WS-G was allowed to make to kg/shred.py: the column must
    exist end-to-end even though no card authors a value today."""
    rows = run_one(
        fixture_graph,
        "MATCH ()-[c:COUPLES_TO]->() RETURN count(c) AS n, "
        "count(c.relation_direction) AS filled",
    )
    assert rows[0]["n"] == 7
    assert rows[0]["filled"] == 0


def test_cypher_violations_are_exactly_expected(fixture_graph):
    results = run_constraints(fixture_graph)
    assert set(results) == set(EXPECTED)
    for name, expected in EXPECTED.items():
        assert _keys(results[name]) == expected, name


def test_cypher_and_python_agree_on_the_fixture(fixture_graph, fixture_index):
    cypher = run_constraints(fixture_graph)
    py = python_checks.run_python_checks(fixture_index)
    report = compare_mod.compare(cypher, py)
    assert report["disagreeing_checks"] == []
    assert report["agree"]


def test_check5_fires_on_a_synthetic_graph(tmp_path):
    """Gate check 5 is unreachable through a card (``kind`` / ``path_type`` are
    non-optional enums, so the round-trip rejects the card first). Both
    implementations are still exercised here, on triples built by hand."""
    from types import SimpleNamespace

    from prime_radiant.graph import connect
    from prime_radiant.graph.loader import build_graph

    triples = [
        ("machine:a", ":hasName", "A", {}),
        ("machine:a", ":hasParentMachine", "MM", {"value": "MM"}),
        ("machine:b", ":hasName", "B", {}),
        ("machine:b", ":hasParentMachine", "DM", {"value": "DM"}),
        ("machine:a", ":crossEraCoupledTo", "machine:b",
         {"coupling_id": "cross-era:x", "kind": None, "path_type": None}),
    ]
    build_graph(triples, tmp_path / "syn.lbug")
    db, conn = connect(tmp_path / "syn.lbug", read_only=True)
    try:
        cypher_rows = run_one(
            conn, (CONSTRAINTS_DIR / "gate_check5_cross_era_kind_path_type.cypher")
            .read_text(encoding="utf-8")
        )
    finally:
        conn.close()
        db.close()

    cec = SimpleNamespace(id="cross-era:x", target_id="machine:b", kind=None, path_type=None)
    card = SimpleNamespace(id="machine:a", couplings=[], cross_era_couplings=[cec])
    python_rows = python_checks.check5_cross_era_kind_path_type({"machine:a": card})

    expected = {
        ("missing_kind", "machine:a", "cross-era:x", "machine:b"),
        ("missing_path_type", "machine:a", "cross-era:x", "machine:b"),
    }
    assert _keys(cypher_rows) == expected
    assert _keys(python_rows) == expected


def test_cypher_is_shorter_than_python():
    """The pilot's central quantitative claim, asserted so it cannot silently
    stop being true."""
    cy, py = constraint_line_counts(), python_checks.line_counts()
    assert sum(cy.values()) < sum(py.values())
