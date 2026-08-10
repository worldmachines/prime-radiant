"""Running cells: availability detection, resume, budget, error containment."""

from __future__ import annotations

from prime_radiant.autoresearch import runner
from prime_radiant.autoresearch.cells import TournamentCell

from .conftest import FakeAsk


def _cell(**overrides) -> TournamentCell:
    base = {
        "slate_id": "s",
        "question": "what becomes of the telephone network by 2026?",
        "head": "query",
        "pivot_year": 1963,
        "target_year": 2026,
        "mode": "hindcast",
        "corpus_manifest_hash": "corpus-abc",
    }
    base.update(overrides)
    return TournamentCell(**base)


def _run_params(tmp_path, **overrides):
    params = {
        "cache_dir": str(tmp_path / "cache"),
        "write_trace": False,
        "max_runnable_cells": None,
    }
    params.update(overrides)
    return params


def test_ok_run_carries_the_determinism_stamps(isolated_root, tmp_path, fake_ask):
    (record,) = runner.run_slate(
        [_cell()], run_params=_run_params(tmp_path), ask_fn=fake_ask
    )
    assert record.status == "ok"
    assert record.text
    assert record.corpus_manifest_hash == "corpus-abc"
    assert record.model and record.provider
    assert record.prompt_sha256, "the head prompt must be hashed into the run"
    assert record.run_env["harness_version"] == runner.HARNESS_VERSION
    assert record.run_key
    # The head is asked the question with the pivot year, and nothing else leaks.
    assert fake_ask.calls[0]["head"] == "query"
    assert fake_ask.calls[0]["pivot_year"] == 1963


def test_second_run_is_served_from_cache_and_spends_nothing(
    isolated_root, tmp_path, fake_ask
):
    params = _run_params(tmp_path)
    first = runner.run_slate([_cell()], run_params=params, ask_fn=fake_ask)
    second = runner.run_slate([_cell()], run_params=params, ask_fn=fake_ask)

    assert len(fake_ask.calls) == 1, "a repeat round must not re-call the head"
    assert first[0].cached is False and second[0].cached is True
    assert second[0].run_key == first[0].run_key
    assert second[0].text == first[0].text


def test_a_changed_corpus_invalidates_the_cache(isolated_root, tmp_path, fake_ask):
    params = _run_params(tmp_path)
    runner.run_slate([_cell()], run_params=params, ask_fn=fake_ask)
    runner.run_slate(
        [_cell(corpus_manifest_hash="corpus-def")], run_params=params, ask_fn=fake_ask
    )
    assert len(fake_ask.calls) == 2


def test_unbuilt_head_is_skipped_with_the_registry_reason(
    isolated_root, tmp_path, fake_ask
):
    (record,) = runner.run_slate(
        [_cell(head="prophecy", register="seldon")],
        run_params=_run_params(tmp_path),
        ask_fn=fake_ask,
    )
    assert record.status == "skipped"
    assert record.skip_reason.startswith(runner.SKIP_HEAD_UNBUILT)
    assert "pinned unbuilt" in record.skip_reason  # the dependency the registry names
    assert fake_ask.calls == [], "an unbuilt head must not reach ask()"


def test_unknown_head_is_skipped_not_raised(isolated_root, tmp_path, fake_ask):
    (record,) = runner.run_slate(
        [_cell(head="oracle")], run_params=_run_params(tmp_path), ask_fn=fake_ask
    )
    assert record.status == "skipped"
    assert record.skip_reason.startswith(runner.SKIP_HEAD_UNKNOWN)


def test_unknown_grammar_is_skipped(isolated_root, tmp_path, fake_ask):
    (record,) = runner.run_slate(
        [_cell(grammar="no_such_grammar")],
        run_params=_run_params(tmp_path),
        ask_fn=fake_ask,
    )
    assert record.status == "skipped"
    assert record.skip_reason.startswith(runner.SKIP_GRAMMAR_UNKNOWN)


def test_a_known_grammar_becomes_a_path_context_assembler(
    isolated_root, tmp_path, fake_ask
):
    (record,) = runner.run_slate(
        [_cell(grammar="causal_chain")],
        run_params=_run_params(tmp_path, path_char_budget=1234),
        ask_fn=fake_ask,
    )
    assert record.status == "ok"
    assembler = fake_ask.calls[0]["context_assembler"]
    assert assembler.grammar.id == "causal_chain"
    assert assembler.char_budget == 1234
    assert record.run_env["context_assembler"] == "path:causal_chain"


def test_budget_defers_the_surplus_with_its_cache_key_ready(
    isolated_root, tmp_path, fake_ask
):
    cells = [_cell(question=f"q{i}") for i in range(4)]
    records = runner.run_slate(
        cells, run_params=_run_params(tmp_path, max_runnable_cells=2), ask_fn=fake_ask
    )
    assert [r.status for r in records] == ["ok", "ok", "deferred", "deferred"]
    assert len(fake_ask.calls) == 2
    deferred = records[-1]
    assert deferred.skip_reason == runner.SKIP_BUDGET
    assert deferred.run_key, "a deferred cell must already know its cache key"


def test_cache_hits_do_not_consume_the_run_budget(isolated_root, tmp_path, fake_ask):
    params = _run_params(tmp_path, max_runnable_cells=1)
    cells = [_cell(question="q0"), _cell(question="q1")]
    runner.run_slate(cells, run_params=params, ask_fn=fake_ask)  # runs q0 only
    second = runner.run_slate(cells, run_params=params, ask_fn=fake_ask)
    assert [r.status for r in second] == ["ok", "ok"]
    assert second[0].cached is True and second[1].cached is False
    assert len(fake_ask.calls) == 2, "the budget should have paid for q1, not q0 again"


def test_a_raising_head_becomes_an_error_record_not_a_crash(
    isolated_root, tmp_path
):
    def boom(question, **kwargs):
        raise RuntimeError("corpus DuckDB not found")

    records = runner.run_slate(
        [_cell(question="a"), _cell(question="b")],
        run_params=_run_params(tmp_path),
        ask_fn=boom,
    )
    assert [r.status for r in records] == ["error", "error"]
    assert "corpus DuckDB not found" in records[0].skip_reason
    # An error is not cached: the next round retries it.
    assert records[0].cached is False


def test_not_implemented_from_the_trunk_is_a_skip(isolated_root, tmp_path):
    def unbuilt(question, **kwargs):
        raise NotImplementedError("panels of priors (WS6) are not built")

    (record,) = runner.run_slate(
        [_cell()], run_params=_run_params(tmp_path), ask_fn=unbuilt
    )
    assert record.status == "skipped"
    assert record.skip_reason.startswith(runner.SKIP_HEAD_UNBUILT)


def test_disabled_runs_defer_everything(isolated_root, tmp_path, fake_ask):
    (record,) = runner.run_slate(
        [_cell()], run_params=_run_params(tmp_path, enabled=False), ask_fn=fake_ask
    )
    assert record.status == "deferred"
    assert record.skip_reason == runner.SKIP_DISABLED
    assert fake_ask.calls == []


def test_head_availability_reports_the_live_registry():
    availability = runner.head_availability()
    assert availability["query"]["implemented"] is True
    assert availability["prophecy"]["implemented"] is False
    assert availability["prophecy"]["missing_dependency"]
    assert "seldon" in availability["prophecy"]["registers"]


def test_run_env_is_insensitive_to_field_order(isolated_root, tmp_path):
    fake = FakeAsk()
    params = _run_params(tmp_path)
    cell = _cell()
    from prime_radiant.trunk.heads import get_head

    env_a = runner.build_run_env(cell, params, get_head("query"))
    env_b = runner.build_run_env(cell, dict(reversed(list(params.items()))), get_head("query"))
    assert cell.run_key(env_a) == cell.run_key(env_b)
    assert fake.calls == []
