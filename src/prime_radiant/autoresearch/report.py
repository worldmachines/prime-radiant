"""The round's markdown artefact — league table, calibration, and what it cost.

Written for a reader deciding *what to run next*, so it leads with the two
things that decide that: the calibration verdict (are these scores worth
reading at all?) and the league table (which arm won). Cost and deferrals come
last, as the scheduling input.

Deliberately timestamp-free apart from one explicit `run_id`, so two rounds
over the same corpus with the same slate produce an identical file and a diff
between rounds shows only what actually changed.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

_MISSING = "—"


def _fmt(value: Any, digits: int = 3) -> str:
    if value is None:
        return _MISSING
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    if not rows:
        return "_(no rows)_\n"
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_fmt(cell) for cell in row) + " |")
    return "\n".join(lines) + "\n"


def render_report(manifest: Mapping[str, Any]) -> str:
    """Render the tournament manifest as the round's markdown report."""
    slate = manifest.get("slate", {})
    calibration = manifest.get("calibration", {})
    league = manifest.get("league_table", [])
    rollups = manifest.get("axis_rollups", {})
    runs = manifest.get("runs", {})
    judging = manifest.get("judging", {})
    heads = manifest.get("head_availability", {})

    out: list[str] = []
    out.append(f"# Tournament round — `{slate.get('slate_id', 'unnamed')}`\n")
    out.append(
        f"- run id: `{manifest.get('run_id', _MISSING)}`\n"
        f"- slate fingerprint: `{slate.get('fingerprint', _MISSING)}`\n"
        f"- corpus manifest: `{slate.get('corpus_manifest_hash', _MISSING)}`\n"
        f"- pivot → target: **{slate.get('pivot_year', _MISSING)} → "
        f"{slate.get('target_year', _MISSING)}** ({slate.get('mode', _MISSING)})\n"
        f"- reasoning model: `{manifest.get('reasoning_model', _MISSING)}` · "
        f"judge model: `{manifest.get('judge_model', _MISSING)}`\n"
        f"- harness: `{manifest.get('harness_version', _MISSING)}`\n"
    )

    out.append("\n## 1. Judge calibration\n")
    out.append(f"**{calibration.get('verdict', 'NOT RUN')}**\n\n")
    out.append(
        _table(
            ["anchor cell", "arm", "scores", "replica drift", "worst dim drift", "hard fails agree"],
            [
                [
                    pair.get("cell_id"),
                    pair.get("arm_id"),
                    ", ".join(_fmt(s) for s in pair.get("scores", [])),
                    pair.get("replica_drift"),
                    pair.get("max_dimension_drift"),
                    "yes" if pair.get("hard_fail_agreement") else "no",
                ]
                for pair in calibration.get("anchor_pairs", [])
            ],
        )
    )
    out.append(
        f"\nMean harness-vs-model score gap: "
        f"**{_fmt(calibration.get('mean_reported_gap'))}** "
        f"(max {_fmt(calibration.get('max_reported_gap'))}). "
        "A large gap means the judge is not applying the weights it was given; "
        "the harness score is authoritative either way.\n"
    )

    out.append("\n## 2. League table (arms)\n")
    out.append(
        _table(
            ["rank", "arm", "rubric", "scored", "mean", "median", "min", "max", "pass rate", "hard fails"],
            [
                [
                    row.get("rank"),
                    f"`{row.get('arm_id')}`",
                    row.get("rubric_id"),
                    f"{row.get('scored')}/{row.get('cells')}",
                    row.get("mean_score"),
                    row.get("median_score"),
                    row.get("min_score"),
                    row.get("max_score"),
                    row.get("pass_rate"),
                    row.get("hard_fail_cells"),
                ]
                for row in league
            ],
        )
    )
    unscored = [row for row in league if row.get("scored") == 0]
    if unscored:
        out.append("\n**Arms that produced no score, and why:**\n\n")
        for row in unscored:
            reasons = ", ".join(row.get("skip_reasons") or []) or "unspecified"
            out.append(f"- `{row.get('arm_id')}` — {reasons}\n")

    out.append("\n## 3. Axes\n")
    for axis in ("head", "register", "grammar"):
        rows = rollups.get(axis) or []
        label = {"grammar": "path grammar (plan §16.3)"}.get(axis, axis)
        out.append(f"\n### by {label}\n")
        out.append(
            _table(
                [axis, "scored", "mean", "pass rate", "hard fails"],
                [
                    [
                        row.get(axis),
                        f"{row.get('scored')}/{row.get('cells')}",
                        row.get("mean_score"),
                        row.get("pass_rate"),
                        row.get("hard_fail_cells"),
                    ]
                    for row in rows
                ],
            )
        )

    out.append("\n## 4. Head availability at run time\n")
    out.append(
        _table(
            ["head", "built", "waiting on"],
            [
                [
                    name,
                    "yes" if info.get("implemented") else "no",
                    (info.get("missing_dependency") or _MISSING).split(" —")[0][:110],
                ]
                for name, info in sorted(heads.items())
            ],
        )
    )

    out.append("\n## 5. Cost and what is still owed\n")
    out.append(
        f"- head runs: **{runs.get('live_calls', 0)} live**, "
        f"{runs.get('cache_hits', 0)} from cache, "
        f"{_fmt(runs.get('total_live_seconds'), 1)}s wall clock\n"
        f"- judge calls: **{judging.get('live_calls', 0)} live**, "
        f"{judging.get('cache_hits', 0)} from cache, "
        f"{judging.get('repairs', 0)} needed a JSON repair\n"
        f"- judgments in the round: {judging.get('judgments', 0)}, of which "
        f"{judging.get('calibration_replicas', 0)} are calibration replicas\n"
        f"- cell outcomes: {runs.get('by_status', {})}\n"
        f"- judgment outcomes: {judging.get('by_status', {})}\n"
    )
    deferred = manifest.get("deferred", {})
    if deferred.get("cells") or deferred.get("judgments"):
        out.append(
            f"\n**Deferred by budget:** {deferred.get('cells', 0)} cells and "
            f"{deferred.get('judgments', 0)} judgments. Their cache keys are "
            "already recorded, so raising `max_runnable_cells` / `max_calls` "
            "and re-running picks up exactly where this round stopped — no "
            "completed work is re-spent.\n"
        )

    projection = manifest.get("projection")
    if projection:
        out.append("\n## 6. Cost of the full slate\n")
        out.append(
            _table(
                ["quantity", "value"],
                [[key, value] for key, value in sorted(projection.items())],
            )
        )

    return "".join(out)


__all__ = ["render_report"]
