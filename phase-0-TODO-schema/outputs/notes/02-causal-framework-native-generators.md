# Notes — research/02-causal-substrate/framework-native-generators/findings.md

## Source
Three framework-native generators (heretic-finder, bug→feature inverter, Hidalgo machine-space adjacency) that propose cross-era successor Machine Card stubs and rank their plausibility — composed with Wave 0 / Geels / Perez / Hidalgo / Castells / Latour / DeLanda / Brander.

## Entities the schema must represent

- **MachineCard** — already the spine; this brief reads it as input AND treats generator outputs as *probabilistic Card stubs* (see HereticCandidate, FeatureCandidate, AdjacentMachine below). Schema must allow draft/stub status distinct from canonical, and must allow nested or referenced **sub-machines / internal actors / sub-processes** addressable by id (`day_machine_card.internal_actors`, `day_machine_card.sub_processes`).
- **HereticCandidate** — proposed sub-machine inside a Day Machine that carries Dawn-era logic. Fields: `parent_machine_card_id`, `sub_machine_description`, `dawn_machine_target`, `evidence_of_heresy: list[str]`, `heretic_density_contribution`, `confidence`.
- **FeatureCandidate** — proposed Dawn-Machine feature inverted from a Day-Machine bug. Fields: `day_bug_description`, `day_bug_machine_id`, `predicted_dawn_feature`, `mechanism_of_inversion: InversionMechanism`, `confidence`.
- **AdjacentMachine** — capability-space-adjacent candidate. Fields: `candidate_description`, `density_omega ∈ [0,1]`, `nearest_neighbor_phi ∈ [0,1]`, `inferred_coupling_features: list[str]`, `cross_era_dependency: str` (which generator seeded it), `confidence`.
- **CouplingFeatureSet** — derived view over a MachineCard used as the adjacency primitive: `{input_categories} ∪ {output_categories} ∪ {coupling_typology_types}`. Plus `substrate`, `pace_layer`, `machine_type`.
- **InversionMechanism** (enum, see below).
- **SupervisionTriple** — training-data unit: `(Day-Machine-card, heretic-sub-machine-description, Dawn-Machine-element)` or `(Day-Machine-bug, Dawn-Machine-feature, inversion-mechanism)`. Plus negative examples (Bruno, Leibniz).
- **TranslationEvent** (Latour, referenced) — heretic's founding act as a chain of `(problematization, interessement, enrolment)` moments that decide whether a heretic becomes a Dawn Machine founder.

## Relations the schema must encode

- **Card → sub-machine / internal actor / sub-process** — composition relation, addressable list, with per-sub-machine state vars (e.g. `ontological_doubt_prevalence`, `enforcement_cost_to_host`, `independent_income_route`, `refuses_premature_commitment_to_canon`).
- **HereticCandidate.parent_machine_card_id → MachineCard** — strict FK from candidate stub to host Day Machine.
- **HereticCandidate.dawn_machine_target → MachineCard | str** — typed pointer to the Dawn Machine element the heretic targets; may be `[EXTRAP]` string when no card exists yet.
- **FeatureCandidate.day_bug_machine_id → MachineCard** — bug is hosted in a specific Day Machine.
- **AdjacentMachine.cross_era_dependency** — provenance pointer to which other generator seeded the candidate (heretic-finder | bug→feature | capability-genealogy).
- **Coupling typology** — at least these named relation types must exist: `substrate_provision`, `adapted_inheritance`. These appear in the AWS worked example and must be represented as values of a coupling-kind enum or a free-text typology.
- **Cross-era couplings** — explicit need: MM-Dusk machines couple to DM-Dawn heretics (shelter, jurisdictional gap); DM-Day bugs couple to LM-Dawn features (inversion). Schema must allow couplings whose endpoints sit in different eras.
- **Genealogy / lineage** — "Adjacency must fall back to capability-genealogy proximity" for cold-start. Implies an explicit lineage edge type (capability inheritance, not contemporaneous coupling).

## Attributes / state variables

The generators read these (mostly Wave 0) variables as inputs — they must exist on the schema, mostly as numeric `[0,1]` or unbounded floats:

- Per host Day Machine: `fiat_progress_credibility`, `zombie_persistence_index`, `narrative_coherence`, `heretic_density`, `mm_byproduct_load` ∈ {low, medium, high, critical}, `excess_complexity_index`, `legibility_overhead_inverted` (bool), `pluralism_index`, `argument_of_progress_adoption`, `purification_index`, `plasticity_demand`, `push_fragmentation_count`, `real_virtuality_saturation` (RVSI), `capture_resistance_index`, `self_organized_criticality_proximity`, `new_nature_density`, `rewilding_fraction`, `divergence_index`.
- Per sub-machine: `ontological_doubt_prevalence`, `enforcement_cost_to_host`, `independent_income_route` (exists/null), `refuses_premature_commitment_to_canon` (bool).
- DeLanda axes on a Machine: `coding ∈ [0,1]`, `territorialization` (T) — used as `(T, C)` pair (e.g. MM Dusk `(high, low)`, DM Day `(0.30, 0.28)`).
- Phase metadata: `world_machine_phase ∈ {dawn, day, dusk}`, `geels_level ∈ {niche, regime, landscape}`, `tep_phase` (Perez, e.g. `turning_point`), `triple_alignment_flag` (bool).
- Era classification: which era the card belongs to (MM | DM | LM), with overlap allowed (cards span eras).
- Provenance tags: `[CANON]` vs `[EXTRAP]` flags on every claim/field-value.
- Confidence: per-candidate `confidence ∈ [0,1]`, plus a `composite_confidence` aggregator.

## Vocabularies / enums

- **Era**: `MM | DM | LM` (with sub-phase `dawn | day | dusk`).
- **InversionMechanism** (5 values, load-bearing):
  - `load_becomes_feature` — variety overload → variety as native substrate
  - `byproduct_becomes_substrate` — excess information → DM data-substrate
  - `failure_becomes_affordance` — Fiat Progress fails → Argument of Progress available
  - `enforcement_becomes_protocol` — capture mechanisms become explicit and contestable
  - `coding_overload_becomes_decode` — DeLanda: high-C breakdown → decoded assemblage feature
- **Coupling typology** (at least): `substrate_provision`, `adapted_inheritance` (used in worked examples; not exhaustive — schema should leave the enum open or extensible).
- **`mm_byproduct_load`**: `{low, medium, high, critical}`.
- **`tep_phase`** (Perez): includes `turning_point` (must be representable).
- **`geels_level`**: `niche | regime | landscape`.
- **`world_machine_phase`**: `dawn | day | dusk`.
- **`machine_type`** / **`substrate`** (Bryant-derived) — referenced as schema fields used in null-baseline backtest ("random proposal over Bryant `machine_type × substrate` combinations").
- **Candidate kind**: `heretic | bug_feature | adjacency | capability_genealogy_proxy` — used to label provenance of a proposed stub.

## Constraints

- **Cards are firmbytes** (Hidalgo) — minimal organizational units crystallizing a chunk of civilizational knowhow. Schema must support per-card capability-feature vectors derivable as `{inputs} ∪ {outputs} ∪ {coupling_typology}`.
- **Era overlap permitted** — same observation_year can host MM-Day, DM-Dawn, LM-niche machines simultaneously. No mutually exclusive era field.
- **Sub-machine addressability** — `day_machine_card.internal_actors` and `day_machine_card.sub_processes` must each be iterable, each entry addressable by id.
- **Coupling-feature extraction must be deterministic** from a Card's typed fields — adjacency math depends on stable feature vectors.
- **Confidence required on every generator output**; must be combinable: `composite = 0.40×heretic + 0.35×omega_normalized + 0.25×bug_coherence`.
- **TEP-phase boost**: confidence may be multiplied 1.25× (cap 1.0) when `tep_phase = turning_point` AND `mm_byproduct_load = critical` AND `triple_alignment_flag = True`.
- **Cold-start invariant** — when target_era corpus is empty, adjacency must fall back to seeds from heretic-finder + bug→feature + capability-genealogy. Schema must distinguish "no card exists" from "card exists but unranked."
- **`[CANON]` / `[EXTRAP]` flagging is mandatory** per field-value, not just per card.
- **Negative examples must be representable** — Bruno (failed enforcement-cost criterion), Leibniz (Day-Machine stabilizer) need a flag like `is_negative_supervision: bool` or a status enum.
- **Atomic guard rails** — heretic-finder: if `heretic_density < 0.001` on host, return `[]` (DM shelter not yet built). Bug→feature: only fire when `mm_byproduct_load ∈ {high, critical}`. Schema must permit these gates to be evaluated.

## Tensions / deferred decisions

- **Generator outputs vs canonical cards** — generator emits stubs ("`<|new_machine|>` stubs that become `add_machine` EditOps"). How does the schema distinguish *proposed* / *probabilistic* cards from *canonical* ones? Status enum? Confidence floor? Separate table?
- **Coupling typology enum closure** — only two values appear explicitly (`substrate_provision`, `adapted_inheritance`); the typology is clearly larger. Decide: closed enum (and enumerate fully via cross-brief synthesis) vs open string with controlled vocabulary.
- **Cross-era coupling representation** — does a coupling carry an explicit `era_of_source` and `era_of_target`, or is era inferred from endpoint cards? Cross-era is the spine of the prediction task; needs first-class treatment, not derived.
- **Phi (φ) and density (ω) values: stored or recomputed?** φ matrix is over all Card×Card pairs; for 360+ cards this is large but tractable. Brief implies on-demand computation. Schema may need a cached `phi_matrix` view or accept recompute cost.
- **Pearl Rung 1 limit** — "all generators operate associationally"; the brief flags every generator output as needing a `causal_kind: associational | structural` annotation. **Direct schema hook**: every Coupling and every Card may need a `causal_kind` flag.
- **Lineage edges vs coupling edges** — "capability-genealogy proximity" implies a lineage edge type distinct from contemporaneous coupling. Brief does not name it. Wave 6 ontology / Wave 1 Bryant may already cover this; cross-brief check required.
- **Within-Day-Machine pathology vs era-transition signal** — same bug variable can mean either; distinguishing requires *trajectory* not just snapshot. Implies schema must carry phase-snapshot trajectories (state variable values at multiple times), not just current-state.
- **Timing orthogonality** — generators answer *what*; Wave 0 + Geels + Perez answer *when*. Schema must keep these separable: a candidate Card may be plausible structurally yet timing-misaligned.
- **Composite weights 40/35/25** are explicitly `[EXTRAP]` pending backtest. Schema should not hard-code weights — store per-candidate component scores so weights are re-tunable.

## Direct quotes worth preserving

- > "non-canonicity, the bugspace of the modernity machine, is the feature space of the divergence machine" (Rao, DM I).
- > "In most parts of the world at the time, his tendencies of thought would have gotten him killed." (Rao on Spinoza inside Dutch Republic 1660.)
- > "resist the temptation to jump the gun" (Rao, on naming specific LM heretics as of Feb 2026.)
- > "Machine Cards are **firmbytes** in Hidalgo's vocabulary — the minimal organizational unit crystallizing a chunk of civilizational knowhow."
- > "The generators tell you *what* emerges; the existing filters tell you *when*."
- > "A heretic's founding act IS a translation: problematization … interessement … enrolment" (Latour mapping).
- > "all generators operate associationally … No causal DAG over civilizational machine-space."
- > Composite confidence: `0.40×heretic_conf(c) + 0.35×omega_normalized(c) + 0.25×bug_coherence(c)`.
- > Hidalgo φ formula: `phi = min(p_seed_given_cand, p_cand_given_seed)` over coupling-feature overlap.
- > Density: `ω = Σᵢ x_i · φ(feature_i, candidate) / Σᵢ φ(feature_i, candidate)`.
