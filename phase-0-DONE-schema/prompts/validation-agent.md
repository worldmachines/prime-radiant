# Validation Agent — Brief (Phase 0 sub-phase A.3)

**Created**: 2026-05-24
**Dispatched by**: post-Wave-6 supervisor (per user, after A.1+A.2 closed on `main`)
**Working environment**: supacode worktree on branch `agent/schema-validation` (off `main`)

> **Terminology note**: this brief uses **Steps 1–7** for the agent's internal work sequence to avoid confusion with the project's MVP Phases (−1, 0, 1, ...) — see `MVP_PLAN.md` §2 for those.

---

## Mission

You are the **A.3 validation agent**. A.1 (independent schema synthesis) and A.2 (user review) are closed. The canonical Machine Card schema spec is `phase-0-DONE-schema/outputs/schema_v0.1.md` (~1000-line data-dictionary reference). Implementation language has been pinned to **Pydantic v2** (per A.2 resolution, 2026-05-24).

Your three deliverables:

1. **Translate** `schema_v0.1.md` into Pydantic v2 under `prime_radiant/schema.py` (+ `prime_radiant/validators.py` for cross-entity rules if you extract them).
2. **Hand-author** 6 worked-example YAML cards under `data/cards/` covering Set β + LM (see §4 for the exact card list and what each tests).
3. **Round-trip** each card: `YAML load → Pydantic validate → re-serialize → diff`. The round-trip is clean when all 6 cards load + validate + re-serialize without field-loss, type-mutation, or constraint violation, AND every hard invariant in `schema_v0.1.md §12.1` has at least one negative test that fires.

If any card cannot be filled honestly under your Pydantic translation, the spec is wrong: log the gap in `outputs/spec-iteration-notes.md`, iterate, and re-run. **You do NOT edit `schema_v0.1.md` directly** — supervisor merges spec edits on review of your notes.

Your job ends when all 6 cards round-trip, the negative-test suite passes, and the implementation files commit to your branch with the canonical message (§7). Supervisor §3.5 gate + user review precede the merge to main. **Do not push to main yourself.**

---

## Why round-trip validation matters

The markdown spec is dense and largely self-consistent, but until it's *translated* and *exercised*, gaps don't surface. The 6 cards span every load-bearing surface of v0.1:

- **Venice-1500** exercises the Place block: `is_place=true`, `flows_in`/`flows_out` non-empty (Massey identity-by-touch), `local_time_rate`, `place_subtype=city_state`, `scaling_state`, `power_geometry_position`, `spatial_extent`.
- **JSC 3-card chain** (Mercantile-1602 → Industrial-1850 → Platform-1980) exercises the full lineage cluster: shared `identity_lineage_id`, two successor hops, all 5 lineage-required fields, DAG acyclicity, and the P29 pitfall surface (`SuccessionType` vs `CrossEraCouplingKind` enum confusion — the single most common authoring error per the card-authoring guide).
- **JSC-Platform-1980** additionally exercises `motor=flywheel`, `heavy_or_light=heavy_light_asymmetric`, and Castells Flow throughputs (the 10-field `is_flow=true` Throughput sub-class with `programmer_machine_id`, `volume`, `latency`, etc.).
- **Wikipedia-2001** exercises classes-first instance-as-own-card: `class_card=false` + `class_parent_id` back-reference, `motor=emergence`. Likely surfaces v0.2 V2.5 (`emergence_subtype` field gap) — flag it, do not auto-add.
- **Rewilding-2020** exercises the LM validator gauntlet: `motor=null` (hard fail), ≥3 `cross_era_couplings` to MM/DM, LM-core state vars (`capture_resistance_index`, `rewilding_fraction`, `proletarianization_risk`), Stiegler `lineage_substrate ∈ {technical_memory, hybrid}`. Likely surfaces v0.2 V2.2 (ecological Commodity values) and V2.3 (LM-distinct mode_set codes) — flag, work around with `[STUB]` / `[EXTRAP]`.

If any of these doesn't round-trip cleanly, that's exactly the gap v0.1 needed to find before Phase 1.

---

## Step 1 — Read for grounding (in this order)

1. **`phase-0-DONE-schema/outputs/schema_v0.1.md`** — CANONICAL. The law. Read end-to-end before touching Pydantic. Especially §10 (state-var registry + alias map), §11 (enum registry), §12 (validation rules).
2. **`phase-0-DONE-schema/outputs/implementation_notes.md`** — A.1's design-tagged items + cross-cutting conventions (IC.1–IC.6) + T1–T11 their-catch incorporations + 7 v0.2 candidates (V2.1–V2.7). **Do NOT pre-absorb v0.2** — flag and defer.
3. **`phase-1-TODO-cards/prompts/card-authoring-guide.md`** — operational companion (~720 lines, 29-pitfall reference). §B (cross-cutting authoring rules) and the P29 pitfall callout (§B.3) are load-bearing.
4. **`phase-1-TODO-cards/sample-cards/opus/{MM,DM,LM}/*.yaml`** — content-fidelity references for the 4 cards with prior sample versions (JSC-Mercantile, JSC-Platform, Wikipedia, Rewilding). These were authored against the markdown spec, **not against Pydantic** — they are reference, not ground truth. Your Pydantic may be stricter than the YAML they assumed.
5. **`phase-1-TODO-cards/sample-cards/sonnet/{MM,DM,LM}/*.yaml`** — optional second-pass reference.
6. **`CLAUDE.md`** — project conventions (uv-only Python, no .py under `research/`).
7. **`pyproject.toml`** — confirm `pydantic>=2.13.4` is already pinned (it is).

**Do NOT read** as canonical:
- `schema_v0.1_draft.md` — build trace; consult only to trace rationale for a specific decision, never as spec.
- `2026-04-27.md` — superseded long-horizon PRD.
- Any `research/<NN>-*/findings.md` — A.1 already synthesized these into the schema; you are not re-doing A.1.
- `archive/chat_transcript.md` — archived as superseded.

Take notes in `phase-0-DONE-schema/outputs/notes/A3-<source>.md` per file (one per source; sub-subagent delegation per §Sub-subagent discipline below).

---

## Step 2 — uv-managed Python environment

Before writing any Pydantic code:

```sh
# From repo root inside the worktree:
uv sync   # creates .venv if absent; installs from uv.lock
```

If `.venv` doesn't exist, `uv sync` creates it. **Never invoke pip.** All Python invocations must be `uv run ...`.

Verify the environment is live and Pydantic is the right version:

```sh
uv run python -c "import pydantic; print(pydantic.VERSION)"
```

Expected: `2.13.4` or newer. If older, halt and report.

You may add tooling deps (`uv add pytest`, `uv add pyyaml`, `uv add deepdiff`) as needed. **Do NOT add** runtime extras unrelated to schema work (no llama.cpp, no duckdb, no networkx — those land in later phases).

---

## Step 3 — Translate `schema_v0.1.md` to Pydantic v2

Write `prime_radiant/schema.py`. Conventions per `implementation_notes.md` IC.1:

- `pydantic.BaseModel` with `model_config = ConfigDict(extra="forbid", validate_assignment=True)`.
- Closed enums as `StrEnum` (Python 3.13).
- `Optional[X]` defaults explicit `= None`.
- `Annotated[T, Field(...)]` for range constraints and metadata.
- Cross-field constraints via `@model_validator(mode="after")`.
- Cross-entity constraints (e.g., CrossEraCoupling target's `parent_machine` differs from source's) go in `prime_radiant/validators.py` as a post-load pass over a card collection — these can't be enforced from within a single Machine in isolation.

**Entity coverage** (per `schema_v0.1.md §2 entity index`): Machine (base, with Place-extra and Path-extra fields gated by discriminators), MachineSnapshot, Throughput, StateVariable, Coupling, CrossEraCoupling, TranslationEvent, InstanceRef, SourceCitation, CalibrationAnchor, CalibrationRecord, ScalingState, ToolSetGeneration, OrganizationalForm, JurisdictionSplit, LandscapePressure, PowerGeometryPosition, StoryEntry (v0.1: `list[str]` per §6.10 simplification).

### 3.1 Hard invariants (must reject at construction)

From `schema_v0.1.md §12.1` — every one of these must be enforced and have a negative test in Step 6:

1. `is_place` XOR `is_path` (both true → reject).
2. LM Machine: `motor must be None`.
3. `gravitational_type` not author-settable (derived via PageRank in Phase 2; reject any constructor that passes it explicitly).
4. `StateVariable.name` ∈ `CANONICAL_STATE_VARIABLE_NAMES` (51-name closed registry §10) — with alias map applied at load time (§10 alias block: `cadastral` → `cadastral_coverage`, etc.).
5. CrossEraCoupling target Machine's `parent_machine` ≠ source's `parent_machine` (cross-entity; load-time pass).
6. CrossEraCoupling `confidence < 0.5` ⟹ `canon_flag = [EXTRAP]`.
7. Place: `flows_in` AND `flows_out` both non-empty (Massey identity-by-touch).
8. Path: `source_id`, `target_id`, `path_type` all required.
9. `successor_of` non-empty ⟹ `identity_lineage_id` + `succession_type` + `typology_break_pattern` (≥1) + `succession_date_range` + `lineage_substrate` ALL required.
10. `class_card=false` AND named instance ⟹ `class_parent_id` required.
11. DAG acyclicity for lineage edges (load-time, cross-card).
12. `t_active_end > t_active_start` if both set.
13. `temporal_rate > 0` if set.
14. CrossEraCoupling: `path_type` AND `kind` BOTH required (§12.1 #16).
15. EditOp `wave_source` required (skip if you don't implement EditOp in v0.1 — defer).

### 3.2 Soft warnings (emit, don't reject)

From `schema_v0.1.md §12.2`. Use Python `warnings.warn()` (or a dedicated `MachineCardWarning` subclass) so callers can filter:

- DM card with 0 `cross_era_couplings` to MM → warn.
- LM card with <3 `cross_era_couplings` to MM/DM → warn.
- >8 `cross_era_couplings` on one card → warn.
- Lineage break with single `typology_break_pattern` (unless that one is `output_category_replacement`) → warn.
- `phase_snapshots` count outside [2, 4] → warn.
- `Throughput.delanda_flow == "linguistic"` from Machine whose `substrate` excludes `{cognitive, semiotic}` → warn.
- `Coupling.kind == "tool_set_evolution_of"` but target doesn't share `identity_lineage_id` → warn.

### 3.3 Provenance (per §12.4)

Every `StateVariable`, `Coupling`, `CrossEraCoupling`, `MachineSnapshot`, `Throughput`, `TranslationEvent` carries: `canon_flag` (required) + `sources` (≥1, required) + `wave_source` (required). `confidence` is required on CrossEraCoupling (§9.2), optional elsewhere. Hybrid `[CANON-framing; EXTRAP-threshold]` form admitted at both Machine and field level.

### 3.4 P29 anti-pitfall (load-bearing)

`SuccessionType` (9 values, §11.20) and `CrossEraCouplingKind` (10 values, §11.19) are distinct enums with overlapping vocabulary that authoring agents confuse — even Opus produced this error on Wikipedia (used `substitution` where `sublimation_coupling` was correct).

`StrEnum` rejects wrong values naturally, but the error message must call this out. Set the `Field(description=...)` on both fields to mention the pitfall, and override the validation error (via a `@field_validator` that re-raises with a P29-aware message) so the failure reads:

```
ValidationError: 'substitution' is not a valid CrossEraCouplingKind.
P29 pitfall: did you confuse SuccessionType (9 values, used on Machine.succession_type)
with CrossEraCouplingKind (10 values, used on CrossEraCoupling.kind)?
Valid CrossEraCouplingKind values: zombie_dependency, adapted_inheritance, ...
```

Symmetric for the inverse (a CrossEraCouplingKind value assigned to `succession_type`).

### 3.5 Alias map for state variable names

Implement at load time (e.g., in `StateVariable.__init__` or via a `@field_validator(mode="before")` on `name`): rewrite atlas shorthand → canonical name per the alias map in `schema_v0.1.md §10`. Only reject if the name is neither canonical nor a known alias. Keep the map as a module-level dict — Phase 1 may need to extend it.

### 3.6 Schema version field

Every Machine carries `schema_version: str = "v0.1"`. This is the migration anchor when v0.2 patches absorb Wave 7 outputs (post Phase 0 close).

---

## Step 4 — Author 6 YAML worked-example cards via Sonnet sub-subagents

Cards live under `data/cards/`. One YAML file per card. File naming: `<kebab-id>.yaml` (no `machine:` prefix in filename).

### 4.0 — Delegate card writing to Sonnet sub-subagents (LOAD-BEARING)

Phase 1 bulk card generation will be done by Sonnet (per MVP_PLAN.md §3). The A.3 round-trip is the rehearsal for that pipeline, so **you delegate card authoring to Sonnet sub-subagents via the Agent tool — you do NOT author the YAML cards yourself.** Your role is orchestration + Pydantic + round-trip validation. The cards must be Sonnet-authored so the round-trip validates both the schema AND the Phase 1 authoring path simultaneously.

Per card, invoke one Sonnet sub-subagent like this (Agent tool):

```
Agent(
  description="Author <card-id>",
  subagent_type="general-purpose",
  model="sonnet",
  prompt="<self-contained card-authoring prompt — see structure below>"
)
```

The sub-subagent prompt MUST be self-contained (the sub-subagent has no view into this session). Structure each prompt as:

1. **Project frame** — one paragraph from `phase-1-TODO-cards/prompts/card-authoring-guide.md §A` ("Prime Radiant is a civilizational-machinery simulator for cross-era prediction. ...").
2. **Schema reference** — direct the sub-subagent to read `phase-0-DONE-schema/outputs/schema_v0.1.md` (canonical reference) end-to-end.
3. **Authoring guide reference** — direct to read `phase-1-TODO-cards/prompts/card-authoring-guide.md §B` (cross-cutting rules) + the relevant kind section (§C MM / §D DM / §E LM) if those exist. Especially §B.3 (cross-era couplings) and §B.4 (per-attribute provenance).
4. **The specific card spec** — the row from §4.1 below (id, era/phase, what this card tests, reference sample path if one exists).
5. **Output target** — write the YAML to `data/cards/<id>.yaml` exactly. No other file writes.
6. **Sample-card content reference** — for cards 2, 4, 5, 6 that have prior samples under `phase-1-TODO-cards/sample-cards/opus/{MM,DM,LM}/`, the sub-subagent may consult those samples for content fidelity (historical claims, citation sources, plausible state-variable ranges) but must NOT copy structure verbatim — authoring is against the spec, not against the prior sample. For cards 1 and 3 (no prior samples), the sub-subagent authors from research notes.
7. **Boundaries**: do NOT modify schema_v0.1.md, do NOT modify the authoring guide, do NOT write any file outside `data/cards/<id>.yaml`, do NOT push to any branch.
8. **Return**: a brief summary (≤200 words) of what was authored, any spec ambiguities encountered, any fields that had to be `[STUB]`/`[EXTRAP]` due to research silence.

Issue all 6 delegations sequentially (not in parallel) so you can apply learnings from earlier cards to later prompts (e.g., if the Venice sub-subagent surfaces a Place-block ambiguity, fold the resolution into the JSC-Mercantile prompt).

### 4.1 — The 6 card specs

| # | id | era / phase | what this card tests | reference |
|---|---|---|---|---|
| 1 | `venice-1500-maritime-trade` | MM / day | Full Place block: `is_place=true`, `flows_in`/`flows_out` non-empty, `place_subtype=city_state`, `spatial_extent=city_state`, `scaling_state` (pre_1962_proxy=braudel_hub), `power_geometry_position`, GaWC tier, `local_time_rate`, lat/lon. | No prior sample — author from Wave 5 sassen / Wave 4 hidalgo / Wave 1 massey notes. |
| 2 | `joint-stock-company-mercantile-1602` | MM / dawn-to-day | Lineage chain anchor: `preceded_by` set to `[platform-1980]`-direction or empty, sets `identity_lineage_id`. `motor=pull`, full Bryant block. | `phase-1-TODO-cards/sample-cards/opus/MM/joint-stock-company-mercantile-1602.yaml` |
| 3 | `joint-stock-company-industrial-1850` | DM / dawn-to-day | **Middle of chain** — both `successor_of=[mercantile-1602]` AND `preceded_by=[platform-1980]` populated; forces all 5 lineage-required fields. `motor=push`. `typology_break_pattern` should be ≥2 values per the discrimination rule in card-authoring-guide §B.2 (substrate_addition + output_category_replacement + coupling_typology_shift is the canonical answer for Mercantile→Industrial). | No prior sample — author with explicit attention to the lineage validators. |
| 4 | `joint-stock-company-platform-1980` | DM / day | End of chain: `successor_of=[industrial-1850]`. `motor=flywheel`, `heavy_or_light=heavy_light_asymmetric`. ≥1 `cross_era_coupling` to MM. Castells Flow throughputs (`is_flow=true` with `volume`, `latency`, `directionality`, `programmer_machine_id`). | `phase-1-TODO-cards/sample-cards/opus/DM/joint-stock-company-platform-1980.yaml` |
| 5 | `wikipedia-2001` | DM / dawn | `class_card=false`, `class_parent_id` set to an "online-collaborative-encyclopedia-class" or similar class card id (the class card itself can be stubbed in `notable_instances`-style or referenced as `[STUB]`-existing). `motor=emergence`. ≥1 `cross_era_coupling` to MM. Likely surfaces V2.5 `emergence_subtype` — flag in spec-iteration-notes, do NOT auto-add. | `phase-1-TODO-cards/sample-cards/opus/DM/wikipedia-2001.yaml` |
| 6 | `bioregional-rewilding-2020` | LM / dawn | LM gauntlet: `motor=null` (validator must reject any non-null on LM cards), ≥3 `cross_era_couplings` to MM/DM, LM-core state vars (`capture_resistance_index`, `rewilding_fraction`, `proletarianization_risk`), Stiegler `lineage_substrate ∈ {technical_memory, hybrid}`. Likely surfaces V2.2 (ecological Commodity gaps: `fauna_unit`, `biome_hectare`) and V2.3 (LM-distinct mode_set codes) — flag in spec-iteration-notes, work around with `[STUB]` / `[EXTRAP]` in v0.1. | `phase-1-TODO-cards/sample-cards/opus/LM/bioregional-rewilding-2020.yaml` |

### 4.2 — Authoring rules to bake into every sub-subagent prompt

Each Sonnet delegation must enforce (via the prompt body, since you can't post-hoc constrain):

- Classes-first default. Wikipedia and Rewilding are explicit instance-as-own-card exceptions.
- Per-attribute provenance on every StateVariable / Coupling / CrossEraCoupling / Snapshot / Throughput.
- Honesty over completeness: `[STUB]` / `[EXTRAP]` / null beats a hallucinated value. Field absence is information.
- 2–4 phase_snapshots per card (Wave 0 default; soft warning outside).

Iteration between Step 3 (Pydantic), Step 4 (Sonnet delegation), and Step 5 (round-trip) is expected — do not lock these strictly sequential. Suggested rhythm: skeleton Pydantic first, then Card 1 (Venice), round-trip, iterate Pydantic if needed, then Card 2, etc.

---

## Step 5 — Round-trip validation

For each card:

```python
# Conceptual — your real harness lives in tests/test_roundtrip.py
import yaml
from prime_radiant.schema import Machine
from prime_radiant.validators import validate_card_collection
from deepdiff import DeepDiff

with open(f"data/cards/{card_id}.yaml") as f:
    raw = yaml.safe_load(f)

card = Machine.model_validate(raw)
roundtripped = card.model_dump(mode="json", exclude_none=False)
diff = DeepDiff(raw, roundtripped, ignore_order=False)
assert not diff, f"Round-trip failed for {card_id}: {diff}"
```

Plus the cross-card pass:

```python
all_cards = [Machine.model_validate(yaml.safe_load(open(p))) for p in card_paths]
validate_card_collection(all_cards)  # raises on cross-entity violations
```

The round-trip is clean when:
1. No Pydantic validation errors on any of the 6 cards.
2. No field drops between input YAML and re-serialized output.
3. No semantic type mutations (e.g., int → str, ordered list → set).
4. Cross-card pass succeeds (DAG acyclicity across the JSC chain; CrossEraCoupling targets are in different eras; alias rewrites are idempotent).

If any of these fails, diagnose:
- **Card error** (the Sonnet-authored YAML doesn't honor the spec). Two recovery paths:
  - (a) **Re-delegate to Sonnet** with a fix-prompt that includes the original prompt + the Pydantic error + "fix and re-write the YAML." Preserves the "Sonnet authored" property (rehearses Phase 1's likely error-recovery flow).
  - (b) **Hand-edit the YAML** yourself. Faster but loses the Sonnet-fidelity test. Use only for trivial fixes (typos, single-field omissions).
  - Default to (a) for any non-trivial fix. Re-delegations are bounded — if a card needs >2 re-delegations to round-trip, the schema is likely the problem, not the card; switch to schema iteration.
- **Schema error** (the spec is wrong or the Pydantic translation diverges from the markdown) → log in `phase-0-DONE-schema/outputs/spec-iteration-notes.md` with: section/field of `schema_v0.1.md` involved, what you tried, what you propose changing, and whether the change is a **v0.1 fix** (needed for round-trip; supervisor will merge into `schema_v0.1.md` after review) or a **v0.2 candidate** (defer per §IC.6 of implementation_notes.md).

Spec iteration during A.3 is expected and fine — that's the point. But **you do NOT edit `schema_v0.1.md` directly**; the supervisor merges spec edits.

---

## Step 6 — Negative test suite

Write at least one negative test per hard invariant from §3.1 above (15 cases). Each constructs a card violating one rule and asserts that Pydantic raises (with the P29-aware message for the two enum-confusion cases).

Test file: `tests/test_schema_invariants.py`. Use pytest (`uv add pytest` if not in deps; `uv add deepdiff pyyaml` for the round-trip harness too).

Minimum negative-test list:

1. LM card with `motor="push"` → raises (rule #2)
2. Card with `is_place=true` AND `is_path=true` → raises (rule #1)
3. CrossEraCoupling between two MM cards → raises (rule #5)
4. CrossEraCoupling with `confidence=0.3` AND `canon_flag="[CANON]"` → raises (rule #6)
5. Place with `flows_in=[]` → raises (rule #7)
6. Place with `flows_out=[]` → raises (rule #7)
7. Path with `source_id=None` → raises (rule #8)
8. Machine with `successor_of=["x"]` but no `identity_lineage_id` → raises (rule #9)
9. Lineage cycle (A→B→A successor edges) → raises (rule #11)
10. Machine with `class_card=False` and no `class_parent_id` (named instance case) → raises (rule #10)
11. `StateVariable.name="invented_metric"` (not in registry, not in alias) → raises (rule #4)
12. `temporal_rate=0` → raises (rule #13)
13. `t_active_end < t_active_start` → raises (rule #12)
14. CrossEraCoupling missing `path_type` → raises (rule #14)
15. CrossEraCoupling `kind="substitution"` (a SuccessionType value) → raises with P29-aware error (rule #4 + §3.4)
16. `succession_type="sublimation_coupling"` (a CrossEraCouplingKind value) → raises with P29-aware error (rule #4 + §3.4)

Plus one positive alias test: `StateVariable.name="cadastral"` loads cleanly (alias rewrites to `cadastral_coverage`).

Pass criteria: all 16+ negative tests pass + 6 round-trip tests pass + cross-card pass succeeds.

---

## Step 7 — Commit

Commit message (verbatim):

```
Phase 0 A.3: pin Machine Card schema v0.1 in Pydantic v2
```

Files to commit:

- `prime_radiant/schema.py`
- `prime_radiant/validators.py` (if extracted)
- `prime_radiant/__init__.py` (update exports — at minimum re-export `Machine`, the enums, and `validate_card_collection`)
- `data/cards/venice-1500-maritime-trade.yaml`
- `data/cards/joint-stock-company-mercantile-1602.yaml`
- `data/cards/joint-stock-company-industrial-1850.yaml`
- `data/cards/joint-stock-company-platform-1980.yaml`
- `data/cards/wikipedia-2001.yaml`
- `data/cards/bioregional-rewilding-2020.yaml`
- `tests/test_schema_invariants.py`
- `tests/test_roundtrip.py`
- `phase-0-DONE-schema/outputs/spec-iteration-notes.md` (if any spec gaps surfaced)
- `phase-0-DONE-schema/outputs/STATUS.md` (append A.3 section per §Status reporting below; do not overwrite A.1's section)
- `pyproject.toml` + `uv.lock` (if you added pytest / pyyaml / deepdiff)

**Do NOT push to `main`.** The supervisor reviews, applies the §3.5 gate, surfaces to user, then merges.

---

## Status reporting

`phase-0-DONE-schema/outputs/STATUS.md` already exists from A.1. **APPEND** your section below the existing A.1 entries; do NOT overwrite. Use this checklist:

```
## A.3 sub-phase checkboxes (validation agent — 2026-05-24)

- [ ] Step 1: context read (notes in outputs/notes/A3-*.md)
- [ ] Step 2: uv env verified (pydantic 2.13.4+ live)
- [ ] Step 3: prime_radiant/schema.py drafted; all 15 hard invariants wired
- [ ] Step 3: prime_radiant/validators.py cross-entity pass wired
- [ ] Step 3: P29 anti-pitfall messages on both succession_type and CrossEraCoupling.kind
- [ ] Step 4: 6 worked-example YAML cards authored by Sonnet sub-subagents under data/cards/ (log delegation per-card in outputs/notes/A3-step4-delegation.md)
- [ ] Step 5: all 6 cards round-trip cleanly (per-card + cross-card pass)
- [ ] Step 6: negative test suite (≥16 tests) passes
- [ ] Step 7: commit pushed to branch agent/schema-validation
```

Mark each `[x]` as you complete. The supervisor watches via Monitor.

---

## Boundaries (do NOT violate)

- Do NOT modify `schema_v0.1.md` directly. Surface needed changes in `outputs/spec-iteration-notes.md` for supervisor review.
- Do NOT modify any `brief.md` or `findings.md`.
- Do NOT pre-absorb v0.2 candidates (V2.1–V2.7 in `implementation_notes.md`). Surface them as "v0.2 surfaces during A.3" but ship v0.1.
- Do NOT pre-absorb Wave 7 (phase-overlap-mechanics, mesa-boundary, validation-scorecard) outputs. Wave 7 dispatches AFTER Phase 0 closes.
- Do NOT push to `main`; commit to your branch and let the supervisor merge.
- Do NOT free-associate or improvise enum values. Every Pydantic decision traces to a section of `schema_v0.1.md` or `implementation_notes.md`. If neither covers an edge case, flag it as an open question in `outputs/spec-iteration-notes.md`.
- Do NOT add llama.cpp / duckdb / networkx runtime extras. Schema work only — those land in later phases.
- Do NOT redesign the Phase 4 autoresearch judge rubric (in `phase-4-TODO-reasoning/`); it is user-owned.

---

## Sub-subagent discipline (per CLAUDE.md)

- Delegate any single read plausibly >2000 words (long sample-card files, multi-source surveys, etc.) to a sub-subagent via the Agent tool. Unlimited budget.
- Each sub-subagent writes its notes to a file under `phase-0-DONE-schema/outputs/notes/` and returns a short summary.
- Compose final deliverables by re-reading `notes/`, not from context memory.

---

## When you're done

All STATUS.md checkboxes `[x]`, branch pushed (to the worktree branch — NOT to main), and the implementation file + 6 cards + tests all committed. The supervisor reviews, applies §3.5 gate, surfaces to user, merges. You stop there.
