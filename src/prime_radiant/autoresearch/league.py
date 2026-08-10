"""Verdicts → league table: one row per arm, plus per-axis rollups.

The league table's row key is the **arm** — ``head[/register]@grammar`` —
because that is what a tournament is comparing. The rollups then collapse the
arm along each axis separately, which is how the plan's two open questions get
answered from one round:

- *which head, and in which register* (plan §10's slate-not-consensus);
- *which ontological path "feels best"* (plan §16.3's ``path_grammar`` axis).

Calibration replicas (``replica > 0``) are excluded from every aggregate: they
exist to measure the judge, not to double-count a cell.

Cells that never scored are not dropped — they are counted by outcome, so a
league table always accounts for the whole slate and a head that is 100%
skipped is visible as such rather than absent.
"""

from __future__ import annotations

from statistics import mean, median
from typing import Any, Iterable, Sequence

from .cells import CellRun, Verdict

#: Both rubrics put the tournament-survival threshold at 0.5.
PASS_THRESHOLD = 0.5


def _scored(verdicts: Iterable[Verdict]) -> list[Verdict]:
    return [v for v in verdicts if v.replica == 0 and v.scored]


def _primary(verdicts: Iterable[Verdict]) -> list[Verdict]:
    return [v for v in verdicts if v.replica == 0]


def _summarise(group: Sequence[Verdict]) -> dict[str, Any]:
    scored = [v for v in group if v.scored]
    scores = [v.score for v in scored if v.score is not None]
    dimension_names = sorted({name for v in scored for name in v.dimensions})
    dimensions = {
        f"dim_{name}": round(
            mean([v.dimensions.get(name, 0.0) for v in scored]), 4
        )
        for name in dimension_names
    } if scored else {}
    outcomes: dict[str, int] = {}
    for verdict in group:
        outcomes[verdict.status] = outcomes.get(verdict.status, 0) + 1
    hard_fails: dict[str, int] = {}
    for verdict in scored:
        for code in verdict.hard_fails:
            hard_fails[code] = hard_fails.get(code, 0) + 1
    return {
        "cells": len(group),
        "scored": len(scored),
        "mean_score": round(mean(scores), 4) if scores else None,
        "median_score": round(median(scores), 4) if scores else None,
        "min_score": round(min(scores), 4) if scores else None,
        "max_score": round(max(scores), 4) if scores else None,
        "pass_rate": (
            round(sum(1 for s in scores if s >= PASS_THRESHOLD) / len(scores), 4)
            if scores
            else None
        ),
        "hard_fail_cells": sum(1 for v in scored if v.hard_fails),
        "hard_fail_codes": dict(sorted(hard_fails.items())),
        "outcomes": dict(sorted(outcomes.items())),
        **dimensions,
    }


def league_rows(verdicts: Sequence[Verdict]) -> list[dict[str, Any]]:
    """One row per arm, ranked: highest mean score first, unscored arms last."""
    grouped: dict[str, list[Verdict]] = {}
    for verdict in _primary(verdicts):
        grouped.setdefault(verdict.arm_id, []).append(verdict)

    rows: list[dict[str, Any]] = []
    for arm_id, group in grouped.items():
        head = group[0].head
        rows.append(
            {
                "arm_id": arm_id,
                "head": head,
                "register": group[0].register,
                "grammar": group[0].grammar or "digest",
                "rubric_id": group[0].rubric_id,
                **_summarise(group),
                "skip_reasons": sorted(
                    {v.skip_reason for v in group if v.skip_reason and not v.scored}
                ),
            }
        )
    rows.sort(
        key=lambda r: (
            r["mean_score"] is None,
            -(r["mean_score"] or 0.0),
            r["arm_id"],
        )
    )
    for rank, row in enumerate(rows, start=1):
        row["rank"] = rank if row["mean_score"] is not None else None
    return rows


def axis_rollups(verdicts: Sequence[Verdict]) -> dict[str, list[dict[str, Any]]]:
    """Collapse arms along each tournament axis independently."""
    axes = {
        "head": lambda v: v.head,
        "register": lambda v: v.register or "(none)",
        "grammar": lambda v: v.grammar or "digest",
    }
    out: dict[str, list[dict[str, Any]]] = {}
    primary = _primary(verdicts)
    for axis, key in axes.items():
        grouped: dict[str, list[Verdict]] = {}
        for verdict in primary:
            grouped.setdefault(str(key(verdict)), []).append(verdict)
        rows = [{axis: value, **_summarise(group)} for value, group in grouped.items()]
        rows.sort(
            key=lambda r: (r["mean_score"] is None, -(r["mean_score"] or 0.0), str(r[axis]))
        )
        out[axis] = rows
    return out


def run_summary(runs: Sequence[CellRun]) -> dict[str, Any]:
    """Where the slate's cells actually ended up, and what they cost."""
    counts: dict[str, int] = {}
    skip_reasons: dict[str, int] = {}
    for run in runs:
        counts[run.status] = counts.get(run.status, 0) + 1
        if run.skip_reason:
            code = run.skip_reason.split(":", 1)[0].strip()
            skip_reasons[code] = skip_reasons.get(code, 0) + 1
    live = [r for r in runs if r.status in {"ok", "error"} and not r.cached]
    durations = [r.duration_s for r in live if r.duration_s is not None]
    # Cached runs keep the duration of the call that produced them, so the
    # per-run cost estimate survives into rounds that spend nothing — which is
    # exactly the round you want to schedule the next slice from.
    measured = [r.duration_s for r in runs if r.status == "ok" and r.duration_s is not None]
    return {
        "cells": len(runs),
        "by_status": dict(sorted(counts.items())),
        "skip_reasons": dict(sorted(skip_reasons.items())),
        "live_calls": len(live),
        "cache_hits": sum(1 for r in runs if r.cached),
        "total_live_seconds": round(sum(durations), 2) if durations else 0.0,
        "mean_live_seconds": round(mean(durations), 2) if durations else None,
        "mean_seconds_per_ok_run": round(mean(measured), 2) if measured else None,
    }


def judge_summary(verdicts: Sequence[Verdict]) -> dict[str, Any]:
    """Judge-side accounting, including how much of the slate went unjudged."""
    counts: dict[str, int] = {}
    skip_reasons: dict[str, int] = {}
    for verdict in verdicts:
        counts[verdict.status] = counts.get(verdict.status, 0) + 1
        if verdict.skip_reason:
            code = verdict.skip_reason.split(":", 1)[0].strip()
            skip_reasons[code] = skip_reasons.get(code, 0) + 1
    live = [v for v in verdicts if v.status == "ok" and not v.cached]
    return {
        "judgments": len(verdicts),
        "by_status": dict(sorted(counts.items())),
        "live_calls": len(live),
        "cache_hits": sum(1 for v in verdicts if v.cached),
        "repairs": sum(1 for v in verdicts if v.repaired),
        "calibration_replicas": sum(1 for v in verdicts if v.replica > 0),
        "skip_reasons": dict(sorted(skip_reasons.items())),
    }


def to_dataframe(rows: Sequence[dict[str, Any]]):
    """League rows as a pandas DataFrame for the parquet artefact."""
    import pandas as pd

    if not rows:
        return pd.DataFrame(
            columns=["arm_id", "head", "register", "grammar", "rank", "mean_score"]
        )
    frame = pd.DataFrame(list(rows))
    # Parquet has no dict/list type that round-trips readably; JSON-encode the
    # two nested columns so the artefact stays portable.
    import json

    for column in ("hard_fail_codes", "outcomes", "skip_reasons"):
        if column in frame.columns:
            frame[column] = frame[column].map(
                lambda v: json.dumps(v, sort_keys=True, default=str)
            )
    return frame


__all__ = [
    "PASS_THRESHOLD",
    "axis_rollups",
    "judge_summary",
    "league_rows",
    "run_summary",
    "to_dataframe",
]
