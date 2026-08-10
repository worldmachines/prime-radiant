"""Calibration replicas, drift reading, and the league table."""

from __future__ import annotations

import pytest

from prime_radiant.autoresearch import calibration as calib
from prime_radiant.autoresearch import league
from prime_radiant.autoresearch.cells import CellRun, JudgeTask, TournamentCell, Verdict


def _task(cell_id: str, arm_id: str = "query@digest", run_key: str = "r") -> JudgeTask:
    return JudgeTask(
        run_key=run_key,
        cell_id=cell_id,
        arm_id=arm_id,
        rubric_id="trunk_output@v1",
        rubric_sha256="h",
        judge_model="m",
        payload={},
    )


def _verdict(score: float | None, **overrides) -> Verdict:
    base = {
        "judgment_key": overrides.pop("judgment_key", "j"),
        "run_key": overrides.pop("run_key", "r"),
        "cell_id": overrides.pop("cell_id", "c"),
        "arm_id": overrides.pop("arm_id", "query@digest"),
        "head": overrides.pop("head", "query"),
        "rubric_id": "trunk_output@v1",
        "rubric_sha256": "h",
        "judge_model": "m",
        "status": overrides.pop("status", "ok"),
        "score": score,
        "dimensions": overrides.pop("dimensions", {"grounding": score or 0.0}),
    }
    base.update(overrides)
    return Verdict(**base)


# --------------------------------------------------------------------------- #
# Calibration                                                                  #
# --------------------------------------------------------------------------- #


def test_anchors_are_deterministic_and_spread_across_arms():
    tasks = [
        _task("c3", "query@causal_chain"),
        _task("c1", "query@digest"),
        _task("c2", "query@digest"),
    ]
    anchors = calib.select_anchors(tasks, count=2)
    assert [a.cell_id for a in anchors] == ["c3", "c1"]
    assert calib.select_anchors(list(reversed(tasks)), count=2) == anchors


def test_replicas_are_separate_judgments_not_cache_hits():
    tasks = [_task("c1")]
    expanded, anchors = calib.expand_with_replicas(tasks, anchor_count=1, replicas=2)
    assert len(expanded) == 2
    assert anchors == ["c1"]
    assert expanded[1].replica == 1
    assert expanded[1].judgment_key != expanded[0].judgment_key


def test_zero_anchors_disables_calibration():
    expanded, anchors = calib.expand_with_replicas([_task("c1")], anchor_count=0)
    assert len(expanded) == 1 and anchors == []


def test_drift_reading_passes_when_replicas_agree():
    verdicts = [
        _verdict(0.60, run_key="r1", replica=0, dimensions={"grounding": 0.6}),
        _verdict(0.64, run_key="r1", replica=1, dimensions={"grounding": 0.64}),
    ]
    report = calib.calibration_report(verdicts, threshold=0.10)
    assert report["executed"] is True
    assert report["trusted"] is True
    assert report["max_replica_drift"] == pytest.approx(0.04)
    assert report["verdict"].startswith("PASS")
    assert report["anchor_pairs"][0]["hard_fail_agreement"] is True


def test_drift_reading_fails_loudly_when_replicas_disagree():
    verdicts = [
        _verdict(0.20, run_key="r1", replica=0),
        _verdict(0.80, run_key="r1", replica=1, hard_fails=["uncited"]),
    ]
    report = calib.calibration_report(verdicts, threshold=0.10)
    assert report["trusted"] is False
    assert report["verdict"].startswith("FAIL")
    assert report["anchor_pairs"][0]["hard_fail_agreement"] is False


def test_no_replicas_means_uncalibrated_not_passing():
    report = calib.calibration_report([_verdict(0.7)], threshold=0.1)
    assert report["executed"] is False
    assert report["trusted"] is False
    assert report["verdict"].startswith("NOT RUN")


def test_reported_gap_flags_a_judge_ignoring_its_weights():
    report = calib.calibration_report(
        [_verdict(0.30, reported_score=0.90), _verdict(0.40, reported_score=0.45)]
    )
    assert report["max_reported_gap"] == pytest.approx(0.60)


# --------------------------------------------------------------------------- #
# League table                                                                 #
# --------------------------------------------------------------------------- #


def test_league_ranks_arms_and_excludes_calibration_replicas():
    verdicts = [
        _verdict(0.4, arm_id="query@digest", cell_id="c1"),
        _verdict(0.6, arm_id="query@digest", cell_id="c2"),
        _verdict(0.9, arm_id="query@causal_chain", grammar="causal_chain", cell_id="c3"),
        # A replica of c3 that must not move the mean.
        _verdict(
            0.1,
            arm_id="query@causal_chain",
            grammar="causal_chain",
            cell_id="c3",
            replica=1,
        ),
    ]
    rows = league.league_rows(verdicts)
    assert [row["arm_id"] for row in rows] == ["query@causal_chain", "query@digest"]
    assert rows[0]["rank"] == 1
    assert rows[0]["mean_score"] == pytest.approx(0.9)
    assert rows[1]["mean_score"] == pytest.approx(0.5)
    assert rows[1]["pass_rate"] == pytest.approx(0.5)
    assert rows[0]["dim_grounding"] == pytest.approx(0.9)


def test_unscored_arms_stay_in_the_table_with_their_reasons():
    verdicts = [
        _verdict(0.5, arm_id="query@digest"),
        _verdict(
            None,
            arm_id="prophecy/seldon@digest",
            head="prophecy",
            register="seldon",
            status="skipped",
            skip_reason="head_unbuilt: waits on WS1 ledger briefs",
        ),
    ]
    rows = league.league_rows(verdicts)
    unscored = [row for row in rows if row["arm_id"] == "prophecy/seldon@digest"][0]
    assert unscored["scored"] == 0
    assert unscored["rank"] is None
    assert unscored["mean_score"] is None
    assert any("head_unbuilt" in reason for reason in unscored["skip_reasons"])


def test_axis_rollups_answer_the_grammar_question():
    verdicts = [
        _verdict(0.4, arm_id="query@digest", cell_id="a"),
        _verdict(0.8, arm_id="query@causal_chain", grammar="causal_chain", cell_id="b"),
    ]
    rollups = league.axis_rollups(verdicts)
    assert [row["grammar"] for row in rollups["grammar"]] == ["causal_chain", "digest"]
    assert rollups["grammar"][0]["mean_score"] == pytest.approx(0.8)
    assert rollups["head"][0]["head"] == "query"
    assert rollups["register"][0]["register"] == "(none)"


def test_run_summary_counts_live_calls_separately_from_cache_hits():
    cell = TournamentCell(slate_id="s", question="q", head="query")
    runs = [
        CellRun(cell=cell, status="ok", duration_s=2.0),
        CellRun(cell=cell, status="ok", cached=True, duration_s=2.0),
        CellRun(cell=cell, status="skipped", skip_reason="head_unbuilt: x"),
        CellRun(cell=cell, status="deferred", skip_reason="run_budget_exhausted"),
    ]
    summary = league.run_summary(runs)
    assert summary["live_calls"] == 1
    assert summary["cache_hits"] == 1
    assert summary["by_status"] == {"deferred": 1, "ok": 2, "skipped": 1}
    assert summary["skip_reasons"]["head_unbuilt"] == 1
    # The per-run cost estimate must survive a fully-cached round.
    assert summary["mean_seconds_per_ok_run"] == pytest.approx(2.0)


def test_cost_estimate_survives_a_fully_cached_round():
    cell = TournamentCell(slate_id="s", question="q", head="query")
    runs = [CellRun(cell=cell, status="ok", cached=True, duration_s=57.25)]
    summary = league.run_summary(runs)
    assert summary["live_calls"] == 0
    assert summary["mean_live_seconds"] is None
    assert summary["mean_seconds_per_ok_run"] == pytest.approx(57.25)


def test_judge_summary_counts_repairs_and_replicas():
    verdicts = [
        _verdict(0.5, repaired=True),
        _verdict(0.5, replica=1),
        _verdict(None, status="deferred", skip_reason="judge_budget_exhausted"),
    ]
    summary = league.judge_summary(verdicts)
    assert summary["repairs"] == 1
    assert summary["calibration_replicas"] == 1
    assert summary["live_calls"] == 2
    assert summary["skip_reasons"]["judge_budget_exhausted"] == 1


def test_league_dataframe_json_encodes_nested_columns():
    rows = league.league_rows([_verdict(0.5, hard_fails=[])])
    frame = league.to_dataframe(rows)
    assert "arm_id" in frame.columns
    assert isinstance(frame.loc[0, "outcomes"], str)


def test_empty_league_dataframe_has_columns():
    frame = league.to_dataframe([])
    assert list(frame.columns)[:2] == ["arm_id", "head"]
