# Notes — research/02-causal-substrate/meadows-system-dynamics/findings.md

## Source
Meadows' stocks/flows/feedback-loops formalism + 12 leverage points, mapped onto Bryant's Machine/Place/Path ontology and reconciled with Pearl's DAG via time-unrolling. Provides the *functional form* for structural equations; Pearl provides the topology.

## Entities the schema must represent

- **Stock** — modeled as a `Machine` subtype, NOT a separate ontological category. A stock IS a machine that accumulates inputs and monitors own state. Required new fields: `stock_level: float`, `stock_units: str`. Examples: industrial capital stock, population, `fiat_progress_credibility` (abstract stock).
- **Flow** — modeled as a `Path` subtype. A flow IS a path between two stock-machines. Required new fields: `flow_rate: float`, `flow_direction: inflow|outflow`, `rate_units: str`.
- **Reinforcing loop (R-loop)** — encoded as a *cyclic Path pattern*, realized in the time-unrolled DAG as forward-in-time edges. Carries `loop_type: reinforcing|balancing` on the closing edge.
- **Balancing loop (B-loop)** — same pattern, with negative `gravitational_weight` on the closing path and `relation_type=competitive`.
- **Delay** — encoded as a Path *attribute* (`delay_years: int`), implemented as the time offset in the Pearl `time_unroll` step.
- **World3 sectors as first-class tag** — every Machine Card carries `world3_sector` tag from a closed enum (see vocabularies).
- **World Machine era as super-Place** — MM, DM, LM sit as top-layer super-Places *containing* World3 sector sub-graphs. Era is an enclosing Place, not a Machine attribute alone.
- **Behavioral archetype** — per machine × phase, a named dynamical signature (exponential growth, S-curve, limits-to-growth, overshoot-and-collapse, slow exponential, self-organized criticality).
- **Leverage-point intervention** — typed intervention class (rungs 12 → 1), each mapped to a concrete graph operation (slider, path edit, loop weight, paradigm shift).

## Relations the schema must encode

- **Stock ↔ Flow**: every Flow Path couples exactly two stock-Machines (source stock → target stock), with explicit `inflow`/`outflow` direction relative to each endpoint.
- **R-loop / B-loop closure**: cyclic in synchronic view; resolved by time-unrolling so the closing edge becomes a cross-step path (e.g. `delay_years=25` makes the close edge `t → t+25` instead of `t → t+0`).
- **Inter-sector couplings** must be typed: `resource_extraction`, `pollution_generation`, `food_to_mortality`, `health_services` (named `coupling_kind` values).
- **Composite Machines**: e.g. Population decomposes into 4 sub-Machines (age cohorts) joined by inflow/outflow Paths; Industrial / Service / Agricultural Capital are three separate sub-Machines (explicitly: "**Do not collapse to single Machine**").
- **Era-overlay query mode**: schema must support two simultaneous filters — "all machines in DM Day circa 2025" AND "industrial-capital sector machines across all eras." Both are graph filters over the same flat graph; no separate stores.
- **Shifting loop dominance**: the same Machine in different phases has a *different dominant loop*. Implies the loop-strength is itself a time-indexed property, not a static label.
- **Leverage point → graph operation mapping** is itself a relation: each rung maps to one or more concrete EditOps (slider on parameter, `add_path`, `delete_path`, path attribute editor, loop weight editor, era-transition event).

## Attributes / state variables

State-variable fields needed on a Machine to support SD formalism:

- `stock_level: float`, `stock_units: str` — when the Machine acts as a stock.
- `has_interiority: bool` — load-bearing for the stock-as-Machine mapping; only Machines with interiority can be stocks.
- `pace_layer` — captures SD-relevant time constants (Meadows' rung 9 / delay lengths): `nature` (slowest) through `fashion` (fastest); `infrastructure` for capital stocks.
- `world3_sector` — closed enum tag (see vocabularies).
- `world_machine_phase` — `dawn | day | dusk`.
- `regime` — Cynefin-style `complicated | complex | chaotic`. Load-bearing for leverage point #3 (goal shift) and #1 (transcendence as `regime=chaotic`).
- `zombie_persistence_index`, `heretic_density`, `fiat_progress_credibility`, `narrative_coherence`, `mm_byproduct_load`, `legibility_coverage`, `pluralism_index`, `argument_of_progress_adoption`, `class_agency_delta`, `capture_resistance_index`, `self_organized_criticality_proximity`, `print_titles_per_capita`, `excess_complexity_index` — Wave 0 state variables consumed by leverage-point logic.

Fields needed on a Path:

- `flow_rate: float`, `flow_direction: inflow|outflow`, `rate_units: str` — when the Path acts as a flow.
- `delay_years: int` — load-bearing for the time-unroll offset; also IS the rung-9 leverage point.
- `path_type: energetic|information|technological|semiotic|corporeal` (Bryant) — material flows = `energetic`, information flows = `information`.
- `loop_type: reinforcing|balancing` — only set on the closing edge of a loop pattern.
- `relation_type: symbiotic|parasitic|competitive|neutral` — competitive on B-loops in the worked example.
- `gravitational_weight: float` — negative on B-loop closing path.
- `loop_strength` (implicit, time-indexed) — required to capture "shifting loop dominance."

## Vocabularies / enums

- **`world3_sector`** (closed enum, 6 values): `population | industrial_capital | service_capital | agriculture | nonrenewable_resources | pollution`.
- **`coupling_kind`** (open, named values include): `resource_extraction`, `pollution_generation`, `food_to_mortality`, `health_services`.
- **`flow_direction`**: `inflow | outflow`.
- **`loop_type`**: `reinforcing | balancing`.
- **`path_type`** (Bryant, referenced): `corporeal | technological | semiotic | energetic`.
- **`relation_type`** (Bryant, referenced): `symbiotic | parasitic | competitive | neutral`.
- **`pace_layer`** (Brand, referenced): `nature | culture | governance | infrastructure | commerce | fashion`.
- **`world_machine_phase`**: `dawn | day | dusk`.
- **`regime`** (Cynefin-style): `complicated | complex | chaotic`.
- **`is_place`** (bool) — Resources, Pollution, Arable Land are Places not Machines.
- **`spatial_extent`** (Place attribute): e.g. `region` for arable land.
- **`substrate`**: `animate | inanimate` (used in worked example).
- **Behavioral archetype enum** (per machine × phase):
  - `exponential_growth`, `s_curve`, `limits_to_growth`, `overshoot_and_collapse`, `slow_exponential`, `self_organized_criticality` (this last [EXTRAP], "not classifiable with Meadows archetypes" but still a tag).
- **Leverage-point class** (4 UI modes):
  - `tune` (rungs 12–9: parameters, buffers, structure, delays)
  - `reform` (rungs 8–5: loop strengths, info flows, rules)
  - `restructure` (rungs 4–3: self-organize, goals)
  - `transform` (rungs 2–1: paradigm, transcendence)

## Constraints

- **No new top-level schema types are needed** — Bryant Machine + Path with optional SD annotations cover the full SD formalism. Stocks and Flows are NOT separate types; they are typed Machines/Paths.
- **Stocks change only via flows** — `stock(t+Δt) = stock(t) + (inflow_rate(t) − outflow_rate(t)) × Δt`. No discontinuous stock changes from any source other than a flow.
- **Pearl + Meadows compose at different levels**: Pearl handles topology and identification; Meadows handles sub-tick dynamics and leverage typing. Meadows' equations populate Pearl's F-functions. They do not contradict.
- **All R-loops and B-loops must be time-unrollable** — i.e. the closing edge gets a `delay_years` offset that turns a synchronic cycle into a forward-in-time DAG edge. Implies every loop's closing path needs an explicit delay value.
- **Sectors are analytical tags, not ontological containers** — flat graph with `world3_sector` tag is mandated. **"Do not use sub-graphs."**
- **Composite Machines decompose explicitly**: Population → 4 cohort sub-Machines; Capital is three separate Machines (Industrial / Service / Agricultural).
- **Era overlap is mandatory** at the structural level: "MM and DM are both non-zero simultaneously; the transition is a ramp, not a switch" (Gramsci Gap). Schema must not enforce mutually-exclusive era flags.
- **Behavioral archetype must be phase-specific**: MM Dawn = exponential→S-curve; MM Day = limits-to-growth/overshoot; MM Dusk = overshoot-and-collapse. One Machine, three behavioral signatures across phases. Implies archetype field is part of a per-phase snapshot, not a card-global field.
- **LM SOC is qualitatively different** — "Meadows' R/B loop typology does not apply" to LM. Schema must allow a Machine to declare its dynamics fall outside the SD archetype set (e.g. via an `archetype=self_organized_criticality` value or `dynamics_model: meadows_sd | abm | mixed`).
- **Paradigm transitions = rung-2 events**: each WM maps to a paradigm (MM=legibility, DM=variety, LM=liveness [EXTRAP]). Era transitions are rung-1 (transcending). Schema must permit annotating transitions as rung-2 (within-era reform) vs rung-1 (era boundary).

## Tensions / deferred decisions

- **Pearl-DAG vs Meadows-cycle contradiction is dependency-closed** by time-unrolling (per brief header: "PRD top-5 gap #3"). But the schema must commit: either store the cyclic synchronic view (compact, requires `time_unroll` op at query time) or the unrolled DAG (verbose, no transformation needed). Brief favors keeping cycles in authoring and unrolling at simulation time.
- **Stocks-as-Machines via subtype vs optional fields** — brief says "no new top-level schema types"; uses optional `stock_level`/`flow_rate` fields. But this conflates stocks with non-accumulating Machines structurally. Decision deferred: typed Machine subtype (`MachineKind = stock | event | actor | …`) vs. presence-of-field-implies-stock.
- **Gramsci Gap as composite state** — MM nodes (`world_machine_phase=dusk`, `zombie_persistence_index > 0.7`) AND DM nodes (`world_machine_phase=dawn`, `heretic_density > 0.05`) coexist; same actor can operate under both paradigms. Schema needs either a per-actor multi-era binding or per-relation paradigm tagging. Not resolved.
- **LM archetype is outside Meadows typology** [EXTRAP] — flagged for ABM/Mesa sub-model injection; SCM receives aggregate SOC statistics as exogenous input. Schema must allow a Machine to have `dynamics_model = abm` and an associated aggregate-statistics interface.
- **Shifting loop dominance** is dynamical but the schema is largely static. Either (a) store loop strength as a phase-indexed array, (b) compute loop strength at sim time from state, or (c) store a `dominant_loop_history` trajectory. Open.
- **Leverage-point UI design overlaps with EditOp vocabulary** — rung 10 is `add_path`/`delete_path`; rung 9 is path attribute editor; rung 5 is `add_path` with `path_type=semiotic`. The schema may need the leverage-point class to live on the EditOp itself (not on the Machine) as `intervention_class ∈ {tune, reform, restructure, transform}`.
- **`fiat_progress_credibility` is called an "abstract stock"** but isn't extensive/material. Schema must permit non-material stocks; needs explicit `stock_units` flexibility (e.g. `credibility` as a unit) and may need a `stock_kind: material | informational | normative` distinction.
- **`world_machine_phase` on cards vs. on overlay**: brief uses both — phase as a card field, AND era as a super-Place wrapper. Could be redundant or could be both-needed (card field for fast filter; super-Place for graph nesting).

## Direct quotes worth preserving

- > "stock(t + Δt) = stock(t) + (inflow_rate(t) − outflow_rate(t)) × Δt"
- > "A stock IS a machine: it accumulates inputs, monitors own state (`has_interiority=True`), exhibits inertia."
- > "A flow IS a path: it couples two stock-machines, carries a typed throughput, transforms what passes through it."
- > "no new top-level schema types are needed. Bryant Machine and Path with `stock_level`/`flow_rate` fields added as optional annotations accommodate all SD formalism."
- > "Pearl provides the DAG topology; Meadows provides the functional form. **They do not contradict — they compose at different levels of description**."
- > "**Do not use sub-graphs.** Bryant's ontology is a flat ecology; sector boundaries are analytical, not ontological."
- > "**Do not collapse to single Machine** — keep Industrial, Service, Agricultural Capital as three sub-Machines"
- > "MM = Legibility … DM = Variety … LM = Liveness [EXTRAP]" — paradigms = rung-2.
- > Gramsci Gap: "The same actor … operates under different paradigms simultaneously … a *superposition* of two rung-2 states, not a transition between them."
- > LM SOC: "Meadows' R/B loop typology does not apply. Model as Mesa ABM sub-component injecting aggregate SOC statistics into the SCM."
- > "MM's 'overshoot and collapse' archetype (Dusk) follows the structural form in World3 standard run … the structural explanation for why Modernity Machine repair is impossible from within."
- > Leverage point #9 (delays) = `delay_years` on a Path; #6 (info flows) = `add_path` with new monitoring; #5 (rules) = `add_path` with `path_type=semiotic`, `relation_type=symbiotic`; #4 (self-organize) = novel-cycle creation; #3 (goals) = shifting `regime` field; #2 (paradigm) = `world_machine_phase` transition; #1 (transcend) = `regime=chaotic`.
