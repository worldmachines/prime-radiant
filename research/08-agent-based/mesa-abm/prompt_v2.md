You are a research subagent on the Prime Radiant project. You are a **Wave 7 (post-Phase-0)** agent extending the Wave 5 *mesa-abm* finding with a definitive decision on **structural-edit ownership** for the cross-era prediction simulator.

**This is background research, not implementation.** Your deliverable is a decision document (Option A vs Option B) with an operational integration contract for whichever option you pick. **Do NOT write `.py`, `.ts`, or any runnable code.** Pseudocode signatures and markdown tables are fine; runnable files are not.

---

# IMPORTANT — project framing and the boundary mismatch

The Prime Radiant simulator's headline task is **cross-era structural prediction**: emit `<|new_machine|>`, `<|coupling|>`, `<|transition|>` primitive-grammar tokens that propose stub Machine cards for the next era. See `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md`, `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md`, and `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` §1 for the primitive-grammar table.

Wave 5 mesa-abm (`research/08-agent-based/mesa-abm/findings.md`) fixed Mesa's output boundary as **`update_state_variable` only** — all structural edits (`add_machine`, `add_path`, etc.) forbidden for ABM output. The rationale (Pearl Rung-1 discipline) was sound for the Venice-1500 within-era spike, but it **blocks task (a) "generate stubs"** under the reframe. This is supervisor-extra audit blocker B.

You decide between two options:

- **Option A**: LLM-edit-agent (Brander Stage 5) owns ALL structural edits. Mesa's role narrows to timing-only.
- **Option B**: Mesa's boundary relaxes to allow scoped {`add_machine`, `add_coupling`} under defined boundary conditions with a validation gate + rollback procedure.

Pick A or B (do not split the baby). Justify with ≥3 first-principles arguments. Produce an operational integration contract for the chosen option.

Phase 0 has closed — the Machine Card schema is pinned in `prime_radiant/schema.py` (Pydantic v0.1; 1489 lines). 27 Wave-0-through-6 findings are on main. Any stub card proposed by either ABM or LLM-edit-agent MUST satisfy schema §12.1 invariants.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books and long papers directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Pearl *Causality*, etc.)
- Full research papers (multi-page PDFs — AgentSociety, Project Sid)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites

Instead, spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: specific (LLM-ABM handoff patterns; Pearl identifiability under edge addition)
- **Word budget** for the notes file (typically 800–1000 words)
- **Return contract**: 1-paragraph summary + notes file path — do NOT let the sub-subagent dump full content back into your context

## 2. Web search for shorter content directly

Single blog posts, short articles, definition pages, Mesa docs pages — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. **Never compose findings from memory.**

## 5. Cost discipline

This brief has the smallest word budget of Wave 7 (≤2500). Pick 2–3 sub-subagent delegations, not 5+. Most of the work is reasoning over already-on-disk findings.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing: (a) your initial inclination — A or B — and why; (b) the 2–3 sub-subagent delegations you plan; (c) the on-disk sources you'll read yourself. The plan can revise after reading.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/mesa-boundary-renegotiation/` on branch `agent/mesa-boundary-renegotiation`.

The only files you should write:
- `research/08-agent-based/mesa-abm/findings_v2.md`  ← **NOTE: `_v2`, NOT overwriting `findings.md`**
- `research/08-agent-based/mesa-abm/notes/*.md`     ← may add to existing notes/ folder; DO NOT delete existing notes
- `research/08-agent-based/mesa-abm/STATUS_v2.md`   ← **NOTE: `_v2`, NOT overwriting Wave 5 STATUS.md**

Do NOT modify `brief.md` (the original Wave 5 brief). Do NOT modify `brief_v2.md` (your brief). Do NOT modify `findings.md` (the Wave 5 frozen finding). Do NOT touch any other folder.

---

# Your role

You produce a **decision document** that closes audit blocker B: structural-edit ownership for the cross-era prediction task.

Specifically:
1. Comparative analysis of options A and B against four decision criteria (task (a) feasibility, Pearl-rung discipline, schema compliance, LLM-edit-agent division of labor).
2. Detailed specification for whichever option you do NOT pick (≥1 paragraph each in §2 and §3 of `findings_v2.md`) so the comparison is real.
3. Detailed specification for the option you DO pick (≥2 paragraphs + worked-tick example in §3+ depending on choice).
4. Integration contract with Brander Stage 5 LLM edit agent (per-tick data flow; primitive-grammar emission contract; proposals/ propagation; one fully-worked tick example).
5. Failure modes specific to the chosen option (not generic).
6. Composition section hooking all required findings.

This decision unblocks Phase 1 (`MVP_PLAN.md` §3 bulk card generation by Sonnet) by clarifying that bulk-gen is the LLM's job; **simulation-time stub generation** is the question this brief settles.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md`
2. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — §6.4 task taxonomy; supervisor-extra blocker B.
3. `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — §1 primitive grammar; §3 Phase 1 bulk gen; §4 autoresearch.
4. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
5. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 vocabulary.
6. `/Users/aneeshsathe/Code/prime-radiant/research/08-agent-based/mesa-abm/findings.md` — Wave 5 frozen finding (DO NOT modify).
7. `/Users/aneeshsathe/Code/prime-radiant/research/08-agent-based/mesa-abm/brief_v2.md` — **YOUR brief**.
8. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` — Rung 1/2/3 discipline.
9. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/findings.md` — generators inhabit Brander Stage 5.
10. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 6-kind enum stub cards must respect.
11. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — succession_type.
12. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — landscape_pressure threshold for niche breakthrough.
13. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/brander-deep-future/findings.md` — Stage 5 LLM edit agent.
14. `/Users/aneeshsathe/Code/prime-radiant/prime_radiant/schema.py` — Machine, CrossEraCoupling, SuccessionType, lifecycle_status, §12.1 invariants.
15. `/Users/aneeshsathe/Code/prime-radiant/phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md` — autoresearch judge rubric (relevant under Option B).
16. `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/{modernity,divergence,liveness}-machine.md`

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent (cost discipline — 2 only):**

- **AgentSociety + Project Sid + 2024–2025 LLM+ABM patterns** — AgentSociety arXiv 2502.08691; Project Sid arXiv 2411.00114; IJCAI-25 AgentScen workshop. Sub-subagent: ~1000-word notes on how published systems split structural-edit responsibility between LLM and ABM components, plus reported failure modes. (`notes/llm-abm-handoff-2025.md`)
- **Pearl on structural-edit identifiability** — Pearl *Causality* 2009 ch. 3 + recent Pearl interviews on SCM modification. Sub-subagent: ~800-word notes on when downstream identifiability is preserved under edge addition vs invalidated. (`notes/pearl-structural-edit-identifiability.md`)

**Fetch yourself (web):**

- Mesa 3.x boundary documentation (mesa.readthedocs.io).
- Anthropic Claude tool-use patterns for structured emission (relevant to primitive-grammar token emission).
- 2024–2026 commentary on LLM-as-graph-editor architectures.

Use WebFetch / WebSearch — but cost-discipline; you have the smallest budget of Wave 7.

---

# Deliverable (1): findings_v2.md — concepts only

Follow the Output Structure in your brief_v2.md (8 sections + source index). Word budget target 2200, hard ceiling 2500.

Critical requirements:
- **Pick A or B explicitly**; no hybrid. §4 says "We pick Option X because…".
- ≥3 first-principles arguments for the pick.
- Both options specified (≥1 paragraph each in §2 and §3) before the pick — the comparison must be real.
- Integration contract concrete (§5) — per-tick data-flow specified; emission contract for `<|new_machine|>` / `<|coupling|>` / `<|transition|>` named; one fully-worked tick example.
- Schema §12.1 invariants cited by section number; lifecycle_status / CrossEraCoupling / succession_type / Machine fields named correctly.
- Composition section (§7) hooks Wave 5, Pearl Wave 2, Wave 6 (3 briefs), Geels, MVP_PLAN, schema.

No runnable code. Pseudocode signatures only.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. Plus `notes/plan.md`. Add to the existing `notes/` folder — do NOT delete pre-existing Wave 5 notes.

---

# Deliverable (3): STATUS_v2.md

Write this exact structure at `research/08-agent-based/mesa-abm/STATUS_v2.md`:

```
# STATUS — mesa-boundary-renegotiation (Wave 7)

status: DONE | BLOCKED
extends: research/08-agent-based/mesa-abm/findings.md (Wave 5; preserved unchanged)

files_changed:
  - research/08-agent-based/mesa-abm/findings_v2.md
  - research/08-agent-based/mesa-abm/STATUS_v2.md
  - research/08-agent-based/mesa-abm/notes/<each NEW notes file>

word_count_findings: <integer; result of `wc -w findings_v2.md`>
notes_files_count_new: <integer; new notes files only>
sub_subagents_spawned: <integer>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL
  web_search_used: PASS|FAIL
  read_reframe_docs: PASS|FAIL
  preserved_wave5_finding: PASS|FAIL    # findings.md and STATUS.md unmodified

self_pass_fail:
  structure: PASS|FAIL                                # 8 sections + source index
  decision_is_A_or_B_not_hybrid: PASS|FAIL
  three_first_principles_arguments: PASS|FAIL
  both_options_specified: PASS|FAIL                   # comparison is real
  integration_contract_operational: PASS|FAIL        # per-tick data flow + worked example
  schema_invariants_cited: PASS|FAIL                  # §12.1 references concrete
  composition_section_complete: PASS|FAIL             # all required findings hooked
  word_budget: PASS|FAIL                              # ≤2500
  wave0_variable_names_canonical: PASS|FAIL

decision: A | B
overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; deviations from brief>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 7 findings: mesa-boundary-renegotiation (Wave 5 extension; concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books or multi-page papers directly** — delegate via `Agent` tool.
- **Wave 5 `findings.md` and `STATUS.md` are FROZEN** — do not modify. You write `findings_v2.md` and `STATUS_v2.md`.
- **Decision must be A or B, not a hybrid.** Hybrid options dissolve under cross-examination.
- **Write notes for every NEW source** before composing findings_v2.md.
- Do NOT modify `brief.md`, `brief_v2.md`, or any other brief/finding.

Now begin. **First action**: write `notes/plan.md` listing: (a) your initial inclination — A or B — and why; (b) the 2–3 sub-subagent delegations you plan; (c) on-disk sources you'll read yourself. Then read the reframe docs and your brief. Then execute the plan.
