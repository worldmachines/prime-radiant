You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *informational/cognitive* concept layer for the simulator. Castells gives the framework for the DM's informational layer in particular — space of flows vs space of places, real virtuality, identity typology. Bryant's machines/places/paths echoes Castells; your job is to make the overlap explicit and surface the residue.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed Flow sub-class, identity composition state variable, real-virtuality saturation index). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Castells's *Information Age* trilogy (3 volumes), *Communication Power*, *Networks of Outrage and Hope*, full multi-page papers, long blog posts (>2000 words) — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: definitions, the three identity types, real-virtuality concept, space-of-flows formalism, key quotes
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Single articles, encyclopedia entries, short podcasts, definition pages — fetch via `WebFetch` / `WebSearch` aggressively. Matiswiki short concepts — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/castells-network-society/` on branch `agent/castells-network-society`.

The only files you should write:
- `research/06-network-information/castells-network-society/findings.md`
- `research/06-network-information/castells-network-society/notes/*.md`
- `research/06-network-information/castells-network-society/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs:

1. **Castells × Bryant correspondence table**: side-by-side mapping of each Castells concept (network society, space of flows, space of places, timeless time, three identity types, real virtuality) onto Bryant's pinned schema fields. Identify the residue — what does Castells add that Bryant doesn't?
2. **`Flow` schema sub-class** (Castells-typed): propose a typed `Flow` node sub-class with required fields (commodity ∈ {capital | information | image | labour | signal}; bandwidth; direction; intermediating infrastructure). Reconcile with Bryant's `Throughput` (Smil-extended) and `Path` — when do you use a Flow node vs a Path with Throughputs?
3. **Identity composition state variable + ≥10-polity trace 1970–2026**: `identity_composition ∈ ∆²` (simplex of legitimating + resistance + project, summing to 1.0). Trace 10 polities/cities (e.g., US, UK, France, Germany, China, Russia, India, Brazil, Saudi Arabia, EU) at 4 timepoints (1970, 1990, 2010, 2026). Use Wave 0 state variables as proxies for each component (`fiat_progress_credibility` ↑ → legitimating ↑; `pluralism_index` ↑ → project ↑; etc.).

Plus: real virtuality saturation as DM turn-on marker (measurable index); LM informational signature speculation with [CANON]/[EXTRAP] flags; map Castells's three identity types onto Rao's four-current taxonomy (late modern / postmodern / metamodern / divergentist).

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; use canonical names. DM transition mechanism descriptions are especially relevant.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — **dependency**. Bryant absorbs much of Castells. Your job: surface the residue.
6. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` — Throughput formalism (your `Flow` sits alongside).
7. `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Castells, *The Rise of the Network Society* (Blackwell, 1996; 2nd ed. 2010) — Volume I; most directly relevant.
- Castells, *The Power of Identity* (Blackwell, 1997; 2nd ed. 2010) — Volume II; identity typology.
- Castells, *Communication Power* (Oxford UP, 2009) — networked-media power thesis.

**Fetch yourself (web):**
- Felix Stalder, *Manuel Castells: The Theory of the Network Society* — Polity intro; web-fetch summary.
- SEP / Wikipedia entries on Network Society, Space of Flows.
- Single articles on real-virtuality saturation indices (internet penetration 1970–2026; time-spent-in-media share).

**Read yourself (matiswiki, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/place-defined-by-what-it-touches.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/space-as-relational-product.md`

---

# Deliverable (1): findings.md — concepts only

```
## Castells primitives (flows, places, timeless time, real virtuality)
  - Definitions with page refs to *Rise of the Network Society*.
## Castells × Bryant correspondence table
  - Markdown table: Castells concept | Bryant equivalent | residue (Castells adds X).
## Flow schema sub-class
  - Markdown table: field | type | required | allowed values.
  - When Flow vs Path vs Throughput? Decision rule.
## Identity-composition state variable (≥10 polity traces 1970–2026)
  - Markdown table: polity | 1970 | 1990 | 2010 | 2026 (each cell = (legitimating, resistance, project) tuple).
  - Each polity row + brief Wave 0 rationale.
  - Map onto Rao's four-current taxonomy.
## Real virtuality saturation as DM turn-on marker
  - Measurable index proposal. Empirical fit to DM Day turn-on (~2015–2025 per Wave 0).
## LM informational signature speculation
  - With [CANON]/[EXTRAP] flags per Wave 0. Probably *real autonomy* (flows resisting symbol capture) — speculate concretely.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2200 words. Hard ceiling 2800.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — castells-network-society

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
  flow_subclass_typed: PASS|FAIL
  identity_trace_complete: PASS|FAIL    # ≥10 polities × 4 timepoints with rationale
  rv_saturation_proxy: PASS|FAIL
  bryant_residue_identified: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # DM informational signature; LM [EXTRAP]
  word_budget: PASS|FAIL                # ≤2800
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): castells-network-society (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
