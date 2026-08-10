"""Judge calibration: measure drift before trusting a single score.

Both rubrics carry a calibration protocol (prediction §6, prophecy §6) whose
premise is that a v0.1 judge's numbers mean nothing until they are shown to be
*stable*. The harness implements the cheap, always-on half of that: a handful
of **anchor cells are judged twice**, and the spread between the replicas is
the round's drift reading.

Two signals come out of it:

``replica_drift``
    |score(replica 0) − score(replica n)| for the same run under the same
    rubric and model. This is judge variance, full stop — same input, same
    instructions, different sample.

``reported_gap``
    |harness-computed score − the score the model reported for itself|. The
    harness recomputes the aggregate from the dimensions, so a large gap means
    the model is not applying the weights it was given — a different, and
    quieter, failure than variance.

A round whose drift exceeds ``threshold`` is reported as **untrusted**: the
league table still prints, with the caveat attached, because a tournament that
silently swallows its own calibration failure is worse than one that shows it.
"""

from __future__ import annotations

from statistics import mean
from typing import Any, Iterable, Mapping, Sequence

from .cells import JudgeTask, Verdict

#: Default: how many distinct cells get a replica judgment.
DEFAULT_ANCHOR_COUNT = 1

#: Default: how many times each anchor is judged in total (2 = one replica).
DEFAULT_REPLICAS = 2

#: Prophecy rubric §2 uses 0.15 as the discrimination-test band; drift above
#: that would swamp the signal the band is meant to detect, so the default
#: trust threshold sits below it.
DEFAULT_DRIFT_THRESHOLD = 0.10


def select_anchors(
    tasks: Sequence[JudgeTask], *, count: int = DEFAULT_ANCHOR_COUNT
) -> list[JudgeTask]:
    """Pick the anchor tasks deterministically.

    Sorted by ``cell_id`` rather than sampled, so the same slate calibrates on
    the same cells every round and drift is comparable across rounds. One
    anchor per arm at most: replicating the same arm twice measures less than
    spreading the anchors across arms.
    """
    if count <= 0:
        return []
    seen: set[str] = set()
    anchors: list[JudgeTask] = []
    for task in sorted(tasks, key=lambda t: (t.arm_id, t.cell_id)):
        if task.replica != 0 or task.arm_id in seen:
            continue
        seen.add(task.arm_id)
        anchors.append(task)
        if len(anchors) >= count:
            break
    return anchors


def expand_with_replicas(
    tasks: Sequence[JudgeTask],
    *,
    anchor_count: int = DEFAULT_ANCHOR_COUNT,
    replicas: int = DEFAULT_REPLICAS,
) -> tuple[list[JudgeTask], list[str]]:
    """``(tasks + replica tasks, anchor cell ids)``.

    A replica differs from its anchor only in ``replica``, which is part of
    the judgment key — so it is a genuinely separate cache entry and a
    genuinely separate API call, not a cache hit dressed up as one.
    """
    anchors = select_anchors(tasks, count=anchor_count)
    extra: list[JudgeTask] = []
    for anchor in anchors:
        for index in range(1, max(1, int(replicas))):
            extra.append(anchor.model_copy(update={"replica": index}))
    return list(tasks) + extra, [anchor.cell_id for anchor in anchors]


def _by_run(verdicts: Iterable[Verdict]) -> dict[str, list[Verdict]]:
    grouped: dict[str, list[Verdict]] = {}
    for verdict in verdicts:
        if verdict.scored:
            grouped.setdefault(verdict.run_key, []).append(verdict)
    return grouped


def calibration_report(
    verdicts: Sequence[Verdict], *, threshold: float = DEFAULT_DRIFT_THRESHOLD
) -> dict[str, Any]:
    """The round's drift reading, ready for the manifest and the report."""
    pairs: list[dict[str, Any]] = []
    for run_key, group in sorted(_by_run(verdicts).items()):
        if len(group) < 2:
            continue
        group = sorted(group, key=lambda v: v.replica)
        scores = [v.score for v in group if v.score is not None]
        if len(scores) < 2:
            continue
        spread = max(scores) - min(scores)
        dimension_drift = {
            name: round(
                max(v.dimensions.get(name, 0.0) for v in group)
                - min(v.dimensions.get(name, 0.0) for v in group),
                4,
            )
            for name in sorted(group[0].dimensions)
        }
        pairs.append(
            {
                "run_key": run_key,
                "cell_id": group[0].cell_id,
                "arm_id": group[0].arm_id,
                "rubric_id": group[0].rubric_id,
                "scores": [round(s, 4) for s in scores],
                "replica_drift": round(spread, 4),
                "max_dimension_drift": (
                    round(max(dimension_drift.values()), 4) if dimension_drift else 0.0
                ),
                "dimension_drift": dimension_drift,
                "hard_fail_agreement": len({tuple(sorted(v.hard_fails)) for v in group})
                == 1,
            }
        )

    gaps = [
        abs(v.score - v.reported_score)
        for v in verdicts
        if v.scored and v.reported_score is not None
    ]
    drifts = [pair["replica_drift"] for pair in pairs]
    executed = bool(pairs)
    max_drift = max(drifts) if drifts else None
    return {
        "executed": executed,
        "threshold": threshold,
        "anchor_pairs": pairs,
        "anchor_count": len(pairs),
        "mean_replica_drift": round(mean(drifts), 4) if drifts else None,
        "max_replica_drift": round(max_drift, 4) if max_drift is not None else None,
        "mean_reported_gap": round(mean(gaps), 4) if gaps else None,
        "max_reported_gap": round(max(gaps), 4) if gaps else None,
        "trusted": bool(executed and max_drift is not None and max_drift <= threshold),
        "verdict": _verdict_line(executed, max_drift, threshold),
    }


def _verdict_line(executed: bool, max_drift: float | None, threshold: float) -> str:
    if not executed or max_drift is None:
        return (
            "NOT RUN — no anchor was judged twice, so no drift reading exists. "
            "Scores in this round are uncalibrated and must not be compared "
            "across rounds."
        )
    if max_drift <= threshold:
        return (
            f"PASS — worst replica drift {max_drift:.3f} <= threshold "
            f"{threshold:.3f}. Scores are stable enough to rank arms."
        )
    return (
        f"FAIL — worst replica drift {max_drift:.3f} > threshold "
        f"{threshold:.3f}. Rank differences smaller than the drift are noise; "
        "tighten the rubric wording (not the weights) and re-run."
    )


__all__ = [
    "DEFAULT_ANCHOR_COUNT",
    "DEFAULT_DRIFT_THRESHOLD",
    "DEFAULT_REPLICAS",
    "calibration_report",
    "expand_with_replicas",
    "select_anchors",
]
