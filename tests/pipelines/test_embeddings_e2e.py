"""End-to-end test for the embeddings pipeline.

Self-seeds an in-memory-like DuckDB with five hand-crafted cards
(Venice, JSC-Mercantile, Catholic Church, Wikipedia, an LM-Dawn
EXTRAP) — bypassing Tier 1's ingest pipeline. Runs the five pipeline
nodes in sequence and asserts the cards table comes out with all five
embedding columns populated at the right dimensions.

CF semantic_emb is stubbed via monkeypatch so the test runs offline.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest

from prime_radiant.embeddings.graph import GRAPH_EMB_DIM
from prime_radiant.embeddings.semantic import SEMANTIC_EMB_DIM
from prime_radiant.embeddings.state import STATE_EMB_DIM
from prime_radiant.embeddings.triple import TRIPLE_EMB_DIM
from prime_radiant.kg.init_db import init_database
from prime_radiant.pipelines.embeddings import nodes as pl_nodes


# --- Fixture data --------------------------------------------------------- #


def _seed_cards() -> list[dict]:
    """Five-card seed mirroring the brief: Venice, JSC, Church, Wiki, LM-Dawn."""
    return [
        {
            "id": "machine:venice-1500",
            "name": "Venice (1500)",
            "description": "Venetian Republic — Maritime trade hub.",
            "parent_machine": "MM",
            "phase_in_parent": "day",
            "t_active_start": 1000,
            "t_active_end": 1797,
            "currency_index": 0.0,
            "is_currently_active": False,
            "notable_instances": [],
            "tool_set_generations": [
                {"year_range": [1300, 1500], "notes": "Arsenal-era tools."},
            ],
            "organizational_history": [
                {"year_end": 1797, "notes": "Serrata 1297."},
            ],
            "couplings": [
                {"observable_signal": "Bills of exchange on the Rialto."}
            ],
            "phase_snapshots": [
                {
                    "id": "snap-venice-mm-dawn",
                    "card_id": "machine:venice-1500",
                    "era": "MM",
                    "phase": "dawn",
                    "year_range": [1000, 1300],
                    "state_variables": [
                        {"name": "legibility_coverage", "value": 0.35},
                    ],
                },
                {
                    "id": "snap-venice-mm-day",
                    "card_id": "machine:venice-1500",
                    "era": "MM",
                    "phase": "day",
                    "year_range": [1300, 1500],
                    "state_variables": [
                        {"name": "legibility_coverage", "value": 0.72},
                        {"name": "opp_strength", "value": 0.88},
                    ],
                },
            ],
        },
        {
            "id": "machine:joint-stock-mercantile-1602",
            "name": "Joint-Stock Company (Mercantile, 1602)",
            "description": "VOC / EIC: chartered monopoly trading corp.",
            "parent_machine": "MM",
            "phase_in_parent": "day",
            "t_active_start": 1602,
            "t_active_end": 1850,
            "currency_index": 0.0,
            "is_currently_active": False,
            "notable_instances": [],
            "tool_set_generations": [
                {"year_range": [1602, 1850], "notes": "Permanent capital + transferable shares."},
            ],
            "phase_snapshots": [
                {
                    "id": "snap-jsc-mercantile",
                    "card_id": "machine:joint-stock-mercantile-1602",
                    "era": "MM",
                    "phase": "day",
                    "year_range": [1602, 1800],
                    "state_variables": [
                        {"name": "delanda_territorialization", "value": 0.73},
                    ],
                },
            ],
        },
        {
            "id": "machine:catholic-church-tridentine-1545",
            "name": "Catholic Church (post-Trent, 1545)",
            "description": "Tridentine institutional church.",
            "parent_machine": "MM",
            "phase_in_parent": "dusk",
            "t_active_start": 1545,
            "t_active_end": None,
            "currency_index": 1.0,
            "is_currently_active": True,
            "notable_instances": [{"t_active_end": None}],
            "tool_set_generations": [
                {"year_range": [1545, 2020], "notes": "Tridentine catechism + curia."},
            ],
            "organizational_history": [
                {"year_end": None, "notes": "Vatican City state (1929–present)."},
            ],
            "phase_snapshots": [
                {
                    "id": "snap-church-modern",
                    "card_id": "machine:catholic-church-tridentine-1545",
                    "era": "MM",
                    "phase": "dusk",
                    "year_range": [1900, 2026],
                    "state_variables": [
                        {"name": "narrative_coherence", "value": 0.6},
                    ],
                },
            ],
        },
        {
            "id": "machine:wikipedia-2001",
            "name": "Wikipedia (2001)",
            "description": "Crowd-sourced encyclopedia; LM-day knowledge commons.",
            "parent_machine": "LM",
            "phase_in_parent": "day",
            "t_active_start": 2001,
            "t_active_end": None,
            "currency_index": 1.0,
            "is_currently_active": True,
            "notable_instances": [{"t_active_end": None}],
            "tool_set_generations": [
                {"year_range": [2001, 2025], "notes": "MediaWiki + community governance."},
            ],
            "phase_snapshots": [
                {
                    "id": "snap-wikipedia-day",
                    "card_id": "machine:wikipedia-2001",
                    "era": "LM",
                    "phase": "day",
                    "year_range": [2010, 2026],
                    "state_variables": [
                        {"name": "capture_resistance_index", "value": 0.7},
                    ],
                },
            ],
        },
        {
            "id": "machine:bioregional-rewilding-2020",
            "name": "Bioregional Rewilding (LM-Dawn EXTRAP, 2020)",
            "description": "LM-Dawn worked example of bioregional rewilding.",
            "parent_machine": "LM",
            "phase_in_parent": "dawn",
            "t_active_start": 2020,
            "t_active_end": None,
            "currency_index": 0.5,
            "is_currently_active": True,
            "notable_instances": [{"t_active_end": None}],
            "tool_set_generations": [
                {"year_range": [2020, 2026], "notes": "Permaculture + watershed councils."},
            ],
            "phase_snapshots": [
                {
                    "id": "snap-rewilding-dawn",
                    "card_id": "machine:bioregional-rewilding-2020",
                    "era": "LM",
                    "phase": "dawn",
                    "year_range": [2020, 2026],
                    "state_variables": [
                        {"name": "rewilding_fraction", "value": 0.3},
                    ],
                },
            ],
        },
    ]


def _seed_snapshots(cards: list[dict]) -> list[dict]:
    """Pull all phase_snapshots out into the flat snapshot-row shape."""
    out: list[dict] = []
    for c in cards:
        for s in c.get("phase_snapshots") or []:
            row = dict(s)
            row.setdefault("card_id", c["id"])
            yr = row.get("year_range")
            if isinstance(yr, (list, tuple)) and len(yr) == 2:
                row["year_from"] = int(yr[0])
                row["year_to"] = int(yr[1])
            out.append(row)
    return out


def _seed_nodes(cards: list[dict]) -> list[dict]:
    """Card nodes only — enough to exercise compute_graph_embs."""
    return [
        {
            "uri": c["id"],
            "kind": "card",
            "payload": c,
        }
        for c in cards
    ]


def _seed_edges() -> list[dict]:
    """A handful of intra- and cross-era couplings between the 5 cards."""
    return [
        {
            "src": "machine:venice-1500",
            "dst": "machine:joint-stock-mercantile-1602",
            "predicate": ":coupledTo",
            "kind": "substrate_provision",
            "weight": 0.65,
            "t_from": 1602,
            "t_to": 1700,
            "strength_samples": None,
        },
        {
            "src": "machine:venice-1500",
            "dst": "machine:catholic-church-tridentine-1545",
            "predicate": ":coupledTo",
            "kind": "rivals",
            "weight": 0.4,
            "t_from": 1545,
            "t_to": 1797,
            "strength_samples": None,
        },
        {
            "src": "machine:joint-stock-mercantile-1602",
            "dst": "machine:wikipedia-2001",
            "predicate": ":crossEraCoupledTo",
            "kind": "substrate_provision",
            "weight": 0.3,
            "t_from": 1700,
            "t_to": None,
            "strength_samples": None,
        },
        {
            "src": "machine:catholic-church-tridentine-1545",
            "dst": "machine:wikipedia-2001",
            "predicate": ":crossEraCoupledTo",
            "kind": "tool_set_evolution_of",
            "weight": 0.2,
            "t_from": 2001,
            "t_to": None,
            "strength_samples": None,
        },
        {
            "src": "machine:wikipedia-2001",
            "dst": "machine:bioregional-rewilding-2020",
            "predicate": ":coupledTo",
            "kind": "anchors",
            "weight": 0.4,
            "t_from": 2020,
            "t_to": None,
            "strength_samples": None,
        },
    ]


def _seed_triples(cards: list[dict]) -> list[dict]:
    """Synthesise enough (subject, predicate, object) triples so the
    TF-IDF + SVD pipeline has a meaningful matrix to fit."""
    out: list[dict] = []
    for c in cards:
        out.append({"subject": c["id"], "predicate": ":hasParentMachine", "object": f":era-{c['parent_machine'].lower()}"})
        out.append({"subject": c["id"], "predicate": ":hasPhase", "object": f":phase-{c['phase_in_parent']}"})
        for gen in c.get("tool_set_generations") or []:
            for tool in gen.get("tools") or []:
                out.append({"subject": c["id"], "predicate": ":hasTool", "object": tool})
        for snap in c.get("phase_snapshots") or []:
            for sv in snap.get("state_variables") or []:
                out.append(
                    {
                        "subject": c["id"],
                        "predicate": ":hasStateVar",
                        "object": f":statevar-{sv['name']}",
                    }
                )
    # Add varied tools per card so the TF-IDF distinguishes them.
    extra = [
        ("machine:venice-1500", "arsenal", "galley", "rialto_bank"),
        ("machine:joint-stock-mercantile-1602", "charter", "bourse", "factor_network"),
        ("machine:catholic-church-tridentine-1545", "catechism", "curia", "monastery"),
        ("machine:wikipedia-2001", "mediawiki", "consensus", "talk_page"),
        ("machine:bioregional-rewilding-2020", "permaculture", "watershed", "council"),
    ]
    for cid, *tools in extra:
        for t in tools:
            out.append({"subject": cid, "predicate": ":hasTool", "object": t})
    return out


# --- Test ----------------------------------------------------------------- #


@pytest.fixture
def seeded_db(tmp_path: Path) -> tuple[Path, list[dict], list[dict]]:
    """Init a DuckDB file with the schema + seed 5 cards / their snapshots."""
    db_path = tmp_path / "prime_radiant.duckdb"
    init_database(str(db_path))
    cards = _seed_cards()
    snapshots = _seed_snapshots(cards)
    conn = duckdb.connect(str(db_path))
    try:
        conn.execute("INSTALL vss;")
        conn.execute("LOAD vss;")
        conn.execute("SET hnsw_enable_experimental_persistence = true;")
        for c in cards:
            conn.execute(
                """
                INSERT INTO cards
                  (id, name, description, parent_machine, phase_in_parent,
                   t_active_start, t_active_end, currency_index,
                   is_currently_active, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    c["id"],
                    c["name"],
                    c["description"],
                    c["parent_machine"],
                    c["phase_in_parent"],
                    c["t_active_start"],
                    c["t_active_end"],
                    c["currency_index"],
                    c["is_currently_active"],
                    json.dumps(c, default=str),
                ],
            )
        for s in snapshots:
            conn.execute(
                """
                INSERT INTO snapshots
                  (id, card_id, era, phase, year_from, year_to, state)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    s["id"],
                    s["card_id"],
                    s["era"],
                    s["phase"],
                    s.get("year_from"),
                    s.get("year_to"),
                    json.dumps(s, default=str),
                ],
            )
        conn.commit()
    finally:
        conn.close()
    return db_path, cards, snapshots


def test_embeddings_pipeline_e2e(seeded_db, monkeypatch):
    db_path, cards, snapshots = seeded_db

    # Stub CF semantic_emb to avoid network calls.
    from prime_radiant.embeddings import semantic as semantic_mod

    def fake_embed_batch(texts, **kwargs):
        return [[0.123] * SEMANTIC_EMB_DIM for _ in texts]

    monkeypatch.setattr(semantic_mod, "embed_batch", fake_embed_batch)

    # 1. compute_semantic_emb
    semantic_df = pl_nodes.compute_semantic_emb(cards)
    assert len(semantic_df) == len(cards)
    assert all(len(v) == SEMANTIC_EMB_DIM for v in semantic_df["semantic_emb"])

    # 2. compute_state_emb (card + snapshot rows)
    state_df = pl_nodes.compute_state_emb(cards, snapshots)
    card_state_rows = state_df[state_df["scope"] == "card"]
    snap_state_rows = state_df[state_df["scope"] == "snapshot"]
    assert len(card_state_rows) == len(cards)
    assert len(snap_state_rows) == len(snapshots)
    assert all(len(v) == STATE_EMB_DIM for v in card_state_rows["state_emb"])
    assert all(len(v) == STATE_EMB_DIM for v in snap_state_rows["state_emb"])

    # 3. compute_triple_emb
    triples = _seed_triples(cards)
    triple_df = pl_nodes.compute_triple_emb(triples)
    assert len(triple_df) == len(cards)
    assert all(len(v) == TRIPLE_EMB_DIM for v in triple_df["triple_emb"])

    # 4. compute_graph_embs
    nodes = _seed_nodes(cards)
    edges = _seed_edges()
    graph_now_df, graph_causal_df = pl_nodes.compute_graph_embs(
        nodes, edges, ref_year=2026
    )
    assert len(graph_now_df) == len(cards)
    assert len(graph_causal_df) == len(cards)
    assert all(len(v) == GRAPH_EMB_DIM for v in graph_now_df["graph_emb_now"])
    assert all(len(v) == GRAPH_EMB_DIM for v in graph_causal_df["graph_emb_causal"])

    # 5. write_embeddings → manifest + DB upsert
    manifest = pl_nodes.write_embeddings(
        semantic_df,
        state_df,
        triple_df,
        graph_now_df,
        graph_causal_df,
        db_filepath=str(db_path),
    )
    assert manifest["db_written"] is True
    assert manifest["card_count"] == len(cards)
    assert manifest["snapshot_count"] == len(snapshots)
    assert manifest["dimensions"]["semantic_emb"] == SEMANTIC_EMB_DIM
    assert manifest["dimensions"]["state_emb"] == STATE_EMB_DIM
    assert manifest["dimensions"]["triple_emb"] == TRIPLE_EMB_DIM

    # 6. Verify DuckDB column population.
    conn = duckdb.connect(str(db_path))
    try:
        conn.execute("INSTALL vss; LOAD vss;")
        rows = conn.execute(
            """
            SELECT id,
                   array_length(semantic_emb),
                   array_length(state_emb),
                   array_length(triple_emb),
                   array_length(graph_emb_now),
                   array_length(graph_emb_causal)
            FROM cards ORDER BY id
            """
        ).fetchall()
        assert len(rows) == len(cards)
        for cid, sem_l, state_l, tri_l, gn_l, gc_l in rows:
            assert sem_l == SEMANTIC_EMB_DIM, f"{cid}: semantic_emb wrong dim"
            assert state_l == STATE_EMB_DIM, f"{cid}: state_emb wrong dim"
            assert tri_l == TRIPLE_EMB_DIM, f"{cid}: triple_emb wrong dim"
            assert gn_l == GRAPH_EMB_DIM, f"{cid}: graph_emb_now wrong dim"
            assert gc_l == GRAPH_EMB_DIM, f"{cid}: graph_emb_causal wrong dim"

        snap_rows = conn.execute(
            "SELECT id, array_length(state_emb) FROM snapshots ORDER BY id"
        ).fetchall()
        for sid, slen in snap_rows:
            assert slen == STATE_EMB_DIM, f"snapshot {sid}: state_emb wrong dim"
    finally:
        conn.close()


def test_write_embeddings_skips_when_db_missing(tmp_path: Path):
    """Without a DB file the manifest still publishes."""
    bogus = tmp_path / "doesnotexist.duckdb"
    manifest = pl_nodes.write_embeddings([], [], [], [], [], db_filepath=str(bogus))
    assert manifest["db_written"] is False
    assert manifest["card_count"] == 0
