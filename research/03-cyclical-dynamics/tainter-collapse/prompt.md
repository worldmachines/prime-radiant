You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *collapse-mechanism* concept layer for the simulator. Tainter's "declining marginal returns to complexity" is the cleanest operational mechanism for collapse. The MM's Dusk phase (~2000–2200) and the Medieval Machine's collapse (~1300–1600) are central simulator outputs — modelling them requires Tainter.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (computable marginal-benefit proxy, backward-test outputs, MM Dusk signatures, pre-modern collapse scripts). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Tainter's books (*Collapse of Complex Societies*, *Drilling Down*), Ward-Perkins or Heather on Rome, Greer's *The Long Descent*, full multi-page papers — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: definitions, marginal-benefit framing, Roman case study, energy-returns linkage to Smil
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Tainter 2006 *Ecological Complexity* paper (short), single Cliodynamics articles, Soviet collapse historiography summaries, single articles on Khmer/Maya/Ottoman collapse — fetch via web or delegate as appropriate.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/tainter-collapse/` on branch `agent/tainter-collapse`.

The only files you should write:
- `research/03-cyclical-dynamics/tainter-collapse/findings.md`
- `research/03-cyclical-dynamics/tainter-collapse/notes/*.md`
- `research/03-cyclical-dynamics/tainter-collapse/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs:

1. **Marginal-benefit proxy proposal**: a computable metric. Candidates: GDP per unit of regulation; energy-throughput per unit of legibility; infrastructure-maintenance burden per capita. Pick one and justify. Link explicitly to Smil's EROI trajectory (`marginal_benefit_of_complexity ∝ EROI - threshold`).
2. **Backward tests: late Western Rome (300–500 CE) + late Soviet Union (1970–1991)**: compute the proxy and show it crosses zero within a decade of historical collapse. Markdown tables with proxy values per decade, plus diagnostic note for each case.
3. **MM Dusk-phase signature**: ≥3 concrete signatures of the MM as a Dusk-phase Tainter society in 2026 (regulatory bloat? administrative overhead? infrastructure debt? energy-return decline?). For each, operationalize with a Wave 0 state variable. Markdown table.

Plus: "differently complex" vs "lower complex" — does Tainter's framework allow for transition to different complexity (not just less)? If not, propose how the simulator extends Tainter for the DM/LM case (capture-resistance is *differently* complex, not less complex). Pre-modern collapse case scripts: 5–8 historically attested collapses (Bronze Age, Late Roman West, Maya Classic, Khmer Empire ~1430, Ming→Qing, Ottoman late, Spanish Empire late, USSR) with expected Tainter signature pre-scripted.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; canonical variable names. MM Dusk-phase characterization is your test bed.
5. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` — **dependency**. Smil's EROI trajectory + MM Dusk EROI section. Your marginal-benefit proxy links to Smil's energy throughput.
6. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/tainter-collapse/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Tainter, *The Collapse of Complex Societies* (Cambridge UP, 1988) — canonical text. Load-bearing.
- Tainter & Patzek, *Drilling Down* (Springer, 2012) — energy-returns framing for collapse.
- (Optional) Ward-Perkins, *The Fall of Rome* (Oxford UP, 2005) and Heather, *The Fall of the Roman Empire* (Oxford UP, 2006) — for the Roman case study, only if budget allows.

**Fetch yourself (web):**
- Tainter, "Social complexity and sustainability" (*Ecological Complexity*, 2006) — short paper.
- Soviet collapse summaries (Gaidar; energy-input data 1970–1991).
- Greer, *The Long Descent* — short blog summary if not full book.

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/eroi-thresholds.md`
- Search for other Tainter / collapse concept pages.

---

# Deliverable (1): findings.md — concepts only

```
## Tainter formalism (computable variables)
  - Complexity, energy throughput per unit complexity, marginal benefit curve, collapse threshold.
  - Definitions with page refs to *Collapse of Complex Societies*.
## Marginal-benefit proxy proposal
  - Recommend one of: GDP per unit regulation / energy throughput per legibility / infrastructure burden per capita.
  - Justify. Link to Smil EROI: `marginal_benefit_of_complexity ∝ EROI − threshold`.
  - Schema: `marginal_benefit_of_complexity: float` per polity per year on Bryant Place.
## Backward tests: Western Rome (300–500 CE) + Soviet Union (1970–1991)
  - Markdown tables: decade | proxy value | source | rationale.
  - For each: show proxy crosses zero within a decade of historical collapse.
## MM Dusk-phase signature (≥3 concrete markers in 2026)
  - Markdown table: signature | measurable proxy (Wave 0 state variable) | current value | direction.
## "Differently complex" vs "lower complex" extension proposal
  - Does Tainter allow transition to *different* complexity? If not, propose WM-framework extension.
  - Tie to DM/LM (capture-resistance as differently-complex).
## Pre-modern collapse case scripts
  - 5–8 collapses with: dates | proxy expected trajectory | scorecard entry for backward simulation.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2200 words. Hard ceiling 2800.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — tainter-collapse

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
  marginal_benefit_proxy_concrete: PASS|FAIL # one named proxy linked to Smil EROI
  backward_tests_complete: PASS|FAIL    # Rome + USSR both with markdown tables
  mm_dusk_signature_concrete: PASS|FAIL # ≥3 signatures with Wave 0 proxies
  pre_modern_cases_scripted: PASS|FAIL  # 5–8 cases
  differently_complex_extension: PASS|FAIL # proposal for DM/LM departure
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  smil_handles_used: PASS|FAIL
  word_budget: PASS|FAIL                # ≤2800
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): tainter-collapse (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
