"""The tournament, end to end — the same six steps the Kedro nodes run.

:func:`run_tournament` exists so a round can be driven from a script or a test
without a Kedro session, and so the pipeline nodes have exactly one
implementation to delegate to. The node boundaries and this function's steps
are the same boundaries; nothing here knows about the catalog.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from . import calibration as calib
from . import judge as judge_mod
from . import league, report, runner
from . import slate as slate_mod
from .cells import CellRun, JudgeTask, TournamentCell, Verdict


def corpus_manifest_hash(cards: Any, root: Path | str | None = None) -> str | None:
    """The corpus stamp every cell and cache key is anchored to.

    Prefers the digest artefact the embeddings pipeline writes (cheap, and it
    is the same stamp ``ask()`` reports on its results); falls back to building
    digests from the card rows so a freshly ingested corpus still stamps.
    """
    from ..trunk import config as trunk_config
    from ..trunk import digest as digest_mod

    base = Path(root) if root else trunk_config.project_root()
    _, jsonl_path = trunk_config.digest_paths(base)
    if jsonl_path.is_file():
        try:
            manifest, digests = digest_mod.load_jsonl(
                jsonl_path.read_text(encoding="utf-8")
            )
        except Exception:  # noqa: BLE001 — a corrupt digest falls back below
            manifest, digests = None, []
        if manifest and digests:
            return manifest
    rows = slate_mod._as_rows(cards)
    if not rows:
        return None
    try:
        digests = digest_mod.build_corpus_digest(rows)
    except Exception:  # noqa: BLE001
        return None
    return digest_mod.corpus_manifest_hash(digests) if digests else None


@dataclass
class TournamentResult:
    """Everything one round produced, in node order."""

    pre_pivot: list[dict[str, Any]] = field(default_factory=list)
    holdout: list[dict[str, Any]] = field(default_factory=list)
    slate: list[TournamentCell] = field(default_factory=list)
    runs: list[CellRun] = field(default_factory=list)
    tasks: list[JudgeTask] = field(default_factory=list)
    verdicts: list[Verdict] = field(default_factory=list)
    manifest: dict[str, Any] = field(default_factory=dict)
    report_md: str = ""

    @property
    def league_table(self) -> list[dict[str, Any]]:
        return list(self.manifest.get("league_table", []))


# --------------------------------------------------------------------------- #
# Steps                                                                        #
# --------------------------------------------------------------------------- #


def step_holdout(
    cards: Any, params: Mapping[str, Any], *, root: Path | str | None = None
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split the corpus at the pivot year and stamp both halves."""
    holdout_params = dict(params.get("holdout") or {})
    pivot_year = int(params.get("pivot_year", 1963))
    target_year = params.get("target_year")
    target_year = int(target_year) if target_year is not None else None

    visible, emerged = slate_mod.split_at_pivot(
        cards,
        pivot_year,
        target_year=target_year,
        eras=tuple(holdout_params.get("eras") or ("DM", "LM")),
    )
    stamp = corpus_manifest_hash(cards, root=root)
    pre = slate_mod.project(visible, max_rows=holdout_params.get("max_visible_rows"))
    post = slate_mod.project(emerged, max_rows=holdout_params.get("max_holdout_rows"))
    for row in pre:
        row["corpus_manifest_hash"] = stamp
    for row in post:
        row["corpus_manifest_hash"] = stamp
    return pre, post


def step_slate(
    pre_pivot: Sequence[Mapping[str, Any]],
    holdout: Sequence[Mapping[str, Any]],
    params: Mapping[str, Any],
) -> list[TournamentCell]:
    """Derive questions from the visible corpus and cross them with the arms."""
    slate_params = dict(params.get("slate") or {})
    pivot_year = int(params.get("pivot_year", 1963))
    target_year = params.get("target_year")
    target_year = int(target_year) if target_year is not None else None

    questions = slate_mod.derive_questions(
        pre_pivot,
        pivot_year=pivot_year,
        target_year=target_year,
        limit=int(slate_params.get("max_questions", 1)),
        template=slate_params.get("question_template"),
        min_currency=float(
            slate_params.get("min_subject_currency", slate_mod.DEFAULT_MIN_SUBJECT_CURRENCY)
        ),
        subject_eras=tuple(slate_params.get("subject_eras") or ()),
    )
    arms = slate_mod.normalise_arms(slate_params.get("arms") or [])
    stamp = next(
        (row.get("corpus_manifest_hash") for row in pre_pivot if row.get("corpus_manifest_hash")),
        None,
    )
    return slate_mod.build_slate(
        questions=questions,
        arms=arms,
        slate_id=str(slate_params.get("id") or "unnamed-slate"),
        pivot_year=pivot_year,
        target_year=target_year,
        ground_truth_ids=slate_mod.ground_truth_for(
            holdout, limit=int(slate_params.get("ground_truth_ids", 24))
        ),
        corpus_manifest_hash=stamp,
    )


def step_run(
    cells: Sequence[TournamentCell],
    params: Mapping[str, Any],
    *,
    ask_fn: Callable[..., Any] | None = None,
) -> list[CellRun]:
    return runner.run_slate(cells, run_params=dict(params.get("run") or {}), ask_fn=ask_fn)


def step_expand(
    runs: Sequence[CellRun],
    holdout: Sequence[Mapping[str, Any]],
    params: Mapping[str, Any],
    *,
    root: Path | str | None = None,
) -> tuple[list[JudgeTask], list[Verdict], list[str]]:
    """Build judge tasks, then add the calibration replicas."""
    judge_params = dict(params.get("judge") or {})
    calib_params = dict(params.get("calibration") or {})
    tasks, unjudged = judge_mod.build_tasks(
        runs,
        ground_truth=holdout,
        judge_model=str(judge_params.get("model") or judge_mod.DEFAULT_JUDGE_MODEL),
        root=root,
        answer_chars=int(judge_params.get("answer_chars", judge_mod.DEFAULT_ANSWER_CHARS)),
        ground_truth_rows=int(
            judge_params.get("ground_truth_rows", judge_mod.DEFAULT_GROUND_TRUTH_ROWS)
        ),
    )
    tasks, anchors = calib.expand_with_replicas(
        tasks,
        anchor_count=int(calib_params.get("anchor_count", calib.DEFAULT_ANCHOR_COUNT)),
        replicas=int(calib_params.get("replicas", calib.DEFAULT_REPLICAS)),
    )
    return tasks, unjudged, anchors


def step_judge(
    tasks: Sequence[JudgeTask],
    params: Mapping[str, Any],
    *,
    judge_call: judge_mod.JudgeCallable | None = None,
    root: Path | str | None = None,
) -> list[Verdict]:
    judge_params = dict(params.get("judge") or {})
    call = judge_call if judge_call is not None else judge_mod.build_judge(judge_params)
    return judge_mod.judge_tasks(tasks, call=call, params=judge_params, root=root)


def build_manifest(
    *,
    cells: Sequence[TournamentCell],
    runs: Sequence[CellRun],
    verdicts: Sequence[Verdict],
    params: Mapping[str, Any],
    anchors: Sequence[str] = (),
    run_id: str | None = None,
    root: Path | str | None = None,
) -> dict[str, Any]:
    """Assemble the manifest the report renders from."""
    from ..trunk import config as trunk_config

    calib_params = dict(params.get("calibration") or {})
    judge_params = dict(params.get("judge") or {})
    reasoning = trunk_config.reasoning_config(root)
    rows = league.league_rows(verdicts)
    runs_summary = league.run_summary(runs)
    judge_stats = league.judge_summary(verdicts)
    calibration = calib.calibration_report(
        verdicts,
        threshold=float(calib_params.get("drift_threshold", calib.DEFAULT_DRIFT_THRESHOLD)),
    )

    deferred_cells = sum(1 for r in runs if r.status == "deferred")
    deferred_judgments = sum(1 for v in verdicts if v.status == "deferred")
    runnable = sum(1 for r in runs if r.status in {"ok", "error", "deferred"})

    manifest: dict[str, Any] = {
        "run_id": run_id or uuid.uuid4().hex[:12],
        "harness_version": runner.HARNESS_VERSION,
        "reasoning_model": reasoning.get("model"),
        "reasoning_provider": reasoning.get("provider"),
        "judge_model": judge_params.get("model") or judge_mod.DEFAULT_JUDGE_MODEL,
        "slate": {
            "slate_id": cells[0].slate_id if cells else None,
            "fingerprint": slate_mod.slate_fingerprint(cells),
            "cells": len(cells),
            "arms": sorted({cell.arm_id for cell in cells}),
            "questions": sorted({cell.question for cell in cells}),
            "pivot_year": cells[0].pivot_year if cells else params.get("pivot_year"),
            "target_year": cells[0].target_year if cells else params.get("target_year"),
            "mode": cells[0].mode if cells else None,
            "corpus_manifest_hash": cells[0].corpus_manifest_hash if cells else None,
        },
        "head_availability": runner.head_availability(),
        "runs": runs_summary,
        "judging": judge_stats,
        "calibration": {**calibration, "anchor_cells": list(anchors)},
        "league_table": rows,
        "axis_rollups": league.axis_rollups(verdicts),
        "deferred": {"cells": deferred_cells, "judgments": deferred_judgments},
    }
    manifest["projection"] = _project_full_slate(
        runnable=runnable,
        runs_summary=runs_summary,
        judge_stats=judge_stats,
        deferred_cells=deferred_cells,
        deferred_judgments=deferred_judgments,
        calib_params=calib_params,
    )
    return manifest


def _project_full_slate(
    *,
    runnable: int,
    runs_summary: Mapping[str, Any],
    judge_stats: Mapping[str, Any],
    deferred_cells: int,
    deferred_judgments: int,
    calib_params: Mapping[str, Any],
) -> dict[str, Any]:
    """What finishing this slate would cost, from this round's measurements."""
    replicas = max(1, int(calib_params.get("replicas", calib.DEFAULT_REPLICAS)))
    anchors = int(calib_params.get("anchor_count", calib.DEFAULT_ANCHOR_COUNT))
    mean_seconds = runs_summary.get("mean_seconds_per_ok_run") or runs_summary.get(
        "mean_live_seconds"
    )
    return {
        "runnable_cells_in_slate": runnable,
        "cells_still_owed": deferred_cells,
        "judgments_still_owed": deferred_judgments,
        "judge_calls_for_full_slate": runnable + anchors * (replicas - 1),
        "measured_mean_seconds_per_head_run": mean_seconds,
        "projected_head_run_seconds_for_remainder": (
            round(mean_seconds * deferred_cells, 1) if mean_seconds else None
        ),
    }


def run_tournament(
    cards: Any,
    *,
    params: Mapping[str, Any],
    ask_fn: Callable[..., Any] | None = None,
    judge_call: judge_mod.JudgeCallable | None = None,
    root: Path | str | None = None,
    run_id: str | None = None,
) -> TournamentResult:
    """Run one tournament round in-process and return every artefact."""
    pre_pivot, holdout = step_holdout(cards, params, root=root)
    cells = step_slate(pre_pivot, holdout, params)
    runs = step_run(cells, params, ask_fn=ask_fn)
    tasks, unjudged, anchors = step_expand(runs, holdout, params, root=root)
    verdicts = list(unjudged) + step_judge(
        tasks, params, judge_call=judge_call, root=root
    )
    manifest = build_manifest(
        cells=cells,
        runs=runs,
        verdicts=verdicts,
        params=params,
        anchors=anchors,
        run_id=run_id,
        root=root,
    )
    return TournamentResult(
        pre_pivot=pre_pivot,
        holdout=holdout,
        slate=cells,
        runs=runs,
        tasks=tasks,
        verdicts=verdicts,
        manifest=manifest,
        report_md=report.render_report(manifest),
    )


__all__ = [
    "TournamentResult",
    "build_manifest",
    "corpus_manifest_hash",
    "run_tournament",
    "step_expand",
    "step_holdout",
    "step_judge",
    "step_run",
    "step_slate",
]
