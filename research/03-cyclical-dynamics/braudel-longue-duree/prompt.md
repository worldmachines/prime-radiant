You are a research subagent on the Prime Radiant project. You are a **Wave 1** agent producing the *methodological-temporality* concept layer for the simulator. Braudel's three temporal layers (longue durée / conjoncture / événement) and three-tier economy (material life / market / anti-market) underwrite every other historical brief. Your findings constrain the simulator's stepping cadence and its economic-layer schema.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles, named mechanisms, measurable proxies). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Braudel's *The Mediterranean*, *Civilization and Capitalism* I–III)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites

Spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (definitions, examples, quotes, page refs)
- **Word budget** for the notes file (typically 800–1500 words)
- **Return contract**: just a 1-paragraph summary and the notes file path — do NOT let the sub-subagent dump full content back into your context

Example sub-subagent dispatch (use this shape):

```
Agent(
  subagent_type="general-purpose",
  description="Read Braudel longue durée manifesto",
  prompt=\"\"\"
  Read Fernand Braudel's 1958 *Annales* paper "Histoire et sciences sociales: La longue durée"
  (English translations available; web-search for open-access PDF).

  Write 1000–1200 word structured notes to:
  /Users/aneeshsathe/.supacode/repos/prime-radiant/agent/braudel-longue-duree/research/03-cyclical-dynamics/braudel-longue-duree/notes/braudel-longue-duree-manifesto.md

  Capture: (1) precise definitions of the three temporal layers with examples,
  (2) Braudel's claim about which layer carries the most explanatory weight,
  (3) the relation to events as "surface foam," (4) which historical variables
  belong to which layer, (5) how the 100-year vs decadal vs annual stepping
  maps onto the layers, (6) key quotes (≤3, ≤50 words each).

  Return only: a 1-paragraph summary and the notes file path. Do not include
  the full notes in your response.
  \"\"\"
)
```

## 2. Web search for shorter content directly

Single articles, encyclopedia entries, secondary scholarship summaries — fetch yourself with `WebFetch` / `WebSearch` aggressively. Stanford Encyclopedia of Philosophy entries, JSTOR abstracts, single-page reviews — read yourself. Matiswiki concept pages — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/braudel-longue-duree/` on branch `agent/braudel-longue-duree`.

The only files you should write:
- `research/03-cyclical-dynamics/braudel-longue-duree/findings.md`
- `research/03-cyclical-dynamics/braudel-longue-duree/notes/*.md`
- `research/03-cyclical-dynamics/braudel-longue-duree/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Braudel underwrites the simulator's *methodological discipline*. Three load-bearing outputs:

1. **Sampling-rate mapping**: which state variables move at which Braudelian layer, and what stepping rate (100-yr / 25-yr / sub-25-yr) is required for each. The PRD already specifies variable steps (100-yr pre-1800; 25-yr post-1800); confirm or refine.
2. **Anti-market hub inventory** 1200–2026, with each hub characterized as a node-type in the Bryant schema (use `pace_layer`, `regime`, `wallerstein_position`, `world_machine_phase` fields from Wave 0 / Bryant).
3. **Mentalité proxy**: a measurable composite indicator that operationalizes Braudel's slow cognitive substrate, mapped onto Meadows leverage-point 2 (paradigm) and the Wave 0 phenomenology layer.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov-frame essay; short.
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` — PRD. Skim the Gap Analysis; Braudel ties into the sampling-rate decision and the schema's economic layers.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation.
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — **Wave 0 anchor**. Your three Braudelian layers will be mapped to Wave 0's state variables. Use canonical Wave 0 field names (`pace_layer`, `regime`, `wallerstein_position`, `world_machine_phase`, `legibility_coverage`, `fiat_progress_credibility`, `narrative_coherence`, `mm_byproduct_load`, etc.).
5. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/braudel-longue-duree/brief.md` — **YOUR brief**.
6. *Optional cross-references*: `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` (Bryant pilot — for schema field names) and `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/chase-dunn-wallerstein-arrighi/brief.md` (your anti-market inventory interlocks with Arrighi's hegemonic cycles).

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Braudel, "Histoire et sciences sociales: La longue durée" (*Annales*, 1958). **Most important; read first.** English translation in *On History* (1980) or via JSTOR.
- Braudel, *The Mediterranean and the Mediterranean World in the Age of Philip II* (1949) — methodological introduction + Part I (geography) only.
- Braudel, *Civilization and Capitalism, 15th–18th Century*, Volume III *The Perspective of the World* (1979) — anti-market hubs, world-economy framework.

**Fetch yourself (web):**
- Stanford Encyclopedia of Philosophy or *History and Theory* article summaries on Braudel and the Annales school.
- Recent (2020+) re-readings of Braudel in cliodynamics, economic history, world-systems contexts.
- Bernard Bailyn, "Braudel's Geohistory — A Reconsideration" (*Journal of Economic History*, 1951) — short critique, find it via web search.

**Read yourself (matiswiki, on-disk, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/fernand-braudel.md`
- Search for any matiswiki notes on "longue durée", "anti-market", "mentalité", "Annales".

---

# Deliverable (1): findings.md — concepts only

Follow this structure:

```
## Three-layer temporality with sampling-rate mapping
  - Define longue durée / conjoncture / événement with Braudel page refs.
  - Markdown table: Wave 0 state variable | Braudelian layer | recommended sampling rate | rationale.
  - Confirm or refine the PRD's variable-step regime (100-yr pre-1800; 25-yr post-1800).
## Three-tier economy as schema layers (proposal)
  - Define material life / market / anti-market with Braudel page refs.
  - Pin the schema decision: separate sub-graphs? edge labels? Recommend one and justify.
  - Map onto Bryant's machine/place/path triad (e.g., is the anti-market a class of machines, a path-type, or a place-type?).
## Mentalité as state variable
  - Propose a composite `mentalité_index` with named sub-components (literacy mix, dominant cosmology, governing temporal sense, etc.).
  - For each sub-component, give a measurable proxy and rough historical range per era (MM / DM / LM).
  - Mark [CANON] / [EXTRAP] flags on LM extrapolations per Wave 0 convention.
## Anti-market hub inventory 1200–2026
  - Markdown table: hub | dates | type (corporeal/incorporeal) | Bryant fields (pace_layer, gravitational_type, world_machine_phase) | one-line characterization.
  - Required hubs at minimum: Champagne fairs network (1200s), Genoese banker-merchants (1400s), Antwerp (1500s), Amsterdam (1600s), London City (1700s–1900s), Wall Street (1900s–), digital/networked anti-market formation (2000+).
## Critique: what Braudel misses about DM
  - Digital flows; networked rather than centered anti-market; post-national / sub-national mentalité formations; possibly LM phenomenology.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2200 words. Hard ceiling 2800.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. The supervisor will spot-check that notes exist for every source cited in findings.md.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/03-cyclical-dynamics/braudel-longue-duree/STATUS.md`:

```
# STATUS — braudel-longue-duree

status: DONE | BLOCKED

files_changed:
  - research/03-cyclical-dynamics/braudel-longue-duree/findings.md
  - research/03-cyclical-dynamics/braudel-longue-duree/STATUS.md
  - research/03-cyclical-dynamics/braudel-longue-duree/notes/<each notes file>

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
  structure: PASS|FAIL                  # all 5 required headings
  sampling_rate_table_present: PASS|FAIL
  anti_market_inventory_complete: PASS|FAIL  # all 7+ hubs typed against Bryant fields
  mentalite_proxy_concrete: PASS|FAIL   # composite with measurable sub-components
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # MM/DM/LM addressed; [CANON]/[EXTRAP] on LM
  word_budget: PASS|FAIL                # ≤2800
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues>
```

---

# Final step

Stage and commit ALL changes (`findings.md`, every file in `notes/`, `STATUS.md`) on the current branch with message: `Wave 1 findings (v2): braudel-longue-duree (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md notes.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md` listing the sources you intend to read yourself vs delegate. Then execute the plan.
