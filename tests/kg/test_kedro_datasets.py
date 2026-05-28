"""Unit tests for prime_radiant.kg.kedro_datasets.DuckDBTableDataset."""

from __future__ import annotations

from pathlib import Path

import duckdb

from prime_radiant.kg.kedro_datasets import DuckDBTableDataset


def test_save_creates_file_and_inserts(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    ds = DuckDBTableDataset(str(db), "cards")
    rows = [
        {
            "id": "machine:foo",
            "name": "Foo",
            "description": "Foo card.",
            "class_or_instance": "class",
            "parent_machine": "MM",
            "phase_in_parent": "day",
            "t_emerge": 1000,
            "t_active_start": 1000,
            "t_active_end": 2000,
            "succeeded_by": None,
            "succeeds": None,
            "identity_lineage_id": None,
            "currency_index": 0.5,
            "is_currently_active": False,
            "payload": {"id": "machine:foo", "name": "Foo"},
            "semantic_emb": None,
            "state_emb": None,
            "triple_emb": None,
            "graph_emb_now": None,
            "graph_emb_causal": None,
        }
    ]
    ds.save(rows)
    assert db.exists()
    conn = duckdb.connect(str(db))
    try:
        n = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
        assert n == 1
    finally:
        conn.close()


def test_save_then_load_roundtrips_payload(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    ds = DuckDBTableDataset(str(db), "nodes")
    rows = [
        {"uri": "machine:foo", "kind": "card", "payload": {"a": 1, "b": [2, 3]}},
        {"uri": ":author-braudel", "kind": "author", "payload": {"slug": "braudel"}},
    ]
    ds.save(rows)
    loaded = ds.load()
    by_uri = {r["uri"]: r for r in loaded}
    assert by_uri["machine:foo"]["payload"] == {"a": 1, "b": [2, 3]}
    assert by_uri[":author-braudel"]["payload"]["slug"] == "braudel"


def test_save_upserts_on_conflict(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    ds = DuckDBTableDataset(str(db), "nodes")
    ds.save([{"uri": "machine:foo", "kind": "card", "payload": {"v": 1}}])
    ds.save([{"uri": "machine:foo", "kind": "card", "payload": {"v": 2}}])
    loaded = ds.load()
    assert len(loaded) == 1
    assert loaded[0]["payload"] == {"v": 2}


def test_save_edge_with_strength_samples(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    ds = DuckDBTableDataset(str(db), "edges")
    ds.save([
        {
            "edge_id": "e-1",
            "src": "machine:a",
            "dst": "machine:b",
            "predicate": ":coupledTo",
            "kind": "anchors",
            "weight": 0.8,
            "t_from": 1200,
            "t_to": 1500,
            "strength_samples": [(1300, 0.6), (1500, 0.85)],
            "attrs": {"causal_kind": "structural"},
        }
    ])
    loaded = ds.load()
    assert len(loaded) == 1
    e = loaded[0]
    assert e["src"] == "machine:a"
    # Stored as JSON; loader decodes back to list-of-lists.
    assert e["strength_samples"] == [[1300, 0.6], [1500, 0.85]]
    assert e["attrs"]["causal_kind"] == "structural"


def test_save_empty_list_is_noop(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    ds = DuckDBTableDataset(str(db), "cards")
    ds.save([])
    assert db.exists()  # schema was created but no rows
    assert ds.load() == []
