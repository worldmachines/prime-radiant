"""Nodes for the embeddings pipeline.

Thin wrappers around ``prime_radiant.embeddings.*`` primitives. The DAG
itself lives in ``pipeline.py``; this module supplies the bodies.

Each compute_* node returns a ``pandas.DataFrame`` with at least
``card_id`` and a column carrying the per-card vector — this lets the
Kedro catalog persist them as parquet artefacts. The
``write_embeddings`` node consumes those frames and UPSERTs the columns
into the existing DuckDB ``cards`` (and ``snapshots``) tables.
"""

from __future__ import annotations

import datetime as _dt
import logging
import uuid
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from prime_radiant.cf_workers import DEFAULT_EMBEDDING_MODEL, DEFAULT_REASONING_MODEL
from prime_radiant.embeddings.graph import (
    GRAPH_EMB_DIM,
)
from prime_radiant.embeddings.graph import (
    compute_graph_embs as _compute_graph_embs,
)
from prime_radiant.embeddings.semantic import (
    SEMANTIC_EMB_DIM,
)
from prime_radiant.embeddings.semantic import (
    compute_semantic_emb as _compute_semantic_emb,
)
from prime_radiant.embeddings.state import (
    STATE_EMB_DIM,
    compute_state_emb_for_card,
    compute_state_emb_for_snapshot,
)
from prime_radiant.embeddings.triple import (
    DEFAULT_SVD_MODEL_PATH,
    TRIPLE_EMB_DIM,
)
from prime_radiant.embeddings.triple import (
    compute_triple_emb as _compute_triple_emb,
)
from prime_radiant.trunk.digest import (
    build_corpus_digest as build_digest,
)
from prime_radiant.trunk.digest import (
    corpus_manifest_hash,
)
from prime_radiant.trunk.digest import (
    render_jsonl as render_digest_jsonl,
)
from prime_radiant.trunk.digest import (
    render_markdown as render_digest_markdown,
)

log = logging.getLogger(__name__)


def _to_df(records: list[tuple[str, list[float]]], col: str) -> pd.DataFrame:
    """Build a DataFrame ``{card_id, <col>}`` from `(id, vector)` pairs."""
    if not records:
        return pd.DataFrame({"card_id": pd.Series([], dtype=str), col: pd.Series([], dtype=object)})
    return pd.DataFrame(
        {
            "card_id": [r[0] for r in records],
            col: [list(r[1]) for r in records],
        }
    )


def _coerce_card_rows(cards: Any) -> list[dict[str, Any]]:
    """Accept either a list-of-dicts or a pandas DataFrame and return dicts."""
    if isinstance(cards, pd.DataFrame):
        return cards.to_dict(orient="records")
    if isinstance(cards, dict):
        return list(cards.values())
    return list(cards or [])


def compute_semantic_emb(cards: Any) -> pd.DataFrame:
    """768d via @cf/google/embeddinggemma-300m. See CARD_TO_KG §9, §10."""
    rows = _coerce_card_rows(cards)
    vectors = _compute_semantic_emb(rows)
    return _to_df(vectors, "semantic_emb")


def compute_state_emb(cards: Any, snapshots: Any) -> pd.DataFrame:
    """Deterministic 53d per card + per snapshot. CARD_TO_KG §7.

    Returns one DataFrame with both card-level and snapshot-level rows
    distinguished by a ``scope`` column ∈ ``{"card", "snapshot"}``.
    """
    card_rows = _coerce_card_rows(cards)
    snap_rows = _coerce_card_rows(snapshots)
    ref_year = 2026  # default; overridden in pipeline params if needed

    cards_by_id: dict[str, dict[str, Any]] = {}
    for c in card_rows:
        cid = c.get("id")
        if cid is not None:
            cards_by_id[cid] = c

    out_rows: list[dict[str, Any]] = []
    for c in card_rows:
        cid = c.get("id")
        if not cid:
            continue
        vec = compute_state_emb_for_card(c, ref_year=ref_year)
        out_rows.append({"scope": "card", "id": cid, "state_emb": vec})

    for snap in snap_rows:
        snap_id = snap.get("id")
        card_id = snap.get("card_id")
        card = cards_by_id.get(card_id) if card_id else None
        if not snap_id:
            continue
        if card is None:
            # Snapshot orphaned from its card — degrade gracefully.
            card = {"id": card_id} if card_id else {}
        vec = compute_state_emb_for_snapshot(snap, card, ref_year=ref_year)
        out_rows.append(
            {"scope": "snapshot", "id": snap_id, "card_id": card_id, "state_emb": vec}
        )

    if not out_rows:
        return pd.DataFrame(
            {"scope": pd.Series([], dtype=str), "id": pd.Series([], dtype=str), "state_emb": pd.Series([], dtype=object)}
        )
    return pd.DataFrame(out_rows)


def compute_triple_emb(triples: Any) -> pd.DataFrame:
    """TF-IDF → TruncatedSVD to 128d. CARD_TO_KG §9.

    Persists the fitted SVD pipeline to ``data/06_models/triple_svd.pkl``
    alongside the parquet for reproducibility.
    """
    if isinstance(triples, pd.DataFrame):
        triples = triples.to_dict(orient="records")
    vectors = _compute_triple_emb(triples or [], persist_to=DEFAULT_SVD_MODEL_PATH)
    return _to_df(vectors, "triple_emb")


def compute_graph_embs(
    nodes: Any, edges: Any, ref_year: int
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Two channels: graph_emb_now + graph_emb_causal. CARD_TO_KG §8.4."""
    if isinstance(nodes, pd.DataFrame):
        nodes = nodes.to_dict(orient="records")
    if isinstance(edges, pd.DataFrame):
        edges = edges.to_dict(orient="records")
    now, causal = _compute_graph_embs(nodes or [], edges or [], ref_year=int(ref_year))
    return _to_df(now, "graph_emb_now"), _to_df(causal, "graph_emb_causal")


# --- DB writeback ----------------------------------------------------------- #


def _ensure_extension(conn: duckdb.DuckDBPyConnection) -> None:
    try:
        conn.execute("INSTALL vss;")
        conn.execute("LOAD vss;")
        conn.execute("SET hnsw_enable_experimental_persistence = true;")
    except duckdb.Error as e:  # pragma: no cover — vss should always install
        log.warning("VSS extension not loaded: %s", e)


def _filter_valid(
    rows: list[tuple[str, list[float]]], column: str, dim: int
) -> list[tuple[str, list[float]]]:
    valid: list[tuple[str, list[float]]] = []
    for cid, vec in rows:
        if not isinstance(vec, (list, tuple)) or len(vec) != dim:
            log.warning(
                "card %s: %s has %s dims, expected %d — skipping",
                cid,
                column,
                len(vec) if hasattr(vec, "__len__") else "?",
                dim,
            )
            continue
        valid.append((cid, list(map(float, vec))))
    return valid


def _update_card_column(
    conn: duckdb.DuckDBPyConnection,
    column: str,
    dim: int,
    rows: list[tuple[str, list[float]]],
) -> int:
    """Per-row UPDATE assuming FK constraints are not in the way.

    Call this only from inside ``_write_all_embeddings`` which parks
    the snapshots table to bypass DuckDB's FK-on-array-update
    limitation. Returns the number of rows updated.
    """
    if not rows:
        return 0
    for cid, vec in rows:
        conn.execute(
            f"UPDATE cards SET {column} = ?::FLOAT[{dim}] WHERE id = ?",
            [vec, cid],
        )
    return len(rows)


def _write_all_embeddings(
    conn: duckdb.DuckDBPyConnection,
    *,
    semantic_pairs: list[tuple[str, list[float]]],
    state_card_pairs: list[tuple[str, list[float]]],
    triple_pairs: list[tuple[str, list[float]]],
    graph_now_pairs: list[tuple[str, list[float]]],
    graph_causal_pairs: list[tuple[str, list[float]]],
    snap_pairs: list[tuple[str, list[float]]],
) -> None:
    """Apply all embedding UPDATEs in one FK-safe batch.

    DuckDB raises a FK constraint error if we UPDATE a FLOAT[N] column
    on a row that's referenced by another table (snapshots.card_id ->
    cards.id); the array column write is treated as a row rewrite even
    when ``id`` isn't touched. Workaround: park the snapshots in a temp
    table, drop the FK by deleting the rows, run every cards UPDATE,
    then re-insert snapshots (with their fresh state_emb merged in).
    """
    # Stash snapshot rows so the FK constraint can be released cleanly.
    cols_info = conn.execute(
        "SELECT column_name FROM duckdb_columns() WHERE table_name = 'snapshots' ORDER BY column_index"
    ).fetchall()
    snap_columns = [c[0] for c in cols_info]
    saved_rows = conn.execute(f"SELECT {', '.join(snap_columns)} FROM snapshots").fetchall()

    snap_emb_by_id = {sid: vec for sid, vec in snap_pairs}
    state_emb_col_idx = snap_columns.index("state_emb") if "state_emb" in snap_columns else None
    id_col_idx = snap_columns.index("id")

    # Detach by removing FK-side rows.
    conn.execute("DELETE FROM snapshots")

    # Now safe to update the parent table.
    _update_card_column(conn, "semantic_emb", SEMANTIC_EMB_DIM, semantic_pairs)
    _update_card_column(conn, "state_emb", STATE_EMB_DIM, state_card_pairs)
    _update_card_column(conn, "triple_emb", TRIPLE_EMB_DIM, triple_pairs)
    _update_card_column(conn, "graph_emb_now", GRAPH_EMB_DIM, graph_now_pairs)
    _update_card_column(conn, "graph_emb_causal", GRAPH_EMB_DIM, graph_causal_pairs)

    # Re-insert snapshots with their state_emb populated where we have one.
    placeholders = ", ".join(["?"] * len(snap_columns))
    insert_sql = (
        f"INSERT INTO snapshots ({', '.join(snap_columns)}) VALUES ({placeholders})"
    )
    for row in saved_rows:
        row_list = list(row)
        if state_emb_col_idx is not None:
            sid = row_list[id_col_idx]
            if sid in snap_emb_by_id:
                row_list[state_emb_col_idx] = snap_emb_by_id[sid]
        conn.execute(insert_sql, row_list)
    conn.commit()


def _records_to_pairs(df_or_records: Any, col: str) -> list[tuple[str, list[float]]]:
    if isinstance(df_or_records, pd.DataFrame):
        return [(r["card_id"], list(r[col])) for _, r in df_or_records.iterrows()]
    out: list[tuple[str, list[float]]] = []
    for r in df_or_records or []:
        if isinstance(r, dict) and "card_id" in r and col in r:
            out.append((r["card_id"], list(r[col])))
        elif isinstance(r, (list, tuple)) and len(r) >= 2:
            out.append((r[0], list(r[1])))
    return out


def write_embeddings(
    semantic: Any,
    state: Any,
    triple: Any,
    graph_now: Any,
    graph_causal: Any,
    db_filepath: str | None,
) -> dict[str, Any]:
    """UPSERT all 5 channels into ``cards``; per-snapshot ``state_emb``
    into ``snapshots``. Returns the embeddings manifest dict.

    When ``db_filepath`` is None or the DB file doesn't exist, the
    manifest is still produced but no DB writes happen. This keeps the
    node usable in tests / dry runs.
    """
    semantic_pairs = _records_to_pairs(semantic, "semantic_emb")
    triple_pairs = _records_to_pairs(triple, "triple_emb")
    graph_now_pairs = _records_to_pairs(graph_now, "graph_emb_now")
    graph_causal_pairs = _records_to_pairs(graph_causal, "graph_emb_causal")

    # state_emb has a mixed shape (card + snapshot rows). Split it.
    state_card_pairs: list[tuple[str, list[float]]] = []
    state_snap_rows: list[tuple[str, list[float]]] = []
    if isinstance(state, pd.DataFrame):
        for _, r in state.iterrows():
            scope = r.get("scope")
            if scope == "card":
                state_card_pairs.append((r["id"], list(r["state_emb"])))
            elif scope == "snapshot":
                state_snap_rows.append((r["id"], list(r["state_emb"])))
    else:
        for r in state or []:
            scope = r.get("scope")
            if scope == "card":
                state_card_pairs.append((r["id"], list(r["state_emb"])))
            elif scope == "snapshot":
                state_snap_rows.append((r["id"], list(r["state_emb"])))

    card_ids = sorted(
        {cid for cid, _ in semantic_pairs}
        | {cid for cid, _ in state_card_pairs}
        | {cid for cid, _ in triple_pairs}
        | {cid for cid, _ in graph_now_pairs}
        | {cid for cid, _ in graph_causal_pairs}
    )

    db_path = Path(db_filepath) if db_filepath else None
    db_present = db_path is not None and db_path.exists()
    if db_path is not None and not db_present:
        log.warning(
            "embeddings: DB file %s does not exist; skipping DB writes", db_path
        )

    if db_present:
        conn = duckdb.connect(str(db_path))
        try:
            _ensure_extension(conn)
            _write_all_embeddings(
                conn,
                semantic_pairs=_filter_valid(
                    semantic_pairs, "semantic_emb", SEMANTIC_EMB_DIM
                ),
                state_card_pairs=_filter_valid(
                    state_card_pairs, "state_emb", STATE_EMB_DIM
                ),
                triple_pairs=_filter_valid(triple_pairs, "triple_emb", TRIPLE_EMB_DIM),
                graph_now_pairs=_filter_valid(
                    graph_now_pairs, "graph_emb_now", GRAPH_EMB_DIM
                ),
                graph_causal_pairs=_filter_valid(
                    graph_causal_pairs, "graph_emb_causal", GRAPH_EMB_DIM
                ),
                snap_pairs=_filter_valid(state_snap_rows, "state_emb", STATE_EMB_DIM),
            )
        finally:
            conn.close()

    manifest: dict[str, Any] = {
        "ingest_run_id": str(uuid.uuid4()),
        "ingest_timestamp": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "embedding_model": DEFAULT_EMBEDDING_MODEL,
        "reasoning_model": DEFAULT_REASONING_MODEL,
        "card_count": len(card_ids),
        "snapshot_count": len(state_snap_rows),
        "dimensions": {
            "semantic_emb": SEMANTIC_EMB_DIM,
            "state_emb": STATE_EMB_DIM,
            "triple_emb": TRIPLE_EMB_DIM,
            "graph_emb_now": GRAPH_EMB_DIM,
            "graph_emb_causal": GRAPH_EMB_DIM,
        },
        "db_filepath": str(db_path) if db_path else None,
        "db_written": db_present,
        "card_ids": card_ids,
    }
    return manifest


def build_corpus_digest(cards: Any) -> tuple[str, str]:
    """Per-card corpus digest — ``corpus_digest.md`` + its JSONL twin.

    Plan §4 (WS0). Deterministic and **offline**: it needs nothing but the
    parsed cards, so it runs without ``CF_AI_TOKEN`` alongside the embedding
    channels (``kedro run --pipeline=embeddings --nodes=build_corpus_digest``
    produces just this artifact).

    Returns ``(markdown, jsonl)``; both carry the corpus manifest hash
    (invariant 3), and neither carries a timestamp — an unchanged corpus
    re-renders byte-identically.
    """
    rows = _coerce_card_rows(cards)
    digests = build_digest(rows)
    manifest_hash = corpus_manifest_hash(digests)
    log.info(
        "corpus digest: %d cards, %d with tensions, manifest sha256:%s",
        len(digests),
        sum(1 for d in digests if d.tensions),
        manifest_hash[:16],
    )
    return (
        render_digest_markdown(digests, manifest_hash),
        render_digest_jsonl(digests, manifest_hash),
    )


__all__ = [
    "build_corpus_digest",
    "compute_semantic_emb",
    "compute_state_emb",
    "compute_triple_emb",
    "compute_graph_embs",
    "write_embeddings",
]
