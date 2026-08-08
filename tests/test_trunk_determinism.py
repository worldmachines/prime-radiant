"""Trunk invariant 1 — determinism of the retrieval layer.

``docs/PLAN_TRUNK_AND_HEADS.md`` §2: *the 17 tools and every KG query return
identical results for identical DB state. Generative synthesis lives only in
heads.* §4 makes the regression test a WS0 deliverable: *run each query_* tool
twice against a fixed DB, assert equality.*

Two strengths of the same claim are checked:

1. **Same connection, repeated call** — no hidden per-call state (caches,
   RNG, iteration order) leaks into a result.
2. **Two independently built DBs** — identical seed data produces identical
   answers, so nothing depends on insertion timing or connection identity.

The tools are also driven through :func:`~prime_radiant.tools.dispatcher.dispatch`,
since that is the path a head actually takes.
"""

from __future__ import annotations

import json

import duckdb
import pytest

from prime_radiant.tools import query
from prime_radiant.tools.dispatcher import ToolContext, dispatch
from tests.conftest import _seed_duckdb

_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"
_JSC = "machine:joint-stock-co-1602"
_FED = "machine:federal-reserve-1913"

#: Every ``query_*`` tool with a fixed argument set that returns data against
#: the ``seeded_duckdb`` fixture.
QUERY_CALLS: list[tuple[str, dict]] = [
    ("query_neighbors", {"card_id": _VENICE, "hops": 2}),
    ("query_neighbors", {"card_id": _VENICE, "hops": 1, "kind": "organizational"}),
    ("query_by_property", {"predicate": ":hasMotor", "value": ":motor-push"}),
    ("causal_path", {"src_id": _VENICE, "dst_id": _FED, "max_hops": 8}),
    ("cards_active_at", {"year": 1500}),
    ("cards_active_at", {"year": 1650, "era": "DM"}),
    ("cards_active_at", {"year": 1400, "place": "rome"}),
    ("retrieve_similar", {"card_id": _VENICE, "channel": "semantic", "k": 4}),
    ("retrieve_similar", {"card_id": _CHURCH, "channel": "graph_causal", "k": 3}),
    ("fetch_snapshot", {"card_id": _VENICE, "year": 1600}),
    ("fetch_card_payload", {"id": _JSC}),
]

_IDS = [f"{name}({sorted(args)})" for name, args in QUERY_CALLS]


@pytest.fixture
def second_duckdb():
    """A second, independently seeded copy of the fixture corpus."""
    conn = duckdb.connect(":memory:")
    try:
        _seed_duckdb(conn)
        yield conn
    finally:
        conn.close()


def _canonical(value) -> str:
    """Stable serialization so equality is order- and type-sensitive."""
    return json.dumps(value, sort_keys=True, default=str)


def test_the_call_table_covers_every_query_tool() -> None:
    """Guard: if a query tool is added, this test must grow with it."""
    covered = {name for name, _ in QUERY_CALLS}
    assert covered == {
        "query_neighbors",
        "query_by_property",
        "causal_path",
        "cards_active_at",
        "retrieve_similar",
        "fetch_snapshot",
        "fetch_card_payload",
    }


@pytest.mark.parametrize(("name", "args"), QUERY_CALLS, ids=_IDS)
def test_repeated_call_returns_identical_results(seeded_duckdb, name, args) -> None:
    context = ToolContext(duckdb_conn=seeded_duckdb, trace_id="determinism", ref_year=2026)
    fn = getattr(query, name)

    first = fn(context, **args)
    second = fn(context, **args)

    assert _canonical(first) == _canonical(second)


@pytest.mark.parametrize(("name", "args"), QUERY_CALLS, ids=_IDS)
def test_identical_db_state_gives_identical_results(seeded_duckdb, second_duckdb, name, args) -> None:
    fn = getattr(query, name)
    a = fn(ToolContext(duckdb_conn=seeded_duckdb, trace_id="a", ref_year=2026), **args)
    b = fn(ToolContext(duckdb_conn=second_duckdb, trace_id="b", ref_year=2026), **args)

    assert _canonical(a) == _canonical(b)


@pytest.mark.parametrize(("name", "args"), QUERY_CALLS, ids=_IDS)
def test_dispatch_path_is_deterministic_too(seeded_duckdb, name, args) -> None:
    """The head's actual path: validate → route → execute."""
    context = ToolContext(duckdb_conn=seeded_duckdb, trace_id="determinism", ref_year=2026)
    call = {"name": name, "arguments": args}

    first = dispatch(call, context)
    second = dispatch(call, context)

    assert "error" not in first, first
    assert _canonical(first) == _canonical(second)


def test_query_calls_actually_return_data(seeded_duckdb) -> None:
    """Determinism over empty results would be vacuous — assert substance."""
    context = ToolContext(duckdb_conn=seeded_duckdb, trace_id="determinism", ref_year=2026)
    for name, args in QUERY_CALLS:
        result = getattr(query, name)(context, **args)
        assert result, f"{name}{args} returned nothing — the fixture no longer exercises it"
        if isinstance(result, dict):
            assert "error" not in result, f"{name}{args} errored: {result}"


def test_result_ordering_is_stable_not_just_set_equal(seeded_duckdb) -> None:
    """Ordering is part of the contract — a set-equal check would hide drift."""
    context = ToolContext(duckdb_conn=seeded_duckdb, trace_id="determinism", ref_year=2026)
    runs = [
        [c["id"] for c in query.cards_active_at(context, year=1500)]
        for _ in range(5)
    ]
    assert all(run == runs[0] for run in runs)
    assert runs[0] == sorted(runs[0])
