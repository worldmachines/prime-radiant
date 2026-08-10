"""Node bodies for the ``salience`` pipeline (WS2).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §7.

The input is ``db_cards`` — the KG table the ingest pipeline already produces —
for the same reason the ledger reads it rather than the raw YAML: the corpus
DuckDB is the trunk's contract, and a second reader of the YAML would be a
second definition of what a card is.

Exactly one node reaches the network (``harvest_salience``), and it does so
through the transport seam, budget-bounded and cache-first. Every other node is
a pure function, which is why the tests can drive the whole pipeline offline.
"""

from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

import pandas as pd

from prime_radiant.salience import bench as bench_mod
from prime_radiant.salience import normalize as normalize_mod
from prime_radiant.salience import report as report_mod
from prime_radiant.salience.harvest import (
    Budget,
    HarvestCache,
    HarvestResult,
    RequestsTransport,
    run_harvest,
)
from prime_radiant.salience.select import select_cards
from prime_radiant.salience.sources import build_harvesters
from prime_radiant.salience.terms import TermSet, derive_term_sets

DEFAULT_CACHE_PATH = "data/05_model_input/salience/harvest_cache.jsonl"


# --------------------------------------------------------------------------- #
# 1. Terms                                                                     #
# --------------------------------------------------------------------------- #


def derive_terms(
    cards: list[dict[str, Any]],
    params: dict[str, Any],
) -> list[dict[str, Any]]:
    """Card rows → one serialized term set per card (deterministic, offline)."""
    term_sets = derive_term_sets(cards, params=(params or {}).get("terms") or {})
    return [ts.as_dict() for ts in term_sets]


# --------------------------------------------------------------------------- #
# 2. Harvest                                                                   #
# --------------------------------------------------------------------------- #


def harvest_salience(
    term_set_dicts: list[dict[str, Any]],
    cards: list[dict[str, Any]],
    bench_fixture: dict[str, Any] | None,
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Spend the request budget, cache-first. Returns ``(results, log)``.

    The bench fixture is an input here rather than only at scoring time so its
    cards can be given budget priority — a run that harvests everything except
    the cases it is scored on would report a hit rate of nothing.
    """
    p = dict(params or {})
    harvest_cfg = dict(p.get("harvest") or {})
    term_sets = [TermSet.from_dict(d) for d in term_set_dicts or []]

    priority = [
        str(case.get("card_id"))
        for case in ((bench_fixture or {}).get("cases") or [])
        if case.get("card_id")
    ]
    selected = select_cards(
        term_sets,
        cards or [],
        max_cards=int(harvest_cfg.get("max_cards", 20)),
        priority_ids=priority,
        prefer=str(harvest_cfg.get("prefer", "recent_active")),
    )

    transport_cfg = dict(harvest_cfg.get("transport") or {})
    transport = RequestsTransport(
        user_agent=str(
            transport_cfg.get("user_agent")
            or "PrimeRadiant-SalienceObservatory/0.1 (research; contact: repo owner)"
        ),
        min_interval_s=float(transport_cfg.get("min_interval_s", 1.0)),
        timeout_s=float(transport_cfg.get("timeout_s", 30.0)),
        max_attempts=int(transport_cfg.get("max_attempts", 5)),
        backoff_base_s=float(transport_cfg.get("backoff_base_s", 2.0)),
        backoff_max_s=float(transport_cfg.get("backoff_max_s", 60.0)),
    )
    harvesters, disabled = build_harvesters(p, transport=transport)

    cache = HarvestCache(harvest_cfg.get("cache_path") or DEFAULT_CACHE_PATH).load()
    budget = Budget(max_requests=int(harvest_cfg.get("max_requests", 40)))

    mode = str(harvest_cfg.get("mode", "live"))
    if mode == "cached_only":
        budget = Budget(max_requests=0)
    elif mode == "off":
        selected = []

    results, log = run_harvest(
        selected,
        harvesters,
        cache=cache,
        budget=budget,
        params=p,
    )
    log["mode"] = mode
    log["selected_cards"] = [ts.card_id for ts in selected]
    log["disabled_sources"] = disabled
    return [r.as_dict() for r in results], log


# --------------------------------------------------------------------------- #
# 3. Normalize                                                                 #
# --------------------------------------------------------------------------- #


def normalize_salience(
    result_dicts: list[dict[str, Any]],
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Scale harvested points into ``salience_series`` rows."""
    results = [HarvestResult.from_dict(d) for d in result_dicts or []]
    return normalize_mod.build_series_rows(
        results, params=(params or {}).get("normalize") or {}
    )


# --------------------------------------------------------------------------- #
# 4. Write                                                                     #
# --------------------------------------------------------------------------- #


def write_series(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Identity node whose output is the DuckDB-backed ``salience_series``."""
    return list(rows or [])


def write_term_rows(term_set_dicts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Term sets → the ``salience_terms`` companion table (JSON-encoded lists)."""
    return [
        {
            "term_set_id": d.get("term_set_id"),
            "card_id": d.get("card_id"),
            "rules_version": d.get("rules_version"),
            "terms": json.dumps(d.get("terms") or [], ensure_ascii=False),
            "title_candidates": json.dumps(
                d.get("title_candidates") or [], ensure_ascii=False
            ),
        }
        for d in term_set_dicts or []
    ]


def series_parquet(rows: list[dict[str, Any]]) -> pd.DataFrame:
    """Portable twin of the table, read back from DuckDB (round-trip check)."""
    df = pd.DataFrame(rows or [], columns=normalize_mod.SERIES_COLUMNS)
    return df[normalize_mod.SERIES_COLUMNS]


def atlas_series(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Emit the Atlas ``series.json`` shape so the exporter could adopt it as-is.

    Not wired into ``scripts/export_atlas.py`` — that file belongs to another
    workstream. This is the input it would read, in the shape its contract
    already defines (`docs/ATLAS_DATA_CONTRACT.md`).
    """
    return normalize_mod.to_atlas_series(rows or [])


# --------------------------------------------------------------------------- #
# 5. Bench + report                                                            #
# --------------------------------------------------------------------------- #


def run_saliencebench(
    rows: list[dict[str, Any]],
    fixture: dict[str, Any] | None,
) -> dict[str, Any]:
    """Score the fixture's peak-decade expectations against the harvested rows."""
    if not fixture:
        return {}
    return bench_mod.score_bench(rows or [], fixture)


def salience_report(
    term_set_dicts: list[dict[str, Any]],
    result_dicts: list[dict[str, Any]],
    rows: list[dict[str, Any]],
    harvest_log: dict[str, Any],
    series_stats: dict[str, Any],
    bench_results: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, dict[str, Any]]:
    """Render the run report and its machine-readable manifest."""
    selected: Sequence[str] = (harvest_log or {}).get("selected_cards") or []
    disabled: Sequence[Mapping[str, Any]] = (harvest_log or {}).get(
        "disabled_sources"
    ) or []
    manifest = report_mod.build_manifest(
        term_sets=term_set_dicts or [],
        selected=selected,
        harvest_log=harvest_log or {},
        series_stats=series_stats or {},
        bench=bench_results or None,
        disabled_sources=disabled,
        params=params or {},
    )
    md = report_mod.render_report(
        term_sets=term_set_dicts or [],
        selected=selected,
        results=result_dicts or [],
        rows=rows or [],
        harvest_log=harvest_log or {},
        series_stats=series_stats or {},
        bench=bench_results or None,
        disabled_sources=disabled,
        manifest=manifest,
        top_n=int(((params or {}).get("report") or {}).get("top_movers", 10)),
    )
    return md, manifest


__all__ = [
    "atlas_series",
    "derive_terms",
    "harvest_salience",
    "normalize_salience",
    "run_saliencebench",
    "salience_report",
    "series_parquet",
    "write_series",
    "write_term_rows",
]
