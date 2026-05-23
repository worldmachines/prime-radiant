You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *symmetric-actor* concept layer for the simulator. Latour's Actor-Network Theory (ANT) gives the symmetric treatment of human/non-human actors and the language of *translation* — how forces transmit across heterogeneous chains. Bryant absorbs much of this; your job is the *residue* that meaningfully improves the simulator.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles, named operations, state-variable proposals). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For books (Latour's *We Have Never Been Modern*, *Reassembling the Social*, *Modes of Existence*, *Facing Gaia*), full multi-page papers, long blog posts (>2000 words), long podcast transcripts — **do NOT read them yourself**.

Spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture
- **Word budget** (typically 800–1500 words)
- **Return contract**: just a 1-paragraph summary and the notes file path

## 2. Web search for shorter content directly

Single articles, encyclopedia entries (SEP entry on ANT), short podcasts, definition pages — fetch yourself with `WebFetch` / `WebSearch` aggressively. Local matiswiki concept pages are short — read yourself.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/`.

## 4. Compose findings.md from your notes files

When ready: `ls notes/`, read each notes file, then synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md`.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/latour-actor-network/` on branch `agent/latour-actor-network`.

The only files you should write:
- `research/01-ontology/latour-actor-network/findings.md`
- `research/01-ontology/latour-actor-network/notes/*.md`
- `research/01-ontology/latour-actor-network/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs:

1. **Translation as a typed sub-graph operation**: `translation_event(source, target, program, mediator)` — specify required fields and how it sits alongside Bryant's `add_path` / `reroute_path` operations. Where does it complement vs. duplicate Bryant?
2. **MM-as-modern-constitution**: identify 3 concrete MM mechanisms that are *purification* operations (fact/value, legal/political, science/society splits). Propose a measurable `purification_index` state variable: the gap between the constitution's claim and its hybrid-producing practice. Cite Wave 0 by canonical state-variable name.
3. **Hybrids ↔ MM by-products mapping test**: Rao's three hidden by-products (excess agency, information, scale) vs. Latour's proliferation of hybrids. Confirm or refute the mapping in detail. If it holds, propose how the simulator's `mm_byproduct_load` (Wave 0 canonical name; enum low|moderate|high|critical) interfaces with the `purification_index`.

Plus: ANT primitives ↔ Bryant schema mappings (actant_type field; black_box_depth); AIME modes-of-existence first-class vs emergent (politics/technology/economics likely first-class; reference/fiction likely emergent); identify 2 things Latour gives that Bryant has not absorbed.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis at bottom)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — **dependency**. Bryant inherits Latour; your job is the residue. Use Bryant's pinned schema fields and EditOp vocabulary.
6. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Latour, *We Have Never Been Modern* (Harvard UP, 1993) — the MM thesis from Latour's side; modern constitution + purification + hybrid proliferation.
- Latour, *Reassembling the Social* (Oxford UP, 2005) — methodological canonical statement.
- (Optional, if budget allows) Latour, *Down to Earth* / *Facing Gaia* — DM-era diagnosis.

**Fetch yourself (web):**
- Stanford Encyclopedia of Philosophy entry on Actor-Network Theory.
- Callon, "Some Elements of a Sociology of Translation" (1986) — short paper, web-fetch.
- John Law, "Notes on the Theory of the Actor-Network" (1992) — short paper.
- AIME (modes of existence) project documentation page.

**Read yourself (matiswiki):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/bruno-latour.md`

---

# Deliverable (1): findings.md — concepts only

```
## ANT primitives and their schema mappings (vs Bryant)
  - Actant, translation, black-boxing, modes of existence, hybrid.
  - Markdown table: ANT concept | Bryant equivalent | residue (what Latour adds).
## Translation as a typed sub-graph operation
  - `translation_event(source, target, program, mediator)` with required fields.
  - 4 moments (Callon: problematization, interessement, enrolment, mobilization) — how/whether to encode in schema.
  - Worked example: translation of "carbon emissions reduction" through IPCC + COP + national policy + utility regulation.
## MM-as-modern-constitution: purification as state variable
  - 3 concrete MM purification mechanisms.
  - `purification_index: float [0,1]` per polity with measurable proxy. Wave 0 hookup to `mm_byproduct_load`.
## Hybrids ↔ MM hidden by-products: testing the mapping
  - Markdown table: Rao by-product | Latour hybrid form | confirmed/refuted | mechanism.
  - Resolution: does the mapping hold? If yes, propose simulator interface.
## Modes of existence: first-class vs emergent
  - List which AIME modes (politics, law, technology, economics, religion, reference, fiction, etc.) are first-class nodes in the simulator vs emergent properties.
## What ANT gives that Bryant doesn't (≥2 additions)
  - Concrete proposals as either schema fields or LLM proposal-language operations.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2000 words. Hard ceiling 2600.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — latour-actor-network

status: DONE | BLOCKED

files_changed:
  - research/01-ontology/latour-actor-network/findings.md
  - research/01-ontology/latour-actor-network/STATUS.md
  - research/01-ontology/latour-actor-network/notes/<each>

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
  translation_op_typed: PASS|FAIL       # required fields specified
  purification_index_concrete: PASS|FAIL # measurable proxy with Wave 0 hookup
  hybrid_mapping_resolved: PASS|FAIL    # mapping table + verdict
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  bryant_residue_identified: PASS|FAIL  # ≥2 things Latour adds beyond Bryant
  word_budget: PASS|FAIL                # ≤2600
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): latour-actor-network (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
