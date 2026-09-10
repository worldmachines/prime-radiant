"""Nodes for the ``graph`` pipeline — thin wrappers over ``prime_radiant.graph``."""

from __future__ import annotations

from typing import Any

from prime_radiant.graph import build_graph as _build_graph
from prime_radiant.graph import connect
from prime_radiant.graph import run_constraints as _run_constraints
from prime_radiant.graph.compare import compare_corpus


def build_graph(triples: list[tuple], graph_params: dict[str, Any]) -> dict[str, Any]:
    """Rebuild the LadybugDB file from the persisted shred; return the manifest."""
    return _build_graph(
        triples,
        graph_params["db_path"],
        # Both None ⇒ the family-(2) exemption comes from scripts/gate_cards.py
        # itself (prime_radiant.graph._gate). The parameters exist only as an
        # escape hatch for testing an alternative rule.
        exempt_tokens=graph_params.get("co_liveness_exempt_tokens"),
        exempt_kinds=graph_params.get("co_liveness_exempt_kinds"),
    )


def run_constraints(
    load_manifest: dict[str, Any], graph_params: dict[str, Any]
) -> dict[str, Any]:
    """Run every ``constraints/*.cypher`` file against the freshly built graph."""
    db, conn = connect(load_manifest["db_path"], read_only=True)
    try:
        results = _run_constraints(conn, apply_exemption=True)
    finally:
        conn.close()
        db.close()
    return {
        "db_path": load_manifest["db_path"],
        "ladybug_version": load_manifest.get("ladybug_version"),
        "counts": load_manifest.get("counts"),
        "row_counts": {name: len(rows) for name, rows in results.items()},
        "results": results,
    }


def compare_with_python(
    constraint_report: dict[str, Any], graph_params: dict[str, Any]
) -> dict[str, Any]:
    """Diff the Cypher violation sets against the real Python checks."""
    return compare_corpus(
        constraint_report["results"],
        cards_dir=graph_params.get("cards_dir", "data/01_raw/cards"),
    )
