You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *urban-scaling-laws* concept layer for the simulator. West (Santa Fe Institute) gives quantitative scaling laws that constrain what cities can plausibly do at a given size. Smil gives throughput numbers; West gives the exponents that bind throughputs to population. Together they keep the simulator honest at the city scale.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed scaling exponents per city, predicate pseudocode, schema decision). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For West's *Scale* (Penguin 2017), Santa Fe working papers, Bettencourt papers, Ortman et al. *Science Advances* paper — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: exponent values, datasets, time-stability tests, pre-modern applications
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Single Bettencourt papers (PNAS 2007, Science 2013), JRSI 2016, Ortman 2014 abstracts and summary figures — fetch yourself or delegate as appropriate. Matiswiki concept pages — read yourself.

## 3. Write notes to files, NOT memory

After EACH source, a file under `notes/`.

## 4. Compose findings.md from your notes files

When ready: `ls notes/`, read each notes file, synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md`.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/west-scaling-laws/` on branch `agent/west-scaling-laws`.

The only files you should write:
- `research/04-physical-substrate/west-scaling-laws/findings.md`
- `research/04-physical-substrate/west-scaling-laws/notes/*.md`
- `research/04-physical-substrate/west-scaling-laws/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs:

1. **Scaling-law formalism with canonical exponents**: typed `scaling_exponents: dict[indicator → β]` schema fragment with the canonical β values (infrastructure ~0.85; socioeconomic ~1.15; individual ~1.0). For each canonical indicator, cite Bettencourt et al. 2007 or West *Scale* page ref. Plug into Bryant's Place schema.
2. **`is_scaling_plausible(city, year) → bool` predicate** in pseudocode: takes a city's claimed throughputs (from Smil findings) + population + scaling exponents, flags divergent claims. Worked example: apply to Venice 1500 with Smil's throughput numbers, return result + diagnostic.
3. **City schema decision** (aggregation vs node): Smil findings already proposed cities as Places with throughputs as inputs/outputs. Confirm or refine. Cities should be Places (Bryant) containing Machines, but carry their own scaling state. Specify in a markdown table.

Plus: temporal stability of exponents (do β values shift across MM operation 1600–2000? Bettencourt & Lobo 2016 has data); pre-modern applicability (Ortman et al. 2014 on Mesoamerica); DM/LM scaling-signature hypotheses with [CANON]/[EXTRAP] flags.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant Place schema; your scaling fields plug into it.
6. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` — **dependency**. Smil's Northern Italy 1500 throughput table is your test bed. Your `is_scaling_plausible` predicate consumes Smil's outputs.
7. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/west-scaling-laws/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- West, *Scale* (Penguin, 2017) — canonical book; Ch. 6–9 on cities, Ch. 10 on companies (skip).
- Bettencourt et al., "Growth, innovation, scaling, and the pace of life in cities" (*PNAS*, 2007) — foundational urban paper.
- Bettencourt & Lobo, "Urban scaling in Europe" (*Journal of the Royal Society Interface*, 2016) — temporal-stability data.
- Ortman et al., "Settlement scaling and increasing returns in an ancient society" (*Science Advances*, 2014) — Mesoamerica; pre-modern applicability.

**Fetch yourself (web):**
- Santa Fe Institute working papers / talk transcripts on city scaling.
- Bettencourt 2013 *Science* "The origins of scaling in cities".

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/superlinear-scaling.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/geoffrey-west.md`

---

# Deliverable (1): findings.md — concepts only

```
## Scaling-law formalism with canonical exponents
  - Y = Y₀·N^β formula.
  - Markdown table: indicator | β value | source ref.
  - At minimum: road length, electrical cables, gas stations (infra), patents, wages, GDP, crime (socioeconomic), housing, water (individual).
  - `scaling_exponents: dict[indicator → β]` schema fragment, plugs into Bryant Place.
## Temporal stability of exponents (test result)
  - Do β values shift 1600–2000? Cite Bettencourt & Lobo 2016 or other.
  - If they shift, what does the shift signal?
## Pre-modern applicability
  - Cite Ortman et al. 2014.
  - Conclusion: do scaling laws apply to medieval and pre-Columbian cities? Confidence level.
## DM/LM scaling-signature hypotheses
  - MM city signature (high infra sub-linear, high socio super-linear).
  - DM city hypothesis (flatter? multi-regime?).
  - LM city hypothesis [EXTRAP] (sub-linear output curves?).
## City schema decision (aggregation vs node)
  - Markdown table: aggregation approach vs separate-node approach. Recommendation.
  - How does Smil's per-machine throughput compose with West's per-city aggregate?
## is_scaling_plausible predicate (pseudocode)
  - Signature + body in pseudocode.
  - Worked example: Venice 1500 with Smil throughputs → predicate result + diagnostic.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2200 words. Hard ceiling 2800.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — west-scaling-laws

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
  exponents_table_typed: PASS|FAIL      # canonical β values with source refs
  is_scaling_plausible_pseudocode: PASS|FAIL # signature + body + Venice 1500 worked example
  pre_modern_assessed: PASS|FAIL        # Ortman or equivalent cited
  temporal_stability_tested: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # MM/DM/LM signatures with [CANON]/[EXTRAP]
  bryant_handles_used: PASS|FAIL        # scaling fields plug into Place
  smil_handles_used: PASS|FAIL          # uses Smil throughputs in worked example
  word_budget: PASS|FAIL                # ≤2800

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): west-scaling-laws (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
