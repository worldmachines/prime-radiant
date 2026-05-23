You are a research subagent on the Prime Radiant project. You are a **Wave 4** agent producing the *transition-mechanism* concept layer for the simulator. Geels's Multi-Level Perspective (MLP) on sociotechnical transitions gives us *how transitions actually happen* between niche, regime, and landscape at 25–50 yr timescales — exactly our 25-yr step resolution. This fills the gap between Turchin/Perez (high altitude) and Smil (low altitude).

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (3-level schema fields, 4-pathway typology with detection criteria, landscape_pressure typed sub-class, US horse→car worked example, DM-niche-inside-MM case studies). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Geels's books and full *Research Policy* papers (the 2002 and 2007 papers are multi-page), Smith/Voß/Grin 2010, Geels 2019 *Current Opinion* review, long blog posts (>2000 words), long podcast transcripts — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: the 3 levels' definitions, the 4 pathways' detection criteria, MLP critiques, US horse→car case study facts, page refs
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Single MLP review abstracts, sustainable-transitions-research-network notes, short Geels interviews, definition pages — fetch yourself with `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/geels-multi-level-perspective/` on branch `agent/geels-multi-level-perspective`.

The only files you should write:
- `research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md`
- `research/03-cyclical-dynamics/geels-multi-level-perspective/notes/*.md`
- `research/03-cyclical-dynamics/geels-multi-level-perspective/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Five load-bearing outputs:

1. **MLP 3-level formalism with schema fields**: define niche (protected high-variation space), regime (locked-in dominant configuration), landscape (slow exogenous context). Add `level: enum {niche, regime, landscape}` field on Bryant Machine. Worked example mapping ≥6 present-day machines onto the 3 levels (e.g., regulatory-sandbox = niche; ICE-auto-regime = regime; climate-change = landscape).

2. **Pathway typology with detection criteria (LOAD-BEARING)**: 4 pathways (transformation, reconfiguration, technological substitution, de-alignment/re-alignment) per Geels & Schot 2007. For EACH pathway: definition + 3–5 observable detection criteria using Wave 0/1/2 state variables and Bryant fields. Encoded as a `transition_pathway: enum` label on transition events. Markdown table.

3. **US horse→car transition (1900–1950) worked example**: apply the pathway typology to this canonical case. Markdown table: decade | niche activity | regime stress | landscape pressure | pathway-class verdict (per-decade) | overall classification. Use Smil throughputs (horse population, gasoline tonnage) + Bryant Path types.

4. **DM-niche-inside-MM case studies (≥3) + landscape_pressure schema**: identify ≥3 concrete DM-flavored niches that existed inside the MM operation phase (Lunar Society, vernacular print culture, Spinoza/Bayle/Hume heretical circles, etc.). For each: characterize in Geels' terms (protected by what; what regime element it incubated; what landscape pressure activated it). Plus: `landscape_pressure` as a typed sub-class with fields (`name`, `target_regimes: list[Machine.id]`, `intensity: float`, `pace_layer: enum`, `polity_scope: enum`). Inventory of 5–10 present-day landscape pressures with values.

5. **Perez × Geels coupling + LM landscape sensor**: which Geels pathway corresponds to each Perez phase (irruption / frenzy / turning_point / synergy / maturity)? Most importantly: turning_point typically = de-alignment/re-alignment by default, but technological_substitution if the niche is mature. Markdown table. Plus: propose a sensor for "LM landscape coming online" using Wave 0 LM variables (`capture_resistance_index`, `liveness_temporal_coupling`, `self_organized_criticality_proximity`). What threshold pattern indicates the LM landscape has locked in? [CANON]/[EXTRAP] flags.

Plus: Gramsci Gap reconciliation. Wave 2 Meadows findings flagged the Gramsci Gap (1970–2025) as the dual-paradigm overlay resisting the rung-2 single-switch model. Geels' de-alignment/re-alignment IS the Gramsci Gap mechanism. Confirm this interpretation in a brief paragraph.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Geels is in the priors stack; flagged as filling the Turchin↔Smil gap)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; canonical state-variable names. LM speculation.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema. Your `level` and `transition_pathway` fields plug into Machine and edit events.
6. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/turchin-structural-demographic/findings.md` — PSI; Geels regime stress maps onto Turchin SDT stress.
7. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — **dependency**. Perez phases ↔ Geels pathways is your output #5.
8. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` — Smil throughputs for the horse→car worked example.
9. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/meadows-system-dynamics/findings.md` — Gramsci Gap reconciliation.
10. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Geels, "Technological transitions as evolutionary reconfiguration processes" (*Research Policy*, 2002). Foundational MLP paper.
- Geels & Schot, "Typology of sociotechnical transition pathways" (*Research Policy*, 2007). Pathway typology.
- Geels, "Socio-technical transitions to sustainability: A review of criticisms and elaborations of the Multi-Level Perspective" (*Current Opinion in Environmental Sustainability*, 2019). Latest synthesis.

**Fetch yourself (web):**
- Smith, Voß & Grin, "Innovation studies and sustainability transitions" (*Research Policy*, 2010) — short secondary view if accessible.
- Sustainability Transitions Research Network (STRN) summary materials.
- US horse-to-car timeline data (Smil's *Energy in World History* has the data; if not on disk, web-search 1900–1950 horse/car/gasoline statistics).

**Read yourself (matiswiki, short):**
- Search matiswiki for MLP / sociotechnical transition concept pages.

---

# Deliverable (1): findings.md — concepts only

```
## MLP 3-level formalism with schema fields
  - Niche / regime / landscape definitions.
  - `level: enum` field on Bryant Machine.
  - 6 present-day worked examples mapping machines onto levels.
## Pathway typology with detection criteria (LOAD-BEARING)
  - Markdown table: pathway | definition | 3–5 detection criteria (Wave 0/1/2 vars).
  - 4 pathways (transformation, reconfiguration, technological substitution, de-alignment/re-alignment).
## US horse→car transition (1900–1950) worked example
  - Decade-by-decade markdown table with niche/regime/landscape activity + per-decade pathway verdict.
  - Smil throughputs (horse pop, gasoline tonnage) anchored.
## DM-niche-inside-MM case studies (≥3) + landscape_pressure schema
  - 3 niches with Geels-term characterization.
  - landscape_pressure sub-class: 5 fields specified + 5–10 present-day pressures inventoried.
## Perez × Geels coupling + Gramsci Gap reconciliation
  - Markdown table: Perez phase → Geels pathway with conditions.
  - Gramsci Gap = de-alignment/re-alignment paragraph.
## LM landscape sensor proposal
  - Wave 0 LM-variable threshold pattern that indicates LM landscape lock-in.
  - With [CANON]/[EXTRAP] flags.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2800 words. Hard ceiling 3500.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — geels-multi-level-perspective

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
  structure: PASS|FAIL                          # all 7 sections present
  mlp_levels_typed: PASS|FAIL                   # level enum + 6 machine examples
  pathway_typology_detection_criteria: PASS|FAIL # 4 pathways × 3–5 detection criteria each
  horse_car_worked_example: PASS|FAIL           # per-decade table 1900–1950 + verdict
  dm_niches_in_mm: PASS|FAIL                    # ≥3 case studies
  landscape_pressure_typed: PASS|FAIL           # 5-field schema + 5–10 present-day pressures
  perez_coupling: PASS|FAIL                     # Perez phase → Geels pathway table
  gramsci_gap_reconciled: PASS|FAIL             # paragraph
  lm_landscape_sensor: PASS|FAIL                # threshold pattern proposal
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL                # MM/DM/LM with [CANON]/[EXTRAP]
  bryant_handles_used: PASS|FAIL
  perez_handles_used: PASS|FAIL
  smil_handles_used: PASS|FAIL
  word_budget: PASS|FAIL                        # ≤3500
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 4 findings (v2): geels-multi-level-perspective (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
