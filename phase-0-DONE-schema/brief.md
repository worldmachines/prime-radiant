# Phase 0 — Pin the Machine Card Schema

**MVP phase**: 0 (per `MVP_PLAN.md` §2)
**Position in plan**: Phase 0 normally BLOCKS on Phase −1 closure. User explicitly relaxed this on 2026-05-24 — Phase 0 (schema) runs first, then Phase −1's residual work (Wave 7 + SYNTHESIS v2) follows, then Phase 1 onwards.
**Status**: TODO (rename to `phase-0-DONE-schema/` when implementation file commits)
**Created**: 2026-05-24 (post-Wave-6 reframe)

---

## 1. Project orientation (read first, in order)

1. `WHAT_THIS_IS.md` — cross-era structural prediction (MM → DM → LM Machine Card prediction). 2-minute read.
2. `Prime Radiant.md` — Asimov-frame conceptual essay.
3. `RESEARCH_AUDIT_BRIEF.md` — **live spec**. The original `MVP_PLAN.md` and `research/SYNTHESIS.md` were written under a narrower Venice-spike spec; this audit brief is the reframe. **§§2, 3, 6 are load-bearing**.
4. `MVP_PLAN.md` — build plan. Note: Phase 4 (autoresearch judge rubric) is **out of supervisor scope** (user owns directly).
5. `research/SUPERVISOR_PROMPT.md` — prior supervisor's operating manual. **§3 dispatch mechanics + §3.5 validation gate** are still authoritative.
6. `research/PROGRESS.md` — dispatch log; source of truth on what's merged.
7. `research/SYNTHESIS.md` — prior synthesis under Venice-spike spec. Schedule for v2 rewrite in Phase −1 after Wave 7 lands.

**Before invoking any tool that touches supacode**, invoke the `supacode-cli` skill via the Skill tool.

---

## 2. Current state (orientation)

- Waves 0–6 merged (27 `findings.md` files on main). Zero `.py` / `.ts` / `.json` under `research/`.
- Wave 6 closed audit gaps 1, 2, 6, 7, 8 + the generator-function blocker. Outputs: 6-kind cross-era coupling enum + substrate_jump pathway; 8-type succession enum + 6 typology-break patterns; three operationalized generators (heretic-finder, bug→feature inverter, Hidalgo-lifted machine adjacency); 80-stub atlas (40 MM-industrial + 40 DM) + 22 schema-stress findings.
- Phase −1 residual work (Wave 7 + SYNTHESIS v2) deferred until Phase 0 completes — see `phase-minus-1-DONE-research/brief.md`.

---

## 3. Phase 0 sequence

The schema-pin work splits across three sub-steps:

**A.1 Schema synthesis (agent)** — dispatch the schema-synthesis subagent per `prompts/schema-synthesis-agent.md`. Output: markdown spec only (`schema_v0.1_draft.md` + `delta_report.md`). No code.

**A.2 User review checkpoint** — user owns approval of: the 5 reconciliations, all deviations from the prior-synthesis appendix below, choice of implementation language (Pydantic vs RDF + JSON-LD + OWL — explicitly deferred per user 2026-05-24).

**A.3 Validation agent** — separate dispatch (brief TBD; supervisor drafts after A.2 approval). Hand-authors 3 worked-example cards against the approved spec, iterates the spec if any field can't be filled honestly, translates to the user-approved implementation form, commits to `prime_radiant/`.

Do these in sequence. Phase 0 closes — and this directory becomes `phase-0-DONE-schema/` — when the implementation file commits and round-trips cleanly through all 3 worked-example cards.

---

## 4. A.1 — Dispatch the schema-synthesis agent

**Authoritative brief**: `prompts/schema-synthesis-agent.md` (sibling to this file). Read it end-to-end before dispatching.

### Dispatch mechanics

1. Invoke `supacode-cli` skill via the Skill tool (source of truth for worktree/tab/surface commands).
2. Create worktree: `supacode repo worktree-new --branch agent/schema-synthesis --base main`
3. **Verify worktree extant** (`ls ~/.supacode/repos/prime-radiant/agent/schema-synthesis/` returns non-empty) before launching the tab — this is the bug the prior supervisor hit.
4. Launch interactive claude: `supacode tab new -i 'claude --dangerously-skip-permissions "Read phase-0-DONE-schema/prompts/schema-synthesis-agent.md and execute it phase by phase. Status checkboxes in STATUS.md."'`
5. Verify the claude process is alive: `ps aux | grep "claude --dangerously-skip-permissions"`. If the tab came back without a claude process, close it and re-create.
6. Append a `dispatched` row to `research/PROGRESS.md`.
7. Mark `STATUS.md` checkbox `A.1 dispatched`.

### Monitoring

Watch `~/.supacode/repos/prime-radiant/agent/schema-synthesis/phase-0-DONE-schema/outputs/STATUS.md` via the `Monitor` tool (persistent=true). The agent checks off each of its 5 internal steps (1–5) as it lands. Step 5 (delta report) is the terminal step for that agent. All agent artifacts (STATUS.md, notes/, deliverables) live under `phase-0-DONE-schema/outputs/` — never at worktree root.

### Review checklist when the agent reports done

1. Read `schema_v0.1_draft.md` end-to-end.
2. Read `delta_report.md`. Pay particular attention to the agent's **deviations** from the prior-synthesis appendix — these are the load-bearing decisions.
3. Cross-check the 5 reconciliations against your own read of the research (see Appendix B below for prior leans — for *your* reference, not the agent's).
4. Apply the standard §3.5 validation gate (per `research/SUPERVISOR_PROMPT.md`).
5. Copy the two deliverables into `outputs/` here.
6. **Escalate to user for review** (Phase A.2) before merging the agent branch.

---

## 5. A.2 — User review checkpoint

The user owns these decisions; do not pre-commit them:

- Each of the 5 reconciliations.
- Every deviation from the prior-synthesis appendix.
- Implementation-language choice (Pydantic vs RDF + JSON-LD + OWL).
- Which 3 cards the A.3 validation agent hand-authors (see options in §6 below).

---

## 6. A.3 — Validation agent (deferred dispatch)

Brief to be drafted by the supervisor after A.2 approval. Likely shape:

- Hand-author 3 worked-example cards against the approved spec. Candidate sets:
  - **Set α**: Venice 1500 Maritime Trade + JSC-Industrial 1850–1980 + AWS 2006–present (tests Place + lineage + classes-first + flywheel motor + cross-era couplings to MM).
  - **Set β** (from `MVP_PLAN.md` Phase 0): Venice 1500 + JSC lineage 3-card chain + Wikipedia (tests `class_or_instance` + InstanceRef + DM-Dawn template).
- If any card can't be filled honestly, the spec is wrong — iterate.
- Translate to user-approved implementation form.
- Commit implementation file under `prime_radiant/` with message: `Phase 0: pin Machine Card schema v0.1 (post-reframe; independent synthesis)`.

---

## 7. Boundaries (do not violate)

- Do NOT modify any `brief.md`. If unclear, flag in `outputs/open-questions.md`.
- Do NOT migrate the PRD out of `2026-04-27.md`.
- Do NOT add `.py` / `.ts` code inside `research/<brief>/` folders. Pseudocode + markdown only in research.
- DO commit the eventual schema implementation file under `prime_radiant/` — this is build work, not research.
- Phase 4 of MVP_PLAN (autoresearch judge rubric) is out of supervisor scope.
- Sub-agent dispatch budget: unlimited (cap removed post-reframe).

---

## 8. Reporting

- Append rows to `research/PROGRESS.md` at every event: A.1 dispatched, A.1 agent merged, A.2 user-approved, A.3 dispatched, A.3 implementation committed.
- Update local `STATUS.md` checkboxes for sub-phase visibility.
- On Phase 0 close: append a "Phase 0 complete" row in `research/PROGRESS.md` and rename this directory `phase-0-DONE-schema/`.

The user is asynchronous. Check-ins reserved for: A.2 (mandatory), A.3 §3.5 gate FAIL (if it happens), Phase 0 close.

---

## Appendix A — Prior synthesis (REFERENCE ONLY)

> The schema-synthesis agent **must not read this appendix** during its Steps 1–4 (per `prompts/schema-synthesis-agent.md`); it consults this only in Step 5 (reconciliation against prior synthesis). You (the supervisor) read freely to inform your review of the agent's output.

### A.1 Prior prescribed mandatory fields

These were not in the Venice-spec schema:

- `class_or_instance: Literal["class", "instance"]` (default class; see RESEARCH_AUDIT_BRIEF §6.1)
- `notable_instances: list[InstanceRef]` (only when class_or_instance=class)
- `phase_snapshots: dict[(era, phase, year_range), MachineState]` (RESEARCH_AUDIT_BRIEF §3.1)
- `adaptation_events: list[{year, description, new_motor?}]`
- `identity_lineage_id: str` (cluster ID; UUID shared by all cards in chain; DAG)
- `successor_of: list[str]` and `preceded_by: list[str]` (lineage edges; list to support mergers/branching)
- `succession_type` enum from `machine-substitution-lineage` findings §2 (8 types)
- `succession_date_range: tuple[int, int]`
- `typology_break_pattern: list[str]` from `machine-substitution-lineage` findings §1.2 (6 patterns)
- `cross_era_couplings: list[CrossEraCoupling]` per `cross-era-coupling-typology` findings §4
  - `CrossEraCoupling.coupling_kind`: 6-value enum from that brief
  - `CrossEraCoupling.temporal_window, strength, observable_signal, confidence, path_type, canon_flag`
- `state_emb: list[float]` (length ≈ 50; for the multi-view embedding per RESEARCH_AUDIT_BRIEF §4)
- `graph_emb: list[float]` (length ≈ 64; populated later, not at card creation)
- `stub_flag: bool` + stub-required-field subset (RESEARCH_AUDIT_BRIEF §6.5)

### A.2 Prior prescribed atlas fixes (top 5 of 22)

Each is concrete with a recommended fix in `research/09-atlas/dm-mm-industrial-stubs/findings.md` §3:

| # | Issue | Prior-recommended fix |
|---|---|---|
| 3.1.3 | `motor` (pull/push/emergence) insufficient for flywheel platforms | Add `flywheel` as 4th enum value |
| 3.1.2 | `wallerstein_position` single-field fails for TSMC/USSR-VPK/ByteDance | Add `wallerstein_position_functional` + `wallerstein_position_geographic` |
| 3.1.1 | `tep_paradigm` single-value insufficient for 12+ multi-paradigm stubs | Make `tep_paradigm: list[TEPParadigm]` with `tep_paradigm_primary` derived from list[0] |
| 3.3.9 | `black_hole_dependency` for ASML→TSMC (single-node existential dependency) | Two options: (a) new 7th `Coupling.kind` value; (b) `severity_scalar: float` on any Coupling. Prior lean: (b). |
| 3.3.10 | `tool_set_evolution_of` for Fed-1913 → Fed-QE-era | **Prior position: REJECT this proposal**. `machine-substitution-lineage` findings §5 Failure Mode 1 treats this as a typology break requiring separate cards (CentralBank-Gold-1913 / CentralBank-Fiat-1971 / CentralBank-QE-2008). |

The other 17 atlas findings (§3.2 enum gaps, §3.4 class-vs-instance, §3.5 granularity) are in atlas §3.

### A.3 Prior prescribed cross-brief reconciliations

- **Fed Reserve typology break** — separate cards (lineage brief wins).
- **Cross-era coupling severity** — severity_scalar over new kind.
- **`substrate_jump` pathway** (cross-era-coupling-typology §3) — extends Geels's 4-pathway enum to 5. Add to `transition_pathway` enum on every Machine card.
- **Hume/Smith DM-inside-MM** — DM-Dawn card with `cross_era_couplings: [{target: MM-institution, kind: parasitic_extraction or hostile_inheritance}]`.

---

## Appendix B — Prior reconciliation leans (REFERENCE ONLY)

> Same restriction as Appendix A — agent reads only in its Step 5.

The schema-synthesis agent resolves these 5 from research **first**, then consults this appendix:

1. **Coupling severity representation** — atlas `black_hole_dependency` proposal vs. `severity_scalar` field on existing kinds. **Prior lean: severity_scalar.**

2. **Fed Reserve cards** — atlas `tool_set_evolution_of` proposal vs. machine-substitution-lineage's separate-cards-per-typology-break. **Prior lean: separate cards** (lineage brief wins; coupling-kind proposal rejected).

3. **Hume/Smith DM-inside-MM representation** — does the Hume intellectual network get its own DM-Dawn Machine Card (with cross-era coupling back to host MM institution), or does it stay as a `crypto-continuation` lineage edge inside the host MM card? **Prior lean: its-own-card.**

4. **OpenAI nonprofit → capped-profit LP → PBC mutation** (atlas §3.5 #21) — typology break (3 cards) or `organizational_history` sub-field on one card? **No prior lean recorded.**

5. **ICANN / IETF / W3C** (atlas §3.4 #13) — atlas recommends 1 class card + 3 instance stubs. With classes-first as the default (RESEARCH_AUDIT_BRIEF §6.1), is the class card a separate Machine, or is "internet-governance" just a tag on the 3 instance cards? **No prior lean recorded.**
