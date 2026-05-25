# Phase −1 (residual) — Consume background research

**MVP phase**: −1 (per `MVP_PLAN.md` §2 "Phase −1 — Consume background research")
**Position in plan**: Mostly complete. Waves 0–6 closed (27 `findings.md` files on main). **Wave 7 (3 briefs) + SYNTHESIS v2 rewrite remain.**
**Sequencing**: Wave 7 dispatches **after Phase 0 schema is committed in implementation form**. SYNTHESIS v2 dispatches **after Wave 7 fully merges**. Phase −1 closes when SYNTHESIS v2 commits — at that point rename this directory to `phase-minus-1-DONE-research/`.
**Created**: 2026-05-24

---

## 1. Project orientation

See `phase-0-DONE-schema/brief.md` §1 for the canonical reading list. Same orientation applies here.

---

## 2. State summary

- Waves 0–5 closed (23 `findings.md` files; original Venice-spike briefs).
- Wave 6 closed (4 `findings.md` files; post-reframe — closed audit gaps 1, 2, 6, 7, 8 + generator-function blocker).
- **Wave 7 (3 briefs) pending dispatch.** Briefs do NOT exist yet — supervisor drafts them per §3.
- **SYNTHESIS v2 pending.** The current `research/SYNTHESIS.md` is under Venice-spike spec and declares "schema closed" against the wrong target.

Source of truth on wave status: `research/PROGRESS.md`.

---

## 3. Wave 7 — three briefs

Three briefs, all dispatchable in parallel. **Drafts do NOT exist — you draft them.** When drafted, commit per-brief files to `research/<NN-topic>/<brief>/{brief.md, prompt.md}` (standard Wave-6 pattern) AND save copies to `prompts/` here for traceability.

### 3.1 `cross-era-validation-scorecard`

- **Target folder**: `research/07-foresight-methodology/cross-era-validation-scorecard/`
- **Why**: Closes audit gap 3. Tetlock items 1–5 in `research/07-foresight-methodology/tetlock-superforecasting/findings.md` are Venice-1500-pinned; need replacement.
- **What**: 5 MM→DM hindcast items (e.g., "Given MM Bell System 1980 state, what is the probability that AWS-class platform emerges by 2010?") + 5 DM→LM hold-out items (e.g., "Given current open-source ecosystem trajectory, what is the probability a capture-resistant AI infrastructure exists by 2050?"). Each with: question, resolution criteria, current best-evidence probability, calibration rubric using the 3 generators from `framework-native-generators` findings.
- **Word budget**: 3500.

### 3.2 `phase-overlap-mechanics`

- **Target folder**: `research/03-cyclical-dynamics/phase-overlap-mechanics/`
- **Why**: Closes audit gap 4. Wave 0 frames overlap (3-machine simultaneity) but doesn't operationalize how Dusk machines influence Dawn machines in different eras.
- **What**: For each pair (MM-Dusk × DM-Day, MM-Dusk × LM-Dawn, DM-Day × LM-Dawn), enumerate the canonical interaction mechanisms (`zombie_persistence_index` of MM machine MODULATES DM machine's `plasticity_demand`; MM-Dusk byproduct decay CREATES LM-Dawn niches; DM-Day `argument_of_progress_adoption` SHELTERS LM heretics — operationalize each). 3+ worked examples using existing Machine Cards (from the 80-stub atlas) showing the cross-phase interaction concretely.
- **Word budget**: 3500.

### 3.3 `mesa-boundary-renegotiation` (extends `mesa-abm`)

- **Target folder**: `research/08-agent-based/mesa-abm/` (extends existing brief; new findings file `findings_v2.md` or supersedes `findings.md` after review).
- **Why**: Audit blocker B. Mesa's boundary rule (`update_state_variable` only) blocks task (a) "generate stubs" since structural edits are the LLM-edit-agent's job. Either relax Mesa's boundary or pin LLM-edit-agent ownership.
- **What**: Decide structural-edit ownership explicitly. If LLM-edit-agent owns all `<|new_machine|>` / `<|coupling|>` / `<|transition|>` emissions, document how Mesa's role becomes timing-only (Geels-niche × ABM handoff per existing `mesa-abm` findings). If Mesa's boundary relaxes to allow `add_machine` and `add_coupling` for the cross-era prediction task, specify the boundary conditions and rollback procedure.
- **Word budget**: 2500.

### 3.4 Wave 7 dispatch mechanics

Use the same v2 methodology as Wave 6:

1. Write per-agent `brief.md` + `prompt.md`. Copy the methodology block verbatim from `research/02-causal-substrate/framework-native-generators/prompt.md` or any Wave 6 prompt.
2. Commit briefs + prompts to main. Also save copies to `prompts/` here.
3. `supacode repo worktree-new --branch agent/<name> --base main` for each.
4. **Verify worktree extant** (`ls ~/.supacode/repos/prime-radiant/agent/<name>/` returns non-empty) before `supacode tab new -i 'claude ...'` — this is the bug the prior supervisor hit. If tabs come back without claude processes (check with `ps aux | grep "claude --dangerously-skip-permissions"`), close empty tabs and re-create.
5. Append `dispatched` rows to `research/PROGRESS.md`.
6. Monitor STATUS.md filesystem via `Monitor` tool (persistent=true, until-all-complete loop).
7. Apply §3.5 validation gate on each as STATUS.md appears. Merge to main on PASS.

---

## 4. SYNTHESIS v2 — rewrite

After Wave 7 fully merges, rewrite `research/SYNTHESIS.md`. The current document is under Venice-spike spec and declares "schema closed" against the wrong target — misleading under the cross-era prediction spec.

### Sections (in order)

1. **Project framing** — link `WHAT_THIS_IS.md` for canonical positioning; supersede Venice spike.
2. **Pinned schema (Machine Card v0.1)** — reproduce the schema fields from `prime_radiant/<schema-file>` as a markdown table (no code). Highlight the 22 atlas-driven additions.
3. **Three generators** — recap `framework-native-generators` signatures + composite policy (simulator's causal kernel).
4. **Snapshot-vs-lineage discrimination** — recap from `machine-substitution-lineage` (model must learn both prediction modes).
5. **Cross-era coupling typology** — recap 6-kind enum + `substrate_jump` pathway.
6. **80-stub atlas** — reference as seed list for Phase 1; link to specific stub IDs the simulator's smoke tests should use.
7. **Cross-era validation scorecard** — 10 items from Wave 7 `cross-era-validation-scorecard`; explicit Brier scoring rubric.
8. **Phase-overlap mechanics** — recap Wave 7 `phase-overlap-mechanics`.
9. **Mesa boundary decision** — recap Wave 7 `mesa-boundary-renegotiation` outcome.
10. **Open questions and known limitations** — bring forward unresolved items from all 7 Wave 6/7 briefs.
11. **Go/no-go assessment** — for the cross-era prediction MVP (NOT the Venice spike; that scope is retired).

**Word budget**: ≤ 7000.

### Dispatch

Likely shape: solo synthesis agent in a worktree off main, brief at `prompts/synthesis-v2.md` (to be drafted). Equally valid: supervisor writes it directly without dispatch (single integrative pass, no parallelism benefit). Decide at the time.

---

## 5. Boundaries (do not violate)

- Do NOT modify any merged `brief.md` (Wave 6 or earlier). If unclear, flag in `outputs/open-questions.md` or escalate to user.
- Do NOT migrate the PRD out of `2026-04-27.md`.
- Do NOT add `.py` / `.ts` code inside `research/<brief>/` folders. Pseudocode + markdown only.
- Phase 4 of MVP_PLAN (autoresearch judge rubric) is out of supervisor scope.
- If a Wave 7 brief surfaces a finding that contradicts Wave 6 outputs, **flag the contradiction in `research/PROGRESS.md` and in SYNTHESIS v2 open questions** — do not silently override prior briefs.
- Sub-agent dispatch budget: unlimited.

---

## 6. Reporting

- Append rows to `research/PROGRESS.md` at every event: Wave 7 brief drafted, agent dispatched, agent merged, SYNTHESIS v2 dispatched/committed.
- Local `STATUS.md` tracks the per-step checkboxes.
- On Phase −1 close (SYNTHESIS v2 committed): append "Phase −1 complete" row in PROGRESS.md and rename this directory `phase-minus-1-DONE-research/`.

After SYNTHESIS v2 commits, produce a consolidated user report:

- Wave 7 outcomes (cross-era scorecard items / phase-overlap mechanisms / mesa boundary decision).
- Cross-brief contradictions found and resolved (or escalated).
- Outstanding open questions for the user.
- Go/no-go on the cross-era prediction MVP.

User check-ins reserved for: any Wave 7 §3.5 gate FAIL, SYNTHESIS v2 completion.

---

## 7. Continuity note

The prior supervisor's audit identified 8 gap hypotheses + 5 supervisor-surfaced extras in `RESEARCH_AUDIT_BRIEF.md`. Wave 6 closed gaps 1, 2, 6, 7, 8 + the generator-function blocker (extra A). Wave 7 closes gaps 3, 4 + Mesa boundary mismatch (extra B). The remaining audit gap (5: state-variable orthogonality) is build-time empirical work, deferred to MVP_PLAN Phase 2.

After Wave 7 lands and SYNTHESIS v2 is written, the research substrate is complete and the project moves to build-phase work (Phase 1 bulk card generation per `MVP_PLAN.md`).
