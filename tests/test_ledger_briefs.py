"""Standing prophecy briefs (WS1, plan §6 + §15.1/§15.2/§15.3).

Covers window derivation, trigger sets + armed fraction, and the integrable ×
loading ranking rule. Synthetic fixtures only.
"""

from __future__ import annotations

import pytest

from prime_radiant.ledger.briefs import (
    DEFAULT_HORIZON_OPTIONS,
    INTERVENTION_BY_KIND,
    build_briefs,
)
from prime_radiant.ledger.prime_movers import SeriesFit, TrajectoryFit


def _fit(
    machine_id: str,
    var: str,
    cls: str,
    *,
    era: str = "MM",
    phase: str = "day",
    integrable: bool = False,
    limit: float | None = 1.0,
    confidence: float = 0.5,
) -> SeriesFit:
    return SeriesFit(
        machine_id=machine_id,
        var=var,
        fit=TrajectoryFit(
            trajectory_class=cls,
            rule="test",
            n_points=3,
            net=0.4,
            span=100.0,
            doubling_estimate=None,
            limit_estimate=limit,
            confidence=confidence,
        ),
        terminal_era=era,
        terminal_phase=phase,
        first_year=1900.0,
        last_year=2000.0,
        last_value=0.6,
        integrable=integrable,
        eras=(era,),
    )


def _pm(
    var: str,
    cls: str,
    machines: list[str],
    *,
    integrable: bool = False,
    limit: float | None = 1.0,
    confidence: float = 0.5,
) -> dict:
    return {
        "id": f"pm:{var}:{cls}",
        "var": var,
        "machine_ids": sorted(machines),
        "trajectory_class": cls,
        "integrable": integrable,
        "doubling_estimate": None,
        "limit_estimate": limit,
        "confidence": confidence,
        "sources": sorted(machines),
    }


def _tension(
    tid: str,
    machines: list[str],
    *,
    kind: str = "legitimacy_debt",
    phase: str | None = "loading",
    rupture_signal: str | None = "Consent is publicly withdrawn.",
) -> dict:
    return {
        "id": tid,
        "machines": machines,
        "kind": kind,
        "claim": "A stated contradiction.",
        "rupture_signal": rupture_signal,
        "phase": phase,
        "source_card": machines[0],
        "provenance": "card_heading",
    }


# --------------------------------------------------------------------------- #
# Assembly basics                                                              #
# --------------------------------------------------------------------------- #


def test_brief_carries_every_documented_column() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", integrable=True)]
    briefs = build_briefs([_pm("heretic_density", "compounding", ["m:a"],
                               integrable=True)], fits, [])
    assert len(briefs) == 1
    assert set(briefs[0]) == {
        "id", "prime_movers", "tensions", "era_phase", "horizon_options",
        "question", "window", "trigger_conditions", "armed_fraction", "rank",
    }


def test_question_ends_with_raos_closing_move() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    briefs = build_briefs([_pm("heretic_density", "compounding", ["m:a"])], fits, [])
    assert briefs[0]["question"].endswith(
        "What proper prophecies are suggested by this trend?"
    )


def test_brief_references_its_prime_mover_by_id() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    briefs = build_briefs([_pm("heretic_density", "compounding", ["m:a"])], fits, [])
    assert briefs[0]["prime_movers"] == ["pm:heretic_density:compounding"]


def test_horizon_options_come_from_the_era_menu() -> None:
    fits = [
        _fit("m:a", "heretic_density", "compounding", era="MM"),
        _fit("m:b", "heretic_density", "compounding", era="LM"),
    ]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a", "m:b"])], fits, []
    )
    by_era = {b["era_phase"].split(":")[0]: b for b in briefs}
    assert by_era["MM"]["horizon_options"] == DEFAULT_HORIZON_OPTIONS["MM"]
    assert by_era["LM"]["horizon_options"] == DEFAULT_HORIZON_OPTIONS["LM"]


def test_briefs_are_scoped_per_era() -> None:
    """One prime mover live in three eras yields one brief per era."""
    fits = [
        _fit("m:a", "heretic_density", "compounding", era="MM"),
        _fit("m:b", "heretic_density", "compounding", era="DM"),
        _fit("m:c", "heretic_density", "compounding", era="LM"),
    ]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a", "m:b", "m:c"])], fits, []
    )
    assert {b["era_phase"].split(":")[0] for b in briefs} == {"MM", "DM", "LM"}


def test_era_phase_uses_the_dominant_terminal_phase() -> None:
    fits = [
        _fit("m:a", "heretic_density", "compounding", phase="day"),
        _fit("m:b", "heretic_density", "compounding", phase="day"),
        _fit("m:c", "heretic_density", "compounding", phase="dusk"),
    ]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a", "m:b", "m:c"])], fits, []
    )
    assert briefs[0]["era_phase"] == "MM:day"


def test_max_briefs_per_era_caps_the_output() -> None:
    fits, movers = [], []
    for i in range(20):
        var = f"var_{i}"
        fits.append(_fit("m:a", var, "linear"))
        movers.append(_pm(var, "linear", ["m:a"]))
    briefs = build_briefs(movers, fits, [], params={"max_briefs_per_era": 5})
    assert len(briefs) == 5


def test_empty_inputs_yield_no_briefs() -> None:
    assert build_briefs([], [], []) == []


# --------------------------------------------------------------------------- #
# Pre-augmentation behaviour (today's real state)                              #
# --------------------------------------------------------------------------- #


def test_briefs_generate_from_prime_movers_alone_when_no_tensions_exist() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", integrable=True)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], integrable=True)], fits, []
    )
    assert len(briefs) == 1
    assert briefs[0]["tensions"] == []


def test_absent_tensions_are_noted_in_the_question() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    briefs = build_briefs([_pm("heretic_density", "compounding", ["m:a"])], fits, [])
    assert "No '## Tensions' heading is parsed" in briefs[0]["question"]


def test_integrable_movers_say_so_in_the_question() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", integrable=True)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], integrable=True)], fits, []
    )
    assert "must eventually discharge or saturate" in briefs[0]["question"]


# --------------------------------------------------------------------------- #
# §15.1 — the window block                                                     #
# --------------------------------------------------------------------------- #


def test_window_opening_signal_comes_from_the_tension_rupture_signal() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    tension = _tension("tn:1", ["m:a"], rupture_signal="A rival body is chartered.")
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"])], fits, [tension]
    )
    window = briefs[0]["window"]
    assert window["opening_signal"] == "A rival body is chartered."
    assert window["opening_signal_source"] == "tension_rupture_signal"


def test_window_falls_back_to_the_prime_mover_threshold_without_tensions() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], limit=1.0)], fits, []
    )
    window = briefs[0]["window"]
    assert window["opening_signal_source"] == "prime_mover_threshold"
    assert "0.85" in window["opening_signal"]


def test_window_opening_signal_is_null_when_nothing_is_derivable() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", limit=None)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], limit=None)], fits, []
    )
    window = briefs[0]["window"]
    assert window["opening_signal"] is None
    assert window["opening_signal_source"] is None


def test_matched_intervention_is_derived_from_the_tension_kind() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    tension = _tension("tn:1", ["m:a"], kind="heretic_incubation")
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"])], fits, [tension]
    )
    assert briefs[0]["window"]["matched_intervention"] == (
        INTERVENTION_BY_KIND["heretic_incubation"]
    )


def test_matched_intervention_is_null_without_a_tension() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    briefs = build_briefs([_pm("heretic_density", "compounding", ["m:a"])], fits, [])
    assert briefs[0]["window"]["matched_intervention"] is None


def test_closing_condition_uses_the_declared_bound_when_present() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", limit=20.0)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], limit=20.0)], fits, []
    )
    assert "declared bound 20" in briefs[0]["window"]["closing_condition"]


def test_closing_condition_is_null_with_no_bound_and_no_tension() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", limit=None)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], limit=None)], fits, []
    )
    assert briefs[0]["window"]["closing_condition"] is None


def test_counterfactual_discriminator_names_a_real_control_group() -> None:
    """Machines on a different trajectory for the same variable are the control."""
    fits = [
        _fit("m:a", "heretic_density", "compounding"),
        _fit("m:control", "heretic_density", "decaying"),
    ]
    movers = [
        _pm("heretic_density", "compounding", ["m:a"]),
        _pm("heretic_density", "decaying", ["m:control"]),
    ]
    briefs = build_briefs(movers, fits, [])
    compounding = next(b for b in briefs if "compounding" in b["id"])
    assert "m:control" in compounding["window"]["counterfactual_discriminator"]


def test_counterfactual_discriminator_is_null_without_a_control_group() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    briefs = build_briefs([_pm("heretic_density", "compounding", ["m:a"])], fits, [])
    assert briefs[0]["window"]["counterfactual_discriminator"] is None


# --------------------------------------------------------------------------- #
# §15.2 — trigger conditions + armed fraction                                  #
# --------------------------------------------------------------------------- #


def test_rupture_signals_become_trigger_conditions() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding")]
    tension = _tension("tn:1", ["m:a"], rupture_signal="A rival body is chartered.")
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"])], fits, [tension]
    )
    kinds = [t["kind"] for t in briefs[0]["trigger_conditions"]]
    assert "rupture_signal" in kinds
    rupture = next(
        t for t in briefs[0]["trigger_conditions"] if t["kind"] == "rupture_signal"
    )
    assert rupture["condition"] == "A rival body is chartered."
    assert rupture["source"] == "tn:1"


def test_prime_mover_threshold_is_a_trigger_condition() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", limit=1.0)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], limit=1.0)], fits, []
    )
    threshold = next(
        t for t in briefs[0]["trigger_conditions"]
        if t["kind"] == "prime_mover_threshold"
    )
    assert threshold["source"] == "pm:heretic_density:compounding"
    assert "0.85" in threshold["condition"]


def test_integrable_movers_add_a_discharge_trigger() -> None:
    fits = [_fit("m:a", "heretic_density", "compounding", integrable=True)]
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], integrable=True)], fits, []
    )
    kinds = [t["kind"] for t in briefs[0]["trigger_conditions"]]
    assert "integrable_discharge" in kinds


def test_non_integrable_movers_have_no_discharge_trigger() -> None:
    fits = [_fit("m:a", "narrative_coherence", "compounding", integrable=False)]
    briefs = build_briefs(
        [_pm("narrative_coherence", "compounding", ["m:a"], integrable=False)],
        fits, [],
    )
    kinds = [t["kind"] for t in briefs[0]["trigger_conditions"]]
    assert "integrable_discharge" not in kinds


def test_currently_armed_is_unknowable_at_trunk_level_today() -> None:
    """§15.2: nothing is armed until WS2/intake wires real observations."""
    fits = [_fit("m:a", "heretic_density", "compounding", integrable=True)]
    tension = _tension("tn:1", ["m:a"])
    briefs = build_briefs(
        [_pm("heretic_density", "compounding", ["m:a"], integrable=True)],
        fits, [tension],
    )
    triggers = briefs[0]["trigger_conditions"]
    assert triggers, "expected at least one trigger condition"
    assert all(t["currently_armed"] is None for t in triggers)
    assert briefs[0]["armed_fraction"] == 0.0


def test_armed_fraction_is_zero_when_there_are_no_triggers() -> None:
    fits = [_fit("m:a", "narrative_coherence", "compounding", limit=None)]
    briefs = build_briefs(
        [_pm("narrative_coherence", "compounding", ["m:a"], limit=None)], fits, []
    )
    assert briefs[0]["trigger_conditions"] == []
    assert briefs[0]["armed_fraction"] == 0.0


def test_tensions_without_a_rupture_signal_contribute_no_trigger() -> None:
    fits = [_fit("m:a", "narrative_coherence", "compounding", limit=None)]
    tension = _tension("tn:1", ["m:a"], rupture_signal=None)
    briefs = build_briefs(
        [_pm("narrative_coherence", "compounding", ["m:a"], limit=None)],
        fits, [tension],
    )
    assert briefs[0]["tensions"] == ["tn:1"]
    assert briefs[0]["trigger_conditions"] == []


# --------------------------------------------------------------------------- #
# §15.3 — integrable × loading ranking                                         #
# --------------------------------------------------------------------------- #


def test_integrable_paired_with_loading_tension_ranks_first() -> None:
    """The cycle-crosses-threshold-triggers-event candidate outranks everything."""
    fits = [
        _fit("m:a", "heretic_density", "compounding", integrable=True),
        _fit("m:b", "narrative_coherence", "compounding", integrable=False),
        _fit("m:c", "mm_byproduct_load", "compounding", integrable=True),
    ]
    movers = [
        _pm("heretic_density", "compounding", ["m:a"], integrable=True),
        _pm("narrative_coherence", "compounding", ["m:b"], integrable=False),
        _pm("mm_byproduct_load", "compounding", ["m:c"], integrable=True),
    ]
    tensions = [
        # Loading tension on the integrable mover — the §15.3 pair.
        _tension("tn:loading", ["m:a"], phase="loading"),
        # Loading tension on a NON-integrable mover — must rank below.
        _tension("tn:other", ["m:b"], phase="loading"),
    ]
    briefs = build_briefs(movers, fits, tensions)
    assert briefs[0]["id"] == "brief:MM:heretic_density:compounding"
    assert briefs[0]["rank"] == 1
    # Integrable-without-loading still beats loading-without-integrable.
    order = [b["id"] for b in briefs]
    assert order.index("brief:MM:mm_byproduct_load:compounding") < order.index(
        "brief:MM:narrative_coherence:compounding"
    )


def test_non_loading_tensions_do_not_earn_the_pairing_bonus() -> None:
    fits = [
        _fit("m:a", "heretic_density", "compounding", integrable=True),
        _fit("m:c", "mm_byproduct_load", "compounding", integrable=True),
    ]
    movers = [
        _pm("heretic_density", "compounding", ["m:a"], integrable=True),
        _pm("mm_byproduct_load", "compounding", ["m:c"], integrable=True),
    ]
    # A latent tension on heretic_density; mm_byproduct_load gets a loading one.
    tensions = [
        _tension("tn:latent", ["m:a"], phase="latent"),
        _tension("tn:loading", ["m:c"], phase="loading"),
    ]
    briefs = build_briefs(movers, fits, tensions)
    assert briefs[0]["id"] == "brief:MM:mm_byproduct_load:compounding"


def test_ranks_are_dense_and_start_at_one() -> None:
    fits = [
        _fit("m:a", "heretic_density", "compounding", integrable=True),
        _fit("m:b", "narrative_coherence", "linear"),
        _fit("m:c", "opp_strength", "decaying"),
    ]
    movers = [
        _pm("heretic_density", "compounding", ["m:a"], integrable=True),
        _pm("narrative_coherence", "linear", ["m:b"]),
        _pm("opp_strength", "decaying", ["m:c"]),
    ]
    briefs = build_briefs(movers, fits, [])
    assert [b["rank"] for b in briefs] == [1, 2, 3]


def test_compounding_outranks_linear_all_else_equal() -> None:
    fits = [
        _fit("m:a", "narrative_coherence", "compounding"),
        _fit("m:b", "opp_strength", "linear"),
    ]
    movers = [
        _pm("narrative_coherence", "compounding", ["m:a"]),
        _pm("opp_strength", "linear", ["m:b"]),
    ]
    briefs = build_briefs(movers, fits, [])
    assert briefs[0]["id"] == "brief:MM:narrative_coherence:compounding"


def test_tensions_attach_via_machine_overlap_only() -> None:
    fits = [
        _fit("m:a", "heretic_density", "compounding"),
        _fit("m:b", "opp_strength", "compounding"),
    ]
    movers = [
        _pm("heretic_density", "compounding", ["m:a"]),
        _pm("opp_strength", "compounding", ["m:b"]),
    ]
    briefs = build_briefs(movers, fits, [_tension("tn:1", ["m:a"])])
    by_id = {b["id"]: b for b in briefs}
    assert by_id["brief:MM:heretic_density:compounding"]["tensions"] == ["tn:1"]
    assert by_id["brief:MM:opp_strength:compounding"]["tensions"] == []


def test_briefs_are_deterministic_across_input_order() -> None:
    fits = [
        _fit("m:a", "heretic_density", "compounding", integrable=True),
        _fit("m:b", "narrative_coherence", "linear"),
        _fit("m:c", "opp_strength", "decaying", era="LM"),
    ]
    movers = [
        _pm("heretic_density", "compounding", ["m:a"], integrable=True),
        _pm("narrative_coherence", "linear", ["m:b"]),
        _pm("opp_strength", "decaying", ["m:c"]),
    ]
    tensions = [_tension("tn:1", ["m:a"]), _tension("tn:2", ["m:c"], phase="latent")]
    first = build_briefs(movers, fits, tensions)
    second = build_briefs(
        list(reversed(movers)), list(reversed(fits)), list(reversed(tensions))
    )
    assert first == second


def test_fits_with_no_terminal_era_are_ignored() -> None:
    fit = _fit("m:a", "heretic_density", "compounding")
    fit = SeriesFit(
        machine_id=fit.machine_id, var=fit.var, fit=fit.fit, terminal_era=None,
        terminal_phase=None, first_year=fit.first_year, last_year=fit.last_year,
        last_value=fit.last_value, integrable=fit.integrable, eras=(),
    )
    assert build_briefs([_pm("heretic_density", "compounding", ["m:a"])], [fit], []) == []


@pytest.mark.parametrize("kind", sorted(INTERVENTION_BY_KIND))
def test_every_tension_kind_maps_to_an_intervention(kind: str) -> None:
    assert INTERVENTION_BY_KIND[kind].strip()
