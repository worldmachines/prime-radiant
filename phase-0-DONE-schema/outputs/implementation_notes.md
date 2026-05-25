# Implementation Notes — schema_v0.1_draft.md §6 design-tagged items

**Author**: schema-synthesis agent
**Date**: 2026-05-24
**Audience**: the A.3 schema-translation agent (translates markdown → Pydantic / OWL), the Phase 2 DuckDB load agent, the Phase 4 reasoning agent, and any future agent encountering an underspecified field.

**Scope.** This file picks up where `schema_v0.1_draft.md §6` left off. §6 enumerates 20 open questions. The research-tagged ones (§6.2, §6.3, §6.5, §6.11, §6.14) are dispatched to research subagents (see `outputs/notes/oq-*.md` when complete). This file covers the **implementation-tagged and calibration-tagged** items: design decisions or empirical tuning that no further research will settle, but which an implementing agent will face when the schema becomes code.

**Each entry below**: the question, what the schema currently does, what an implementer should do (or defer), what to log when revisiting.

---

## §6.1 — Minimum lineage-break threshold (blocking, calibration)

**Question.** Wave 1 `machine-substitution-lineage` proposes ≥2 typology-break-patterns OR `output_category_replacement` as the threshold for spawning a new card. The brief calls this "[OPEN] — needs empirical testing." §5-R2 (Fed reconciliation) depends on this pin: at ≥2 the Fed-Fiat-1971 → Fed-QE-2008 break fires; at ≥3 it doesn't.

**Schema current state.** v0.1 implicitly assumes ≥2 (per §5-R2). The schema does not encode a hard validator; the analyst makes the call.

**Implementer action.**
- A.3 (Pydantic): add a soft validator `validate_lineage_break(card)` that warns if `successor_of` is non-empty but `typology_break_pattern` has <2 entries AND `output_category_replacement` is not among them. Warnings, not errors, in v0.1.
- Phase 2 (DuckDB load): emit a `lineage_break_strength` derived column (count of patterns + boolean for `output_category_replacement`) for audit queries.
- Phase 4: when authoring a `<|new_machine|>` stub with `succession_type` set, include the proposed `typology_break_pattern` list; the supervisor reviews.

**Revisit when**: 50 cards authored. Compute distribution of `len(typology_break_pattern)`; if >10% of breaks are length-1, the threshold is too permissive.

---

## §6.4 — DeLanda three-flows ontological priority (implementation)

**Question.** DeLanda's three-flows sequence (material → biotic → linguistic) implies a directional dependency (linguistic flows presuppose biotic; biotic presupposes material). The flat Bryant graph + `delanda_flow` annotation on Throughput does not encode this directionality.

**Schema current state.** §2.7 stores `delanda_flow: enum {material | biotic | linguistic}` as an optional annotation on Throughput. No validation.

**Implementer action.**
- A.3 (Pydantic): add a model-level validator `validate_delanda_flow_origin(throughput, source_machine)`:
  - If `throughput.delanda_flow == "linguistic"`: source_machine.substrate must contain `{cognitive, semiotic}`.
  - If `throughput.delanda_flow == "biotic"`: source_machine.substrate must contain `animate`.
  - Validator emits a soft warning (not error) — DeLanda's directionality is an ontological claim, not a hard physical law.
- Phase 4: when an LLM proposes a Throughput with `delanda_flow="linguistic"` from a machine without cognitive/semiotic substrate, parse-time validator surfaces it for review.

**Revisit when**: never, unless explicit DeLanda formalization is desired. v0.1 stance: soft check is sufficient.

---

## §6.6 — `gravitational_type` recomputation algorithm (implementation)

**Question.** Bryant declares `gravitational_type` derived via "PageRank-style over `gravitational_weight`" — algorithm not specified.

**Schema current state.** §2.1 declares the field derived; §3.10 lists the 6 values; the EditOp set does NOT include `update_gravitational_type` (deliberate per §4-T19).

**Implementer action — concrete algorithm proposal.**
- Use NetworkX `pagerank` (per `MVP_PLAN §3` tech stack) with `weight="gravitational_weight"` on the Path graph (only `is_path=True` Machines are edges).
- Discretize the PageRank score into the 6-value enum via quantile thresholds:
  - Top 5% → `bright`
  - 5–20% with high concentration of incoming edges from `bright` neighbors → `satellite`
  - 5–20% otherwise → `dim`
  - 20–80% → `dark`
  - Bottom 20% with no incoming edges → `rogue`
  - Any node with `severity_scalar ≥ 0.85` AND ≥1 incoming `black_hole_dependency` cross-era coupling → `black_hole`
- Recompute on every EditOp in `{add_machine, delete_machine, add_path, delete_path, reroute_path, merge_machines, split_machine}`. Cache result on Machine.
- DO NOT recompute on `update_state_variable` (state values don't affect topology).

**Revisit when**: PageRank gives weird outputs (e.g., everything `dark` because graph is sparse). Tune quantile thresholds empirically once ≥200 cards are loaded.

---

## §6.7 — LM calibration scoring rubric (calibration, deferred)

**Question.** Wave 7 Tetlock mandates calibration suppression in `complex`/`chaotic` regimes. LM machines are `chaotic-leaning`. How to score LM CalibrationRecord entries?

**Schema current state.** §2.14 CalibrationRecord stores REL/RES/UNC + `regime_tag`. Suppression-rule is documented but no LM-specific scoring rubric.

**Implementer action.**
- Phase 5: when scoring LM predictions, do NOT compute standard Brier (regime is chaotic, calibration is suppressed).
- Instead, score with the "LM-narrative-calibration" rubric:
  - Binary pass/fail: did the predicted *typology class* appear within the prediction window, ignoring quantitative miss?
  - "Typology class" = (parent_machine, motor, machine_type, ≥1 substrate value match)
  - Window = year_uncertainty on the prediction's snapshot (default ±25 years).
- CalibrationRecord schema is sufficient; the rubric lives in the Phase 5 scorer code.

**Revisit when**: Wave 7 cross-era-validation-scorecard brief lands (per `MVP_PLAN §−1`). That brief should formalize LM scoring.

---

## §6.8 — Pre-modern indicator vocabulary extension (calibration, deferred)

**Question.** Hidalgo `pre_1962_proxy` enum has 5 values: `braudel_hub | maddison_gdp | smil_energy | tech_diffusion | trade_diversity`. West's pre-modern scaling may need others (Ortman 2015 Basin of Mexico used population × craft-diversity for pre-Columbian).

**Schema current state.** §2.9 ScalingState carries `pre_1962_proxy: enum (5 values)`. No extension mechanism.

**Implementer action.**
- A.3 (Pydantic): add the enum as a `StrEnum`. Allow `pre_1962_proxy_extension: Optional[str]` as a free-text escape for cases where the Hidalgo 5 don't fit.
- Phase 1: when authoring pre-1962 Place cards, default to the 5-value enum. If an author needs to use a non-listed proxy (e.g., Ortman 2015 population × craft-diversity), they set `pre_1962_proxy=None` and write a description in `pre_1962_proxy_extension`. Supervisor reviews quarterly for promotion to enum.

**Revisit when**: >5% of pre-1962 Place cards use the extension field. Promote the most-used extension value into the enum.

---

## §6.9 — `tool_set_evolution_of` kind vs. `tool_set_generations` sub-field (implementation, per-case)

**Question.** §4-T23 + §5-R2: the schema admits both representations. Per-case choice depends on whether the analyst judges the change to be within-institution tool-set update (sub-field) or cross-card lineage break (coupling).

**Schema current state.** Both available. v0.1 default: sub-field, unless the discrimination rule fires ≥2 typology break patterns.

**Implementer action.**
- Phase 1: when authoring a card with within-institution tool-set evolution, default to `tool_set_generations` sub-field. Use `tool_set_evolution_of` as a CrossEraCoupling kind ONLY when there is also a separate predecessor card (e.g., a Fed-1913 card and a Fed-Fiat-1971 card both exist; the coupling between them is `tool_set_evolution_of`).
- A.3 (Pydantic): add a soft validator `validate_tool_set_coupling`: if `coupling.kind == "tool_set_evolution_of"`, then `target_id` must reference a card that shares `identity_lineage_id` with the source (sanity check that both cards are in the same lineage cluster).
- Track which encoding gets used. Pattern-match: if all uses cluster in one form, retire the other in v0.2.

**Revisit when**: ≥10 cards have used either form. Decide whether to consolidate.

---

## §6.10 — `stories_so_far` schema class or render template (implementation)

**Question.** Massey's `stories_so_far: list[StoryEntry]` per Place — is StoryEntry a typed schema class or a render template that outputs free text?

**Schema current state.** §2.2 lists `stories_so_far: list[StoryEntry]` optional. v0.1 simplification (in §6.10): store as `list[str]` (free-text entries, one per simulator step).

**Implementer action.**
- A.3 (Pydantic): pin `stories_so_far: list[str]` for v0.1. The structure (per-step entries, mid-sentence truncation per Massey) is a render-template concern, not a schema concern.
- Phase 4: when the simulator emits per-step Place narratives, the rendering layer composes them according to Massey conventions (mid-sentence truncation as a structural rule). The schema just stores the list.

**Revisit when**: the rendering layer needs queryable substructure (e.g., "all stories mentioning blocked_flows"). At that point promote to a typed StoryEntry class with `text`, `step_year`, `blocked_flows: list[str]`, `truncation_position: int`.

---

## §6.13 — `crypto_continuation` detection cost (implementation)

**Question.** Wave 1 lineage brief: detection requires probing primary coupling typology directly, not name/shell. Computationally expensive at scale.

**Schema current state.** `succession_type: crypto_continuation` is supported. No automated detection.

**Implementer action.**
- v0.1: detection is an off-line analyst review.
- A.3 (Pydantic): when an analyst sets `succession_type = crypto_continuation`, validate that the predecessor card has a different `parent_machine` value than the successor (otherwise it's not a crypto-continuation, just a within-era institutional shift).
- Phase 4: the autoresearch loop MAY surface candidate crypto-continuations by analyzing the gap between named institutional shell (e.g., "Scottish universities") and dominant coupling typology (e.g., DM-Dawn network couplings). Implementation deferred.

**Revisit when**: automated detection becomes worth the cost. v0.2 candidate.

---

## §6.15 — Per-era `temporal_scale_factor` (implementation)

**Question.** Wave 3 cyclical-dynamics flags pace acceleration / longue-durée compression: requires per-era `temporal_scale_factor`. Values deferred.

**Schema current state.** Not in v0.1. The brief notes that machine_lifespan reflects this (100,000 → 300 yr across eras) but doesn't give a per-era scale factor.

**Implementer action.**
- v0.1: defer. The Wave 0 `machine_lifespan` per-card carries the relevant info implicitly.
- A.3: do NOT add a per-era `temporal_scale_factor` field unless a worked example needs it.
- Phase 4: when the reasoning loop emits cross-era predictions, the temporal scale is implicit in the predicted machine's `machine_lifespan`. No explicit per-era factor needed.

**Revisit when**: a worked example fails to encode pace-compression cleanly via `machine_lifespan` alone.

---

## §6.16 — Heavy/light asymmetric semantics for cross-era couplings (implementation)

**Question.** Does a `heavy_or_light = heavy_light_asymmetric` machine's cross-era coupling carry the same asymmetry? Or is asymmetry purely within-card?

**Schema current state.** Asymmetry is a within-card field (§2.1). CrossEraCoupling carries `severity_scalar` but not an asymmetry flag.

**Implementer action.**
- v0.1: within-card only. CrossEraCoupling.severity_scalar is a single number even when source/target are asymmetric.
- A.3 (Pydantic): no special handling needed.
- Phase 4: if a prediction task needs to reason about "the heavy side of asymmetric platform X depends on MM Y, but the light side depends on different MM Z", the prediction must split into two separate CrossEraCoupling entries, each annotated in the description.

**Revisit when**: a worked example requires bilateral asymmetry on a coupling. Then add `severity_source_to_target: float` + `severity_target_to_source: float` as an alternative encoding.

---

## §6.17 — Class-vs-instance lifecycle promotion threshold (implementation)

**Question.** When should an instance be promoted from `InstanceRef` to its own card?

**Schema current state.** §6.17 proposes: promote when ≥2 of (a) distinct motor/wallerstein/scope; (b) own snapshot trajectory ≥2 phases; (c) referenced as `target_id` by ≥2 cross-era couplings.

**Implementer action.**
- v0.1: rule is documentation, not enforcement. Analyst decides per-case.
- A.3 (Pydantic): add `InstanceRef.promotion_candidate: bool` optional flag. Analyst sets when they suspect the instance should be promoted.
- Phase 1: during card authoring, after each batch of 20 cards, review `promotion_candidate=True` instances. Promote those meeting ≥2 of the three criteria.

**Revisit when**: after first Phase 1 batch. Adjust criteria empirically.

---

## §6.18 — `class_parent_id` back-reference on instance cards (implementation)

**Question.** Should instance cards (own-card form) carry a back-reference `class_parent_id` to their class card?

**Schema current state.** v0.1 uses `notable_instances` on the class card only (no back-reference).

**Implementer action.**
- A.3 (Pydantic): add `class_parent_id: Optional[str]` to Machine. Required when `class_card = false` AND the card is a named instance of a class. Optional otherwise (instance cards may be standalone).
- This is a minor addition that simplifies queries ("give me all instance cards of class X") without restructuring.
- Phase 2 (DuckDB): index on `class_parent_id` for query convenience.

**Revisit when**: never; this is a small fix.

**Recommendation**: pull this forward into v0.1 if A.3 has bandwidth. It's a 1-field addition that closes a known query gap.

---

## §6.19 — ABM-side-car aggregate-stats injection (implementation, deferred)

**Question.** Wave 2 + Wave 8 imply LM `self_organized_criticality_proximity` requires an ABM side-car producing aggregate stats injected as exogenous input to the main graph. Interface not specified.

**Schema current state.** §3.36 `dynamics_model: enum` includes `abm`. No injection interface.

**Implementer action.**
- v0.1: defer. The schema only declares `dynamics_model = abm` as a permitted value.
- Phase 4 or Phase 4.5: build the ABM side-car. Architecture: ABM emits a `dict[state_variable_name, float]` per simulator tick, injected as exogenous values to the main DAG. The schema does NOT need a new entity for this — it flows through the existing `update_state_variable` EditOp with `pearl_rung = observational` and `wave_source = "abm-side-car"`.

**Revisit when**: Phase 4 or 4.5 ABM side-car is built.

---

## §6.20 — `CANONICAL_STATE_VARIABLE_NAMES` registry alias-handling (implementation)

**Question.** Wave 9 atlas stubs use abbreviated names in `w0` blocks (e.g., `cadastral`, `legibility`, `fiat_cred`) that don't match the §3.49 canonical names. The schema rejects writes with non-canonical names (Wave 8 Mesa hard constraint).

**Schema current state.** §3.49 lists 50 canonical names. Atlas shorthand not handled.

**Implementer action.**
- A.3 (Pydantic): define a `name_alias_map: dict[str, str]` that maps atlas-author shorthand to canonical names (e.g., `"cadastral"` → `"cadastral_coverage"`, `"fiat_cred"` → `"fiat_progress_credibility"`). Apply at ingest time.
- Phase 1: at card-load, the loader rewrites non-canonical names through the alias map. Reject only if the name doesn't match any canonical name AND has no alias entry.
- Maintain `name_alias_map` in a YAML file under `data/` so it can be edited without code changes.

**Initial alias map** (from inspecting atlas stub format):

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

**Revisit when**: new aliases surface during card authoring.

---

## D1, D3, D4, D5, D6, D16, D18, T8, T15 — User-decision items (from delta_report.md)

These are the items I explicitly flagged for A.2 user review in `delta_report.md §6`. They are NOT implementation decisions — they are decisions the user makes. Implementer should consult the user's A.2 verdict before locking the schema.

For the implementer's anticipation:
- **D1** (coupling severity = both kind+scalar vs. scalar-only): both representations have field-level support in v0.1. User picks; implementer keeps both fields wired but may downgrade one to `Deprecated` based on user decision.
- **D3** (tep_paradigm two scalar fields vs. list): both work. v0.1 ships two scalar fields. If user picks list, A.3 migrates.
- **D4** (tool_set_evolution_of admitted vs. rejected): admitted in v0.1 enum. If user rejects per prior position, A.3 removes the enum value.
- **D5** (`causal_kind` on coupling): optional field in v0.1. If user defers to v0.2, A.3 removes.
- **D6** (`dynamics_model` on Machine): optional field in v0.1. If user defers, A.3 removes.
- **D16** (`class_card: bool` vs. `class_or_instance: Literal`): functionally equivalent. v0.1 ships boolean. A.3 may swap if user prefers enum.
- **D18** (`stories_so_far` on Place): v0.1 ships `list[str]`. User may downgrade to render-template-only (no schema field).
- **T8** (`MachineState` vs. `MachineSnapshot` naming): v0.1 ships `MachineSnapshot`. A.3 renames if user prefers `MachineState`.
- **T15** (`canon_flag_per_field: Dict` vs. inline): v0.1 ships inline (each field carries its own canon_flag). A.3 may add a derived `canon_flag_per_field` view as a property on Machine for query convenience.

---

## T1–T7, T10, T11, T14 — Their-catch incorporations (from delta_report.md §3)

These are gaps I missed, identified by reading the prescribed spec. The implementer should incorporate them. Each is small:

| ID | Catch | Implementer action |
|---|---|---|
| T1 | `lat`/`lon` on Place | Add `lat: Optional[float]` and `lon: Optional[float]` to §2.2 Place fields. WGS-84. |
| T2 | `spatial_extent` on Place | Add `spatial_extent: enum {city, city_state, region, empire, continent}` (Optional). |
| T3 | `power_geometry_position` on Place | Add `power_geometry_position: PowerGeometryPosition` sub-object (3 fields: `mobility_score, connectivity_score, agency_over_flows`, each `float ∈ [0,1]`). |
| T4 | Namespaced `id` convention | Document in §2.1: ids follow `<entity_type>:<kebab-slug>-<era-or-year>`. Already used in TranslationEvent §2.10. |
| T5 | `machine_lifespan` range constraint | Add `range [100, 100_000]` Pydantic validator to §2.1 `machine_lifespan`. |
| T6 | Castells Flow 10-field expansion | Add the missing fields to §2.7 Throughput (scoped to `is_flow=true`): `volume`, `latency`, `directionality`, `origin_node` (alias for source via Path), `destination_node`, `control_actor`, `temporal_signature`, `materiality`, `is_blocked`. |
| T7 | `AdaptationEvent` as separate entity | Optional: v0.1 stores via Snapshot transitions; A.3 may add a derived `adaptation_events` property on Machine that diffs successive Snapshots. |
| T10 | `transition_event` composite EditOp | Add `transition_event` to §2.19 EditOp table as a composite of `update_state_variable(world_machine_phase or geels_level)` + setting `transition_pathway`. |
| T11 | Multi-view embedding fields on Machine | Add `semantic_emb: Optional[list[float]]` (768d), `state_emb: Optional[list[float]]` (~50d), `graph_emb: Optional[list[float]]` (~64d) to §2.1. Computed in Phase 2. |
| T14 | `confidence: float` per SourceCitation | Add `confidence: Optional[float ∈ [0,1]]` to §2.12 SourceCitation. Keep ordinal `confidence_class`. |

---

## Cross-cutting implementation conventions

These apply to the A.3 schema-translation agent regardless of the open questions above.

### IC.1 — Choose Pydantic v2 OR RDF + JSON-LD + OWL — user decision per A.2

If Pydantic:
- Use `pydantic.BaseModel` with `model_config = ConfigDict(extra="forbid", validate_assignment=True)`.
- Use `Annotated[type, Field(...)]` for ranges and constraints.
- Use `StrEnum` (Python 3.11+) for closed enums.
- All `Optional[X]` defaults must be explicit `= None`.
- Pydantic `model_validator(mode="after")` for cross-field constraints (e.g., LM motor must be null; cross-era coupling target's era must differ).

If RDF + JSON-LD + OWL:
- Each entity becomes an OWL class with restrictions.
- Closed enums become OWL `EnumeratedClass` restrictions.
- Cross-field constraints become SHACL shapes.

### IC.2 — Validator suite

A.3 must ship validators for every "required" and "if X then Y" constraint listed in §2 of the schema draft. Compute coverage by running validators against the 3 worked-example cards; any uncovered constraint is a gap.

### IC.3 — Round-trip integrity

A.3 closes Phase 0 when all 3 worked-example cards round-trip: serialize → JSON → load → validate → re-serialize. Any field that drops or transforms breaks the round-trip; fix before close.

### IC.4 — Migration story

When v0.2 lands (post first Phase 1 batch), schema migration must be supported. A.3 should include a `schema_version: str` field on Machine (default `"v0.1"`) so older serialized cards can be migrated by a future loader.

### IC.5 — Test coverage

A.3 must include at least: (a) one test per entity confirming all required fields fire; (b) one test per enum confirming closed-set rejection; (c) one cross-entity test (e.g., CrossEraCoupling target validation; lineage DAG acyclicity). Minimum.

### IC.6 — When in doubt: defer to v0.2

The schema's job in v0.1 is to be expressive enough for the 3 worked examples and the first 20-card Phase 1 batch. Anything that doesn't help that goal is v0.2 or later. If A.3 encounters a constraint that adds significant complexity but doesn't affect the 3 worked examples, defer to v0.2 and log here.

---

## How to use this file

- **A.3 schema-translation agent**: read §6 of `schema_v0.1_draft.md`, then this file. For each implementation-tagged item, follow the "Implementer action" guidance.
- **Phase 1 card-authoring agent**: read `phase-1-TODO-cards/prompts/card-authoring-guide.md` (the card-authoring guide, sibling document). This file is only needed for edge cases that the guide doesn't cover.
- **Phase 4 reasoning agent**: read §6.19 (ABM side-car) and §6.13 (crypto_continuation detection) when those features are built.
- **Supervisor revisit**: when revisiting an open question, find the entry above and update the "Revisit when" trigger with what was learned.

---

## Status of research-tagged §6 items

Tracked under `phase-0-DONE-schema/outputs/notes/oq-*.md`. **All 5 RESOLVED 2026-05-24 and FOLDED INTO `schema_v0.1.md`**:

- §6.2 (Wave 0 firing-predicate variable definitions) — RESOLVED. Folded into `schema_v0.1.md §10`.
- §6.3 (DM four-current taxonomy) — RESOLVED. New `DMFourCurrent` enum (`schema_v0.1.md §11.28`); new `dm_current` Machine field. Bonus: Wave 0 Q4 (MM-Dusk pathologies) calendar-bound 1950–2150.
- §6.5 (mutualistic_coupling) — RESOLVED. Added as 10th `CrossEraCouplingKind` value (`schema_v0.1.md §11.19`).
- §6.11 (AIME mode mappings) — PARTIAL. New `ModeCode` enum (`schema_v0.1.md §11.11`); new `mode_set: list[ModeCode]` Machine field; `purification_error` renamed to `double_click_error`. REL severed from emergent mappings (now first-class).
- §6.14 (Stiegler LM lineage) — RESOLVED at schema-affordance level. New `LineageSubstrate` enum (`schema_v0.1.md §11.22`); `lineage_substrate` field on Machine; `proletarianization_risk` state variable; `proletarianization_terminus` SuccessionType value (9th).
- §6.12 (OpenAI coupling-typology shift threshold) — empirical; track over Phase 1.
- All others (implementation/calibration) — covered above.

**Canonical schema location**: `schema_v0.1.md`. The `schema_v0.1_draft.md` retains §6 open-question text for build-trace context but its §6 header now points readers to `schema_v0.1.md` as canonical.

---

## v0.2 schema-stress observations (from sample-card authoring 2026-05-24)

8 Opus + 8 Sonnet sample cards were authored against `schema_v0.1.md` across MM/DM/LM. The exercise validated the schema (all cards round-trip; patches absorbed cleanly) and surfaced 7 v0.2 candidate items. None block Phase 1 — but each should be considered when the schema-translation agent A.3 freezes the Pydantic shape, and revisited after the first 50–100 Phase 1 cards.

### V2.1 — `machine_lifespan` semantics are ambiguous

**Observation** (MM-Opus Cadastral, DM-Opus AWS/JSC-Platform).
- Cadastral system at 940 years elapsed-and-ongoing exceeds the MM `[100, 100_000]` Wave 0 bracket.
- DM platforms (Apple, AWS, etc.) have ~50-year typological half-lives, violating the `[100, 100_000]` floor.
- The schema doesn't distinguish between (a) class typological lifetime, (b) elapsed-time-of-the-card, (c) mean-instance-lifetime.

**v0.2 candidate.** Split into two fields:
- `class_lifespan_estimate: int` — typological lifetime expectation, era-conditional bounds (MM ~800, DM ~100, LM ~300).
- `elapsed_years: int` — derived from `t_active_start` / `t_active_end` (or current year if ongoing); no bounds.
- Relax the `[100, 100_000]` Wave 0 bound to `[25, 100_000]` on `class_lifespan_estimate` to admit DM platforms.

### V2.2 — `Commodity` enum lacks digital/compute and ecological values

**Observation** (DM-Opus AWS, LM-Opus Rewilding).
- AWS throughputs (silicon wafers, GPUs, server hardware, rare-earth) had no clean Smil-enum mapping — used `copper` as proxy.
- Rewilding throughputs (fauna, biome categories, ecological function) had no good match — used `timber` as proxy.
- Both flagged `[STUB] approximate` in the authored cards.

**v0.2 candidate.** Extend `Commodity` enum (§11.50) with two new families:
- Compute/digital: `silicon_wafer | gpu | server_hardware | rare_earth | optical_fiber | rare_gas`
- Ecological: `fauna_unit | biome_hectare | ecological_function_unit | carbon_sequestration_tonne`

Alternative: relax `commodity: enum` to `commodity: enum_or_str` with a controlled-but-extensible vocabulary (escape hatch when an unenumerated value appears with `wave_source` annotation).

### V2.3 — `mode_set` lacks LM-native and monetary AIME codes

**Observation** (LM-Opus Rewilding/Gen-AI-Coord, MM-Opus Nation-State).
- Rewilding wants "ecological-care-as-practice" mode — closest fits `MOR` and `REL` are forced.
- Gen-AI-Coord wants "agent-mediated-deliberation" mode — closest fits `REF` and `NET` are forced.
- Nation-State wants a "monetary issuance" mode — none of the AIME 15 modes cleanly captures it; the monetary function leaks into outputs only.

**v0.2 candidate.** Either:
- Extend `ModeCode` enum (§11.11) with LM-distinctive and monetary modes: `LIV` (liveness practice), `ECO` (ecological care), `DEL` (deliberation), `MON` (monetary).
- OR document that LM-distinctive modes route through `mode_set: [TEC, ATT, MOR]` with `[EXTRAP]` flag and a description note.

Either path is admissible; the former is more honest, the latter conserves the AIME canon.

### V2.4 — `phase_in_parent` is single enum but long-lived cards span phases

**Observation** (MM-Opus Westphalian, MM-Opus Cadastral).
- Both cards span dawn → day → dusk. Forced "dominant phase" choice is arbitrary for very-long-lived cards.
- The `phase_snapshots` field captures the trajectory but the card-level `phase_in_parent` doesn't.

**v0.2 candidate.** Make `phase_in_parent` derived from snapshots:
- Compute as the phase of the most recent snapshot OR
- Add `phase_trajectory: list[Phase]` as an optional sibling field, and document `phase_in_parent` as "dominant or current phase."
- Either approach should be documented in §B.9 of the card-authoring guide.

### V2.5 — `EmergenceSubtype` enum (§11.43) exists but no Machine field references it

**Observation** (DM-Opus Wikipedia, DM-Sonnet Wikipedia).
- Wikipedia's `crowdsourced` emergence subtype landed in `description` only, because the schema defines the enum but has no Machine field carrying it.
- Linux/Torvalds `meritocratic_hierarchy` would have the same problem.

**v0.2 candidate.** Add `emergence_subtype: Optional[EmergenceSubtype]` to Machine (§3.3 or §3.4 Bryant/era block). Required only when `motor = emergence`.

### V2.6 — `identity_lineage_id` UUID coordination

**Observation** (MM-Opus JSC-Mercantile, DM-Opus JSC-Platform, MM-Sonnet JSC, DM-Sonnet JSC).
- All four cards in the JSC lineage cluster used readable placeholder strings (`jsc-lineage-cluster-1602`, `jsc-lineage-cluster-7a3c`) rather than true UUIDs.
- Cross-card UUID coordination requires a coordinator pass; agents authored independently can't reliably pick the same UUID.

**v0.2 candidate.** Either:
- Accept readable placeholders (e.g., `jsc-lineage-cluster-1602`) as the standard form; rename the field constraint from `str (UUID)` to `str (lineage-cluster-id, readable)`.
- OR add a Phase 1 post-processing pass that re-assigns true UUIDs across the lineage cluster after all cards in a chain are authored.

The readable form is more legible to humans and adequate for v0.1; the UUID form is more robust for distributed authoring. v0.1 admits both via the `str` type.

### V2.7 — `successor_of` semantics: class-typology-break vs. instance-lineage

**Observation** (DM-Opus AWS, DM-Sonnet AWS, DM-Opus Wikipedia).
- Wikipedia and AWS are instance-as-own-card. Their relationship to their class card is via `class_parent_id` (V2-candidate addition).
- Their relationship to a *predecessor instance* (e.g., AWS-2006 successor of some earlier hosting platform; Wikipedia successor of Nupedia) is currently NOT modeled — `successor_of` is defined for class-typology-break only.

**v0.2 candidate.** Add `instance_predecessor_of: Optional[list[str]]` to Machine for instance-card-to-instance-card lineage that doesn't trigger a class-level typology break. Distinguish from `successor_of` (class-level).

---

## v0.2 deferred-from-§3 items (additionally)

Beyond the 7 above, the following from §3 of `delta_report.md` and §6 of `schema_v0.1_draft.md` are also v0.2 candidates:
- §3-T7 — `AdaptationEvent` as separate entity (currently captured via snapshot transitions).
- §3-T15 — `canon_flag_per_field: Dict` view (currently inline per-field).
- §6.5 follow-on — Whether `mutualistic_coupling` also fits intra-era contexts (Sonnet DM agent used it intra-DM for Wikipedia↔Alphabet; the schema admits it as an open-vocab `CouplingKindIntra` value but documentation is sparse).
- §6.18 — `class_parent_id` back-reference on instance cards (also tracked above in V2.7).
- §6.20 — Atlas alias map (currently in `schema_v0.1.md §10`; consider promoting to a separate YAML loaded at ingest).

**Aggregate v0.2 patch surface**: 9 items (7 above + 2 deferred-from-delta). All non-blocking for Phase 1.

---

(End of `implementation_notes.md`.)
