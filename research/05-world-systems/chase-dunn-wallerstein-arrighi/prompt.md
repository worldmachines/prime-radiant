You are a research subagent on the Prime Radiant project. You are a **Wave 4** agent producing the *world-systems* concept layer for the simulator. Wallerstein/Chase-Dunn/Arrighi supply (a) the uneven spatial distribution of every world-machine phase — not every polity is at the same point in the MM lifecycle; (b) Arrighi's hegemonic cycle (material expansion → financial expansion → signal crisis → terminal crisis), which is *directly* responsive to Rao's "American subsystem of the World Machine" framing in `2026-04-27.md`. **The American-subsystem trace is the highest-value deliverable for Rao's specific prompt.**

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (`world_system_position` per polity per year, hegemonic cycle phase boundaries with named years, MM-adoption-order test, American subsystem trace Venice→US→?). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Wallerstein's *Modern World-System* I–IV (4 books, dense), Arrighi's *The Long Twentieth Century* (Verso 1994/2010, ~400 pp.), *Adam Smith in Beijing* (Verso 2007), Chase-Dunn & Hall *Rise and Demise* (Westview 1997), full multi-page papers — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: core/semi-periphery/periphery criteria; Arrighi's material vs. financial expansion phases with dates; signal-crisis vs terminal-crisis markers; Venice→Genoa→Netherlands→Britain→US hegemonic succession; Chase-Dunn quantitative tests; page refs
- **Word budget**: 1000–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Wallerstein, *World-Systems Analysis: An Introduction* (Duke 2004) summary; Babones classifications; Bornschier/Chase-Dunn classifications; UC Riverside IROWS materials (irows.ucr.edu); Sabetti / Eric Nelson summaries on Venetian → American republican-thought transfer — fetch yourself with `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/chase-dunn-wallerstein-arrighi/` on branch `agent/chase-dunn-wallerstein-arrighi`.

The only files you should write:
- `research/05-world-systems/chase-dunn-wallerstein-arrighi/findings.md`
- `research/05-world-systems/chase-dunn-wallerstein-arrighi/notes/*.md`
- `research/05-world-systems/chase-dunn-wallerstein-arrighi/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Five load-bearing outputs:

1. **World-systems formalism with schema fields**: `world_system_position: enum {core | semi-periphery | periphery}` on every Bryant Polity per year (already referenced in earlier findings via `wallerstein_position` — confirm canonical spelling). Source classification data for 1500–2026 from Bornschier/Chase-Dunn, Babones, or equivalents. Plus Kondratiev cycle A/B-phase schema (~50 yr cycles).

2. **Hegemonic cycle phase data (Venice → US, with named phase-boundary years)**: markdown table for each hegemonic candidate (Genoa, Venice, Netherlands, Britain, US, China?) with material_expansion start/end, financial_expansion start/end, signal_crisis year, terminal_crisis year. Cite Arrighi *Long Twentieth Century* page refs. The 1970s US financial-expansion start, 2008 signal crisis, terminal crisis ~?? are the load-bearing US data points — must be named.

3. **MM-as-world-system: adoption-ordering test**: did MM legibility moves (cadastres, surnames, standard measures, currency standardization, postal systems, statistical bureaus) propagate core → semi-periphery → periphery in temporal order? Markdown table: legibility move | core-adopter year | semi-periphery-adopter year | periphery-adopter year | ordering confirmed Yes/No. ≥5 moves. Verdict on whether MM phase-position depends on world-system position.

4. **American subsystem trace 1776–2026 + forward sketch (HIGHEST VALUE — Rao's prompt)**: trace the US through-line from Venice (republican-thought reception by founders; Sabetti / Eric Nelson) → Netherlands (Hudson; Dutch financial infrastructure) → Britain (legal/cultural inheritance; Hume↔Franklin friendship) → US 1776 → US 1900 (hegemonic ascent) → US 1970s (financial-expansion start) → US 2008 (signal crisis) → US 2026 (terminal-crisis territory). Forward sketch 2026 → 2276 (250-yr horizon per Rao's USA-500 prompt): signal-crisis-still-running / terminal-crisis / post-hegemonic-subsystem trajectories with [CANON]/[EXTRAP] flags. Markdown timeline.

5. **Multi-polar DM transition: framework strain**: Arrighi assumes serial hegemony. If the DM is a moment of *no clear hegemonic successor* (China incomplete; EU-as-non-hegemon; multipolar/regional), what does world-systems theory say? Two scenarios in detail: (a) China-as-next-hegemon (Arrighi 2007 thesis); (b) structurally novel multi-polar / no-hegemon state. For each: implication for MM Dusk timing + DM landscape pressure.

Plus: explicit hookups — to Braudel's 8-hub anti-market inventory (Wave 1) which prefigures the hegemonic-city succession; to Sassen's DM-decentralization thesis (Wave 3) which extends/contradicts Arrighi's serial-hegemony framework; to Perez turning points (Wave 3) which interlock with signal/terminal crises.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis; Arrighi flagged especially relevant for 2026; Rao's "American subsystem" framing in the prompts at top)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; `wallerstein_position` canonical name.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema.
6. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/braudel-longue-duree/findings.md` — **methodological substrate**. Braudel's 8-hub anti-market succession (Champagne→Venice→Genoese→Antwerp→Amsterdam→London→NYC→digital) prefigures Arrighi's hegemonic succession. Use those hub names.
7. `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/sassen-global-cities/findings.md` — **dependency**. DM-decentralization thesis test + GlobalCity schema. Your multi-polar DM scenario depends on Sassen's results.
8. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — **dependency**. Turning-point timing ↔ signal-crisis timing.
9. `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/chase-dunn-wallerstein-arrighi/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Arrighi, *The Long Twentieth Century: Money, Power, and the Origins of Our Times* (Verso, 1994, 2010 ed.). Load-bearing for hegemonic-cycle phases and signal/terminal-crisis markers.
- Wallerstein, *The Modern World-System I* (Academic Press, 1974). Plus *World-Systems Analysis: An Introduction* (Duke, 2004) as compact intro.
- Arrighi, *Adam Smith in Beijing* (Verso, 2007). For multi-polar DM scenario (a).

**Fetch yourself (web):**
- UC Riverside IROWS materials (irows.ucr.edu) — Chase-Dunn quantitative datasets.
- Salvatore Babones on world-systems classifications — summary pages.
- Sabetti and Eric Nelson summaries on Venetian → American republican-thought transfer.
- Hume↔Franklin correspondence summaries.
- Wikipedia "Hegemonic stability theory" and "World-systems theory" for orientation.

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/david-s-landes.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/globalisation-as-inevitability-rhetoric.md`

---

# Deliverable (1): findings.md — concepts only

```
## World-systems formalism with schema fields
  - core / semi-periphery / periphery definitions.
  - `world_system_position: enum` field (canonical `wallerstein_position`).
  - Kondratiev A/B-phase schema.
## Hegemonic cycle phase data (Venice → US, with named years)
  - Markdown table per hegemon: material_expansion start/end, financial_expansion start/end, signal_crisis year, terminal_crisis year.
  - Page refs to Arrighi LTC.
## MM-as-world-system: adoption-ordering test
  - Markdown table: legibility move | core-year | semi-periphery-year | periphery-year | ordering confirmed.
  - ≥5 moves. Verdict on world-system → MM phase-position dependency.
## American subsystem trace 1776–2026 + forward sketch (HIGHEST VALUE)
  - Timeline: Venice → Netherlands → Britain → US 1776 → US 1900 → US 1970s → US 2008 → US 2026 → US 2276 (forward).
  - Forward 2026 → 2276 with [CANON]/[EXTRAP] flags.
## Multi-polar DM transition: framework strain
  - Scenario (a) China-as-next-hegemon (Arrighi 2007).
  - Scenario (b) structurally novel multi-polar / no-hegemon.
  - Implication for MM Dusk timing + DM landscape pressure.
## Hookups: Braudel hub succession + Sassen decentralization + Perez turning points
  - Brief paragraph each.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2800 words. Hard ceiling 3500.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — chase-dunn-wallerstein-arrighi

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
  world_systems_formalism_typed: PASS|FAIL      # wallerstein_position + Kondratiev
  hegemonic_cycle_data_complete: PASS|FAIL      # ≥4 hegemons × 4 phase-boundary years each
  mm_adoption_ordering_tested: PASS|FAIL        # ≥5 moves × 3 ring timing + verdict
  american_subsystem_trace: PASS|FAIL           # Venice→US→2276 timeline with [CANON]/[EXTRAP] forward
  multipolar_dm_scenarios: PASS|FAIL            # 2 scenarios with implications
  hookups_present: PASS|FAIL                    # Braudel/Sassen/Perez paragraphs
  citations_inline: PASS|FAIL                   # Arrighi/Wallerstein page refs
  world_machines_lens: PASS|FAIL                # MM/DM/LM
  bryant_handles_used: PASS|FAIL
  braudel_handles_used: PASS|FAIL               # 8-hub succession names
  sassen_handles_used: PASS|FAIL                # decentralization-thesis result
  perez_handles_used: PASS|FAIL                 # turning-point timing
  word_budget: PASS|FAIL                        # ≤3500
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 4 findings (v2): chase-dunn-wallerstein-arrighi (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
