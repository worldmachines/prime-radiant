"""Every node body, against fakes — plus the round they compose into.

These are the tests that stand in for a live tournament: a fake ``ask`` and a
fake judge run the full six-node DAG offline, so the harness's contracts (the
JSON records each node hands the next, the resume behaviour, the budget
accounting) are exercised without a single API call.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from prime_radiant.autoresearch import harness
from prime_radiant.pipelines.autoresearch import nodes

from .conftest import FakeAsk, FakeJudge

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def wired(monkeypatch, isolated_root):
    """Point the node bodies at fakes and hand them back for assertions."""
    ask = FakeAsk()
    judge = FakeJudge()
    monkeypatch.setattr(nodes, "ASK_FN", ask)
    monkeypatch.setattr(nodes, "JUDGE_CALL", judge)
    return ask, judge


# --------------------------------------------------------------------------- #
# Node 1 — select_holdout                                                      #
# --------------------------------------------------------------------------- #


def test_select_holdout_splits_and_stamps(isolated_root, cards, params):
    pre, holdout = nodes.select_holdout(cards, params)
    assert {row["id"] for row in holdout} == {
        "machine:packet-network",
        "machine:platform-firm",
        "machine:solar-commons",
    }
    stamp = pre[0]["corpus_manifest_hash"]
    assert stamp and all(row["corpus_manifest_hash"] == stamp for row in holdout)
    # The projection drops the card payload — a holdout artefact is a digest.
    assert "payload" not in pre[0]
    assert json.dumps(pre)  # JSON-serialisable for the catalog


def test_select_holdout_is_deterministic(isolated_root, cards, params):
    assert nodes.select_holdout(cards, params) == nodes.select_holdout(
        list(reversed(cards)), params
    )


# --------------------------------------------------------------------------- #
# Node 2 — render_prompt_variants (slate assembly)                             #
# --------------------------------------------------------------------------- #


def test_render_prompt_variants_builds_the_full_design(isolated_root, cards, params):
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    assert len(slate) == 2  # 1 question x 2 arms
    assert {cell["head"] for cell in slate} == {"query", "prophecy"}
    # An unbuilt head keeps its cell: the design outlives the availability.
    assert any(cell["register"] == "seldon" for cell in slate)
    assert all(cell["pivot_year"] == 1963 for cell in slate)
    assert all(cell["corpus_manifest_hash"] for cell in slate)
    assert all(cell["ground_truth_ids"] for cell in slate)


# --------------------------------------------------------------------------- #
# Node 3 — run_inference_batch                                                 #
# --------------------------------------------------------------------------- #


def test_run_inference_batch_runs_built_heads_and_skips_the_rest(
    wired, cards, params
):
    ask, _ = wired
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)

    by_head = {run["cell"]["head"]: run for run in runs}
    assert by_head["query"]["status"] == "ok"
    assert by_head["prophecy"]["status"] == "skipped"
    assert "head_unbuilt" in by_head["prophecy"]["skip_reason"]
    assert len(ask.calls) == 1, "only the built head costs a call"


def test_re_running_the_node_spends_nothing(wired, cards, params):
    ask, _ = wired
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    nodes.run_inference_batch(slate, params)
    second = nodes.run_inference_batch(slate, params)
    assert len(ask.calls) == 1
    assert any(run["cached"] for run in second)


# --------------------------------------------------------------------------- #
# Node 4 — expand_drafts                                                       #
# --------------------------------------------------------------------------- #


def test_expand_drafts_builds_tasks_and_calibration_replicas(wired, cards, params):
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)
    bundle = nodes.expand_drafts(runs, holdout, params)

    assert [task["replica"] for task in bundle["tasks"]] == [0, 1]
    assert bundle["anchor_cells"], "a round with anchors must name them"
    # The skipped prophecy cell is already settled as a verdict.
    assert len(bundle["unjudged"]) == 1
    assert bundle["unjudged"][0]["status"] == "skipped"
    assert json.dumps(bundle)


def test_expand_drafts_respects_anchor_count_zero(wired, cards, params):
    params["calibration"]["anchor_count"] = 0
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)
    bundle = nodes.expand_drafts(runs, holdout, params)
    assert [task["replica"] for task in bundle["tasks"]] == [0]
    assert bundle["anchor_cells"] == []


# --------------------------------------------------------------------------- #
# Node 5 — score_predictions                                                   #
# --------------------------------------------------------------------------- #


def test_score_predictions_judges_once_per_task(wired, cards, params):
    _, judge = wired
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)
    bundle = nodes.expand_drafts(runs, holdout, params)
    verdicts = nodes.score_predictions(bundle, params)

    assert len(judge.calls) == 2  # the cell + its calibration replica
    statuses = {v["status"] for v in verdicts}
    assert statuses == {"ok", "skipped"}
    scored = [v for v in verdicts if v["status"] == "ok"]
    assert all(v["score"] is not None for v in scored)
    assert json.dumps(verdicts)


def test_score_predictions_honours_the_call_budget(wired, cards, params):
    _, judge = wired
    params["judge"]["max_calls"] = 1
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)
    bundle = nodes.expand_drafts(runs, holdout, params)
    verdicts = nodes.score_predictions(bundle, params)
    assert len(judge.calls) == 1
    assert any(v["skip_reason"] == "judge_budget_exhausted" for v in verdicts)


# --------------------------------------------------------------------------- #
# Node 6 — rank_variants                                                       #
# --------------------------------------------------------------------------- #


def test_rank_variants_emits_table_manifest_and_report(wired, cards, params):
    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)
    bundle = nodes.expand_drafts(runs, holdout, params)
    verdicts = nodes.score_predictions(bundle, params)
    table, manifest, report_md = nodes.rank_variants(
        verdicts, slate, runs, bundle, params
    )

    assert manifest["calibration"]["anchor_cells"] == bundle["anchor_cells"]
    assert not table.empty
    assert set(table["arm_id"]) == {"query@digest", "prophecy/seldon@digest"}
    assert manifest["slate"]["cells"] == 2
    assert manifest["calibration"]["executed"] is True
    assert manifest["head_availability"]["prophecy"]["implemented"] is False
    assert manifest["projection"]["judge_calls_for_full_slate"] >= 1
    assert json.dumps(manifest)

    assert "# Tournament round" in report_md
    assert "Judge calibration" in report_md
    assert "League table" in report_md
    assert "path grammar" in report_md
    assert "prophecy" in report_md


def test_report_is_timestamp_free_and_renders_identically(wired, cards, params):
    """Two rounds differ only where they should: cost, not findings.

    The report carries no clock, so a re-render of the same manifest is
    byte-identical and a diff between rounds shows what changed in the
    tournament rather than what time it was run.
    """
    from prime_radiant.autoresearch import report as report_mod

    pre, holdout = nodes.select_holdout(cards, params)
    slate = nodes.render_prompt_variants(pre, holdout, params)
    runs = nodes.run_inference_batch(slate, params)
    bundle = nodes.expand_drafts(runs, holdout, params)
    verdicts = nodes.score_predictions(bundle, params)
    _, manifest, first = nodes.rank_variants(verdicts, slate, runs, bundle, params)

    assert report_mod.render_report(manifest) == first
    assert "20" + "26-" not in first, "no ISO date should appear in the report"

    # A second round over the same slate is served from cache: the league table
    # is unchanged, only the cost section moves.
    runs2 = nodes.run_inference_batch(slate, params)
    bundle2 = nodes.expand_drafts(runs2, holdout, params)
    verdicts2 = nodes.score_predictions(bundle2, params)
    _, manifest2, _ = nodes.rank_variants(verdicts2, slate, runs2, bundle2, params)
    assert manifest2["league_table"] == manifest["league_table"]
    assert manifest2["runs"]["live_calls"] == 0
    assert manifest2["judging"]["live_calls"] == 0


# --------------------------------------------------------------------------- #
# The whole round, in process                                                  #
# --------------------------------------------------------------------------- #


def test_run_tournament_end_to_end_offline(isolated_root, cards, params):
    ask, judge = FakeAsk(), FakeJudge()
    result = harness.run_tournament(
        cards, params=params, ask_fn=ask, judge_call=judge, run_id="round-1"
    )
    assert len(result.slate) == 2
    assert len(ask.calls) == 1 and len(judge.calls) == 2
    assert result.manifest["run_id"] == "round-1"
    assert result.league_table[0]["mean_score"] == pytest.approx(0.6)
    assert result.manifest["runs"]["live_calls"] == 1
    assert result.manifest["judging"]["live_calls"] == 2
    assert result.report_md.startswith("# Tournament round")


def test_a_second_round_over_the_same_slate_is_free(isolated_root, cards, params):
    ask, judge = FakeAsk(), FakeJudge()
    harness.run_tournament(cards, params=params, ask_fn=ask, judge_call=judge)
    second = harness.run_tournament(cards, params=params, ask_fn=ask, judge_call=judge)
    assert len(ask.calls) == 1, "the head must not be re-asked"
    assert len(judge.calls) == 2, "the judge must not be re-called"
    assert second.manifest["runs"]["cache_hits"] == 1
    assert second.manifest["judging"]["cache_hits"] == 2
    assert second.league_table[0]["mean_score"] == pytest.approx(0.6)


def test_prophecy_arms_start_running_when_the_head_lands(
    isolated_root, cards, params, monkeypatch
):
    """The slate is written once; availability decides what runs."""
    from prime_radiant.trunk import heads

    ask, judge = FakeAsk(), FakeJudge()
    before = harness.run_tournament(cards, params=params, ask_fn=ask, judge_call=judge)
    assert any(run.status == "skipped" for run in before.runs)

    landed = heads.HEADS["prophecy"].__class__(
        **{
            **{f: getattr(heads.HEADS["prophecy"], f) for f in heads.HeadSpec.__dataclass_fields__},
            "missing_dependency": None,
            "system_prompt": "you are the prophecy head",
            "prompt_source": None,
        }
    )
    monkeypatch.setitem(heads.HEADS, "prophecy", landed)

    after = harness.run_tournament(cards, params=params, ask_fn=ask, judge_call=judge)
    assert all(run.status == "ok" for run in after.runs)
    assert len(ask.calls) == 2, "only the newly-available arm costs a call"
