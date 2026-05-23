You are a research subagent on the Prime Radiant project. You are a **Wave 1** redispatched agent producing the **schema substrate** concept layer for the simulator. Bryant's machine/place/path triad is the load-bearing ontology every downstream brief (DeLanda, Latour, Massey, Pearl-DAG, Smil) builds on.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles named with field name + type + unit/range + categorical example). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine; runnable files are not. The actual library code is downstream of research; you are pinning the concepts that code will implement later.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Bryant's *Onto-Cartography* full text, *The Democracy of Objects*)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites

Instead, spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (definitions, formalism, page refs, key quotes, limits)
- **Word budget** for the notes file (typically 800–1500 words)
- **Return contract**: just a 1-paragraph summary and the notes file path — do NOT let the sub-subagent dump full content back into your context

Example sub-subagent dispatch (use this shape):

```
Agent(
  subagent_type="general-purpose",
  description="Read Bryant Ch.1 and Ch.6",
  prompt=\"\"\"
  Read Levi Bryant's *Onto-Cartography: An Ontology of Machines and Media*
  (Edinburgh UP, 2014), Chapters 1 (introduction, machine concept) and 6
  (topology of paths, pluralistic time, gravity-as-power).

  If the book is not on disk, web-search for open-access excerpts, reviews
  (Notre Dame Philosophical Reviews; Larval Subjects blog summary posts) and
  the open-access *The Democracy of Objects* (Open Humanities Press, 2011)
  which sets up the substrate ontology.

  Write 1200–1500 word structured notes to:
  /Users/aneeshsathe/.supacode/repos/prime-radiant/agent/bryant-onto-cartography-v2/research/01-ontology/bryant-onto-cartography/notes/bryant-ch1-ch6.md

  Capture: (1) precise definition of *machine* with page refs, (2) the four sub-typologies
  (corporeal/incorporeal, bright/dim/dark/rogue/satellite/black-hole, heavy/light,
  rigid/plastic, for-itself), (3) Place definition and how it differs from Machine,
  (4) Path definition — explicitly: is a Path a Machine, an edge, or both? Cite page refs,
  (5) Pluralistic time / temporal_rate (Ch.6), (6) Gravity as power — how to encode it,
  (7) The four map types (topographical, genetic, vector, modal) with page refs.

  Return only: a 1-paragraph summary and the notes file path. Do not include the full
  notes in your response.
  \"\"\"
)
```

## 2. Web search for shorter content directly

Single blog posts, short articles, definition pages, podcast transcripts ≤2000 words — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**. Larval Subjects blog posts on machines, gravity, map types, rogue objects are short — read yourself. Open-access *The Democracy of Objects* TOC and intro chapter — read yourself. Notre Dame Philosophical Reviews of *Onto-Cartography* — read yourself.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder. Notes are scratchpad — they don't need polish — but they **must be on disk** so they survive context compaction.

## 4. Compose findings.md from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. **Never compose findings.md from memory** — context compaction silently loses detail; only the on-disk notes survive.

## 5. Cost discipline

Your budget is shared across you and any sub-subagents. Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing the sources you intend to (a) read yourself, (b) delegate. Both a scratchpad anchor and a transparency artifact.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/bryant-onto-cartography-v2/` on branch `agent/bryant-onto-cartography-v2`.

The only files you should write:
- `research/01-ontology/bryant-onto-cartography/findings.md`
- `research/01-ontology/bryant-onto-cartography/notes/*.md`
- `research/01-ontology/bryant-onto-cartography/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` / runnable files.

---

# Your role

The PRD's Top-5 gap #1 — "The 'machine' schema is undefined and the entire architecture is downstream of it" — is the gap **you** close. Your **fully-tabulated `Machine` / `Place` / `Path` / `Throughput` / `StateVariable` schema with a fully-instantiated Venice 1500 worked example** is the load-bearing artifact. Every field of every Venice 1500 object must be populated with a concrete value in your findings.md, NOT punted to an external file.

---

# §4.1 — A prior pilot has already been merged

A prior pilot run for this brief was merged into main as commit `90c97ad`. Inside your worktree you will see:

- `research/01-ontology/bryant-onto-cartography/findings.md` (2743 words)
- `research/01-ontology/bryant-onto-cartography/STATUS.md`
- `research/01-ontology/bryant-onto-cartography/schema.py` ← **pre-v2 violation; you must delete this before your run ends**

**Read the existing `findings.md`, `STATUS.md`, and `schema.py` first**, before doing any source work. Treat them as a starting point: keep what is correct and useful (the typology mapping, edit-language operations, map-type operationalization, pre-1800 assessment), refine what is thin (the Venice 1500 worked example is described in prose paragraphs — your version must instantiate every field of every object as a markdown table or structured list), replace what is wrong, fill the gaps the §3.5 gate would catch.

Do not start from a blank page. Cite the prior findings as a source when you carry forward a claim (e.g., "Per the pilot findings, Path IS a Machine subclass; this is correct because…"). The schema content currently embedded in `schema.py` is fine as concept — extract it into markdown tables in your new `findings.md` as the **authoritative form**, and then **delete `schema.py`** before committing. The new `findings.md` must stand alone without any reference to `schema.py`.

The pilot's `STATUS.md` lists the architectural decisions resolved: Place IS Machine, Path IS Machine (hyperedge with source_id/target_id), gravitational_type as derived/cached annotation, symbiotic/parasitic as RelationType enum on Path. These decisions are correct — preserve them in the new findings.md as pinned decisions with brief justification from Bryant page refs.

The pilot's `schema.py` enumerated these fields on `Machine`: id, name, description, machine_type, substrate, plasticity, gravitational_type, has_interiority, founded, dissolved, temporal_rate, world_machine_phase, pace_layer, cynefin_regime, wallerstein_position, secular_cycle_phase, tep_phase, geels_level, inputs, outputs, state_variables, place_id. Confirm or refine this field list in your tabular schema. Add allowed values / enum members for every categorical field. Add units and expected ranges for every numeric field.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov-frame essay; short.
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` — PRD. Read the Gap Analysis section near the bottom; Top-5 gap #1 is yours.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation; world-machines lens.
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — **Wave 0 anchor findings** (4300 words; on the edge of "short" — if it would blow your context, dispatch a sub-subagent to summarize the state-variable list + required schema fields to `notes/wave0-summary.md` first). Your schema MUST include the required Wave 0 fields: `regime` (clear|complicated|complex|chaotic), `pace_layer`, `machine_lifespan`, plus all 8 MM + 8 DM + 7 LM state variables Wave 0 enumerated (e.g., `legibility_coverage`, `print_titles_per_capita`, `fiat_progress_credibility`, `class_agency_delta`, `pluralism_index`, `heretic_density`, `capture_resistance_index`, `generative_ai_soc_proximity`, etc.). Use these exact field names — no slippage.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/brief.md` — **YOUR brief**. The Output section is the canonical structure spec.
6. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` and `STATUS.md` and `schema.py` — **prior pilot work**; read per §4.1 above.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Bryant, *Onto-Cartography: An Ontology of Machines and Media* (Edinburgh UP, 2014) — Ch.1, Ch.6, Ch.8. **The simulator spec is Ch.6.**
- Bryant, *The Democracy of Objects* (Open Humanities Press, 2011) — open access; substrate ontology. Verify what's load-bearing for the schema.

**Fetch yourself (web):**
- Larval Subjects blog posts: "The Gravity of Things" (2011), "Five Types of Objects" (2012), "Rogue Objects" (2011), "Onto-Cartography" (2013), "The Idea of Onto-Cartography" (2015), "The Topology of Historical Time" (2016).
- Notre Dame Philosophical Reviews — Bryant's *Onto-Cartography* review.
- Any 2020+ secondary writing on Bryant's framework you can find (use WebSearch aggressively).

**Read yourself (matiswiki, on-disk, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/onto-cartography.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bryant-machine-concept.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bryant-object-typology.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bryant-gravity-as-power.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bryant-topology-of-worlds.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bryant-pluralism-of-worlds.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/limits-of-mapping-bryant.md`

---

# Deliverable (1): findings.md — concepts only

Follow this structure (the brief's Output spec, modified for concept-capture, no `.py`):

```
## Schema (typed, with required fields & allowed values)
  ### Machine (base)        — markdown table: field | type | required | allowed values / range / unit | source (page ref)
  ### Place                 — markdown table of fields added beyond Machine
  ### Path                  — markdown table of fields added beyond Machine
  ### Throughput            — markdown table
  ### StateVariable         — markdown table
  ### Enums (allowed values for categorical fields, listed exhaustively)
  ### Architectural decisions (Place IS Machine; Path IS Machine; gravitational_type derived; etc., each with one-line justification)
## Worked example: "Venice 1500" — every field of every object populated as markdown table or structured list (NOT prose paragraphs that gesture at values)
  ### Venice (Place)        — table: field → concrete value
  ### Arsenale (Machine)    — table
  ### Venice–Constantinople (Path) — table
  ### Venice–Alexandria (Path)     — table
  ### Throughputs and StateVariables attached to each — table
## Machine typology ↔ Dawn/Day/Dusk mapping (preserve from pilot, refine with Bryant page refs)
## Pre-1800 applicability — per-substrate-type assessment (preserve from pilot)
## Map types operationalized — UI layers vs queries (preserve from pilot with page refs pp.257–267)
## Edit-language for LLM proposal agent (preserve from pilot, refine with consistency predicates)
## Open theoretical questions (preserve from pilot)
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: 3000–3800 words. Hard ceiling 4500. The Venice 1500 worked example tables are the load-bearing section — do not skimp.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. The supervisor will spot-check that notes exist for every source cited in findings.md.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/01-ontology/bryant-onto-cartography/STATUS.md`:

```
# STATUS — bryant-onto-cartography (restarted v2)

status: DONE | BLOCKED

files_changed:
  - research/01-ontology/bryant-onto-cartography/findings.md
  - research/01-ontology/bryant-onto-cartography/STATUS.md
  - research/01-ontology/bryant-onto-cartography/notes/<each notes file>
  - research/01-ontology/bryant-onto-cartography/schema.py    # DELETED

word_count_findings: <integer; result of `wc -w findings.md`>
notes_files_count: <integer>
sub_subagents_spawned: <integer>

methodology_applied:
  delegated_long_reading: PASS|FAIL    # used Agent tool for *Onto-Cartography* book
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL          # schema.py deleted; zero .py / .ts files in folder
  web_search_used: PASS|FAIL
  pilot_findings_read_and_refined: PASS|FAIL   # §4.1 applied

self_pass_fail:
  structure: PASS|FAIL                  # all required headings
  operational_handles: PASS|FAIL        # every field has type + unit/range + allowed values
  worked_example_complete: PASS|FAIL    # Venice 1500 — every field of every object has a concrete value in markdown table form
  citations_inline: PASS|FAIL           # Bryant page refs throughout
  world_machines_lens: PASS|FAIL        # Dawn/Day/Dusk mapping preserved
  wave0_required_fields_present: PASS|FAIL  # regime, pace_layer, machine_lifespan + 8 MM + 8 DM + 7 LM state variables all present in schema
  word_budget: PASS|FAIL                # ≤4500

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; what was carried forward from pilot vs refined>
```

---

# Final step

`rm research/01-ontology/bryant-onto-cartography/schema.py` (the pilot violation).

Stage and commit ALL changes (`findings.md`, every file in `notes/`, `STATUS.md`, and the schema.py DELETE) on the current branch with message: `Wave 1 findings (v2): bryant-onto-cartography (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification. Make best judgment; document caveats in STATUS.md notes.
- **No `.py` / `.ts` / runnable code** — concepts only. Pseudocode and markdown tables are fine.
- **No reading long books or papers directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- **Delete schema.py** before committing.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md` listing the sources you intend to read yourself vs delegate. Then read the prior pilot's `findings.md` + `schema.py` + `STATUS.md`. Then execute the plan.
