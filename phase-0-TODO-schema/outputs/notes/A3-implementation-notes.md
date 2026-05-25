# A3 — implementation_notes.md grounding notes

Read end-to-end. Picks up where schema_v0.1.md (canonical) and schema_v0.1_draft.md (build trace) leave off. Items relevant to A.3:

## Items I act on directly (pull-forward)

- **§6.1** — Add soft validator `validate_lineage_break(card)`: warns if `successor_of` non-empty AND `typology_break_pattern` has <2 entries AND `output_category_replacement` not among them. Soft, not hard.
- **§6.4** — Soft warning `validate_delanda_flow_origin`: linguistic → require {cognitive, semiotic} substrate; biotic → require animate substrate.
- **§6.9** — Soft warning `validate_tool_set_coupling`: `Coupling.kind == "tool_set_evolution_of"` ⟹ target must share `identity_lineage_id`.
- **§6.17** — Add `InstanceRef.promotion_candidate: bool` optional flag.
- **§6.18** — Add `class_parent_id: Optional[str]` to Machine. Required when `class_card=false` AND card is a named instance. (Already in schema_v0.1.md §3.9.)
- **§6.20** — Alias map for StateVariable.name (already in schema_v0.1.md §10).

## Items deferred (per IC.6 — v0.2)

- §6.6 — `gravitational_type` recomputation algorithm — Phase 2 work, not A.3. Schema just rejects writes.
- §6.7 — LM calibration rubric — Phase 5.
- §6.13 — `crypto_continuation` automated detection — Phase 4.
- §6.15 — Per-era `temporal_scale_factor` — defer; carried implicitly by `machine_lifespan`.
- §6.16 — Heavy/light asymmetric on CrossEraCoupling — within-card only for v0.1.
- §6.19 — ABM side-car injection — Phase 4/4.5.

## T1–T11 their-catch incorporations (already in schema_v0.1.md)

All in schema spec. No additional action — translate as-spec'd.

## D1, D3, D4, D5, D6, D16, D18, T8, T15 — user-decision items

Per A.2 resolution (2026-05-24, captured in STATUS.md A.1 log), Pydantic v2 chosen.
All other user decisions: ship what schema_v0.1.md says. v0.1 ships:
- D1: keep both kind+scalar
- D3: two scalar tep_paradigm fields (primary/secondary)
- D4: `tool_set_evolution_of` admitted in CrossEraCouplingKind enum
- D5: `causal_kind` optional on Coupling/CrossEraCoupling
- D6: `dynamics_model` optional on Machine
- D16: `class_card: bool` (not Literal)
- D18: `stories_so_far: list[str]`
- T8: `MachineSnapshot` (not MachineState)
- T15: inline per-field canon_flag (no `canon_flag_per_field: Dict` view)

## Cross-cutting conventions (IC.1–IC.6)

- IC.1 — Pydantic v2; BaseModel + `ConfigDict(extra="forbid", validate_assignment=True)`; StrEnum; Annotated+Field for ranges; `Optional[X] = None`; `@model_validator(mode="after")`.
- IC.2 — Validators for every required/conditional constraint.
- IC.3 — Round-trip integrity test required (Step 5).
- IC.4 — `schema_version: str = "v0.1"` on Machine.
- IC.5 — Test coverage: per-entity required-field test + per-enum closed-set test + cross-entity test.
- IC.6 — Defer to v0.2 when in doubt.

## v0.2 stress observations (V2.1–V2.7)

I will NOT pre-absorb. Each will likely surface during round-trip:
- V2.1 — `machine_lifespan` [100, 100_000] may bite Platform-1980 card (modern platforms ~50yr typological half-life). Workaround: use 200 with [EXTRAP] note (the *class* "joint-stock-platform" lineage spans 1602→ongoing).
- V2.2 — `Commodity` enum lacks `fauna_unit`/`biome_hectare` (Rewilding) and `silicon_wafer`/`gpu` (Platform). Workaround: omit the `commodity` field on those throughputs and flag.
- V2.3 — `ModeCode` lacks LM-native codes. Workaround: use `[TEC, ATT, MOR]` with [EXTRAP] flag.
- V2.4 — Single `phase_in_parent` for long-lived cards. Workaround: pick dominant phase, capture full trajectory in `phase_snapshots`.
- V2.5 — No `emergence_subtype` field. Workaround: stuff into `description`. Wikipedia.
- V2.6 — UUID coordination. Workaround: readable lineage cluster ids (e.g., `jsc-lineage-cluster-1602`). Already documented in schema as `str` type.
- V2.7 — Instance-to-instance lineage missing. Workaround: use `successor_of` on class typology only.

All surfaces logged in `spec-iteration-notes.md` during Step 5.
