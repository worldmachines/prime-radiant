"""Node bodies for the ``ledger`` pipeline (WS1).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §6 + §15.

Inputs are the KG tables the ingest pipeline already produces (``db_cards``,
``db_snapshots``), so the ledger is a *derived* corpus over the trunk rather
than a second reader of the raw YAML. That is what makes the determinism
invariant checkable: identical DuckDB in → identical ledger tables out.
"""

from __future__ import annotations

import json
from typing import Any

import pandas as pd

from prime_radiant.ledger import briefs as briefs_mod
from prime_radiant.ledger import prime_movers as pm_mod
from prime_radiant.ledger import tensions as tensions_mod
from prime_radiant.ledger.duckdb_io import LEDGER_COLUMNS, LEDGER_JSON_COLS


# --------------------------------------------------------------------------- #
# 1. Prime movers                                                              #
# --------------------------------------------------------------------------- #


def fit_prime_mover_series(
    snapshots: list[dict[str, Any]],
    params: dict[str, Any],
) -> tuple[list[pm_mod.SeriesFit], list[dict[str, Any]]]:
    """Fit one trajectory per (machine, variable). Returns ``(fits, skips)``.

    ``fits`` stays in memory — briefs need the per-series era/phase context that
    the aggregated table drops.
    """
    thresholds = (params or {}).get("trajectory") or {}
    restrict = bool((params or {}).get("restrict_to_registry", True))
    fits, skipped = pm_mod.fit_series(
        snapshots, thresholds=thresholds, restrict_to_registry=restrict
    )
    skips = [
        {
            "machine_id": s.machine_id,
            "var": s.var,
            "reason": s.reason,
            "n_points": s.n_points,
        }
        for s in skipped
    ]
    return fits, skips


def aggregate_prime_mover_rows(
    fits: list[pm_mod.SeriesFit],
) -> list[dict[str, Any]]:
    """Aggregate per-series fits into the shipped ``prime_movers`` rows."""
    return pm_mod.aggregate_prime_movers(fits)


# --------------------------------------------------------------------------- #
# 2. Tensions                                                                  #
# --------------------------------------------------------------------------- #


def parse_tension_headings(
    cards: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse every card's ``## Tensions`` section. Empty result is normal today."""
    rows, failures = tensions_mod.build_tensions(cards)
    return rows, [f.as_dict() for f in failures]


def mine_tension_candidates(
    cards: list[dict[str, Any]],
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Model pass over coupled headingless card pairs — **disabled by default**.

    With ``ledger.miner.enabled: false`` (the shipped default) this is a pure
    no-op returning empty lists, so the pipeline stays fully deterministic and
    needs no credentials. The orchestrator enables it once a reasoning adapter
    is wired.
    """
    miner = tensions_mod.build_miner(params or {})
    if miner is None:
        return [], []
    max_pairs = ((params or {}).get("miner") or {}).get("max_pairs")
    rows, failures = tensions_mod.mine_tensions(
        cards, miner=miner, max_pairs=max_pairs
    )
    return rows, [f.as_dict() for f in failures]


def merge_tension_rows(
    heading_rows: list[dict[str, Any]],
    mined_rows: list[dict[str, Any]],
    heading_failures: list[dict[str, Any]],
    mined_failures: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Combine authored and mined tensions, keeping provenance distinct.

    Authored rows win on id collision — a mined candidate never overwrites a
    human-authored heading.
    """
    by_id: dict[str, dict[str, Any]] = {}
    for row in heading_rows or []:
        by_id[row["id"]] = row
    for row in mined_rows or []:
        if row["id"] not in by_id:
            by_id[row["id"]] = row
    rows = [by_id[k] for k in sorted(by_id)]
    failures = list(heading_failures or []) + list(mined_failures or [])
    return rows, failures


# --------------------------------------------------------------------------- #
# 3. Briefs                                                                    #
# --------------------------------------------------------------------------- #


def assemble_briefs(
    prime_mover_rows: list[dict[str, Any]],
    fits: list[pm_mod.SeriesFit],
    tension_rows: list[dict[str, Any]],
    params: dict[str, Any],
) -> list[dict[str, Any]]:
    """Join prime movers × tensions × era context into standing briefs."""
    return briefs_mod.build_briefs(
        prime_mover_rows,
        fits,
        tension_rows,
        params=(params or {}).get("briefs") or {},
    )


# --------------------------------------------------------------------------- #
# 4. Parquet twins                                                             #
# --------------------------------------------------------------------------- #


def _to_frame(rows: list[dict[str, Any]], table: str) -> pd.DataFrame:
    """Rows → DataFrame in the shipped column order.

    List/dict columns are JSON-encoded so the parquet twin is a faithful,
    portable mirror of the DuckDB table (pyarrow cannot store heterogeneous
    nested objects, and the JSON text round-trips through any reader).
    """
    columns = LEDGER_COLUMNS[table]
    json_cols = LEDGER_JSON_COLS.get(table, set())
    records = []
    for row in rows or []:
        record = {}
        for col in columns:
            value = row.get(col)
            if col in json_cols and value is not None and not isinstance(value, str):
                value = json.dumps(value, sort_keys=False)
            record[col] = value
        records.append(record)
    return pd.DataFrame(records, columns=columns)


def prime_movers_parquet(rows: list[dict[str, Any]]) -> pd.DataFrame:
    return _to_frame(rows, "prime_movers")


def tensions_parquet(rows: list[dict[str, Any]]) -> pd.DataFrame:
    return _to_frame(rows, "tensions")


def briefs_parquet(rows: list[dict[str, Any]]) -> pd.DataFrame:
    return _to_frame(rows, "briefs")


def summarize_ledger(
    prime_mover_rows: list[dict[str, Any]],
    tension_rows: list[dict[str, Any]],
    brief_rows: list[dict[str, Any]],
    skips: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> dict[str, Any]:
    """Run manifest: row counts, class mix, per-era brief coverage.

    This is the artifact a reviewer reads to answer §6's done-when without
    opening DuckDB.
    """
    class_counts: dict[str, int] = {}
    for row in prime_mover_rows or []:
        cls = row.get("trajectory_class") or "unknown"
        class_counts[cls] = class_counts.get(cls, 0) + 1

    briefs_per_era: dict[str, int] = {}
    for row in brief_rows or []:
        era = str(row.get("era_phase") or "").split(":")[0] or "unknown"
        briefs_per_era[era] = briefs_per_era.get(era, 0) + 1

    provenance_counts: dict[str, int] = {}
    for row in tension_rows or []:
        p = row.get("provenance") or "unknown"
        provenance_counts[p] = provenance_counts.get(p, 0) + 1

    severity_counts: dict[str, int] = {}
    for f in failures or []:
        s = f.get("severity") or "unknown"
        severity_counts[s] = severity_counts.get(s, 0) + 1

    return {
        "prime_movers_rows": len(prime_mover_rows or []),
        "prime_movers_by_class": dict(sorted(class_counts.items())),
        "prime_movers_integrable_rows": sum(
            1 for r in prime_mover_rows or [] if r.get("integrable")
        ),
        "tensions_rows": len(tension_rows or []),
        "tensions_by_provenance": dict(sorted(provenance_counts.items())),
        "tension_parse_failures": len(failures or []),
        "tension_parse_failures_by_severity": dict(sorted(severity_counts.items())),
        "briefs_rows": len(brief_rows or []),
        "briefs_per_era": dict(sorted(briefs_per_era.items())),
        "series_skipped": len(skips or []),
    }
