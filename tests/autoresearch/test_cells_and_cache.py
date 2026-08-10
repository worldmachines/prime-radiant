"""Hashing discipline and the content-addressed cache."""

from __future__ import annotations

import json

from prime_radiant.autoresearch.cache import JsonCache
from prime_radiant.autoresearch.cells import JudgeTask, TournamentCell


def _cell(**overrides) -> TournamentCell:
    base = {
        "slate_id": "s",
        "question": "what becomes of the telephone network?",
        "head": "query",
        "pivot_year": 1963,
        "target_year": 2026,
        "mode": "hindcast",
    }
    base.update(overrides)
    return TournamentCell(**base)


def test_cell_hash_ignores_non_identity_fields():
    a = _cell(ground_truth_ids=["x"], corpus_manifest_hash="one", subject_card_id="a")
    b = _cell(ground_truth_ids=["y"], corpus_manifest_hash="two", subject_card_id="b")
    assert a.cell_hash == b.cell_hash


def test_cell_hash_tracks_every_identity_field():
    base = _cell()
    for field, value in [
        ("question", "different"),
        ("head", "prophecy"),
        ("register", "seldon"),
        ("grammar", "causal_chain"),
        ("pivot_year", 1945),
        ("target_year", 2000),
        ("mode", "open"),
        ("hearer", "a doge"),
    ]:
        assert _cell(**{field: value}).cell_hash != base.cell_hash, field


def test_arm_id_encodes_the_three_axes():
    assert _cell().arm_id == "query@digest"
    assert _cell(grammar="causal_chain").arm_id == "query@causal_chain"
    assert (
        _cell(head="prophecy", register="seldon", grammar="topography").arm_id
        == "prophecy/seldon@topography"
    )


def test_run_key_changes_with_the_run_environment():
    cell = _cell()
    env = {"model": "gemma", "corpus_manifest_hash": "abc", "prompt_sha256": "p1"}
    assert cell.run_key(env) == cell.run_key(dict(env))
    assert cell.run_key({**env, "model": "other"}) != cell.run_key(env)
    assert cell.run_key({**env, "corpus_manifest_hash": "def"}) != cell.run_key(env)
    assert cell.run_key({**env, "prompt_sha256": "p2"}) != cell.run_key(env)


def test_judgment_key_separates_replicas_and_rubric_versions():
    task = JudgeTask(
        run_key="r1",
        cell_id="c1",
        arm_id="query@digest",
        rubric_id="trunk_output@v1",
        rubric_sha256="h1",
        judge_model="claude-opus-5",
        payload={"a": 1},
    )
    replica = task.model_copy(update={"replica": 1})
    assert replica.judgment_key != task.judgment_key
    assert replica.is_calibration and not task.is_calibration
    assert (
        task.model_copy(update={"rubric_sha256": "h2"}).judgment_key
        != task.judgment_key
    )
    assert (
        task.model_copy(update={"judge_model": "other"}).judgment_key
        != task.judgment_key
    )


def test_cache_roundtrip_and_miss(tmp_path):
    cache = JsonCache(tmp_path, "runs")
    assert cache.get("k") is None
    cache.put("k", {"value": 1})
    assert cache.get("k") == {"value": 1}
    assert cache.keys() == ["k"]
    assert (tmp_path / "runs" / "k.json").is_file()


def test_cache_treats_a_torn_entry_as_a_miss(tmp_path):
    cache = JsonCache(tmp_path, "runs")
    cache.put("k", {"value": 1})
    cache.path_for("k").write_text("{not json", encoding="utf-8")
    assert cache.get("k") is None


def test_disabled_cache_never_reads_or_writes(tmp_path):
    cache = JsonCache(tmp_path, "runs", enabled=False)
    cache.put("k", {"value": 1})
    assert cache.get("k") is None
    assert not (tmp_path / "runs").exists()


def test_cache_writes_are_atomic(tmp_path):
    cache = JsonCache(tmp_path, "runs")
    cache.put("k", {"value": 1})
    leftovers = list((tmp_path / "runs").glob("*.tmp"))
    assert leftovers == []
    assert json.loads(cache.path_for("k").read_text())["value"] == 1
