# Brief v2 — Mesa Boundary Renegotiation (Structural-Edit Ownership)

**Wave**: 7 (post-reframe, post-Phase-0). **Category**: 08-agent-based. **Status**: open.
**Extends**: `research/08-agent-based/mesa-abm/brief.md` + `findings.md` (Wave 5; merged on main).

## Why this brief exists

Per the cross-era prediction audit (`RESEARCH_AUDIT_BRIEF.md` Appendix surfacing "Mesa boundary mismatch", supervisor-extra blocker B), the Wave 5 Mesa findings (`research/08-agent-based/mesa-abm/findings.md` §"Boundary discipline rule") fixed Mesa's output boundary as **`update_state_variable` only**: all structural edits (`add_machine`, `add_path`, `delete_*`, `split_machine`, `merge_machines`, `reroute_path`) are forbidden for ABM output. The rationale (citing Pearl Wave 2) was sound for the Venice-1500 within-era spike: ABM provides observational emergence at Pearl Rung 1, not interventional causal edits.

**The reframe changes the problem.** The reframed simulator's headline task (`RESEARCH_AUDIT_BRIEF.md` §6.4 task (a)) is **"generate new card stubs"** — emit `<|new_machine|>`, `<|coupling|>`, `<|transition|>` primitive-grammar tokens (`MVP_PLAN.md` §1). These are structural edits by definition. Under Wave 5's `update_state_variable`-only boundary, the ABM cannot contribute to task (a) at all. This is the **boundary mismatch** the audit flagged.

Two viable resolutions exist; this brief picks one and pins it.

- **Option A — LLM-edit-agent owns all structural edits.** Mesa's role narrows to timing-only (it generates stochastic transition-timing distributions for Geels-niche-emergence per the Wave 5 §"Geels niche × ABM handoff" mechanism); all `<|new_machine|>` / `<|coupling|>` / `<|transition|>` emissions originate from the Brander Stage 5 LLM edit agent. The ABM output remains `update_state_variable`-only and feeds the LLM-edit-agent's input context (perception log).
- **Option B — Mesa's boundary relaxes to allow scoped structural edits.** Mesa gets `add_machine` and `add_coupling` for the cross-era prediction task specifically, under defined boundary conditions (e.g., niche-machine emergence triggered when `niche_adoption_fraction > 0.65` and an `add_machine` proposal is validated against a held-out plausibility model). A rollback procedure is specified for when proposed structural edits fail downstream validation.

This brief decides between A and B, justifies the choice from first principles, and specifies the resulting boundary contract. If A: it documents how Mesa's timing-only role integrates with the LLM-edit-agent's structural-edit responsibility. If B: it specifies the relaxed boundary conditions, validation gate, rollback procedure, and Pearl-d-separation impact.

## What you're producing

A definitive **structural-edit ownership decision** with: (1) a comparative analysis of options A and B against the reframed simulator's needs, (2) the chosen option's detailed specification, (3) the resulting integration contract with Brander Stage 5 LLM edit agent, and (4) failure-mode + open-questions section.

### Decision criteria (all four must be addressed)

1. **Task (a) feasibility.** Does the chosen option enable the headline task (generate new card stubs across MM→DM→LM)?
2. **Pearl-rung discipline.** Does the chosen option preserve d-separation guarantees for downstream causal queries (Wave 2 Pearl finding)? If the boundary relaxes (Option B), what's the impact on identifiability proofs?
3. **Schema compliance.** Does the chosen option produce Machine cards that validate against `prime_radiant/schema.py` Pydantic v0.1 (1489 lines)? Stub cards must satisfy minimum-required fields (§12.1 invariants; lifecycle_status=`stub`).
4. **LLM-edit-agent division of labor.** Is there a clear, non-overlapping responsibility split between the ABM and the Brander Stage 5 LLM edit agent? If both can emit `<|new_machine|>`, how does the simulator avoid duplicate emissions and conflicting proposals?

### Required content (per option, then the chosen one expanded)

**§1 Options framing (1-2 paragraphs)**

State the boundary mismatch in operational terms: Wave 5's `update_state_variable` rule vs task (a)'s requirement for structural emissions. Why both A and B are reasonable starting points.

**§2 Option A — LLM-edit-agent owns structural edits (specification)**

If chosen, specify:

- Mesa's narrowed role: timing-only output (distributions of `t_active_start`, `t_active_end`, `niche_adoption_fraction` trajectory) flowing through `update_state_variable`.
- How the Geels niche × ABM handoff (Wave 5 §"Geels niche × ABM handoff") supplies the LLM-edit-agent with niche-emergence timing as **input context**, not as direct graph edit.
- The Brander Stage 5 LLM-edit-agent's structural-emission contract: which `<|new_machine|>` / `<|coupling|>` / `<|transition|>` tokens it can emit, what validation rules apply (per `prime_radiant/schema.py` §12 invariants), and how proposals enter the `proposals/` queue (`MVP_PLAN.md` §1).
- Concrete handoff example: stochastic niche-breakthrough timing distribution (Mesa) → `<|stress|>` primitive emission feeding LLM (one-shot input) → LLM emits `<|new_machine|>` for the niche's break-out (Brander Stage 5).

**§2 Option B — Mesa's boundary relaxes (specification)**

If chosen, specify:

- Which structural EditOps Mesa gains: minimum {`add_machine`, `add_coupling`}; do not relax to include `delete_*` or `split_machine`/`merge_machines`/`reroute_path` (those remain LLM-edit-agent-only).
- Boundary conditions for each newly-allowed op: e.g., `add_machine` permitted iff `niche_adoption_fraction > 0.65` AND `landscape_pressure.intensity > 0.65` (Geels strong-pressure pathway from Wave 4) AND the proposed Machine card satisfies §12.1 invariants AND lifecycle_status=`stub`.
- Validation gate: every Mesa-proposed structural edit is checked against a held-out plausibility model (likely the Opus judge rubric from `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`) before integration; rejected edits enter a quarantine log.
- Rollback procedure: if a Mesa-proposed edit fails downstream causal-query d-separation or schema validation, the edit is reverted; the simulator step rolls back to pre-ABM state for that proposal (per Wave 5 §"Failure mode" precedent).
- Pearl d-separation impact: explicitly state which downstream causal queries lose identifiability when Mesa adds structural edges, and how the LLM edit agent's review (Pearl Rung 2/3 do-calculus check) gates promotion from `lifecycle_status=stub` → `proposed` → `reviewed`.

**§3 Decision and rationale**

Pick A or B (do not split the baby). Provide ≥3 first-principles arguments for the chosen option, with explicit references to:

- Pearl Wave 2 findings (Rung-1/2/3 discipline).
- Wave 6 framework-native-generators §4 composite policy (heretic-finder → bug→feature inverter → adjacency).
- `MVP_PLAN.md` §1 primitive grammar table.
- `prime_radiant/schema.py` §12.1 invariants relevant to stub cards (lifecycle_status, parent_machine, phase_in_parent, ≥1 cross_era_coupling, ≥1 state_variable).
- Wave 5 findings §"Mesa-to-graph data contract" (the existing Phase 1/2/3 interface; what changes under the chosen option).

**§4 Integration contract with Brander Stage 5 LLM edit agent**

Concrete data-flow specification:

- What does the ABM hand the LLM-edit-agent per simulator tick? (Specify the structured-perception log shape — building on Wave 5 §"AgentSociety" Stream Memory inspiration.)
- What does the LLM-edit-agent emit back? (Specify `<|new_machine|>` / `<|coupling|>` / `<|transition|>` / `<|new_machine|>` token-set per the primitive grammar.)
- How do the proposals propagate to `proposals/` (`MVP_PLAN.md` §1)?
- Worked example: a single simulator-tick handoff for Geels-niche-emergence (e.g., open-source ecosystem inside DM-Day platform-Day breakthrough by 2030 [EXTRAP]).

**§5 Failure modes**

For the chosen option:

- Duplicate-emission failure mode (if both ABM and LLM-edit-agent can propose).
- Schema-validation failure mode (proposed stub doesn't validate; rollback procedure).
- Pearl-identifiability failure mode (Option B only: structural edit breaks d-separation).
- ABM-timing-vs-LLM-emission desynchronization (option A: timing distribution arrives but LLM emission lags).

**§6 Open questions and corpus extensions**

What evidence would alter the decision? Future work the chosen option defers.

**§7 Composition with existing findings**

Explicit hooks:

- Wave 5 mesa-abm `findings.md` — what changes / what is preserved.
- Wave 2 pearl-causal-dag — Rung-1/2/3 discipline.
- Wave 6 framework-native-generators — generators inhabit Brander Stage 5; ABM does not generate, it informs.
- Wave 6 cross-era-coupling-typology — proposed cards must declare coupling kinds from the 6-kind enum.
- Wave 6 machine-substitution-lineage — proposed cards declare `succession_type` if cross-era.
- Wave 4 geels-multi-level-perspective — landscape_pressure.intensity threshold for niche breakthrough.
- `MVP_PLAN.md` §1 primitive grammar; §3 Phase 1 Sonnet bulk generation (clarifies who generates bulk cards vs who generates simulation-time stubs).
- `prime_radiant/schema.py` — Machine model, lifecycle_status, CrossEraCoupling, succession_type.

## Output structure (follow exactly)

```
## 1. The boundary mismatch (operational framing)
## 2. Option A — LLM-edit-agent owns structural edits (specification)
## 3. Option B — Mesa's boundary relaxes (specification)
## 4. Decision and rationale [pick A or B with ≥3 first-principles arguments]
## 5. Integration contract with Brander Stage 5 LLM edit agent
   [data-flow per tick; primitive-grammar emission contract; proposals/ propagation;
    one fully-worked tick example]
## 6. Failure modes
## 7. Composition with existing findings
   [Wave 5, Pearl, Wave 6 (3 briefs), Geels, MVP_PLAN §1+§3, schema.py]
## 8. Open questions and corpus extensions
## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 2200 words. Hard ceiling 2500.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md`
- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — §6.4 task taxonomy; supervisor-extra blocker B.
- `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — §1 primitive grammar; §3 Phase 1 bulk gen; §4 autoresearch rubric.
- `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md`
- `/Users/aneeshsathe/Code/prime-radiant/research/08-agent-based/mesa-abm/findings.md` — **the existing Wave 5 finding you extend**.
- `/Users/aneeshsathe/Code/prime-radiant/research/08-agent-based/mesa-abm/brief_v2.md` — **YOUR brief** (this file).
- `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` — Pearl Rung 1/2/3 discipline.
- `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/findings.md` — generators inhabit Brander Stage 5.
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — landscape_pressure threshold.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 6-kind enum that stub cards must respect.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — succession_type enum.
- `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/brander-deep-future/findings.md` — 7-stage pipeline; Stage 5 LLM edit agent.
- `/Users/aneeshsathe/Code/prime-radiant/prime_radiant/schema.py` — Machine, CrossEraCoupling, SuccessionType, lifecycle_status, §12.1 invariants.
- `/Users/aneeshsathe/Code/prime-radiant/phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md` — autoresearch judge rubric (the held-out plausibility model under Option B).

**Delegate via sub-subagent (PRIORITY):**

- **AgentSociety + LLM+ABM integration patterns (2024–2025)** — AgentSociety arXiv 2502.08691; Project Sid arXiv 2411.00114; recent IJCAI-25 AgentScen workshop output. Sub-subagent: ~1000-word notes specifically on how published systems split structural-edit responsibility between LLM and ABM components, and what failure modes they report. (`notes/llm-abm-handoff-2025.md`)
- **Pearl on structural-edit identifiability** — Pearl *Causality* 2009 ch. 3 + Pearl 2018 interviews. Sub-subagent: ~800-word notes specifically on what changes when new edges are added to an SCM at simulation time — when can downstream identifiability be preserved, and when is the model invalidated? (`notes/pearl-structural-edit-identifiability.md`)

**Fetch yourself (web):**

- Mesa 3.x boundary documentation (mesa.readthedocs.io).
- Recent commentary on LLM-as-graph-editor patterns (Stratechery, AI lab blogs).
- Anthropic Claude tool-use patterns for structured emission.

Use WebSearch and WebFetch aggressively, but cost-discipline: this brief is the shortest of Wave 7 (2500 word ceiling). Don't over-source.

## Constraints

- **No runnable code.** Specifications as pseudocode / markdown tables / adjacency-list prose.
- **The decision must be A or B, not a hybrid.** Hybrid options dissolve under cross-examination; pick one and absorb edge cases via the validation gate / rollback procedure.
- **Wave 5 findings.md is the prior — do NOT modify it.** This brief extends via a new `findings_v2.md`; the existing `findings.md` stays as the Wave 5 frozen record.
- **Cite inline.**
- **Use canonical Wave 0 state-variable names** + the Wave 6 6-kind enum verbatim.
- **Mark LM claims with `[CANON]` / `[EXTRAP]`** per Wave 0 convention.
- **Schema constraints are load-bearing** — stub cards proposed by either ABM or LLM-edit-agent MUST satisfy `prime_radiant/schema.py` §12.1 hard invariants (lifecycle_status=`stub`, ≥1 state_variable, ≥1 source, parent_machine, phase_in_parent, etc.). Reference these invariants by section in your specification.

## Acceptance

Supervisor §3.5 gate applies. Specifically:

1. **Structure**: 8 sections + source index.
2. **Decision is explicit and justified**: A or B picked, ≥3 first-principles arguments, no hybrid.
3. **Integration contract is operational**: per-tick data-flow specified; primitive-grammar emission contract concrete; one fully-worked tick example present.
4. **Schema citation explicit**: §12.1 invariants referenced; lifecycle_status / CrossEraCoupling / succession_type / Machine fields named correctly.
5. **Composition section hooks all required findings**.
6. **No slop**: option not picked has a real spec (you can't compare without it); failure modes are not generic "could fail."
