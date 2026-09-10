"""Prime Radiant — Machine Card schema v0.1 (Pydantic v2).

Translation of `phase-0-DONE-schema/outputs/schema_v0.1.md`. Canonical reference
is the markdown spec; this file is the runtime enforcement layer. Cross-card
rules (DAG acyclicity, cross-era target lookup) live in `validators.py`.
"""

from __future__ import annotations

import warnings
from datetime import date
from enum import StrEnum
from typing import Annotated, Any, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

# --------------------------------------------------------------------------- #
# Configuration helpers                                                       #
# --------------------------------------------------------------------------- #

SCHEMA_VERSION = "v0.1"

STRICT = ConfigDict(extra="forbid", validate_assignment=True)


class MachineCardWarning(UserWarning):
    """Soft-warning class for §12.2 advisories. Filterable by callers."""


Float01 = Annotated[float, Field(ge=0.0, le=1.0)]
Float01Cap = Annotated[float, Field(ge=0.0, le=1.0)]
PosInt = Annotated[int, Field(ge=0)]


# --------------------------------------------------------------------------- #
# §11 Enums                                                                   #
# --------------------------------------------------------------------------- #


class Era(StrEnum):
    MM = "MM"
    DM = "DM"
    LM = "LM"


class Phase(StrEnum):
    dawn = "dawn"
    day = "day"
    dusk = "dusk"
    gramsci_gap = "gramsci_gap"
    periphery_irruption = "periphery_irruption"


class WorldMachinePhase(StrEnum):
    dawn = "dawn"
    day = "day"
    dusk = "dusk"
    gramsci_gap = "gramsci_gap"


class Regime(StrEnum):
    clear = "clear"
    complicated = "complicated"
    complex = "complex"
    chaotic = "chaotic"


class MachineType(StrEnum):
    corporeal = "corporeal"
    incorporeal = "incorporeal"


class SubstrateType(StrEnum):
    inanimate = "inanimate"
    animate = "animate"
    cognitive = "cognitive"
    social = "social"
    semiotic = "semiotic"
    corporeal = "corporeal"
    incorporeal = "incorporeal"


class PlasticityType(StrEnum):
    rigid = "rigid"
    plastic = "plastic"


class GravitationalType(StrEnum):
    bright = "bright"
    dim = "dim"
    dark = "dark"
    rogue = "rogue"
    satellite = "satellite"
    black_hole = "black_hole"


class PaceLayer(StrEnum):
    nature = "nature"
    culture = "culture"
    governance = "governance"
    infrastructure = "infrastructure"
    commerce = "commerce"
    fashion = "fashion"


class ActantType(StrEnum):
    human = "human"
    organization = "organization"
    artifact = "artifact"
    infrastructure = "infrastructure"
    document = "document"
    place = "place"
    quasi_object = "quasi_object"


class ModeCode(StrEnum):
    # First-class quasi-subject/quasi-object modes
    TEC = "TEC"
    POL = "POL"
    LAW = "LAW"
    ORG = "ORG"
    ATT = "ATT"
    REL = "REL"
    # Emergent modes
    FIC = "FIC"
    MOR = "MOR"
    MET = "MET"
    HAB = "HAB"
    REF = "REF"
    # Meta-modes
    REP = "REP"
    NET = "NET"
    PRE = "PRE"
    DC = "DC"


class Motor(StrEnum):
    pull = "pull"
    push = "push"
    emergence = "emergence"
    flywheel = "flywheel"


class HeavyOrLight(StrEnum):
    heavy = "heavy"
    light = "light"
    heavy_light_asymmetric = "heavy_light_asymmetric"


class TepParadigm(StrEnum):
    pre_tep_commercial = "pre_tep_commercial"
    pre_tep_printing = "pre_tep_printing"
    pre_tep_atlantic = "pre_tep_atlantic"
    tep1_industrial = "tep1_industrial"
    tep2_steam_railways = "tep2_steam_railways"
    tep3_steel_electricity = "tep3_steel_electricity"
    tep4_oil_auto = "tep4_oil_auto"
    tep5_ict = "tep5_ict"
    tep6_ai_biotech = "tep6_ai_biotech"


class TepPhase(StrEnum):
    irruption = "irruption"
    frenzy = "frenzy"
    turning_point = "turning_point"
    synergy = "synergy"
    maturity = "maturity"


class TepPeriod(StrEnum):
    installation = "installation"
    deployment = "deployment"


class GeelsLevel(StrEnum):
    niche = "niche"
    regime = "regime"
    landscape = "landscape"


class TransitionPathway(StrEnum):
    transformation = "transformation"
    reconfiguration = "reconfiguration"
    technological_substitution = "technological_substitution"
    de_alignment_re_alignment = "de_alignment_re_alignment"
    substrate_jump = "substrate_jump"


class CrossEraCouplingKind(StrEnum):
    """The closed vocabulary for `CrossEraCoupling.kind`.

    The first ten are v0.1. The last two were added 2026-09-10 after four
    consecutive authoring sessions declined real edges for want of them — a
    declined edge leaves no trace outside a card's prose, so the loss was
    invisible in the graph (SMOKE-REPORT-3w §C3).

    `structural_homology` — two machines in different eras are built the same
        way and do NOT interact. The cross-era twin of intra-era
        `parallel_class`; session 3.v declined seven edges for want of it.
        Symmetric, so it takes no `relation_direction`. **Family (2)** in the
        `Coupling` block comment's sense — the relation makes no claim that both
        machines ever ran at once (that is the whole point of a homology across
        eras), so its `temporal_window` marks the period over which the
        resemblance is asserted, not a co-liveness period, and it must be exempt
        from the gate's empty-window check.

    `signal_arbitrage` — one machine prices, times or routes against a signal
        another machine emits, WITHOUT depending on it: remove the signal and the
        arbitrageur loses an input, not its existence. Session 3.w declined
        `hawala-settlement -> machine:central-bank-fiat-post-nixon-1971` — hawala
        settles against the official rate it is escaping — because all ten
        v0.1 kinds presume a provider/dependent, extractor/victim or
        blocker/blocked relation and none of those is true here. Asymmetric, so
        it is direction-sensitive: the active party is the arbitrageur.
        **Family (1)** — you cannot price against a rate nobody is publishing,
        so the signal must be live while the arbitrage runs, and the window IS a
        co-liveness period. This is exactly what separates it from
        `zombie_dependency`, where the antecedent is precisely what can no
        longer reproduce itself.
    """

    zombie_dependency = "zombie_dependency"
    adapted_inheritance = "adapted_inheritance"
    hostile_inheritance = "hostile_inheritance"
    parasitic_extraction = "parasitic_extraction"
    substrate_provision = "substrate_provision"
    sublimation_coupling = "sublimation_coupling"
    black_hole_dependency = "black_hole_dependency"
    withholds_from = "withholds_from"
    tool_set_evolution_of = "tool_set_evolution_of"
    mutualistic_coupling = "mutualistic_coupling"
    structural_homology = "structural_homology"      # v0.2, 2026-09-10
    signal_arbitrage = "signal_arbitrage"            # v0.2, 2026-09-10


class RelationDirection(StrEnum):
    """v0.2 — which endpoint plays the ACTIVE role in the relation named by `kind`.

    THE PROBLEM THIS SOLVES. A `kind` value names a relation but not its
    direction, so an edge labelled `substrate_provision` between A and B is
    equally readable as "A provides substrate to B" and "A depends on substrate
    from B". Authors split into two coherent, incompatible conventions and the
    KG received the same label pointing opposite ways. A 2026-08-27 corpus audit
    over 420 cards found `substrate_provision` split **199 / 121** (+16
    indeterminate) across 231 source cards, and `parasitic_extraction` split
    **48 / 65** (+3). `adapted_inheritance` (194/134) and `sublimation_coupling`
    (58/58) show the same fracture, so this is a defect CLASS, not two bugs.

    THE SEMANTICS. `relation_direction` names which ENDPOINT is the active
    party — the machine that *does* the thing `kind` names. It is a property of
    the RELATION, not of the card the edge happens to be authored on:

        source_to_target — the SOURCE card (the card carrying this edge) is the
                           active party; `target_id` is the passive party.
        target_to_source — the TARGET (`target_id`) is the active party; the
                           card carrying this edge is the passive party.

    Because it is authored-side-independent, correcting a mis-directed edge is
    now a FIELD WRITE. It never requires relocating the edge to the other card
    — which is what made the 121 legacy `substrate_provision` edges unsweepable
    (relocation can drop a DM card below the §B.3 floor of ≥1 cross-era coupling
    and collides with §12.1.6). **The field, not the authoring convention, is the
    source of truth for direction.**

    NORMATIVE ROLE TABLE. The active party is the grammatical subject of the
    kind's own gloss in `card-authoring-guide.md` §B.3:

    | kind                    | §B.3 gloss                                       | ACTIVE party (subject)      | passive party (object)   |
    |-------------------------|--------------------------------------------------|-----------------------------|--------------------------|
    | substrate_provision     | "older's outputs are foundational substrate"      | the substrate PROVIDER      | the dependent            |
    | parasitic_extraction    | "newer extracts older's value flows"              | the EXTRACTOR               | the extracted-from        |
    | zombie_dependency       | "newer needs older, older can't reproduce"        | the DEPENDENT               | the unreproducible antecedent |
    | black_hole_dependency   | "single-node existential dependency"              | the DEPENDENT               | the single-node chokepoint |
    | adapted_inheritance     | "older reterritorializes to serve new era's logic"| the RETERRITORIALIZING machine | the era-logic beneficiary |
    | hostile_inheritance     | "older actively blocks/taxes newer"               | the BLOCKER / taxer         | the blocked               |
    | sublimation_coupling    | "newer renders older's OPP irrelevant"            | the machine RENDERING it irrelevant | the sublimated machine |
    | signal_arbitrage        | "prices against a signal it does not depend on"    | the ARBITRAGEUR             | the signal's emitter     |

    WORKED EXAMPLES — `substrate_provision`:

      * Authored per §B.3 (edge sits on the DEPENDENT and points at the older
        PROVIDER), e.g. `wikipedia-2001 -> machine:mm-print-culture-1450`.
        The active party (the provider) is the TARGET, so:
            relation_direction: target_to_source
      * Authored the other way (edge sits on the PROVIDER and points at the
        dependent), e.g.
        `national-electrical-grid-insull-1882 -> aws-cloud-infrastructure-2006`
        — "I provide substrate TO AWS". The active party (the provider) is the
        SOURCE, so:
            relation_direction: source_to_target

    WORKED EXAMPLES — `parasitic_extraction` (the active party is the EXTRACTOR,
    which the §11.19 definition pins as the NEWER machine):

      * Edge on the newer extractor pointing at the older victim, e.g.
        `chatgpt-instance-2022 -> newspapers`. Extractor is the SOURCE:
            relation_direction: source_to_target
      * Edge on the older victim pointing at the newer extractor, e.g.
        `bollywood-mumbai-cinema-1913 -> netflix`. Extractor is the TARGET:
            relation_direction: target_to_source

    Note that the two kinds resolve OPPOSITELY under one and the same authoring
    convention. Take "the edge sits on the OLDER card": for
    `substrate_provision` the older card is the provider (active) →
    `source_to_target`; for `parasitic_extraction` the older card is the victim
    (passive) → `target_to_source`. That is exactly why direction cannot be read
    off the authoring position and must be stated.

    OPTIONAL BY CONSTRUCTION. Omitting the field is legal and keeps all 420
    v0.1 cards valid; a direction-sensitive `kind` without it emits a soft
    `MachineCardWarning` (never an error).
    """

    source_to_target = "source_to_target"
    target_to_source = "target_to_source"


#: Coupling kinds whose label names an ASYMMETRIC relation without encoding its
#: direction — these are the kinds that need `relation_direction`.
#:
#: Deliberately EXCLUDED:
#:   * `mutualistic_coupling` — symmetric by definition (§B.3: "both sides
#:     materially reinforce"), so direction is meaningless.
#:   * `structural_homology` — symmetric for the same reason: "A is built like
#:     B" and "B is built like A" are the same claim, and neither machine acts
#:     on the other at all.
#:   * `withholds_from`, `tool_set_evolution_of` — the label is itself a
#:     directed phrase reading source→target ("X withholds from Y", "X is a
#:     tool set evolution of Y"), so no ambiguity is possible.
#:
#: Applies to `CrossEraCoupling.kind` (closed enum) and to `Coupling.kind`
#: (open vocabulary) by string match — 61 intra-era couplings use these same
#: labels as of 2026-08-27 and carry the identical ambiguity.
DIRECTION_SENSITIVE_COUPLING_KINDS: frozenset[str] = frozenset({
    CrossEraCouplingKind.substrate_provision.value,
    CrossEraCouplingKind.parasitic_extraction.value,
    CrossEraCouplingKind.zombie_dependency.value,
    CrossEraCouplingKind.black_hole_dependency.value,
    CrossEraCouplingKind.adapted_inheritance.value,
    CrossEraCouplingKind.hostile_inheritance.value,
    CrossEraCouplingKind.sublimation_coupling.value,
    CrossEraCouplingKind.signal_arbitrage.value,
})

#: kind → phrase naming the ACTIVE party, used to make the soft warning
#: actionable. Mirrors the role table in `RelationDirection`.
COUPLING_KIND_ACTIVE_ROLE: dict[str, str] = {
    "substrate_provision": "the substrate provider",
    "parasitic_extraction": "the extractor",
    "zombie_dependency": "the dependent party",
    "black_hole_dependency": "the dependent party",
    "adapted_inheritance": "the machine that reterritorializes",
    "hostile_inheritance": "the blocker / taxer",
    "sublimation_coupling": "the machine rendering the other irrelevant",
    "signal_arbitrage": "the arbitrageur (the machine pricing against the other's signal)",
}


def _warn_missing_relation_direction(model_name: str, coupling_id: str, kind: str) -> None:
    """Soft signal for a direction-sensitive `kind` with no `relation_direction`.

    Advisory only — see `RelationDirection`. Never raises: every pre-v0.2 card
    omits the field, so a hard rule would invalidate the whole corpus.
    """
    role = COUPLING_KIND_ACTIVE_ROLE.get(kind, "the active party")
    warnings.warn(
        f"{model_name} '{coupling_id}' has direction-sensitive kind='{kind}' but "
        f"no relation_direction; the KG cannot tell which endpoint is "
        f"{role}. Set relation_direction='source_to_target' if this card is "
        f"{role}, or 'target_to_source' if target_id is.",
        MachineCardWarning,
        stacklevel=3,
    )


class SuccessionType(StrEnum):
    substitution = "substitution"
    adaptation = "adaptation"
    hostile_takeover = "hostile_takeover"
    branching = "branching"
    merger = "merger"
    vestigial = "vestigial"
    crypto_continuation = "crypto_continuation"
    de_alignment_reconfig = "de_alignment_reconfig"
    proletarianization_terminus = "proletarianization_terminus"


class TypologyBreakPattern(StrEnum):
    substrate_replacement = "substrate_replacement"
    substrate_addition = "substrate_addition"
    input_set_replacement = "input_set_replacement"
    output_category_replacement = "output_category_replacement"
    coupling_typology_shift = "coupling_typology_shift"
    operational_grammar_collapse = "operational_grammar_collapse"


class LineageSubstrate(StrEnum):
    institutional = "institutional"
    technical_memory = "technical_memory"
    hybrid = "hybrid"


class SecularCyclePhase(StrEnum):
    integrative = "integrative"
    disintegrative = "disintegrative"


class CollapseMode(StrEnum):
    gradual = "gradual"
    catastrophic = "catastrophic"
    reorganization = "reorganization"


class KondratievWave(StrEnum):
    K1 = "K1"
    K2 = "K2"
    K3 = "K3"
    K4 = "K4"
    K5 = "K5"
    K6 = "K6"


class KondratievPhase(StrEnum):
    K_A = "K_A"
    K_B = "K_B"


class WallersteinPosition(StrEnum):
    core = "core"
    semi_periphery = "semi_periphery"
    periphery = "periphery"
    contested = "contested"


class DMFourCurrent(StrEnum):
    late_modernity = "late_modernity"
    postmodernity = "postmodernity"
    metamodernity = "metamodernity"
    divergentism = "divergentism"


class ArtifactTypeIn2026(StrEnum):
    live = "live"
    energetic_zombie = "energetic_zombie"
    intelligent_ghost = "intelligent_ghost"
    ennervated_necromancy = "ennervated_necromancy"
    historical = "historical"


class LifecycleStatus(StrEnum):
    stub = "stub"
    proposed = "proposed"
    reviewed = "reviewed"
    integrated = "integrated"
    retired = "retired"


# CanonFlag has hybrid forms; treat as constrained-but-extensible string
CANON_FLAG_BASE = {"[CANON]", "[EXTRAP]"}


def _validate_canon_flag(v: str) -> str:
    """Accept `[CANON]`, `[EXTRAP]`, or hybrid `[CANON-...; EXTRAP-...]` form."""
    if not isinstance(v, str):
        raise ValueError(f"canon_flag must be a string, got {type(v).__name__}")
    if v in CANON_FLAG_BASE:
        return v
    if v.startswith("[CANON") and "EXTRAP" in v and v.endswith("]"):
        return v
    if v.startswith("[CANON-") and v.endswith("]"):
        return v
    if v.startswith("[EXTRAP-") and v.endswith("]"):
        return v
    raise ValueError(
        f"Invalid canon_flag '{v}'. Expected one of: '[CANON]', '[EXTRAP]', "
        f"or a hybrid like '[CANON-framing; EXTRAP-threshold]'."
    )


CanonFlag = Annotated[str, Field(min_length=1)]


class LatourCurrentMoment(StrEnum):
    problematization = "problematization"
    interessement = "interessement"
    enrolment = "enrolment"
    mobilization = "mobilization"
    stabilized = "stabilized"
    betrayed = "betrayed"


class PearlRung(StrEnum):
    observational = "observational"
    interventional = "interventional"
    counterfactual = "counterfactual"


class DynamicsModel(StrEnum):
    scm = "scm"
    sd = "sd"
    abm = "abm"
    hybrid = "hybrid"


class DatorArchetype(StrEnum):
    continuation = "continuation"
    collapse = "collapse"
    disciplined = "disciplined"
    transformation = "transformation"


class CausalKind(StrEnum):
    structural = "structural"
    behavioral = "behavioral"
    associational = "associational"


class TimeRegime(StrEnum):
    clock = "clock"
    timeless = "timeless"


class FlowAggregationLevel(StrEnum):
    city = "city"
    metro = "metro"
    sub_national = "sub_national"
    national = "national"
    trans_national = "trans_national"


class GaWCTier(StrEnum):
    AlphaPlusPlus = "Alpha++"
    AlphaPlus = "Alpha+"
    Alpha = "Alpha"
    Beta = "Beta"
    Gamma = "Gamma"
    Sufficiency = "Sufficiency"


class PlaceSubtype(StrEnum):
    generic = "generic"
    global_city = "global_city"
    polity = "polity"
    region = "region"


class SpatialExtent(StrEnum):
    city = "city"
    city_state = "city_state"
    region = "region"
    empire = "empire"
    continent = "continent"


class EmergenceSubtype(StrEnum):
    crowdsourced = "crowdsourced"
    meritocratic_hierarchy = "meritocratic_hierarchy"


class PolityScope(StrEnum):
    local = "local"
    regional = "regional"
    national = "national"
    trans_national = "trans_national"
    planetary = "planetary"


class FlowType(StrEnum):
    energy = "energy"
    matter = "matter"
    information = "information"
    semiotic = "semiotic"
    capital = "capital"


class DelandaFlow(StrEnum):
    material = "material"
    biotic = "biotic"
    linguistic = "linguistic"


class Commodity(StrEnum):
    # Energy carriers
    coal = "coal"
    oil = "oil"
    gas = "gas"
    electricity = "electricity"
    biomass = "biomass"
    nuclear = "nuclear"
    hydro = "hydro"
    solar = "solar"
    wind = "wind"
    # Materials
    steel = "steel"
    cement = "cement"
    ammonia = "ammonia"
    plastic = "plastic"
    aluminum = "aluminum"
    copper = "copper"
    timber = "timber"
    charcoal = "charcoal"
    # Agriculture
    grain = "grain"
    wool = "wool"
    cloth = "cloth"
    food_kcal = "food_kcal"
    # Capital / pre-modern
    silver = "silver"
    gold = "gold"
    spice = "spice"
    capital_florin = "capital_florin"


class PathType(StrEnum):
    corporeal = "corporeal"
    technological = "technological"
    semiotic = "semiotic"
    energetic = "energetic"


class PathMediationKind(StrEnum):
    transport = "transport"
    transform = "transform"


class RelationType(StrEnum):
    symbiotic = "symbiotic"
    parasitic = "parasitic"
    competitive = "competitive"
    neutral = "neutral"


class PressureResponse(StrEnum):
    none_ = "none"
    absorb = "absorb"
    reform = "reform"
    restructure = "restructure"
    collapse = "collapse"
    reorganize = "reorganize"


class ConfidenceClass(StrEnum):
    High = "High"
    MediumHigh = "Medium-High"
    Medium = "Medium"
    Low = "Low"


class ForecastStyle(StrEnum):
    fox = "fox"
    hedgehog = "hedgehog"


class Directionality(StrEnum):
    unidirectional = "unidirectional"
    bidirectional = "bidirectional"


class Materiality(StrEnum):
    corporeal = "corporeal"
    digital = "digital"
    hybrid = "hybrid"


class Pre1962Proxy(StrEnum):
    braudel_hub = "braudel_hub"
    maddison_gdp = "maddison_gdp"
    smil_energy = "smil_energy"
    tech_diffusion = "tech_diffusion"
    trade_diversity = "trade_diversity"


class StateVariableUnit(StrEnum):
    """The closed unit vocabulary for `StateVariable.unit` (§9.2 step B).

    Twelve tokens, which is the whole vocabulary the corpus was actually using
    once the author's notes were taken out of the field (step A, 2026-09-10,
    `scripts/migrate_state_variable_units.py`). Every row of
    `STATE_VARIABLE_DOMAINS` is one of these by construction — the table is
    generated from `docs/DATA_DICTIONARY.md` and the generator refuses a unit
    that is not a member — so the dictionary, the domain table and this enum
    cannot drift apart.

    `fraction` vs `normalized_index` is the one distinction worth stating: both
    are stored on [0, 1], and the dictionary separates them by whether there is
    a named denominator to be a share OF. When in doubt the dictionary entry
    for the variable decides; an author's own gloss does not.
    """

    fraction = "fraction"                    # share of a named denominator, [0,1]
    normalized_index = "normalized_index"    # authored [0,1] index, no natural denominator
    count = "count"                          # integer tally
    bits = "bits"                            # Shannon entropy
    years = "years"
    erg_s_g = "erg/s/g"                      # Chaisson free energy rate density
    multiplier = "multiplier"                # ratio to a baseline, 1.0 = baseline
    signed_score = "signed_score"            # zero-centred, the sign is the diagnostic
    sigma = "sigma"                          # z-score against a named cohort
    simplex = "simplex"                      # components summing to 1
    bool_ = "bool"
    enum = "enum"


# --------------------------------------------------------------------------- #
# §10 Canonical state-variable registry + alias map                           #
# --------------------------------------------------------------------------- #


CANONICAL_STATE_VARIABLE_NAMES: set[str] = {
    # MM core
    "legibility_coverage",
    "cadastral_coverage",
    "print_titles_per_capita",
    "fiat_progress_credibility",
    "mm_byproduct_load",
    "narrative_coherence",
    "excess_complexity_index",
    # DM core
    "pluralism_index",
    "argument_of_progress_adoption",
    "push_fragmentation_count",
    "ontological_doubt_prevalence",
    "zombie_persistence_index",
    "plasticity_demand",
    "heretic_density",
    # LM core
    "capture_resistance_index",
    "generative_ai_soc_proximity",
    "new_nature_density",
    "liveness_temporal_coupling",
    "rewilding_fraction",
    "self_organized_criticality_proximity",
    # Wave 0 firing-predicate variables
    "divergence_index",
    "mutual_intelligibility",
    "legibility_overhead",
    "coordination_yield_index",
    # Other canonical names
    "class_agency_delta",
    "regime",
    "machine_lifespan",
    "delanda_territorialization",
    "delanda_coding",
    "purification_index",
    "black_box_depth",
    "opp_strength",
    "double_click_error",
    "proletarianization_risk",
    "real_virtuality_saturation",
    "identity_composition",
    "expulsion_index",
    "command_function_density",
    "headquarters_count",
    "business_services_share",
    "financial_services_share",
    "network_centrality",
    "labour_polarization_index",
    "aps_export_orientation",
    "expulsion_index_city",
    "local_time_rate",
    "eci",
    "product_diversity",
    "density_frontier",
    "energy_rate_density",
    # Chaisson's absolute Φ_m ONLY (erg/s/g). The within-corpus [0,1] ranking the
    # cards were authoring under that name is `throughput_intensity_index` —
    # §9.4 split, 2026-09-10. Do not author a [0,1] value here.
    "throughput_intensity_index",
    "gravitational_weight",
    "marginal_benefit_of_complexity",
    "psi",
    "triple_alignment_flag",
    "pace_layer_mismatch_stress",
    "regime_fragility_counter",
}


STATE_VAR_ALIAS_MAP: dict[str, str] = {
    "cadastral": "cadastral_coverage",
    "legibility": "legibility_coverage",
    "fiat_cred": "fiat_progress_credibility",
    "byproduct": "mm_byproduct_load",
    "narrative": "narrative_coherence",
    "pluralism": "pluralism_index",
    "fragmentation": "push_fragmentation_count",
    "plasticity": "plasticity_demand",
    "zombie": "zombie_persistence_index",
    "heretic": "heretic_density",
    "capture_resistance": "capture_resistance_index",
    "argument_of_progress": "argument_of_progress_adoption",
    "ontological_doubt": "ontological_doubt_prevalence",
    "complexity": "excess_complexity_index",
}


# --------------------------------------------------------------------------- #
# §10 Per-variable declared domain (docs/DATA_DICTIONARY.md §9.3)             #
# --------------------------------------------------------------------------- #

# ``{registry name: (unit, lo, hi)}`` with ``None`` for an open bound. GENERATED
# from the Unit and Range bullets of docs/DATA_DICTIONARY.md — regenerate with
#
#     uv run python scripts/gen_state_variable_domains.py
#
# and `tests/test_state_variable_domains.py` fails if this table and the
# dictionary disagree, so do not hand-edit a row: edit the dictionary entry and
# regenerate. The domains are a superset of current corpus usage by
# construction — `--corpus` reports zero out-of-domain values across all 420
# cards — so `_value_in_domain` below rejects nothing on disk today and its
# whole effect is on future authoring.
STATE_VARIABLE_DOMAINS: dict[str, tuple[StateVariableUnit, Optional[float], Optional[float]]] = {
    "legibility_coverage": (StateVariableUnit.fraction, 0.0, 1.0),
    "cadastral_coverage": (StateVariableUnit.fraction, 0.0, 1.0),
    "print_titles_per_capita": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "fiat_progress_credibility": (StateVariableUnit.fraction, 0.0, 1.0),
    "mm_byproduct_load": (StateVariableUnit.fraction, 0.0, 1.0),
    "narrative_coherence": (StateVariableUnit.fraction, 0.0, 1.0),
    "excess_complexity_index": (StateVariableUnit.normalized_index, 0.0, None),
    "pluralism_index": (StateVariableUnit.bits, 0.0, 6.0),
    "argument_of_progress_adoption": (StateVariableUnit.fraction, 0.0, 1.0),
    "push_fragmentation_count": (StateVariableUnit.count, 0.0, None),
    "ontological_doubt_prevalence": (StateVariableUnit.fraction, 0.0, 1.0),
    "zombie_persistence_index": (StateVariableUnit.fraction, 0.0, 1.0),
    "plasticity_demand": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "heretic_density": (StateVariableUnit.fraction, 0.0, 1.0),
    "capture_resistance_index": (StateVariableUnit.fraction, 0.0, 1.0),
    "generative_ai_soc_proximity": (StateVariableUnit.fraction, 0.0, 1.0),
    "new_nature_density": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "liveness_temporal_coupling": (StateVariableUnit.fraction, 0.0, 1.0),
    "rewilding_fraction": (StateVariableUnit.fraction, 0.0, 1.0),
    "self_organized_criticality_proximity": (StateVariableUnit.fraction, 0.0, 1.0),
    "divergence_index": (StateVariableUnit.fraction, 0.0, 1.0),
    "mutual_intelligibility": (StateVariableUnit.fraction, 0.0, 1.0),
    "legibility_overhead": (StateVariableUnit.fraction, 0.0, 1.0),
    "coordination_yield_index": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "delanda_territorialization": (StateVariableUnit.fraction, 0.0, 1.0),
    "delanda_coding": (StateVariableUnit.fraction, 0.0, 1.0),
    "purification_index": (StateVariableUnit.fraction, 0.0, 1.0),
    "black_box_depth": (StateVariableUnit.count, 0.0, None),
    "opp_strength": (StateVariableUnit.fraction, 0.0, 1.0),
    "double_click_error": (StateVariableUnit.bool_, None, None),
    "proletarianization_risk": (StateVariableUnit.fraction, 0.0, 1.0),
    "gravitational_weight": (StateVariableUnit.fraction, 0.0, 1.0),
    "machine_lifespan": (StateVariableUnit.years, 1.0, 100000.0),
    "regime": (StateVariableUnit.enum, None, None),
    "class_agency_delta": (StateVariableUnit.signed_score, -1.0, 1.0),
    "real_virtuality_saturation": (StateVariableUnit.fraction, 0.0, 1.0),
    "identity_composition": (StateVariableUnit.simplex, 0.0, 1.0),
    "expulsion_index": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "command_function_density": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "headquarters_count": (StateVariableUnit.count, 0.0, None),
    "business_services_share": (StateVariableUnit.fraction, 0.0, 1.0),
    "financial_services_share": (StateVariableUnit.fraction, 0.0, 1.0),
    "network_centrality": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "labour_polarization_index": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "aps_export_orientation": (StateVariableUnit.fraction, 0.0, 1.0),
    "expulsion_index_city": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "local_time_rate": (StateVariableUnit.multiplier, 0.1, 10.0),
    "eci": (StateVariableUnit.sigma, None, None),
    "product_diversity": (StateVariableUnit.count, 0.0, 775.0),
    "density_frontier": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "energy_rate_density": (StateVariableUnit.erg_s_g, 0.0, None),
    "throughput_intensity_index": (StateVariableUnit.normalized_index, 0.0, 1.0),
    "marginal_benefit_of_complexity": (StateVariableUnit.signed_score, None, None),
    "psi": (StateVariableUnit.normalized_index, 0.0, None),
    "triple_alignment_flag": (StateVariableUnit.bool_, None, None),
    "pace_layer_mismatch_stress": (StateVariableUnit.bool_, None, None),
    "regime_fragility_counter": (StateVariableUnit.count, 0.0, None),
}


# --------------------------------------------------------------------------- #
# Helper: P29 anti-pitfall message factory                                    #
# --------------------------------------------------------------------------- #


def _p29_error(value: str, *, expected: str, confused_with: str) -> str:
    """Build the P29-aware error message.

    `expected` and `confused_with` are 'CrossEraCouplingKind' / 'SuccessionType'
    (or vice versa); message names both explicitly so the author can correct.
    """
    # Counts are interpolated, never spelled: the enums grow (CrossEraCouplingKind
    # went 10 -> 12 on 2026-09-10) and a hardcoded count in an error message is a
    # lie the reader has no way to check.
    n_cross, n_succession = len(CrossEraCouplingKind), len(SuccessionType)
    if expected == "CrossEraCouplingKind":
        valid = ", ".join(v.value for v in CrossEraCouplingKind)
        wrong_field = "Machine.succession_type"
        wrong_count = f"{n_succession} values"
        expected_count = f"{n_cross} values"
        expected_field = "CrossEraCoupling.kind"
    else:
        valid = ", ".join(v.value for v in SuccessionType)
        wrong_field = "CrossEraCoupling.kind"
        wrong_count = f"{n_cross} values"
        expected_count = f"{n_succession} values"
        expected_field = "Machine.succession_type"
    return (
        f"'{value}' is not a valid {expected}.\n"
        f"P29 pitfall: did you confuse {confused_with} ({wrong_count}, used on {wrong_field}) "
        f"with {expected} ({expected_count}, used on {expected_field})?\n"
        f"Valid {expected} values: {valid}"
    )


# --------------------------------------------------------------------------- #
# Provenance / leaf models                                                    #
# --------------------------------------------------------------------------- #


class SourceCitation(BaseModel):
    """One citation. Provenance fields (WS-P1, 2026-09-08) give it a resolvable
    identity and a local, content-addressed snapshot so verification is
    *fetch once at authoring time, verify offline forever after*.

    All provenance fields are optional so the pre-WS-P1 corpus stays valid;
    the authoring guide (§B.4) requires them on every new citation. Field
    semantics and the snapshot-store layout are in ``docs/PROVENANCE.md``.
    """

    model_config = STRICT

    author: str
    work: str
    year: Optional[int] = None
    wiki_path: Optional[str] = None
    notes_path: Optional[str] = None
    notes: Optional[str] = None
    confidence_class: Optional[ConfidenceClass] = None
    confidence: Optional[Float01] = None

    # --- provenance (WS-P1) ------------------------------------------------ #
    #: Canonical resolvable URL of the cited work (article URL for Wikipedia).
    url: Optional[str] = None
    #: Wikipedia revision id the citation was read at (permalink:
    #: ``https://<lang>.wikipedia.org/w/index.php?oldid=<oldid>``).
    oldid: Optional[int] = Field(default=None, gt=0)
    #: Bare DOI (``10.xxxx/...``), never a ``https://doi.org/`` URL.
    doi: Optional[str] = None
    #: Wayback / archive.org capture URL.
    archive_url: Optional[str] = None
    #: ISO date the source was fetched and snapshotted.
    retrieved: Optional[date] = None
    #: Exact text the citation rests on; must appear verbatim in the snapshot.
    quoted_span: Optional[str] = None
    #: sha256 of the snapshot body under ``data/02_intermediate/source_snapshots/``.
    snapshot_sha256: Optional[str] = Field(default=None, pattern=r"^[0-9a-f]{64}$")

    @field_validator("doi", mode="before")
    @classmethod
    def _normalise_doi(cls, v):
        """Accept ``https://doi.org/10.x/y`` or ``doi:10.x/y`` and keep the bare DOI."""
        if v is None:
            return v
        if not isinstance(v, str):
            raise ValueError("doi must be a string")
        s = v.strip()
        for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/",
                       "http://dx.doi.org/", "doi:"):
            if s.lower().startswith(prefix):
                s = s[len(prefix):]
                break
        if not s.startswith("10."):
            raise ValueError(f"doi must start with '10.' (got {v!r})")
        return s

    @field_validator("snapshot_sha256", mode="before")
    @classmethod
    def _lower_sha(cls, v):
        return v.lower() if isinstance(v, str) else v

    @model_validator(mode="after")
    def _span_needs_snapshot(self):
        """A quoted span with no snapshot is unverifiable — reject it."""
        if self.quoted_span is not None and self.snapshot_sha256 is None:
            raise ValueError(
                "quoted_span requires snapshot_sha256: a quoted span with no local "
                "snapshot cannot be verified offline (docs/PROVENANCE.md)"
            )
        if self.quoted_span is not None and not self.quoted_span.strip():
            raise ValueError("quoted_span must not be blank")
        return self


class CalibrationRecord(BaseModel):
    model_config = STRICT

    prediction_id: str
    forecast_value: float
    realized_value: Optional[float] = None
    brier_score: Optional[float] = None
    reliability: Optional[float] = None
    resolution: Optional[float] = None
    uncertainty: Optional[float] = None
    regime_tag: Optional[Regime] = None
    overconfidence_flag: Optional[bool] = None
    forecast_style: Optional[ForecastStyle] = None


class PowerGeometryPosition(BaseModel):
    model_config = STRICT

    mobility_score: Float01
    connectivity_score: Float01
    agency_over_flows: Float01


class ScalingState(BaseModel):
    model_config = STRICT

    beta_infrastructure: Optional[float] = None
    beta_socioeconomic: Optional[float] = None
    beta_innovation: Optional[float] = None
    beta_individual: Optional[float] = None
    delta: Optional[float] = None
    y0_reference_city: Optional[str] = None
    scaling_era: Era
    eci: Optional[float] = None
    product_basket: Optional[list[str]] = None
    capability_bundle: Optional[list[str]] = None
    product_diversity: Optional[int] = None
    density_frontier: Optional[float] = None
    pre_1962_proxy: Optional[Pre1962Proxy] = None
    pre_1962_proxy_extension: Optional[str] = None
    canon_flag: CanonFlag

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)


class ToolSetGeneration(BaseModel):
    model_config = STRICT

    generation_id: str
    year_range: tuple[int, int]
    tools: list[str] = Field(min_length=1)
    era: Era
    notes: Optional[str] = None


class OrganizationalForm(BaseModel):
    model_config = STRICT

    form_id: str
    legal_form: str
    year_start: int
    year_end: Optional[int] = None
    nesting: Optional[str] = None
    notes: Optional[str] = None


class JurisdictionSplit(BaseModel):
    model_config = STRICT

    split_id: str
    jurisdiction_name: str
    wallerstein_position_geographic: Optional[WallersteinPosition] = None
    regulator_ids: Optional[list[str]] = None
    year_start: int
    year_end: Optional[int] = None
    notes: Optional[str] = None


class LandscapePressure(BaseModel):
    model_config = STRICT

    name: str
    target_regimes: list[str] = Field(min_length=1)
    intensity: Float01
    pace_layer: Optional[PaceLayer] = None
    polity_scope: Optional[PolityScope] = None
    wave_source: str


class InstanceRef(BaseModel):
    model_config = STRICT

    instance_id: Optional[str] = None
    name: str
    t_active_start: int
    t_active_end: Optional[int] = None
    wallerstein_position_geographic: Optional[WallersteinPosition] = None
    wallerstein_position_functional: Optional[WallersteinPosition] = None
    motor: Optional[Motor] = None
    artifact_type_in_2026: Optional[ArtifactTypeIn2026] = None
    promotion_candidate: Optional[bool] = None
    notes: Optional[str] = None


class CalibrationAnchor(BaseModel):
    model_config = STRICT

    id: str
    name: str
    year: int
    year_uncertainty: Optional[int] = None
    confidence_class: ConfidenceClass
    anchored_machine_ids: list[str] = Field(min_length=1)
    machine_signal: str
    sources: list[SourceCitation] = Field(min_length=1)


# --------------------------------------------------------------------------- #
# StateVariable — with alias rewrite + name validation                        #
# --------------------------------------------------------------------------- #


class StateVariable(BaseModel):
    model_config = STRICT

    name: str
    value: Any  # float | int | str | bool — per-variable typed
    #: Closed vocabulary since 2026-09-10 (§9.2 step B). The authoritative unit
    #: for a variable is its `STATE_VARIABLE_DOMAINS` row, which comes from the
    #: dictionary; setting a different member here is legal but is a claim the
    #: card has to justify in `note`.
    unit: Optional[StateVariableUnit] = None
    #: The author's justification for THIS value — why 0.35 and not 0.5, what
    #: the number is measured against, which way it was deliberately biased.
    #: NOT the unit. Added 2026-09-10 (docs/DATA_DICTIONARY.md §9.2 step A):
    #: `unit` was free text and 467 entries used it as exactly this field, so
    #: `scripts/migrate_state_variable_units.py` moved the prose here and set
    #: `unit` from the dictionary. Step B closes `unit` to `StateVariableUnit`.
    note: Optional[str] = None
    normalization_range: Optional[tuple[float, float]] = None
    time_window: Optional[int] = None
    pearl_rung: Optional[PearlRung] = None
    canon_flag: CanonFlag
    confidence: Optional[Float01] = None
    sources: list[SourceCitation] = Field(min_length=1)
    wave_source: str

    @field_validator("name", mode="before")
    @classmethod
    def _alias_and_validate_name(cls, v):
        if not isinstance(v, str):
            raise ValueError(f"StateVariable.name must be str, got {type(v).__name__}")
        rewritten = STATE_VAR_ALIAS_MAP.get(v, v)
        if rewritten not in CANONICAL_STATE_VARIABLE_NAMES:
            raise ValueError(
                f"'{v}' is not in CANONICAL_STATE_VARIABLE_NAMES "
                f"({len(CANONICAL_STATE_VARIABLE_NAMES)}-name closed registry §10) "
                f"and has no alias entry. If this is a new metric, "
                f"add it to the registry or use one of: {sorted(CANONICAL_STATE_VARIABLE_NAMES)[:5]}..."
            )
        return rewritten

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)

    @model_validator(mode="after")
    def _value_in_domain(self):
        """Check a numeric value against its variable's declared domain.

        Non-numeric values (strings, bools, simplex lists) are out of scope —
        `value` is `Any` because the registry mixes fractions, counts, enums and
        flags — and a name with no domain row is left alone. See
        docs/DATA_DICTIONARY.md §9.3.
        """
        dom = STATE_VARIABLE_DOMAINS.get(self.name)
        if dom is None or isinstance(self.value, bool) or not isinstance(self.value, (int, float)):
            return self
        _unit, lo, hi = dom
        if (lo is not None and self.value < lo) or (hi is not None and self.value > hi):
            raise ValueError(
                f"{self.name} = {self.value} is outside its dictionary domain "
                f"[{lo}, {hi}]; see docs/DATA_DICTIONARY.md"
            )
        return self


# --------------------------------------------------------------------------- #
# Throughput                                                                  #
# --------------------------------------------------------------------------- #


class Throughput(BaseModel):
    model_config = STRICT

    name: str
    flow_type: FlowType
    delanda_flow: Optional[DelandaFlow] = None
    commodity: Optional[Commodity] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    year: Optional[int] = None
    eroi: Optional[float] = None
    energy_rate_density: Optional[float] = None
    is_flow: bool = False
    programmer_machine_id: Optional[str] = None
    volume: Optional[float] = None
    latency: Optional[float] = None
    directionality: Optional[Directionality] = None
    origin_node: Optional[str] = None
    destination_node: Optional[str] = None
    control_actor: Optional[str] = None
    temporal_signature: Optional[str] = None
    materiality: Optional[Materiality] = None
    is_blocked: Optional[bool] = None
    confidence: Optional[Float01] = None
    canon_flag: CanonFlag
    sources: list[SourceCitation] = Field(min_length=1)

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)

    @model_validator(mode="after")
    def _check(self):
        # quantity+unit pairing
        if self.quantity is not None and self.unit is None:
            raise ValueError("Throughput.unit required when quantity is set.")
        # eroi only on energy outputs (advisory; checked at call site for output context)
        # Castells Flow: programmer_machine_id required when is_flow=true
        if self.is_flow and self.programmer_machine_id is None:
            # Note: §11.19 substrate_provision admits null programmer; but on
            # Throughput itself the brief requires non-null when is_flow=true.
            # Loosen to a soft warning to admit substrate_provision-as-Throughput
            # cases authored honestly.
            warnings.warn(
                f"Throughput '{self.name}' has is_flow=true but no "
                f"programmer_machine_id (admissible only for substrate_provision-style flows).",
                MachineCardWarning,
                stacklevel=2,
            )
        return self


# --------------------------------------------------------------------------- #
# Coupling                                                                    #
# --------------------------------------------------------------------------- #
#
# READ THIS BEFORE "FIXING" ANY temporal_window  (corpus rule, 2026-08-27)
# ------------------------------------------------------------------------
# `temporal_window` on a coupling means DIFFERENT things depending on `kind`,
# and the difference is load-bearing. There are two families:
#
#   (1) CONCURRENT-INTERACTION kinds — `substrate_provision`,
#       `sublimation_coupling`, `zombie_dependency`, `parasitic_extraction`,
#       `signal_arbitrage`, `parallel_class`, `customer_of`, `financed_by`,
#       `precedes`, and the rest of the open vocabulary. For these the window
#       denotes A PERIOD DURING WHICH BOTH MACHINES WERE SIMULTANEOUSLY LIVE.
#       (`signal_arbitrage` is family (1) on the co-liveness test and not on
#       the interaction one: the arbitrageur does not depend on the signal's
#       emitter, but it cannot price against a rate nobody is publishing, so
#       the signal must be live for the window to mean anything.) A window whose
#       start postdates either endpoint's `t_active_end` therefore asserts an
#       overlap that never existed, and is a genuine defect. Such an edge
#       should be deleted and, where the underlying historical relation is
#       real, restated as prose under a `DECLINED COUPLINGS` heading in the
#       source card's `description` (the shredder discards YAML comments, so
#       a comment would lose the information entirely).
#
#   (2) NO-CO-LIVENESS kinds — the family whose relation does NOT require both
#       machines to be alive at the same time. Inheritance / succession /
#       descent / template is the bulk of it and was all of it until 2026-09-10.
#       Three sub-groups, and the second and third are the ones a name test
#       misses:
#
#       (2a) kinds whose NAME carries "inherit", "descend",
#            "succeed"/"successor": `adapted_inheritance`,
#            `hostile_inheritance`, `template_inheritance`, `weak_inheritance`,
#            `descends_from`, `succeeded_by`, `successor_to_in_spirit`,
#            `succeeds_in_practice`.
#
#       (2b) TEMPLATE / MEMBERSHIP / LINEAGE kinds whose name carries none of
#            those tokens and which a substring test therefore MISSES:
#              `modeled_on`            — a later machine takes up an earlier
#                                        machine's form; the window marks when
#                                        the modelling happened. Modelling
#                                        yourself on a dead exemplar is the
#                                        normal case. (place:istanbul-
#                                        constantinople-330-1453 → the Roman
#                                        Republic, 357 years dead, window 330.)
#              `tool_set_evolution_of` — asserts continuity of institutional
#                                        identity ACROSS a change of tools; it
#                                        is a lineage kind by definition, so it
#                                        cannot require the antecedent to still
#                                        be running. (machine:military-standing-
#                                        louis-xiv-1660 → drone-and-cyber-2000.)
#              `instance_of`           — class membership. It asserts what a
#                                        machine IS, not a period during which
#                                        two machines jointly operated; a class
#                                        exemplar need not be alive.
#                                        (machine:rothschild-banking-house-
#                                        instance-1798 → the Medici form,
#                                        ended 1494.) NOTE: `instance_of`
#                                        arguably should not carry a
#                                        temporal_window at all — see that
#                                        card's standing modelling caveat.
#
#            THIS SUB-GROUP EXISTS BECAUSE A REAL SWEEP GOT IT WRONG. The
#            2026-08-27 escalation-#1 sweep split the corpus on
#            `"inherit"/"descend"/"succeed"/"successor" in kind.lower()` and
#            deleted these three edges as empty-window defects. They were
#            restored on 2026-08-27. Test the SEMANTICS of the kind — does the
#            relation require simultaneous liveness? — never the spelling of
#            its name. The list above is not closed; a new kind that names a
#            later machine taking up an earlier one's form belongs here.
#
#       (2c) NON-INTERACTING kinds — added 2026-09-10 with
#            `structural_homology`, the cross-era twin of intra-era
#            `parallel_class`. Here there is no inheritance at all: neither
#            machine takes anything up from the other, and neither acts on the
#            other. The relation is a RESEMBLANCE, asserted by the author, and
#            a resemblance between two machines that never met is the normal
#            case — it is what makes a cross-era homology worth recording. The
#            window marks the period over which the resemblance is claimed to
#            hold, which is why the family-(1) test must not run on it.
#            (Session 3.v declined seven such edges for want of the kind; a
#            declined edge leaves no trace outside prose, so the loss was
#            invisible in the graph.)
#
#       For (2a) and (2b) the window denotes THE MOMENT THE INHERITING,
#       MODELLING, OR CLASSING HAPPENED — the date the later machine took up,
#       adapted, or claimed the antecedent's form; for (2c) it is the span over
#       which the resemblance holds. In neither case is it a co-liveness
#       period. `temporal_window[0]` MAY legitimately postdate the target's
#       `t_active_end`, often by centuries; inheriting from a dead antecedent
#       is the NORMAL case, not an error. Example: a 2011 citizens' assembly
#       claiming descent from `machine:french-revolutionary-state-1789`
#       (t_active_end 1799) is correctly encoded with window start 2011.
#
#       DO NOT sweep, delete, or "repair" these. A blind window-vs-lifespan
#       sweep across the corpus would destroy real succession semantics.
#       No validator enforces family (1) precisely because doing so would
#       have to special-case family (2); the check lives in the per-session
#       authoring gate, not here.
#
#   THE FAMILY-(1) TEST IS TWO-SIDED. When you do check a family-(1) window,
#   check BOTH endpoints and BOTH ends of the interval:
#
#       window[0] >= max(src.t_active_start, tgt.t_active_start)
#       window[0] <= min(src.t_active_end,   tgt.t_active_end)   # nulls open
#
#   The one-sided form `window[0] = max(src.t_active_start,
#   tgt.t_active_start) → VALID` appears verbatim as an authors' annotation on
#   several cards and generated every one of the 200 empty-window defects
#   escalation #1 removed: it never consults either END date, so it certifies
#   an empty window as valid. See
#   `phase-1-TODO-cards/prompts/card-authoring-guide.md` §B.3.1.
# ------------------------------------------------------------------------


class Coupling(BaseModel):
    """Intra-era coupling. `kind` is an open vocabulary string per §11.60.

    `temporal_window` semantics are kind-dependent — see the block comment
    above this class. For concurrent-interaction kinds the window is a
    co-liveness period; for the inheritance / succession / descent / TEMPLATE
    family it is the moment of inheritance and MAY postdate the target's
    ``t_active_end``. That is valid data and must not be "fixed". The template
    members — ``modeled_on``, ``tool_set_evolution_of``, ``instance_of`` —
    carry no inherit/descend/succeed token in their names, so a substring test
    misses them; test the semantics, not the spelling.
    """

    model_config = STRICT

    id: str
    target_id: str
    kind: str  # open vocabulary (CouplingKindIntra)
    path_id: Optional[str] = None
    strength: Optional[Float01] = None
    severity_scalar: Optional[Float01] = None
    # See the kind-dependent temporal_window note above this class: inheritance-
    # kind couplings may legitimately start after the target's t_active_end.
    temporal_window: Optional[tuple[int, Optional[int]]] = None
    confidence: Optional[Float01] = None
    canon_flag: CanonFlag
    causal_kind: Optional[CausalKind] = None
    wave_source: str

    # --- v0.2 direction disambiguation (see `RelationDirection`) ------------ #
    # Optional with a default: every v0.1 card omits it and stays valid.
    relation_direction: Optional[RelationDirection] = None

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)

    @model_validator(mode="after")
    def _check_relation_direction(self):
        # v0.2 — soft signal only; see `_warn_missing_relation_direction`.
        # `Coupling.kind` is an open vocabulary, so match by string. Inverse-named
        # labels (`substrate_for`, `instrumented_by`, …) encode their own
        # direction and are correctly not in the set.
        if (
            self.relation_direction is None
            and self.kind in DIRECTION_SENSITIVE_COUPLING_KINDS
        ):
            _warn_missing_relation_direction("Coupling", self.id, self.kind)
        return self


# --------------------------------------------------------------------------- #
# CrossEraCoupling — with P29 anti-pitfall                                    #
# --------------------------------------------------------------------------- #


class CrossEraCoupling(BaseModel):
    """Cross-era coupling.

    `temporal_window` semantics are kind-dependent exactly as on `Coupling` —
    see the block comment above that class. For the inheritance / succession /
    descent / template family (`adapted_inheritance`, `hostile_inheritance`,
    any kind whose name carries inherit/descend/succeed, PLUS the
    name-invisible template kinds `modeled_on`, `tool_set_evolution_of` and
    `instance_of`) the window start denotes the moment of inheritance and MAY
    legitimately postdate the target's ``t_active_end``; that is valid and must
    not be swept as a defect. For concurrent-interaction kinds the window is a
    co-liveness period, and the test is two-sided: ``window[0]`` must be at
    least ``max`` of the two ``t_active_start`` values AND at most ``min`` of
    the two ``t_active_end`` values (nulls open). A start after either
    endpoint's ``t_active_end`` is a real defect.
    """

    model_config = STRICT

    id: str
    target_id: str
    kind: CrossEraCouplingKind
    path_type: PathType
    # Kind-dependent — see the temporal_window note above the Coupling class.
    temporal_window: tuple[int, Optional[int]]
    strength: Float01
    severity_scalar: Optional[Float01] = None
    confidence: Float01
    observable_signal: Optional[str] = None
    programmer_machine_id: Optional[str] = None
    canon_flag: CanonFlag
    causal_kind: Optional[CausalKind] = None
    wave_source: str

    # --- v0.2 direction disambiguation (see `RelationDirection`) ------------ #
    # Optional with a default: every v0.1 card omits it and stays valid.
    relation_direction: Optional[RelationDirection] = None

    @field_validator("kind", mode="before")
    @classmethod
    def _p29_kind(cls, v):
        if isinstance(v, str):
            valid = {ck.value for ck in CrossEraCouplingKind}
            if v in valid:
                return v
            confused = {st.value for st in SuccessionType}
            if v in confused:
                raise ValueError(
                    _p29_error(
                        v,
                        expected="CrossEraCouplingKind",
                        confused_with="SuccessionType",
                    )
                )
        return v

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)

    @model_validator(mode="after")
    def _check(self):
        # §12.1.7 — confidence < 0.5 ⟹ canon_flag must include [EXTRAP]
        if self.confidence < 0.5 and "EXTRAP" not in self.canon_flag:
            raise ValueError(
                f"CrossEraCoupling '{self.id}' has confidence={self.confidence} < 0.5 "
                f"but canon_flag={self.canon_flag!r} — §12.1.7 requires [EXTRAP] tag."
            )
        # Castells: path_type=technological + parasitic_extraction ⟹ programmer non-null
        if (
            self.path_type == PathType.technological
            and self.kind == CrossEraCouplingKind.parasitic_extraction
            and self.programmer_machine_id is None
        ):
            warnings.warn(
                f"CrossEraCoupling '{self.id}' is technological parasitic_extraction "
                f"but lacks programmer_machine_id (Castells convention).",
                MachineCardWarning,
                stacklevel=2,
            )
        # v0.2 — direction-sensitive kind with no relation_direction (soft only).
        if (
            self.relation_direction is None
            and self.kind.value in DIRECTION_SENSITIVE_COUPLING_KINDS
        ):
            _warn_missing_relation_direction(
                "CrossEraCoupling", self.id, self.kind.value
            )
        return self


# --------------------------------------------------------------------------- #
# MachineSnapshot                                                             #
# --------------------------------------------------------------------------- #


class MachineSnapshot(BaseModel):
    model_config = STRICT

    id: str
    era: Era
    phase: Phase
    year_range: tuple[int, int]
    year_uncertainty: Optional[int] = None
    regime: Regime
    gravitational_type: Optional[GravitationalType] = None  # derived
    state_variables: list[StateVariable] = Field(min_length=1)
    throughputs: Optional[list[Throughput]] = None
    coupling_strengths: Optional[dict[str, Float01]] = None
    class_agency_delta: Optional[dict[str, float]] = None
    archetype_distribution: Optional[dict[DatorArchetype, Float01]] = None
    pace_layer_mismatch_stress: Optional[bool] = None
    regime_fragility_counter: Optional[int] = None
    steeped_catalog: Optional[dict[str, list[str]]] = None
    ranked_forces: Optional[list[Any]] = None
    cia_matrix: Optional[dict[str, Any]] = None
    quadrant_scenarios: Optional[list[Any]] = None
    developed_scenarios: Optional[list[Any]] = None
    signposts: Optional[list[Any]] = None
    brier_update: Optional[CalibrationRecord] = None
    robust_strategies: Optional[list[Any]] = None
    canon_flag: CanonFlag
    confidence: Optional[Float01] = None
    sources: list[SourceCitation] = Field(min_length=1)
    wave_source: str

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)

    @model_validator(mode="after")
    def _check_archetype_sum(self):
        if self.archetype_distribution is not None:
            total = sum(self.archetype_distribution.values())
            if not (0.99 <= total <= 1.01):
                raise ValueError(
                    f"MachineSnapshot.archetype_distribution must sum to 1.0 "
                    f"(±0.01); got {total:.3f}."
                )
        return self


# --------------------------------------------------------------------------- #
# TranslationEvent (top-level)                                                #
# --------------------------------------------------------------------------- #


class TranslationEvent(BaseModel):
    model_config = STRICT

    id: str
    source_id: str
    target_ids: list[str] = Field(min_length=1)
    program: str
    mediator_ids: Optional[list[str]] = None
    current_moment: LatourCurrentMoment
    opp_strength: Optional[Float01] = None
    path_result_id: Optional[str] = None
    rival_translation_ids: Optional[list[str]] = None
    confidence: Optional[Float01] = None
    canon_flag: CanonFlag
    wave_source: str

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)


# --------------------------------------------------------------------------- #
# Machine (base class with Place- and Path-extra fields gated by validators)  #
# --------------------------------------------------------------------------- #


class Machine(BaseModel):
    """Top-level Machine card. Discriminators is_place / is_path gate §7 / §8 fields."""

    model_config = STRICT

    # --- §3.1 identity / metadata
    id: str
    name: str
    description: str
    lifecycle_status: LifecycleStatus
    #: True = this card describes a TYPE of machine; False = one named instance.
    #: `False` no longer requires `class_parent_id` (§12.1.12, relaxed
    #: 2026-09-10): set it False and leave the parent null when the class card
    #: does not exist on disk. Read the field as class-or-instance, and note
    #: that cards authored before that date under the old rule may say `true`
    #: because no parent was available — the historical `true`s were not
    #: re-audited.
    class_card: bool = True
    wave_source: str
    canon_flag: CanonFlag
    sources: list[SourceCitation] = Field(min_length=1)
    confidence: Optional[Float01] = None

    # --- §3.2 discriminators
    is_place: bool = False
    is_path: bool = False

    # --- §3.3 Bryant
    machine_type: MachineType
    substrate: list[SubstrateType] = Field(min_length=1)
    plasticity: PlasticityType
    has_interiority: bool
    actant_type: ActantType
    mode_set: Optional[list[ModeCode]] = None
    temporal_rate: Optional[Annotated[float, Field(ge=0.001, le=1e5)]] = None
    gravitational_weight: Optional[Float01] = None
    gravitational_type: Optional[GravitationalType] = None  # derived — write-rejected

    # --- §3.4 era / phase / pace
    parent_machine: Era
    phase_in_parent: Phase
    world_machine_phase: WorldMachinePhase
    pace_layer: PaceLayer
    regime: Regime
    #: Institutional-form lifespan in years. Floor 1, not 25: the 25 was
    #: undocumented, hit blind, and cost the Medellin Cartel card a value
    #: wrong by 47% (1976-1993 = 17 years) plus a round trip. Criminal
    #: organisations, ephemeral platforms, wartime agencies and
    #: single-programme institutions routinely run under 25 years
    #: (SMOKE-REPORT-3w §A2, resolved 2026-09-10).
    machine_lifespan: Annotated[int, Field(ge=1, le=100_000)]
    motor: Optional[Motor] = None
    motor_secondary: Optional[Motor] = None
    heavy_or_light: Optional[HeavyOrLight] = None

    # --- §3.5 stress / pressure / pathway
    landscape_pressure: Optional[list[LandscapePressure]] = None
    pressure_response: Optional[PressureResponse] = None
    transition_pathway: Optional[TransitionPathway] = None
    geels_level: Optional[GeelsLevel] = None

    # --- §3.6 cyclical / structural
    tep_paradigm_primary: Optional[TepParadigm] = None
    tep_paradigm_secondary: Optional[TepParadigm] = None
    tep_paradigm_contested: bool = False
    tep_phase: Optional[TepPhase] = None
    tep_period: Optional[TepPeriod] = None
    kondratiev_wave: Optional[KondratievWave] = None
    kondratiev_phase: Optional[KondratievPhase] = None
    secular_cycle_phase: Optional[SecularCyclePhase] = None
    collapse_mode: Optional[CollapseMode] = None
    wallerstein_position_geographic: Optional[WallersteinPosition] = None
    wallerstein_position_functional: Optional[WallersteinPosition] = None
    wallerstein_position_trajectory: Optional[list[tuple[int, WallersteinPosition]]] = None
    dm_current: Optional[DMFourCurrent] = None
    artifact_type_in_2026: Optional[ArtifactTypeIn2026] = None

    # --- §3.7 temporal
    t_emerge: Optional[int] = None
    t_active_start: int
    t_active_end: Optional[int] = None
    dormancy_period_years: Optional[int] = None  # derived

    # --- §3.8 inputs / outputs / couplings
    inputs: list[Throughput] = Field(min_length=1)
    outputs: list[Throughput] = Field(min_length=1)
    target: Optional[str] = None
    couplings: list[Coupling] = Field(default_factory=list)
    cross_era_couplings: list[CrossEraCoupling] = Field(default_factory=list)

    # --- §3.9 lineage
    successor_of: Optional[list[str]] = None
    preceded_by: Optional[list[str]] = None
    identity_lineage_id: Optional[str] = None
    succession_type: Optional[SuccessionType] = None
    succession_date_range: Optional[tuple[int, int]] = None
    typology_break_pattern: Optional[list[TypologyBreakPattern]] = None
    lineage_substrate: Optional[LineageSubstrate] = None
    class_parent_id: Optional[str] = None

    # --- §3.10 snapshots / state
    state_variables: list[StateVariable] = Field(min_length=1)
    phase_snapshots: Optional[list[MachineSnapshot]] = None
    tool_set_generations: Optional[list[ToolSetGeneration]] = None
    organizational_history: Optional[list[OrganizationalForm]] = None
    jurisdiction_splits: Optional[list[JurisdictionSplit]] = None

    # --- §3.11 per-machine indices
    delanda_territorialization: Optional[Float01] = None
    delanda_coding: Optional[Float01] = None
    black_box_depth: Optional[Annotated[int, Field(ge=0)]] = None
    purification_index: Optional[Float01] = None
    double_click_error: Optional[bool] = None
    opp_strength: Optional[Float01] = None
    proletarianization_risk: Optional[Float01] = None

    # --- §3.12 containment / dynamics
    place_id: Optional[str] = None
    contained_machine_ids: Optional[list[str]] = None
    dynamics_model: Optional[DynamicsModel] = None

    # --- §3.13 notable instances (class cards only)
    notable_instances: Optional[list[InstanceRef]] = None

    # --- §3.14 multi-view embeddings (computed)
    semantic_emb: Optional[list[float]] = None
    state_emb: Optional[list[float]] = None
    graph_emb: Optional[list[float]] = None
    schema_version: str = SCHEMA_VERSION

    # --- §7 Place-extra (when is_place=true)
    flows_in: Optional[list[str]] = None
    flows_out: Optional[list[str]] = None
    local_time_rate: Optional[Annotated[float, Field(ge=0.1, le=10.0)]] = None
    stories_so_far: Optional[list[str]] = None
    place_subtype: Optional[PlaceSubtype] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    spatial_extent: Optional[SpatialExtent] = None
    scaling_state: Optional[ScalingState] = None
    power_geometry_position: Optional[PowerGeometryPosition] = None
    gawc_tier: Optional[GaWCTier] = None
    command_function_density: Optional[Float01] = None
    headquarters_count: Optional[int] = None
    business_services_share: Optional[Float01] = None
    financial_services_share: Optional[Float01] = None
    network_centrality: Optional[Float01] = None
    labour_polarization_index: Optional[Float01] = None
    aps_export_orientation: Optional[Float01] = None
    expulsion_index_city: Optional[Float01] = None

    # --- §8 Path-extra (when is_path=true)
    source_id: Optional[str] = None
    target_id: Optional[str] = None
    path_type: Optional[PathType] = None
    path_mediation_kind: Optional[PathMediationKind] = None
    relation_type: Optional[RelationType] = None
    bidirectional: Optional[bool] = None
    flow_aggregation_level: Optional[FlowAggregationLevel] = None
    programmer_machine_id: Optional[str] = None

    # --- validators ---------------------------------------------------------

    @field_validator("canon_flag", mode="before")
    @classmethod
    def _canon(cls, v):
        return _validate_canon_flag(v)

    @field_validator("succession_type", mode="before")
    @classmethod
    def _p29_succession(cls, v):
        if isinstance(v, str):
            valid = {st.value for st in SuccessionType}
            if v in valid:
                return v
            confused = {ck.value for ck in CrossEraCouplingKind}
            if v in confused:
                raise ValueError(
                    _p29_error(
                        v,
                        expected="SuccessionType",
                        confused_with="CrossEraCouplingKind",
                    )
                )
        return v

    @field_validator("gravitational_type", mode="before")
    @classmethod
    def _gravitational_type_is_derived(cls, v):
        # §12.1.3 — never settable by author. Reject explicit assignment.
        if v is not None:
            raise ValueError(
                "Machine.gravitational_type is DERIVED (PageRank over "
                "gravitational_weight in Phase 2). It must not be set at "
                "construction time. Leave it null."
            )
        return v

    @field_validator("temporal_rate")
    @classmethod
    def _temporal_rate_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError(
                f"Machine.temporal_rate must be > 0 if set; got {v}."
            )
        return v

    @model_validator(mode="after")
    def _validate_machine(self):
        # §12.1.1 — is_place XOR is_path (both true → reject)
        if self.is_place and self.is_path:
            raise ValueError(
                "Machine cannot be both is_place=true AND is_path=true "
                "(§12.1.1 — mutually exclusive discriminators)."
            )

        # §12.1.2 — LM Machine MUST have motor=None
        if self.parent_machine == Era.LM and self.motor is not None:
            raise ValueError(
                f"LM Machine '{self.id}' has motor={self.motor!r}; LM machines "
                f"MUST have motor=null (§12.1.2; Wave 0 Q2 invariant)."
            )

        # §12.1.12 — t_active_end > t_active_start if both set
        if self.t_active_end is not None and self.t_active_end <= self.t_active_start:
            raise ValueError(
                f"t_active_end ({self.t_active_end}) must be > t_active_start "
                f"({self.t_active_start})."
            )

        # §12.1.9 — Place fields: flows_in AND flows_out non-empty
        if self.is_place:
            if not self.flows_in:
                raise ValueError(
                    f"Place Machine '{self.id}' must have flows_in non-empty "
                    f"(§12.1.9 — Massey identity-by-touch)."
                )
            if not self.flows_out:
                raise ValueError(
                    f"Place Machine '{self.id}' must have flows_out non-empty "
                    f"(§12.1.9 — Massey identity-by-touch)."
                )
            if self.local_time_rate is None:
                raise ValueError(
                    f"Place Machine '{self.id}' must set local_time_rate."
                )
            if self.place_subtype is None:
                raise ValueError(
                    f"Place Machine '{self.id}' must set place_subtype."
                )

        # §12.1.10 — Path fields: source_id, target_id, path_type required
        if self.is_path:
            missing = [
                f for f in ("source_id", "target_id", "path_type")
                if getattr(self, f) is None
            ]
            if missing:
                raise ValueError(
                    f"Path Machine '{self.id}' is missing required field(s): "
                    f"{missing} (§12.1.10)."
                )

        # §12.1.11 — successor_of non-empty ⟹ all 5 lineage fields required
        if self.successor_of:
            missing = []
            if not self.identity_lineage_id:
                missing.append("identity_lineage_id")
            if self.succession_type is None:
                missing.append("succession_type")
            if not self.typology_break_pattern:
                missing.append("typology_break_pattern")
            if self.succession_date_range is None:
                missing.append("succession_date_range")
            if self.lineage_substrate is None:
                missing.append("lineage_substrate")
            if missing:
                raise ValueError(
                    f"Machine '{self.id}' has successor_of={self.successor_of} "
                    f"but is missing required lineage field(s): {missing} "
                    f"(§12.1.11)."
                )

        # §12.1.13 — DAG acyclicity for lineage edges (within-card check; full
        # cross-card pass in validators.validate_card_collection).
        if self.successor_of and self.id in self.successor_of:
            raise ValueError(
                f"Machine '{self.id}' is its own successor — lineage cycle "
                f"(§12.1.13)."
            )

        # §12.1.12-ext — Place-extra fields require is_place=true; Path-extra
        # fields require is_path=true.
        place_extras = (
            "flows_in", "flows_out", "local_time_rate", "stories_so_far",
            "place_subtype", "lat", "lon", "spatial_extent", "scaling_state",
            "power_geometry_position", "gawc_tier", "command_function_density",
            "headquarters_count", "business_services_share",
            "financial_services_share", "network_centrality",
            "labour_polarization_index", "aps_export_orientation",
            "expulsion_index_city",
        )
        if not self.is_place:
            for f in place_extras:
                if getattr(self, f) is not None:
                    raise ValueError(
                        f"Machine '{self.id}' has Place-extra field "
                        f"'{f}' set but is_place=false. Set is_place=true "
                        f"or drop the field."
                    )

        path_extras = (
            "source_id", "target_id", "path_type", "path_mediation_kind",
            "relation_type", "bidirectional", "flow_aggregation_level",
        )
        # programmer_machine_id is shared between Path-extra and is_flow throughputs;
        # tolerated at Machine level for now.
        if not self.is_path:
            for f in path_extras:
                if getattr(self, f) is not None:
                    raise ValueError(
                        f"Machine '{self.id}' has Path-extra field "
                        f"'{f}' set but is_path=false. Set is_path=true "
                        f"or drop the field."
                    )

        # §12.1.12 (instance) — RELAXED 2026-09-10 (SMOKE-REPORT-3w §A3).
        #
        # The rule used to be `class_card=false` ⟹ `class_parent_id` required,
        # and it was backwards in practice: an author with a plainly singular
        # machine (the Medellin Cartel; `federal-reserve-qe-2008`) and no class
        # card on disk to point at could not say "instance". The rule pushed
        # them to `class_card: true` instead, so the field stopped tracking the
        # class/instance distinction and came to mean "has a class parent on
        # disk". Authoring the missing class card is usually out of a session's
        # scope, and forcing it produces a stub class nobody asked for.
        #
        # So `class_card: false` with `class_parent_id: null` is now legal and
        # is the correct encoding for an instance whose class is not on disk.
        # `class_parent_id` still means what it says; it is simply optional. A
        # card that later gains a class card should gain the back-reference.
        # NOT bulk-flipped: the cards that say `true` under the old rule were
        # authored honestly against it and only their authors can say which are
        # really instances.

        # --- soft warnings (§12.2) -----------------------------------------

        # §12.2.1 — DM card with 0 cross-era couplings to MM
        if self.parent_machine == Era.DM:
            mm_targets = [
                c for c in self.cross_era_couplings
                if c.target_id.endswith("-mm")  # weak signal; full check is cross-card
            ]
            # NOTE: real check is via target lookup in validate_card_collection.
            # Here we just warn if no cross-era couplings at all.
            if not self.cross_era_couplings:
                warnings.warn(
                    f"DM Machine '{self.id}' has zero cross_era_couplings "
                    f"(§12.2.1 — DM cards should link to MM).",
                    MachineCardWarning,
                    stacklevel=2,
                )

        # §12.2.2 — LM card with <3 cross-era couplings to MM/DM
        if self.parent_machine == Era.LM and len(self.cross_era_couplings) < 3:
            warnings.warn(
                f"LM Machine '{self.id}' has only "
                f"{len(self.cross_era_couplings)} cross_era_couplings (<3) "
                f"(§12.2.2 — LM cards should have ≥3 cross-era couplings to MM/DM).",
                MachineCardWarning,
                stacklevel=2,
            )

        # §12.2.3 — >8 cross-era couplings on one card
        if len(self.cross_era_couplings) > 8:
            warnings.warn(
                f"Machine '{self.id}' has {len(self.cross_era_couplings)} "
                f"cross_era_couplings (>8) (§12.2.3 — cap warning).",
                MachineCardWarning,
                stacklevel=2,
            )

        # §12.2.4 — Lineage break with single typology_break_pattern (unless
        # output_category_replacement alone)
        if self.successor_of and self.typology_break_pattern is not None:
            if len(self.typology_break_pattern) == 1:
                only = self.typology_break_pattern[0]
                if only != TypologyBreakPattern.output_category_replacement:
                    warnings.warn(
                        f"Machine '{self.id}' lineage break has a single "
                        f"typology_break_pattern ({only.value}); canonical "
                        f"threshold is ≥2 (or output_category_replacement alone) "
                        f"(§12.2.4).",
                        MachineCardWarning,
                        stacklevel=2,
                    )

        # §12.2.5 — phase_snapshots count outside [2, 4]
        if self.phase_snapshots is not None:
            n = len(self.phase_snapshots)
            if n < 2 or n > 4:
                warnings.warn(
                    f"Machine '{self.id}' has {n} phase_snapshots; "
                    f"Wave 0 default range is 2–4 (§12.2.5).",
                    MachineCardWarning,
                    stacklevel=2,
                )

        # §12.2.6 — linguistic-flow Throughput from machine without
        # {cognitive, semiotic} substrate
        substrate_names = {s.value for s in self.substrate}
        for tp in (self.inputs + self.outputs):
            if (
                tp.delanda_flow == DelandaFlow.linguistic
                and not ({"cognitive", "semiotic"} & substrate_names)
            ):
                warnings.warn(
                    f"Throughput '{tp.name}' on '{self.id}' has "
                    f"delanda_flow=linguistic but Machine substrate "
                    f"({substrate_names}) lacks cognitive/semiotic (§12.2.6).",
                    MachineCardWarning,
                    stacklevel=2,
                )

        # §12.2.7 — Coupling kind=tool_set_evolution_of but target shares no
        # identity_lineage_id (within-card heuristic: warn always if author
        # didn't set identity_lineage_id on this card).
        for c in self.couplings:
            if c.kind == "tool_set_evolution_of" and not self.identity_lineage_id:
                warnings.warn(
                    f"Coupling '{c.id}' on '{self.id}' has "
                    f"kind=tool_set_evolution_of but source card has no "
                    f"identity_lineage_id (§12.2.7).",
                    MachineCardWarning,
                    stacklevel=2,
                )

        return self


# --------------------------------------------------------------------------- #
# Module exports                                                              #
# --------------------------------------------------------------------------- #

__all__ = [
    # constants
    "SCHEMA_VERSION",
    "CANONICAL_STATE_VARIABLE_NAMES",
    "STATE_VARIABLE_DOMAINS",
    "STATE_VAR_ALIAS_MAP",
    "DIRECTION_SENSITIVE_COUPLING_KINDS",
    "COUPLING_KIND_ACTIVE_ROLE",
    # warning class
    "MachineCardWarning",
    # enums
    "Era", "Phase", "WorldMachinePhase", "Regime", "MachineType",
    "SubstrateType", "PlasticityType", "GravitationalType", "PaceLayer",
    "ActantType", "ModeCode", "Motor", "HeavyOrLight", "TepParadigm",
    "TepPhase", "TepPeriod", "GeelsLevel", "TransitionPathway",
    "CrossEraCouplingKind", "RelationDirection", "SuccessionType",
    "TypologyBreakPattern",
    "LineageSubstrate", "SecularCyclePhase", "CollapseMode", "KondratievWave",
    "KondratievPhase", "WallersteinPosition", "DMFourCurrent",
    "ArtifactTypeIn2026", "LifecycleStatus", "LatourCurrentMoment",
    "PearlRung", "DynamicsModel", "DatorArchetype", "CausalKind",
    "TimeRegime", "FlowAggregationLevel", "GaWCTier", "PlaceSubtype",
    "SpatialExtent", "EmergenceSubtype", "PolityScope", "FlowType",
    "DelandaFlow", "Commodity", "PathType", "PathMediationKind",
    "RelationType", "PressureResponse", "ConfidenceClass", "ForecastStyle",
    "Directionality", "Materiality", "Pre1962Proxy", "StateVariableUnit",
    # models
    "SourceCitation", "CalibrationRecord", "PowerGeometryPosition",
    "ScalingState", "ToolSetGeneration", "OrganizationalForm",
    "JurisdictionSplit", "LandscapePressure", "InstanceRef",
    "CalibrationAnchor", "StateVariable", "Throughput", "Coupling",
    "CrossEraCoupling", "MachineSnapshot", "TranslationEvent", "Machine",
]
