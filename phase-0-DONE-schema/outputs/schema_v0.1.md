# Machine Card Schema v0.1 — Reference

Canonical schema reference for Prime Radiant Machine Cards. Pure structure: entities, fields, enums, validation rules. No decision traces; for those see `schema_v0.1_draft.md`.

**Version**: v0.1 (post-patches from oq-6-2, oq-6-3, oq-6-5, oq-6-11, oq-6-14)
**Date**: 2026-05-24
**Implementation**: markdown spec; downstream agent translates to Pydantic v2 (or OWL+JSON-LD).

---

## 1. Conventions

- Cardinalities use OWL notation: `1` exactly one, `0..1` optional, `0..*` list-optional, `1..*` list-non-empty.
- `[CANON]` / `[EXTRAP]` / hybrid `[CANON-X; EXTRAP-Y]` flags are per-attribute.
- IDs follow `<entity_type>:<kebab-slug>-<era-or-year>` (e.g. `machine:joint-stock-company-mercantile-1602`).
- `gravitational_type` is DERIVED via PageRank over `gravitational_weight`; never set by editor.
- LM Machines: `motor` MUST be `null` (Wave 0 Q2 invariant).
- Closed enums reject non-listed values at write time.

---

## 2. Entity index

| Entity | Realization | Brief |
|---|---|---|
| Machine | top-level node | base class; carries `is_place`/`is_path` discriminators |
| MachineSnapshot | embedded list on Machine | per-phase typed state slice |
| Throughput | embedded list on Machine.inputs/outputs and Path | typed flow unit |
| StateVariable | embedded list on Machine and Snapshot | typed scalar with provenance |
| Coupling | embedded list on Machine | intra-era edge |
| CrossEraCoupling | embedded list on Machine | era-spanning edge (different `parent_machine`) |
| TranslationEvent | top-level process node | Latour Callon-stage process |
| InstanceRef | embedded list on class-card Machine | named instance |
| SourceCitation | embedded on any field carrier | per-attribute provenance |
| CalibrationAnchor | top-level event node | dated historical event |
| CalibrationRecord | embedded on Snapshot | Brier-component bookkeeping |
| ScalingState | embedded sub-object on Place-Machine | West/Hidalgo block |
| ToolSetGeneration | embedded list on Machine | within-card tool-set evolution |
| OrganizationalForm | embedded list on Machine | legal-form mutation history |
| JurisdictionSplit | embedded list on Machine | same-machine-different-regulator |
| LandscapePressure | embedded list on Machine | external pressure description |
| PowerGeometryPosition | embedded sub-object on Place-Machine | Massey power-geometry |
| StoryEntry | embedded list on Place-Machine | per-step narrative (v0.1: list[str]) |

Notably NOT entities: Agents (derived runtime views per Wave 8 Mesa); Place and Path are Machine subclasses, not top-level types.

---

## 3. Machine — base class

### 3.1 Required identity / metadata

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `id` | str | — | 1 | yes | `machine:<slug>-<era-or-year>` |
| `name` | str | — | 1 | yes | human-readable class name |
| `description` | str | — | 1 | yes | source for `semantic_emb` |
| `lifecycle_status` | enum | LifecycleStatus | 1 | yes | stub-validity gradient |
| `class_card` | bool | — | 1 | yes | default true |
| `wave_source` | str | — | 1 | yes | originating brief/wave |
| `canon_flag` | enum | CanonFlag | 1 | yes | per-card aggregate |
| `sources` | list[SourceCitation] | — | 1..* | yes | card-level provenance |
| `confidence` | float [0,1] | — | 0..1 | derived | weighted aggregate over fields |

### 3.2 Discriminators

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `is_place` | bool | — | 1 | yes (default false) | enables Place-extra fields (§7) |
| `is_path` | bool | — | 1 | yes (default false) | enables Path-extra fields (§8); mutually exclusive with `is_place` |

### 3.3 Bryant primitives

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `machine_type` | enum | MachineType | 1 | yes | corporeal vs incorporeal |
| `substrate` | list[enum] | SubstrateType | 1..* | yes | multi-valued |
| `plasticity` | enum | PlasticityType | 1 | yes | rigid vs plastic |
| `has_interiority` | bool | — | 1 | yes | "for-itself" monitoring |
| `actant_type` | enum | ActantType | 1 | yes | Latour 7-value |
| `mode_set` | list[enum] | ModeCode | 0..* | optional | AIME modes the machine instantiates |
| `temporal_rate` | float [0.001, 1e5] | — | 0..1 | optional | significant ops/year |
| `gravitational_weight` | float [0,1] | — | 0..1 | optional | participates in PageRank |
| `gravitational_type` | enum | GravitationalType | 1 | derived | PageRank-derived; never set directly |

### 3.4 Era / phase / pace

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `parent_machine` | enum | Era | 1 | yes | MM \| DM \| LM |
| `phase_in_parent` | enum | Phase | 1 | yes | dawn \| day \| dusk \| gramsci_gap \| periphery_irruption |
| `world_machine_phase` | enum | WorldMachinePhase | 1 | yes | aligned to `phase_in_parent` |
| `pace_layer` | enum | PaceLayer | 1 | yes | Brand 6-value |
| `regime` | enum | Regime | 1 | yes | Cynefin 4-value |
| `machine_lifespan` | int [100, 100_000] | — | 1 | yes | years; non-stationary by era |
| `motor` | enum | Motor | 0..1 | required for MM (pull) and DM (push/flywheel); LM MUST be null | `null` for LM (Wave 0 Q2) |
| `motor_secondary` | enum | Motor | 0..1 | optional | disambiguates flywheel |
| `heavy_or_light` | enum | HeavyOrLight | 0..1 | optional | platforms often `heavy_light_asymmetric` |

### 3.5 Stress / pressure / pathway

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `landscape_pressure` | list[LandscapePressure] | — | 0..* | optional | external pressure descriptions |
| `pressure_response` | enum | PressureResponse | 0..1 | optional | Geels pathway selection |
| `transition_pathway` | enum | TransitionPathway | 0..1 | optional | Geels 4+`substrate_jump` |
| `geels_level` | enum | GeelsLevel | 0..1 | optional | niche/regime/landscape |

### 3.6 Cyclical dynamics / structural position

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `tep_paradigm_primary` | enum | TepParadigm | 0..1 | required for MM/DM | last 4 are [EXTRAP] |
| `tep_paradigm_secondary` | enum | TepParadigm | 0..1 | optional | for paradigm-spanning machines |
| `tep_paradigm_contested` | bool | — | 1 | yes (default false) | TEP6 boundary |
| `tep_phase` | enum | TepPhase | 0..1 | optional | within-paradigm |
| `tep_period` | enum | TepPeriod | 0..1 | optional | derived from `tep_phase` |
| `kondratiev_wave` | enum | KondratievWave | 0..1 | optional | K1..K6 |
| `kondratiev_phase` | enum | KondratievPhase | 0..1 | optional | K_A or K_B |
| `secular_cycle_phase` | enum | SecularCyclePhase | 0..1 | optional | Turchin |
| `collapse_mode` | enum | CollapseMode | 0..1 | optional | when `pressure_response=collapse` |
| `wallerstein_position_geographic` | enum | WallersteinPosition | 0..1 | optional | core/semi/periphery/contested |
| `wallerstein_position_functional` | enum | WallersteinPosition | 0..1 | optional | distinct from geographic when needed |
| `wallerstein_position_trajectory` | list[(year, enum)] | — | 0..* | optional | time-varying |
| `dm_current` | enum | DMFourCurrent | 0..1 | optional | DM-Day post-modernity current |
| `artifact_type_in_2026` | enum | ArtifactTypeIn2026 | 0..1 | optional | live/zombie/ghost/necromancy/historical |

### 3.7 Temporal

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `t_emerge` | int (year) | — | 0..1 | optional | proof-of-concept year |
| `t_active_start` | int (year) | — | 1 | yes | active operation begins |
| `t_active_end` | int (year) or null | — | 0..1 | optional | null = ongoing |
| `dormancy_period_years` | int | — | 0..1 | derived | `t_active_start - t_emerge` |

### 3.8 Inputs / outputs / couplings

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `inputs` | list[Throughput] | — | 1..* | yes | typed input flows |
| `outputs` | list[Throughput] | — | 1..* | yes | typed output flows |
| `target` | str | — | 0..1 | optional | optimization telos string |
| `couplings` | list[Coupling] | — | 1..* | required for `lifecycle_status ≥ proposed` | intra-era edges |
| `cross_era_couplings` | list[CrossEraCoupling] | — | 0..* | required: DM ≥1, LM ≥3 | era-spanning edges |

### 3.9 Lineage

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `successor_of` | list[str] | — | 0..* | optional | predecessor card ids; list supports merger |
| `preceded_by` | list[str] | — | 0..* | optional | successor card ids; list supports branching |
| `identity_lineage_id` | str (UUID) | — | 0..1 | required if `successor_of` non-empty | cluster id across chain |
| `succession_type` | enum | SuccessionType | 0..1 | required if `successor_of` non-empty | 9 values; `evolution` deliberately absent |
| `succession_date_range` | tuple[int, int] | — | 0..1 | required if `successor_of` non-empty | typology break spans 5–20 yr |
| `typology_break_pattern` | list[enum] | TypologyBreakPattern | 0..* | required if `successor_of` non-empty | ≥1; canonically ≥2 |
| `lineage_substrate` | enum | LineageSubstrate | 0..1 | required if `successor_of` non-empty | institutional / technical_memory / hybrid (per Stiegler) |
| `class_parent_id` | str | — | 0..1 | required if `class_card=false` AND instance of a class | back-reference to class card |

### 3.10 Snapshots / state

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `state_variables` | list[StateVariable] | — | 1..* | yes | typed scalar/enum state |
| `phase_snapshots` | list[MachineSnapshot] | — | 0..* | typically 2–4 | per-phase trajectory |
| `tool_set_generations` | list[ToolSetGeneration] | — | 0..* | optional | within-card tool evolution |
| `organizational_history` | list[OrganizationalForm] | — | 0..* | optional | legal-form mutations |
| `jurisdiction_splits` | list[JurisdictionSplit] | — | 0..* | optional | same-machine-different-regulator |

### 3.11 Per-Machine Latour / DeLanda / pressure indices

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `delanda_territorialization` | float [0,1] | — | 0..1 | recommended | T axis |
| `delanda_coding` | float [0,1] | — | 0..1 | recommended | C axis; coding collapse → lineage break |
| `black_box_depth` | int [0, ∞) | — | 0..1 | optional | 0 = transparent |
| `purification_index` | float [0,1] | — | 0..1 | optional (polities) | MM→DM trigger combinator |
| `double_click_error` | bool | — | 0..1 | optional | replaces `purification_error`; flags any "transparent transfer" claim across modes |
| `opp_strength` | float [0,1] | — | 0..1 | derived | inverse-count alternative routes |
| `proletarianization_risk` | float [0,1] | — | 0..1 | optional (LM-relevant) | Stiegler; high = re-internalization loop failing |

### 3.12 Containment / dynamics

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `place_id` | str | — | 0..1 | optional | Place containing this Machine |
| `contained_machine_ids` | list[str] | — | 0..* | optional (Place only) | inverse of `place_id` |
| `dynamics_model` | enum | DynamicsModel | 0..1 | optional | scm/sd/abm/hybrid |

### 3.13 Notable instances (on class cards)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `notable_instances` | list[InstanceRef] | — | 0..* | optional (only `class_card=true`) | named instances |

### 3.14 Multi-view embeddings (computed; not authored)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `semantic_emb` | list[float, 768] | — | 0..1 | computed Phase 2 | gemma3 over `description` |
| `state_emb` | list[float, ~50] | — | 0..1 | computed Phase 2 | deterministic from state vars + phase one-hot |
| `graph_emb` | list[float, ~64] | — | 0..1 | computed Phase 2 | node2vec over coupling graph |
| `schema_version` | str | — | 1 | yes (default "v0.1") | for migration |

---

## 4. MachineSnapshot

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `id` | str | — | 1 | yes | |
| `era` | enum | Era | 1 | yes | |
| `phase` | enum | Phase | 1 | yes | |
| `year_range` | tuple[int, int] | — | 1 | yes | start-end (inclusive start) |
| `year_uncertainty` | int (±yr) | — | 0..1 | optional | Wave 0 ±25/±50/±75/±150 |
| `regime` | enum | Regime | 1 | yes | per-snapshot (may differ from Machine) |
| `gravitational_type` | enum | GravitationalType | 1 | derived | per-snapshot recompute |
| `state_variables` | list[StateVariable] | — | 1..* | yes | snapshot values |
| `throughputs` | list[Throughput] | — | 0..* | optional | quantified flows |
| `coupling_strengths` | dict[coupling_id, float [0,1]] | — | 0..* | optional | per-snapshot strengths |
| `class_agency_delta` | dict[class_relation, float [-1,1]] | — | 0..1 | optional (MM with class_relations) | trajectory via snapshots |
| `archetype_distribution` | dict[DatorArchetype, float] (Δ³) | — | 0..1 | optional | sums to 1.0 |
| `pace_layer_mismatch_stress` | bool | — | 0..1 | optional | Brander signal |
| `regime_fragility_counter` | int [0, ∞) | — | 0..1 | optional | Brander |
| `steeped_catalog` | dict[steeped_axis, list[str]] | — | 0..1 | optional | Brander Stage 1 |
| `ranked_forces` | list[ForceRanking] | — | 0..1 | optional | Brander Stage 2 |
| `cia_matrix` | dict | — | 0..1 | optional | Brander Stage 3 |
| `quadrant_scenarios` | list[Scenario] | — | 0..1 | optional | |
| `developed_scenarios` | list[Scenario] | — | 0..1 | optional | |
| `signposts` | list[Signpost] | — | 0..* | optional | persist ≥25 yr |
| `brier_update` | CalibrationRecord | — | 0..1 | optional | when horizon resolves |
| `robust_strategies` | list[Strategy] | — | 0..1 | optional | Brander Stage 7 |
| `canon_flag` | enum | CanonFlag | 1 | yes | |
| `confidence` | float [0,1] | — | 0..1 | optional | |
| `sources` | list[SourceCitation] | — | 1..* | yes | |
| `wave_source` | str | — | 1 | yes | |

---

## 5. Throughput

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `name` | str | — | 1 | yes | |
| `flow_type` | enum | FlowType | 1 | yes | 5-value Smil-extended |
| `delanda_flow` | enum | DelandaFlow | 0..1 | optional | material/biotic/linguistic |
| `commodity` | enum | Commodity | 0..1 | required for `flow_type ∈ {energy, matter}` | ~30-value Smil enum |
| `quantity` | float | — | 0..1 | optional | |
| `unit` | str | — | 0..1 | required if `quantity` set | |
| `year` | int | — | 0..1 | optional | year of measurement |
| `eroi` | float | — | 0..1 | only on `flow_type=energy` outputs | |
| `energy_rate_density` | float (erg/s/g) | — | 0..1 | optional | Chaisson Φm |
| `is_flow` | bool | — | 1 | yes (default false) | Castells Flow sub-class |
| `programmer_machine_id` | str | — | 0..1 | required when `is_flow=true` | Castells |
| `volume` | float | — | 0..1 | optional (Castells Flow) | |
| `latency` | float (s or units) | — | 0..1 | optional (Castells Flow) | |
| `directionality` | enum | Directionality | 0..1 | optional (Castells Flow) | unidirectional/bidirectional |
| `origin_node` | str (machine id) | — | 0..1 | optional (Castells Flow) | |
| `destination_node` | str (machine id) | — | 0..1 | optional (Castells Flow) | |
| `control_actor` | str (machine id) | — | 0..1 | optional (Castells Flow) | |
| `temporal_signature` | str | — | 0..1 | optional (Castells Flow) | "real-time", "batch", etc. |
| `materiality` | enum | Materiality | 0..1 | optional (Castells Flow) | corporeal/digital/hybrid |
| `is_blocked` | bool | — | 0..1 | optional (Castells Flow) | |
| `confidence` | float [0,1] | — | 0..1 | optional | |
| `canon_flag` | enum | CanonFlag | 1 | yes | |
| `sources` | list[SourceCitation] | — | 1..* | yes | |

---

## 6. StateVariable

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `name` | str | CANONICAL_STATE_VARIABLE_NAMES | 1 | yes | closed registry §10 |
| `value` | float \| int \| enum | — | 1 | yes | per variable type |
| `unit` | str | — | 0..1 | optional | |
| `normalization_range` | tuple[float, float] | — | 0..1 | recommended | for `state_emb` |
| `time_window` | int (years) | — | 0..1 | optional | sustained-over predicate window |
| `pearl_rung` | enum | PearlRung | 0..1 | optional | rung-promotion gate |
| `canon_flag` | enum | CanonFlag | 1 | yes | hybrid forms allowed |
| `confidence` | float [0,1] | — | 0..1 | optional | |
| `sources` | list[SourceCitation] | — | 1..* | yes | per-attribute citation |
| `wave_source` | str | — | 1 | yes | |

---

## 7. Place-extra fields (when `is_place=true`)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `flows_in` | list[str] (machine ids) | — | 1..* | yes | Massey identity-by-touch |
| `flows_out` | list[str] (machine ids) | — | 1..* | yes | |
| `local_time_rate` | float [0.1, 10.0] | — | 1 | yes | local-vs-global time rate |
| `stories_so_far` | list[str] | — | 0..* | optional | per-step narrative entries |
| `place_subtype` | enum | PlaceSubtype | 1 | yes (default generic) | generic/global_city/polity/region |
| `lat` | float (WGS-84) | — | 0..1 | optional | |
| `lon` | float (WGS-84) | — | 0..1 | optional | |
| `spatial_extent` | enum | SpatialExtent | 0..1 | optional | city/city_state/region/empire/continent |
| `scaling_state` | ScalingState | — | 0..1 | required when `place_subtype=global_city` | West/Hidalgo block |
| `power_geometry_position` | PowerGeometryPosition | — | 0..1 | optional | Massey 3-score block |
| `gawc_tier` | enum | GaWCTier | 0..1 | optional | Alpha++ to Sufficiency |
| `command_function_density` | float | — | 0..1 | optional (Sassen) | |
| `headquarters_count` | int | — | 0..1 | optional (Sassen) | |
| `business_services_share` | float [0,1] | — | 0..1 | optional (Sassen) | |
| `financial_services_share` | float [0,1] | — | 0..1 | optional (Sassen) | |
| `network_centrality` | float [0,1] | — | 0..1 | optional (Sassen) | |
| `labour_polarization_index` | float [0,1] | — | 0..1 | optional (Sassen) | |
| `aps_export_orientation` | float [0,1] | — | 0..1 | optional (Sassen) | |
| `expulsion_index_city` | float [0,1] | — | 0..1 | optional (Sassen) | |

---

## 8. Path-extra fields (when `is_path=true`)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `source_id` | str (machine id) | — | 1 | yes | hyperedge source |
| `target_id` | str (machine id) | — | 1 | yes | hyperedge target |
| `path_type` | enum | PathType | 1 | yes | corporeal/technological/semiotic/energetic |
| `path_mediation_kind` | enum | PathMediationKind | 0..1 | optional | transport/transform (Latour) |
| `relation_type` | enum | RelationType | 0..1 | optional | Bryant 4-value |
| `bidirectional` | bool | — | 1 | yes (default false) | |
| `flow_aggregation_level` | enum | FlowAggregationLevel | 0..1 | optional | Sassen 5-value |
| `programmer_machine_id` | str | — | 0..1 | required if `path_type=technological` per Castells rule | substrate_provision ⇒ null; parasitic_extraction ⇒ non-null |

---

## 9. Coupling, CrossEraCoupling, and related embedded entities

### 9.1 Coupling (intra-era)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `id` | str | — | 1 | yes | |
| `target_id` | str | — | 1 | yes | same `parent_machine` as source |
| `kind` | enum | CouplingKindIntra | 1 | yes | functional kind |
| `path_id` | str | — | 0..1 | optional | reference to a `is_path=true` Machine |
| `strength` | float [0,1] | — | 0..1 | optional | |
| `severity_scalar` | float [0,1] | — | 0..1 | optional | for high-severity single-node cases |
| `temporal_window` | tuple[int, int \| null] | — | 0..1 | optional | active range; null second element = ongoing as of authoring (patched A.3 surface S2) |
| `confidence` | float [0,1] | — | 0..1 | optional | |
| `canon_flag` | enum | CanonFlag | 1 | yes | |
| `causal_kind` | enum | CausalKind | 0..1 | optional | structural/behavioral/associational |
| `wave_source` | str | — | 1 | yes | |

### 9.2 CrossEraCoupling

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `id` | str | — | 1 | yes | |
| `target_id` | str | — | 1 | yes | DIFFERENT `parent_machine` from source |
| `kind` | enum | CrossEraCouplingKind | 1 | yes | 10-value enum (§11.19) |
| `path_type` | enum | PathType | 1 | yes | orthogonal to `kind` |
| `temporal_window` | tuple[int, int \| null] | — | 1 | yes | year-from / year-to (null end = ongoing as of authoring; patched A.3 surface S2) |
| `strength` | float [0,1] | — | 1 | yes | |
| `severity_scalar` | float [0,1] | — | 0..1 | optional | for non-`black_hole_dependency` gradient |
| `confidence` | float [0,1] | — | 1 | yes | < 0.5 ⟹ `canon_flag = [EXTRAP]` |
| `observable_signal` | str | — | 0..1 | optional | qualitative discriminator |
| `programmer_machine_id` | str | — | 0..1 | required when `path_type=technological` per Castells rule | null for `substrate_provision`; non-null for `parasitic_extraction` |
| `canon_flag` | enum | CanonFlag | 1 | yes | |
| `causal_kind` | enum | CausalKind | 0..1 | optional | |
| `wave_source` | str | — | 1 | yes | |

### 9.3 InstanceRef

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `instance_id` | str (machine id) | — | 0..1 | optional | null if summarized inline |
| `name` | str | — | 1 | yes | |
| `t_active_start` | int (year) | — | 1 | yes | |
| `t_active_end` | int or null | — | 0..1 | optional | |
| `wallerstein_position_geographic` | enum | WallersteinPosition | 0..1 | optional | overrides class if set |
| `wallerstein_position_functional` | enum | WallersteinPosition | 0..1 | optional | |
| `motor` | enum | Motor | 0..1 | optional | overrides class if set |
| `artifact_type_in_2026` | enum | ArtifactTypeIn2026 | 0..1 | optional | |
| `promotion_candidate` | bool | — | 0..1 | optional | flagged for own-card promotion |
| `notes` | str | — | 0..1 | optional | |

### 9.4 SourceCitation

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `author` | str | — | 1 | yes | |
| `work` | str | — | 1 | yes | |
| `year` | int | — | 0..1 | optional | |
| `wiki_path` | str | — | 0..1 | optional | matiswiki path |
| `notes_path` | str | — | 0..1 | optional | local notes path |
| `notes` | str | — | 0..1 | optional | inline annotation (per-citation caveat / quality note); patched A.3 surface S3 |
| `confidence_class` | enum | ConfidenceClass | 0..1 | optional | Wave 0 ordinal |
| `confidence` | float [0,1] | — | 0..1 | optional | finer-grained |

### 9.5 CalibrationAnchor (top-level)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `id` | str | — | 1 | yes | |
| `name` | str | — | 1 | yes | e.g. "Magna Carta 1215" |
| `year` | int | — | 1 | yes | |
| `year_uncertainty` | int | — | 0..1 | optional | |
| `confidence_class` | enum | ConfidenceClass | 1 | yes | |
| `anchored_machine_ids` | list[str] | — | 1..* | yes | |
| `machine_signal` | str | — | 1 | yes | signal kind |
| `sources` | list[SourceCitation] | — | 1..* | yes | |

### 9.6 CalibrationRecord (embedded on Snapshot)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `prediction_id` | str | — | 1 | yes | |
| `forecast_value` | float | — | 1 | yes | |
| `realized_value` | float | — | 0..1 | optional | null until horizon resolves |
| `brier_score` | float | — | 0..1 | optional | |
| `reliability` | float (REL) | — | 0..1 | optional | |
| `resolution` | float (RES) | — | 0..1 | optional | |
| `uncertainty` | float (UNC) | — | 0..1 | optional | |
| `regime_tag` | enum | Regime | 0..1 | optional | calibration suppressed in complex/chaotic |
| `overconfidence_flag` | bool | — | 0..1 | optional | |
| `forecast_style` | enum | ForecastStyle | 0..1 | optional | fox/hedgehog |

### 9.7 ScalingState (embedded sub-object on Place)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `beta_infrastructure` | float (~5/6) | — | 0..1 | optional | West sub-linear |
| `beta_socioeconomic` | float (~7/6) | — | 0..1 | optional | West super-linear |
| `beta_innovation` | float (~1.27) | — | 0..1 | optional | West |
| `beta_individual` | float (~1.0) | — | 0..1 | optional | West linear |
| `delta` | float (~1/6) | — | 0..1 | optional | West growth |
| `y0_reference_city` | str | — | 0..1 | optional | |
| `scaling_era` | enum | Era | 1 | yes | |
| `eci` | float (σ-normalized) | — | 0..1 | optional | Hidalgo |
| `product_basket` | list[str] (SITC-4) | — | 0..* | optional | |
| `capability_bundle` | list[str] | — | 0..* | optional | Leamer cluster labels |
| `product_diversity` | int | — | 0..1 | optional | |
| `density_frontier` | float | — | 0..1 | optional | |
| `pre_1962_proxy` | enum | Pre1962Proxy | 0..1 | optional | for pre-Hidalgo dating |
| `pre_1962_proxy_extension` | str | — | 0..1 | optional | escape hatch for non-listed proxies |
| `canon_flag` | enum | CanonFlag | 1 | yes | |

### 9.8 PowerGeometryPosition (embedded on Place)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `mobility_score` | float [0,1] | — | 1 | yes | Massey |
| `connectivity_score` | float [0,1] | — | 1 | yes | |
| `agency_over_flows` | float [0,1] | — | 1 | yes | |

### 9.9 ToolSetGeneration

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `generation_id` | str | — | 1 | yes | |
| `year_range` | tuple[int, int] | — | 1 | yes | |
| `tools` | list[str] | — | 1..* | yes | |
| `era` | enum | Era | 1 | yes | |
| `notes` | str | — | 0..1 | optional | |

### 9.10 OrganizationalForm

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `form_id` | str | — | 1 | yes | |
| `legal_form` | str | — | 1 | yes | open vocabulary |
| `year_start` | int | — | 1 | yes | |
| `year_end` | int or null | — | 0..1 | optional | |
| `nesting` | str | — | 0..1 | optional | e.g. "subsidiary-of-nonprofit-26pct" |
| `notes` | str | — | 0..1 | optional | |

### 9.11 JurisdictionSplit

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `split_id` | str | — | 1 | yes | |
| `jurisdiction_name` | str | — | 1 | yes | |
| `wallerstein_position_geographic` | enum | WallersteinPosition | 0..1 | optional | |
| `regulator_ids` | list[str] | — | 0..* | optional | |
| `year_start` | int | — | 1 | yes | |
| `year_end` | int or null | — | 0..1 | optional | |
| `notes` | str | — | 0..1 | optional | |

### 9.12 LandscapePressure

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `name` | str | — | 1 | yes | |
| `target_regimes` | list[str] | — | 1..* | yes | |
| `intensity` | float [0,1] | — | 1 | yes | |
| `pace_layer` | enum | PaceLayer | 0..1 | optional | |
| `polity_scope` | enum | PolityScope | 0..1 | optional | |
| `wave_source` | str | — | 1 | yes | |

### 9.13 TranslationEvent (top-level process node — NOT in graph topology)

| field | type | enum | cardinality | required | notes |
|---|---|---|---|---|---|
| `id` | str | — | 1 | yes | `translation:<slug>` |
| `source_id` | str (machine id) | — | 1 | yes | establishes OPP |
| `target_ids` | list[str] | — | 1..* | yes | actants being enrolled |
| `program` | str | — | 1 | yes | OPP problem definition |
| `mediator_ids` | list[str] | — | 0..* | optional | interessement-device Paths |
| `current_moment` | enum | LatourCurrentMoment | 1 | yes | Callon state machine |
| `opp_strength` | float [0,1] | — | 0..1 | derived | |
| `path_result_id` | str | — | 0..1 | optional (null until `stabilized`) | Path created on stabilization |
| `rival_translation_ids` | list[str] | — | 0..* | optional | competing translations |
| `confidence` | float [0,1] | — | 0..1 | optional | |
| `canon_flag` | enum | CanonFlag | 1 | yes | |
| `wave_source` | str | — | 1 | yes | |

---

## 10. CANONICAL_STATE_VARIABLE_NAMES — closed registry

State-variable `name` MUST come from this 56-name registry. Atlas-style shorthand rewritten at load time via alias map.

### MM core (Wave 0)

| name | type | range | normalization | notes |
|---|---|---|---|---|
| `legibility_coverage` | float | [0, 1] | fraction | MM Day; standardized-state measurement coverage |
| `cadastral_coverage` | float | [0, 1] | fraction | MM; land-registry coverage |
| `print_titles_per_capita` | float | open | log normalize | titles per 1000 people per year |
| `fiat_progress_credibility` | float | [0, 1] | fraction | MM teleological narrative strength |
| `mm_byproduct_load` | enum | low/moderate/high/critical | ordinal | excess agency + info + scale composite |
| `narrative_coherence` | float | [0, 1] | fraction | cross-class coordination via story |
| `excess_complexity_index` | int | open | log normalize | distinct actor types unnarratable in one frame |

### DM core (Wave 0)

| name | type | range | normalization | notes |
|---|---|---|---|---|
| `pluralism_index` | float | bits (unbounded) | Shannon entropy | identity/value formation diversity |
| `argument_of_progress_adoption` | float | [0, 1] | fraction | non-stationary-progress discourse share |
| `push_fragmentation_count` | int | open | log normalize | independent innovation centers |
| `ontological_doubt_prevalence` | float | [0, 1] | fraction | elite operating without premature commitment |
| `zombie_persistence_index` | float | [0, 1] | fraction | institutional energy maintaining MM forms |
| `plasticity_demand` | float | unbounded | log normalize | identity-form change rate |
| `heretic_density` | float | [0, 1] | fraction | high-status actors oriented toward LM Dawn |

### LM core (Wave 0; all [CANON-def] or [EXTRAP])

| name | type | range | normalization | notes |
|---|---|---|---|---|
| `capture_resistance_index` | float | [0, 1] | fraction | resistance to extrinsic instrumentalization |
| `generative_ai_soc_proximity` | float | [0, 1] | fraction | AI proximity to SOC threshold |
| `new_nature_density` | float | normalized | per-sector count | tech-mediated near-natural-law systems |
| `liveness_temporal_coupling` | float | [0, 1] | fraction | bidirectional time/memory coupling |
| `rewilding_fraction` | float | [0, 1] | fraction | surface permitting liveness/death entanglement |
| `self_organized_criticality_proximity` | float | [0, 1] | fraction | SOC proximity in tech stacks |

### Wave 0 firing-predicate variables (formalized; patches per oq-6-2)

| name | type | range | composition | canon_flag |
|---|---|---|---|---|
| `divergence_index` | float | [0, 1] | `(1 - fiat_progress_credibility) · argument_of_progress_adoption · normalize(d(pluralism_index)/dt)` | [CANON-extension] |
| `mutual_intelligibility` | float | [0, 1] | inversely coupled to `real_virtuality_saturation` + `push_fragmentation_count`; proxied by corpus lexical overlap + cross-citation rate + frame-prediction accuracy | [EXTRAP] |
| `legibility_overhead` | float | [0, 1] (cap) | `(legibility_coverage · purification_index) / marginal_benefit_of_complexity` | [CANON-extension]; FSCL alias from Pearl |
| `coordination_yield_index` | float | [0, 1] | `normalize(narrative_coherence / legibility_overhead)` | MM [CANON-extension], DM [EXTRAP] |

### Other canonical names

| name | type | range | source | notes |
|---|---|---|---|---|
| `class_agency_delta` | dict[class_relation, float] | per-relation [-1, 1] | Wave 0 / atlas | per-snapshot trajectory |
| `regime` | enum | Cynefin 4-value | Wave 0 | also a Machine field |
| `machine_lifespan` | int (years) | [100, 100_000] | Wave 0 | also a Machine field |
| `delanda_territorialization` | float | [0, 1] | 01-delanda | T axis |
| `delanda_coding` | float | [0, 1] | 01-delanda | C axis |
| `purification_index` | float | [0, 1] | 01-latour | MM-regime-level |
| `black_box_depth` | int | [0, ∞) | 01-latour | depth of black-boxing |
| `opp_strength` | float | [0, 1] | 01-latour | derived OPP indispensability |
| `double_click_error` | bool | — | 01-latour (patched; renamed from `purification_error`) | flags any cross-modal "transparent transfer" claim |
| `proletarianization_risk` | float | [0, 1] | 01-latour / stiegler (patched per oq-6-14) | re-internalization loop failure risk |
| `real_virtuality_saturation` | float | [0, 1] | 06-castells | RVSI; DM-Day fire threshold 0.40 |
| `identity_composition` | dict[(legitimating, resistance, project), float] | Δ² simplex | 06-castells | sums to 1 |
| `expulsion_index` | float | [0, 1] | 05-sassen | polity-level four-component |
| `command_function_density` | float | open | 05-sassen | Place-level |
| `headquarters_count` | int | open | 05-sassen | |
| `business_services_share` | float | [0, 1] | 05-sassen | |
| `financial_services_share` | float | [0, 1] | 05-sassen | |
| `network_centrality` | float | [0, 1] | 05-sassen | |
| `labour_polarization_index` | float | [0, 1] | 05-sassen | |
| `aps_export_orientation` | float | [0, 1] | 05-sassen | |
| `expulsion_index_city` | float | [0, 1] | 05-sassen | |
| `local_time_rate` | float | [0.1, 10.0] | 01-massey | Place-level |
| `eci` | float | σ-normalized | 04-hidalgo | Place-level |
| `product_diversity` | int | open | 04-hidalgo | |
| `density_frontier` | float | [0, 1] | 04-hidalgo | |
| `energy_rate_density` | float | erg/s/g | 04-smil | Chaisson Φm |
| `gravitational_weight` | float | [0, 1] | 01-bryant | participates in PageRank |
| `marginal_benefit_of_complexity` | float | open | 03-tainter | EROI / complexity ratio |
| `psi` | float (= MMP × EMP × SFD) | open | 03-turchin | political stress index |
| `triple_alignment_flag` | bool | — | 03-perez × 03-turchin × 00 | Perez TP + PSI peak + Fiat collapse co-firing |
| `pace_layer_mismatch_stress` | bool | — | 07-brander | |
| `regime_fragility_counter` | int | [0, ∞) | 07-brander | |

### Atlas alias map (rewritten at load time)

```yaml
cadastral: cadastral_coverage
legibility: legibility_coverage
fiat_cred: fiat_progress_credibility
byproduct: mm_byproduct_load
narrative: narrative_coherence
pluralism: pluralism_index
fragmentation: push_fragmentation_count
plasticity: plasticity_demand
zombie: zombie_persistence_index
heretic: heretic_density
capture_resistance: capture_resistance_index
argument_of_progress: argument_of_progress_adoption
ontological_doubt: ontological_doubt_prevalence
complexity: excess_complexity_index
```

---

## 11. Enum registry

### 11.1 Era
`MM | DM | LM`

### 11.2 Phase
`dawn | day | dusk | gramsci_gap | periphery_irruption`

### 11.3 WorldMachinePhase
`dawn | day | dusk` (aligned to `phase_in_parent`; `gramsci_gap` allowed)

### 11.4 Regime (Cynefin)
`clear | complicated | complex | chaotic`

### 11.5 MachineType
`corporeal | incorporeal`

### 11.6 SubstrateType (multi-valued)
`inanimate | animate | cognitive | social | semiotic`

### 11.7 PlasticityType
`rigid | plastic`

### 11.8 GravitationalType (derived — never set directly)
`bright | dim | dark | rogue | satellite | black_hole`

### 11.9 PaceLayer (Brand / Wave 3 Braudel)
`nature | culture | governance | infrastructure | commerce | fashion`

### 11.10 ActantType (Latour)
`human | organization | artifact | infrastructure | document | place | quasi_object`

### 11.11 ModeCode (Latour AIME — patched per oq-6-11)

First-class quasi-subject/quasi-object modes (suitable as `actant_type` refinements):
`TEC | POL | LAW | ORG | ATT | REL`

Emergent modes (instantiated as state variables, not separate Machines):
`FIC | MOR | MET | HAB | REF`

Meta-modes (not directly instantiated; detector flags only):
`REP | NET | PRE | DC`

(15 total. REL moved to first-class per oq-6-11 correction.)

### 11.12 Motor
`pull | push | emergence | flywheel | null`

LM machines MUST set `motor = null`. MM default is `pull`. DM default is `push` (or `flywheel` for two-sided platforms).

### 11.13 HeavyOrLight
`heavy | light | heavy_light_asymmetric`

### 11.14 TepParadigm
`pre_tep_commercial | pre_tep_printing | pre_tep_atlantic | tep1_industrial | tep2_steam_railways | tep3_steel_electricity | tep4_oil_auto | tep5_ict | tep6_ai_biotech`

Last 4 are [EXTRAP]; tep6 specifically contested.

### 11.15 TepPhase
`irruption | frenzy | turning_point | synergy | maturity`

### 11.16 TepPeriod (derived)
`installation | deployment`

(installation ⊇ {irruption, frenzy, turning_point}; deployment ⊇ {synergy, maturity})

### 11.17 GeelsLevel
`niche | regime | landscape`

### 11.18 TransitionPathway (Geels + Wave 1 substrate_jump)
`transformation | reconfiguration | technological_substitution | de_alignment_re_alignment | substrate_jump`

### 11.19 CrossEraCouplingKind (10 values; patched per oq-6-5)

| value | meaning | signal |
|---|---|---|
| `zombie_dependency` | newer needs older; older cannot reproduce conditions | target's `zombie_persistence_index > 0.60` |
| `adapted_inheritance` | older reterritorializes to serve new era | `delanda_coding` delta > 0.30 + `machine_lifespan` continuity |
| `hostile_inheritance` | older actively blocks/taxes newer via OPP position | `purification_index > 0.60` on older |
| `parasitic_extraction` | newer extracts older's value flows without sustaining | older's throughput declines; newer's grows in same niche |
| `substrate_provision` | older's outputs are foundational substrate; no backflow | no substitute path; disruption halts newer |
| `sublimation_coupling` | newer renders older's OPP irrelevant; passive obsolescence | older's gravitational_type degrades without coupling signal from newer |
| `black_hole_dependency` | single-node existential dependency (≥0.85 severity; no viable substitute) | target's `gravitational_type = black_hole` |
| `withholds_from` | directed denial via export controls / sanctions | regulatory/legal action denying access |
| `tool_set_evolution_of` | same institutional identity across cards; different tool sets | use only between cards sharing `identity_lineage_id` |
| `mutualistic_coupling` | both sides materially reinforce; symmetric directionality | maps to Bryant Path `relation_type: symbiotic`; both ends carry same label |

Discriminator: `mutualistic_coupling` is **symmetric** (both reinforce) vs. `adapted_inheritance` **asymmetric** (older reterritorializes for newer; no required backflow).

### 11.20 SuccessionType (9 values; patched per oq-6-14; `evolution` deliberately absent)

| value | meaning |
|---|---|
| `substitution` | niche matures and displaces predecessor (predecessor expires independently) |
| `adaptation` | predecessor restructures under pressure; restructured form requires new card |
| `hostile_takeover` | successor captures predecessor's infrastructure; predecessor dissolves into successor |
| `branching` | one predecessor → ≥2 simultaneous successors; all share `identity_lineage_id` |
| `merger` | two predecessors → one successor |
| `vestigial` | predecessor persists as Dusk zombie while successor takes function |
| `crypto_continuation` | structurally continuous but genealogical link denied |
| `de_alignment_reconfig` | shock collapses predecessor pre-successor-ready; interregnum then re-alignment |
| `proletarianization_terminus` | lineage terminates while artifact persists; no living competence re-internalizes (Stiegler) |

### 11.21 TypologyBreakPattern (multi-valued list field)
`substrate_replacement | substrate_addition | input_set_replacement | output_category_replacement | coupling_typology_shift | operational_grammar_collapse`

### 11.22 LineageSubstrate (per oq-6-14)
`institutional | technical_memory | hybrid`

- `institutional` — lineage propagates through a continuous institutional shell (charter, custody chain).
- `technical_memory` — lineage propagates through inscribed technical supports (Stiegler tertiary retention); susceptible to `proletarianization_terminus`.
- `hybrid` — both substrates carry the lineage.

### 11.23 SecularCyclePhase (Turchin)
`integrative | disintegrative`

### 11.24 CollapseMode (Tainter)
`gradual | catastrophic | reorganization`

### 11.25 KondratievWave
`K1 | K2 | K3 | K4 | K5 | K6` (K6 [EXTRAP])

### 11.26 KondratievPhase
`K_A | K_B`

### 11.27 WallersteinPosition
`core | semi_periphery | periphery | contested`

### 11.28 DMFourCurrent (per oq-6-3)

| value | pathology (per Rao) | binding |
|---|---|---|
| `late_modernity` | `energetic_zombie` | calendar-bound 1950–2150 (MM-Dusk-as-seen-from-DM-Day) |
| `postmodernity` | `intelligent_ghost` | calendar-bound 1950–2150 |
| `metamodernity` | `ennervated_necromancy` | calendar-bound 1950–2150 |
| `divergentism` | (positive case, no pathology) | DM-Day positive form |

### 11.29 ArtifactTypeIn2026
`live | energetic_zombie | intelligent_ghost | ennervated_necromancy | historical`

Note: the three pathology values are MM-Dusk-as-seen-from-DM-Day signatures, calendar-bound to 1950–2150 per oq-6-3; do NOT use them as generic Dusk pathologies outside that window.

### 11.30 LifecycleStatus
`stub | proposed | reviewed | integrated | retired`

### 11.31 CanonFlag
`[CANON] | [EXTRAP] | [CANON-framing; EXTRAP-threshold]` (hybrid forms attested)

### 11.32 LatourCurrentMoment
`problematization | interessement | enrolment | mobilization | stabilized | betrayed`

### 11.33 PearlRung
`observational | interventional | counterfactual`

### 11.34 DynamicsModel
`scm | sd | abm | hybrid`

### 11.35 DatorArchetype
`continuation | collapse | disciplined | transformation`

### 11.36 RitcheyCCA
`— | K | X | ?`

### 11.37 IncompatibilityType
`formal | empirical | normative`

### 11.38 TimeRegime (Castells)
`clock | timeless`

### 11.39 FlowAggregationLevel (Sassen)
`city | metro | sub_national | national | trans_national`

### 11.40 GaWCTier (Sassen)
`Alpha++ | Alpha+ | Alpha | Beta | Gamma | Sufficiency`

### 11.41 PlaceSubtype
`generic | global_city | polity | region`

### 11.42 SpatialExtent
`city | city_state | region | empire | continent`

### 11.43 EmergenceSubtype
`crowdsourced | meritocratic_hierarchy`

### 11.44 InversionMechanism (framework-native-generators)
`bug_to_feature | feature_to_bug | decode_as_code | coding_overload_becomes_decode | meta_inversion`

### 11.45 LoopType (Meadows)
`reinforcing | balancing`

### 11.46 PolityScope
`local | regional | national | trans_national | planetary`

### 11.47 CausalKind
`structural | behavioral | associational`

### 11.48 FlowType (Throughput)
`energy | matter | information | semiotic | capital`

### 11.49 DelandaFlow (multi-valued annotation)
`material | biotic | linguistic`

### 11.50 Commodity (closed; Smil ~30-value)

Energy carriers: `coal | oil | gas | electricity | biomass | nuclear | hydro | solar | wind`

Materials: `steel | cement | ammonia | plastic | aluminum | copper | timber | charcoal`

Agriculture: `grain | wool | cloth | food_kcal`

Capital / pre-modern: `silver | gold | spice | capital_florin`

### 11.51 PathType (Bryant)
`corporeal | technological | semiotic | energetic`

### 11.52 PathMediationKind (Latour; renamed from `coupling_kind` to avoid collision)
`transport | transform`

### 11.53 RelationType (Bryant)
`symbiotic | parasitic | competitive | neutral`

### 11.54 PressureResponse
`none | absorb | reform | restructure | collapse | reorganize`

### 11.55 ConfidenceClass (Wave 0)
`High | Medium-High | Medium | Low`

### 11.56 ForecastStyle (Tetlock)
`fox | hedgehog`

### 11.57 Directionality (Castells Flow)
`unidirectional | bidirectional`

### 11.58 Materiality (Castells Flow)
`corporeal | digital | hybrid`

### 11.59 Pre1962Proxy (Hidalgo)
`braudel_hub | maddison_gdp | smil_energy | tech_diffusion | trade_diversity`

### 11.60 CouplingKindIntra (intra-era; open vocabulary)

Open vocabulary; common values from atlas: `owns | owned_by | instruments | instrument_of | depends_on | anchors | enables | regulates | regulated_by | precedes | successor_to | parasitic_extraction | substrate_provision | rivals | complements | nests_in | supplies | serves | template_for | seeds | spawned_by`.

(Intra-era coupling kinds are not a fully closed enum in v0.1; new values may be admitted with `wave_source` provenance.)

### 11.61 EditOp (action vocabulary; not a stored entity)

| op | who can emit | constraint |
|---|---|---|
| `add_machine` | analyst, sonnet, supervisor | Bryant validation; no duplicate slug |
| `delete_machine` | analyst, supervisor | reroute or delete dependent paths first |
| `add_path` | analyst, sonnet, supervisor | no-action-at-distance |
| `delete_path` | analyst, supervisor | warn if orphaning |
| `change_throughput` | analyst, supervisor | typed update |
| `split_machine` | analyst, supervisor | typology-break partition rule |
| `merge_machines` | analyst, supervisor | no-common-children rule |
| `reroute_path` | analyst, supervisor | required for `betray_translation` |
| `update_state_variable` | analyst, sonnet, ABM, supervisor | name MUST be in canonical registry; `wave_source` required; ABM-only op |
| `do` | analyst, supervisor only | Pearl interventional; promotes pearl_rung |
| `time_unroll` | supervisor | turn synchronic feedback into forward edges |
| `deconstruct_path` | analyst, supervisor | composition of `delete_path` + `update_state_variable` |
| `begin_translation` | analyst, sonnet | creates TranslationEvent node |
| `advance_translation` | analyst, sonnet | state-machine transition |
| `complete_translation` | analyst, sonnet | calls `add_path` on result |
| `betray_translation` | analyst, sonnet | calls `reroute_path` to rival |
| `transition_event` | analyst, supervisor | composite: `update_state_variable(world_machine_phase or geels_level)` + set `transition_pathway` |

Every EditOp carries `pearl_rung ∈ {observational, interventional, counterfactual}`. ABM emissions always `observational`.

---

## 12. Validation rules

### 12.1 Hard invariants (enforced at write time)

1. `is_place` and `is_path` are mutually exclusive (both cannot be true).
2. LM Machines MUST set `motor = null`.
3. `gravitational_type` cannot be set via EditOp; derived only.
4. State-variable `name` MUST be in CANONICAL_STATE_VARIABLE_NAMES (§10) or in atlas alias map.
5. ABM-origin EditOp may emit ONLY `update_state_variable`.
6. CrossEraCoupling `target_id` MUST reference a Machine with different `parent_machine`.
7. CrossEraCoupling.`confidence < 0.5` ⟹ `canon_flag = [EXTRAP]`.
8. Every EditOp carries `wave_source`.
9. Place-Machine: `flows_in` and `flows_out` non-empty (Massey identity-by-touch).
10. Path-Machine: `source_id` and `target_id` required; `path_type` required.
11. If `successor_of` non-empty: `identity_lineage_id`, `succession_type`, `typology_break_pattern` (≥1), `succession_date_range`, `lineage_substrate` all required.
12. If `class_card=false` AND card is a named instance: `class_parent_id` required.
13. DAG acyclicity: lineage edges go from earlier `t_active_start` to later.
14. `dissolved > founded` if both set.
15. `temporal_rate > 0` if set.
16. CrossEraCoupling.`path_type` AND `kind` BOTH required.

### 12.2 Soft warnings (flagged, not blocked)

1. DM card with zero `cross_era_couplings` to MM machines.
2. LM card with fewer than 3 `cross_era_couplings` to MM/DM machines.
3. Cross-era coupling cap: more than 8 per card.
4. Lineage break with single `typology_break_pattern` value (canonical threshold is ≥2 OR `output_category_replacement` alone).
5. Snapshot count outside 2–4 per card.
6. Linguistic-flow Throughput from a Machine whose substrate set does not include `{cognitive, semiotic}` (DeLanda directionality check).
7. Coupling `kind = tool_set_evolution_of` whose target does NOT share `identity_lineage_id` with source.

### 12.3 Stub-validity minimum subset

A Machine at `lifecycle_status = stub` requires:
- `id`
- `name`
- `parent_machine`
- `phase_in_parent`
- `couplings` (≥1, to an existing card)
- `state_variables` (≥1)
- `lifecycle_status`
- `wave_source`
- `canon_flag`
- `sources` (≥1)

Promote to `proposed` after Ritchey CCA filter passes (no `X` incompatibilities; ≤1 `K` warning across the 5 Ritchey dimensions: `world_machine_phase`, `regime`, `tep_paradigm_primary` (or other energy-regime proxy), `wallerstein_position_geographic`, `secular_cycle_phase`).

### 12.4 Provenance rules

- Every `StateVariable`, `Coupling`, `CrossEraCoupling`, `Snapshot`, `Throughput`, `TranslationEvent` carries `canon_flag` AND `confidence` (when applicable) AND `sources` (≥1) AND `wave_source`.
- Machine-level `canon_flag` is the default for unset field-level flags but is overridden by any field-level flag present.
- Hybrid `[CANON-framing; EXTRAP-threshold]` form admitted at both levels.

---

## 13. Quick reference — schema in one screen

```
Machine {
  identity: id, name, description, lifecycle_status, class_card,
            wave_source, canon_flag, sources, confidence (derived)
  discriminators: is_place, is_path
  bryant: machine_type, substrate, plasticity, has_interiority, actant_type,
          mode_set, temporal_rate, gravitational_weight, gravitational_type (derived)
  era: parent_machine, phase_in_parent, world_machine_phase, pace_layer, regime,
       machine_lifespan, motor (null for LM), motor_secondary, heavy_or_light
  pressure: landscape_pressure, pressure_response, transition_pathway, geels_level
  cyclical: tep_paradigm_primary/secondary, tep_paradigm_contested, tep_phase, tep_period,
            kondratiev_wave, kondratiev_phase, secular_cycle_phase, collapse_mode,
            wallerstein_position_geographic/functional/trajectory, dm_current,
            artifact_type_in_2026
  temporal: t_emerge, t_active_start, t_active_end, dormancy_period_years (derived)
  io: inputs[Throughput], outputs[Throughput], target,
      couplings[Coupling], cross_era_couplings[CrossEraCoupling]
  lineage: successor_of[], preceded_by[], identity_lineage_id, succession_type,
           succession_date_range, typology_break_pattern[], lineage_substrate,
           class_parent_id
  state: state_variables[StateVariable], phase_snapshots[MachineSnapshot],
         tool_set_generations[], organizational_history[], jurisdiction_splits[]
  per-machine: delanda_territorialization, delanda_coding, black_box_depth,
               purification_index, double_click_error, opp_strength,
               proletarianization_risk
  containment: place_id, contained_machine_ids (only if is_place=true)
  dynamics: dynamics_model
  classes: notable_instances[InstanceRef] (only if class_card=true)
  embeddings (computed): semantic_emb, state_emb, graph_emb, schema_version
  if is_place: flows_in, flows_out, local_time_rate, stories_so_far,
               place_subtype, lat, lon, spatial_extent, scaling_state,
               power_geometry_position, gawc_tier + 7 sassen fields
  if is_path: source_id, target_id, path_type, path_mediation_kind,
              relation_type, bidirectional, flow_aggregation_level,
              programmer_machine_id
}
```

---

(End of schema_v0.1.md. For decision rationale and patch history, see `schema_v0.1_draft.md` and `notes/oq-*.md`.)
