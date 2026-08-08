"""DuckDB schema + Kedro dataset for the three ledger tables (WS1).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §6 + §15.

The ledger tables live in the **same** corpus DuckDB file as the KG tables
(``data/08_reporting/prime_radiant.duckdb``) but are created here rather than in
``kg/init_db.py``: the KG schema is the trunk's ingest contract and the ledger is
a derived corpus layered on top of it, so the DDL travels with the code that
produces it.

Two differences from :class:`prime_radiant.kg.kedro_datasets.DuckDBTableDataset`,
both deliberate:

1. **Replace, don't upsert.** The ledger is *fully derived* from the KG — every
   run recomputes every row. Upserting would leave orphaned rows from a previous
   corpus state and break the trunk determinism invariant (identical DB in →
   identical tables out). ``_save`` therefore truncates before inserting.
2. **Quoted identifiers.** ``briefs.window`` collides with the SQL ``WINDOW``
   keyword, so every identifier this module emits is double-quoted.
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


# --- DDL --------------------------------------------------------------------- #

_PRIME_MOVERS_DDL = """
CREATE TABLE IF NOT EXISTS prime_movers (
  "id"                VARCHAR PRIMARY KEY,
  "var"               VARCHAR,
  "machine_ids"       JSON,
  "trajectory_class"  VARCHAR,
  "integrable"        BOOLEAN,
  "doubling_estimate" DOUBLE,
  "limit_estimate"    DOUBLE,
  "confidence"        DOUBLE,
  "sources"           JSON
);
"""

_TENSIONS_DDL = """
CREATE TABLE IF NOT EXISTS tensions (
  "id"             VARCHAR PRIMARY KEY,
  "machines"       JSON,
  "kind"           VARCHAR,
  "claim"          VARCHAR,
  "rupture_signal" VARCHAR,
  "phase"          VARCHAR,
  "source_card"    VARCHAR,
  "provenance"     VARCHAR
);
"""

_BRIEFS_DDL = """
CREATE TABLE IF NOT EXISTS briefs (
  "id"                 VARCHAR PRIMARY KEY,
  "prime_movers"       JSON,
  "tensions"           JSON,
  "era_phase"          VARCHAR,
  "horizon_options"    JSON,
  "question"           VARCHAR,
  "window"             JSON,
  "trigger_conditions" JSON,
  "armed_fraction"     DOUBLE,
  "rank"               INTEGER
);
"""

LEDGER_DDL: dict[str, str] = {
    "prime_movers": _PRIME_MOVERS_DDL,
    "tensions": _TENSIONS_DDL,
    "briefs": _BRIEFS_DDL,
}

# Columns stored as JSON — serialized on save, parsed on load.
LEDGER_JSON_COLS: dict[str, set[str]] = {
    "prime_movers": {"machine_ids", "sources"},
    "tensions": {"machines"},
    "briefs": {"prime_movers", "tensions", "horizon_options", "window",
               "trigger_conditions"},
}

# Column order as shipped — also the canonical order for the parquet twins.
LEDGER_COLUMNS: dict[str, list[str]] = {
    "prime_movers": [
        "id", "var", "machine_ids", "trajectory_class", "integrable",
        "doubling_estimate", "limit_estimate", "confidence", "sources",
    ],
    "tensions": [
        "id", "machines", "kind", "claim", "rupture_signal", "phase",
        "source_card", "provenance",
    ],
    "briefs": [
        "id", "prime_movers", "tensions", "era_phase", "horizon_options",
        "question", "window", "trigger_conditions", "armed_fraction", "rank",
    ],
}


def _json_default(o: Any) -> Any:
    """``json.dumps`` default mirroring the KG dataset's coercions."""
    if isinstance(o, tuple):
        return list(o)
    if hasattr(o, "value"):  # StrEnum
        return o.value
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    raise TypeError(f"Unserializable type {type(o).__name__}: {o!r}")


def init_ledger_schema(db_path: str) -> None:
    """Create the three ledger tables in ``db_path`` (idempotent)."""
    p = Path(db_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(p))
    try:
        for ddl in LEDGER_DDL.values():
            conn.execute(ddl)
    finally:
        conn.close()


class LedgerTableDataset(AbstractDataset):
    """Kedro dataset backed by one derived ledger table inside the corpus DuckDB.

    ``_load`` returns ``list[dict]`` with JSON columns parsed back to Python.
    ``_save`` replaces the table's full contents (see module docstring).
    """

    def __init__(self, filepath: str, table: str) -> None:
        if table not in LEDGER_DDL:
            raise ValueError(
                f"Unknown ledger table {table!r}; expected one of "
                f"{sorted(LEDGER_DDL)}"
            )
        self._filepath = filepath
        self._table = table

    # ---------------------------------------------------------------- #

    def _ensure_schema(self) -> None:
        init_ledger_schema(self._filepath)

    def _columns(self, conn: duckdb.DuckDBPyConnection) -> list[str]:
        rows = conn.execute(f'PRAGMA table_info("{self._table}")').fetchall()
        return [r[1] for r in rows]  # (cid, name, type, notnull, dflt, pk)

    def _load(self) -> list[dict[str, Any]]:
        self._ensure_schema()
        conn = duckdb.connect(self._filepath)
        try:
            cols = self._columns(conn)
            json_cols = LEDGER_JSON_COLS.get(self._table, set())
            rows = conn.execute(f'SELECT * FROM "{self._table}"').fetchall()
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
        conn = duckdb.connect(self._filepath)
        try:
            # Full replace — the ledger is derived, so stale rows are wrong rows.
            conn.execute(f'DELETE FROM "{self._table}"')
            if not data:
                return

            cols = self._columns(conn)
            json_cols = LEDGER_JSON_COLS.get(self._table, set())
            col_list = ", ".join(f'"{c}"' for c in cols)
            placeholders = ", ".join(["?"] * len(cols))
            sql = f'INSERT INTO "{self._table}" ({col_list}) VALUES ({placeholders})'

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

    def _describe(self) -> dict[str, Any]:
        return {"filepath": self._filepath, "table": self._table}


__all__ = [
    "LEDGER_COLUMNS",
    "LEDGER_DDL",
    "LEDGER_JSON_COLS",
    "LedgerTableDataset",
    "init_ledger_schema",
]
