You are a research subagent on the Prime Radiant project. You are a **Wave 3** agent producing the *productive-capability* concept layer for the simulator. Hidalgo's ECI / Product Space gives **quantitative discipline on what a place can plausibly produce** — directly constraining which new machines the LLM edit agent can propose at a given polity/year. The Atlas of Economic Complexity is real, freely accessible data (1962–present) keyed to country/city sophistication scores.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (ECI + product_basket schema fragment, `can_produce_next` predicate pseudocode, historical validation table, pre-1962 proxies). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Hidalgo & Hausmann's *Atlas of Economic Complexity* (MIT Press, 2014), Hidalgo's *Why Information Grows* (Basic Books, 2015), full *Science* / *Nature Physics* papers, long blog posts (>2000 words), the OEC documentation site (multi-page) — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: ECI formula, Product Space construction, proximity definition, path-dependency examples, time-series shape, page refs
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

OEC summary pages, atlas.cid.harvard.edu summary, Hidalgo interviews / talks, short *Nature Physics* perspective — fetch via `WebFetch` / `WebSearch`. Matiswiki concept pages are short — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/hidalgo-economic-complexity/` on branch `agent/hidalgo-economic-complexity`.

The only files you should write:
- `research/04-physical-substrate/hidalgo-economic-complexity/findings.md`
- `research/04-physical-substrate/hidalgo-economic-complexity/notes/*.md`
- `research/04-physical-substrate/hidalgo-economic-complexity/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Five load-bearing outputs:

1. **ECI / Product Space formalism with schema fragment**: define ECI (composite measure from export-basket diversity × non-ubiquity), Product Space (network of products linked by capability proximity), proximity (conditional co-export probability), capabilities (latent productive knowledge). Schema fragment as new StateVariables on Bryant Place/Polity: `eci: float`, `product_basket: list[ProductCode]`, `capability_bundle: list[Capability]`. Plug into Bryant's Place schema.

2. **Historical validation on ≥20 polities 1962–2023**: pull OEC trajectories for representative polities (mix of MM-core, MM-Dusk, MM-periphery, rising DM hubs — e.g., US, UK, Germany, Japan, China, India, South Korea, Singapore, Vietnam, Brazil, Mexico, Argentina, Russia, Saudi Arabia, UAE, Nigeria, Kenya, Ethiopia, Italy, France, Netherlands). Markdown table of ECI at 1962 / 1980 / 2000 / 2020 / 2023 with brief rationale where the trajectory aligns or diverges from known history.

3. **`can_produce_next(polity, product, year) → (bool, list[reason])` predicate (pseudocode)**: signature + body. Specify the proximity threshold θ (Hausmann/Hidalgo use density ≈ 0.20 as the working empirical threshold). Worked example: apply to ONE concrete case — e.g., "can Vietnam in 2010 plausibly add semiconductors to its basket given its 2010 capability bundle?" — return result + diagnostic. This is what the LLM edit agent will call when proposing new Machines.

4. **Pre-1962 ECI proxies proposal**: OEC starts 1962. For 1200–1962 (which is most of MM operation phase), propose proxies. Candidates: Maddison GDP per capita (rough but historically deep); trade-route involvement (Wave 1 Braudel anti-market hub presence); technological diffusion (printing-press adoption, mechanical clocks, gun foundries, ship types); per-capita energy throughput (Wave 1 Smil). For each proxy: which capability-cluster it best signals, confidence level, what it misses.

5. **Product Space evolution + LM product candidates (≥5)**: test whether Product Space structure shifts across MM Day → MM Dusk → DM ascent (1962 → 1990 → 2010 → 2023). Hypothesis: MM Product Space was centralized; DM is becoming more multi-modal. Then speculate on LM product categories with rationale (open-source software, decentralized infrastructure, fermentation-economy, repair-economy outputs, etc.). [CANON]/[EXTRAP] flags per Wave 0 convention.

Plus: explicit hookup to West's scaling laws (Wave 2). ECI signals capability density; West's β_socioeconomic signals city-level productive return on density. The two compose: high-ECI hubs at large N exhibit superlinear socioeconomic output. Briefly note the composition rule.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Hidalgo is an honorable mention with concrete simulator hook)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant Place schema; your fields plug into it.
6. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` — Smil per-machine Throughputs (capability ↔ throughput composition).
7. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/west-scaling-laws/findings.md` — West Place scaling (ECI × β interaction).
8. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/braudel-longue-duree/findings.md` — Braudel anti-market hubs (pre-1962 proxy candidates).
9. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/hidalgo-economic-complexity/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Hidalgo & Hausmann et al., *The Atlas of Economic Complexity* (MIT Press, 2014). Load-bearing.
- Hidalgo, *Why Information Grows* (Basic Books, 2015) — philosophical framing.
- Hidalgo et al., "The product space conditions the development of nations" (*Science*, 2007).

**Fetch yourself (web):**
- atlas.cid.harvard.edu — Atlas summary pages.
- oec.world — OEC summary; recent country dashboards for trajectory data.
- Hidalgo, "Economic complexity: from useless to keystone" (*Nature Physics*, 2018, perspective).
- Recent ECI-update commentary (~2024–25).

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/cesar-hidalgo.md`

---

# Deliverable (1): findings.md — concepts only

```
## ECI / Product Space formalism with schema fragment
  - ECI definition, Product Space construction, proximity, capabilities.
  - Markdown table: new StateVariables on Bryant Place/Polity (`eci`, `product_basket`, `capability_bundle`).
## Historical validation (≥20 polities 1962–2023)
  - Markdown table: polity | ECI 1962 | 1980 | 2000 | 2020 | 2023 | rationale.
## can_produce_next predicate (pseudocode + worked example)
  - Signature: `can_produce_next(polity, product, year) → (bool, list[reason])`.
  - Body with proximity threshold θ.
  - Worked example: one concrete case.
## Pre-1962 ECI proxies proposal
  - Markdown table: candidate proxy | capability-cluster signal | confidence | what it misses.
## Product Space evolution: era shifts
  - Test MM Day → Dusk → DM with OEC trajectories.
## LM product candidates (≥5)
  - With [CANON]/[EXTRAP] flags.
## West scaling × ECI composition rule
  - Brief note on how β_socio and ECI compose at the city level.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2500 words. Hard ceiling 3200.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — hidalgo-economic-complexity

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
  structure: PASS|FAIL                   # all 8 sections present
  eci_formalism_typed: PASS|FAIL         # ECI + Product Space + proximity defined
  schema_fragment_concrete: PASS|FAIL    # eci/product_basket/capability_bundle as StateVariables
  historical_validation_complete: PASS|FAIL  # ≥20 polities × 5 timepoints
  can_produce_next_pseudocode: PASS|FAIL # signature + body + worked example with θ
  pre_1962_proxies: PASS|FAIL            # ≥3 named with capability mapping
  product_space_evolution: PASS|FAIL     # MM Day → Dusk → DM tested
  lm_product_candidates: PASS|FAIL       # ≥5 with rationale + flags
  west_composition_noted: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  bryant_handles_used: PASS|FAIL
  smil_handles_used: PASS|FAIL           # throughput-capability composition
  word_budget: PASS|FAIL                 # ≤3200
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 3 findings (v2): hidalgo-economic-complexity (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
