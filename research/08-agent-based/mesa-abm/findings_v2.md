# Findings v2 — Mesa Boundary Renegotiation: Structural-Edit Ownership

**Agent**: Wave 7 / 08-agent-based / mesa-boundary-renegotiation  
**Date**: 2026-05-25  
**Extends**: `research/08-agent-based/mesa-abm/findings.md` (Wave 5; frozen)  
**Status**: Concepts only — no runnable code. Decision document for audit blocker B.  
**Canon confidence**: HIGH for Option A rationale; [EXTRAP] for LM-era tick example.

---

## 1. The Boundary Mismatch (Operational Framing)

Wave 5 (`findings.md` §"Boundary discipline rule") fixed Mesa's output contract as `update_state_variable` only: "ABM sub-models can only `update_state_variable`. They cannot propose structural graph edits." The rationale — Pearl Wave 2 Rung-1 discipline — was sound for the Venice-1500 within-era spike. ABM output is observational emergence; structural edits are causal interventions requiring do-calculus review before committing.

The project reframe changes the task. `RESEARCH_AUDIT_BRIEF.md §6.4` designates **task (a) — generate new card stubs** as the headline capability. These stubs are structural edits by definition: `<|new_machine|>` maps to Bryant's `add_machine` EditOp; `<|coupling|>` maps to `add_path`. Under Wave 5's boundary, the ABM cannot contribute to task (a) at all. This is audit blocker B.

Two resolutions exist. **Option A**: the Brander Stage 5 LLM edit agent owns ALL structural edits; Mesa's role narrows to timing-only output feeding the LLM as input context. **Option B**: Mesa gains scoped `{add_machine, add_coupling}` rights under defined boundary conditions with validation gate and rollback. Both are specified before the decision.

---

## 2. Option A — LLM-Edit-Agent Owns Structural Edits (Specification)

Under Option A, Mesa's role is **timing-only**: it generates stochastic niche-breakthrough timing distributions and feeds them to Stage 5 as structured `<|stress|>` perception log entries. Mesa's DataCollector outputs remain bounded to scalars: `niche_adoption_fraction`, `heretic_density`, `t_estimated_breakthrough`. These flow exclusively through `update_state_variable` on existing Machine nodes — unchanged from Wave 5.

When Mesa's `niche_adoption_fraction` crosses the 0.65 threshold (Geels technological-substitution pathway detection condition: `zombie_persistence_index > 0.60` AND `landscape_pressure.intensity > 0.65`), the simulation tick emits:

```
<|stress|>niche_breakthrough_imminent@machine:open-source-ai-class:
  niche_adoption_fraction=0.68, t_estimated_breakthrough=2031
<|/stress|>
```

The Stage 5 LLM edit agent receives this and the surrounding graph context, runs the composite generator policy (`framework-native-generators/findings.md §4`), and emits `<|new_machine|>` stubs with JSON satisfying `schema.py §12.1` invariants. Proposals enter `proposals/` with `lifecycle_status = stub` (not auto-merged).

Stage 5 LLM structural-emission contract:
- **Permitted**: `add_machine` (via `<|new_machine|>`), `add_path` (via `<|coupling|>`), `<|transition|>`
- **Validation gate**: every stub JSON-validated against §12.1 minimum-required fields before `proposals/` entry
- **Forbidden for ABM**: `delete_machine`, `delete_path`, `split_machine`, `merge_machines`, `reroute_path` — remain LLM-edit-agent-only and require Phase 5 explicit review

---

## 3. Option B — Mesa's Boundary Relaxes (Specification)

Under Option B, Mesa gains `{add_machine, add_coupling}` EditOps under these conditions:
- `add_machine` permitted iff: `niche_adoption_fraction > 0.65` AND `landscape_pressure.intensity > 0.65` AND proposed Machine satisfies `schema.py §12.1` hard invariants AND `lifecycle_status = stub`
- `add_coupling` permitted iff: source and target exist in graph AND `coupling_kind ∈ CrossEraCouplingKind` (not `SuccessionType`) AND `confidence ≥ 0.5` for [CANON] couplings (§12.1.7)

Validation gate: every Mesa-proposed structural edit checked against the Opus judge rubric (`opus-card-quality-judge.md §10` stub variant) before integration. Rejected edits enter quarantine; simulation rolls back to pre-ABM graph state for that proposal (per Wave 5 §"Failure mode" precedent).

Pearl d-separation impact: when Mesa adds `(M_niche → M_incumbent)` at simulation time, any existing back-door adjustment set S containing `M_incumbent`'s parents may be invalidated — the new edge creates a new back-door path for downstream causal queries referencing `M_incumbent`. Re-establishing identifiability requires do-calculus review (`pearl-causal-dag/findings.md §"reroute_path"`), which the ABM cannot perform. This review falls back to the LLM edit agent regardless — meaning Option B's validation gate still requires LLM-level semantic processing for every proposed edit.

---

## 4. Decision and Rationale

**We pick Option A** (LLM-edit-agent owns ALL structural edits). Mesa's role is timing-only.

**Argument 1 — Pearl rung discipline cannot be delegated to ABM.** Mesa operates at Rung 1 (observational emergence: P(breakthrough | adoption_cascade)). Structural edits are Rung 2: adding `M_niche → M_incumbent` removes a conditional independence assertion — Pearl's *fewer edges = more conditional independencies* principle means the new edge may open a previously d-separated back-door path into any downstream query involving `M_incumbent`. The failure is global and silent: DoWhy does not automatically re-check identifiability after `add_edge()`; cached causal estimates silently go stale. Concretely in Prime Radiant: a Mesa-proposed `trade_network → literacy` edge invalidates an existing front-door proof for `printing_press → literacy → fiscal_system` by opening the back-door path `printing_press ← trade_network → literacy`, destroying mediator isolation. A safe zone exists (edges whose source and target are both strict descendants of all intervention targets are identifiability-preserving), but enforcing it requires full DAG traversal — the Rung-2 gate only Stage 5 LLM (with full Bryant graph access) can provide. The semantic gap is separately irreducible: threshold-crossing cannot generate `CrossEraCoupling.kind = "substrate_provision"` vs. `"zombie_dependency"` without LLM semantic judgment.

**Argument 2 — Framework-native-generators already own Stage 5 structural emissions.** `framework-native-generators/findings.md §4` is explicit: the heretic-finder, bug→feature, and adjacency generators are "subroutines within Stage 5's LLM edit agent operation." Stage 5 produces `graph_diff: list[EditOp]`; the generators produce `<|new_machine|>` stubs that become `add_machine` EditOps in that diff. Option B creates a competing structural-edit pipeline at the ABM level, introducing: (a) **duplicate proposals** — both Mesa and Stage 5 LLM could propose the same niche machine per tick; (b) **conflicting edits** — Mesa proposes `add_coupling(A→B)` while LLM proposes `add_coupling(A→C)`; (c) **validation ambiguity** — if both partially validate, which wins? Option A eliminates these conflicts by design: exactly one structural-edit source per tick.

**Argument 3 — Schema compliance requires LLM-level semantic understanding.** A valid stub under `schema.py §12.1` requires: `lifecycle_status = stub`; `parent_machine ∈ {MM, DM, LM}`; `phase_in_parent ∈ {dawn, day, dusk, gramsci_gap}`; ≥1 `StateVariable` with `name ∈ CANONICAL_STATE_VARIABLE_NAMES` (51-name registry §10); ≥1 source with citation; `CrossEraCoupling.kind ∈ CrossEraCouplingKind` (not `SuccessionType` — the HF4 hard-fail). The Opus judge's most common authoring error (`§2` — "HF4: SuccessionType confused with CrossEraCouplingKind") illustrates why threshold-crossing cannot substitute for LLM semantic processing. `niche_adoption_fraction = 0.67` does not determine whether a coupling is `sublimation_coupling` or `parasitic_extraction`.

**Argument 4 — Published LLM+ABM systems confirm the "LLM-proposes, engine-disposes" pattern.** The GraphAgent-Generator (arXiv 2410.09824) makes the dominant pattern explicit: LLM agents produce text; a deterministic mapping layer extracts structural changes; the engine validates. No published system gives the ABM rule engine autonomous authority to add novel node types or edge categories at runtime. The graph rectification paper (arXiv 2510.04195) provides direct evidence: when LLMs do own structural edits autonomously, they accumulate undetectable structural inconsistencies across temporally distant steps — the fix is a rule-based correction pass, i.e., moving validation back to an engine layer. This is the empirical failure mode that Option B would reproduce at Mesa level.

---

## 5. Integration Contract with Brander Stage 5 LLM Edit Agent

### Per-Tick Data Flow

```
Per simulator step (25 Mesa ticks = 1 simulation step = 25 years):

PHASE 1 — Init: graph_state → Mesa.Model (unchanged from Wave 5 §contract)
PHASE 2 — Run: N annual Mesa ticks (internal; no external calls)
PHASE 3 — Collect: Mesa.DataCollector → update_state_variable (scalars only):
  update_state_variable(machine_id, "niche_adoption_fraction", value, wave_source="wave7_mesa_abm")
  update_state_variable(machine_id, "heretic_density", value, wave_source="wave7_mesa_abm")
  update_state_variable(machine_id, "t_estimated_breakthrough", value, wave_source="wave7_mesa_abm")
PHASE 4 — Threshold check:
  IF niche_adoption_fraction > 0.65 AND landscape_pressure.intensity > 0.65:
    emit_to_perception_log(<|stress|>niche_breakthrough_imminent@machine_id:
      {niche_adoption_fraction, landscape_pressure.intensity, t_estimated_breakthrough,
       heretic_density, world_machine_phase})
PHASE 5 — Stage 5 LLM edit agent:
  Reads: STEEPED force catalog + ABM perception log + Bryant full graph
  Runs: composite generator policy (heretic-finder → bug→feature → adjacency)
  Emits: <|new_machine|> <|coupling|> <|transition|>
  Routes: proposals/ queue (lifecycle_status=stub; not auto-merged)
```

### Primitive-Grammar Emission Contract

| Token | Owner | Constraint |
|---|---|---|
| `<|new_machine|>` | Stage 5 LLM only | JSON-validate §12.1 minimum fields before proposals/ |
| `<|coupling|>` | Stage 5 LLM only | coupling_kind ∈ CrossEraCouplingKind; source+target exist |
| `<|transition|>` | Stage 5 LLM only | year plausible given state variables |
| `<|stress|>` `<|signal|>` | Mesa → perception log | value ∈ CANONICAL_STATE_VARIABLE_NAMES; machine_id exists |
| `<|machine|>` `<|trace|>` | Stage 5 LLM only | card_id in existing graph |

### Worked Tick Example — Open-Source AI Infrastructure Emergence (DM-Day 2030 [EXTRAP])

**Setup**: Simulation year 2025. Seed: `machine:llm-platform-class` (DM-Day). State: `heretic_density = 0.09`, `landscape_pressure.intensity = 0.71`, `niche_adoption_fraction` on open-source-AI sub-machine at 0.62 (growing).

**Mesa step (ticks 2025–2030)**: Agents = AI researchers. Adoption rule: adopt open-weight release if `enforcement_cost_to_host < 0.20` AND `independent_income_route = True` (heretic-finder criteria A + C). Tick 6 (2031): `niche_adoption_fraction = 0.68`.

**PHASE 4 fires** → perception log:
`<|stress|>niche_breakthrough_imminent@machine:open-source-ai-class: niche_adoption_fraction=0.68, t_estimated_breakthrough=2031<|/stress|>`

**PHASE 5 — Stage 5 LLM edit agent**:
- Heretic-finder: Meta/Llama team identified as heretic inside `llm-platform-class` (jurisdictional gap: employment allows open release; income independent of model being closed)
- Bug→feature: DM bug `plasticity_demand > 3.5` → LM feature `capture_resistance_index` (mechanism: load_becomes_feature)
- Adjacency: ω(llm-platform-class, open-source-ai-infra) ≈ 0.40 > θ=0.30

**LLM emits** (enters proposals/ with lifecycle_status=stub):
```
<|new_machine|>{
  "id": "machine:open-source-ai-infra-class",
  "lifecycle_status": "stub", "parent_machine": "LM", "phase_in_parent": "dawn",
  "machine_type": "incorporeal",
  "cross_era_couplings": [
    {"target_card_id": "machine:llm-platform-class",
     "coupling_kind": "sublimation_coupling",
     "temporal_window": [2031, 2100], "confidence": 0.45, "canon_flag": "[EXTRAP]"}
  ],
  "state_variables": [{"name": "capture_resistance_index", "value": 0.08}],
  "sources": [{"citation": "wave7_mesa_abm + framework-native-generators §4", "confidence": 0.45}],
  "stub_flag": true
}<|/new_machine|>
<|coupling|>machine:open-source-ai-infra-class→machine:hyperscaler-cloud-platform-class:substrate_provision<|/coupling|>
```

---

## 6. Failure Modes (Option A Specific)

**ABM-timing vs. LLM-emission desynchronization**: Mesa's `t_estimated_breakthrough` is stochastic; ensemble variance is 5–15 years. The Stage 5 LLM acts on the current tick's perception log. If the timing estimate is early (2031 predicted, 2045 actual), the LLM proposes a stub 14 years early. Mitigation: proposals/ entries carry `t_estimated_breakthrough` as a field; Phase 5 smoke test validates timing against trajectory convergence before promoting from `stub` to `proposed`.

**Schema-validation failure on emitted stub**: The LLM may emit `CrossEraCoupling.kind` from `SuccessionType` instead of `CrossEraCouplingKind` (Opus judge HF4 hard-fail). `parse.py` validates the enum before proposals/ entry; invalid stubs go to quarantine log and trigger a re-prompt with the specific HF4 code.

**Perception-log overflow**: In a Gramsci Gap tick (`push_fragmentation_count > 10`), multiple niches may simultaneously cross 0.65. Stage 5 LLM receives 5+ `<|stress|>` events in one generation. Mitigation: cap perception log at 3 breakthrough events per tick; queue overflow for next tick with original tick-year annotation.

---

## 7. Composition with Existing Findings

**Wave 5 mesa-abm findings.md**: Option A preserves the Wave 5 boundary rule verbatim. What changes: Mesa's timing-only role is now explicitly framed as "input context to Stage 5 LLM." The `Mesa-to-graph data contract` (Wave 5 §Phase 1/2/3) gains PHASE 4 (threshold check → perception log) and PHASE 5 (Stage 5 LLM structural emission).

**Pearl Wave 2 (pearl-causal-dag/findings.md)**: Argument 1 cites `add_path → SCM: add_edge` and the `reroute_path` identifiability statement: "if old_target was part of a valid back-door adjustment set for downstream queries, rerouting invalidates that adjustment set — identifiability must be re-established." Option A ensures all structural edits flow through the LLM-edit-agent, which has full DAG access for do-calculus review.

**Wave 6 framework-native-generators (§4)**: The composite generator policy (heretic-finder → bug→feature → adjacency) is the structural stub generation engine at Stage 5. Option A feeds it Mesa's ABM timing signals (`niche_adoption_fraction`, `t_estimated_breakthrough`) as the `landscape_pressure.intensity` activation input. TEP-phase boost (1.25× confidence) applies after ABM threshold fires, not before.

**Wave 6 cross-era-coupling-typology (findings.md §1 + §4)**: All `<|new_machine|>` stubs must declare `CrossEraCoupling.kind ∈ {zombie_dependency, adapted_inheritance, hostile_inheritance, parasitic_extraction, substrate_provision, sublimation_coupling}`. The worked example uses `sublimation_coupling` (newer renders older obsolete without conflict) and `substrate_provision` (takes cloud compute as unquestioned given). Schema.py §12.1.7: `confidence < 0.5` on [EXTRAP] LM stubs requires `canon_flag = "[EXTRAP]"` (HF13).

**Wave 6 machine-substitution-lineage (findings.md §2)**: LM stubs that succeed DM machines declare `succession_type ∈ SuccessionType`. The Opus judge's HF4 — the most common authoring error — targets exactly the confusion between `SuccessionType` (for lineage edges on Machine) and `CrossEraCouplingKind` (for CrossEraCoupling.kind). Stage 5 LLM must keep these enums separate; `parse.py` validation enforces this before proposals/ entry.

**Geels Wave 4 (geels-multi-level-perspective/findings.md §"Pathway Typology")**: Threshold conditions for PHASE 4 emission (`niche_adoption_fraction > 0.65`, `landscape_pressure.intensity > 0.65`) correspond to the technological-substitution pathway detection criteria. Mesa generates the stochastic timing distribution for when these thresholds cross; the LLM generates the structural characterization of what emerges. This is the clean division: Mesa = WHEN; Stage 5 LLM = WHAT.

**MVP_PLAN.md §1 + §3**: `<|new_machine|>` stubs enter `proposals/` with `stub_lifecycle = "proposed"` and are not auto-merged. Phase 1 bulk card generation (Sonnet via API) is distinct from simulation-time stub generation: bulk-gen populates the initial 200–500 card corpus at Phase 1; simulation-time stubs (`proposals/`) represent the simulator's ongoing cross-era predictions at Phase 5. Option A clarifies this: bulk-gen = Sonnet at Phase 1; simulation-time stubs = Stage 5 LLM at Phase 5. Mesa is a sub-component of Phase 5, not a generator in its own right.

**schema.py §12.1**: Hard constraints on all `<|new_machine|>` stubs regardless of option: `lifecycle_status = stub`; `parent_machine ∈ Era`; `phase_in_parent ∈ Phase`; ≥1 `StateVariable.name ∈ CANONICAL_STATE_VARIABLE_NAMES` (§10, 51-name registry); ≥1 source; `gravitational_type` not authored directly (§12.1.3, derived). LM stubs: `motor = null` (§12.1.2); ≥3 `cross_era_couplings` to MM/DM machines (§12.2.2, soft warning; HF6 in judge).

---

## 8. Open Questions and Corpus Extensions

**Timing-distribution representation**: Mesa's `t_estimated_breakthrough` is a distribution mean. Proposals/ entries should carry a confidence interval (`succession_date_range: tuple[int, int]` from machine-substitution-lineage §4.4) rather than a point estimate. This is unresolved in the current schema — stub fields do not include a `t_breakthrough_range` field.

**`<|stress|>` vs. `<|signal|>` for Mesa output**: For niche breakthrough events, `<|stress|>` is semantically more accurate (threshold-crossing = pressure on the incumbent regime). For state variable updates, `<|signal|>METRIC@CARD-ID:VALUE<|/signal|>` is the right format. The current proposal uses `<|stress|>` for Phase 4 perception-log emission, but the parser (`prime_radiant/parse.py`) should be verified to route these correctly to Stage 5 context vs. the signal-claims log.

**Evidence that would alter this decision**: If a future Option B implementation achieved ≥80% schema-validity on `CrossEraCoupling.kind` from purely numerical threshold-crossing (without LLM correction), Option A may be over-engineered. The test: run Option B on the MM→DM backtest (`framework-native-generators/findings.md §5`) and compare stub validity rates. As of Wave 7, no such implementation exists.

---

## Source Index

### Read directly by this agent (required on-disk)

| Source | Notes |
|---|---|
| `WHAT_THIS_IS.md` | Project vision |
| `RESEARCH_AUDIT_BRIEF.md` | §6.4 task taxonomy; supervisor-extra blocker B |
| `MVP_PLAN.md` | §1 primitive grammar; §3 Phase 1 bulk gen; proposals/ queue |
| `research/08-agent-based/mesa-abm/findings.md` (Wave 5) | Frozen prior; Wave 5 data contract |
| `research/08-agent-based/mesa-abm/brief_v2.md` | This brief's output spec |
| `research/02-causal-substrate/pearl-causal-dag/findings.md` | Rung discipline; add_machine/add_path identifiability |
| `research/02-causal-substrate/framework-native-generators/findings.md` | Stage 5 as structural-edit owner |
| `research/01-ontology/cross-era-coupling-typology/findings.md` | CrossEraCouplingKind 6-kind enum |
| `research/01-ontology/machine-substitution-lineage/findings.md` | SuccessionType enum; lineage schema |
| `research/07-foresight-methodology/brander-deep-future/findings.md` | Stage 5 LLM edit agent specification |
| `research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` | Threshold conditions |
| `prime_radiant/schema.py` | LifecycleStatus, CrossEraCouplingKind, SuccessionType, §12.1, CANONICAL_STATE_VARIABLE_NAMES §10 |
| `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md` | HF4, stub-card variant §10 |

### Notes files written (Wave 7 new files)

| Notes file | Content |
|---|---|
| `notes/plan.md` (Wave 7 section appended) | Initial inclination A; sub-subagent plan |
| `notes/mesa-v7-boundary-notes.md` | Mesa DataCollector boundary; AgentSociety architecture |
| `notes/llm-abm-handoff-2025.md` | Sub-subagent: structural-edit ownership in AgentSociety, Project Sid, GraphAgent-Generator, graph rectification |
| `notes/pearl-structural-edit-identifiability.md` | Sub-subagent: edge-addition identifiability conditions; safe zone; DoWhy silent-mutation; concrete Prime Radiant failure case |

### Sub-subagents delegated (Wave 7)

| Sub-subagent | Deliverable | Status |
|---|---|---|
| LLM+ABM structural-edit handoff patterns 2024–2025 | `notes/llm-abm-handoff-2025.md` | COMPLETED |
| Pearl structural-edit identifiability | `notes/pearl-structural-edit-identifiability.md` | COMPLETED |

### Existing Wave 5 notes files used

`notes/agentsociety-2502.md`, `notes/project-sid-2411.md`, `notes/mesa-docs.md`
