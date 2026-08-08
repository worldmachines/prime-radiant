"""Prime-mover trajectory classification (WS1, plan §6 + §15.3).

Synthetic fixtures only — no network, no DuckDB, no card files.
"""

from __future__ import annotations

import pytest

from prime_radiant.ledger.prime_movers import (
    DEFAULT_THRESHOLDS,
    TRAJECTORY_CLASSES,
    SeriesPoint,
    aggregate_prime_movers,
    build_prime_movers,
    classify_trajectory,
    extract_series,
    fit_series,
)
from prime_radiant.ledger.registry import (
    INTEGRABLE_BY_VARIABLE,
    integrable_rationale,
    is_integrable,
    registry_coverage_gaps,
)
from prime_radiant.schema import CANONICAL_STATE_VARIABLE_NAMES


# --------------------------------------------------------------------------- #
# Helpers                                                                      #
# --------------------------------------------------------------------------- #


def _pts(
    pairs: list[tuple[float, float]],
    *,
    rng: tuple[float, float] | None = None,
    conf: float | None = None,
) -> list[SeriesPoint]:
    return [
        SeriesPoint(year=y, value=v, normalization_range=rng, confidence=conf)
        for y, v in pairs
    ]


def _snapshot(
    card_id: str,
    year_from: int,
    year_to: int,
    variables: dict[str, object],
    *,
    era: str = "MM",
    phase: str = "day",
    snap_id: str | None = None,
    rng: tuple[float, float] | None = None,
    conf: float | None = None,
) -> dict:
    return {
        "id": snap_id or f"{card_id}:{year_from}",
        "card_id": card_id,
        "era": era,
        "phase": phase,
        "year_from": year_from,
        "year_to": year_to,
        "state": {
            "state_variables": [
                {
                    "name": name,
                    "value": value,
                    **({"normalization_range": list(rng)} if rng else {}),
                    **({"confidence": conf} if conf is not None else {}),
                }
                for name, value in variables.items()
            ]
        },
    }


# --------------------------------------------------------------------------- #
# The curated integrable registry (§15.3)                                      #
# --------------------------------------------------------------------------- #


def test_integrable_registry_covers_every_canonical_name_exactly() -> None:
    """No canonical name may silently default to False, and no stale entries."""
    missing, extra = registry_coverage_gaps()
    assert missing == [], f"canonical names with no curated integrable entry: {missing}"
    assert extra == [], f"curated entries for non-canonical names: {extra}"
    assert len(INTEGRABLE_BY_VARIABLE) == len(CANONICAL_STATE_VARIABLE_NAMES)


def test_every_integrable_entry_carries_a_rationale() -> None:
    for name, (_flag, reason) in INTEGRABLE_BY_VARIABLE.items():
        assert reason.strip(), f"{name} has an empty rationale"
        assert len(reason) > 30, f"{name}'s rationale is too thin to review: {reason!r}"


@pytest.mark.parametrize(
    "var",
    [
        "mm_byproduct_load",           # byproducts pile up until discharged
        "excess_complexity_index",     # Tainter accumulation
        "heretic_density",             # elite overproduction analogue
        "pace_layer_mismatch_stress",  # literal tectonic stress
        "regime_fragility_counter",    # monotone counter toward failure
        "legibility_coverage",         # bounded accumulation → saturation
    ],
)
def test_known_integrable_variables(var: str) -> None:
    assert is_integrable(var) is True
    assert integrable_rationale(var)


@pytest.mark.parametrize(
    "var",
    [
        "narrative_coherence",              # a quality, not a stock
        "coordination_yield_index",         # a ratio
        "energy_rate_density",              # a rate
        "network_centrality",               # positional
        "delanda_territorialization",       # oscillates by construction
        "marginal_benefit_of_complexity",   # a derivative of the stock
    ],
)
def test_known_non_integrable_variables(var: str) -> None:
    assert is_integrable(var) is False


def test_unknown_variable_defaults_to_not_integrable() -> None:
    """Rule 4: ambiguity resolves to False so we never manufacture a fake cycle."""
    assert is_integrable("not_a_registry_name") is False
    assert integrable_rationale("not_a_registry_name") is None


# --------------------------------------------------------------------------- #
# Classifier — skips                                                           #
# --------------------------------------------------------------------------- #


def test_single_point_is_not_a_trajectory() -> None:
    assert classify_trajectory(_pts([(1900, 0.5)])) == "single_point"


def test_empty_series_is_skipped() -> None:
    assert classify_trajectory([]) == "single_point"


def test_zero_time_span_is_skipped() -> None:
    """Same-year observations collapse to one point, leaving no span to fit."""
    pts = [
        SeriesPoint(year=1900, value=0.2, snapshot_id="a"),
        SeriesPoint(year=1900, value=0.8, snapshot_id="b"),
    ]
    assert classify_trajectory(pts) == "single_point"


# --------------------------------------------------------------------------- #
# Classifier — the four classes                                                #
# --------------------------------------------------------------------------- #


def test_net_decline_is_decaying() -> None:
    fit = classify_trajectory(_pts([(1900, 0.8), (1950, 0.6), (2000, 0.3)]))
    assert fit.trajectory_class == "decaying"
    assert fit.rule == "net_decline"
    assert fit.net == pytest.approx(-0.5)


def test_flat_series_is_linear() -> None:
    fit = classify_trajectory(_pts([(1900, 0.30), (2000, 0.305)]))
    assert fit.trajectory_class == "linear"
    assert fit.rule == "flat"


def test_flat_at_ceiling_is_saturating() -> None:
    """A plateau at the declared bound is saturation, not a zero-slope line."""
    fit = classify_trajectory(_pts([(1900, 0.95), (2000, 0.955)], rng=(0.0, 1.0)))
    assert fit.trajectory_class == "saturating"
    assert fit.rule == "flat_at_ceiling"


def test_rising_into_the_declared_ceiling_is_saturating() -> None:
    """Rule 4a: a declared bound outranks curvature."""
    fit = classify_trajectory(
        _pts([(1900, 0.2), (1950, 0.6), (2000, 0.95)], rng=(0.0, 1.0))
    )
    assert fit.trajectory_class == "saturating"
    assert fit.rule == "ceiling"


def test_accelerating_curvature_is_compounding() -> None:
    fit = classify_trajectory(_pts([(1900, 0.10), (1950, 0.15), (2000, 0.40)]))
    assert fit.trajectory_class == "compounding"
    assert fit.rule == "curvature_accelerating"


def test_decelerating_curvature_is_saturating() -> None:
    fit = classify_trajectory(_pts([(1900, 0.10), (1950, 0.40), (2000, 0.45)]))
    assert fit.trajectory_class == "saturating"
    assert fit.rule == "curvature_decelerating"


def test_steady_curvature_is_linear() -> None:
    fit = classify_trajectory(_pts([(1900, 0.10), (1950, 0.30), (2000, 0.50)]))
    assert fit.trajectory_class == "linear"
    assert fit.rule == "curvature_steady"


def test_rise_then_rolloff_is_saturating() -> None:
    fit = classify_trajectory(_pts([(1900, 0.10), (1950, 0.60), (2000, 0.55)]))
    assert fit.trajectory_class == "saturating"
    assert fit.rule == "late_rolloff"


def test_dip_then_rise_is_compounding() -> None:
    fit = classify_trajectory(_pts([(1900, 0.30), (1950, 0.25), (2000, 0.70)]))
    assert fit.trajectory_class == "compounding"
    assert fit.rule == "recovery_acceleration"


def test_two_point_doubling_is_compounding() -> None:
    """Rule 4c: curvature is unobservable at n=2, so a full doubling is required."""
    fit = classify_trajectory(_pts([(1900, 0.2), (2000, 0.5)]))
    assert fit.trajectory_class == "compounding"
    assert fit.rule == "two_point_doubling_proxy"


def test_two_point_modest_rise_is_linear() -> None:
    fit = classify_trajectory(_pts([(1900, 0.40), (2000, 0.55)]))
    assert fit.trajectory_class == "linear"
    assert fit.rule == "two_point_default"


def test_two_point_rise_from_zero_cannot_use_the_ratio_proxy() -> None:
    """Division by zero must not crash; the conservative branch takes over."""
    fit = classify_trajectory(_pts([(1900, 0.0), (2000, 0.4)]))
    assert fit.trajectory_class == "linear"
    assert fit.doubling_estimate is None


def test_every_fit_lands_in_the_documented_enum() -> None:
    series = [
        _pts([(1900, 0.8), (2000, 0.2)]),
        _pts([(1900, 0.1), (1950, 0.15), (2000, 0.5)]),
        _pts([(1900, 0.1), (1950, 0.3), (2000, 0.5)]),
        _pts([(1900, 0.9), (2000, 0.95)], rng=(0.0, 1.0)),
    ]
    for pts in series:
        fit = classify_trajectory(pts)
        assert fit.trajectory_class in TRAJECTORY_CLASSES


# --------------------------------------------------------------------------- #
# Classifier — derived estimates                                               #
# --------------------------------------------------------------------------- #


def test_doubling_estimate_only_on_compounding_and_matches_closed_form() -> None:
    fit = classify_trajectory(_pts([(1900, 0.2), (2000, 0.8)]))
    assert fit.trajectory_class == "compounding"
    # 0.2 → 0.8 is two doublings across 100 years.
    assert fit.doubling_estimate == pytest.approx(50.0, abs=0.01)

    linear = classify_trajectory(_pts([(1900, 0.10), (1950, 0.30), (2000, 0.50)]))
    assert linear.trajectory_class == "linear"
    assert linear.doubling_estimate is None


def test_limit_estimate_follows_the_direction_of_travel() -> None:
    rising = classify_trajectory(_pts([(1900, 0.1), (2000, 0.3)], rng=(0.0, 20.0)))
    assert rising.limit_estimate == 20.0
    falling = classify_trajectory(_pts([(1900, 8.0), (2000, 2.0)], rng=(0.0, 20.0)))
    assert falling.trajectory_class == "decaying"
    assert falling.limit_estimate == 0.0


def test_limit_estimate_is_none_without_a_declared_range() -> None:
    """Only card-declared bounds count — prose is never mined for limits."""
    assert classify_trajectory(_pts([(1900, 0.1), (2000, 0.3)])).limit_estimate is None


def test_confidence_discounts_short_series_and_honours_declared_confidence() -> None:
    two = classify_trajectory(_pts([(1900, 0.1), (2000, 0.30)], conf=0.8))
    assert two.n_points == 2
    assert two.confidence == pytest.approx(0.8 * 0.6)

    three = classify_trajectory(
        _pts([(1900, 0.1), (1950, 0.2), (2000, 0.30)], conf=0.8)
    )
    assert three.n_points == 3
    assert three.confidence == pytest.approx(0.8 * 0.8)
    assert three.confidence > two.confidence


def test_confidence_falls_back_to_the_configured_default() -> None:
    fit = classify_trajectory(_pts([(1900, 0.1), (2000, 0.3)]))
    expected = DEFAULT_THRESHOLDS["default_point_confidence"] * 0.6
    assert fit.confidence == pytest.approx(expected)


def test_thresholds_are_overridable() -> None:
    pts = _pts([(1900, 0.40), (2000, 0.55)])
    assert classify_trajectory(pts).trajectory_class == "linear"
    loosened = classify_trajectory(pts, thresholds={"n2_compounding_ratio": 1.2})
    assert loosened.trajectory_class == "compounding"


# --------------------------------------------------------------------------- #
# Series extraction                                                            #
# --------------------------------------------------------------------------- #


def test_extract_series_reads_the_real_ingest_snapshot_shape() -> None:
    snaps = [
        _snapshot("m:a", 1900, 1950, {"legibility_coverage": 0.2}),
        _snapshot("m:a", 1950, 2000, {"legibility_coverage": 0.6}),
    ]
    series = extract_series(snaps)
    assert set(series) == {("m:a", "legibility_coverage")}
    points = series[("m:a", "legibility_coverage")]
    assert [p.value for p in points] == [0.2, 0.6]
    # Year is the midpoint of each snapshot's range.
    assert [p.year for p in points] == [1925.0, 1975.0]


def test_extract_series_reads_a_flat_state_mapping() -> None:
    """Lightweight fixtures store `state` as {name: value}; both shapes work."""
    snaps = [
        {"id": "s1", "card_id": "m:a", "year_from": 1900, "year_to": 1900,
         "state": {"heretic_density": 0.2}},
        {"id": "s2", "card_id": "m:a", "year_from": 2000, "year_to": 2000,
         "state": {"heretic_density": 0.5}},
    ]
    series = extract_series(snaps)
    assert [p.value for p in series[("m:a", "heretic_density")]] == [0.2, 0.5]


def test_extract_series_rewrites_aliases_to_canonical_names() -> None:
    snaps = [
        _snapshot("m:a", 1900, 1900, {"legibility": 0.2}),
        _snapshot("m:a", 2000, 2000, {"legibility_coverage": 0.6}),
    ]
    series = extract_series(snaps)
    assert set(series) == {("m:a", "legibility_coverage")}
    assert len(series[("m:a", "legibility_coverage")]) == 2


def test_extract_series_drops_non_registry_names_when_restricted() -> None:
    snaps = [_snapshot("m:a", 1900, 1900, {"totally_made_up": 0.2})]
    assert extract_series(snaps) == {}
    loose = extract_series(snaps, restrict_to_registry=False)
    assert ("m:a", "totally_made_up") in loose


def test_extract_series_coerces_booleans_and_drops_non_numerics() -> None:
    snaps = [
        _snapshot("m:a", 1900, 1900, {
            "pace_layer_mismatch_stress": False,
            "class_agency_delta": {"Labor": -0.3},
            "regime": "complicated",
        }),
        _snapshot("m:a", 2000, 2000, {"pace_layer_mismatch_stress": True}),
    ]
    series = extract_series(snaps)
    assert set(series) == {("m:a", "pace_layer_mismatch_stress")}
    assert [p.value for p in series[("m:a", "pace_layer_mismatch_stress")]] == [0.0, 1.0]


def test_extract_series_averages_same_year_observations() -> None:
    snaps = [
        _snapshot("m:a", 1900, 1900, {"opp_strength": 0.2}, snap_id="s1"),
        _snapshot("m:a", 1900, 1900, {"opp_strength": 0.4}, snap_id="s2"),
        _snapshot("m:a", 2000, 2000, {"opp_strength": 0.9}, snap_id="s3"),
    ]
    points = extract_series(snaps)[("m:a", "opp_strength")]
    assert [p.value for p in points] == [pytest.approx(0.3), 0.9]


def test_extract_series_skips_snapshots_with_no_usable_year() -> None:
    snaps = [{"id": "s1", "card_id": "m:a", "state": {"opp_strength": 0.2}}]
    assert extract_series(snaps) == {}


def test_extract_series_tolerates_empty_input() -> None:
    assert extract_series([]) == {}


# --------------------------------------------------------------------------- #
# Fitting + aggregation                                                        #
# --------------------------------------------------------------------------- #


def test_fit_series_records_skips_with_reasons() -> None:
    snaps = [_snapshot("m:a", 1900, 1950, {"opp_strength": 0.3})]
    fits, skipped = fit_series(snaps)
    assert fits == []
    assert len(skipped) == 1
    assert skipped[0].reason == "single_point"
    assert skipped[0].machine_id == "m:a"
    assert skipped[0].var == "opp_strength"


def test_fit_series_captures_terminal_era_and_phase_for_briefs() -> None:
    snaps = [
        _snapshot("m:a", 1900, 1950, {"heretic_density": 0.1}, era="MM", phase="day"),
        _snapshot("m:a", 1950, 2000, {"heretic_density": 0.4}, era="DM", phase="dawn"),
    ]
    fits, _ = fit_series(snaps)
    assert len(fits) == 1
    assert fits[0].terminal_era == "DM"
    assert fits[0].terminal_phase == "dawn"
    assert fits[0].eras == ("MM", "DM")
    assert fits[0].integrable is True


def test_aggregate_groups_by_variable_and_class() -> None:
    snaps = [
        # Two machines compounding on the same variable.
        _snapshot("m:a", 1900, 1900, {"heretic_density": 0.1}),
        _snapshot("m:a", 2000, 2000, {"heretic_density": 0.4}),
        _snapshot("m:b", 1900, 1900, {"heretic_density": 0.1}),
        _snapshot("m:b", 2000, 2000, {"heretic_density": 0.3}),
        # A third machine decaying on it.
        _snapshot("m:c", 1900, 1900, {"heretic_density": 0.8}),
        _snapshot("m:c", 2000, 2000, {"heretic_density": 0.2}),
    ]
    rows, fits, _ = build_prime_movers(snaps)
    by_id = {r["id"]: r for r in rows}
    assert set(by_id) == {
        "pm:heretic_density:compounding",
        "pm:heretic_density:decaying",
    }
    compounding = by_id["pm:heretic_density:compounding"]
    assert compounding["machine_ids"] == ["m:a", "m:b"]
    assert compounding["sources"] == ["m:a", "m:b"]
    assert compounding["var"] == "heretic_density"
    assert compounding["integrable"] is True
    assert by_id["pm:heretic_density:decaying"]["machine_ids"] == ["m:c"]
    assert len(fits) == 3


def test_aggregate_emits_every_documented_column() -> None:
    snaps = [
        _snapshot("m:a", 1900, 1900, {"heretic_density": 0.1}, rng=(0.0, 1.0)),
        _snapshot("m:a", 2000, 2000, {"heretic_density": 0.4}, rng=(0.0, 1.0)),
    ]
    rows, _, _ = build_prime_movers(snaps)
    assert set(rows[0]) == {
        "id", "var", "machine_ids", "trajectory_class", "integrable",
        "doubling_estimate", "limit_estimate", "confidence", "sources",
    }


def test_aggregate_on_empty_corpus_is_empty_not_an_error() -> None:
    rows, fits, skipped = build_prime_movers([])
    assert (rows, fits, skipped) == ([], [], [])
    assert aggregate_prime_movers([]) == []


def test_prime_movers_are_deterministic() -> None:
    snaps = [
        _snapshot("m:b", 1900, 1900, {"heretic_density": 0.1, "opp_strength": 0.7}),
        _snapshot("m:a", 1900, 1900, {"heretic_density": 0.3}),
        _snapshot("m:a", 2000, 2000, {"heretic_density": 0.9}),
        _snapshot("m:b", 2000, 2000, {"heretic_density": 0.4, "opp_strength": 0.2}),
    ]
    first, _, _ = build_prime_movers(snaps)
    second, _, _ = build_prime_movers(list(reversed(snaps)))
    assert first == second
