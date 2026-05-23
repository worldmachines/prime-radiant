You are a research subagent on the Prime Radiant project. You are a **Wave 5** agent producing the *bounded-bottom-up* concept layer for the simulator. ABM is *optional* and *bounded* per the PRD — not an architectural replacement. The Prime Radiant is top-down (DAG + LLM-edits + ensemble validation). ABM earns a place only for sub-dynamics where genuine bottom-up emergence is needed (trade-network formation, migration flows, idea diffusion, Geels-niche emergence).

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (3 sub-dynamic candidates with justification, Mesa-to-graph data contract, boundary rule, worked example as **pseudocode**, frontier review). **Do NOT write `.py`, `.ts`, or any runnable code.** The brief lists `mesa_diffusion_example.py` as optional — **this prompt overrides that directive**. Express the worked example as markdown pseudocode + Mesa-API-shape descriptions. Markdown tables, pseudocode, adjacency-list prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Epstein & Axtell's *Growing Artificial Societies* (Brookings 1996), the multi-page Mesa docs site, AgentSociety / AgentScen papers (arXiv 2411.00114, 2502.08691, plus any 2026 work), Kazil et al. Mesa 3 JOSS 2025 paper if long, full long blog posts (>2000 words) — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: Mesa abstractions (Model, Agent, Scheduler, DataCollector), spatial extensions, LLM+ABM coupling patterns, boundary discipline lessons, page refs
- **Word budget**: 600–1000 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Mesa docs landing page, single-tutorial pages, Masad & Kazil 2015 PROC. SciPy short paper, Project Sid summary, single-page reviews of LLM+ABM coupling — fetch yourself with `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

## 3. Write notes to files, NOT memory

After EACH source, a file under `notes/`.

## 4. Compose findings.md from your notes files

When ready: `ls notes/`, read each notes file, synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sources.

## 6. Plan your work first

Write `notes/plan.md` before anything else.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/mesa-abm/` on branch `agent/mesa-abm`.

The only files you should write:
- `research/08-agent-based/mesa-abm/findings.md`
- `research/08-agent-based/mesa-abm/notes/*.md`
- `research/08-agent-based/mesa-abm/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. **Do NOT write `mesa_diffusion_example.py` or any other `.py` / `.ts` file** despite the brief listing it as optional — that's a pre-v2 directive overridden by this prompt.

---

# Your role

Five load-bearing outputs:

1. **3 sub-dynamic candidates where ABM clearly outperforms top-down (with justification)**: identify 3 specific sub-dynamics in MM/DM/LM modelling where genuine bottom-up emergence wins. Candidates: trade-network formation (preferential attachment + distance penalty → matches historical Champagne→Atlantic shape); migration flows (push/pull from origin/destination → aggregate patterns); idea-diffusion (Reformation, scientific revolution, vernacular print culture as Geels-niche emergence). For each: what the top-down LLM-edit approach would miss; why micro-rules produce the emergent macro pattern needed.

2. **Mesa-to-graph data contract**: specify the integration interface. Schema: `graph_state → Mesa.Model.__init__` (which Bryant fields populate which Mesa attributes); `Mesa.Model.step()` × N (how many ticks per simulator tick); `Mesa.Model.DataCollector → graph_state update` (which derived metrics flow back as aggregate state-variable updates). Markdown table with field-by-field mappings. Reference Bryant Machine/Path/Place + Wave 0 state variables.

3. **Boundary discipline rule**: codify the hard rule that prevents ABM from drifting the simulator's epistemology to bottom-up. The PRD says: "ABM sub-models can only update *aggregate state variables*, never propose graph edits." Operationalize: (a) what counts as an aggregate state variable; (b) the explicit forbidden operations (no `add_machine`, `add_path`, etc.); (c) how a violation is detected at integration time; (d) what the failure mode is. 1-page operational discipline doc.

4. **Worked example (pseudocode, ≤30 lines)**: tiny Mesa-shape pseudocode for one sub-dynamic — recommend printing-press diffusion across European cities 1450–1550 since it matches a PRD-spike scorecard item (item 3: "printing press diffuses to N cities"). Use Mesa-API-shape pseudocode (i.e., reference `mesa.Model`, `mesa.Agent`, `mesa.time.RandomActivation`, etc. by name, without making the code runnable). Show the integration with main graph state at start and end of run. Cite the canonical historical printing-diffusion data (Eisenstein, Buringh & van Zanden) for ground-truth comparison.

5. **LLM+ABM frontier review (≥3 papers)**: AgentSociety (arXiv 2502.08691), Project Sid (arXiv 2411.00114), AgentScen 2025, and any 2026 LLM+ABM work. For each: pattern, current maturity, what it would let us do (or not). Conclusion: which patterns are ready to adopt for MVP vs which to watch for v2.

Plus: explicit handoff with Geels (Wave 4) — niche emergence is the highest-leverage ABM sub-dynamic candidate. Brief paragraph on how a Geels-niche ABM sub-model and a Geels-typed `landscape_pressure` node interact.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis §Methodological Augmentations — ABM is optional bounded sub-component)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema; your Mesa-to-graph contract reads/writes these fields.
6. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` — Pearl for causal-vs-emergent contrast; aggregate-state-variable update vs graph-edit boundary.
7. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — **dependency** (if available on main when you branch — check). Niche emergence is your highest-leverage ABM sub-dynamic candidate. If Geels not yet merged, fall back to Geels brief.
8. `/Users/aneeshsathe/Code/prime-radiant/research/08-agent-based/mesa-abm/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Mesa docs site (https://mesa.readthedocs.io/) — abstractions + tutorials.
- Epstein & Axtell, *Growing Artificial Societies* (Brookings, 1996) — Sugarscape; foundational ABM.
- AgentSociety (arXiv 2502.08691) — LLM-ABM coupling.

**Fetch yourself (web):**
- Masad & Kazil, "Mesa: An Agent-Based Modeling Framework" (PROC. SciPy 2015) — original short paper.
- Kazil et al., "Mesa 3" (JOSS 2025) — current stable.
- Project Sid (arXiv 2411.00114) — civilizational-scale agent precedent.
- AgentScen 2025 workshop summary.
- Eisenstein / Buringh & van Zanden on printing-press diffusion 1450–1550 (single paper or short summary).

**Read yourself (matiswiki, short):**
- Search matiswiki for ABM / agent-based / Mesa concept pages.

---

# Deliverable (1): findings.md — concepts only

```
## ABM where it earns its place (3 sub-dynamics)
  - 3 sub-dynamics with: (a) what top-down misses; (b) why bottom-up wins.
## Mesa-to-graph data contract
  - Markdown table: Bryant field → Mesa attribute mappings.
  - Init / step / collect interfaces with explicit field-by-field flow.
## Boundary discipline rule
  - Aggregate-state-variable update permitted; graph edits forbidden.
  - Detection at integration time + failure mode.
## Worked example: printing-press diffusion 1450–1550 (pseudocode ≤30 lines)
  - Mesa-API-shape pseudocode (not runnable).
  - Graph-state integration at start + end of run.
  - Ground-truth comparison citation (Eisenstein / Buringh & van Zanden).
## LLM+ABM frontier review (≥3 papers)
  - AgentSociety, Project Sid, AgentScen 2025 (+ any 2026 work).
  - MVP-ready vs v2-watch verdict for each.
## Geels niche × ABM handoff (brief paragraph)
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~1800 words. Hard ceiling 2200. ABM is bounded sub-component, not architecture — keep tight.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — mesa-abm

status: DONE | BLOCKED

files_changed: [list]
word_count_findings: <int>
notes_files_count: <int>
sub_subagents_spawned: <int>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL          # NO mesa_diffusion_example.py despite old brief wording
  web_search_used: PASS|FAIL

self_pass_fail:
  structure: PASS|FAIL                       # all 7 sections present
  three_sub_dynamics_justified: PASS|FAIL    # 3 candidates with what-top-down-misses
  mesa_graph_contract: PASS|FAIL             # field-by-field markdown table
  boundary_rule_codified: PASS|FAIL          # detection + failure mode
  pseudocode_example: PASS|FAIL              # ≤30 lines Mesa-API-shape + ground-truth cite
  frontier_review: PASS|FAIL                 # ≥3 papers with MVP/v2 verdict
  geels_niche_handoff: PASS|FAIL             # paragraph
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  bryant_handles_used: PASS|FAIL             # data contract maps Bryant fields
  pearl_contrast_acknowledged: PASS|FAIL     # causal vs emergent distinction
  word_budget: PASS|FAIL                     # ≤2200
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 5 findings (v2): mesa-abm (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code** — concepts only. Even though the brief mentions `mesa_diffusion_example.py` as optional, that's a pre-v2 directive overridden here.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
