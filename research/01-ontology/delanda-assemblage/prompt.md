You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *historical-specificity* concept layer for the simulator. DeLanda's assemblage theory is the parameter space Bryant lacks — explicit typed dimensions (territorialization ↔ deterritorialization, coding ↔ decoding) that map onto graph edits. *A Thousand Years of Nonlinear History* is the closest published precursor to the Prime Radiant.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles, named mechanisms, worked phase-transitions). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (DeLanda's *A Thousand Years*, *A New Philosophy of Society*, *Assemblage Theory*)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites

Spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (definitions, formalism, page refs, key quotes, limits)
- **Word budget** for the notes file (typically 800–1500 words)
- **Return contract**: just a 1-paragraph summary and the notes file path — do NOT let the sub-subagent dump full content back into your context

## 2. Web search for shorter content directly

Single articles, encyclopedia entries, podcast transcripts ≤2000 words, definition pages — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**. Local matiswiki concept pages are short — read yourself.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready to write: `ls notes/`, read each notes file, then synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing the sources you intend to (a) read yourself, (b) delegate.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/delanda-assemblage/` on branch `agent/delanda-assemblage`.

The only files you should write:
- `research/01-ontology/delanda-assemblage/findings.md`
- `research/01-ontology/delanda-assemblage/notes/*.md`
- `research/01-ontology/delanda-assemblage/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

DeLanda gives the parameter space Bryant lacks. Three load-bearing outputs:

1. **`(territorialization, coding)` ∈ [0,1]²** as continuous state variables per machine — typed and added to Bryant's StateVariable repertoire. Plus `line_of_flight` as a derived classifier.
2. **Three-flows decomposition decision** (lava/geology + biomass/biology + language/symbol): are these three orthogonal sub-graphs, or three views on a single graph, or edge labels? Pin it down with justification from *Thousand Years*.
3. **Three worked phase-transitions** from *A Thousand Years of Nonlinear History*: e.g., decline of medieval city autonomy ~1500, emergence of national vernaculars ~1500, industrial restructuring ~1800 — for each, show which nodes/edges flipped which axes (markdown tables with before/after `(territorialization, coding)` values).

Plus: MM/DM/LM mapping (MM = max coding + max territorialization; DM = deterritorialization + decoding; LM speculative as meta-assemblage); reconciliation with Pearl DAG (cycles → time-unrolled per Pearl findings); smallest-survivable sub-formalism + lost-in-translation note.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis at bottom)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; use canonical state-variable names.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — **dependency**. Bryant gives you the schema; your `(territorialization, coding)` plugs into its StateVariable list. Use Bryant's pinned EditOp vocabulary (`add_machine`, `add_path`, `reroute_path`, etc.) to ground your extension operations.
6. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` — for the time-unrolled-DAG reconciliation in section 4.
7. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/brief.md` — **YOUR brief**. Output spec at the bottom.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- DeLanda, *A Thousand Years of Nonlinear History* (Zone Books, 1997) — Introduction + 3 chapter openings (geological / biological / linguistic flows). Sample data rendering. This is the load-bearing source for the three-flows decomposition decision.
- DeLanda, *Assemblage Theory* (Edinburgh UP, 2016) — most operational text on the parameter space.
- DeLanda, *A New Philosophy of Society* (Continuum, 2006) — formal definition of assemblage.

**Fetch yourself (web):**
- DeLanda's "Markets and Antimarkets in the World Economy" — short essay, web-fetch.
- Recent (2020+) secondary scholarship on DeLanda's parameter formalism — use WebSearch.
- Any podcast / interview with DeLanda on the assemblage parameters.

**Read yourself (matiswiki, on-disk, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/contingent-vs-self-maintaining-assemblage.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/machinic-assemblage.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/entropy-and-assemblage-maintenance.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/territorialization.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/renewal-of-materialism.md`

---

# Deliverable (1): findings.md — concepts only

Structure (from brief, expanded for v2):

```
## Assemblage formalism — parameters as types
  - Define assemblage, contingent vs self-maintaining (page refs).
  - Markdown table: `territorialization` and `coding` as new StateVariables added to Bryant's repertoire.
    Fields: name, type ∈ {float}, range [0.0, 1.0], unit, wave_source = "wave2_delanda".
  - Markdown table: extension operations (`territorialize(node, ∆)`, `code(node, ∆)`, `line_of_flight(node)`) as named compositions over Bryant's EditOps.
## Three-flows decomposition: yes / no / how
  - Recommend one of: separate sub-graphs / edge labels / state-variable annotations.
  - Justify from *Thousand Years* structure. If edge labels, propose enum `Flow ∈ {lava, biomass, linguistic}`.
## Phase-transition examples (3+ worked, from *Thousand Years*)
  - For each: markdown table with before/after (territorialization, coding) per affected node; brief mechanism description; world-machine phase.
## Mapping onto MM/DM/LM optimization regimes
  - Confirm or refine the brief's provisional mapping with [CANON]/[EXTRAP] on LM claims per Wave 0.
## Reconciliation with Pearl DAG
  - State the resolution: time-unrolled DAG with intra-tick (territorialization, coding) updates. Reference Pearl findings' time_unroll formalism.
## Smallest-survivable sub-formalism + lost-in-translation
  - Two paragraphs.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2500 words. Hard ceiling 3200.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — delanda-assemblage

status: DONE | BLOCKED

files_changed:
  - research/01-ontology/delanda-assemblage/findings.md
  - research/01-ontology/delanda-assemblage/STATUS.md
  - research/01-ontology/delanda-assemblage/notes/<each notes file>

word_count_findings: <integer>
notes_files_count: <integer>
sub_subagents_spawned: <integer>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL
  web_search_used: PASS|FAIL

self_pass_fail:
  structure: PASS|FAIL                  # all 7 required headings
  parameter_handles_typed: PASS|FAIL    # (territorialization, coding) field|type|range|unit table
  phase_transitions_complete: PASS|FAIL # ≥3 worked transitions, each with before/after tables
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # MM/DM/LM mapping with [CANON]/[EXTRAP] on LM
  bryant_handles_used: PASS|FAIL        # extension ops grounded in Bryant EditOps
  pearl_reconciliation_present: PASS|FAIL # time-unrolled DAG note
  word_budget: PASS|FAIL                # ≤3200
  wave0_variables_referenced: PASS|FAIL # canonical names only

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; what was carried forward from Bryant findings>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): delanda-assemblage (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md notes.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md`. Then execute.
