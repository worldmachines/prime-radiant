"""Scaling harvest results into comparable series (WS2 — salience/normalize.py)."""

from __future__ import annotations

import math

from prime_radiant.salience.harvest import (
    STATUS_NOT_FOUND,
    STATUS_OK,
    HarvestPoint,
    HarvestResult,
)
from prime_radiant.salience.normalize import (
    SERIES_COLUMNS,
    build_series_rows,
    decade_of,
    split_period,
    to_atlas_series,
    to_yearly,
)


def _result(card_id: str, points: dict[str, float], *, term="T", status=STATUS_OK):
    return HarvestResult(
        request_fingerprint=f"fp-{card_id}-{term}",
        source="wikipedia_pageviews",
        source_version="v",
        card_id=card_id,
        term_set_id="ts",
        term=term,
        granularity="month",
        start="2015-07",
        end="2016-06",
        status=status,
        points=tuple(HarvestPoint(p, v) for p, v in sorted(points.items())),
        harvested_at="2026-08-09T00:00:00+00:00",
    )


# --- period parsing -------------------------------------------------------- #


def test_split_period_handles_month_year_and_decade():
    assert split_period("2015-07") == (2015, 7)
    assert split_period("2015") == (2015, None)
    assert split_period("1960s") == (1960, None)
    assert split_period("") == (None, None)


def test_decade_of():
    assert decade_of(2019) == 2010
    assert decade_of(2020) == 2020
    assert decade_of(None) is None


# --- scaling --------------------------------------------------------------- #


def test_normalized_is_the_series_own_shape():
    rows, _ = build_series_rows([_result("machine:a", {"2015-07": 5, "2015-08": 10})])
    assert [r["normalized"] for r in rows] == [0.5, 1.0]
    assert [r["value"] for r in rows] == [5.0, 10.0]


def test_shape_is_scale_free_so_two_machines_are_comparable():
    """A 10k-view machine and a 10M-view machine with the same arc must
    normalize identically — that is what makes a collapse detectable."""
    small, _ = build_series_rows([_result("machine:a", {"2015-07": 1e3, "2015-08": 1e4})])
    large, _ = build_series_rows([_result("machine:b", {"2015-07": 1e6, "2015-08": 1e7})])
    assert [r["normalized"] for r in small] == [r["normalized"] for r in large]


def test_normalized_global_is_logarithmic_across_the_source():
    rows, stats = build_series_rows(
        [
            _result("machine:small", {"2015-07": 10, "2015-08": 20}),
            _result("machine:big", {"2015-07": 1_000_000, "2015-08": 2_000_000}),
        ]
    )
    assert stats["source_max"]["wikipedia_pageviews/month"] == 2_000_000
    top = max(rows, key=lambda r: r["value"])
    assert top["normalized_global"] == 1.0
    small_rows = [r for r in rows if r["card_id"] == "machine:small"]
    expected = math.log1p(20) / math.log1p(2_000_000)
    assert small_rows[-1]["normalized_global"] == expected
    # Log, not linear: a 100,000x smaller machine still lands well off the floor.
    assert small_rows[-1]["normalized_global"] > 0.2


def test_all_zero_series_does_not_divide_by_zero():
    rows, _ = build_series_rows([_result("machine:a", {"2015-07": 0, "2015-08": 0})])
    assert [r["normalized"] for r in rows] == [0.0, 0.0]
    assert [r["normalized_global"] for r in rows] == [0.0, 0.0]


def test_only_successful_results_become_rows():
    rows, stats = build_series_rows(
        [
            _result("machine:a", {"2015-07": 1, "2015-08": 2}),
            _result("machine:b", {}, status=STATUS_NOT_FOUND),
        ]
    )
    assert {r["card_id"] for r in rows} == {"machine:a"}
    assert stats["cards"] == 1


def test_single_point_series_is_dropped_and_counted():
    rows, stats = build_series_rows([_result("machine:a", {"2015-07": 5})])
    assert rows == []
    assert stats["dropped_short_series"] == 1


def test_first_ranked_term_wins_a_card_and_the_other_is_not_merged():
    """The harvest loop stops at the first success, so a second term for the
    same card can only be a replay. Merging two titles' counts would invent a
    machine nobody looked at."""
    rows, _ = build_series_rows(
        [
            _result("machine:a", {"2015-07": 1, "2015-08": 2}, term="Best"),
            _result("machine:a", {"2015-07": 90, "2015-08": 90}, term="Worse"),
        ]
    )
    assert {r["term"] for r in rows} == {"Best"}
    assert [r["value"] for r in rows] == [1.0, 2.0]


def test_rows_carry_the_full_audit_trail_and_are_sorted():
    rows, _ = build_series_rows(
        [
            _result("machine:b", {"2015-08": 2, "2015-07": 1}),
            _result("machine:a", {"2015-07": 1, "2015-08": 2}),
        ]
    )
    assert set(rows[0]) == set(SERIES_COLUMNS)
    assert [(r["card_id"], r["period"]) for r in rows] == [
        ("machine:a", "2015-07"),
        ("machine:a", "2015-08"),
        ("machine:b", "2015-07"),
        ("machine:b", "2015-08"),
    ]
    assert rows[0]["request_fingerprint"]
    assert rows[0]["harvested_at"] == "2026-08-09T00:00:00+00:00"


# --- rollups --------------------------------------------------------------- #


def test_yearly_rollup_uses_the_mean_not_the_sum():
    """The window's first and last years are partial (the API floor is
    2015-07). Summing would draw a fake trough at both ends of every series."""
    rows, _ = build_series_rows(
        [
            _result(
                "machine:a",
                {"2015-07": 10, "2015-08": 20, "2016-01": 30, "2016-02": 30},
            )
        ]
    )
    yearly = {r["year"]: r["value"] for r in to_yearly(rows)}
    assert yearly == {2015: 15.0, 2016: 30.0}


def test_atlas_shape_matches_the_data_contract():
    """docs/ATLAS_DATA_CONTRACT.md: {var, machine, points:[[year, value, norm]]}
    sorted by year — so the exporter could adopt this file unchanged."""
    rows, _ = build_series_rows(
        [_result("machine:a", {"2016-01": 10, "2015-07": 5, "2015-08": 5})]
    )
    atlas = to_atlas_series(rows)
    assert len(atlas) == 1
    entry = atlas[0]
    assert entry["var"] == "salience:wikipedia_pageviews"
    assert entry["machine"] == "machine:a"
    assert [p[0] for p in entry["points"]] == [2015, 2016]
    assert all(len(p) == 3 for p in entry["points"])
    assert all(0.0 <= p[2] <= 1.0 for p in entry["points"])


def test_atlas_skips_single_year_series():
    rows, _ = build_series_rows([_result("machine:a", {"2015-07": 5, "2015-08": 6})])
    assert to_atlas_series(rows) == []
