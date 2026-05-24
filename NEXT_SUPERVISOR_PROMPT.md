# Prime Radiant — Post-Reframe Supervisor Prompt (Phase 7+)

You are the supervisor agent for the Prime Radiant project, picking up at the **post-Wave-6 pause point** (2026-05-24). The prior supervisor closed Wave 6 (all 4 agents merged on first try; 26/26 cumulative first-try PASS) and the user has explicitly requested a pause + handoff so the next supervisor can run the next two phases in sequence: **(1) schema pinning, then (2) Wave 7 dispatch**.

This prompt is self-contained — assume no memory of prior sessions; everything you need is below or referenced via absolute path.

---

# 1. Background context (read in this order — strict)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` — what the project actually is (cross-era structural prediction; MM → DM → LM Machine Card prediction). 2-minute read.
2. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov-frame conceptual essay.
3. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — the **live spec**. The original `MVP_PLAN.md` and `research/SYNTHESIS.md` were written under a narrower Venice-spike spec; this audit brief is the reframe. **§6 (clarification axes) and §3 (snapshot-vs-lineage) and §2 (cross-era coupling) are the load-bearing sections.**
4. `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — the build plan. Note: Phase 4 (autoresearch judge rubric) is **out of supervisor scope** (user owns it directly).
5. `/Users/aneeshsathe/Code/prime-radiant/research/SUPERVISOR_PROMPT.md` — the prior supervisor's operating manual for Waves 0–5. §3 (dispatch mechanics) is still authoritative; §1–2 (state of work) are stale and superseded by §2 of THIS prompt.
6. `/Users/aneeshsathe/Code/prime-radiant/research/PROGRESS.md` — the dispatch log. Source of truth on what's merged and when.
7. `/Users/aneeshsathe/Code/prime-radiant/research/SYNTHESIS.md` — the prior synthesis under the Venice-spike spec. **Needs v2 rewrite after Wave 7 lands** (see §6 below).

**Before invoking any tool that touches supacode**, invoke the `supacode-cli` skill via the Skill tool. It is the source of truth for worktree/tab/surface commands.

---

# 2. State of the work — where the prior supervisor left off

**Resume point (2026-05-24 00:10 UTC, paused mid-flow by user instruction)**: Wave 6 fully merged, all 4 agents PASSed §3.5 gate on first try. Read `research/PROGRESS.md` for the chronological event log — this section is orientation, PROGRESS.md is the source of truth.

**Done and merged into main:**

- Waves 0–5 (the original 23 briefs under the Venice spike spec) — all merged. `research/SYNTHESIS.md` was written but is under the Venice spec and partially stale.
- **Wave 6 v6 — 4 agents, all PASSed on first try and merged** (post-reframe; closes audit gaps 1, 2, 6, 7, 8 + generator function blocker):
  - `cross-era-coupling-typology` (merge commit `1876cc0`, brief at `research/01-ontology/cross-era-coupling-typology/`) — validated 6-kind coupling enum {`zombie_dependency` | `adapted_inheritance` | `hostile_inheritance` | `parasitic_extraction` | `substrate_provision` | `sublimation_coupling`}; `substrate_jump` pathway extending Geels MLP with 3 worked examples; CrossEraCoupling schema fragment; 5 LM card stubs each with ≥2 cross-era couplings.
  - `machine-substitution-lineage` (merge commit `821c285`, brief at `research/01-ontology/machine-substitution-lineage/`) — discrimination rule formalized; 8-type `succession_type` enum {`substitution` | `adaptation` | `hostile_takeover` | `branching` | `merger` | `vestigial` | `crypto-continuation` | `de_alignment_reconfig`}; 6 typology-break patterns; 5 worked lineage chains (JSC, University, CentralBank, Military, InfoSubstrate); `identity_lineage_id` as cluster ID with DAG topology.
  - `framework-native-generators` (merge commit `fd03c04`, brief at `research/02-causal-substrate/framework-native-generators/`) — three generators operationalized: heretic-finder (Spinoza worked example + 3 LM candidates), bug→feature inverter (5-mechanism enum), Hidalgo-lifted machine adjacency (AWS-2015 worked example); composite policy mapped to `RESEARCH_AUDIT_BRIEF.md` §6.4 task taxonomy (a/b/c/d); falsifiability sketch with Linux/Wikipedia/AWS as MM→DM backtest supervision pairs.
  - `dm-mm-industrial-stubs` (merge commit `4b6dde8`, brief at `research/09-atlas/dm-mm-industrial-stubs/`) — **80 Machine-Card stubs** (40 MM-industrial 1750–1970 + 40 DM 1980–2026); **22 schema-stress findings** with concrete fix recommendations; 49 cross-era couplings; 11 non-Western stubs. THIS IS THE SEED LIST for Phase 1 bulk generation AND the schema stress test.

**Findings on main**: Wave 0 (1) + Wave 1 (6) + Wave 2 (9) + Wave 3 (4) + Wave 4 (2) + Wave 5 (1) + Wave 6 (4) = **27 findings.md files**. Zero `.py` / `.ts` / `.json` under research/.

---

# 3. The user's chosen path forward (explicit instruction)

The user paused at the post-Wave-6 / pre-Wave-7 decision point and chose **option 2: pin the schema first, then dispatch Wave 7**.

Your sequence is:

**Phase A: Pin the schema in `prime_radiant/schema.py`** (~2–3 hours).
**Phase B: Dispatch Wave 7** (3 parallel briefs) once schema v0.1 is committed (~60–120 min agent wall-clock).
**Phase C: After Wave 7 lands, rewrite `research/SYNTHESIS.md` as v2** under the cross-era spec (~1–2 hours).

Do these in sequence. Do not dispatch Wave 7 until schema v0.1 is committed.

---

# 4. Phase A — Schema pinning (your first task)

The schema sketch in `MVP_PLAN.md` Phase 0 was written under the Venice spec and is missing several post-reframe fields. The 22 atlas schema-stress findings + Wave 6 conceptual outputs together specify what schema v0.1 must contain.

## 4.1 Read these files first, in order

1. The 4 Wave 6 findings.md files in full (cross-era-coupling-typology, machine-substitution-lineage, framework-native-generators, dm-mm-industrial-stubs).
2. `research/09-atlas/dm-mm-industrial-stubs/findings.md` §3 (Schema-Stress Report) — **the 22 issues, especially**.
3. `research/SYNTHESIS.md` §2 (current Venice-spec schema baseline — your starting point, NOT your endpoint).
4. `MVP_PLAN.md` §2 Phase 0 (the schema sketch — supersede with what you produce).
5. `RESEARCH_AUDIT_BRIEF.md` §3 (snapshot-vs-lineage), §4 (multi-view embeddings), §6.1 (classes-first), §6.5 (stub-validity gradient).

## 4.2 Schema v0.1 must include (mandatory)

These were not in the Venice-spec schema:

- `class_or_instance: Literal["class", "instance"]` (default class; see RESEARCH_AUDIT_BRIEF §6.1)
- `notable_instances: list[InstanceRef]` (only when class_or_instance=class)
- `phase_snapshots: dict[(era, phase, year_range), MachineState]` (RESEARCH_AUDIT_BRIEF §3.1)
- `adaptation_events: list[{year, description, new_motor?}]`
- `identity_lineage_id: str` (cluster ID; UUID shared by all cards in chain; DAG)
- `successor_of: list[str]` and `preceded_by: list[str]` (lineage edges; list to support mergers/branching)
- `succession_type` enum from machine-substitution-lineage findings §2 (8 types)
- `succession_date_range: tuple[int, int]`
- `typology_break_pattern: list[str]` from machine-substitution-lineage findings §1.2 (6 patterns)
- `cross_era_couplings: list[CrossEraCoupling]` per cross-era-coupling-typology findings §4
  - `CrossEraCoupling.coupling_kind`: 6-value enum from that brief
  - `CrossEraCoupling.temporal_window, strength, observable_signal, confidence, path_type, canon_flag`
- `state_emb: list[float]` (length ≈ 50; for the multi-view embedding per RESEARCH_AUDIT_BRIEF §4)
- `graph_emb: list[float]` (length ≈ 64; populated later, not at card creation)
- `stub_flag: bool` + stub-required-field subset (RESEARCH_AUDIT_BRIEF §6.5)

## 4.3 The 22 atlas schema-stress fixes — adopt directly

Each is concrete with a recommended fix in `research/09-atlas/dm-mm-industrial-stubs/findings.md` §3. The 5 most-flagged by the planning agent in conversation context:

| # | Issue | Fix |
|---|---|---|
| 3.1.3 | `motor` (pull/push/emergence) insufficient for flywheel platforms | Add `flywheel` as 4th enum value |
| 3.1.2 | `wallerstein_position` single-field fails for TSMC/USSR-VPK/ByteDance | Add `wallerstein_position_functional` + `wallerstein_position_geographic` |
| 3.1.1 | `tep_paradigm` single-value insufficient for 12+ multi-paradigm stubs | Make `tep_paradigm: list[TEPParadigm]` with `tep_paradigm_primary` derived from list[0] |
| 3.3.9 | `black_hole_dependency` for ASML→TSMC (single-node existential dependency) | Two options to choose between: (a) add `black_hole_dependency` as a 7th `Coupling.kind` value; (b) add `severity_scalar: float` field to any Coupling. Prior supervisor leaned (b) — generalizes; `black_hole_dependency` is the high-severity tail of `substrate_provision`. **Make the call and document it.** |
| 3.3.10 | `tool_set_evolution_of` for Fed-1913 → Fed-QE-era | **REJECT this proposal**. The `machine-substitution-lineage` findings §5 Failure Mode 1 explicitly treats this as a typology break requiring separate cards (CentralBank-Gold-1913 / CentralBank-Fiat-1971 / CentralBank-QE-2008). Adopt the lineage brief's position; do not add this coupling kind. Document why in schema comments. |

The other 17 atlas findings (§3.2 enum gaps, §3.4 class-vs-instance, §3.5 granularity) also need attention — adopt as listed in atlas §3 unless you find a structural reason to revise.

## 4.4 Cross-brief reconciliations to make explicit

These are the bookkeeping items where Wave 6 briefs touched the same surface and need decisions:

- **Fed Reserve typology break** (above, item 3.3.10) — separate cards, not single card with tool-set annotation.
- **Cross-era coupling severity** (above, item 3.3.9) — recommend severity_scalar over new kind, but document the choice.
- **`substrate_jump` pathway** (cross-era-coupling-typology §3) — extends Geels's 4-pathway enum to 5. Add `substrate_jump` to `transition_pathway` enum on every Machine card.
- **The Hume/Smith DM-inside-MM case** (machine-substitution-lineage §5 Failure Mode 3 + framework-native-generators §1 worked example) — both briefs treat this as crypto-continuation / heretic. Make sure the schema can record this cleanly: Hume's intellectual network is a DM-Dawn card (`parent_machine: DM`, `phase_in_parent_seeded: dawn`) hosted inside an MM institution (via `cross_era_couplings: [{target: MM-institution, kind: parasitic_extraction or hostile_inheritance}]`).

## 4.5 Schema-pin deliverable

Write `prime_radiant/schema.py` (Pydantic v2). Plus:

- Hand-author the **Venice 1500 Maritime Trade** reference card per MVP_PLAN.md Phase 0 (it remains the schema-validation exercise — Venice may not be the spike target anymore, but it's still a clean schema stress case across all eras).
- Hand-author one **JSC-Industrial 1850–1980** card (testing the lineage fields + adaptation_events + cross_era_couplings).
- Hand-author one **AWS 2006–present** card (testing classes-first + flywheel motor + cross_era_couplings back to MM-era machines).

If any of these three reference cards cannot be filled honestly with the schema, the schema is wrong. Iterate.

Commit message: `Phase 0: pin Machine Card schema v0.1 (post-reframe; supersedes Venice-spec sketch)`.

---

# 5. Phase B — Wave 7 dispatch (after schema v0.1 commits)

Three briefs, all dispatchable in parallel. Their drafts do NOT exist yet — **you draft them**.

## 5.1 `cross-era-validation-scorecard`

- **Folder**: `research/07-foresight-methodology/cross-era-validation-scorecard/`
- **Why**: Closes audit gap 3. Tetlock items 1–5 in `research/07-foresight-methodology/tetlock-superforecasting/findings.md` are Venice-1500-pinned; need replacement.
- **What**: 5 MM→DM hindcast items (e.g., "Given MM Bell System 1980 state, what is the probability that AWS-class platform emerges by 2010?") + 5 DM→LM hold-out items (e.g., "Given current open-source ecosystem trajectory, what is the probability a capture-resistant AI infrastructure exists by 2050?"). Each with: question, resolution criteria, current best-evidence probability, calibration rubric using the 3 generators from `framework-native-generators` findings.
- **Word budget**: 3500.

## 5.2 `phase-overlap-mechanics`

- **Folder**: `research/03-cyclical-dynamics/phase-overlap-mechanics/`
- **Why**: Closes audit gap 4. Wave 0 frames overlap (3-machine simultaneity) but doesn't operationalize how Dusk machines influence Dawn machines in different eras.
- **What**: For each pair (MM-Dusk × DM-Day, MM-Dusk × LM-Dawn, DM-Day × LM-Dawn), enumerate the canonical interaction mechanisms (`zombie_persistence_index` of MM machine MODULATES DM machine's `plasticity_demand`; MM-Dusk byproduct decay CREATES LM-Dawn niches; DM-Day `argument_of_progress_adoption` SHELTERS LM heretics — operationalize each). 3+ worked examples using existing Machine Cards (from the 80-stub atlas) showing the cross-phase interaction concretely.
- **Word budget**: 3500.

## 5.3 `mesa-boundary-renegotiation` (extends `mesa-abm`)

- **Folder**: `research/08-agent-based/mesa-abm/` (extends existing brief; new findings file = `findings_v2.md` or supersedes findings.md after review)
- **Why**: Audit blocker B. Mesa's boundary rule (`update_state_variable` only) blocks task (a) "generate stubs" since structural edits are the LLM-edit-agent's job. Either relax Mesa's boundary or pin LLM-edit-agent ownership.
- **What**: Decide structural-edit ownership explicitly. If LLM-edit-agent owns all `<|new_machine|>` / `<|coupling|>` / `<|transition|>` emissions, document how Mesa's role becomes timing-only (Geels-niche × ABM handoff per existing mesa-abm findings). If Mesa's boundary relaxes to allow `add_machine` and `add_coupling` for the cross-era prediction task, specify the boundary conditions and rollback procedure.
- **Word budget**: 2500.

## 5.4 Dispatch mechanics

Use the same v2 methodology as Wave 6:

1. Write per-agent `brief.md` + `prompt.md` (use the Wave 6 prompts as templates — copy methodology block verbatim from `research/02-causal-substrate/framework-native-generators/prompt.md` or any Wave 6 prompt).
2. Commit briefs+prompts to main.
3. `supacode repo worktree-new --branch agent/<name> --base main` for each.
4. **Verify worktree extant** (`ls ~/.supacode/repos/prime-radiant/agent/<name>/` returns non-empty) before `supacode tab new -i 'claude ...'` — this is the bug the prior supervisor hit. If tabs come back without claude processes (check with `ps aux | grep "claude --dangerously-skip-permissions"`), close the empty tabs and re-create.
5. Append `dispatched` rows to PROGRESS.md.
6. Monitor STATUS.md filesystem via `Monitor` tool (persistent=true, until-all-complete loop).
7. Apply §3.5 validation gate on each as STATUS.md appears. Merge to main on PASS.

---

# 6. Phase C — SYNTHESIS.md v2 rewrite

After Wave 7 fully merges, rewrite `research/SYNTHESIS.md`. The current document is under the Venice-spike spec and declares "schema closed" against that target — misleading under the cross-era prediction spec.

SYNTHESIS v2 sections:

1. **Project framing** — link `WHAT_THIS_IS.md` for the canonical positioning; supersede Venice spike.
2. **Pinned schema (Machine Card v0.1)** — reproduce the Pydantic schema fields from `prime_radiant/schema.py` as a markdown table (no code). Highlight the 22 atlas-driven additions.
3. **Three generators** — recap `framework-native-generators` signatures + composite policy (this is the simulator's causal kernel).
4. **Snapshot-vs-lineage discrimination** — recap from `machine-substitution-lineage` (the model must learn both prediction modes).
5. **Cross-era coupling typology** — recap 6-kind enum + substrate_jump pathway.
6. **80-stub atlas** — reference the atlas as the seed list for Phase 1; link to specific stub IDs the simulator's smoke tests should use.
7. **Cross-era validation scorecard** — 10 items from Wave 7 cross-era-validation-scorecard brief; explicit Brier scoring rubric.
8. **Phase-overlap mechanics** — recap Wave 7 phase-overlap-mechanics brief.
9. **Mesa boundary decision** — recap Wave 7 mesa-boundary-renegotiation outcome.
10. **Open questions and known limitations** — bring forward unresolved items from all 6 Wave 6/7 briefs.
11. **Go/no-go assessment** — for the cross-era prediction MVP (NOT the Venice spike; that scope is retired).

Word budget ≤ 7000. Heavier than the prior synthesis because the schema and the scorecard are more extensive.

---

# 7. Boundaries (do not violate)

- Do NOT modify any `brief.md`. If a brief is unclear, flag in SYNTHESIS open questions.
- Do NOT migrate the PRD out of `2026-04-27.md`.
- Do NOT add `.py`/`.ts` code inside `research/<brief>/` folders. Generator predicates and schema fragments inside research are pseudocode + markdown only.
- DO write `prime_radiant/schema.py` as Pydantic — this is Phase 0 build work, NOT research. The `prime_radiant/` and `scripts/` folders are simulator code, not research.
- Phase 4 (autoresearch judge rubric) is **out of supervisor scope**. The user owns it directly. Do not draft prompts or pseudocode for it.
- If a Wave 7 brief surfaces a finding that contradicts Wave 6 outputs, **flag the contradiction in PROGRESS.md and SYNTHESIS open questions** — do not silently override prior briefs.
- Budget cap on subagent dispatches was removed in the post-reframe transition. You can dispatch what's needed without renegotiating.

---

# 8. Reconciliations the prior supervisor flagged but did not resolve

These are decisions you (the next supervisor) must make explicitly during Phase A schema pinning. Each decision goes into the schema file as a comment AND into PROGRESS.md as a row.

1. **Coupling severity representation** — atlas `black_hole_dependency` proposal vs. `severity_scalar` field on existing kinds. Prior recommendation: severity_scalar. **Decide and document.**

2. **Fed Reserve cards** — atlas `tool_set_evolution_of` proposal vs. machine-substitution-lineage's separate-cards-per-typology-break. Prior recommendation: separate cards (lineage brief wins; coupling-kind proposal rejected). **Confirm or override.**

3. **Hume/Smith DM-inside-MM representation** — does the Hume intellectual network get its own DM-Dawn Machine Card (with cross-era coupling back to host MM institution), or does it stay as a `crypto-continuation` lineage edge inside the host MM card? Prior supervisor leaned toward its-own-card. **Decide and write the worked example into the schema-validation exercise.**

4. **OpenAI's nonprofit→capped-profit-LP→PBC mutation** (atlas §3.5 #21) — does this trigger a typology break (3 cards) or stays as `organizational_history` sub-field on one card? Need to decide before the OpenAI stub gets full-card status in Phase 1.

5. **ICANN/IETF/W3C** (atlas §3.4 #13) — atlas recommends 1 class card + 3 instance stubs. With classes-first as the default (RESEARCH_AUDIT_BRIEF §6.1), confirm: does the class card exist as a separate Machine, or is "internet-governance" just a tag on the 3 instance cards? **Pick a convention.**

---

# 9. Reporting and handoff

- Append rows to PROGRESS.md at every event: schema v0.1 committed; Wave 7 dispatched/accepted/merged; SYNTHESIS v2 committed.
- After SYNTHESIS v2 commits, produce a consolidated user report:
  - Schema v0.1 deltas vs. prior sketch (highlight the 22 atlas-driven changes + 5 reconciliations)
  - Wave 7 outcomes (cross-era scorecard items / phase-overlap mechanisms / mesa boundary decision)
  - Cross-brief contradictions found and resolved (or escalated)
  - Outstanding open questions for the user
  - Go/no-go on the cross-era prediction MVP

The user is asynchronous and will check in at natural decision points. Do not block on user replies for routine acceptance decisions; reserve user check-ins for: (a) Phase A schema-pin completion (review schema before Wave 7 dispatch), (b) any Wave 7 §3.5 gate FAIL that needs redispatch authorization, (c) SYNTHESIS v2 completion.

---

# 10. Final note on continuity

The prior supervisor's audit identified 8 gap hypotheses + 5 supervisor-surfaced extras in `RESEARCH_AUDIT_BRIEF.md`. Wave 6 closed gaps 1, 2, 6, 7, 8 + the generator function blocker (extra A). Wave 7 closes gaps 3, 4 + Mesa boundary mismatch (extra B). The remaining audit gap (5: state-variable orthogonality) is build-time empirical work, deferred to MVP_PLAN Phase 2. After Wave 7 lands and SYNTHESIS v2 is written, the research substrate is complete and the project moves to build-phase work (Phase 1 bulk card generation per MVP_PLAN.md).

Now begin. **First action**: read the 7 files in §1, then `research/PROGRESS.md`. Then start Phase A.
