# Machine Card Schema v0.1 — Draft

**Author**: schema-synthesis agent (independent synthesis, post-Wave-6)
**Date**: 2026-05-24
**Scope**: derived solely from the 27 `findings.md` files in `research/00-*` through `research/09-*`, plus the project-vision context files (`WHAT_THIS_IS.md`, `RESEARCH_AUDIT_BRIEF.md`, `Prime Radiant.md`, `MVP_PLAN.md` §§ TL;DR/1/3/4/5, `CLAUDE.md`). Not yet reconciled against any prior prescribed spec — that work happens in Step 5 (`delta_report.md`).
**Implementation note**: this file specifies the schema in markdown. A downstream agent translates to Pydantic v2 (or OWL/RDF + JSON-LD). The design is OWL-style — entities + properties + relations + cardinalities + closed vocabularies — so it lifts cleanly to either implementation.
**Hard constraint**: every field, enum, and constraint below cites its source brief(s). Where a decision was forced by cross-brief tension, §4 records the reconciliation.

---

## §1 — Modeling stance

### §1.1 The base ontology is flat (Bryant)

Following Bryant's onto-cartography (Wave 1 `bryant-onto-cartography`), the schema commits to a flat ontology in which **Machine is the universal primitive**. Every modeled entity is a Machine; Place and Path are not separate top-level classes but Machine subclasses distinguished by discriminator flags (`is_place: bool`, `is_path: bool`). The motivation is doctrinal — Bryant p. 114 ("a world is an ecology of loosely coupled machines linked by machines without any of these machines totalizing world") — and operational: it lets the simulator treat any node uniformly when computing PageRank-style gravitational topology, retrieval, or trace emission.

Subclass invariants:

- `is_place=True` Machines are stable topological fields produced by machine-couplings; their internal relations are *severable* without destroying the ecology (vs. a tight Machine whose are not).
- `is_path=True` Machines are hyperedges with required `source_id` and `target_id` (each pointing to any Machine). They are themselves Machines that *transform what flows through them* (Bryant p. 143).
- A Machine cannot have both flags true. Both false → tight Machine (default).

The schema does **not** introduce separate top-level `Place` or `Path` types. The discriminator pattern keeps the type system OWL-compatible (Place and Path are OWL subclasses of Machine with restriction axioms).

### §1.2 Cards are classes by default, with named instances when load-bearing

Following `RESEARCH_AUDIT_BRIEF.md` §6.1 and confirmed by the Wave 9 atlas (`09-atlas-dm-mm-industrial-stubs`), Machine cards are **classes** by default ("joint-stock company", "central bank", "social-media platform") rather than instances. Named instances ("VOC", "Federal Reserve", "Wikipedia") attach to a class card via `notable_instances: list[InstanceRef]` UNLESS the instance is singularly load-bearing for an era's identity, in which case it gets its own card. The atlas validates this pattern over 80 stubs.

The instance-vs-class decision is per-card and case-by-case; the schema enforces only that the discrimination is *explicit* (every named instance is either its own card OR an `InstanceRef` on a class card — never both, never neither). The Wave 9 atlas surfaces several pending splits (Gold Standard → 3 cards; ICANN/IETF/W3C → 1 class + 3 instances) which the schema must accommodate without breaking. See §4-T1 reconciliation.

### §1.3 A Machine carries a phase-snapshot trajectory; structural breaks spawn a new card

Following `RESEARCH_AUDIT_BRIEF.md` §3 and Wave 1 `machine-substitution-lineage`:

- **Quantitative within-typology evolution** is captured as multiple `MachineSnapshot` entries on a single card, indexed by `(era, phase, year_range)`. Each snapshot carries the full state-variable bundle, throughputs, coupling strengths, regime, and gravitational/scaling values at that phase.
- **Structural typology evolution** (substrate change, input/output category replacement, coupling-typology shift, operational-grammar collapse) spawns a **new Machine card** with `identity_lineage_id` (UUID, shared across the cluster) and a `successor_of: list[str]` edge pointing to predecessor(s).
- Lineage is a **DAG, not a tree** — `successor_of` and `preceded_by` are `list[str]` so the schema supports both merger (two predecessors → one successor) and branching (one → multiple).
- The Wave 1 brief's base discrimination rule applies at the *class* level: same Machine across snapshots ⟺ input/output categories, substrate set, `machine_type`, and coupling typology remain identifiable through human reading, AND DeLanda `coding` remains recognizable.

### §1.4 Couplings are edges (Paths), and cross-era couplings are typed metadata on those edges

Following Wave 1 `cross-era-coupling-typology`: **`CrossEraCoupling` is additive on top of Bryant Path**. Intra-era couplings continue to live in Machine's `couplings: list[Coupling]`; era-spanning ones live in a parallel `cross_era_couplings: list[CrossEraCoupling]`. The two are distinct because they take different vocabularies (`coupling_kind` for era-phase relation vs. Bryant's `relation_type` for synchronic relation), and the simulator's cross-era prediction task needs era-spanning ones first-class.

**Lineage edges (`successor_of`) are distinct in kind from CrossEraCoupling edges.** A lineage edge marks IDENTITY ("this card *is* the successor of that card"); a CrossEraCoupling marks FUNCTIONAL DEPENDENCY ("this card *depends on* or *inherits from* that card"). Both must be populated on successor cards (a substrate-jumped DM-Platform card has `successor_of` → JSC-Industrial AND `cross_era_couplings` of kind `adapted_inheritance` → JSC-Industrial). See §4-T2 reconciliation.

### §1.5 Provenance is per-attribute, not per-card

Following Wave 0 (`[CANON]/[EXTRAP]` flags must be preserved by downstream agents; "downstream agents must preserve these flags"), Wave 1 Bryant (`wave_source` + `canon_flag` on every `StateVariable`), and Wave 2 framework-native-generators (per-field `canon_flag`):

Every state variable, every coupling, every snapshot field carries:

- `canon_flag: CanonFlag` — one of `[CANON]`, `[EXTRAP]`, or a hybrid form like `[CANON-framing; EXTRAP-threshold]`.
- `confidence: float ∈ [0.0, 1.0]` (Wave 0 calibration anchors used three ordinal values High/Medium-High/Medium; we normalize to float).
- `source: list[SourceCitation]` — at least one cite (Wave 0 attributes are sourced per-field).
- `wave_source: str` — the wave/brief whose vocabulary this field came from (Wave 8 Mesa requires this on every write).

Confidence-vs-canon-flag interaction: `confidence < 0.5` requires `canon_flag = [EXTRAP]` (Wave 1 cross-era-coupling-typology constraint).

### §1.6 Confidence and Brier-scoring sit at the snapshot/coupling level, not the Machine level

Wave 7 Tetlock flagged the confidence-layer location as unresolved. The schema commits: **confidence lives on the smallest decidable artifact**, which is (a) per-attribute on any state variable, (b) per-coupling, (c) per-snapshot for aggregate predictions (signposts, archetype_distribution). Machine-level confidence is not stored; it is derived as a weighted mean over the card's snapshots and couplings when needed. See §4-T7.

### §1.7 Stub-validity is a gradient, not a boolean

Following Wave 2 framework-native-generators + Wave 7 Ritchey + `RESEARCH_AUDIT_BRIEF.md` §6.5, every Machine carries a `lifecycle_status: LifecycleStatus` enum (`stub | proposed | reviewed | integrated | retired`). A stub-valid card is the minimal subset:

- `id` (required)
- `name` (required)
- `parent_machine` ∈ {MM, DM, LM} (required)
- `phase_in_parent` (required)
- `couplings` with ≥1 entry to an existing card (required for stubs `proposed` or higher)
- `state_variables` with ≥1 entry (required)
- `lifecycle_status` (required)
- All other fields optional but flagged `[STUB]` if absent.

A `stub` advances to `proposed` when Ritchey CCA filter passes (no `X` incompatibilities; ≤1 `K` warning across the 5 Ritchey dimensions: `world_machine_phase`, `regime`, `energy_regime`, `wallerstein_position_geographic`, `secular_cycle_phase`).

### §1.8 The schema separates "what is" from "what was edited"

Following Wave 2 Pearl + Wave 8 Mesa: edits to the graph (LLM proposals, ABM outputs, supervisor overrides) flow through an **`EditOp` vocabulary**. The schema declares the EditOp set but does not encode edit *history* as first-class entities; that's persistence-layer concern. What the schema enforces:

- Every EditOp carries `wave_source` (where the proposed change came from).
- ABM-origin edits may emit ONLY `update_state_variable(machine_id, sv_name, value, wave_source)` (Wave 8 hard constraint — `ABMBoundaryViolation` if violated).
- Pearl-rung gating: each EditOp records `pearl_rung ∈ {observational, interventional, counterfactual}`; promotion from observational requires explicit do-calculus or instrument review (Wave 2 Pearl).

### §1.9 Entity inventory (this draft pins these)

| Entity | Kind | Realization |
|---|---|---|
| **Machine** | base class | top-level node; carries discriminator `is_place`, `is_path` |
| **MachineSnapshot** | embedded list on Machine | per-phase state |
| **Throughput** | embedded list on Machine and Path | typed flow units |
| **StateVariable** | embedded list on Machine and Snapshot | typed scalar with provenance |
| **Coupling** | embedded list on Machine | intra-era edge (synchronic); also a Path (Bryant) for the graph layer |
| **CrossEraCoupling** | embedded list on Machine | era-spanning edge, additive metadata on a Path |
| **LineageEdge** | encoded as `successor_of` / `preceded_by` lists + `identity_lineage_id` | identity-across-typology-breaks |
| **TranslationEvent** | top-level *process* node, not in graph topology | Latour Callon-stage process (begin → enrol → stabilize/betray) |
| **InstanceRef** | embedded list on Machine | named instance under a class card |
| **SourceCitation** | embedded on StateVariable / Coupling | per-attribute provenance |
| **CalibrationAnchor** | top-level event node | dated historical event anchoring phase-turn-on/off (Wave 0) |
| **CalibrationRecord** | embedded on Snapshot (Tetlock) | Brier-component bookkeeping |
| **ScalingState** | embedded sub-object on Place-Machine | West/Hidalgo scaling + complexity block |
| **ToolSetGeneration** | embedded list on Machine | within-card tool-set evolution (Wave 9 §3.3.10) |
| **OrganizationalForm** | embedded list on Machine | legal-form mutation history (Wave 9 §3.5.21) |
| **JurisdictionSplit** | embedded list on Machine | same-machine-different-regulator (Wave 9 §3.5.22) |
| **LandscapePressure** | embedded list on Machine | Geels MLP / Wave 8 pressure description (Wave 3, 8) |
| **EditOp** | not a stored entity — a typed action | LLM/ABM/supervisor edit language |

Notably **NOT** entities (deliberate):

- **Agents** — Wave 8 Mesa is explicit: agents are derived views, not stored. (Decision recorded; see §4-T3.)
- **Place** as separate class — Place is a Machine subclass (`is_place=True`). The schema supports Sassen's GlobalCity by adding fields to Place-Machines, not by introducing a new class.
- **Path** as separate class — same rationale; `is_path=True` Machines with `source_id`/`target_id`.

---

## §2 — Per-entity field tables

Column legend: `cardinality` uses OWL-style (`1` = exactly one; `0..1` = optional; `0..*` = list, optional; `1..*` = list, at least one).

### §2.1 Machine (base class)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `id` | str (kebab-case slug, era-clustered) | — | 1 | required | 09-atlas | every stub has a slug id; era-clustered for retrieval |
| `name` | str | — | 1 | required | 00 / 09 | human-readable class name |
| `description` | str | — | 1 | required | 01-bryant | source for `semantic_emb` (gemma3) |
| `lifecycle_status` | enum | `stub \| proposed \| reviewed \| integrated \| retired` | 1 | required | 02-framework-native-generators / 07-ritchey | stub-validity gradient |
| `parent_machine` | enum | `MM \| DM \| LM` | 1 | required | 00 | era assignment |
| `phase_in_parent` | enum | `dawn \| day \| dusk \| gramsci_gap \| periphery_irruption` | 1 | required | 00 / 09-atlas §3.2.7 | phase within era |
| `is_place` | bool | — | 1 | required (default false) | 01-bryant | discriminator |
| `is_path` | bool | — | 1 | required (default false) | 01-bryant | discriminator |
| `machine_type` | enum | `corporeal \| incorporeal` | 1 | required | 01-bryant | Bryant primitive |
| `substrate` | list[enum] | `inanimate \| animate \| cognitive \| social \| semiotic` | 1..* | required | 01-bryant | Bryant primitive; multi-valued because Wave 9 stubs use sets |
| `plasticity` | enum | `rigid \| plastic` | 1 | required | 01-bryant | Bryant; predicts within-card vs. lineage-break trajectory |
| `has_interiority` | bool | — | 1 | required | 01-bryant | "for-itself" monitoring; Bryant pp. 57–65 |
| `actant_type` | enum | `human \| organization \| artifact \| infrastructure \| document \| place \| quasi_object` | 1 | required | 01-latour | Latour; `quasi_object` for boundary-crossing entities |
| `temporal_rate` | float (>0; 0.001–100000) | — | 0..1 | optional | 01-bryant | significant inputs processed per year (Bryant p. 158) |
| `pace_layer` | enum | `nature \| culture \| governance \| infrastructure \| commerce \| fashion` | 1 | required | 03-braudel | Stewart Brand layers; resolves Wave 0 undefined-field flag |
| `regime` | enum | `clear \| complicated \| complex \| chaotic` | 1 | required | 00 | Cynefin; per-Machine (Wave 7 Brander confirms not global) |
| `world_machine_phase` | enum | `dawn \| day \| dusk` (+ `gramsci_gap`) | 1 | required | 00 / 01-bryant | aligned to `phase_in_parent` |
| `machine_lifespan` | int (years) | — | 1 | required | 00 | expected total lifespan; required for non-stationary cycle-time modeling |
| `motor` | enum | `pull \| push \| emergence \| flywheel \| null` | 0..1 | required for MM (`pull`) and DM (`push`); `null` for LM | 00 / 09-atlas §3.1.3 | atlas surfaces `flywheel` for platform machines; LM must be `null` (Wave 0 Q2) |
| `motor_secondary` | enum (same values) | — | 0..1 | optional | 09-atlas §3.1.3 | for flywheel-disambiguation when needed |
| `heavy_or_light` | enum | `heavy \| light \| heavy_light_asymmetric` | 0..1 | optional | 09-atlas §3.1.4 | atlas adds asymmetric for two-sided platforms |
| `gravitational_weight` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 01-bryant | participates in PageRank for `gravitational_type` |
| `gravitational_type` | enum (derived) | `bright \| dim \| dark \| rogue \| satellite \| black_hole` | 1 | required (derived, not editor-set) | 01-bryant | Bryant Ch. 7; PageRank-style over `gravitational_weight`; never set directly |
| `landscape_pressure` | list[LandscapePressure] | — | 0..* | optional | 03-geels / 08-mesa | external pressure description; sub-object |
| `pressure_response` | enum | `none \| absorb \| reform \| restructure \| collapse \| reorganize` | 0..1 | optional | 03-geels / 03-tainter | corresponds to Geels pathway selection |
| `transition_pathway` | enum | `transformation \| reconfiguration \| technological_substitution \| de_alignment_re_alignment \| substrate_jump` | 0..1 | optional | 03-geels + 01-cross-era-coupling-typology | Geels enum extended with `substrate_jump` |
| `tep_paradigm_primary` | enum | `pre_tep_commercial \| pre_tep_printing \| pre_tep_atlantic \| tep1_industrial \| tep2_steam_railways \| tep3_steel_electricity \| tep4_oil_auto \| tep5_ict \| tep6_ai_biotech` | 0..1 | required for `parent_machine ∈ {MM, DM}` | 03-perez | last 4 are `[EXTRAP]` |
| `tep_paradigm_secondary` | enum (same values) | — | 0..1 | optional | 09-atlas §3.1.1 | atlas surfaces 10+ machines spanning paradigm boundaries |
| `tep_paradigm_contested` | bool | — | 1 | required (default false) | 03-perez | TEP 6 boundary 2010–2032 |
| `tep_phase` | enum | `irruption \| frenzy \| turning_point \| synergy \| maturity` | 0..1 | optional | 03-perez | within-paradigm phase |
| `tep_period` | enum | `installation \| deployment` | 0..1 | optional (derivable from `tep_phase`) | 03-perez | derived but stored for query convenience |
| `geels_level` | enum | `niche \| regime \| landscape` | 0..1 | optional | 03-geels / 08-mesa | MLP level; required for ABM read |
| `wallerstein_position_geographic` | enum | `core \| semi_periphery \| periphery \| contested` | 0..1 | optional | 05-cdwa / 09-atlas §3.1.2 | atlas splits into geo + functional |
| `wallerstein_position_functional` | enum (same) | — | 0..1 | optional | 09-atlas §3.1.2 | for British India / USSR VPK / TSMC |
| `wallerstein_position_trajectory` | list[(year, position)] | — | 0..* | optional | 05-cdwa | Wallerstein positions are time-varying |
| `kondratiev_phase` | enum | `K_A \| K_B` | 0..1 | optional | 05-cdwa | K-wave A/B phase |
| `kondratiev_wave` | enum | `K1 \| K2 \| K3 \| K4 \| K5 \| K6` | 0..1 | optional | 05-cdwa | which Kondratiev wave (K6 [EXTRAP]) |
| `secular_cycle_phase` | enum | `integrative \| disintegrative` | 0..1 | optional | 03-turchin | Turchin SDT phase |
| `collapse_mode` | enum | `gradual \| catastrophic \| reorganization` | 0..1 | optional | 03-tainter | populated only if `pressure_response = collapse` |
| `artifact_type_in_2026` | enum | `live \| energetic_zombie \| intelligent_ghost \| ennervated_necromancy \| historical` | 0..1 | optional | 09-atlas §3.2.6 | atlas adds `historical` for `t_active_end < 2026` |
| `t_emerge` | int (year) | — | 0..1 | optional | 09-atlas §3.5.20 | first proof-of-concept year (may be ≪ `t_active_start`) |
| `t_active_start` | int (year) | — | 1 | required | 09-atlas | active operation begins |
| `t_active_end` | Optional[int] | — | 0..1 | optional (null = ongoing) | 09-atlas §3.5.19 | 40+ DM and 15+ MM stubs are ongoing |
| `dormancy_period_years` | int (derived = `t_active_start − t_emerge` when both set) | — | 0..1 | derived | 09-atlas §3.5.20 | mRNA case: 33-year gap |
| `class_card` | bool | — | 1 | required (default true) | 09-atlas §3.4 | distinguishes class card from instance card |
| `notable_instances` | list[InstanceRef] | — | 0..* | optional (only on `class_card=true`) | RESEARCH_AUDIT §6.1 / 09-atlas | named instances under a class |
| `inputs` | list[Throughput] | — | 1..* | required | 01-bryant + 09-atlas | typed input flows |
| `outputs` | list[Throughput] | — | 1..* | required | 01-bryant + 09-atlas | typed output flows |
| `target` | str | — | 0..1 | optional | 09-atlas | optimization telos string ("no single telos" allowed for BRICS-style) |
| `couplings` | list[Coupling] | — | 1..* | required for `lifecycle_status ≥ proposed` | 01-bryant + 09-atlas | intra-era edges |
| `cross_era_couplings` | list[CrossEraCoupling] | — | 0..* | required for `parent_machine ∈ {DM, LM}`: ≥1 for DM, ≥3 for LM | 01-cross-era-coupling-typology / RESEARCH_AUDIT §2 / 09-atlas §3.6 | atlas confirms ≥1 per DM card empirically; LM ≥3 from MVP_PLAN §5.2 |
| `successor_of` | list[str] (machine ids) | — | 0..* | optional | 01-machine-substitution-lineage | DAG predecessor pointers |
| `preceded_by` | list[str] (machine ids) | — | 0..* | optional | 01-machine-substitution-lineage | DAG successor pointers (branching support) |
| `identity_lineage_id` | str (UUID) | — | 0..1 | required if `successor_of` non-empty | 01-machine-substitution-lineage | cluster id shared across the chain |
| `succession_type` | enum | `substitution \| adaptation \| hostile_takeover \| branching \| merger \| vestigial \| crypto_continuation \| de_alignment_reconfig` | 0..1 | required if `successor_of` non-empty | 01-machine-substitution-lineage | `evolution` deliberately dropped (within-card by definition) |
| `succession_date_range` | tuple[int, int] | — | 0..1 | required if `successor_of` non-empty | 01-machine-substitution-lineage | typology-break spans 5–20 years |
| `typology_break_pattern` | list[enum] | `substrate_replacement \| substrate_addition \| input_set_replacement \| output_category_replacement \| coupling_typology_shift \| operational_grammar_collapse` | 0..* | required if `successor_of` non-empty | 01-machine-substitution-lineage | multi-valued; ≥2 patterns recommended (open question) |
| `state_variables` | list[StateVariable] | — | 1..* | required | 00 / 01-bryant | typed scalar/enum state |
| `phase_snapshots` | list[MachineSnapshot] | — | 0..* | optional but typical 2–4 | RESEARCH_AUDIT §3.1 / MVP_PLAN §5.6 | per-phase trajectory points |
| `tool_set_generations` | list[ToolSetGeneration] | — | 0..* | optional | 09-atlas §3.3.10 | within-card tool-set evolution (Fed 1913 → Fed QE) |
| `organizational_history` | list[OrganizationalForm] | — | 0..* | optional | 09-atlas §3.5.21 | legal-form mutations (OpenAI nonprofit → LP → PBC) |
| `jurisdiction_splits` | list[JurisdictionSplit] | — | 0..* | optional | 09-atlas §3.5.22 | same algorithm / different regulator (TikTok/Douyin) |
| `delanda_territorialization` | float ∈ [0.0, 1.0] | — | 0..1 | optional but recommended | 01-delanda | T axis; high-T + low-C = zombie |
| `delanda_coding` | float ∈ [0.0, 1.0] | — | 0..1 | optional but recommended | 01-delanda | C axis; coding collapse → lineage break |
| `black_box_depth` | int ∈ [0, ∞) | — | 0..1 | optional | 01-latour | 0 = transparent; high = deeply black-boxed; decreases on crisis |
| `purification_index` | float ∈ [0.0, 1.0] | — | 0..1 | optional (per polity / `substrate ∋ social`) | 01-latour | MM-regime-level; MM→DM trigger combinator |
| `purification_error` | bool | — | 0..1 | optional | 01-latour | flag on machines claiming unmediated nature-access |
| `opp_strength` | float ∈ [0.0, 1.0] (derived) | — | 0..1 | derived | 01-latour | inverse-count of viable alternative routes |
| `dynamics_model` | enum | `scm \| sd \| abm \| hybrid` | 0..1 | optional | 02-pearl / 02-meadows / 02-framework-native-generators | which model class the machine's dynamics fit (cross-brief tension §4-T8) |
| `place_id` | str (machine id) | — | 0..1 | optional | 01-bryant | Place containing this Machine |
| `contained_machine_ids` | list[str] | — | 0..* | optional (only on `is_place=True`) | 01-bryant | inverse of `place_id` |
| `confidence` | float ∈ [0.0, 1.0] | — | 0..1 | optional (Machine-level is derived) | 07-tetlock | aggregated from snapshots/couplings |
| `canon_flag` | enum | `[CANON] \| [EXTRAP] \| [CANON-framing; EXTRAP-threshold]` | 1 | required | 00 / 02-framework-native-generators | per-card overall; per-field flags also exist on state variables |
| `sources` | list[SourceCitation] | — | 1..* | required | 00 | card-level provenance |
| `wave_source` | str | — | 1 | required | 08-mesa | every write tagged by originating wave/brief |

### §2.2 Place-extra fields (only when `is_place=True`)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `flows_in` | list[str] (machine ids) | — | 1..* | required | 01-massey | Massey identity-by-touch; Place identity = sum of incoming flows |
| `flows_out` | list[str] (machine ids) | — | 1..* | required | 01-massey | Massey; outgoing flows |
| `local_time_rate` | float ∈ [0.1, 10.0] | — | 1 | required | 01-massey | local time relative to global; resolves Bryant temporal-heterogeneity hook |
| `stories_so_far` | list[StoryEntry] | — | 0..* | optional | 01-massey | per-step narrative output |
| `place_subtype` | enum | `generic \| global_city \| polity \| region` | 1 | required (default generic) | 05-sassen | GlobalCity uses Sassen sub-block |
| `scaling_state` | ScalingState | — | 0..1 | required when `place_subtype = global_city` | 04-west / 04-hidalgo | West/Hidalgo composite block; see §2.5 |
| `gawc_tier` | enum | `Alpha++ \| Alpha+ \| Alpha \| Beta \| Gamma \| Sufficiency` | 0..1 | optional | 05-sassen | GaWC global-city tier |
| `command_function_density` | float | — | 0..1 | optional | 05-sassen | Sassen field |
| `headquarters_count` | int | — | 0..1 | optional | 05-sassen | |
| `business_services_share` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 05-sassen | |
| `financial_services_share` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 05-sassen | |
| `network_centrality` | float | — | 0..1 | optional | 05-sassen | inter-city node centrality |
| `labour_polarization_index` | float | — | 0..1 | optional | 05-sassen | |
| `aps_export_orientation` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 05-sassen | advanced producer services exports |
| `expulsion_index_city` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 05-sassen | four-component composite (Sassen) |

### §2.3 Path-extra fields (only when `is_path=True`)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `source_id` | str (machine id) | — | 1 | required | 01-bryant | hyperedge source |
| `target_id` | str (machine id) | — | 1 | required | 01-bryant | hyperedge target |
| `path_type` | enum | `corporeal \| technological \| semiotic \| energetic` | 1 | required | 01-bryant | medium-typology (Bryant p. 143/149) |
| `path_mediation_kind` | enum | `transport \| transform` | 0..1 | optional | 01-latour | renamed from Latour's `coupling_kind` to avoid collision with cross-era CouplingKind; intermediary vs. mediator |
| `relation_type` | enum | `symbiotic \| parasitic \| competitive \| neutral` | 0..1 | optional | 01-bryant | Bryant's relational typology |
| `bidirectional` | bool | — | 1 | required (default false) | 01-bryant | |
| `flow_aggregation_level` | enum | `city \| metro \| sub_national \| national \| trans_national` | 0..1 | optional | 05-sassen | resolves Sassen-vs-Turchin city-vs-state context |
| `programmer_machine_id` | str (machine id) | — | 0..1 | required if `path_type = technological` for `substrate_provision` ⇒ null; for `parasitic_extraction` ⇒ non-null | 06-castells | Castells Flow restriction |

### §2.4 Coupling (intra-era; embedded list on Machine)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `id` | str | — | 1 | required | 01-bryant | |
| `target_id` | str (machine id) | — | 1 | required | 01-bryant | |
| `kind` | enum (CouplingKindIntra) | see §3 | 1 | required | 01-bryant / 09-atlas | functional kind ("owns", "instruments", "supplies", ...) |
| `path_id` | str (path machine id) | — | 0..1 | optional | 01-bryant | reference to a `is_path=True` Machine carrying the medium |
| `strength` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 01-cross-era-coupling-typology | intensity |
| `severity_scalar` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 09-atlas §3.3.9 / §4-R1 | for `black_hole_dependency` and single-node existential dependencies |
| `temporal_window` | tuple[int, int] | — | 0..1 | optional | 01-cross-era-coupling-typology | when the coupling is active |
| `confidence` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 07-tetlock | |
| `canon_flag` | enum | `[CANON] \| [EXTRAP]` | 1 | required | 00 | |
| `causal_kind` | enum | `structural \| behavioral \| associational` | 0..1 | optional | 02-pearl / 02-framework-native-generators / §4-T5 | resolves Pearl-vs-generators tension |
| `wave_source` | str | — | 1 | required | 08-mesa | provenance |

### §2.5 CrossEraCoupling (embedded list on Machine)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `id` | str | — | 1 | required | 01-cross-era-coupling-typology | |
| `target_id` | str (machine id; different `parent_machine`) | — | 1 | required | 01-cross-era-coupling-typology | discrimination rule: target's `parent_machine` ≠ source's |
| `kind` | enum (CrossEraCouplingKind) | `zombie_dependency \| adapted_inheritance \| hostile_inheritance \| parasitic_extraction \| substrate_provision \| sublimation_coupling \| black_hole_dependency \| withholds_from \| tool_set_evolution_of` | 1 | required | 01-cross-era-coupling-typology + 09-atlas §3.3 + §4-R1 | 6 from Wave 1 + 3 from Wave 9 atlas |
| `path_type` | enum | `corporeal \| technological \| semiotic \| energetic` | 1 | required | 01-bryant / 01-cross-era-coupling-typology | mandatory, orthogonal to `kind` |
| `temporal_window` | tuple[int, int] | — | 1 | required | 01-cross-era-coupling-typology | year-from / year-to active range |
| `strength` | float ∈ [0.0, 1.0] | — | 1 | required | 01-cross-era-coupling-typology | intensity |
| `severity_scalar` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 09-atlas §3.3.9 / §4-R1 | for non-`black_hole_dependency` cases where severity is gradient |
| `confidence` | float ∈ [0.0, 1.0] | — | 1 | required (< 0.5 ⟹ canon_flag = [EXTRAP]) | 01-cross-era-coupling-typology / 07-tetlock | |
| `observable_signal` | str | — | 0..1 | optional | 01-cross-era-coupling-typology | qualitative discriminator description |
| `canon_flag` | enum | `[CANON] \| [EXTRAP]` | 1 | required | 00 | |
| `causal_kind` | enum | `structural \| behavioral \| associational` | 0..1 | optional | §4-T5 | |
| `programmer_machine_id` | str (machine id) | — | 0..1 | required when `path_type = technological` per Castells rule | 06-castells / 01-cross-era-coupling-typology | substrate_provision ⇒ null; parasitic_extraction ⇒ non-null |
| `wave_source` | str | — | 1 | required | 08-mesa | |

### §2.6 MachineSnapshot (embedded list on Machine)

A snapshot is the per-phase typed state slice. Multi-view embeddings derive from each snapshot.

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `id` | str | — | 1 | required | RESEARCH_AUDIT §3 | |
| `era` | enum | `MM \| DM \| LM` | 1 | required | 00 | |
| `phase` | enum | `dawn \| day \| dusk \| gramsci_gap \| periphery_irruption` | 1 | required | 00 / 09-atlas | |
| `year_range` | tuple[int, int] | — | 1 | required | RESEARCH_AUDIT §3 | start ± uncertainty allowed via separate `year_uncertainty` |
| `year_uncertainty` | int (years; ±) | — | 0..1 | optional | 00 | Wave 0 phase boundaries ±25, ±50, ±75, ±150 |
| `state_variables` | list[StateVariable] | — | 1..* | required | 00 / 01-bryant | per-snapshot state values |
| `throughputs` | list[Throughput] | — | 0..* | optional | 04-smil | quantified flows at this snapshot |
| `coupling_strengths` | dict[coupling_id, float ∈ [0.0, 1.0]] | — | 0..* | optional | RESEARCH_AUDIT §3.1 | per-coupling strength at this snapshot |
| `regime` | enum | `clear \| complicated \| complex \| chaotic` | 1 | required | 00 | per-snapshot, not global |
| `gravitational_type` | enum (derived) | `bright \| dim \| dark \| rogue \| satellite \| black_hole` | 1 | required | 01-bryant | per-snapshot recompute |
| `pace_layer_mismatch_stress` | bool | — | 0..1 | optional | 07-brander | Brander Stage-4 stress flag |
| `regime_fragility_counter` | int ∈ [0, ∞) | — | 0..1 | optional | 07-brander | Brander signpost |
| `archetype_distribution` | dict[archetype, float] (∑ = 1.0; ∆³ simplex) | — | 0..1 | optional | 07-dator | Dator archetypes |
| `signposts` | list[Signpost] | — | 0..* | optional | 07-brander | must persist ≥25 yr |
| `steeped_catalog` | dict[steeped_axis, list[str]] | — | 0..1 | optional | 07-brander | STEEPED — Society/Tech/Economy/Environment/Politics/Education/Demographics |
| `ranked_forces` | list[ForceRanking] | — | 0..1 | optional | 07-brander | Stage 2 |
| `cia_matrix` | dict | — | 0..1 | optional | 07-brander | cross-impact analysis |
| `quadrant_scenarios` | list[Scenario] | — | 0..1 | optional | 07-brander | Stage 3 |
| `developed_scenarios` | list[Scenario] | — | 0..1 | optional | 07-brander | Stage 4 |
| `robust_strategies` | list[Strategy] | — | 0..1 | optional | 07-brander | Stage 7 |
| `brier_update` | CalibrationRecord | — | 0..1 | optional | 07-tetlock | Brier-component bookkeeping for predictions whose horizon is now resolved |
| `class_agency_delta` | dict[class_relation, float ∈ [-1.0, 1.0]] | — | 0..1 | optional (required for MM machines with `class_relations` modeled) | 00 / 09-atlas §3.1.5 | atlas requires trajectory not scalar — per-snapshot makes it trajectory naturally |
| `canon_flag` | enum | `[CANON] \| [EXTRAP]` | 1 | required | 00 | |
| `confidence` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 07-tetlock | |
| `sources` | list[SourceCitation] | — | 1..* | required | 00 | |
| `wave_source` | str | — | 1 | required | 08-mesa | |

### §2.7 Throughput (embedded list on Machine.inputs, Machine.outputs, Path)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `name` | str | — | 1 | required | 01-bryant | |
| `flow_type` | enum | `energy \| matter \| information \| semiotic \| capital` | 1 | required | 01-bryant / 04-smil | 5-value Wave 4 closed enum |
| `delanda_flow` | enum | `material \| biotic \| linguistic` | 0..1 | optional | 01-delanda | DeLanda three-flows annotation |
| `commodity` | enum (closed) | see §3 (~30 values from Smil) | 0..1 | optional (required for `flow_type ∈ {energy, matter}`) | 04-smil | Smil commodity vocabulary |
| `quantity` | float | — | 0..1 | optional | 04-smil | |
| `unit` | str | — | 0..1 | optional (required if `quantity` set) | 04-smil | |
| `year` | int | — | 0..1 | optional | 04-smil | year of the measurement |
| `eroi` | float | — | 0..1 | optional (only on `flow_type = energy` outputs) | 04-smil | EROI for energy-producing machines |
| `energy_rate_density` | float (erg/s/g; Chaisson Φm) | — | 0..1 | optional | 04-smil | |
| `is_flow` | bool | — | 1 | required (default false) | 06-castells | Castells Flow sub-class of Throughput when path_type=technological |
| `programmer_machine_id` | str | — | 0..1 | required when `is_flow=true` per Castells | 06-castells | |
| `confidence` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 07-tetlock | |
| `canon_flag` | enum | `[CANON] \| [EXTRAP]` | 1 | required | 00 | |
| `sources` | list[SourceCitation] | — | 1..* | required | 00 | |

### §2.8 StateVariable (embedded list on Machine, Snapshot, Place)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `name` | str (from closed registry — see §3.13) | — | 1 | required | 08-mesa | CANONICAL_STATE_VARIABLE_NAMES closed registry |
| `value` | float or enum (depends on variable) | — | 1 | required | 00 | |
| `unit` | str | — | 0..1 | optional | 00 | |
| `normalization_range` | tuple[float, float] | — | 0..1 | optional (recommended for `state_emb` use) | RESEARCH_AUDIT §4 | for vector-embedding normalization |
| `time_window` | int (years; for sustained-over predicates) | — | 0..1 | optional | 00 | Wave 0 firing predicates use 25-yr / 50-yr windows |
| `confidence` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 07-tetlock | |
| `canon_flag` | enum | `[CANON] \| [EXTRAP] \| [CANON-framing; EXTRAP-threshold]` | 1 | required | 00 | hybrid forms are real |
| `sources` | list[SourceCitation] | — | 1..* | required | 00 | per-attribute citation |
| `wave_source` | str | — | 1 | required | 08-mesa | |
| `pearl_rung` | enum | `observational \| interventional \| counterfactual` | 0..1 | optional | 02-pearl | promotion gating |

### §2.9 ScalingState (embedded sub-object on Place-Machine)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `beta_infrastructure` | float (~5/6) | — | 0..1 | optional | 04-west | sub-linear scaling exponent for infrastructure |
| `beta_socioeconomic` | float (~7/6) | — | 0..1 | optional | 04-west | super-linear for socioeconomic |
| `beta_innovation` | float (~1.27) | — | 0..1 | optional | 04-west | super-linear for innovation outputs |
| `beta_individual` | float (~1.0) | — | 0..1 | optional | 04-west | linear |
| `delta` | float (~1/6) | — | 0..1 | optional | 04-west | growth exponent |
| `y0_reference_city` | str | — | 0..1 | optional | 04-west | reference for Y₀ normalization |
| `scaling_era` | enum | `MM \| DM \| LM` | 1 | required | 04-west | |
| `eci` | float (σ-normalized) | — | 0..1 | optional | 04-hidalgo | economic complexity index |
| `product_basket` | list[str] (SITC-4) | — | 0..* | optional | 04-hidalgo | |
| `capability_bundle` | list[str] (Leamer cluster labels) | — | 0..* | optional | 04-hidalgo | |
| `product_diversity` | int | — | 0..1 | optional | 04-hidalgo | |
| `density_frontier` | float | — | 0..1 | optional | 04-hidalgo | |
| `pre_1962_proxy` | enum | `braudel_hub \| maddison_gdp \| smil_energy \| tech_diffusion \| trade_diversity` | 0..1 | optional | 04-hidalgo | for pre-1962 ECI proxies |
| `canon_flag` | enum | `[CANON] \| [EXTRAP]` | 1 | required | 00 | |

### §2.10 TranslationEvent (top-level process node — Latour)

Not in the structural graph; sits in a parallel process-log table.

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `id` | str (namespaced, e.g. `translation:pasteur-anthrax-1880`) | — | 1 | required | 01-latour | |
| `source_id` | str (machine id) | — | 1 | required | 01-latour | actant establishing the OPP |
| `target_ids` | list[str] | — | 1..* | required | 01-latour | actants being enrolled |
| `program` | str | — | 1 | required | 01-latour | OPP-problem definition |
| `mediator_ids` | list[str] | — | 0..* | optional | 01-latour | interessement-device Path ids |
| `current_moment` | enum | `problematization \| interessement \| enrolment \| mobilization \| stabilized \| betrayed` | 1 | required | 01-latour | Callon state machine |
| `opp_strength` | float ∈ [0.0, 1.0] | — | 0..1 | derived | 01-latour | inverse-count alternative routes |
| `path_result_id` | str (path machine id) | — | 0..1 | optional (null until `stabilized`) | 01-latour | the Path created on stabilization |
| `rival_translation_ids` | list[str] | — | 0..* | optional | 01-latour | competing translations |
| `confidence` | float ∈ [0.0, 1.0] | — | 0..1 | optional | 07-tetlock | |
| `canon_flag` | enum | `[CANON] \| [EXTRAP]` | 1 | required | 00 | |
| `wave_source` | str | — | 1 | required | 08-mesa | |

### §2.11 InstanceRef (embedded list on class-card Machine)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `instance_id` | str (machine id) | — | 1 | required | RESEARCH_AUDIT §6.1 | reference to a card representing this instance, OR null if the instance is summarized inline |
| `name` | str | — | 1 | required | 09-atlas | display name |
| `t_active_start` | int (year) | — | 1 | required | 09-atlas | |
| `t_active_end` | Optional[int] | — | 0..1 | optional | 09-atlas | |
| `wallerstein_position_geographic` | enum (same as Machine) | — | 0..1 | optional | 09-atlas §3.1.2 | for instances that differ from class position |
| `wallerstein_position_functional` | enum (same) | — | 0..1 | optional | 09-atlas §3.1.2 | |
| `motor` | enum (same as Machine) | — | 0..1 | optional | 09-atlas | instances may have different motor than class |
| `artifact_type_in_2026` | enum (same as Machine) | — | 0..1 | optional | 09-atlas | |
| `notes` | str | — | 0..1 | optional | 09-atlas | |

### §2.12 SourceCitation

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `author` | str | — | 1 | required | 00 | |
| `work` | str | — | 1 | required | 00 | book / paper / brief name |
| `year` | int | — | 0..1 | optional | 00 | |
| `wiki_path` | str | — | 0..1 | optional | 00 | matiswiki path |
| `notes_path` | str | — | 0..1 | optional | 00 | local notes path |
| `confidence_class` | enum | `High \| Medium-High \| Medium \| Low` | 0..1 | optional | 00 | Wave 0 calibration-anchor scale |

### §2.13 CalibrationAnchor (top-level event node — Wave 0)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `id` | str | — | 1 | required | 00 | |
| `name` | str | — | 1 | required | 00 | e.g. "Magna Carta 1215", "Don Quixote 1605" |
| `year` | int | — | 1 | required | 00 | |
| `year_uncertainty` | int | — | 0..1 | optional | 00 | |
| `confidence_class` | enum | `High \| Medium-High \| Medium` | 1 | required | 00 | |
| `anchored_machine_ids` | list[str] | — | 1..* | required | 00 | machines this anchor signals on |
| `machine_signal` | str | — | 1 | required | 00 | what kind of signal (phase-turn-on, class-relation pivot, etc.) |
| `sources` | list[SourceCitation] | — | 1..* | required | 00 | |

### §2.14 CalibrationRecord (embedded on Snapshot — Tetlock)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `prediction_id` | str | — | 1 | required | 07-tetlock | |
| `forecast_value` | float | — | 1 | required | 07-tetlock | |
| `realized_value` | float | — | 0..1 | optional | 07-tetlock | null until horizon resolves |
| `brier_score` | float | — | 0..1 | optional | 07-tetlock | |
| `reliability` | float (REL) | — | 0..1 | optional | 07-tetlock | |
| `resolution` | float (RES) | — | 0..1 | optional | 07-tetlock | |
| `uncertainty` | float (UNC) | — | 0..1 | optional | 07-tetlock | |
| `regime_tag` | enum (same as Machine.regime) | — | 0..1 | optional | 07-tetlock | calibration must be suppressed in complex/chaotic |
| `overconfidence_flag` | bool | — | 0..1 | optional | 07-tetlock | |
| `forecast_style` | enum | `fox \| hedgehog` | 0..1 | optional | 07-tetlock | per-area cognitive style |

### §2.15 ToolSetGeneration (embedded list on Machine — Wave 9 §3.3.10)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `generation_id` | str | — | 1 | required | 09-atlas §3.3.10 | |
| `year_range` | tuple[int, int] | — | 1 | required | 09-atlas | |
| `tools` | list[str] | — | 1..* | required | 09-atlas | e.g. ["rate-setting", "open-market-ops"] (Fed 1913) vs. ["LSAP", "QE", "forward-guidance"] (Fed post-2008) |
| `era` | enum | `MM \| DM \| LM` | 1 | required | 09-atlas | |
| `notes` | str | — | 0..1 | optional | 09-atlas | |

### §2.16 OrganizationalForm (embedded list on Machine — Wave 9 §3.5.21)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `form_id` | str | — | 1 | required | 09-atlas §3.5.21 | |
| `legal_form` | str | — | 1 | required | 09-atlas | "nonprofit", "capped-profit LP", "PBC", "joint-stock", "B-corp", ... open vocabulary |
| `year_start` | int | — | 1 | required | 09-atlas | |
| `year_end` | Optional[int] | — | 0..1 | optional | 09-atlas | |
| `nesting` | str | — | 0..1 | optional | 09-atlas | "subsidiary-of-nonprofit-26pct" (OpenAI 2025 case) |
| `notes` | str | — | 0..1 | optional | 09-atlas | |

### §2.17 JurisdictionSplit (embedded list on Machine — Wave 9 §3.5.22)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `split_id` | str | — | 1 | required | 09-atlas §3.5.22 | |
| `jurisdiction_name` | str | — | 1 | required | 09-atlas | "Douyin (PRC)", "TikTok (rest of world)" |
| `wallerstein_position_geographic` | enum | (same as Machine) | 0..1 | optional | 09-atlas | per-jurisdiction position |
| `regulator_ids` | list[str] (machine ids) | — | 0..* | optional | 09-atlas | which Machines regulate this split |
| `year_start` | int | — | 1 | required | 09-atlas | |
| `year_end` | Optional[int] | — | 0..1 | optional | 09-atlas | |
| `notes` | str | — | 0..1 | optional | 09-atlas | |

### §2.18 LandscapePressure (embedded list on Machine — Wave 3/8)

| field | type | enum values | cardinality | required? | source brief(s) | rationale |
|---|---|---|---|---|---|---|
| `name` | str | — | 1 | required | 03-geels / 08-mesa | e.g. "climate", "geopolitical realignment", "AI capability surge" |
| `target_regimes` | list[str] | — | 1..* | required | 03-geels | which machines this pressure targets |
| `intensity` | float ∈ [0.0, 1.0] | — | 1 | required | 08-mesa | normalized for ABM read |
| `pace_layer` | enum (same as Machine.pace_layer) | — | 0..1 | optional | 03-braudel / 07-brander | pace_layer at which the pressure operates |
| `polity_scope` | enum | `local \| regional \| national \| trans_national \| planetary` | 0..1 | optional | 03-geels / 05-sassen | |
| `wave_source` | str | — | 1 | required | 08-mesa | |

### §2.19 EditOp (action vocabulary; not a stored entity)

| EditOp | who can emit | constraint | source brief(s) |
|---|---|---|---|
| `add_machine` | analyst, sonnet, supervisor | Bryant Machine validation; new id; no duplicate slug | 01-bryant |
| `delete_machine` | analyst, supervisor | must reroute or delete dependent paths first | 01-bryant |
| `add_path` | analyst, sonnet, supervisor (success of stabilized translation) | requires `source_id`, `target_id`; no-action-at-distance | 01-bryant / 01-latour |
| `delete_path` | analyst, supervisor | warn if dependent machines orphaned | 01-bryant |
| `change_throughput` | analyst, supervisor | typed update | 01-bryant |
| `split_machine` | analyst, supervisor | typology-break partition rule | 01-bryant / 01-machine-substitution-lineage |
| `merge_machines` | analyst, supervisor | no-common-children rule | 01-bryant |
| `reroute_path` | analyst, supervisor | required for `betray_translation` | 01-bryant / 01-latour |
| `update_state_variable` | analyst, sonnet, ABM, supervisor | name must be in `CANONICAL_STATE_VARIABLE_NAMES`; `wave_source` required; ABM-origin is ONLY EditOp ABM can emit | 01-bryant / 08-mesa |
| `do` | analyst, supervisor only | Pearl interventional; promotes pearl_rung | 02-pearl |
| `time_unroll` | supervisor | turn synchronic feedback into forward edges | 02-pearl |
| `deconstruct_path` | analyst, supervisor | named composition of `delete_path` + `update_state_variable` for intentional political severing | 01-bryant (Bryant pp. 220+) |
| `begin_translation` | analyst, sonnet | creates TranslationEvent process node | 01-latour |
| `advance_translation` | analyst, sonnet | state-machine transition | 01-latour |
| `complete_translation` | analyst, sonnet | calls `add_path` on result | 01-latour |
| `betray_translation` | analyst, sonnet | calls `reroute_path` to rival winner | 01-latour |

Every EditOp records `pearl_rung ∈ {observational, interventional, counterfactual}`; ABM emissions are always `observational` (Wave 8).

---

## §3 — Vocabularies / enums (canonical registry)

Every closed enum used anywhere in §2 is enumerated here with provenance and per-value rationale.

### §3.1 `Era` (= `parent_machine`)
- `MM` — Modernity Machine; ~1200–2150 (Wave 0)
- `DM` — Divergence Machine; ~1650–2400 (Wave 0)
- `LM` — Liveness Machine; ~2000–2300 (Wave 0, [EXTRAP] for LM endpoints)

### §3.2 `Phase` (= `world_machine_phase`, `phase_in_parent`, `Snapshot.phase`)
- `dawn` — construction (Wave 0)
- `day` — operation (Wave 0)
- `dusk` — decline (Wave 0)
- `gramsci_gap` — interregnum between Dusk and next Dawn; Wave 0 Q10 — admitted as a phase value but flagged unresolved
- `periphery_irruption` — Wave 9 §3.2.7: tep installation 15–25 yrs behind core, under colonial pressure (Meiji/Qing/Tanzimat tep3)

### §3.3 `Regime` (Cynefin)
- `clear` — known knowns (Wave 0 / 01-bryant)
- `complicated` — known unknowns (MM default)
- `complex` — unknown unknowns (DM default)
- `chaotic` — unknowable / SOC; LM default ("chaotic-leaning")

### §3.4 `Motor` (Wave 0 + Wave 9 §3.1.3)
- `pull` — telos / coordinating goal (MM)
- `push` — independent small-scale forces, source unspecified (Wave 0 Q8: do NOT wire causal edges *from* push sources) (DM)
- `emergence` — self-organized criticality / network-effect emergence (LM candidate)
- `flywheel` — pull + push + emergence simultaneously; Wave 9 atlas finding (Amazon/Google/Meta)
- `null` — LM machines MUST set `motor = null` (Wave 0 Q2)

### §3.5 `MotorSecondary` (Wave 9 §3.1.3)
Same enum as `Motor`. Used for disambiguating `flywheel` machines if the user wants to keep `Motor` 4-valued instead — see §4-R1 for the chosen path.

### §3.6 `HeavyOrLight` (Wave 9 §3.1.4)
- `heavy` — capital-intensive, asset-heavy
- `light` — capital-light, marginal-replication-cheap
- `heavy_light_asymmetric` — atlas finding: all two-sided platforms (Apple device/services, Amazon fulfillment/marketplace, etc.)

### §3.7 `MachineType` (Bryant)
- `corporeal` — physical embodiment (Bryant pp. 6, 26–28)
- `incorporeal` — iterable semiotic/cognitive entity dependent on corporeal media (Bryant p. 235)

### §3.8 `SubstrateType` (Bryant; multi-valued field)
- `inanimate`
- `animate`
- `cognitive`
- `social`
- `semiotic`

### §3.9 `PlasticityType` (Bryant)
- `rigid` — consolidated, fixed roles; high landscape pressure + rigid → lineage break (per 01-machine-substitution-lineage)
- `plastic` — capable of reorganizing around new inputs/outputs; same pressure → within-card snapshot

### §3.10 `GravitationalType` (Bryant Ch. 7 — DERIVED, never set directly)
- `bright` — high inbound gravitational weight; many satellites
- `dim` — low gravitational weight; few couplings
- `dark` — exists in network but invisible to most queries
- `rogue` — bright in its sub-assemblage but disconnected from main graph
- `satellite` — orbits a bright machine; derives identity from coupling
- `black_hole` — single-node existential dependency (atlas: ASML→TSMC)

### §3.11 `PaceLayer` (Brand via 03-braudel)
- `nature`
- `culture`
- `governance`
- `infrastructure`
- `commerce`
- `fashion`

(Wave 0 referenced `pace_layer` as required but did not define it; Wave 3 Braudel anchors the 6-value Brand list. The schema sources `pace_layer` from Braudel/Brand canon.)

### §3.12 `PathType` (Bryant)
- `corporeal` — roads, sea routes
- `technological` — radio, capital flows, software protocols
- `semiotic` — passports, legal categories, DSM, racial designations
- `energetic` — power grids, metabolic flows

### §3.13 `PathMediationKind` (Latour; renamed from Latour's "coupling_kind" to avoid collision)
- `transport` — intermediary; transports input unchanged
- `transform` — mediator; transforms what flows through (Latour: cannot be black-boxed)

### §3.14 `RelationType` (Bryant)
- `symbiotic`
- `parasitic`
- `competitive`
- `neutral`

### §3.15 `FlowType` (Throughput; Bryant + Smil)
- `energy`
- `matter`
- `information`
- `semiotic`
- `capital`

### §3.16 `DelandaFlow` (DeLanda three-flows annotation on Throughput)
- `material`
- `biotic`
- `linguistic`

### §3.17 `Commodity` (closed enum on Throughput; Smil ~30 values)

Energy carriers: `coal`, `oil`, `gas`, `electricity`, `biomass`, `nuclear`, `hydro`, `solar`, `wind`.

Material classes: `steel`, `cement`, `ammonia`, `plastic`, `aluminum`, `copper`, `timber`, `charcoal`.

Food / agriculture: `grain`, `wool`, `cloth`, `food_kcal`.

Capital / pre-modern: `silver`, `gold`, `spice`, `capital_florin`.

(Hidalgo's 775 SITC codes are a finer-grained alternative; a Hidalgo-to-Smil mapping table is open.)

### §3.18 `ActantType` (Latour)
- `human`
- `organization`
- `artifact`
- `infrastructure`
- `document`
- `place`
- `quasi_object` — boundary-crossing (simultaneously natural/social/discursive)

### §3.19 `CrossEraCouplingKind` (6 from Wave 1 + 3 from Wave 9 atlas — see §4-R1)
- `zombie_dependency` — newer needs older, older cannot reproduce conditions; Arrighi (CDWA) zombie hegemony pattern. Signal: target's `zombie_persistence_index > 0.60`.
- `adapted_inheritance` — older reterritorializes to serve new era's logic; same card, new snapshot. Signal: `delanda_coding` delta > 0.30 + `machine_lifespan` continuity.
- `hostile_inheritance` — older actively blocks/taxes/constrains newer using OPP position. Signal: `purification_index > 0.60` on the older.
- `parasitic_extraction` — newer extracts older's value flows without sustaining; Latour `betray_translation`. Signal: older's throughput declines while newer's grows in same niche.
- `substrate_provision` — older's outputs are foundational substrate; older does not modify; coupling invisible until breakdown (Bowker/Star). Signal: no substitute path; disruption halts the newer.
- `sublimation_coupling` — newer renders older's OPP irrelevant; passive obsolescence with no hostility/dependency. Signal: older's gravitational_type degrades to dim/dark without coupling signal from newer.
- `black_hole_dependency` (Wave 9 §3.3.9) — single-node existential dependency; failure collapses the dependent in 2–3 years (atlas: ASML→TSMC). Discriminator from `substrate_provision`: severity_scalar high + no viable substitute discoverable.
- `withholds_from` (Wave 9 §3.3.11) — directed denial via export controls / sanctions (atlas: ASML→SMIC). Neither `competes_with` nor `governed_by` fits.
- `tool_set_evolution_of` (Wave 9 §3.3.10) — same institutional identity, fundamentally different tool set (Fed 1913 vs. Fed QE). Alternative encoding via `ToolSetGeneration` sub-field on a single card; see §4-R2 reconciliation.

### §3.20 `SuccessionType` (8-value enum; 01-machine-substitution-lineage; `evolution` deliberately dropped)
- `substitution` — niche matures and displaces predecessor; predecessor enters Dusk independently
- `adaptation` — predecessor restructures under pressure; restructured form requires new card (≥1 substrate or coupling-typology shift)
- `hostile_takeover` — successor captures and restructures predecessor's infrastructure; predecessor dissolves into successor
- `branching` — one predecessor → ≥2 simultaneous successors; all share `identity_lineage_id`
- `merger` — two predecessors → one successor
- `vestigial` — predecessor persists as Dusk zombie while successor takes function; both coexist
- `crypto_continuation` — structurally continuous but denies the genealogical link (Hume/Smith inside MM university; open-source DM-platform functions denying corporate identity)
- `de_alignment_reconfig` — shock collapses predecessor before successor ready; interregnum then re-alignment

### §3.21 `TypologyBreakPattern` (multi-valued list field; 01-machine-substitution-lineage)
- `substrate_replacement`
- `substrate_addition`
- `input_set_replacement`
- `output_category_replacement`
- `coupling_typology_shift`
- `operational_grammar_collapse`

### §3.22 `TransitionPathway` (Geels MLP; extended with Wave 1 `substrate_jump`)
- `transformation` — incumbents adapt; regime survives (→ within-card snapshot)
- `reconfiguration` — symbiotic additions; architectural drift (→ within-card snapshot)
- `technological_substitution` — niche-replaces-regime (→ cross-card `succession_type: substitution`)
- `de_alignment_re_alignment` — predecessor collapses pre-successor-ready (→ cross-card `succession_type: de_alignment_reconfig` or `branching`)
- `substrate_jump` (NEW in 01-cross-era-coupling-typology) — primary operational substrate flips corporeal → incorporeal; triggers lineage break

### §3.23 `TepParadigm` (Perez)
- `pre_tep_commercial` ([CANON])
- `pre_tep_printing` ([CANON])
- `pre_tep_atlantic` ([CANON])
- `tep1_industrial` ([CANON])
- `tep2_steam_railways` ([CANON])
- `tep3_steel_electricity` ([CANON])
- `tep4_oil_auto` ([CANON])
- `tep5_ict` ([CANON])
- `tep6_ai_biotech` ([EXTRAP]; Perez canonically rejects)

### §3.24 `TepPhase` (Perez within-paradigm)
- `irruption`
- `frenzy`
- `turning_point`
- `synergy`
- `maturity`

### §3.25 `TepPeriod` (derived from `TepPhase`)
- `installation` = {`irruption`, `frenzy`, `turning_point`}
- `deployment` = {`synergy`, `maturity`}

### §3.26 `GeelsLevel`
- `niche`
- `regime`
- `landscape`

### §3.27 `SecularCyclePhase` (Turchin)
- `integrative`
- `disintegrative`

### §3.28 `CollapseMode` (Tainter)
- `gradual`
- `catastrophic`
- `reorganization` (WM extension; requires `heretic_density` threshold)

### §3.29 `KondratievWave` / `KondratievPhase` (CDWA)
- Wave: `K1 | K2 | K3 | K4 | K5 | K6` (K6 [EXTRAP])
- Phase: `K_A` (upswing) | `K_B` (downswing)

### §3.30 `WallersteinPosition` (CDWA; split per Wave 9 §3.1.2)
- `core`
- `semi_periphery`
- `periphery`
- `contested` (added per Wave 9 atlas: 11 contested stubs)

Two fields use this enum: `wallerstein_position_geographic` and `wallerstein_position_functional`.

### §3.31 `ArtifactTypeIn2026` (Wave 9 §3.2.6)
- `live`
- `energetic_zombie`
- `intelligent_ghost`
- `ennervated_necromancy`
- `historical` (added by atlas: EIC, Gosplan, Gold Standard, Meiji, Tanzimat with `t_active_end < 2026`)

(Wave 0 Q4 flags these may be MM-specific Dusk pathologies — schema accepts them but documents caveat.)

### §3.32 `LifecycleStatus`
- `stub`
- `proposed`
- `reviewed`
- `integrated`
- `retired`

### §3.33 `CanonFlag`
- `[CANON]`
- `[EXTRAP]`
- `[CANON-framing; EXTRAP-threshold]` — hybrid form attested by Wave 0 (`generative_ai_soc_proximity`, `machine_lifespan`, others)

### §3.34 `LatourCurrentMoment` (TranslationEvent state machine)
- `problematization`
- `interessement`
- `enrolment`
- `mobilization`
- `stabilized` (terminal)
- `betrayed` (terminal)

### §3.35 `PearlRung`
- `observational` — Rung 1 (LLM and ABM emissions default here)
- `interventional` — Rung 2 (`do`-calculus required to promote)
- `counterfactual` — Rung 3 (rarely used; requires explicit counterfactual machinery)

### §3.36 `DynamicsModel`
- `scm` — Pearl structural causal model
- `sd` — Meadows system dynamics (stocks/flows/feedback loops)
- `abm` — Mesa agent-based
- `hybrid`

### §3.37 `DatorArchetype` (Snapshot read-out)
- `continuation`
- `collapse`
- `disciplined`
- `transformation`

### §3.38 `RitcheyCCA` (consistency / compatibility flag)
- `—` (compatible)
- `K` (warning; soft penalty)
- `X` (incompatible; hard reject)
- `?` (unknown)

### §3.39 `IncompatibilityType`
- `formal`
- `empirical`
- `normative`

### §3.40 `TimeRegime` (Castells)
- `clock`
- `timeless`

### §3.41 `FlowAggregationLevel` (Sassen)
- `city`
- `metro`
- `sub_national`
- `national`
- `trans_national`

### §3.42 `GaWCTier` (Sassen Place sub-type field)
- `Alpha++`
- `Alpha+`
- `Alpha`
- `Beta`
- `Gamma`
- `Sufficiency`

### §3.43 `PlaceSubtype`
- `generic`
- `global_city`
- `polity`
- `region`

### §3.44 `EmergenceSubtype` (Wave 9 §3.2.8)
- `crowdsourced` (Wikipedia)
- `meritocratic_hierarchy` (Linux / Torvalds)

### §3.45 `InversionMechanism` (Wave 2 framework-native-generators)

5-value enum:
- `bug_to_feature`
- `feature_to_bug`
- `decode_as_code`
- `coding_overload_becomes_decode`
- `meta_inversion`

### §3.46 `LoopType` (Meadows)
- `reinforcing` (R)
- `balancing` (B)

### §3.47 `PolityScope`
- `local`
- `regional`
- `national`
- `trans_national`
- `planetary`

### §3.48 `CausalKind` (resolution of Pearl vs framework-native-generators tension; §4-T5)
- `structural` — Pearl SCM edge (causally identifies)
- `behavioral` — Meadows stock-flow edge (observational regularity)
- `associational` — generator-derived associational adjacency (no causal claim)

### §3.49 `CANONICAL_STATE_VARIABLE_NAMES` (closed registry; Wave 8 hard constraint)

The registry below is the ONLY allowed `StateVariable.name` value. Every entry has a wave_source.

| name | type | range / values | wave_source | rationale |
|---|---|---|---|---|
| `legibility_coverage` | float | [0.0, 1.0] | 00 | MM Day; standardized state measurement coverage |
| `cadastral_coverage` | float | [0.0, 1.0] | 00 | MM; land-registry coverage |
| `print_titles_per_capita` | float | open | 00 | MM; titles per 1000 people per year |
| `fiat_progress_credibility` | float | [0.0, 1.0] | 00 | MM; shared teleological narrative strength |
| `class_agency_delta` | dict[class_relation, float ∈ [-1.0, 1.0]] | trajectory (per-snapshot) | 00 / 09-atlas §3.1.5 | atlas requires trajectory, not scalar |
| `mm_byproduct_load` | enum | `low \| moderate \| high \| critical` | 00 | MM; composite of excess agency + info + scale |
| `narrative_coherence` | float | [0.0, 1.0] | 00 | MM; cross-class coordination via story |
| `excess_complexity_index` | int | open count | 00 | MM; distinct social actor types unnarratable in one frame |
| `pluralism_index` | float | bits (Shannon) unbounded | 00 | DM; identity/value formation diversity |
| `argument_of_progress_adoption` | float | [0.0, 1.0] | 00 | DM; discourse treating progress as non-stationary |
| `push_fragmentation_count` | int | open count | 00 | DM; independent innovation centers |
| `ontological_doubt_prevalence` | float | [0.0, 1.0] | 00 | DM; elite operating without premature commitment |
| `zombie_persistence_index` | float | [0.0, 1.0] | 00 / 05-cdwa | DM; institutional energy maintaining MM forms |
| `plasticity_demand` | float | unbounded | 00 | DM; identity-form change rate |
| `heretic_density` | float | [0.0, 1.0] | 00 | DM; high-status actors oriented toward Dawn (LM) |
| `capture_resistance_index` | float | [0.0, 1.0] | 00 | LM; resistance to extrinsic instrumentalization |
| `generative_ai_soc_proximity` | float | [0.0, 1.0] | 00 | LM; AI proximity to self-organized criticality |
| `new_nature_density` | float | normalized | 00 | LM; tech-mediated systems at near-natural-law durability |
| `liveness_temporal_coupling` | float | [0.0, 1.0] | 00 | LM; bidirectional time/memory coupling |
| `rewilding_fraction` | float | [0.0, 1.0] | 00 | LM; civilizational surface permitting liveness/death entanglement |
| `self_organized_criticality_proximity` | float | [0.0, 1.0] | 00 | LM; SOC proximity in tech stacks |
| `divergence_index` | float | [0.0, 1.0] | 00 firing predicate (M2) | Wave 0 mechanism predicate variable; defined-by-reference, awaiting formal definition (§5 open question) |
| `mutual_intelligibility` | float | [0.0, 1.0] | 00 firing predicate (DM→LM M1) | same; (§5 open question) |
| `legibility_overhead` | float | [0.0, 1.0] | 00 firing predicate (M1 signal) | same; (§5 open question) |
| `coordination_yield_index` | float | [0.0, 1.0] | 00 firing predicate (M1 signal) | same; (§5 open question) |
| `delanda_territorialization` | float | [0.0, 1.0] | 01-delanda | T-axis |
| `delanda_coding` | float | [0.0, 1.0] | 01-delanda | C-axis |
| `purification_index` | float | [0.0, 1.0] | 01-latour | MM-regime-level; combinator for MM→DM trigger |
| `black_box_depth` | int | [0, ∞) | 01-latour | depth of black-boxing on a machine |
| `opp_strength` | float | [0.0, 1.0] | 01-latour | derived OPP indispensability |
| `purification_error` | bool | — | 01-latour | flag on machines claiming unmediated nature-access |
| `real_virtuality_saturation` | float | [0.0, 1.0] | 06-castells | RVSI fire threshold 0.40 (DM-Day ~2015–18) |
| `identity_composition` | dict[(legitimating, resistance, project), float] (∆²) | — | 06-castells | Castells identity composition |
| `expulsion_index` | float | [0.0, 1.0] | 05-sassen | polity-level four-component composite |
| `command_function_density` | float | open | 05-sassen | Place-level |
| `headquarters_count` | int | open | 05-sassen | |
| `business_services_share` | float | [0.0, 1.0] | 05-sassen | |
| `financial_services_share` | float | [0.0, 1.0] | 05-sassen | |
| `network_centrality` | float | [0.0, 1.0] | 05-sassen | |
| `labour_polarization_index` | float | [0.0, 1.0] | 05-sassen | |
| `aps_export_orientation` | float | [0.0, 1.0] | 05-sassen | |
| `expulsion_index_city` | float | [0.0, 1.0] | 05-sassen | |
| `local_time_rate` | float | [0.1, 10.0] | 01-massey | Place-level temporal heterogeneity |
| `eci` | float | σ-normalized | 04-hidalgo | Place-level economic complexity |
| `product_diversity` | int | open | 04-hidalgo | Place-level |
| `density_frontier` | float | [0.0, 1.0] | 04-hidalgo | Place-level |
| `energy_rate_density` | float | erg/s/g | 04-smil | Chaisson Φm |
| `gravitational_weight` | float | [0.0, 1.0] | 01-bryant | participates in PageRank |
| `marginal_benefit_of_complexity` | float | open | 03-tainter | EROI / complexity ratio proxy |
| `psi` | float (= MMP × EMP × SFD) | open | 03-turchin | political-stress index, multiplicative |
| `triple_alignment_flag` | bool | — | 03-perez × 03-turchin × 00 | Perez TP + PSI peak + Fiat Progress collapse co-firing |
| `pace_layer_mismatch_stress` | bool | — | 07-brander | Brander Stage-4 signal |
| `regime_fragility_counter` | int | [0, ∞) | 07-brander | Brander signpost |

(Total: 50 closed-registry variable names. Wave 0 contributes 21 plus 4 referenced-but-undefined; Wave 1 adds 6 (DeLanda 2 + Latour 4); Wave 3 adds 2 (Tainter, Turchin) + 1 cross-wave; Wave 4 adds 4 (Hidalgo 3 + Smil 1); Wave 5 adds 9 (Sassen 8 + Wallerstein-derived 1 already in Wave 0 list); Wave 6 adds 2 (Castells); Wave 7 adds 2 (Brander); Massey adds 1; Bryant adds 1. Counts cross-attributed where appropriate.)

---

## §4 — Cross-brief tensions surfaced and reconciled

Each entry: **what the briefs disagreed on**, the **reconciliation chosen**, and the **rationale**. Tensions that bear directly on the 5 Step-4 reconciliations are flagged `R1–R5`; remaining tensions are `T*`.

### §4-T1 — Class-vs-instance discrimination is partly empirical (not pinned by any single brief)

**Disagreement.** `RESEARCH_AUDIT_BRIEF.md §6.1` declares classes-first but defers the "singularly load-bearing instance" call to the schema designer. Wave 9 atlas surfaces ≥6 specific instances where the call must be made now (Gold Standard, Broadcast Media, ICANN/IETF/W3C, Bell Labs/System, GM-template/firm, Stablecoins). Wave 6 (Castells) introduces a parallel pattern (NetworkProgrammer Machine class vs. specific programmer instances).

**Reconciliation.** The schema commits the *machinery* (`class_card: bool`, `notable_instances: list[InstanceRef]`, optional separate-card lineage via `successor_of` for class splits) and defers the *per-case* decisions to a worked-example agent. The split pattern is: when sub-bodies have distinct founding dates AND distinct scope/authority AND distinct optimization targets → separate cards + parent class card; when only optimization targets diverge → InstanceRef list; when only one of the three diverges → tag on a single card. ICANN/IETF/W3C → class card with 3 instance stubs (per §4-R5). Gold Standard → 3 cards (Classical / Interwar / Bretton Woods) linked by `successor_of` lineage (per Wave 9). OpenAI → single card with `organizational_history` sub-field (per §4-R4).

**Rationale.** Hard rules over-fit. The schema gives the analyst both knobs (separate cards via lineage; instances via InstanceRef) and a default pattern.

### §4-T2 — Lineage edge vs. CrossEraCoupling can both fire on the same successor

**Disagreement.** Wave 1 `machine-substitution-lineage` declares lineage and CrossEraCoupling are *different in kind* (identity vs. functional dependency) and must both be populated on era-spanning successors. Wave 1 `cross-era-coupling-typology` agrees but the field overlap risks accidental conflation by card authors.

**Reconciliation.** Both fields are populated on era-spanning successor cards. The schema enforces: if `successor_of` includes a card with different `parent_machine`, then `cross_era_couplings` MUST include at least one entry targeting that card (any kind). This makes the dual representation explicit. The semantic distinction is documented in §1.4.

### §4-T3 — Agents-as-entity vs. agents-as-derived-view

**Disagreement.** Wave 8 Mesa wants agents as runtime-derived views, not stored. Wave 1 Bryant's `actant_type` enum (with `human`, `organization`) and Wave 1 Latour (Actant ≡ Machine) treat actors as Machines. Wave 0's "Heretics" (Spinoza/Hume/Smith/etc.) are named individual agents anchoring transitions.

**Reconciliation.** Agents are NOT a top-level entity. Individual humans (named heretics) are encoded as `actant_type = human` Machines with `class_card = false`, attached to a class card via `notable_instances` when they anchor a class transition (e.g. Hume/Smith → DM-Dawn intellectual class). ABM agents (Wave 8) are runtime-derived views over the stored Machine/Place/Path fields. This satisfies both briefs: the typology is in the schema; agent semantics are in the runtime.

### §4-T4 — Causal acyclicity (Pearl) vs. synchronic feedback (Meadows)

**Disagreement.** Wave 2 Pearl mandates DAG; Wave 2 Meadows authors R/B loops as synchronic cycles. Wave 2 framework-native-generators is era-agnostic and operates associationally.

**Reconciliation.** Storage supports both views via the `dynamics_model` field on Machine and the `causal_kind` field on Coupling/CrossEraCoupling (§3.48). Time-unrolling (Pearl EditOp `time_unroll`) is the canonical procedure for turning Meadows feedback loops into forward-in-time DAG edges. The 25-yr step canonicalizes the unroll period (Wave 2 + Wave 8).

### §4-T5 — Edge type: `causal` vs. `behavioral` vs. `associational`

**Disagreement.** Wave 2 Pearl assumes edges are structural-causal. Wave 2 framework-native-generators says "all generators operate associationally" until promoted. Wave 2 Meadows behavioral archetypes are observational regularities, not causal claims.

**Reconciliation.** `Coupling.causal_kind` and `CrossEraCoupling.causal_kind` are optional fields with the 3-value enum `structural | behavioral | associational` (§3.48). LLM/sonnet-emitted couplings default to `associational`; supervisor promotion (via Pearl `do`-EditOp or explicit instrument) advances to `behavioral` then `structural`. Pearl-rung gating on EditOps (§1.8) enforces consistency.

### §4-T6 — `coupling_kind` is overloaded across Latour (transport/transform) and the cross-era enum

**Disagreement.** Wave 1 Latour uses `coupling_kind: {transport, transform}` on Path. Wave 1 cross-era-coupling-typology uses `CouplingKind` for the 6-value era-phase enum. Identical field names risk collision.

**Reconciliation.** **Rename Latour's field to `path_mediation_kind`** on Path (§2.3 / §3.13). The 6-value (now 9-value per §4-R1) cross-era enum keeps `kind` on `CrossEraCoupling`. Both fields can coexist on the same Path object via the CrossEraCoupling/Coupling embedded list pattern.

### §4-T7 — Confidence location: per-attribute vs. per-snapshot vs. per-coupling

**Disagreement.** Wave 7 Tetlock leaves confidence-layer location unresolved. Wave 1 cross-era-coupling-typology puts it on CrossEraCoupling. Wave 0 puts it on calibration anchors (3-value class). Wave 2 framework-native-generators puts a composite formula at the card level (`0.40h + 0.35ω + 0.25b`).

**Reconciliation.** Per §1.6: confidence sits on the smallest decidable artifact (StateVariable, Coupling, CrossEraCoupling, Snapshot, Throughput, TranslationEvent). Machine-level confidence is derived (weighted aggregate). The framework-native-generators composite formula becomes a derived `card_quality_score`, separate from per-field confidence and stored as a Snapshot field rather than overwriting field-level confidence values.

### §4-T8 — `dynamics_model` field — needed at Machine level?

**Disagreement.** Wave 2 Pearl/Meadows/framework-native-generators argue some machines are SCM-shaped, some SD-shaped, some require ABM side-car for `self_organized_criticality`-style LM phenomena (Wave 0 LM SOC). The schema needs a way to tell which dynamics model applies per machine.

**Reconciliation.** Optional `dynamics_model: {scm | sd | abm | hybrid}` field on Machine (§3.36). LM machines with `self_organized_criticality_proximity` set should typically be `abm` or `hybrid`. Default (when unset) is `scm` for MM, `scm` or `sd` for DM, `hybrid` or `abm` for LM. Per-snapshot override is allowed but rare.

### §4-T9 — Castells Layer-3 programmer vs. Sassen APS elite are the same stratum

**Disagreement.** Wave 6 Castells introduces a `NetworkProgrammer` Machine class and `programmer_machine_id` on Flow. Wave 5 Sassen's `GlobalCity` carries `business_services_share`, `financial_services_share`, `aps_export_orientation` describing the APS elite. These are the same socioeconomic stratum.

**Reconciliation.** The schema does NOT enforce one representation. A NetworkProgrammer is a Machine (often `actant_type=organization`); APS share is a Place-level aggregate on `is_place=True` Machines. Cross-referencing is via standard `couplings` (the NetworkProgrammer Machine `place_id`'s to a `global_city` Place). No schema-level deduplication; analyst documents the cross-reference per card.

### §4-T10 — DeLanda three-flows ontological priority is lost in flat graph

**Disagreement.** Wave 1 DeLanda's `material → biotic → linguistic` strata sequence implies a dependency direction (linguistic flows presuppose biotic, biotic presuppose material). The flat Bryant graph + `delanda_flow` annotation on Throughput does not encode the directional ontology.

**Reconciliation.** Acknowledged but not fixed. The schema stores `delanda_flow` as an annotation; the strata directionality is checked as a validation rule at simulator-run time (a linguistic-flow Throughput must originate from a Machine whose substrate set ⊇ {cognitive, semiotic}; biotic from `animate` ⊇). Not pinned in v0.1; flagged as open question §5.

### §4-T11 — Per-card `[CANON]` / `[EXTRAP]` flag vs. per-field

**Disagreement.** Wave 0 says the flag is per-attribute; Wave 9 atlas uses it at card level for tep6 stubs; framework-native-generators puts it per-field.

**Reconciliation.** Both levels. Machine has a `canon_flag` (default-aggregate over fields). Every StateVariable, Coupling, CrossEraCoupling, Throughput, Snapshot also carries `canon_flag`. The card-level flag is treated as a default for unset field-level flags but is overridden by any field-level flag actually present. The hybrid `[CANON-framing; EXTRAP-threshold]` form is admitted at both levels.

### §4-T12 — `class_agency_delta` as scalar vs. trajectory

**Disagreement.** Wave 0 lists `class_agency_delta` as `time_series<float[6]>`; Wave 9 atlas §3.1.5 finds scalar-only encoding fails for Manchester cotton mills (sign flips during machine lifetime).

**Reconciliation.** `class_agency_delta` lives on `MachineSnapshot.class_agency_delta` as `dict[class_relation, float ∈ [-1.0, 1.0]]`. Because Machines carry multiple snapshots, the per-snapshot encoding naturally produces a trajectory across the card. The Wave 0 field name is preserved; the value shape is per-snapshot.

### §4-T13 — `motor` enum: add `flywheel` value vs. add `motor_secondary` field

**Disagreement.** Wave 9 §3.1.3 lists both fixes without picking. Wave 0 has `motor ∈ {pull, push, null}` plus DM extension `emergence`.

**Reconciliation.** Both. `motor` enum extended to 5 values (§3.4): `pull | push | emergence | flywheel | null`. The `motor_secondary` field (§3.5) is also added but rarely used (only when an analyst wants to keep `motor` 4-valued for legacy compatibility). Default usage: pick the dominant motor; `flywheel` value preferred over `motor=push, motor_secondary=pull,emergence` triple-tagging.

### §4-T14 — `tep_paradigm` single-value vs. multi-value

**Disagreement.** Wave 9 §3.1.1 finds 10+ machines span paradigm boundaries (EIC, British Empire, Gosplan, Electronics Assembly, Bell Labs); single-value field fails. Wave 3 Perez treats paradigms as discrete.

**Reconciliation.** Two fields: `tep_paradigm_primary` and `tep_paradigm_secondary`. Plus `tep_paradigm_contested: bool`. Machines spanning a boundary set both; machines firmly in one set only primary.

### §4-T15 — `wallerstein_position` single-axis vs. geographic + functional

**Disagreement.** Wave 9 §3.1.2 finds British India / USSR VPK / TSMC fail single-axis encoding.

**Reconciliation.** Two fields: `wallerstein_position_geographic` and `wallerstein_position_functional`. Both optional but at least one required for MM/DM machines. Wave 9 atlas confirms 11 cards need both axes.

### §4-T16 — `t_active_end` Optional vs. required

**Disagreement.** Wave 9 §3.5.19 finds 40+ DM and 15+ MM stubs are ongoing.

**Reconciliation.** `t_active_end: Optional[int]`. Null = ongoing. `t_active_start` remains required.

### §4-T17 — `t_emerge` vs. `t_active_start` dormancy gap

**Disagreement.** Wave 9 §3.5.20: mRNA has 33-year gap between proof-of-concept (1987) and active deployment (2020).

**Reconciliation.** Both fields. `dormancy_period_years` is *derived* (`t_active_start - t_emerge`) when both are set; not stored. Hash-collision-free: a machine with `t_emerge = t_active_start` simply has zero dormancy.

### §4-T18 — `pace_layer` and `gravitational_type` not defined in Wave 0

**Disagreement.** Wave 0 references both as required, but does not define values. CLAUDE.md asserts they originate in Wave 0.

**Reconciliation.** `pace_layer` is sourced from Wave 3 Braudel (Brand's 6-value layer set). `gravitational_type` is sourced from Wave 1 Bryant Ch. 7 and is DERIVED via PageRank-style computation over `gravitational_weight`. Both are first-class fields on Machine per §2.1. The Wave 0 referenced-but-not-defined gap is reconciled by adopting the downstream brief's canonical values.

### §4-T19 — Derived `gravitational_type` vs. settable `gravitational_type`

**Disagreement.** Wave 1 Bryant insists derived, never set directly. Wave 9 atlas's stub format implies cards may carry inline values.

**Reconciliation.** Schema treats `gravitational_type` as derived; cards may include a *cached* value for query convenience but the value is overwritten on any structural edit (recomputed PageRank). Authors should not hand-edit `gravitational_type`; the EditOp set does not include `update_gravitational_type` deliberately.

### §4-T20 — Stress-kind vocabulary (Turchin) vs. transition-mechanism predicates (Wave 0)

**Disagreement.** Wave 3 Turchin enumerates 4 stress kinds (elite overproduction / mass immiseration / state fiscal distress / accumulated resentment); Wave 0 transition-mechanism firing predicates compose these from state variables.

**Reconciliation.** Both are kept. Stress kinds become named LandscapePressure (§2.18) values (a LandscapePressure with `name="elite_overproduction"` is the schema-level representation). Wave 0 firing predicates over state variables remain as analyzer-time computation; the schema doesn't store the predicates, just the values they read.

### §4-T21 — Per-Snapshot Brander STEEPED storage cost

**Disagreement.** Wave 7 Brander requires every snapshot carry STEEPED + ranked_forces + cia_matrix + scenarios + signposts + brier_update + robust_strategies. Storage cost is significant for 200–500 cards × 2–4 snapshots × this fanout.

**Reconciliation.** All Brander fields on Snapshot are `0..1` optional. Populated by the analyst/pipeline when authoring; absent for stub-validity cards. Snapshot can be queried with or without them.

### §4-T22 — Place identity-by-touch (Massey) vs. containment (Bryant)

**Disagreement.** Wave 1 Massey requires `flows_in`/`flows_out` as primary identity carriers on Place. Wave 1 Bryant treats Place via containment (`contained_machine_ids`).

**Reconciliation.** Both. Place-Machines require `flows_in`, `flows_out`, `local_time_rate` (Massey); they may additionally carry `contained_machine_ids` (Bryant containment). Containment is structural; identity is touch-based. Both views coexist; the discriminator is presence of `is_place=True`.

### §4-T23 — Tool-set evolution: coupling kind vs. sub-field

**Disagreement.** Wave 9 §3.3.10 explicitly defers: add `tool_set_evolution_of` to CrossEraCoupling.kind OR add `tool_set_generations` sub-field on a single card. Both representations are coherent.

**Reconciliation.** **Both**. The `tool_set_evolution_of` value is admitted to `CrossEraCouplingKind` for cases where the analyst chooses to represent the evolution as a within-card-but-multi-card lineage construct. The `tool_set_generations` sub-field (§2.15) is admitted for cases where the analyst keeps a single card and records the tool set evolution as embedded list. The Fed 1913 → Fed QE case is the canonical example where §4-R2 (Step 4 reconciliation 2) picks one. See §4-R2 (when written, in Step 4).

### §4-T24 — Goering's adaptation of the discrimination test for "evolution"

**Disagreement.** Earlier ad-hoc lists included `evolution` as a `succession_type`; Wave 1 `machine-substitution-lineage` explicitly DROPS it. Some Wave 9 stubs may still reference it.

**Reconciliation.** Drop. `evolution` is within-card-by-definition; cross-card emergence requires a discrete event labeled as `substitution`, `adaptation`, etc. Schema enum is the 8-value set in §3.20.

### §4-T25 — Confidence threshold for `[EXTRAP]`

**Disagreement.** Wave 1 cross-era-coupling-typology pins `confidence < 0.5 ⇒ canon_flag = [EXTRAP]`. Wave 0 uses `[CANON]/[EXTRAP]` qualitatively. Wave 9 atlas applies `[EXTRAP]` to specific values (tep6 stubs).

**Reconciliation.** The 0.5 threshold is a *normalization rule for cross-era couplings only*. Elsewhere `canon_flag` is independent of confidence (the relationship is asymmetric: low confidence implies extrap, but `[CANON]` claims may still have low confidence due to measurement noise). Schema enforces: for CrossEraCoupling, `confidence < 0.5 ⇒ canon_flag = [EXTRAP]`. For all other entities, no auto-promotion; analyst sets both.

### §4-T26 — Pre-modern indicator vocabulary (Hidalgo, West)

**Disagreement.** Wave 4 Hidalgo enumerates 5 pre-1962 ECI proxies; Wave 4 West uses an ad-hoc set for pre-modern scaling. Vocabulary needs harmonization.

**Reconciliation.** The Hidalgo 5-value `pre_1962_proxy` enum (§2.9) is canonical. West's pre-modern indicators use the same enum (extended only if a specific scaling-coverage gap requires new values). Open question if extension needed.

### §4-T27 — Calibration suppression in complex/chaotic regimes

**Disagreement.** Wave 7 Tetlock mandates calibration suppression in `complex` and `chaotic` regimes. Wave 0 mandates LM machines have `regime ∈ {chaotic, chaotic-leaning}`, which would suppress all LM calibration.

**Reconciliation.** Schema stores `CalibrationRecord.regime_tag`; the suppression rule is applied at scoring time, not write time. LM calibration records are written but not scored (or scored with a separate `LM-narrative-calibration` rubric). Flagged in §5.

### §4-T28 — `path_type` orthogonal to `coupling_kind` enforced

**Disagreement.** No real disagreement; flagged for visibility. Wave 1 cross-era-coupling-typology explicitly requires both fields are mandatory and orthogonal.

**Reconciliation.** Schema enforces: `CrossEraCoupling.path_type` is required (§2.5). `Coupling.path_id` optionally references a Path Machine carrying its own `path_type`. Schema validation runs: every CrossEraCoupling has a `path_type` set; every Coupling that points to a Path has the Path's `path_type` accessible.

### §4-T29 — `regime` on Machine vs. on Snapshot

**Disagreement.** Wave 0 makes `regime` a required Machine field. Wave 7 Brander requires regime per-Machine (not global) AND per-Snapshot (because regime drifts within a card across phases).

**Reconciliation.** Both. Machine carries a "primary regime" field (current/default). Snapshot carries its own `regime`. If they differ on a snapshot, the snapshot wins for queries at that (era, phase) tuple.

### §4-T30 — Sub-machine composition (Meadows requires; Bryant flat ontology resists)

**Disagreement.** Wave 2 Meadows requires Industrial/Service/Agricultural Capital to remain three sub-Machines AND Population to decompose into 4 cohort sub-Machines. Wave 2 framework-native-generators requires `internal_actors` / `sub_processes` addressable inside a Day Machine.

**Reconciliation.** The schema uses **containment** for sub-Machine relations (§2.1 `place_id` / `contained_machine_ids`). A "composite" Machine is a Place-Machine (with `is_place=True`) containing the sub-Machines. The flat ontology is preserved; the composition is structural via containment. No new "Composite" entity type needed.

---

(Sections §5 — 5 reconciliations — and §6 — open questions — to follow in Step 4.)
