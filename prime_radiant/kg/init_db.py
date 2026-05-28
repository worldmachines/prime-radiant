"""DuckDB schema bootstrap.

Spec: docs/CARD_TO_KG.md §11. Creates the cards / snapshots / edges / nodes
tables (CREATE TABLE IF NOT EXISTS), the six HNSW vector indices, and the
four standard btree lookup indices on edges. Idempotent: tables are
created only when missing; HNSW indices are dropped and recreated so the
build is repeatable as the schema evolves.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

# --- DDL --------------------------------------------------------------------- #

_CARDS_DDL = """
CREATE TABLE IF NOT EXISTS cards (
  id                    VARCHAR PRIMARY KEY,
  name                  VARCHAR,
  description           VARCHAR,
  class_or_instance     VARCHAR,
  parent_machine        VARCHAR,
  phase_in_parent       VARCHAR,
  t_emerge              INTEGER,
  t_active_start        INTEGER,
  t_active_end          INTEGER,
  succeeded_by          VARCHAR,
  succeeds              VARCHAR,
  identity_lineage_id   VARCHAR,
  currency_index        FLOAT,
  is_currently_active   BOOLEAN,
  payload               JSON,
  semantic_emb          FLOAT[768],
  state_emb             FLOAT[53],
  triple_emb            FLOAT[128],
  graph_emb_now         FLOAT[64],
  graph_emb_causal      FLOAT[64]
);
"""

_SNAPSHOTS_DDL = """
CREATE TABLE IF NOT EXISTS snapshots (
  id                    VARCHAR PRIMARY KEY,
  card_id               VARCHAR REFERENCES cards(id),
  era                   VARCHAR,
  phase                 VARCHAR,
  year_from             INTEGER,
  year_to               INTEGER,
  regime                VARCHAR,
  state                 JSON,
  state_emb             FLOAT[53]
);
"""

_EDGES_DDL = """
CREATE TABLE IF NOT EXISTS edges (
  edge_id               VARCHAR PRIMARY KEY,
  src                   VARCHAR,
  dst                   VARCHAR,
  predicate             VARCHAR,
  kind                  VARCHAR,
  weight                FLOAT,
  t_from                INTEGER,
  t_to                  INTEGER,
  strength_samples      JSON,
  attrs                 JSON
);
"""

_NODES_DDL = """
CREATE TABLE IF NOT EXISTS nodes (
  uri                   VARCHAR PRIMARY KEY,
  kind                  VARCHAR,
  payload               JSON
);
"""

# (index_name, table, column) per §11.
_HNSW_INDICES: list[tuple[str, str, str]] = [
    ("cards_sem_hnsw",          "cards",     "semantic_emb"),
    ("cards_state_hnsw",        "cards",     "state_emb"),
    ("cards_triple_hnsw",       "cards",     "triple_emb"),
    ("cards_graph_now_hnsw",    "cards",     "graph_emb_now"),
    ("cards_graph_causal_hnsw", "cards",     "graph_emb_causal"),
    ("snapshots_state_hnsw",    "snapshots", "state_emb"),
]

_BTREE_INDICES: list[tuple[str, str, str]] = [
    ("edges_src_idx",       "edges", "src"),
    ("edges_dst_idx",       "edges", "dst"),
    ("edges_predicate_idx", "edges", "predicate"),
    ("edges_temporal_idx",  "edges", "t_from, t_to"),
]


def init_database(db_path: str) -> None:
    """Create the KG schema in the DuckDB file at ``db_path``.

    Idempotent: tables are created with IF NOT EXISTS; HNSW indices are
    dropped and recreated; btree lookup indices use IF NOT EXISTS.

    The HNSW indices require the VSS extension and the experimental
    persistence flag (HNSW persistence is still gated in DuckDB).
    """
    p = Path(db_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    conn = duckdb.connect(str(p))
    try:
        conn.execute("INSTALL vss;")
        conn.execute("LOAD vss;")
        conn.execute("SET hnsw_enable_experimental_persistence = true;")

        for ddl in (_CARDS_DDL, _SNAPSHOTS_DDL, _EDGES_DDL, _NODES_DDL):
            conn.execute(ddl)

        for index_name, table, column in _HNSW_INDICES:
            conn.execute(f"DROP INDEX IF EXISTS {index_name};")
            conn.execute(
                f"CREATE INDEX {index_name} ON {table} USING HNSW ({column});"
            )

        for index_name, table, column in _BTREE_INDICES:
            conn.execute(
                f"CREATE INDEX IF NOT EXISTS {index_name} ON {table} ({column});"
            )
    finally:
        conn.close()


__all__ = ["init_database"]
