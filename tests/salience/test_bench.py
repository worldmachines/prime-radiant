"""SalienceBench v0 scoring (WS2 — salience/bench.py)."""

from __future__ import annotations

from pathlib import Path

import yaml

from prime_radiant.salience.bench import (
    STATUS_HIT,
    STATUS_MISS,
    STATUS_NO_DATA,
    STATUS_OUT_OF_WINDOW,
    decade_means,
    score_bench,
)

FIXTURE = Path(__file__).parents[2] / "benchmarks" / "saliencebench" / (
    "expectations_v0.yaml"
)


def _rows(card_id: str, points: dict[str, float]):
    return [
        {
            "card_id": card_id,
            "source": "wikipedia_pageviews",
            "term": "T",
            "period": period,
            "year": int(period.split("-")[0]),
            "value": value,
            "normalized": 1.0,
        }
        for period, value in sorted(points.items())
    ]


def _fixture(cases):
    return {"version": "v0", "task": "peak_decade",
            "source": "wikipedia_pageviews", "cases": cases}


# --- scoring --------------------------------------------------------------- #


def test_scores_a_hit_and_a_miss():
    rows = _rows("machine:a", {"2016-01": 1, "2023-01": 9}) + _rows(
        "machine:b", {"2016-01": 9, "2023-01": 1}
    )
    result = score_bench(
        rows,
        _fixture(
            [
                {"card_id": "machine:a", "expected_peak_decade": 2020},
                {"card_id": "machine:b", "expected_peak_decade": 2020},
            ]
        ),
    )
    assert [c["status"] for c in result["cases"]] == [STATUS_HIT, STATUS_MISS]
    assert result["hit_rate"] == 0.5
    assert result["cases"][0]["peak_period"] == "2023-01"


def test_a_card_with_no_series_is_no_data_not_a_miss():
    result = score_bench(
        [], _fixture([{"card_id": "machine:ghost", "expected_peak_decade": 2020}])
    )
    assert result["cases"][0]["status"] == STATUS_NO_DATA
    assert result["scored"] == 0
    assert result["hit_rate"] is None
    assert "no series" in result["cases"][0]["detail"]


def test_an_expectation_outside_the_window_is_not_scored_as_a_miss():
    """The live window cannot see the 1960s. Calling that a wrong answer would
    be scoring the instrument's reach as the model's error."""
    result = score_bench(
        _rows("machine:a", {"2016-01": 1, "2023-01": 9}),
        _fixture([{"card_id": "machine:a", "expected_peak_decade": 1960}]),
    )
    assert result["cases"][0]["status"] == STATUS_OUT_OF_WINDOW
    assert result["scored"] == 0
    assert result["out_of_window"] == 1
    assert "century-scale source" in result["cases"][0]["detail"]


def test_ties_break_to_the_earliest_period():
    """A flat series must not read as peaking at whichever month the harvest
    happened to stop on."""
    result = score_bench(
        _rows("machine:a", {"2016-01": 5, "2023-01": 5}),
        _fixture([{"card_id": "machine:a", "expected_peak_decade": 2010}]),
    )
    assert result["cases"][0]["peak_period"] == "2016-01"
    assert result["cases"][0]["status"] == STATUS_HIT


def test_only_the_declared_source_is_scored():
    rows = _rows("machine:a", {"2016-01": 1, "2023-01": 9})
    for row in rows:
        row["source"] = "gdelt"
    result = score_bench(
        rows, _fixture([{"card_id": "machine:a", "expected_peak_decade": 2020}])
    )
    assert result["cases"][0]["status"] == STATUS_NO_DATA


# --- the numbers that must travel with the hit rate ------------------------ #


def test_majority_baseline_is_computed_from_the_fixture():
    rows = (
        _rows("machine:a", {"2016-01": 1, "2023-01": 9})
        + _rows("machine:b", {"2016-01": 1, "2023-01": 9})
        + _rows("machine:c", {"2016-01": 9, "2023-01": 1})
    )
    result = score_bench(
        rows,
        _fixture(
            [
                {"card_id": "machine:a", "expected_peak_decade": 2020},
                {"card_id": "machine:b", "expected_peak_decade": 2020},
                {"card_id": "machine:c", "expected_peak_decade": 2020},
            ]
        ),
    )
    # All three expect 2020s, so "always answer 2020s" scores 1.0 and the
    # observatory's 2/3 does not beat it.
    assert result["majority_baseline"] == 1.0
    assert result["hit_rate"] < result["majority_baseline"]
    assert result["beats_majority_baseline"] is False


def test_decade_means_and_trend_are_reported_beside_the_peak():
    """The peak is a max over months; the mean says where the mass is. When
    they disagree, a single news spike is outranking a decade-long plateau."""
    rows = _rows(
        "machine:a",
        {"2016-01": 100, "2016-02": 100, "2023-01": 150, "2023-02": 1},
    )
    result = score_bench(
        rows, _fixture([{"card_id": "machine:a", "expected_peak_decade": 2010}])
    )
    case = result["cases"][0]
    assert case["peak_decade"] == 2020  # the 2023-01 spike
    assert case["mean_peak_decade"] == 2010  # but the mass is in the 2010s
    assert case["trend"] == "falling"
    assert result["peak_trend_disagreements"] == 1


def test_decade_means_helper():
    rows = _rows("machine:a", {"2016-01": 10, "2017-01": 20, "2023-01": 6})
    assert decade_means(rows) == {2010: 15.0, 2020: 6.0}


# --- the shipped fixture --------------------------------------------------- #


def test_shipped_fixture_is_well_formed():
    fixture = yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))
    assert fixture["task"] == "peak_decade"
    assert fixture["source"] == "wikipedia_pageviews"
    cases = fixture["cases"]
    assert len(cases) >= 10
    for case in cases:
        assert case["card_id"].startswith("machine:")
        assert case["expected_peak_decade"] % 10 == 0
        # Every expectation must carry the reasoning that produced it —
        # that is what makes a later miss explainable rather than editable.
        assert case["rationale"].strip()
        assert case["confidence"]


def test_shipped_fixture_declares_a_beatable_baseline():
    """Guard against a fixture that is all one class: the majority baseline
    would be 1.0 and the benchmark could never demonstrate anything."""
    fixture = yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))
    decades = {c["expected_peak_decade"] for c in fixture["cases"]}
    assert len(decades) > 1
