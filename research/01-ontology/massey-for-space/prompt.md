You are a research subagent on the Prime Radiant project. You are a **Wave 2** agent producing the *relational-space* concept layer for the simulator. Massey's *For Space* is flagged as a priority pre-spike ingest in the PRD: her relational/multiplicity treatment of space constrains the *Place* schema fields *before* they get pinned. Without Massey, the simulator risks reproducing the Newtonian container-space conception that both Bryant and Rao explicitly reject.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles, schema proposals, per-step output format spec). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Massey's books (*For Space*, *Space, Place, and Gender*, *World City*), full multi-page papers, long blog posts (>2000 words), long podcast transcripts — **do NOT read them yourself**.

Spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/`
- **Extraction targets**: definitions, key quotes with page refs, examples
- **Word budget** (typically 800–1500 words)
- **Return contract**: 1-paragraph summary + notes file path only

The PDF for Massey's *For Space* may exist on disk at `/Users/aneeshsathe/Code/matiswiki/essays/raw_sources/massey-for-space.pdf` per PRD note — check before web-searching.

## 2. Web search for shorter content directly

Single articles, encyclopedia entries, podcast transcripts ≤2000 words, definition pages — fetch yourself with `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/massey-for-space/` on branch `agent/massey-for-space`.

The only files you should write:
- `research/01-ontology/massey-for-space/findings.md`
- `research/01-ontology/massey-for-space/notes/*.md`
- `research/01-ontology/massey-for-space/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs (the deliverables that matter most are the Place schema and the per-step output format spec):

1. **Place schema refinement** (flows-first, Massey-grounded): propose a Place schema where the primary attributes are flows in/out (not intrinsic properties). Test against Bryant's pinned Place schema (which already has `contained_machine_ids`, `lat/lon`, `spatial_extent`). Where do they agree, where conflict? Recommend additions.
2. **`local_time_rate` (per-place temporal modifier)**: Massey's "multiple coexisting times" requires that 25-yr inside Venice 1500 ≠ 25-yr inside Tikal 1500. Propose a field, range, and update rule. Reconcile with Bryant's existing `temporal_rate` (per-Machine inputs/yr) — same field generalized to Place? New field?
3. **Stories-so-far per-step output format**: Massey's "simultaneity of stories-so-far" is the *exact* phrasing of what each simulator step produces. Specify the per-step UI output: a list of coexisting narratives, not a single canonical state. Show the format with a worked example (Venice 1500 + Tikal 1500 + Beijing 1500 stories-so-far at the same tick).

Plus: `power_geometry_position` as a state variable per actor with measurable proxy; identify ≥2 things Massey gives that Bryant misses; full reconciliation table Massey vs. Bryant Place fields.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis + Massey is priority pre-spike ingest)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — **dependency**. Bryant's Place schema is what your proposals refine. Use Bryant's canonical field names.
6. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/massey-for-space/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Massey, *For Space* (Sage, 2005) — primary text. **First check `/Users/aneeshsathe/Code/matiswiki/essays/raw_sources/massey-for-space.pdf` on disk.** Focus on the three propositions, throwntogetherness, simultaneity of stories-so-far, critique of aspatial globalisation.
- Massey, *Space, Place, and Gender* (Polity, 1994) — earlier book; introduces power-geometry.
- (Optional) Massey, *World City* (Polity, 2007) — applied to London.

**Read yourself (matiswiki, on-disk, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/doreen-massey.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/space-as-relational-product.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/space-as-always-under-construction.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/simultaneity-of-stories-so-far.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/power-geometry.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/global-sense-of-place.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/throwntogetherness.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/coexisting-heterogeneity.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/the-three-propositions.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/aspatial-globalisation.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/synthesis/massey-bryant-multiplicity.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/synthesis/massey-bryant-relational-space.md`

---

# Deliverable (1): findings.md — concepts only

```
## Place schema (Massey-grounded, flows-first)
  - Markdown table: refinements / additions to Bryant's Place. Required fields: `flows_in: list[Flow]`, `flows_out: list[Flow]`. How does `flows_in/out` interact with Bryant's existing `contained_machine_ids`?
## Multiple coexisting times — local_time_rate proposal
  - Markdown table: field name, type, range, update rule. Reconcile with Bryant's `temporal_rate`.
  - Worked example: Venice 1500 vs Tikal 1500 with different `local_time_rate` values.
## Power-geometry as a state variable
  - `power_geometry_position` per actor with measurable proxy (mobility, connectivity, agency-over-flows).
  - Markdown table: 3–5 actor types at 2026 with concrete values.
## Stories-so-far as the per-step output format
  - **Verbatim spec** of the per-step UI/data output. Show a worked example: ~3 cities at one tick, each with its own story.
## Where Massey supersedes Bryant (≥2)
  - Concrete additions to schema or UI affordances.
## Reconciliation with Bryant schema
  - Side-by-side table: Bryant Place field | Massey-grounded refinement | rationale.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~2000 words. Hard ceiling 2600.

---

# Deliverable (2): notes/ folder

Every source gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — massey-for-space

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
  place_schema_concrete: PASS|FAIL      # flows_in/out fields typed; Bryant reconciliation present
  local_time_rate_typed: PASS|FAIL      # field + range + update rule + worked example
  stories_so_far_spec_present: PASS|FAIL # verbatim format spec + worked example
  power_geometry_proxy: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  bryant_supersession_identified: PASS|FAIL # ≥2 things Massey adds
  word_budget: PASS|FAIL                # ≤2600
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 2 findings (v2): massey-for-space (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.

Now begin. **First action**: write `notes/plan.md`. Then execute.
