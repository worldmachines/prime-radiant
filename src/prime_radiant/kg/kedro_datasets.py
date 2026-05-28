"""Custom Kedro dataset that maps one DuckDB table to one catalog entry.

Spec: docs/CARD_TO_KG.md §11 + §12. Each catalog entry points the
dataset at the same ``.duckdb`` file with a different ``table`` name.

* ``_load`` returns ``list[dict]`` from ``SELECT * FROM <table>``;
  JSON-typed columns are eagerly parsed back to Python objects.
* ``_save`` upserts the provided rows with
  ``INSERT … ON CONFLICT (<pk>) DO UPDATE``; missing keys map to
  ``NULL``. On the first save against a missing file the DuckDB schema
  is bootstrapped via :func:`prime_radiant.kg.init_db.init_database`.
  HNSW indices are dropped (they are rebuilt by the embeddings pipeline
  in Tier 2 — Tier 1 produces only NULL embedding columns).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb

try:
    from kedro.io import AbstractDataset
except ImportError:  # pragma: no cover — kedro is a declared dep
    AbstractDataset = object  # type: ignore[assignment,misc]

from .init_db import init_database


# Tables we know how to upsert into and their primary key column.
_PK: dict[str, str] = {
    "cards": "id",
    "snapshots": "id",
    "edges": "edge_id",
    "nodes": "uri",
}

# Columns that should be JSON-serialized on save / JSON-parsed on load.
_JSON_COLS: dict[str, set[str]] = {
    "cards": {"payload"},
    "snapshots": {"state"},
    "edges": {"strength_samples", "attrs"},
    "nodes": {"payload"},
}

# HNSW indices to drop before bulk insert — Tier 1 leaves embeddings NULL,
# so the indices can't carry useful data. They are recreated by the
# embeddings pipeline (Tier 2).
_HNSW_INDICES: dict[str, list[str]] = {
    "cards": [
        "cards_sem_hnsw",
        "cards_state_hnsw",
        "cards_triple_hnsw",
        "cards_graph_now_hnsw",
        "cards_graph_causal_hnsw",
    ],
    "snapshots": ["snapshots_state_hnsw"],
}


def _json_default(o: Any) -> Any:
    """``json.dumps`` default for tuples and other coercible objects."""
    if isinstance(o, tuple):
        return list(o)
    if hasattr(o, "value"):  # StrEnum
        return o.value
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    raise TypeError(f"Unserializable type {type(o).__name__}: {o!r}")


class DuckDBTableDataset(AbstractDataset):
    """Kedro dataset backed by a single table inside a DuckDB file."""

    def __init__(self, filepath: str, table: str) -> None:
        self._filepath = filepath
        self._table = table

    # ---------------------------------------------------------------- #
    # Lifecycle helpers                                                #
    # ---------------------------------------------------------------- #

    def _ensure_schema(self) -> None:
        """Bootstrap the schema if either the file or our target table is missing.

        ``init_database`` is idempotent (CREATE TABLE IF NOT EXISTS), so we
        can safely call it whenever the target table isn't present — that
        covers both first-run (no file) and re-using a stale file that
        lacks the expected schema.
        """
        p = Path(self._filepath)
        if not p.exists():
            init_database(self._filepath)
            return
        # File exists; check whether our table is in the schema.
        try:
            conn = duckdb.connect(self._filepath)
            try:
                rows = conn.execute(
                    "SELECT 1 FROM information_schema.tables "
                    "WHERE table_name = ? LIMIT 1",
                    [self._table],
                ).fetchall()
            finally:
                conn.close()
        except duckdb.Error:
            rows = []
        if not rows:
            init_database(self._filepath)

    def _connect(self) -> duckdb.DuckDBPyConnection:
        conn = duckdb.connect(self._filepath)
        try:
            conn.execute("INSTALL vss;")
            conn.execute("LOAD vss;")
            conn.execute("SET hnsw_enable_experimental_persistence = true;")
        except duckdb.Error:
            # VSS extension may be unavailable on some CI setups; the
            # Tier 1 ingest doesn't require it. We keep the connection
            # alive and let later HNSW operations no-op.
            pass
        return conn

    def _columns(self, conn: duckdb.DuckDBPyConnection) -> list[str]:
        rows = conn.execute(f"PRAGMA table_info('{self._table}')").fetchall()
        return [r[1] for r in rows]  # row shape: (cid, name, type, notnull, dflt, pk)

    # ---------------------------------------------------------------- #
    # Load / save                                                      #
    # ---------------------------------------------------------------- #

    def _load(self) -> list[dict[str, Any]]:
        self._ensure_schema()
        conn = self._connect()
        try:
            cols = self._columns(conn)
            json_cols = _JSON_COLS.get(self._table, set())
            rows = conn.execute(f"SELECT * FROM {self._table}").fetchall()
            out: list[dict[str, Any]] = []
            for row in rows:
                d = dict(zip(cols, row))
                for jc in json_cols:
                    v = d.get(jc)
                    if isinstance(v, str) and v:
                        try:
                            d[jc] = json.loads(v)
                        except json.JSONDecodeError:
                            pass
                out.append(d)
            return out
        finally:
            conn.close()

    def _save(self, data: list[dict[str, Any]]) -> None:
        if data is None:
            return
        self._ensure_schema()
        conn = self._connect()
        try:
            self._drop_hnsw(conn)

            if not data:
                return

            cols = self._columns(conn)
            pk_col = _PK.get(self._table)
            json_cols = _JSON_COLS.get(self._table, set())
            placeholders = ", ".join(["?"] * len(cols))
            col_list = ", ".join(cols)

            if pk_col is not None and pk_col in cols:
                update_set = ", ".join(
                    f"{c} = EXCLUDED.{c}" for c in cols if c != pk_col
                )
                if update_set:
                    sql = (
                        f"INSERT INTO {self._table} ({col_list}) "
                        f"VALUES ({placeholders}) "
                        f"ON CONFLICT ({pk_col}) DO UPDATE SET {update_set}"
                    )
                else:
                    sql = (
                        f"INSERT INTO {self._table} ({col_list}) "
                        f"VALUES ({placeholders}) "
                        f"ON CONFLICT ({pk_col}) DO NOTHING"
                    )
            else:
                sql = f"INSERT INTO {self._table} ({col_list}) VALUES ({placeholders})"

            for row in data:
                values = []
                for c in cols:
                    v = row.get(c)
                    if c in json_cols:
                        if v is None:
                            values.append(None)
                        elif isinstance(v, str):
                            values.append(v)
                        else:
                            values.append(json.dumps(v, default=_json_default))
                    else:
                        values.append(v)
                conn.execute(sql, values)
        finally:
            conn.close()

    def _drop_hnsw(self, conn: duckdb.DuckDBPyConnection) -> None:
        for idx in _HNSW_INDICES.get(self._table, []):
            try:
                conn.execute(f"DROP INDEX IF EXISTS {idx};")
            except duckdb.Error:
                pass

    def _describe(self) -> dict[str, Any]:
        return {"filepath": self._filepath, "table": self._table}


__all__ = ["DuckDBTableDataset"]
