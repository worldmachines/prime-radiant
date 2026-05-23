You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *secular-cycle* concept layer for the simulator. Turchin's cliodynamics is the closest living analogue to the Prime Radiant — mathematical history with the Seshat databank. SDT supplies the ~50-year secular cycle as a plausible feedback structure for the socio-political layer.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (PSI computation pseudocode, time-unrolled DAG of one secular cycle, Perez phase-superposition test, Seshat variable mapping). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Turchin's books (*Secular Cycles*, *Ages of Discord*, *End Times*, *Great Holocene Transformation*), full multi-page papers (*Science Advances* 2022, *Futures* 2025) — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: PSI equations, MMP/EMP/SFS components, England 1485–1640 case, Seshat variable list, 2020 prediction post-mortem
- **Word budget**: 1000–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Turchin's Substack posts, *Futures* 2025 paper abstract, single Cliodynamics journal articles, Seshat GitHub README — fetch yourself or delegate as appropriate.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/turchin-structural-demographic/` on branch `agent/turchin-structural-demographic`.

The only files you should write:
- `research/03-cyclical-dynamics/turchin-structural-demographic/findings.md`
- `research/03-cyclical-dynamics/turchin-structural-demographic/notes/*.md`
- `research/03-cyclical-dynamics/turchin-structural-demographic/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files. **Do NOT write `cycle_example.py`** despite the brief mentioning it — that's an old pre-v2 brief directive that this v2 prompt overrides.

---

# Your role

Four load-bearing outputs (Turchin earns a higher word budget):

1. **SDT formalism with equations**: define PSI, MMP, EMP, SFS in prose-equation form (`PSI(year) = MMP × EMP / SFS` or whichever form Turchin/Nefedov 2009 use). Cite *Secular Cycles* page refs.
2. **Time-unrolled DAG of one secular cycle** (worked example): England 1485–1640 OR Han China 200 BCE–8 CE. Show every node, every edge, the structural equations, and the resulting PSI trajectory at 25-yr or 50-yr ticks. Use Pearl findings' `time_unroll` format. This is the load-bearing deliverable.
3. **Turchin × Perez phase-superposition analysis**: do the ~50yr socio-political cycle (Turchin) and ~50yr techno-economic cycle (Perez) superpose constructively (in-phase) or destructively (out-of-phase)? Identify ≥2 historical phase-alignment events and what happened at each.
4. **Seshat operationalization**: identify the 20–30 Seshat variables most directly required to compute PSI for any polity-century. Mark coverage for pre-1500 Old World vs post-1500. Cite Seshat GitHub structure. Note the Whitehouse/Slingerland retraction.

Plus: WM-transition clustering hypothesis test (does MM→DM transition ~2015–2025 line up with predicted Turchin instability peak ~2020 by coincidence or necessity?); limits/failure modes (SDT breaks where?).

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis; Turchin is in the priority reading list)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor. Pearl findings already use Turchin's POP/EOVR/FSCL/INST variables — preserve those names.
5. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` — **dependency**. Use Pearl's `time_unroll` format for your worked example. Pearl already encoded a Turchin cycle as illustrative; your job is the full England 1485–1640 encoding.
6. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/meadows-system-dynamics/findings.md` — if available; otherwise Meadows brief.
7. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/turchin-structural-demographic/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Turchin & Nefedov, *Secular Cycles* (Princeton UP, 2009) — canonical text with equations + worked historical cases including England 1485–1640. Load-bearing.
- Turchin, *Ages of Discord* (Beresta Books, 2016) — US application; 2020 prediction.
- Turchin, *End Times* (Penguin, 2023) — post-mortem on the 2020 prediction.

**Fetch yourself (web):**
- Turchin et al., "Disentangling the evolutionary drivers of social complexity" (*Science Advances*, 2022) — Seshat-based.
- Turchin SDT + AI paper in *Futures* 2025: https://www.sciencedirect.com/science/article/pii/S0016328725000060
- Turchin Substack: https://peterturchin.substack.com/p/seshat-and-ai
- Seshat GitHub README: https://github.com/Seshat-Global-History-Databank/seshat
- Cliopatria Nature paper 2025: https://www.nature.com/articles/s41597-025-04516-9 — abstract + variable list.
- Whitehouse/Slingerland 2021 retraction note (Nature).

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/secular-cycles.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/social-development-index.md`

---

# Deliverable (1): findings.md — concepts only

```
## SDT formalism with equations
  - MMP, EMP, SFS, PSI definitions with prose equations and page refs.
## Time-unrolled DAG of one secular cycle (worked example) — LOAD-BEARING
  - England 1485–1640 OR Han 200 BCE–8 CE: every node + every edge + structural equations + PSI trajectory at 25-yr or 50-yr ticks.
  - Use Pearl findings' time_unroll format (see Pearl findings §DAG-vs-cycle for the format).
  - Markdown adjacency list, not Python.
## Turchin × Perez phase-superposition analysis
  - In-phase vs out-of-phase test.
  - ≥2 historical phase-alignment events and outcomes.
## WM-transition clustering hypothesis (test result)
  - Does MM→DM ~2015–2025 line up with Turchin's predicted peak ~2020?
  - Coincidence or necessity? Propose mechanism.
## Seshat operationalization (variable list, coverage map)
  - 20–30 Seshat variables required for PSI.
  - Coverage: pre-1500 Old World vs post-1500. Sparsity flags.
  - Whitehouse/Slingerland 2021 retraction note inline.
## Limits and failure modes
  - Where SDT breaks (probable: micro-states; multi-ethnic empires; hyper-modern post-industrial polities). Concrete examples.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~3500 words. Hard ceiling 4500. Turchin earns a higher budget because the formalism is dense and the operational payoff is large.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — turchin-structural-demographic

status: DONE | BLOCKED

files_changed: [list]
word_count_findings: <int>
notes_files_count: <int>
sub_subagents_spawned: <int>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL          # NO cycle_example.py despite old brief wording
  web_search_used: PASS|FAIL

self_pass_fail:
  structure: PASS|FAIL
  sdt_equations_present: PASS|FAIL      # MMP/EMP/SFS/PSI defined with equations
  time_unrolled_worked_example: PASS|FAIL # England 1485–1640 or Han full adjacency + PSI trajectory
  perez_superposition_analyzed: PASS|FAIL # ≥2 historical events
  wm_clustering_tested: PASS|FAIL       # MM→DM ~2020 lineup
  seshat_variables_mapped: PASS|FAIL    # ≥20 variables with coverage flags
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  pearl_handles_used: PASS|FAIL         # time_unroll format
  word_budget: PASS|FAIL                # ≤4500
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): turchin-structural-demographic (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code** — concepts only. Even if the brief mentions `cycle_example.py`, that's an old directive overridden by v2 methodology.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
