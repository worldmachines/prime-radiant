# A3 — schema_v0.1.md grounding notes

Read end-to-end. This is the law. Key takeaways for Pydantic translation:

## Entity surface (19 entities per §2)

- **Machine** (base) with `is_place`/`is_path` discriminators gating extra fields (§7, §8)
- **MachineSnapshot, Throughput, StateVariable, Coupling, CrossEraCoupling** — embedded lists on Machine
- **InstanceRef** — embedded list on class-card Machine (`notable_instances`)
- **SourceCitation** — per-attribute provenance, embedded anywhere a `sources` field appears
- **TranslationEvent** — top-level process node (NOT in graph topology)
- **CalibrationAnchor** — top-level event node
- **CalibrationRecord** — embedded on Snapshot
- **ScalingState, PowerGeometryPosition** — Place-only sub-objects
- **ToolSetGeneration, OrganizationalForm, JurisdictionSplit, LandscapePressure** — embedded lists on Machine
- **StoryEntry** — v0.1: `list[str]` per §6.10 simplification

## Hard invariants (§12.1) — 15 rules to wire as Pydantic validators

1. `is_place` XOR `is_path` (both true → reject)
2. LM Machine: `motor` MUST be None
3. `gravitational_type` not author-settable (PageRank-derived; never accept constructor value)
4. `StateVariable.name` ∈ CANONICAL_STATE_VARIABLE_NAMES (51-name registry §10) — with alias rewrite at load
5. CrossEraCoupling target Machine's `parent_machine` ≠ source's `parent_machine` (cross-entity)
6. CrossEraCoupling `confidence < 0.5` ⟹ `canon_flag = [EXTRAP]`
7. Place: `flows_in` AND `flows_out` both non-empty (Massey identity-by-touch)
8. Path: `source_id`, `target_id`, `path_type` all required
9. `successor_of` non-empty ⟹ `identity_lineage_id` + `succession_type` + `typology_break_pattern` (≥1) + `succession_date_range` + `lineage_substrate` ALL required
10. `class_card=false` AND named instance ⟹ `class_parent_id` required
11. DAG acyclicity for lineage edges (load-time cross-card)
12. `t_active_end > t_active_start` if both set
13. `temporal_rate > 0` if set
14. CrossEraCoupling: `path_type` AND `kind` BOTH required
15. EditOp `wave_source` required (skip — EditOp not in v0.1 scope)

## Soft warnings (§12.2)

- DM card with 0 cross-era couplings to MM → warn
- LM card with <3 cross-era couplings to MM/DM → warn
- >8 cross-era couplings on one card → warn
- Lineage break with single `typology_break_pattern` (unless `output_category_replacement` alone) → warn
- `phase_snapshots` count outside [2, 4] → warn
- Linguistic-flow Throughput from Machine whose `substrate` excludes `{cognitive, semiotic}` → warn
- `Coupling.kind == "tool_set_evolution_of"` but target doesn't share `identity_lineage_id` → warn

## P29 anti-pitfall (§3.4 of brief)

`SuccessionType` (9 values §11.20) ≠ `CrossEraCouplingKind` (10 values §11.19).
Wikipedia-Opus used `substitution` (SuccessionType) where `sublimation_coupling`
(CrossEraCouplingKind) was correct.

Action: override validation error to emit P29-aware message naming both enums
explicitly. Symmetric for inverse confusion.

## Provenance contract (§12.4)

Every StateVariable, Coupling, CrossEraCoupling, MachineSnapshot, Throughput,
TranslationEvent carries: `canon_flag` (required) + `sources` (≥1, required) +
`wave_source` (required). `confidence` required on CrossEraCoupling, optional
elsewhere. Hybrid `[CANON-framing; EXTRAP-threshold]` form admitted at both
Machine and field level.

## Alias map (§10)

14 atlas-shorthand → canonical-name mappings. Implement as module-level dict;
rewrite at field_validator(mode="before") on `StateVariable.name`. Reject only
if neither canonical nor known alias.

## Enum surface

61 closed enums total (§11.1 through §11.61). All as StrEnum (Python 3.13).
Notable open vocabulary: `CouplingKindIntra` (§11.60) — open, not StrEnum.

## Schema version

Every Machine carries `schema_version: str = "v0.1"`. Migration anchor for v0.2.

## What I deliberately defer to v0.2 (per IC.6 in implementation_notes)

V2.1 (machine_lifespan semantics), V2.2 (Commodity ecological/compute values),
V2.3 (LM ModeCode codes), V2.4 (phase_in_parent trajectory), V2.5
(emergence_subtype field), V2.6 (UUID coordination), V2.7 (instance_predecessor_of).

These will surface as round-trip pain on cards 5 (Wikipedia → V2.5) and 6
(Rewilding → V2.2, V2.3). Flag in spec-iteration-notes.md, work around with
`[STUB]`/`[EXTRAP]` in v0.1.
