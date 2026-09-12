"""Node bodies for the `autoresearch` pipeline — the WS5 tournament harness.

Decision E (plan §10) turned these six stubs from a prediction-only loop into
a **per-head eval harness**. The node *names* are unchanged so the DAG keeps
its identity; what each one does now is:

======================== =====================================================
node                     tournament role
======================== =====================================================
``select_holdout``       split the corpus at the pivot year: what was visible
                         then, and what the record says emerged after
``render_prompt_variants`` assemble the slate — derive questions from the
                         visible corpus, cross them with the arms
                         (head × register × path grammar)
``run_inference_batch``  run each cell through ``trunk.api.ask``, resumably
``expand_drafts``        expand runs into judge tasks, plus the calibration
                         replicas that make judge drift measurable
``score_predictions``    the Opus judge: one call per cell, strict JSON
``rank_variants``        league table + manifest + markdown report
======================== =====================================================

Each body is a thin adapter: parameter unpacking, model → JSON records, and
delegation to :mod:`prime_radiant.autoresearch.harness`. The logic lives there
so a round can also be driven from a script or a test with no Kedro session.

Testing seam: :data:`ASK_FN` and :data:`JUDGE_CALL` are module-level hooks. Set
them (a test monkeypatches them) and the nodes run against fakes with no
network; leave them ``None`` and the nodes build the real trunk call and the
real Anthropic judge from the parameters.
"""

from __future__ import annotations

from typing import Any, Callable, Mapping, Sequence

from ...autoresearch import harness
from ...autoresearch import report as report_mod
from ...autoresearch.cells import CellRun, JudgeTask, TournamentCell, Verdict, as_records
from ...autoresearch.league import to_dataframe

#: Injected ``ask``-alike. ``None`` → the real :func:`trunk.api.ask`.
ASK_FN: Callable[..., Any] | None = None

#: Injected judge callable. ``None`` → the real Anthropic Opus judge.
JUDGE_CALL: Any | None = None


def _cells(records: Sequence[Mapping[str, Any]]) -> list[TournamentCell]:
    return [TournamentCell.model_validate(dict(r)) for r in records or []]


def _runs(records: Sequence[Mapping[str, Any]]) -> list[CellRun]:
    return [CellRun.model_validate(dict(r)) for r in records or []]


def select_holdout(
    cards: Any, params: Mapping[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split the corpus at the pivot year.

    Returns ``(pre_pivot_subgraph, holdout_set)``: the machines a well-informed
    observer standing at the pivot could see, and the machines the record says
    emerged between the pivot and the target year. The first seeds the
    questions; the second is what the judge grades a hindcast against — it is
    never shown to a head.
    """
    return harness.step_holdout(cards, params)


def render_prompt_variants(
    pre_pivot_subgraph: Sequence[Mapping[str, Any]],
    holdout_set: Sequence[Mapping[str, Any]],
    params: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Assemble the slate: questions × arms → tournament cells.

    "Prompt variants" generalised: an arm is ``{head, register, grammar}``, and
    the grammar axis is plan §16.3's ontological-path comparison. The slate is
    the full experimental design — no availability or budget filtering happens
    here, so the same file records what was intended long after a round has run.
    """
    return as_records(harness.step_slate(pre_pivot_subgraph, holdout_set, params))


def run_inference_batch(
    prompt_variants: Sequence[Mapping[str, Any]], params: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """Run each cell through the trunk, resumably.

    Cells whose head is not built are skipped with the registry's own reason;
    cells past the run budget are deferred with their cache key already
    computed. Neither is an error — both are recorded outcomes.
    """
    return as_records(
        harness.step_run(_cells(prompt_variants), params, ask_fn=ASK_FN)
    )


def expand_drafts(
    raw_predictions: Sequence[Mapping[str, Any]],
    holdout_set: Sequence[Mapping[str, Any]],
    params: Mapping[str, Any],
) -> dict[str, Any]:
    """Expand runs into judge tasks, plus calibration replicas.

    Two things come out: one task per judgeable run (payload assembled, rubric
    resolved from the head), and a verdict already written for every run that
    cannot be judged, carrying the reason it could not. Anchor cells are then
    duplicated at ``replica=1`` so the round can measure its own judge drift
    before any score is trusted.
    """
    tasks, unjudged, anchors = harness.step_expand(
        _runs(raw_predictions), holdout_set, params
    )
    return {
        "tasks": as_records(tasks),
        "unjudged": as_records(unjudged),
        "anchor_cells": list(anchors),
    }


def score_predictions(
    expanded_drafts: Mapping[str, Any], params: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """Judge every task with Opus — one call per cell, strict JSON, one repair.

    Cached judgments are free; judgments past ``max_calls`` are deferred rather
    than dropped. The harness recomputes each weighted score from the returned
    dimensions instead of trusting the model's own aggregate.
    """
    tasks = [
        JudgeTask.model_validate(dict(r))
        for r in (expanded_drafts or {}).get("tasks", [])
    ]
    unjudged = [
        Verdict.model_validate(dict(r))
        for r in (expanded_drafts or {}).get("unjudged", [])
    ]
    verdicts = harness.step_judge(tasks, params, judge_call=JUDGE_CALL)
    return as_records(unjudged + verdicts)


def rank_variants(
    prediction_scores: Sequence[Mapping[str, Any]],
    prompt_variants: Sequence[Mapping[str, Any]],
    raw_predictions: Sequence[Mapping[str, Any]],
    expanded_drafts: Mapping[str, Any],
    params: Mapping[str, Any],
) -> tuple[Any, dict[str, Any], str]:
    """League table, manifest, and the round's markdown report.

    Ranks arms by mean score and rolls the arms up along each axis
    independently (head, register, path grammar) — the prophecy head's slate
    stays unsynthesised, and "which grammar wins" is answered from the same
    round rather than a separate one.
    """
    verdicts = [Verdict.model_validate(dict(r)) for r in prediction_scores or []]
    manifest = harness.build_manifest(
        cells=_cells(prompt_variants),
        runs=_runs(raw_predictions),
        verdicts=verdicts,
        params=params,
        anchors=list((expanded_drafts or {}).get("anchor_cells", [])),
    )
    return (
        to_dataframe(manifest["league_table"]),
        manifest,
        report_mod.render_report(manifest),
    )


__all__ = [
    "ASK_FN",
    "JUDGE_CALL",
    "expand_drafts",
    "rank_variants",
    "render_prompt_variants",
    "run_inference_batch",
    "score_predictions",
    "select_holdout",
]
