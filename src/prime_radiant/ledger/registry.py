"""Curated `integrable` classification over the canonical state-variable registry.

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §15.3.

A variable is **integrable** when it *accumulates* such that it must eventually
**discharge or saturate** — tectonic-pressure-shaped. This is the guardrail that
separates true cycles (which have an integrable quantity with underlying physics —
tectonic stress must discharge; elite overproduction must resolve) from "principle
cyclical thinking" (Elliott-wave crackpottery: a detected cycle plus a just-so
narrative).

The classification is a **deterministic curated mapping**, never a model call:
identical registry in → identical flags out, forever. Each entry carries the
reasoning that produced it so a reviewer can contest a specific call rather than
the whole table.

The decision test applied to each name, in order:

1. **Stock or level?** Does the quantity have a reservoir semantics — does it
   integrate a flow over time? Rates, ratios, shares, densities, positional
   measures and categorical flags are levels, not stocks → ``False``.
2. **Bounded accumulation?** Coverage/adoption/penetration fractions accumulate
   monotonically toward a ceiling — that is *saturation*, the second half of the
   §15.3 disjunction → ``True``.
3. **Pressure with a discharge event?** Does the accumulation build toward a
   release (collapse, rupture, revolution, cleanup, controversy)? → ``True``.
4. **Otherwise** ``False``. The default is deliberately conservative: a false
   ``True`` manufactures a fake cycle, which is exactly the failure mode §15.3
   tells us to reject, so ambiguity resolves to ``False``.

Only ``True`` variables are eligible for the §15.3 preferential pairing with
`loading`-phase tensions in brief ranking.
"""

from __future__ import annotations

from prime_radiant.schema import CANONICAL_STATE_VARIABLE_NAMES

# name -> (integrable, rationale)
INTEGRABLE_BY_VARIABLE: dict[str, tuple[bool, str]] = {
    # --- MM core ---------------------------------------------------------- #
    "legibility_coverage": (
        True,
        "Coverage fraction: the state's legibility project accumulates monotonically "
        "over a population and saturates at total coverage. Test 2.",
    ),
    "cadastral_coverage": (
        True,
        "Coverage fraction over land; same bounded-accumulation shape as "
        "legibility_coverage. Test 2.",
    ),
    "print_titles_per_capita": (
        False,
        "A per-capita production rate, not a stock — it rises and falls with media "
        "substitution (print displaced by broadcast, then by digital). Test 1.",
    ),
    "fiat_progress_credibility": (
        True,
        "A reservoir of belief drawn down by unmet progress promises; the discharge "
        "event is a legitimacy crisis. Rao's 'argument of progress' is spent, not "
        "merely held. Test 3.",
    ),
    "mm_byproduct_load": (
        True,
        "Byproduct load is the paradigm accumulation: externalities pile up until "
        "they are discharged (remediation, crisis, or collapse). Test 3.",
    ),
    "narrative_coherence": (
        False,
        "A quality of the story a machine tells about itself; it degrades and is "
        "repaired without integrating a flow. Test 1.",
    ),
    "excess_complexity_index": (
        True,
        "Tainter: sociopolitical complexity accumulates against declining marginal "
        "returns until it discharges as simplification/collapse. Test 3.",
    ),
    # --- DM core ---------------------------------------------------------- #
    "pluralism_index": (
        False,
        "A diversity measure of the current configuration; it moves both ways with "
        "consolidation and fragmentation, integrating nothing. Test 1.",
    ),
    "argument_of_progress_adoption": (
        True,
        "An adoption fraction — a diffusion curve saturating at the addressable "
        "population. Test 2.",
    ),
    "push_fragmentation_count": (
        True,
        "Fragments accumulate; the count relaxes only through a consolidation event, "
        "which is the discharge. Test 3.",
    ),
    "ontological_doubt_prevalence": (
        True,
        "Prevalence share spreading through a population — diffusion-shaped, "
        "saturating. Test 2.",
    ),
    "zombie_persistence_index": (
        True,
        "Zombie institutions accumulate as unpaid maintenance debt; the discharge is "
        "the cleanup or the collapse that finally kills them. Test 3.",
    ),
    "plasticity_demand": (
        False,
        "A demand level set by current conditions; it tracks circumstances rather "
        "than integrating them. Test 1.",
    ),
    "heretic_density": (
        True,
        "The elite-overproduction analogue: heretics accumulate faster than the "
        "machine can absorb or expel them, and discharge as heretic incubation. "
        "This is §15.3's canonical cyclical×eventful crossing. Test 3.",
    ),
    "capture_resistance_index": (
        False,
        "A structural property describing how hard the machine is to capture; a "
        "resistance, not a reservoir. Test 1.",
    ),
    # --- LM core ---------------------------------------------------------- #
    "generative_ai_soc_proximity": (
        True,
        "Proximity to self-organized criticality: a monotone approach to a critical "
        "threshold whose crossing is the discharge (avalanche). Test 3.",
    ),
    "new_nature_density": (
        True,
        "New-nature artifacts accumulate in the built environment and persist; the "
        "stock only grows until the substrate saturates. Test 2/3.",
    ),
    "liveness_temporal_coupling": (
        False,
        "A coupling strength between machines — an instantaneous relation, not an "
        "accumulated quantity. Test 1.",
    ),
    "rewilding_fraction": (
        True,
        "A bounded share of territory converting one way at a time; accumulates "
        "toward saturation of the available land. Test 2.",
    ),
    "self_organized_criticality_proximity": (
        True,
        "The general form of the SOC approach: sandpile pressure accumulates to a "
        "critical angle, then discharges. The physics is explicit. Test 3.",
    ),
    # --- Wave 0 firing-predicate variables -------------------------------- #
    "divergence_index": (
        True,
        "Divergence between machines accumulates as each drifts in its own "
        "direction; the discharge is the rupture when they can no longer "
        "co-ordinate. Test 3.",
    ),
    "mutual_intelligibility": (
        False,
        "The observable complement of divergence_index — recorded as a level of "
        "current comprehension. Marking both integrable would double-count one "
        "underlying pressure. Test 1.",
    ),
    "legibility_overhead": (
        True,
        "Administrative overhead accumulates as the legibility apparatus grows; it "
        "discharges through reform, bankruptcy, or abandonment. Test 3.",
    ),
    "coordination_yield_index": (
        False,
        "An efficiency ratio (output per unit of coordination effort); ratios do not "
        "accumulate. Test 1.",
    ),
    # --- Other canonical names -------------------------------------------- #
    "class_agency_delta": (
        False,
        "A signed per-class differential that swings both ways with the balance of "
        "power; also dict-typed, so it has no scalar trajectory. Test 1.",
    ),
    "regime": (
        False,
        "Categorical state label. Not a quantity at all. Test 1.",
    ),
    "machine_lifespan": (
        False,
        "A descriptive attribute of the machine (how long it lasted), not a pressure "
        "building inside it. Test 1.",
    ),
    "delanda_territorialization": (
        False,
        "DeLanda's territorialization oscillates against deterritorialization by "
        "construction; the pair is a cycle without an integrable quantity — exactly "
        "the §15.3 trap. Test 1.",
    ),
    "delanda_coding": (
        False,
        "Coding/decoding oscillates the same way as territorialization. Test 1.",
    ),
    "purification_index": (
        False,
        "Measures the intensity of Latourian purification *work*. What accumulates in "
        "Latour's account is the hybrid backlog the work denies, which this variable "
        "does not measure. Test 1.",
    ),
    "black_box_depth": (
        True,
        "Black-boxing stacks layer on layer and is only unwound by a controversy "
        "that reopens the box — accumulation with a discrete discharge. Test 3.",
    ),
    "opp_strength": (
        False,
        "Strength of an obligatory passage point: a positional power measure in the "
        "current network. Test 1.",
    ),
    "double_click_error": (
        False,
        "The magnitude of an interpretive error at a point in time. Test 1.",
    ),
    "proletarianization_risk": (
        False,
        "Expressed as a risk level rather than accumulated deskilling; the schema "
        "records the hazard, not the stock. Test 1.",
    ),
    "real_virtuality_saturation": (
        True,
        "Saturation of lived experience by mediated reality — a bounded share that "
        "fills up. Test 2.",
    ),
    "identity_composition": (
        False,
        "A composition/mix across identity categories, not a magnitude. Test 1.",
    ),
    "expulsion_index": (
        True,
        "Sassen's expulsions: expelled populations accumulate outside the system and "
        "the pressure discharges as migration crisis or political rupture. Test 3.",
    ),
    "expulsion_index_city": (
        True,
        "City-scoped form of expulsion_index; same accumulation and discharge. "
        "Test 3.",
    ),
    "command_function_density": (
        False,
        "Density of command functions within a city — a spatial concentration "
        "measure. Test 1.",
    ),
    "headquarters_count": (
        False,
        "A count that grows and shrinks with inter-city competition; no reservoir "
        "semantics and no discharge event. Test 1.",
    ),
    "business_services_share": (
        False,
        "A sectoral share of the economy. Shares redistribute; they do not "
        "accumulate. Test 1.",
    ),
    "financial_services_share": (
        False,
        "Sectoral share, as above. Test 1.",
    ),
    "network_centrality": (
        False,
        "A positional measure in the current network topology. Test 1.",
    ),
    "labour_polarization_index": (
        True,
        "The hollowing of the middle accumulates cohort by cohort and is not "
        "reversed within a regime; the discharge is political. Turchin-adjacent, and "
        "the §15.3 target shape. Test 3.",
    ),
    "aps_export_orientation": (
        False,
        "Orientation share of advanced producer services toward export. Test 1.",
    ),
    "local_time_rate": (
        False,
        "A rate — the clock speed of local process. Rates are the derivative of a "
        "stock, not the stock. Test 1.",
    ),
    "eci": (
        False,
        "Economic Complexity Index is rank-normalized across countries, so it is "
        "zero-sum by construction and cannot accumulate globally, whatever the "
        "underlying capability build-up does. Test 1.",
    ),
    "product_diversity": (
        True,
        "A count of distinct products/capabilities: capabilities are retained once "
        "acquired, so diversity accumulates toward the bound of the product space. "
        "Test 2.",
    ),
    "density_frontier": (
        False,
        "The current frontier level of density — a boundary position. Test 1.",
    ),
    "energy_rate_density": (
        False,
        "Chaisson's free-energy rate density: power per unit mass, an intensive "
        "rate. Test 1.",
    ),
    "throughput_intensity_index": (
        False,
        "Within-corpus ranking of throughput intensity (§9.4 split, 2026-09-10): a "
        "relative, positional index over an intensive rate, so it inherits "
        "energy_rate_density's classification rather than becoming a stock. "
        "Nothing accumulates in it and nothing discharges from it. Test 1.",
    ),
    "gravitational_weight": (
        False,
        "Braudelian pull weight of a centre relative to others — positional and "
        "relative. Test 1.",
    ),
    "marginal_benefit_of_complexity": (
        False,
        "A marginal return — the derivative of the Tainter curve. The integrable "
        "quantity is excess_complexity_index; this is its slope. Test 1.",
    ),
    "psi": (
        False,
        "Under-specified composite index; conservative default per rule 4 until its "
        "semantics are pinned. Test 4.",
    ),
    "triple_alignment_flag": (
        False,
        "Boolean alignment flag. Test 1.",
    ),
    "pace_layer_mismatch_stress": (
        True,
        "Named stress: mismatch between pace layers accumulates strain that must "
        "discharge when the fast layer finally drags the slow one. The literal "
        "tectonic analogy of §15.3. Test 3.",
    ),
    "regime_fragility_counter": (
        True,
        "A counter, by construction monotone, accumulating toward regime failure — "
        "the discharge. Test 3.",
    ),
}


def is_integrable(var: str) -> bool:
    """Return the curated ``integrable`` flag for ``var``.

    Unknown names (not in the closed registry) return ``False`` — the
    conservative default of rule 4.
    """
    entry = INTEGRABLE_BY_VARIABLE.get(var)
    return entry[0] if entry is not None else False


def integrable_rationale(var: str) -> str | None:
    """Return the curated reasoning for ``var``'s flag, or ``None`` if unknown."""
    entry = INTEGRABLE_BY_VARIABLE.get(var)
    return entry[1] if entry is not None else None


def integrable_variables() -> list[str]:
    """Sorted names flagged integrable."""
    return sorted(n for n, (flag, _) in INTEGRABLE_BY_VARIABLE.items() if flag)


def registry_coverage_gaps() -> tuple[list[str], list[str]]:
    """Return ``(missing, extra)`` relative to ``CANONICAL_STATE_VARIABLE_NAMES``.

    ``missing`` — canonical names with no curated entry (would silently default
    to ``False``). ``extra`` — curated entries for names no longer canonical.
    Both must be empty; a test asserts it.
    """
    curated = set(INTEGRABLE_BY_VARIABLE)
    missing = sorted(CANONICAL_STATE_VARIABLE_NAMES - curated)
    extra = sorted(curated - CANONICAL_STATE_VARIABLE_NAMES)
    return missing, extra


__all__ = [
    "INTEGRABLE_BY_VARIABLE",
    "is_integrable",
    "integrable_rationale",
    "integrable_variables",
    "registry_coverage_gaps",
]
