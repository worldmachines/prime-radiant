You are a research subagent on the Prime Radiant project. You are a **Wave 3** agent producing the *transnational-flows-and-expulsions* concept layer for the simulator. Sassen's global-cities thesis (1991) plus *Expulsions* (2014) give the city-as-flows-node ontology + the DM's structural dark side (people, biomes, capital expelled from systems they once inhabited).

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (GlobalCity sub-type with command-function fields, `expulsion_index` per polity with worked 10-polity 2000–2026 trace, city-vs-state precedence reconciliation, DM-decentralization thesis test). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Sassen's books (*The Global City* 1991/2001, *Expulsions* 2014, *Cities in a World Economy* 5th ed.), full multi-page papers, long blog posts (>2000 words), long podcast transcripts — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: global-city criteria, command-function definition, expulsion typology, polarization thesis, page refs
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Sassen, "The Global City: Introducing a Concept" (*Brown Journal of World Affairs*, 2005) — short, accessible. GaWC (Loughborough) summary rankings + Alpha/Beta/Gamma classification. Recent interviews and short papers. Fetch via `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/sassen-global-cities/` on branch `agent/sassen-global-cities`.

The only files you should write:
- `research/05-world-systems/sassen-global-cities/findings.md`
- `research/05-world-systems/sassen-global-cities/notes/*.md`
- `research/05-world-systems/sassen-global-cities/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Five load-bearing outputs:

1. **`GlobalCity` sub-type schema**: a Bryant Place sub-type with fields for command-function-density, headquarters_count, business_services_share_of_gdp, financial_services_share, network_centrality_in_inter_city_flows, labour_polarization_index (high-end professional / low-wage service ratio). Each field with type, range, unit, data source (e.g., GaWC, AT Kearney Global Cities Index, McKinsey). Markdown schema-fragment table. Plug into Bryant Place + Massey flows-first refinements + Castells `Flow` sub-class.

2. **`expulsion_index` per polity + ≥10-polity 2000–2026 trace**: composition spec — `expulsion_index = w1·structural_unemployment + w2·displacement_rate + w3·extraction_to_investment_ratio + w4·ecological_loss`. Specify weights and data sources (ILO, UNHCR, World Bank, IPCC, etc.). Worked table: 10 polities at 2000 / 2010 / 2020 / 2026 with values + rationale. Spread of polities matters (US, EU, China, India, Brazil, Russia, Mexico, Nigeria, Indonesia, Bangladesh).

3. **City-vs-state precedence reconciliation**: Sassen says cities increasingly drive global dynamics; Turchin's polity-level SDT assumes states drive. Propose the simulator's reconciliation: a typed `flow_aggregation_level: enum {city | metro | sub_national | national | trans_national}` per Path. When does each level dominate? Specify the dominance-shift rule using Wave 0 state variables (e.g., `wallerstein_position`, `pluralism_index`, `mm_byproduct_load`).

4. **DM-era global-city decentralization thesis test**: Sassen's original (1991) named NY / London / Tokyo as the top tier. Test the hypothesis that DM-era global cities have decentralized (Dubai, Singapore, Mumbai, São Paulo, Shenzhen, Lagos rising). Use GaWC 2010 vs 2024 rankings. Markdown table: top-20 1991 vs 2024 + verdict + mechanism.

5. **LM-city candidates ≥3 (speculative)**: which present-day cities show LM signals (capture-resistance affordances, alternative-economy presence, ecological re-integration, local food/energy autonomy)? Candidates might include Copenhagen, Portland (OR), Auckland, Curitiba, Pondicherry, Detroit-rebuild, etc. For each: which Wave 0 LM variables it manifests (`capture_resistance_index`, `liveness_temporal_coupling`, `self_organized_criticality_proximity`), with [EXTRAP] flags.

Plus: explicit hookup to Massey's flows-first Place + Castells's `Flow` sub-class (Wave 2). `GlobalCity` extends Bryant Place via Massey's `flows_in/out: list[Flow]` and the Castells Layer-3 programmer-elite Machine type.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Sassen honorable mention + Calvino constraint pipeline)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; MM Dusk + DM transition mechanisms; LM speculation.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant Place schema; your GlobalCity sub-types it.
6. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/massey-for-space/findings.md` — **dependency**. flows_in/out, local_time_rate, power_geometry_position.
7. `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` — **dependency**. Castells `Flow` sub-class + Layer-3 programmer elites; expulsion intersects with real-virtuality saturation.
8. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/west-scaling-laws/findings.md` — West city scaling; complements GlobalCity command-function density.
9. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/braudel-longue-duree/findings.md` — Braudel 8-hub anti-market inventory; Sassen extends Braudel's hub history into DM.
10. `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/sassen-global-cities/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Sassen, *The Global City: New York, London, Tokyo* (Princeton UP, 1991 / 2001 2nd ed.) — canonical.
- Sassen, *Expulsions: Brutality and Complexity in the Global Economy* (Harvard UP, 2014) — DM dark side.
- Sassen, *Cities in a World Economy* (Sage, 5th ed. 2018) — updated empirical.

**Fetch yourself (web):**
- Sassen, "The Global City: Introducing a Concept" (*Brown Journal of World Affairs*, 2005) — short.
- GaWC research network at Loughborough: classification 2010, 2020, 2024.
- Recent (2024–26) AT Kearney Global Cities Index summaries.
- One Sassen interview / talk on Expulsions (post-2014).

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/aspatial-globalisation.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/power-geometry.md`

---

# Deliverable (1): findings.md — concepts only

```
## GlobalCity sub-type schema (Bryant Place sub-type)
  - Markdown table: field | type | range | unit | data source.
  - At minimum: command_function_density, headquarters_count, business_services_share,
    financial_services_share, network_centrality, labour_polarization_index.
  - How it composes with Massey flows-first Place + Castells Flow + West scaling.
## Expulsion index composition + ≥10-polity trace
  - Composition formula with weights.
  - Markdown table: polity | 2000 | 2010 | 2020 | 2026 | rationale.
## City-vs-state precedence reconciliation
  - `flow_aggregation_level` enum proposal.
  - Dominance-shift rule with Wave 0 state variable triggers.
## DM-era global-city decentralization thesis test
  - GaWC 2010 vs 2024 top-20 table.
  - Verdict (decentralizing? multipolar?) + mechanism.
## LM-city candidates (≥3, speculative)
  - For each: city, LM signals, Wave 0 LM-variable manifestations, [EXTRAP] flags.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2500 words. Hard ceiling 3200.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — sassen-global-cities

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
  structure: PASS|FAIL                          # all 6 sections present
  globalcity_subtype_typed: PASS|FAIL           # 6+ fields with type/range/unit/source
  expulsion_index_concrete: PASS|FAIL           # composition formula + ≥10-polity × 4-timepoint table
  city_vs_state_reconciled: PASS|FAIL           # flow_aggregation_level + dominance-shift rule
  dm_decentralization_tested: PASS|FAIL         # 2010 vs 2024 table + verdict
  lm_city_candidates: PASS|FAIL                 # ≥3 with Wave 0 LM-variable manifestations
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL                # MM/DM/LM with [CANON]/[EXTRAP] on LM
  bryant_handles_used: PASS|FAIL
  massey_handles_used: PASS|FAIL                # flows_in/out, local_time_rate, power_geometry
  castells_handles_used: PASS|FAIL              # Flow sub-class + programmer Machine
  word_budget: PASS|FAIL                        # ≤3200
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 3 findings (v2): sassen-global-cities (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
