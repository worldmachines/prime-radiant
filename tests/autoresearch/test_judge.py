"""The judge: rubric selection, payload, strict JSON, repair, budget, cache."""

from __future__ import annotations

import json

import pytest

from prime_radiant.autoresearch import judge as judge_mod
from prime_radiant.autoresearch import rubrics
from prime_radiant.autoresearch.cells import CellRun, TournamentCell

from .conftest import FakeJudge, verdict_json

REPO_ROOT = __import__("pathlib").Path(__file__).resolve().parents[2]


def _run(**overrides) -> CellRun:
    cell = TournamentCell(
        slate_id="s",
        question="what becomes of the telephone network by 2026?",
        head=overrides.pop("head", "query"),
        register=overrides.pop("register", None),
        grammar=overrides.pop("grammar", None),
        pivot_year=1963,
        target_year=2026,
        mode="hindcast",
        ground_truth_ids=["machine:packet-network"],
    )
    base = {
        "cell": cell,
        "status": "ok",
        "run_key": "run-1",
        "text": "The packet network absorbs it [cite_machine:machine:packet-network].",
        "cited_card_ids": ["machine:packet-network"],
        "sidecar": {"citations": [{"kind": "machine"}], "ontological_path": None},
    }
    base.update(overrides)
    return CellRun(**base)


# --------------------------------------------------------------------------- #
# Rubric selection                                                             #
# --------------------------------------------------------------------------- #


def test_prophecy_head_uses_the_drafted_rubric_file():
    rubric = rubrics.rubric_for("prophecy", mode="hindcast", root=REPO_ROOT)
    assert rubric.id == "prophecy@v0.1"
    assert rubric.source.endswith("opus-prophecy-judge.md")
    assert "salience_anticipation" in rubric.weights
    assert "jetsons_fail" in rubric.hard_fails
    assert "Jetsons" in rubric.text


def test_prediction_rubric_switches_dimensions_by_mode():
    paired = rubrics.rubric_for("prediction", mode="hindcast", root=REPO_ROOT)
    unpaired = rubrics.rubric_for("prediction", mode="open", root=REPO_ROOT)
    assert "identity_anticipation" in paired.weights
    assert "emergence_plausibility" in unpaired.weights
    assert paired.id != unpaired.id


def test_heads_without_a_drafted_rubric_fall_back_to_the_built_in():
    for head in ("query", "story"):
        rubric = rubrics.rubric_for(head, mode="hindcast", root=REPO_ROOT)
        assert rubric.id == "trunk_output@v1"
        assert "uncited" in rubric.hard_fails


def test_missing_rubric_file_degrades_instead_of_raising(tmp_path):
    rubric = rubrics.rubric_for("prophecy", mode="hindcast", root=tmp_path)
    assert rubric.id == "trunk_output@v1"


def test_register_adjustments_follow_the_prophecy_rubric():
    rubric = rubrics.rubric_for("prophecy", mode="hindcast", root=REPO_ROOT)
    base = rubric.effective_weights(None)
    seldon = rubric.effective_weights("seldon")
    visionary = rubric.effective_weights("visionary")
    assert seldon["era_invariance"] > base["era_invariance"]
    assert seldon["resonance"] < base["resonance"]
    assert visionary["ontological_reach"] > base["ontological_reach"]
    for weights in (base, seldon, visionary):
        assert pytest.approx(sum(weights.values()), abs=1e-9) == 1.0


def test_rubric_hash_tracks_weights_not_just_text():
    rubric = rubrics.rubric_for("prophecy", mode="hindcast", root=REPO_ROOT)
    reweighted = rubrics.Rubric(
        id=rubric.id,
        title=rubric.title,
        source=rubric.source,
        text=rubric.text,
        weights={**rubric.weights, "resonance": 0.99},
    )
    assert reweighted.sha256 != rubric.sha256


# --------------------------------------------------------------------------- #
# Scoring                                                                      #
# --------------------------------------------------------------------------- #


def test_weighted_score_is_recomputed_by_the_harness():
    rubric = rubrics.TRUNK_OUTPUT_RUBRIC
    dimensions = {name: 1.0 for name in rubric.weights}
    assert rubrics.weighted_score(rubric, dimensions, []) == 1.0
    assert rubrics.weighted_score(rubric, {}, []) == 0.0


def test_any_hard_fail_zeroes_the_score():
    rubric = rubrics.TRUNK_OUTPUT_RUBRIC
    dimensions = {name: 1.0 for name in rubric.weights}
    assert rubrics.weighted_score(rubric, dimensions, ["uncited"]) == 0.0


def test_verdict_schema_is_strict():
    schema = rubrics.verdict_schema(rubrics.TRUNK_OUTPUT_RUBRIC)
    assert schema["additionalProperties"] is False
    assert schema["properties"]["dimensions"]["additionalProperties"] is False
    assert set(schema["properties"]["dimensions"]["properties"]) == set(
        rubrics.TRUNK_OUTPUT_RUBRIC.weights
    )
    assert schema["properties"]["hard_fails"]["items"]["enum"]


# --------------------------------------------------------------------------- #
# Task construction and payloads                                               #
# --------------------------------------------------------------------------- #


def test_build_tasks_settles_unjudgeable_runs_immediately():
    runs = [
        _run(),
        _run(status="skipped", skip_reason="head_unbuilt: prophecy waits on WS1"),
        _run(status="deferred", skip_reason="run_budget_exhausted"),
        _run(text="   "),
    ]
    tasks, unjudged = judge_mod.build_tasks(runs, judge_model="m", root=REPO_ROOT)
    assert len(tasks) == 1
    assert len(unjudged) == 3
    assert {v.status for v in unjudged} == {"skipped", "deferred"}
    assert any("head_unbuilt" in (v.skip_reason or "") for v in unjudged)


def test_payload_carries_the_record_but_the_question_does_not():
    rubric = rubrics.TRUNK_OUTPUT_RUBRIC
    payload = judge_mod.build_payload(
        _run(),
        rubric=rubric,
        ground_truth=[
            {"id": "machine:packet-network", "name": "packet network", "era": "DM"}
        ],
    )
    assert payload["mode"] == "hindcast"
    assert payload["context"]["pivot_year"] == 1963
    assert payload["target_year_record"][0]["id"] == "machine:packet-network"
    assert payload["verified_card_ids"] == ["machine:packet-network"]
    assert "packet-network" not in payload["question"]


def test_open_mode_payload_has_no_record():
    run = _run()
    run.cell.mode = "open"
    payload = judge_mod.build_payload(
        run, rubric=rubrics.TRUNK_OUTPUT_RUBRIC, ground_truth=[{"id": "x"}]
    )
    assert "target_year_record" not in payload


def test_system_prompt_carries_the_rubric_and_its_weights():
    rubric = rubrics.rubric_for("prophecy", mode="hindcast", root=REPO_ROOT)
    prompt = judge_mod.build_system_prompt(rubric)
    assert "salience_anticipation" in prompt
    assert "jetsons_fail" in prompt
    assert "Output ONLY the JSON object" in prompt


# --------------------------------------------------------------------------- #
# Parsing and repair                                                           #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "raw",
    [
        '{"score": 0.5}',
        '```json\n{"score": 0.5}\n```',
        'Here is the verdict:\n{"score": 0.5}\nHope that helps.',
    ],
)
def test_parse_verdict_json_recovers_the_object(raw):
    assert judge_mod.parse_verdict_json(raw) == {"score": 0.5}


@pytest.mark.parametrize("raw", ["", "   ", "no json here", "{unbalanced"])
def test_parse_verdict_json_gives_up_cleanly(raw):
    assert judge_mod.parse_verdict_json(raw) is None


def test_one_call_per_cell_on_the_happy_path():
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    fake = FakeJudge()
    verdicts = judge_mod.judge_tasks(
        tasks, call=fake, params={"cache_enabled": False}, root=REPO_ROOT
    )
    assert len(fake.calls) == 1, "all rubric dimensions must batch into one call"
    assert verdicts[0].status == "ok"
    assert verdicts[0].repaired is False
    assert verdicts[0].score == pytest.approx(0.6)
    assert verdicts[0].reported_score == pytest.approx(0.6)


def test_unparseable_reply_is_repaired_exactly_once():
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    schema = rubrics.verdict_schema(rubrics.TRUNK_OUTPUT_RUBRIC)
    fake = FakeJudge("I think it's pretty good, honestly.", verdict_json(schema, 0.8))
    (verdict,) = judge_mod.judge_tasks(
        tasks, call=fake, params={"cache_enabled": False}, root=REPO_ROOT
    )
    assert len(fake.calls) == 2
    assert "could not be parsed" in fake.calls[1]["user"]
    assert verdict.status == "ok" and verdict.repaired is True
    assert verdict.score == pytest.approx(0.8)


def test_a_second_parse_failure_records_an_error_and_stops_calling():
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    fake = FakeJudge("nope", "still nope")
    (verdict,) = judge_mod.judge_tasks(
        tasks, call=fake, params={"cache_enabled": False}, root=REPO_ROOT
    )
    assert len(fake.calls) == 2, "exactly one repair attempt, then give up"
    assert verdict.status == "error"
    assert "unparseable_verdict" in verdict.skip_reason


def test_judge_outage_is_recorded_not_raised():
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)

    def missing_credentials(*, system, user, schema):
        raise RuntimeError("The api_key client option must be set")

    (verdict,) = judge_mod.judge_tasks(
        tasks, call=missing_credentials, params={"cache_enabled": False}, root=REPO_ROOT
    )
    assert verdict.status == "error"
    assert judge_mod.SKIP_UNAVAILABLE in verdict.skip_reason


def test_hard_fail_from_the_judge_zeroes_the_verdict():
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    schema = rubrics.verdict_schema(rubrics.TRUNK_OUTPUT_RUBRIC)
    fake = FakeJudge(verdict_json(schema, 0.9, hard_fails=["post_pivot_leakage"]))
    (verdict,) = judge_mod.judge_tasks(
        tasks, call=fake, params={"cache_enabled": False}, root=REPO_ROOT
    )
    assert verdict.hard_fails == ["post_pivot_leakage"]
    assert verdict.score == 0.0
    assert verdict.reported_score == pytest.approx(0.9)


def test_hallucinated_hard_fail_codes_are_dropped():
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    schema = rubrics.verdict_schema(rubrics.TRUNK_OUTPUT_RUBRIC)
    fake = FakeJudge(verdict_json(schema, 0.7, hard_fails=["vibes_bad"]))
    (verdict,) = judge_mod.judge_tasks(
        tasks, call=fake, params={"cache_enabled": False}, root=REPO_ROOT
    )
    assert verdict.hard_fails == []
    assert verdict.score > 0


# --------------------------------------------------------------------------- #
# Budget and cache                                                             #
# --------------------------------------------------------------------------- #


def test_judgments_are_cached_and_never_re_spent(tmp_path):
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    params = {"cache_dir": str(tmp_path), "max_calls": 5}
    fake = FakeJudge()
    first = judge_mod.judge_tasks(tasks, call=fake, params=params, root=REPO_ROOT)
    second = judge_mod.judge_tasks(tasks, call=fake, params=params, root=REPO_ROOT)
    assert len(fake.calls) == 1
    assert first[0].cached is False and second[0].cached is True
    assert second[0].score == first[0].score


def test_errors_are_not_cached(tmp_path):
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    params = {"cache_dir": str(tmp_path), "max_calls": 5}
    judge_mod.judge_tasks(
        tasks, call=FakeJudge("junk", "junk"), params=params, root=REPO_ROOT
    )
    fake = FakeJudge()
    (verdict,) = judge_mod.judge_tasks(tasks, call=fake, params=params, root=REPO_ROOT)
    assert len(fake.calls) == 1, "a failed judgment must be retried, not cached"
    assert verdict.status == "ok"


def test_budget_defers_surplus_judgments(tmp_path):
    runs = [_run(run_key=f"run-{i}") for i in range(3)]
    tasks, _ = judge_mod.build_tasks(runs, judge_model="m", root=REPO_ROOT)
    fake = FakeJudge()
    verdicts = judge_mod.judge_tasks(
        tasks,
        call=fake,
        params={"cache_dir": str(tmp_path), "max_calls": 2},
        root=REPO_ROOT,
    )
    assert len(fake.calls) == 2
    assert [v.status for v in verdicts] == ["ok", "ok", "deferred"]
    assert verdicts[-1].skip_reason == judge_mod.SKIP_BUDGET


def test_disabled_judging_defers_everything(tmp_path):
    tasks, _ = judge_mod.build_tasks([_run()], judge_model="m", root=REPO_ROOT)
    (verdict,) = judge_mod.judge_tasks(
        tasks, call=None, params={"enabled": False}, root=REPO_ROOT
    )
    assert verdict.status == "deferred"
    assert verdict.skip_reason == judge_mod.SKIP_DISABLED


def test_anthropic_judge_sends_structured_outputs():
    """The real client's request shape, without touching the network."""

    class Recorder:
        def __init__(self):
            self.messages = self
            self.kwargs = None

        def create(self, **kwargs):
            self.kwargs = kwargs
            return type(
                "Resp",
                (),
                {
                    "stop_reason": "end_turn",
                    "content": [type("B", (), {"type": "text", "text": '{"ok": 1}'})()],
                },
            )()

    recorder = Recorder()
    client = judge_mod.AnthropicJudge(
        model="claude-opus-5", max_tokens=4096, effort="high", client=recorder
    )
    schema = rubrics.verdict_schema(rubrics.TRUNK_OUTPUT_RUBRIC)
    assert client(system="sys", user="usr", schema=schema) == '{"ok": 1}'
    kwargs = recorder.kwargs
    assert kwargs["model"] == "claude-opus-5"
    assert kwargs["max_tokens"] == 4096
    assert kwargs["output_config"]["format"] == {"type": "json_schema", "schema": schema}
    assert kwargs["output_config"]["effort"] == "high"
    # Opus 5 rejects sampling parameters outright.
    assert "temperature" not in kwargs and "top_p" not in kwargs
    assert json.loads(client(system="s", user="u", schema=schema)) == {"ok": 1}


def test_anthropic_judge_surfaces_a_refusal():
    class Refuser:
        def __init__(self):
            self.messages = self

        def create(self, **kwargs):
            return type("Resp", (), {"stop_reason": "refusal", "content": []})()

    client = judge_mod.AnthropicJudge(client=Refuser())
    with pytest.raises(RuntimeError, match="refusal"):
        client(system="s", user="u", schema={})
