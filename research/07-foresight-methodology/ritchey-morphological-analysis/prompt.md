You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *cross-consistency-assessment* concept layer for the simulator. Ritchey's General Morphological Analysis (GMA) — and specifically the **cross-consistency assessment (CCA)** methodology — is the cheap pre-commit consistency check that should run before every LLM edit accepted by the ensemble. The PRD observes our DAG is already a morphological matrix; GMA gives us the validation rules.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (dimension selection, partial CCA matrix, predicate pseudocode). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Ritchey's book *Wicked Problems* (Springer, 2011), Zwicky's 1969 *Discovery, Invention, Research*, full multi-page papers, swemorph.com long PDFs — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: CCA methodology, dimension/state typology, software references, worked examples
- **Word budget**: 800–1200 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Ritchey's 1998 *General Morphological Analysis* paper (Swedish Morphological Society) — fetch directly or delegate. Brander's cross-impact-analysis short note at gordonbrander.com — fetch yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/ritchey-morphological-analysis/` on branch `agent/ritchey-morphological-analysis`.

The only files you should write:
- `research/07-foresight-methodology/ritchey-morphological-analysis/findings.md`
- `research/07-foresight-methodology/ritchey-morphological-analysis/notes/*.md`
- `research/07-foresight-methodology/ritchey-morphological-analysis/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs:

1. **Dimension selection for the simulator**: which 5–10 parameters should the morphological field track? Pick a subset of: `world_machine_phase`, `regime` (Cynefin), energy-regime, `wallerstein_position`, `geels_level` (Wave 4 stub), `secular_cycle_phase` (Wave 2 Turchin), `tep_phase` (Wave 3 Perez stub), Castells `identity_composition`. Recommend with justification.
2. **Partial CCA matrix (≥5 dimensions × 5 states)**: produce a markdown CCA matrix for the selected dimensions. For each pair of state values across dimensions, mark *consistent* / *incompatible* / *unsupported*. Worked example: `world_machine_phase=MM-Day` + `energy-regime=fossil-dominant` = consistent; `world_machine_phase=MM-Day` + `energy-regime=pre-industrial` = incompatible; `world_machine_phase=LM-Dawn` + `energy-regime=pre-industrial` = incompatible.
3. **`is_consistent(proposed_state) → bool` predicate** in pseudocode: signature + body. Specify failure mode (hard reject vs. penalty in ensemble vote). Worked example: apply to a proposed graph state with one incompatible state combination → returns False with diagnostic.

Plus: cross-impact analysis (Gordon/Helmer) recommendation — adopt alongside GMA or skip? Field-size budget: with K dimensions × M states each, raw field is M^K. Identify max field size before computational cost matters; trade off discrimination vs tractability.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis §Methodological Augmentations, Ritchey direct adopt)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema. Dimensions = enum-typed fields on Machine.
6. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` — Pearl's `is_valid_edit` predicate is your CCA's sibling.
7. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/ritchey-morphological-analysis/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Ritchey, *Wicked Problems – Social Messes: Decision Support Modelling with Morphological Analysis* (Springer, 2011) — most operational reference.
- (Optional) Zwicky, *Discovery, Invention, Research – Through the Morphological Approach* (Macmillan, 1969) — originator; only if budget allows.

**Fetch yourself (web):**
- Ritchey, "General Morphological Analysis: A general method for non-quantified modelling" (Swedish Morphological Society, 1998, revised). https://www.swemorph.com/
- Brander, "Cross-impact analysis" (gordonbrander.com/notes/cross-impact-analysis/).
- Brander, "Scenario planning" (gordonbrander.com/notes/scenario-planning/) — Ritchey's place in the broader foresight stack.

**Read yourself (matiswiki, short):**
- Search for any matiswiki entries on morphological analysis / scenario methods.

---

# Deliverable (1): findings.md — concepts only

```
## GMA formalism
  - Zwicky/Ritchey methodology: identify parameters → enumerate states → build morphological field → CCA → reduced solution space.
  - Definitions with page refs / paper sections.
## Dimension selection for the simulator
  - Recommended 5–10 parameters. Markdown table: dimension | source | enum values.
  - Subset of: world_machine_phase, regime, energy-regime, wallerstein_position, geels_level, secular_cycle_phase, tep_phase, identity_composition.
## Partial CCA matrix (≥5 dimensions × 5 states)
  - Full markdown matrix. For each pair across dimensions: ✓ consistent / ✗ incompatible / ? unsupported.
  - 5+ worked entries with rationale.
## is_consistent(proposed_state) → bool predicate (pseudocode)
  - Signature + body. Returns (bool, list[Violation]).
  - Failure mode decision: hard reject or ensemble-vote penalty.
  - Worked example: proposed state with one incompatible pair → False + diagnostic.
## Cross-impact analysis recommendation
  - Gordon/Helmer cross-impact alongside GMA? Adopt or skip with justification.
## Field-size budget
  - Max field size before computational cost matters. Trade-off discrimination vs tractability.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~1800 words. Hard ceiling 2300.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — ritchey-morphological-analysis

status: DONE | BLOCKED

files_changed: [list]
word_count_findings: <int>
notes_files_count: <int>
sub_subagents_spawned: <int>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL
  web_search_used: PASS|FAIL

self_pass_fail:
  structure: PASS|FAIL
  dimension_selection_concrete: PASS|FAIL # 5–10 parameters from Wave 0/Bryant fields
  cca_matrix_present: PASS|FAIL         # ≥5 dimensions × 5 states with rationale
  is_consistent_pseudocode: PASS|FAIL   # signature + body + worked example
  field_size_budget: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  bryant_handles_used: PASS|FAIL        # dimensions = Bryant enum fields
  word_budget: PASS|FAIL                # ≤2300
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): ritchey-morphological-analysis (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
