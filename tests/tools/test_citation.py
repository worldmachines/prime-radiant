"""End-to-end test for the citation tools: write a claim, read the trace back."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest

from prime_radiant.tools.citation import cite_coupling, cite_diffusion, cite_machine
from prime_radiant.tools.dispatcher import ToolContext


@pytest.fixture
def conn():
    c = duckdb.connect(":memory:")
    c.execute(
        """
        CREATE TABLE cards (id VARCHAR PRIMARY KEY, name VARCHAR);
        CREATE TABLE edges (
            edge_id VARCHAR PRIMARY KEY,
            src VARCHAR, dst VARCHAR,
            predicate VARCHAR, kind VARCHAR
        );
        INSERT INTO cards VALUES ('machine:venice', 'Venice'), ('machine:genoa', 'Genoa');
        INSERT INTO edges VALUES
            ('e1', 'machine:venice', 'machine:genoa', ':coupledTo', 'competitive');
        """
    )
    return c


@pytest.fixture
def ctx(tmp_path, monkeypatch, conn):
    monkeypatch.chdir(tmp_path)
    return ToolContext(duckdb_conn=conn, trace_id="trace-citation-001", ref_year=2026)


def _read_trace(ctx: ToolContext) -> list[dict]:
    path = Path("data") / "reasoning_traces" / f"{ctx.trace_id}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def test_cite_machine_writes_record(ctx) -> None:
    out = cite_machine(ctx, id="machine:venice", year=1500)
    assert out["ack"] is True
    assert isinstance(out["claim_id"], str) and len(out["claim_id"]) > 0

    records = _read_trace(ctx)
    assert len(records) == 1
    r = records[0]
    assert r["kind"] == "machine"
    assert r["id"] == "machine:venice"
    assert r["year"] == 1500
    assert r["ref_year"] == 2026
    assert r["claim_id"] == out["claim_id"]


def test_cite_machine_rejects_unknown_id(ctx) -> None:
    with pytest.raises(ValueError):
        cite_machine(ctx, id="machine:does-not-exist")


def test_cite_coupling_flags_proposed_edge(ctx) -> None:
    real = cite_coupling(
        ctx, src="machine:venice", dst="machine:genoa", kind="competitive"
    )
    proposed = cite_coupling(
        ctx, src="machine:venice", dst="machine:genoa", kind="speculative-new-kind"
    )
    records = _read_trace(ctx)
    # The first matches the existing edge (kind="competitive"); the second
    # has no matching kind so we mark it proposed_edge=True.
    by_claim = {r["claim_id"]: r for r in records}
    assert by_claim[real["claim_id"]]["proposed_edge"] is False
    assert by_claim[proposed["claim_id"]]["proposed_edge"] is True


def test_cite_diffusion_length_mismatch(ctx) -> None:
    with pytest.raises(ValueError):
        cite_diffusion(ctx, path=["a", "b", "c"], years=[1500, 1600])


def test_cite_diffusion_writes_stub(ctx) -> None:
    out = cite_diffusion(ctx, path=["machine:a", "machine:b"], years=[1500, 1600])
    assert out["ack"] is True
    records = _read_trace(ctx)
    assert records[-1]["kind"] == "diffusion"
    assert records[-1]["path_validated"] is False
