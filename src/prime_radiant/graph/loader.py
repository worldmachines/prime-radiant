"""triples → pyarrow tables → LadybugDB.

The input is the ``triples`` dataset the ``ingest_cards`` pipeline's
``shred_to_triples`` node emits (persisted by ``conf/base/catalog_graph.yml``),
so the graph and the DuckDB store are built from ONE shred; nothing here
re-parses YAML.

Loading goes through parquet files in a temp dir and ``COPY <table> FROM
'<file>'`` rather than the DataFrame scan-by-variable-name path. Two reasons,
both recorded in the decision memo: (1) ``COPY ... FROM <pandas DataFrame>``
crashes with an internal ``UNREACHABLE_CODE`` assertion in ladybug 0.20.3
when a column uses pandas' nullable ``Int64`` dtype — and nullable years are
the normal case in this corpus; (2) the scan-by-name path inspects the
caller's frame for a variable of that name, which is fragile inside library
code. pyarrow tables with explicit nullable ``int64`` columns write clean
parquet and load without incident.
"""

from __future__ import annotations

import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any, Iterable

import pyarrow as pa
import pyarrow.parquet as pq

from .ddl import (
    DDL,
    DEFAULT_EXEMPT_KINDS,
    DEFAULT_EXEMPT_TOKENS,
    requires_co_liveness,
)

# --------------------------------------------------------------------------- #
# Row schemas (column order == DDL order; rel tables start with from/to)       #
# --------------------------------------------------------------------------- #

MACHINE_SCHEMA = pa.schema([
    ("id", pa.string()),
    ("name", pa.string()),
    ("parent_machine", pa.string()),
    ("phase_in_parent", pa.string()),
    ("t_emerge", pa.int64()),
    ("t_active_start", pa.int64()),
    ("t_active_end", pa.int64()),
    ("identity_lineage_id", pa.string()),
    ("is_stub", pa.bool_()),
])

COUPLES_TO_SCHEMA = pa.schema([
    ("from", pa.string()),
    ("to", pa.string()),
    ("coupling_id", pa.string()),
    ("kind", pa.string()),
    ("strength", pa.float64()),
    ("t_from", pa.int64()),
    ("t_to", pa.int64()),
    ("causal_kind", pa.string()),
    ("confidence", pa.float64()),
    ("relation_direction", pa.string()),
    ("co_liveness_required", pa.bool_()),
])

CROSS_ERA_COUPLES_TO_SCHEMA = pa.schema([
    ("from", pa.string()),
    ("to", pa.string()),
    ("coupling_id", pa.string()),
    ("kind", pa.string()),
    ("path_type", pa.string()),
    ("strength", pa.float64()),
    ("t_from", pa.int64()),
    ("t_to", pa.int64()),
    ("observable_signal", pa.string()),
    ("causal_kind", pa.string()),
    ("confidence", pa.float64()),
    ("relation_direction", pa.string()),
    ("co_liveness_required", pa.bool_()),
])

SUCCEEDS_SCHEMA = pa.schema([
    ("from", pa.string()),
    ("to", pa.string()),
    ("succession_type", pa.string()),
])

TABLE_SCHEMAS: dict[str, pa.Schema] = {
    "Machine": MACHINE_SCHEMA,
    "COUPLES_TO": COUPLES_TO_SCHEMA,
    "CROSS_ERA_COUPLES_TO": CROSS_ERA_COUPLES_TO_SCHEMA,
    "SUCCEEDS": SUCCEEDS_SCHEMA,
}


def _int(v: Any) -> int | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _float(v: Any) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _str(v: Any) -> str | None:
    if v is None:
        return None
    if hasattr(v, "value"):
        v = v.value
    return str(v)


# --------------------------------------------------------------------------- #
# triples → rows                                                               #
# --------------------------------------------------------------------------- #


def rows_from_triples(
    triples: Iterable[tuple],
    *,
    exempt_tokens: Iterable[str] = DEFAULT_EXEMPT_TOKENS,
    exempt_kinds: Iterable[str] = DEFAULT_EXEMPT_KINDS,
) -> dict[str, list[dict[str, Any]]]:
    """Fold the flat triple stream into one row list per graph table.

    A ``Machine`` row exists for every card (identified by its ``:hasName``
    triple — every card has a name) AND for every coupling / succession target
    that is not a card, flagged ``is_stub = true``. Stubs are what make the
    dangling-target check a one-line ``WHERE t.is_stub`` and keep every edge
    loadable (a rel table cannot reference a node that does not exist).
    """
    tokens = tuple(exempt_tokens)
    kinds = tuple(exempt_kinds)

    machines: dict[str, dict[str, Any]] = {}

    def machine(cid: str) -> dict[str, Any]:
        row = machines.get(cid)
        if row is None:
            row = {
                "id": cid,
                "name": None,
                "parent_machine": None,
                "phase_in_parent": None,
                "t_emerge": None,
                "t_active_start": None,
                "t_active_end": None,
                "identity_lineage_id": None,
                "is_stub": True,
            }
            machines[cid] = row
        return row

    couples: list[dict[str, Any]] = []
    cross: list[dict[str, Any]] = []
    succeeds: list[dict[str, Any]] = []

    for s, p, o, attrs in triples:
        attrs = attrs or {}
        if p == ":hasName":
            row = machine(s)
            row["name"] = _str(o)
            row["is_stub"] = False
        elif p == ":tEmerge":
            machine(s)["t_emerge"] = _int(o)
        elif p == ":tActiveStart":
            machine(s)["t_active_start"] = _int(o)
        elif p == ":tActiveEnd":
            machine(s)["t_active_end"] = _int(o)
        elif p == ":hasParentMachine":
            machine(s)["parent_machine"] = _str(attrs.get("value"))
        elif p == ":hasPhase":
            machine(s)["phase_in_parent"] = _str(attrs.get("value"))
        elif p == ":hasLineage":
            machine(s)["identity_lineage_id"] = _str(o)
        elif p == ":coupledTo":
            dst = _str(o)
            machine(dst)
            kind = _str(attrs.get("kind"))
            couples.append({
                "from": s,
                "to": dst,
                "coupling_id": _str(attrs.get("coupling_id")),
                "kind": kind,
                "strength": _float(attrs.get("strength")),
                "t_from": _int(attrs.get("t_from")),
                "t_to": _int(attrs.get("t_to")),
                "causal_kind": _str(attrs.get("causal_kind")),
                "confidence": _float(attrs.get("confidence")),
                "relation_direction": _str(attrs.get("relation_direction")),
                "co_liveness_required": requires_co_liveness(
                    kind, exempt_tokens=tokens, exempt_kinds=kinds
                ),
            })
        elif p == ":crossEraCoupledTo":
            dst = _str(o)
            machine(dst)
            kind = _str(attrs.get("kind"))
            cross.append({
                "from": s,
                "to": dst,
                "coupling_id": _str(attrs.get("coupling_id")),
                "kind": kind,
                "path_type": _str(attrs.get("path_type")),
                "strength": _float(attrs.get("strength")),
                "t_from": _int(attrs.get("t_from")),
                "t_to": _int(attrs.get("t_to")),
                "observable_signal": _str(attrs.get("observable_signal")),
                "causal_kind": _str(attrs.get("causal_kind")),
                "confidence": _float(attrs.get("confidence")),
                "relation_direction": _str(attrs.get("relation_direction")),
                "co_liveness_required": requires_co_liveness(
                    kind, exempt_tokens=tokens, exempt_kinds=kinds
                ),
            })
        elif p == ":succeeds":
            dst = _str(o)
            machine(dst)
            succeeds.append({
                "from": s,
                "to": dst,
                "succession_type": _str(attrs.get("succession_type")),
            })
        # Every other predicate (snapshots, state vars, tools, sources, ...)
        # stays in DuckDB; the pilot graph carries only what the constraint
        # suite reads.

    # A subject that only ever appeared as an edge source but never had a
    # :hasName (cannot happen for real cards) would still be a stub here; the
    # loop above already created it via machine(s) for literal predicates.
    return {
        "Machine": sorted(machines.values(), key=lambda r: r["id"]),
        "COUPLES_TO": couples,
        "CROSS_ERA_COUPLES_TO": cross,
        "SUCCEEDS": succeeds,
    }


# --------------------------------------------------------------------------- #
# Database lifecycle                                                           #
# --------------------------------------------------------------------------- #


def _reset_db_path(db_path: Path) -> None:
    """LadybugDB 0.20 stores the database as a single file plus a ``.wal``
    sidecar; older Kuzu-era builds used a directory. Remove either."""
    for p in (db_path, Path(str(db_path) + ".wal")):
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    db_path.parent.mkdir(parents=True, exist_ok=True)


def connect(db_path: str | os.PathLike, *, read_only: bool = True):
    """Open ``db_path`` and return ``(database, connection)``.

    The caller closes both (``conn.close(); db.close()``). Imported lazily so
    modules that only need :func:`rows_from_triples` never touch ladybug.
    """
    import ladybug  # noqa: WPS433 — lazy on purpose

    db = ladybug.Database(str(db_path), read_only=read_only)
    conn = ladybug.Connection(db)
    return db, conn


def build_graph(
    triples: Iterable[tuple],
    db_path: str | os.PathLike,
    *,
    exempt_tokens: Iterable[str] = DEFAULT_EXEMPT_TOKENS,
    exempt_kinds: Iterable[str] = DEFAULT_EXEMPT_KINDS,
) -> dict[str, Any]:
    """Rebuild the graph at ``db_path`` from scratch and return a manifest.

    Non-idempotent by design (like the DuckDB ingest): the existing file is
    deleted first, because the graph is fully derived and stale rows from a
    previous corpus state would be wrong rows.
    """
    import ladybug  # noqa: WPS433

    t0 = time.perf_counter()
    rows = rows_from_triples(
        triples, exempt_tokens=exempt_tokens, exempt_kinds=exempt_kinds
    )
    tables = {
        name: pa.Table.from_pylist(rows[name], schema=schema)
        for name, schema in TABLE_SCHEMAS.items()
    }
    t_rows = time.perf_counter()

    path = Path(db_path)
    _reset_db_path(path)
    db = ladybug.Database(str(path))
    conn = ladybug.Connection(db)
    try:
        for ddl in DDL:
            conn.execute(ddl)
        t_ddl = time.perf_counter()

        with tempfile.TemporaryDirectory(prefix="pr-graph-") as tmp:
            for name, table in tables.items():
                file = os.path.join(tmp, f"{name}.parquet")
                pq.write_table(table, file)
                conn.execute(f"COPY {name} FROM '{file}'")
        t_copy = time.perf_counter()

        counts = {
            name: conn.execute(
                f"MATCH ()-[r:{name}]->() RETURN count(r)"
                if name != "Machine"
                else "MATCH (m:Machine) RETURN count(m)"
            ).get_all()[0][0]
            for name in TABLE_SCHEMAS
        }
        stub_count = conn.execute(
            "MATCH (m:Machine) WHERE m.is_stub RETURN count(m)"
        ).get_all()[0][0]
    finally:
        conn.close()
        db.close()

    return {
        "db_path": str(path),
        "ladybug_version": ladybug.__version__,
        "counts": counts,
        "stub_machines": int(stub_count),
        "timing_s": {
            "rows_from_triples": round(t_rows - t0, 3),
            "ddl": round(t_ddl - t_rows, 3),
            "copy": round(t_copy - t_ddl, 3),
            "total": round(time.perf_counter() - t0, 3),
        },
    }


__all__ = [
    "TABLE_SCHEMAS",
    "build_graph",
    "connect",
    "rows_from_triples",
]
