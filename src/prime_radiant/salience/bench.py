"""SalienceBench v0 — does a harvested arc peak where it should? (WS2, plan §7)

The plan's full SalienceBench is a forecasting benchmark: given the concept
vocabulary at year Y, predict the salience distribution at Y+N. That needs the
century-scale sources, which are the ones behind the licensing gate. v0 is the
part that can be scored **today**, and it is deliberately the smallest useful
check:

    For a hand-picked set of cards with an obvious salience arc, does the
    harvested series peak in the decade a reader would expect?

Small, but not trivial. It is an end-to-end check of the whole workstream at
once — term derivation picked a surface form the public record recognizes, the
harvester got the right article, the normalizer kept the shape — and any of
those breaking moves the peak.

Three design commitments keep it honest:

* **Expectations live in a fixture, never in code.** ``benchmarks/
  saliencebench/expectations_v0.yaml`` carries each case's expected decade and
  the *rationale* for it. Written before the harvest ran; a miss is a finding
  to explain, not a number to adjust.
* **Unresolvable cases are excluded and named.** The live window (2015-07
  onwards) can only distinguish the 2010s from the 2020s. A case expecting an
  earlier peak is not scored as a miss — it is reported as out of window, and
  it becomes scorable the day a century-scale source is enabled.
* **Cases with no series are ``no_data``, not misses.** A 404 on every title
  candidate is a term-derivation finding, reported separately from accuracy.

Two numbers travel with the hit rate so it cannot be quoted alone:

``majority_baseline``
    The score of always answering the most common expected decade. Computed,
    not asserted. A hit rate at or below it demonstrates nothing, and with a
    2015-floor source most cases expect the same decade — so the baseline is
    high by construction and the comparison is the honest headline.

``decade_means`` / ``trend`` (per case, non-scoring)
    The peak is a max over months, so one news spike outranks a decade-long
    plateau. Two of the first live run's four misses were exactly that: cards
    whose attention *declines* monotonically in yearly means still peaked in
    the later decade on the strength of a single 2023 month. Reporting the
    per-decade mean and the direction of travel next to the peak makes that
    visible in every run instead of requiring someone to go and look.

That gap between "peaked in" and "mattered in" is a real property of pageviews
— they measure lookup demand, which is event-driven, not sustained presence.
Naming it here is cheaper than discovering it again.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Iterable, Mapping, Sequence

from prime_radiant.salience.normalize import decade_of, split_period

STATUS_HIT = "hit"
STATUS_MISS = "miss"
STATUS_NO_DATA = "no_data"
STATUS_OUT_OF_WINDOW = "out_of_window"


def _window_decades(rows: Sequence[Mapping[str, Any]]) -> set[int]:
    out: set[int] = set()
    for row in rows:
        d = decade_of(row.get("year"))
        if d is not None:
            out.add(d)
    return out


def decade_means(rows: Sequence[Mapping[str, Any]]) -> dict[int, float]:
    """Mean raw value per decade — the trend statistic beside the peak."""
    buckets: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        d = decade_of(row.get("year"))
        if d is not None:
            buckets[d].append(float(row.get("value") or 0.0))
    return {d: sum(v) / len(v) for d, v in sorted(buckets.items())}


def _trend(rows: Sequence[Mapping[str, Any]]) -> str | None:
    """Direction of travel across the series' own midpoint."""
    ordered = sorted(rows, key=lambda r: str(r.get("period")))
    if len(ordered) < 4:
        return None
    mid = len(ordered) // 2
    first = [float(r.get("value") or 0.0) for r in ordered[:mid]]
    second = [float(r.get("value") or 0.0) for r in ordered[mid:]]
    a, b = sum(first) / len(first), sum(second) / len(second)
    if a == 0:
        return "rising" if b > 0 else "flat"
    ratio = b / a
    if ratio > 1.1:
        return "rising"
    if ratio < 0.9:
        return "falling"
    return "flat"


def score_bench(
    series_rows: Iterable[Mapping[str, Any]],
    fixture: Mapping[str, Any],
) -> dict[str, Any]:
    """Score every fixture case against the harvested series.

    Returns a dict with ``cases`` (one record each, always in fixture order),
    ``hit_rate`` over the scored subset, and the counts behind it. The peak is
    the period with the largest raw value; ties go to the **earliest** period,
    so a flat series reads as peaking early rather than at whichever month the
    harvest happened to end on.
    """
    source = str(fixture.get("source") or "wikipedia_pageviews")
    by_card: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for row in series_rows or []:
        if str(row.get("source")) == source:
            by_card[str(row.get("card_id"))].append(row)

    covered = _window_decades([r for rows in by_card.values() for r in rows])

    cases: list[dict[str, Any]] = []
    for case in fixture.get("cases") or []:
        card_id = str(case.get("card_id") or "")
        expected = case.get("expected_peak_decade")
        expected = int(expected) if expected is not None else None
        record: dict[str, Any] = {
            "card_id": card_id,
            "label": case.get("label") or card_id,
            "expected_peak_decade": expected,
            "rationale": case.get("rationale"),
            "status": STATUS_NO_DATA,
            "peak_period": None,
            "peak_decade": None,
            "peak_value": None,
            "term": None,
            "n_points": 0,
        }
        rows = by_card.get(card_id) or []
        if rows:
            peak = max(
                rows,
                key=lambda r: (float(r.get("value") or 0.0),
                               -_period_rank(r.get("period"))),
            )
            year, _ = split_period(str(peak.get("period") or ""))
            means = decade_means(rows)
            record.update(
                peak_period=peak.get("period"),
                peak_decade=decade_of(year),
                peak_value=float(peak.get("value") or 0.0),
                term=peak.get("term"),
                n_points=len(rows),
                # Non-scoring diagnostics: where the *mass* is, versus where
                # the single largest month is.
                decade_means={str(d): round(v, 1) for d, v in means.items()},
                mean_peak_decade=(
                    max(means, key=lambda d: means[d]) if means else None
                ),
                trend=_trend(rows),
            )
            if expected is not None and expected not in covered:
                record["status"] = STATUS_OUT_OF_WINDOW
                record["detail"] = (
                    f"expected decade {expected}s is outside the harvested "
                    f"window ({sorted(covered)}); not scorable until a "
                    f"century-scale source is enabled"
                )
            elif record["peak_decade"] == expected:
                record["status"] = STATUS_HIT
            else:
                record["status"] = STATUS_MISS
        else:
            record["detail"] = (
                "no series for this card — every title candidate missed, or the "
                "card was outside the harvest budget"
            )
        cases.append(record)

    hits = sum(1 for c in cases if c["status"] == STATUS_HIT)
    misses = sum(1 for c in cases if c["status"] == STATUS_MISS)
    scored = hits + misses

    # What "always answer the most common expected decade" would score on the
    # same scored subset. Computed, so it cannot drift away from the fixture.
    scored_expectations = [
        c["expected_peak_decade"]
        for c in cases
        if c["status"] in (STATUS_HIT, STATUS_MISS)
        and c["expected_peak_decade"] is not None
    ]
    majority_baseline = None
    if scored_expectations:
        counts = Counter(scored_expectations)
        majority_baseline = counts.most_common(1)[0][1] / len(scored_expectations)

    # How often the peak month and the decade holding the most attention
    # disagree — the "spike vs plateau" failure mode, counted.
    peak_trend_disagreements = sum(
        1
        for c in cases
        if c.get("mean_peak_decade") is not None
        and c.get("peak_decade") is not None
        and c["mean_peak_decade"] != c["peak_decade"]
    )

    return {
        "version": fixture.get("version", "v0"),
        "task": fixture.get("task", "peak_decade"),
        "source": source,
        "window_decades": sorted(covered),
        "n_cases": len(cases),
        "scored": scored,
        "hits": hits,
        "misses": misses,
        "no_data": sum(1 for c in cases if c["status"] == STATUS_NO_DATA),
        "out_of_window": sum(
            1 for c in cases if c["status"] == STATUS_OUT_OF_WINDOW
        ),
        "hit_rate": (hits / scored) if scored else None,
        "majority_baseline": majority_baseline,
        "beats_majority_baseline": (
            None
            if majority_baseline is None or not scored
            else (hits / scored) > majority_baseline
        ),
        "peak_trend_disagreements": peak_trend_disagreements,
        "cases": cases,
    }


def _period_rank(period: Any) -> int:
    """Sortable integer for a period string, for the earliest-wins tie-break."""
    year, month = split_period(str(period or ""))
    if year is None:
        return 0
    return year * 100 + (month or 0)


__all__ = [
    "STATUS_HIT",
    "STATUS_MISS",
    "STATUS_NO_DATA",
    "STATUS_OUT_OF_WINDOW",
    "decade_means",
    "score_bench",
]
