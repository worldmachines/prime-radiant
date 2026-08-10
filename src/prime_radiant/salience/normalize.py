"""Harvest results → ``salience_series`` rows, scaled to be comparable (WS2).

Raw source values are not comparable in any direction. Wikipedia pageviews are
counts in the millions; Books ngrams are relative frequencies near 1e-7; GDELT
is a percentage of global coverage. And even inside one source, a machine with
a famous name outdraws an important one by two orders of magnitude, which says
more about the name than about the machine.

So each row carries the raw value plus two scalings, because there are two
different questions and one number cannot answer both:

``normalized`` — **shape**, linear, per (card, source, granularity) series:
    ``value / max(value in that series)``. Answers *when was this machine
    loudest, and by how much relative to its own peak?* This is the column the
    Divergence Ledger's irrelevance test and SalienceBench read: a collapse
    from 1.0 to 0.05 is a collapse whether the peak was 10k views or 10M.

``normalized_global`` — **magnitude**, logarithmic, per (source, granularity)
    across all cards: ``log1p(value) / log1p(max value in the source)``.
    Answers *how loud is this machine compared to the others?* Log because
    attention is heavy-tailed — linear scaling against a global max would
    flatten 95% of the corpus into the bottom tenth of the range and make the
    layer unreadable.

Both are undefined for an all-zero series; those rows get ``0.0`` and the
series is reported as a gap rather than silently occupying the floor of the
scale.
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Iterable, Mapping, Sequence

from prime_radiant.salience.harvest import STATUS_OK, HarvestResult

#: Column order as shipped — also the parquet twin's order.
SERIES_COLUMNS: list[str] = [
    "term_set_id",
    "card_id",
    "source",
    "granularity",
    "period",
    "year",
    "month",
    "term",
    "value",
    "normalized",
    "normalized_global",
    "harvested_at",
    "request_fingerprint",
]


def split_period(period: str) -> tuple[int | None, int | None]:
    """``'2015-07'`` → ``(2015, 7)``; ``'2015'`` → ``(2015, None)``.

    A decade period (``'1960s'``) yields its first year and no month, so
    ``year`` is always sortable regardless of granularity.
    """
    p = str(period or "").strip()
    if not p:
        return None, None
    if p.endswith("s") and p[:-1].isdigit():
        return int(p[:-1]), None
    head, _, tail = p.partition("-")
    if not head.isdigit():
        return None, None
    year = int(head)
    month = int(tail) if tail.isdigit() else None
    return year, month


def decade_of(year: int | None) -> int | None:
    return None if year is None else (int(year) // 10) * 10


def _series_key(result: HarvestResult) -> tuple[str, str, str, str]:
    return (result.card_id, result.source, result.granularity, result.term_set_id)


def build_series_rows(
    results: Iterable[HarvestResult],
    *,
    params: Mapping[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Scale every successful harvest into ``salience_series`` rows.

    Returns ``(rows, stats)``. Rows are sorted by
    ``(card_id, source, granularity, period)`` so the table and its parquet
    twin are byte-stable across runs — the whole point of caching
    ``harvested_at`` on the result rather than stamping it here.

    One series per (card, source, granularity, term set): results arrive in
    plan order and the harvest loop stops a source at its first success, so
    **first wins** is the best-ranked surface form. Merging a second title's
    counts into the same series would invent a machine nobody looked at.
    """
    p = dict(params or {})
    min_points = int(p.get("min_points", 2))
    ok = [r for r in results or [] if r.status == STATUS_OK and r.points]

    chosen: dict[tuple[str, str, str, str], HarvestResult] = {}
    for result in ok:
        chosen.setdefault(_series_key(result), result)

    # Global maxima, per (source, granularity), for the magnitude scaling.
    source_max: dict[tuple[str, str], float] = defaultdict(float)
    for result in chosen.values():
        for point in result.points:
            k = (result.source, result.granularity)
            if point.value > source_max[k]:
                source_max[k] = point.value

    rows: list[dict[str, Any]] = []
    dropped_short = 0
    for result in chosen.values():
        if len(result.points) < min_points:
            dropped_short += 1
            continue
        peak = max((pt.value for pt in result.points), default=0.0)
        gmax = source_max.get((result.source, result.granularity), 0.0)
        log_gmax = math.log1p(gmax) if gmax > 0 else 0.0
        for point in result.points:
            year, month = split_period(point.period)
            rows.append(
                {
                    "term_set_id": result.term_set_id,
                    "card_id": result.card_id,
                    "source": result.source,
                    "granularity": result.granularity,
                    "period": point.period,
                    "year": year,
                    "month": month,
                    "term": result.term,
                    "value": float(point.value),
                    "normalized": (point.value / peak) if peak > 0 else 0.0,
                    "normalized_global": (
                        math.log1p(point.value) / log_gmax if log_gmax > 0 else 0.0
                    ),
                    "harvested_at": result.harvested_at,
                    "request_fingerprint": result.request_fingerprint,
                }
            )

    rows.sort(
        key=lambda r: (
            r["card_id"],
            r["source"],
            r["granularity"],
            r["period"],
        )
    )
    stats = {
        "series": len(chosen) - dropped_short,
        "rows": len(rows),
        "cards": len({r["card_id"] for r in rows}),
        "sources": sorted({r["source"] for r in rows}),
        "dropped_short_series": dropped_short,
        "min_points": min_points,
        "source_max": {f"{s}/{g}": v for (s, g), v in sorted(source_max.items())},
    }
    return rows, stats


def to_yearly(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Roll monthly rows up to years by **mean**, not sum.

    Mean, because the window's first and last years are partial (pageviews
    start 2015-07 and the harvest ends mid-year). Summing would draw a fake
    trough at both ends of every single series in the corpus.
    """
    buckets: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    norm_buckets: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for row in rows or []:
        year = row.get("year")
        if year is None:
            continue
        key = (row["card_id"], row["source"], row["term_set_id"], int(year))
        buckets[key].append(float(row.get("value") or 0.0))
        norm_buckets[key].append(float(row.get("normalized") or 0.0))
    out = [
        {
            "card_id": card_id,
            "source": source,
            "term_set_id": term_set_id,
            "year": year,
            "value": sum(values) / len(values),
            "normalized": sum(norm_buckets[(card_id, source, term_set_id, year)])
            / len(norm_buckets[(card_id, source, term_set_id, year)]),
            "n_periods": len(values),
        }
        for (card_id, source, term_set_id, year), values in buckets.items()
    ]
    out.sort(key=lambda r: (r["card_id"], r["source"], r["year"]))
    return out


def to_atlas_series(
    rows: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Emit the Atlas ``series.json`` shape, one entry per (card, source).

    ``docs/ATLAS_DATA_CONTRACT.md`` defines a series as
    ``{"var", "machine", "points": [[year, value, norm], …]}`` sorted by year,
    with ``norm`` in [0,1] or null. Salience fits that contract exactly with
    ``var = "salience:<source>"``, so the exporter could adopt this file as a
    new layer without a contract change — which is why this function exists
    here rather than a shape of its own invention.

    The exporter is **not** edited by this workstream; this is the input it
    would read.
    """
    yearly = to_yearly(rows)
    grouped: dict[tuple[str, str], list[list[Any]]] = defaultdict(list)
    for row in yearly:
        grouped[(row["source"], row["card_id"])].append(
            [int(row["year"]), round(float(row["value"]), 3), round(float(row["normalized"]), 4)]
        )
    out = [
        {
            "var": f"salience:{source}",
            "machine": card_id,
            "points": sorted(points, key=lambda pt: pt[0]),
        }
        for (source, card_id), points in grouped.items()
        if len(points) >= 2
    ]
    out.sort(key=lambda entry: (entry["var"], entry["machine"]))
    return out


__all__ = [
    "SERIES_COLUMNS",
    "build_series_rows",
    "decade_of",
    "split_period",
    "to_atlas_series",
    "to_yearly",
]
