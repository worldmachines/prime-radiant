You are a research subagent on the Prime Radiant project. You are a **Wave 1** agent producing the *physical-substrate* concept layer for the simulator. Smil's energy and materials throughputs are the **conservation-law check** that keeps the simulator honest over 10+ steps — without it, the LLM edit loop will silently violate physics.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles named with field name + type + unit + range; mechanism predicates with worked examples). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Smil's *Energy and Civilization*, *How the World Really Works*, *Growth*, *Making the Modern World*)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites

Spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (numerical values, units, time series, page refs)
- **Word budget** for the notes file (typically 800–1500 words)
- **Return contract**: just a 1-paragraph summary and the notes file path

Example sub-subagent dispatch (use this shape):

```
Agent(
  subagent_type="general-purpose",
  description="Read Smil Energy and Civilization",
  prompt=\"\"\"
  Read Vaclav Smil's *Energy and Civilization: A History* (MIT Press, 2017),
  focusing on Chapters 4–6 (early modern energy regime, fossil transition,
  industrial society) which cover the 1500–1900 CE arc most relevant to MM.

  If the book is not on disk, web-search for open-access excerpts, IEA historical
  energy reviews, and BP Statistical Review summary data.

  Write 1200–1500 word structured notes to:
  /Users/aneeshsathe/.supacode/repos/prime-radiant/agent/smil-energy-materials/research/04-physical-substrate/smil-energy-materials/notes/smil-energy-civilization.md

  Capture: (1) primary energy mix per era (medieval / early modern / industrial / 20th c.),
  including ballpark joules-per-capita-per-year figures, (2) EROI ratios for key fuel
  systems (firewood, coal, crude oil, natural gas, nuclear, hydro, solar PV, wind),
  with the civilizational-complexity threshold (~5-10:1) explicitly cited, (3) the
  four pillars (steel, cement, ammonia, plastics) — annual production figures and
  energy intensity, (4) Northern Italy 1500 CE specifically: estimated joules/capita,
  primary fuel sources, ~5 key throughputs for Venice, Florence, the Arsenale.

  Return only: a 1-paragraph summary and the notes file path.
  \"\"\"
)
```

## 2. Web search for shorter content directly

Single articles, IEA reports, BP Statistical Review entries, USGS commodity summaries, FAOSTAT entries, podcast transcripts ≤2000 words — fetch yourself with `WebFetch` / `WebSearch` aggressively. Use them especially for the Northern Italy 1500 throughput estimates (Renaissance maritime energy, Venetian arsenal output) and the modern EROI trajectory (2000–2026).

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. Never compose findings.md from memory.

## 5. Cost discipline

Your budget is shared across you and any sub-subagents. Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing the sources you intend to (a) read yourself, (b) delegate.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/smil-energy-materials/` on branch `agent/smil-energy-materials`.

The only files you should write:
- `research/04-physical-substrate/smil-energy-materials/findings.md`
- `research/04-physical-substrate/smil-energy-materials/notes/*.md`
- `research/04-physical-substrate/smil-energy-materials/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

The PRD's Top-5 gap #1 (schema) includes Throughput as a load-bearing sub-class — Smil specifies what goes in it. Three load-bearing outputs:

1. **`Throughput` schema fragment** (markdown table; no `.py`) with required fields, allowed `commodity` values, allowed `units`, expected ranges.
2. **Northern Italy 1500 throughput table** — energy and materials throughputs for ~5 seed machines (Venice, Florence, the Arsenale, Medici Bank, papal states). Required for the PRD's Northern Italy spike.
3. **`conservation_check` predicate** — pseudocode (not Python) that defines when an LLM-proposed edit violates energy/materials balance. The simulator's honesty depends on this.

Plus: MM Dusk EROI trajectory mapping to Tainter (when does MM run out of energy to sustain complexity?); DM energy-regime characterization; LM energy-shift hypothesis with [CANON]/[EXTRAP] flags.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov-frame essay; short.
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` — PRD. Read the Gap Analysis; Smil throughputs are conservation-check for gap #1 schema and gap #4 validation.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation.
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — **Wave 0 anchor**. LM state variables include `new_nature_density`, `capture_resistance_index`, `generative_ai_soc_proximity` — your LM energy-shift hypothesis should attach to these. Use canonical Wave 0 field names exactly.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` and `brief.md` — Bryant schema (Throughput is a sub-class in Bryant's pinned schema; your fields plug into it).
6. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Smil, *Energy and Civilization: A History* (MIT Press, 2017) — canonical historical text; focus Ch.4–6.
- Smil, *How the World Really Works* (Viking, 2022) — four pillars; modern operational summary.
- Smil, *Growth: From Microorganisms to Megacities* (MIT Press, 2019) — scaling and growth dynamics.
- Eric Chaisson, *Cosmic Evolution* (Harvard UP, 2001) — energy-rate-density formalism. Specifically the modern-society ~500k erg/s/g figure and the metric definition.

**Fetch yourself (web):**
- IEA World Energy Outlook summaries (2020+) and historical energy statistics.
- BP Statistical Review of World Energy (latest annual) for fossil mix data.
- US EIA primary energy data, USGS mineral commodity summaries (steel, cement, copper, aluminum).
- EROI papers (Hall, Lambert, Murphy lineage; "Net Energy Cliff" papers 2020+).
- Solar PV / wind LCOE and EROI updates 2020+.

**Read yourself (matiswiki, on-disk, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/vaclav-smil.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/eric-chaisson.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/energy-rate-density.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/eroi-thresholds.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/solar-as-flow-vs-fossil-as-stock.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/machines-as-energy-regimes.md`

---

# Deliverable (1): findings.md — concepts only

Follow this structure:

```
## Throughput formalism (typed, with required fields & allowed values)
  - Markdown table: field | type | required | allowed values / unit | source
  - Allowed `commodity` enum: coal | oil | gas | electricity | biomass | nuclear | hydro | solar | wind | steel | cement | ammonia | plastic | aluminum | copper | water | food_kcal | ...
  - Allowed `units` per commodity (joules, tonnes, kWh, etc.)
  - Plug into Bryant's `Throughput` slot (cross-reference Bryant fields)
## Per-machine energy assignments for Northern Italy 1500 seed
  - Markdown table: machine | primary energy commodity | annual throughput | unit | source citation
  - At minimum: Venice (city aggregate), Florence (city aggregate), Arsenale (industrial), Medici Bank (none meaningful energetically, but include materials), papal states (institutional aggregate)
  - Include `energy_rate_density` (erg/s/g) per machine if computable
## MM Dusk EROI trajectory + Tainter mapping
  - Markdown table or timeline: year | crude oil EROI | rationale | source
  - 1900, 1950, 2000, 2026, +three 2100 scenarios (low / base / high)
  - Cross-reference Tainter marginal-benefit-of-complexity curve (Tainter brief is in 03-cyclical-dynamics; for now just gesture at it)
  - When does MM run out of energy to sustain its complexity? — pinned date range with confidence interval
## DM energy regime characterization
  - Is DM fossil-with-renewable-augmentation, or a different energy logic?
  - Hypothesis: distributed renewables ↔ DM push-machine logic; centralized fossil ↔ MM pull-machine logic. Test against evidence.
## LM energy-shift hypothesis
  - If LM requires a distinct energy regime, what is it? (Fusion? Solar abundance? Algae? Distributed micro-generation?)
  - For each candidate, estimated timeline and feasibility.
  - Mark [CANON] / [EXTRAP] flags per Wave 0 convention.
  - Energy-rate-density (Chaisson) as candidate LM operationalization — does ERD continue rising under each LM scenario?
## Conservation-check predicate (pseudocode)
  - Pseudocode signature: `is_energy_balanced(graph, year) → (bool, list[violation])`
  - Pseudocode body: per-polity sum of energy inputs vs outputs vs storage, with tolerance band
  - Worked example: apply the predicate to Northern Italy 1500 → does it pass? Where are the gaps?
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~3000 words. Hard ceiling 3800.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. The supervisor will spot-check that notes exist for every source cited in findings.md.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/04-physical-substrate/smil-energy-materials/STATUS.md`:

```
# STATUS — smil-energy-materials

status: DONE | BLOCKED

files_changed:
  - research/04-physical-substrate/smil-energy-materials/findings.md
  - research/04-physical-substrate/smil-energy-materials/STATUS.md
  - research/04-physical-substrate/smil-energy-materials/notes/<each notes file>

word_count_findings: <integer; result of `wc -w findings.md`>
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
  throughput_schema_typed: PASS|FAIL    # field | type | allowed | unit table present
  northern_italy_table_complete: PASS|FAIL  # ≥5 machines, numeric throughputs with sources
  conservation_predicate_pseudocode: PASS|FAIL   # signature + body + worked example
  eroi_trajectory_with_sources: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # MM/DM/LM addressed; [CANON]/[EXTRAP] on LM
  word_budget: PASS|FAIL                # ≤3800
  bryant_handles_used: PASS|FAIL        # Throughput plugs into Bryant schema
  wave0_variables_referenced: PASS|FAIL # canonical names only

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues>
```

---

# Final step

Stage and commit ALL changes (`findings.md`, every file in `notes/`, `STATUS.md`) on the current branch with message: `Wave 1 findings (v2): smil-energy-materials (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md notes.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md` listing the sources you intend to read yourself vs delegate. Then execute the plan.
