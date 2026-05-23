You are a research subagent on the Prime Radiant project. You are a **Wave 3** agent producing the *techno-economic-cycle* concept layer for the simulator. Perez's 5 (now 6) techno-economic paradigms (TEPs) give the ~50-year economic cycle that pairs with Turchin's socio-political cycle to supply the timing skeleton of the MM operation phase (1600–2000) and early DM (2000–).

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed (paradigm, phase) tuple as a schema field, worked phase assignments per polity per year, Turchin × Perez interlock with named decades). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Perez's *Technological Revolutions and Financial Capital* (Edward Elgar 2002), Brad DeLong's *Slouching Towards Utopia* (2022), Perez 2010 *Cambridge Journal of Economics* paper, Perez & Murray Leach 2015, full multi-page papers, long blog posts (>2000 words), long podcast transcripts — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: TEP-by-TEP dates (irruption / turning point / maturity), phase definitions, financial-real decoupling diagnostics, page refs
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Perez's website (carlotaperez.org), short HBR/Brookings/IIASA pieces on TEP 6, Mazzucato adjacent shorts, single articles on TEP 5→6 transitioning — fetch yourself with `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready: `ls notes/`, read each notes file, synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Write `notes/plan.md` before anything else.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/perez-techno-economic/` on branch `agent/perez-techno-economic`.

The only files you should write:
- `research/03-cyclical-dynamics/perez-techno-economic/findings.md`
- `research/03-cyclical-dynamics/perez-techno-economic/notes/*.md`
- `research/03-cyclical-dynamics/perez-techno-economic/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Five load-bearing outputs:

1. **TEP formalism with phase typology**: define the 5 (or 6) TEPs since 1771 with canonical dates + the 5 phases (irruption, frenzy, turning_point, synergy, maturity). Propose the schema `tep_phase: enum`, `tep_paradigm: enum` (`tep1_industrial | tep2_steam_railways | tep3_steel_electricity | tep4_oil_auto | tep5_ict | tep6_ai_biotech`) as new fields on Machine/Polity (Bryant). Cite Perez 2002 page refs.

2. **Worked phase assignments 1700–2026 for ≥5 polities** (UK, US, India, China, Brazil — diverse coverage): full markdown table, one row per polity-century, populated with `(paradigm, phase)`. Where a polity lags or leads the global paradigm, note explicitly.

3. **Turchin × Perez interlock historical record (load-bearing)**: identify decades where Turchin PSI peak aligned with a Perez turning point (1849, 1893, 1929, 1971, 2007, ~2030?) and decades where they were out of phase. Use Turchin findings' POP/EOVR/FSCL/INST values where available. **Hypothesis test**: do world-machine transitions cluster at Perez turning points? Verdict + mechanism.

4. **Pre-1771 proto-paradigm candidates**: needed for MM construction phase (~1200–1600). Identify ≥3 proto-paradigms (papal revolution? printing press? double-entry bookkeeping? Atlantic shipping?) with criteria they meet (general-purpose tech, ~50-yr cycle, financial-real decoupling marker, etc.). For each: estimated irruption / maturity / turning point dates.

5. **TEP 6 current-phase assessment** + **multipolar TEP rollout adaptation**: as of 2026, which Perez phase is TEP 6 (AI/biotech) in? Cite the standard Perez markers (decoupling, speculative bubble, productive lag). Address the China-as-installer vs US-as-installer asymmetry (Perez assumed a global hegemon; we have multipolar rollout — propose the schema extension, e.g., `(paradigm, phase, regional_installer_id)`).

Plus: the `tep_phase_to_wm_transition_probability` lookup as a **markdown table** (rows = (paradigm, phase), columns = MM-Dawn/Day/Dusk/DM-Dawn/Day, cells = prior probability bias). The brief mentions this as a "lookup"; deliver as a table, not a runnable structure.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis; Perez is in the priority reading list and methodological augmentations)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor (canonical state-variable names). Especially relevant: MM Dawn/Day/Dusk timing, DM ascent.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema; your `(paradigm, phase)` fields plug into Machine/Polity StateVariables.
6. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/turchin-structural-demographic/findings.md` — **dependency**. Use Turchin's PSI trajectory and the POP/EOVR/FSCL/INST canonical names. The interlock analysis (your output #3) is the joint deliverable.
7. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Perez, *Technological Revolutions and Financial Capital* (Edward Elgar, 2002) — canonical statement; load-bearing.
- Perez, "Technological revolutions and techno-economic paradigms" (*Cambridge Journal of Economics*, 2010) — synthesis paper.
- DeLong, *Slouching Towards Utopia* (2022) — post-1870 economic framing; for MM operation-phase macro narrative.
- Perez & Murray Leach, "Beyond the Crisis: Dimensions of a New Way of Life" (2015) — DM-era diagnosis.

**Fetch yourself (web):**
- carlotaperez.org talks/papers index (latest on TEP 5→6).
- Recent (2024–26) commentary on AI/biotech as TEP 6 (frenzy vs turning point); Mazzucato adjacent.
- Orthogonal Bet / Long Now talks on pace layers and TEPs if any.

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/argument-of-progress.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/fiat-progress.md`

---

# Deliverable (1): findings.md — concepts only

```
## TEP formalism with phase typology
  - 5 (or 6) TEPs since 1771 with canonical dates (irruption / turning point / maturity).
  - 5 phases (irruption, frenzy, turning_point, synergy, maturity) with definitions.
  - Schema: `tep_paradigm: enum`, `tep_phase: enum` added to Bryant Machine/Polity StateVariables.
  - Page refs to Perez 2002.
## Worked phase assignments 1700–2026 (≥5 polities)
  - Markdown table: polity × century → (paradigm, phase). UK, US, India, China, Brazil minimum.
  - Note lag/lead deviations from the global paradigm.
## Turchin × Perez interlock historical record (LOAD-BEARING)
  - Markdown table: decade | Turchin PSI direction | Perez turning point | aligned/counter-phase | WM transition occurred? | mechanism.
  - WM-cluster hypothesis test: verdict + ≥3 named decades + mechanism.
## Pre-1771 proto-paradigm candidates (≥3)
  - For each: name, criteria met, estimated irruption / maturity / turning-point dates.
  - Spans MM construction phase (~1200–1600).
## TEP 6 (AI/biotech) current-phase assessment
  - As of 2026, current phase + diagnostic markers.
  - Cite financial/productive decoupling indicators.
## Multipolar TEP rollout adaptation
  - China-as-installer vs US-as-installer asymmetry.
  - Schema extension proposal (e.g., `regional_installer_id`).
## tep_phase_to_wm_transition_probability lookup (markdown table)
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~3000 words. Hard ceiling 3800.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

Write at `research/03-cyclical-dynamics/perez-techno-economic/STATUS.md`:

```
# STATUS — perez-techno-economic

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
  structure: PASS|FAIL                  # all 8 sections present
  tep_formalism_typed: PASS|FAIL        # paradigm + phase enums with dates
  polity_phase_assignments_complete: PASS|FAIL  # ≥5 polities × 4 centuries with (paradigm, phase)
  turchin_interlock_analyzed: PASS|FAIL # ≥3 named decades with alignment verdict + mechanism
  pre_1771_proto_paradigms: PASS|FAIL   # ≥3 candidates with criteria
  tep6_phase_assessment: PASS|FAIL      # current phase + diagnostic markers
  multipolar_extension: PASS|FAIL
  transition_probability_table: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # MM/DM with [CANON]/[EXTRAP] on LM
  bryant_handles_used: PASS|FAIL        # tep_phase / tep_paradigm fields plug into Machine/Polity
  turchin_handles_used: PASS|FAIL       # uses POP/EOVR/FSCL/INST and Turchin time_unroll references
  word_budget: PASS|FAIL                # ≤3800
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 3 findings (v2): perez-techno-economic (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md`. Then execute.
