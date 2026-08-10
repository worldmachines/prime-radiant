"""The salience pipeline end to end, and its DuckDB store — all offline (WS2).

The network is the only impure thing in the workstream and it lives behind one
seam, so the whole pipeline can be driven here with a fake transport: every
node body runs, the table is written and read back, and no socket opens.
"""

from __future__ import annotations

import json

import duckdb
import pytest

from prime_radiant.pipelines.salience import nodes
from prime_radiant.pipelines.salience.pipeline import create_pipeline
from prime_radiant.salience.duckdb_io import (
    SALIENCE_COLUMNS,
    SalienceTableDataset,
    init_salience_schema,
)

from .conftest import FakeTransport, ok


@pytest.fixture
def routes():
    """Two of the three fixture cards resolve; the pre-modern one does not."""
    return {
        "ChatGPT": ok("ChatGPT", {"2015-07": 100, "2015-08": 400, "2016-01": 900}),
        "ByteDance": ok("ByteDance", {"2015-07": 50, "2015-08": 20, "2016-01": 10}),
    }


@pytest.fixture
def bench_fixture():
    return {
        "version": "v0",
        "task": "peak_decade",
        "source": "wikipedia_pageviews",
        "cases": [
            {
                "card_id": "machine:chatgpt-instance-2022",
                "label": "ChatGPT",
                "expected_peak_decade": 2010,
                "rationale": "test",
            },
            {
                "card_id": "machine:amsterdam-bourse-1602",
                "label": "Amsterdam Bourse",
                "expected_peak_decade": 1600,
                "rationale": "test",
            },
        ],
    }


def _run(cards, params, bench_fixture, transport, monkeypatch, cache_path):
    """Drive every node in pipeline order with a fake transport."""
    monkeypatch.setattr(
        nodes, "RequestsTransport", lambda **kw: transport, raising=True
    )
    params = {**params, "harvest": {**params["harvest"], "cache_path": str(cache_path)}}

    term_sets = nodes.derive_terms(cards, params)
    results, log = nodes.harvest_salience(term_sets, cards, bench_fixture, params)
    rows, stats = nodes.normalize_salience(results, params)
    bench = nodes.run_saliencebench(rows, bench_fixture)
    md, manifest = nodes.salience_report(
        term_sets, results, rows, log, stats, bench, params
    )
    return {
        "term_sets": term_sets,
        "results": results,
        "log": log,
        "rows": rows,
        "stats": stats,
        "bench": bench,
        "md": md,
        "manifest": manifest,
    }


# --- structure ------------------------------------------------------------- #


def test_pipeline_wires_every_node_and_output():
    pipe = create_pipeline()
    names = {n.name for n in pipe.nodes}
    assert names == {
        "derive_terms",
        "write_term_rows",
        "harvest_salience",
        "normalize_salience",
        "write_series",
        "series_parquet",
        "atlas_series",
        "run_saliencebench",
        "salience_report",
    }
    outputs = set(pipe.all_outputs())
    assert {"salience_series", "salience_report_md", "saliencebench_results"} <= outputs
    # The three artefacts hang off the persisted table, not the in-memory rows,
    # so each run doubles as a DuckDB round-trip check.
    for node in pipe.nodes:
        if node.name in {"series_parquet", "atlas_series", "run_saliencebench"}:
            assert "salience_series" in node.inputs


# --- end to end ------------------------------------------------------------ #


def test_end_to_end_offline(cards, params, bench_fixture, tmp_path, monkeypatch):
    transport = FakeTransport(
        {
            "ChatGPT": ok("ChatGPT", {"2015-07": 100, "2015-08": 400, "2016-01": 900}),
            "ByteDance": ok("ByteDance", {"2015-07": 50, "2015-08": 20, "2016-01": 10}),
        }
    )
    out = _run(cards, params, bench_fixture, transport, monkeypatch,
               tmp_path / "cache.jsonl")

    assert len(out["term_sets"]) == 3
    covered = {r["card_id"] for r in out["rows"]}
    assert covered == {
        "machine:chatgpt-instance-2022",
        "machine:bytedance-tiktok-algorithm-2012",
    }
    assert out["log"]["errors"] == 0
    assert out["stats"]["cards"] == 2

    # The bench case with no series is no_data; the other is scored.
    statuses = {c["card_id"]: c["status"] for c in out["bench"]["cases"]}
    assert statuses["machine:amsterdam-bourse-1602"] == "no_data"
    assert statuses["machine:chatgpt-instance-2022"] == "hit"

    md = out["md"]
    assert "# Salience Observatory" in md
    assert "SalienceBench v0" in md
    # The gated sources must be named in every report, not silently absent.
    for source in ("books_ngrams", "gdelt", "chronicling_america"):
        assert source in md
    assert "NOT FETCHED" in md
    # The unresolved card appears as a gap with the titles that were tried.
    assert "machine:amsterdam-bourse-1602" in md
    assert "Amsterdam Bourse" in md


def test_bench_cards_get_budget_priority(cards, params, bench_fixture, tmp_path,
                                         monkeypatch):
    """A run that harvested everything except the cases it is scored on would
    report a hit rate of nothing, so the fixture's cards are selected first."""
    tight = {**params, "harvest": {**params["harvest"], "max_cards": 1}}
    transport = FakeTransport({"ChatGPT": ok("ChatGPT", {"2015-07": 1, "2015-08": 2})})
    out = _run(cards, tight, bench_fixture, transport, monkeypatch,
               tmp_path / "cache.jsonl")
    assert out["log"]["selected_cards"] == ["machine:chatgpt-instance-2022"]


def test_second_run_spends_nothing(cards, params, bench_fixture, tmp_path,
                                   monkeypatch, routes):
    cache_path = tmp_path / "cache.jsonl"
    first = _run(cards, params, bench_fixture, FakeTransport(routes), monkeypatch,
                 cache_path)
    assert first["log"]["requests_spent"] > 0

    transport = FakeTransport(routes)
    second = _run(cards, params, bench_fixture, transport, monkeypatch, cache_path)
    assert transport.calls == []
    assert second["log"]["requests_spent"] == 0
    # And the rows are identical, timestamps included.
    assert second["rows"] == first["rows"]


def test_off_mode_plans_nothing_but_still_produces_artefacts(
    cards, params, bench_fixture, tmp_path, monkeypatch
):
    off = {**params, "harvest": {**params["harvest"], "mode": "off"}}
    transport = FakeTransport()
    out = _run(cards, off, bench_fixture, transport, monkeypatch,
               tmp_path / "cache.jsonl")
    assert transport.calls == []
    assert out["rows"] == []
    assert "# Salience Observatory" in out["md"]
    assert out["manifest"]["cards_with_series"] == 0


def test_cached_only_mode_never_fetches(cards, params, bench_fixture, tmp_path,
                                        monkeypatch, routes):
    cache_path = tmp_path / "cache.jsonl"
    _run(cards, params, bench_fixture, FakeTransport(routes), monkeypatch, cache_path)

    offline = {**params, "harvest": {**params["harvest"], "mode": "cached_only"}}
    transport = FakeTransport(routes)
    out = _run(cards, offline, bench_fixture, transport, monkeypatch, cache_path)
    assert transport.calls == []
    assert out["stats"]["cards"] == 2


def test_manifest_reports_coverage_against_the_plan_bar(
    cards, params, bench_fixture, tmp_path, monkeypatch, routes
):
    out = _run(cards, params, bench_fixture, FakeTransport(routes), monkeypatch,
               tmp_path / "cache.jsonl")
    manifest = out["manifest"]
    assert manifest["corpus_cards"] == 3
    assert manifest["cards_with_series"] == 2
    assert manifest["coverage_target"] == 0.8
    assert 0 < manifest["coverage_of_corpus"] <= 1
    assert {d["source"] for d in manifest["disabled_sources"]} == {
        "books_ngrams",
        "gdelt",
        "chronicling_america",
    }


# --- the store ------------------------------------------------------------- #


def test_series_table_round_trips(tmp_path):
    db = str(tmp_path / "salience.duckdb")
    init_salience_schema(db)
    dataset = SalienceTableDataset(db, "salience_series")
    rows = [
        {
            "term_set_id": "ts",
            "card_id": "machine:a",
            "source": "wikipedia_pageviews",
            "granularity": "month",
            "period": "2015-07",
            "year": 2015,
            "month": 7,
            "term": "Alpha",
            "value": 12.0,
            "normalized": 1.0,
            "normalized_global": 1.0,
            "harvested_at": "2026-08-09T00:00:00+00:00",
            "request_fingerprint": "fp",
        }
    ]
    dataset.save(rows)
    loaded = dataset.load()
    assert len(loaded) == 1
    assert loaded[0]["card_id"] == "machine:a"
    assert loaded[0]["value"] == 12.0
    assert list(loaded[0]) == SALIENCE_COLUMNS["salience_series"]


def test_save_replaces_rather_than_appends(tmp_path):
    """The table is rebuilt from the cache each run, so a replace loses
    nothing — while an upsert would leave rows from a superseded term set
    behind and silently mix two questions into one series."""
    db = str(tmp_path / "salience.duckdb")
    dataset = SalienceTableDataset(db, "salience_series")
    base = {
        "term_set_id": "old",
        "card_id": "machine:a",
        "source": "s",
        "granularity": "month",
        "period": "2015-07",
        "year": 2015,
        "month": 7,
        "term": "Old",
        "value": 1.0,
        "normalized": 1.0,
        "normalized_global": 1.0,
        "harvested_at": "t",
        "request_fingerprint": "fp",
    }
    dataset.save([base])
    dataset.save([{**base, "term_set_id": "new", "term": "New"}])
    loaded = dataset.load()
    assert len(loaded) == 1
    assert loaded[0]["term_set_id"] == "new"


def test_terms_table_round_trips(tmp_path):
    db = str(tmp_path / "salience.duckdb")
    dataset = SalienceTableDataset(db, "salience_terms")
    dataset.save(
        nodes.write_term_rows(
            [
                {
                    "term_set_id": "ts",
                    "card_id": "machine:a",
                    "rules_version": "v1",
                    "terms": ["Alpha", "Beta"],
                    "title_candidates": ["Alpha"],
                }
            ]
        )
    )
    loaded = dataset.load()
    assert json.loads(loaded[0]["terms"]) == ["Alpha", "Beta"]


def test_unknown_table_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="Unknown salience table"):
        SalienceTableDataset(str(tmp_path / "x.duckdb"), "not_a_table")


def test_salience_lives_in_its_own_file_not_the_corpus_db(tmp_path):
    """Harvested evidence must survive the routine corpus rebuild that a card
    edit triggers, so it does not share the corpus DuckDB."""
    db = str(tmp_path / "salience.duckdb")
    init_salience_schema(db)
    conn = duckdb.connect(db)
    try:
        tables = {r[0] for r in conn.execute("SHOW TABLES").fetchall()}
    finally:
        conn.close()
    assert tables == {"salience_series", "salience_terms"}
    assert "cards" not in tables


def test_parquet_twin_has_the_canonical_columns():
    df = nodes.series_parquet(
        [
            {c: None for c in SALIENCE_COLUMNS["salience_series"]}
            | {"card_id": "machine:a", "value": 1.0}
        ]
    )
    assert list(df.columns) == SALIENCE_COLUMNS["salience_series"]
