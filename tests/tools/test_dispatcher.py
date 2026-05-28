"""Dispatcher routing + validation tests."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from prime_radiant.tools import dispatcher
from prime_radiant.tools.dispatcher import ToolContext, dispatch


class _FakeConn:
    """Minimal DuckDB stand-in: returns 'card exists' for any query."""

    def execute(self, sql, params=None):
        class _Result:
            def fetchone(self_inner):
                return (1,)

        return _Result()


@pytest.fixture
def ctx(tmp_path, monkeypatch) -> ToolContext:
    monkeypatch.chdir(tmp_path)  # so data/reasoning_traces/ lands in tmp.
    return ToolContext(duckdb_conn=_FakeConn(), trace_id="test-trace-001", ref_year=2026)


def test_unknown_tool_returns_error(ctx) -> None:
    out = dispatch({"name": "do_the_thing", "arguments": {}}, ctx)
    assert "error" in out
    assert out["error"]["code"] == "unknown_tool"


def test_schema_violation_missing_required(ctx) -> None:
    out = dispatch({"name": "cite_machine", "arguments": {}}, ctx)
    assert out["error"]["code"] == "schema_violation"
    assert "id" in out["error"]["message"]


def test_schema_violation_unknown_arg(ctx) -> None:
    out = dispatch(
        {"name": "cite_machine", "arguments": {"id": "machine:x", "bogus": 1}},
        ctx,
    )
    assert out["error"]["code"] == "schema_violation"


def test_schema_violation_wrong_type(ctx) -> None:
    out = dispatch(
        {"name": "cite_signal", "arguments": {"metric": "x", "card_id": "c", "value": "not a number"}},
        ctx,
    )
    assert out["error"]["code"] == "schema_violation"


def test_cite_machine_routes_to_citation(ctx) -> None:
    called = {}

    def fake_impl(context, *, id, year=None):
        called["id"] = id
        return {"ack": True, "claim_id": "fake-uuid"}

    with patch.object(dispatcher.citation, "cite_machine", fake_impl):
        out = dispatch(
            {"name": "cite_machine", "arguments": {"id": "machine:venice"}},
            ctx,
        )

    assert "result" in out
    assert out["result"]["ack"] is True
    assert called["id"] == "machine:venice"


def test_query_routes_to_query_module(ctx) -> None:
    # query.* tools are now implemented. Mock the impl so this test stays
    # decoupled from the DuckDB-backed query suite (covered in test_query.py)
    # and only proves the routing path.
    sentinel = [{"id": "machine:venice", "name": "Venice"}]

    def fake_impl(context, *, card_id, hops=1, kind=None):
        return sentinel

    with patch.object(dispatcher.query, "query_neighbors", fake_impl):
        out = dispatch(
            {"name": "query_neighbors", "arguments": {"card_id": "machine:venice"}},
            ctx,
        )
    assert "result" in out
    assert out["result"] == sentinel


def test_query_end_to_end_through_dispatcher(seeded_duckdb) -> None:
    # Real query.* implementation against the seeded DB, end-to-end through
    # dispatch (validation + routing + execution).
    real_ctx = ToolContext(
        duckdb_conn=seeded_duckdb, trace_id="dispatcher-e2e", ref_year=2026
    )
    out = dispatch(
        {
            "name": "query_neighbors",
            "arguments": {"card_id": "machine:venice-1500-maritime-trade"},
        },
        real_ctx,
    )
    assert "result" in out
    ids = {c["id"] for c in out["result"]}
    assert "machine:joint-stock-co-1602" in ids
    assert "machine:catholic-church" in ids


def test_construction_routing_when_present(ctx) -> None:
    # construction.py is owned by the Drafter subagent. When the dispatcher
    # detects it on disk it should route there. The function itself is
    # mocked so this test stays isolated from the drafter's own deps.
    sentinel = {"lifecycle": "drafting", "card_yaml_path": None}

    if dispatcher.construction is None:
        out = dispatch(
            {"name": "check_draft_status", "arguments": {"draft_id": "abc"}},
            ctx,
        )
        assert out["error"]["code"] == "not_implemented"
        return

    with patch.object(
        dispatcher.construction, "check_draft_status", lambda context, **kw: sentinel
    ):
        out = dispatch(
            {"name": "check_draft_status", "arguments": {"draft_id": "abc"}},
            ctx,
        )
    assert "result" in out
    assert out["result"] == sentinel


def test_runtime_error_surfaces_as_structured_error(ctx) -> None:
    def boom(context, **kwargs):
        raise RuntimeError("kaboom")

    with patch.object(dispatcher.citation, "cite_stress", boom):
        out = dispatch(
            {"name": "cite_stress", "arguments": {"kind": "fiscal", "card_id": "x"}},
            ctx,
        )
    assert out["error"]["code"] == "tool_runtime_error"
    assert "kaboom" in out["error"]["message"]
