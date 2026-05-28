"""Citation tools — log structured reasoning claims to disk and return ack.

Every ``cite_*`` tool appends one JSON record per line to
``data/reasoning_traces/{trace_id}.jsonl`` and returns
``{"ack": True, "claim_id": "<uuid>"}``. Schema validation already happened
in :mod:`prime_radiant.tools.dispatcher`; here we only enforce semantic
checks that need the DuckDB connection (id resolution against ``cards`` /
``edges``).
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TRACE_DIR = Path("data/reasoning_traces")


def _trace_path(trace_id: str) -> Path:
    return TRACE_DIR / f"{trace_id}.jsonl"


def _append_claim(context, kind: str, payload: dict) -> dict:
    claim_id = str(uuid.uuid4())
    record = {
        "claim_id": claim_id,
        "kind": kind,
        "ts": datetime.now(timezone.utc).isoformat(),
        "ref_year": context.ref_year,
        **payload,
    }
    path = _trace_path(context.trace_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"ack": True, "claim_id": claim_id}


def _card_exists(conn, card_id: str) -> bool:
    try:
        row = conn.execute(
            "SELECT 1 FROM cards WHERE id = ? LIMIT 1", [card_id]
        ).fetchone()
    except Exception:  # noqa: BLE001 — table may not exist in test contexts
        return False
    return row is not None


def _coupling_exists(conn, src: str, dst: str, kind: str | None) -> bool:
    try:
        sql = (
            "SELECT 1 FROM edges WHERE src = ? AND dst = ? "
            "AND predicate IN (':coupledTo', ':crossEraCoupledTo')"
        )
        params: list[Any] = [src, dst]
        if kind:
            sql += " AND (kind = ? OR kind IS NULL)"
            params.append(kind)
        sql += " LIMIT 1"
        row = conn.execute(sql, params).fetchone()
    except Exception:  # noqa: BLE001
        return False
    return row is not None


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------


def cite_machine(context, *, id: str, year: int | None = None) -> dict:
    if not _card_exists(context.duckdb_conn, id):
        raise ValueError(f"cite_machine: unknown card id {id!r}")
    return _append_claim(context, "machine", {"id": id, "year": year})


def cite_coupling(
    context,
    *,
    src: str,
    dst: str,
    kind: str,
    year: int | None = None,
) -> dict:
    proposed = not _coupling_exists(context.duckdb_conn, src, dst, kind)
    return _append_claim(
        context,
        "coupling",
        {
            "src": src,
            "dst": dst,
            "kind": kind,
            "year": year,
            "proposed_edge": proposed,
        },
    )


def cite_signal(
    context,
    *,
    metric: str,
    card_id: str,
    value: float,
    year: int | None = None,
) -> dict:
    return _append_claim(
        context,
        "signal",
        {"metric": metric, "card_id": card_id, "value": value, "year": year},
    )


def cite_stress(context, *, kind: str, card_id: str) -> dict:
    return _append_claim(context, "stress", {"kind": kind, "card_id": card_id})


def cite_transition(context, *, src: str, dst: str, year: int) -> dict:
    return _append_claim(
        context, "transition", {"src": src, "dst": dst, "year": year}
    )


def cite_trace(context, *, card_id: str, phases: list) -> dict:
    return _append_claim(
        context, "trace", {"card_id": card_id, "phases": phases}
    )


def cite_diffusion(context, *, path: list, years: list) -> dict:
    if len(path) != len(years):
        raise ValueError(
            f"cite_diffusion: path/years length mismatch ({len(path)} vs {len(years)})"
        )
    # TODO: depends on prime_radiant/kg/temporal_walks.py from foundation
    # subagent — once that lands, validate temporal monotonicity and
    # reachability in the graph_emb_causal-induced reachability index.
    return _append_claim(
        context, "diffusion", {"path": path, "years": years, "path_validated": False}
    )
