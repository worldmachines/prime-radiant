"""The ``salience_series`` table and its Kedro dataset (WS2, plan §7).

**Why a separate DuckDB file** (``data/08_reporting/salience.duckdb``) rather
than the corpus file the KG and the ledger share:

The ledger is *derived* — every row is a pure function of the corpus, so it can
live next to the corpus and be rebuilt whenever the corpus is. Salience is
*harvested*: rows are evidence about the outside world, stamped with when they
were read and what request produced them. The corpus DuckDB is routinely
deleted and regenerated from the YAML cards (it is gitignored and the handoff
tells you to do exactly that); harvested evidence must not be collateral damage
of a card edit.

The evidence itself is not really in either file — it is the committed
``harvest cache JSONL``, which can rebuild this table offline for free. The
separate file simply stops a routine corpus rebuild from silently discarding a
network harvest, and ``ATTACH 'data/08_reporting/salience.duckdb'`` makes a
join back to ``cards`` one line for WS3 and the Atlas.

Table grain: one row per (term set, card, source, granularity, period). The
plan's ``(concept, decade, source, value, normalized)`` is this table read at
``granularity='decade'``; monthly and yearly rows are the same grain at finer
resolution, and ``year``/``month`` are split out so a reader never parses
``period`` to filter.

``request_fingerprint`` on every row is what makes the table auditable: it
points at the exact cached request that produced the number, and re-deriving it
from the cache reproduces the row.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb

try:
    from kedro.io import AbstractDataset
except ImportError:  # pragma: no cover — kedro is a declared dep
    AbstractDataset = object  # type: ignore[assignment,misc]

from prime_radiant.salience.normalize import SERIES_COLUMNS

SALIENCE_SERIES_DDL = """
CREATE TABLE IF NOT EXISTS salience_series (
  "term_set_id"         VARCHAR,
  "card_id"             VARCHAR,
  "source"              VARCHAR,
  "granularity"         VARCHAR,
  "period"              VARCHAR,
  "year"                INTEGER,
  "month"               INTEGER,
  "term"                VARCHAR,
  "value"               DOUBLE,
  "normalized"          DOUBLE,
  "normalized_global"   DOUBLE,
  "harvested_at"        VARCHAR,
  "request_fingerprint" VARCHAR,
  PRIMARY KEY ("card_id", "source", "granularity", "period", "term_set_id")
);
"""

#: The term sets a run harvested against, so a series' terms are auditable
#: without re-deriving them. Replaced wholesale on every write, like the table
#: above: term sets are derived, not harvested.
SALIENCE_TERMS_DDL = """
CREATE TABLE IF NOT EXISTS salience_terms (
  "term_set_id"      VARCHAR,
  "card_id"          VARCHAR PRIMARY KEY,
  "rules_version"    VARCHAR,
  "terms"            VARCHAR,
  "title_candidates" VARCHAR
);
"""

SALIENCE_DDL: dict[str, str] = {
    "salience_series": SALIENCE_SERIES_DDL,
    "salience_terms": SALIENCE_TERMS_DDL,
}

SALIENCE_COLUMNS: dict[str, list[str]] = {
    "salience_series": list(SERIES_COLUMNS),
    "salience_terms": [
        "term_set_id",
        "card_id",
        "rules_version",
        "terms",
        "title_candidates",
    ],
}


def init_salience_schema(db_path: str) -> None:
    """Create the salience tables in ``db_path`` (idempotent)."""
    p = Path(db_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(p))
    try:
        for ddl in SALIENCE_DDL.values():
            conn.execute(ddl)
    finally:
        conn.close()


class SalienceTableDataset(AbstractDataset):
    """Kedro dataset over one salience table.

    ``_save`` **replaces** the table's contents, matching
    :class:`~prime_radiant.ledger.duckdb_io.LedgerTableDataset`. That is safe
    here for the same reason it is safe there, but by a different route: the
    table is rebuilt from the cache each run, so a replace loses nothing that
    the committed JSONL does not already hold. Upserting instead would leave
    rows from a superseded term set behind, silently mixing two questions in
    one series.
    """

    def __init__(self, filepath: str, table: str) -> None:
        if table not in SALIENCE_DDL:
            raise ValueError(
                f"Unknown salience table {table!r}; expected one of "
                f"{sorted(SALIENCE_DDL)}"
            )
        self._filepath = filepath
        self._table = table

    def _ensure_schema(self) -> None:
        init_salience_schema(self._filepath)

    def _columns(self, conn: duckdb.DuckDBPyConnection) -> list[str]:
        rows = conn.execute(f'PRAGMA table_info("{self._table}")').fetchall()
        return [r[1] for r in rows]

    def _load(self) -> list[dict[str, Any]]:
        self._ensure_schema()
        conn = duckdb.connect(self._filepath)
        try:
            cols = self._columns(conn)
            rows = conn.execute(
                f'SELECT * FROM "{self._table}"'
            ).fetchall()
            return [dict(zip(cols, row)) for row in rows]
        finally:
            conn.close()

    def _save(self, data: list[dict[str, Any]]) -> None:
        if data is None:
            return
        self._ensure_schema()
        conn = duckdb.connect(self._filepath)
        try:
            conn.execute(f'DELETE FROM "{self._table}"')
            if not data:
                return
            cols = self._columns(conn)
            col_list = ", ".join(f'"{c}"' for c in cols)
            placeholders = ", ".join(["?"] * len(cols))
            sql = (
                f'INSERT INTO "{self._table}" ({col_list}) '
                f"VALUES ({placeholders})"
            )
            for row in data:
                conn.execute(sql, [row.get(c) for c in cols])
        finally:
            conn.close()

    def _describe(self) -> dict[str, Any]:
        return {"filepath": self._filepath, "table": self._table}


__all__ = [
    "SALIENCE_COLUMNS",
    "SALIENCE_DDL",
    "SALIENCE_SERIES_DDL",
    "SALIENCE_TERMS_DDL",
    "SalienceTableDataset",
    "init_salience_schema",
]
