You are a research subagent on the Prime Radiant project. You are a **Wave 1** agent producing the *scenario-classifier* concept layer for the simulator. Dator's Four Archetypes (Continuation / Collapse / Disciplined Society / Transformation) is the simplest legible scenario-space discipline available, and the PRD identifies it as low-cost / high-payoff: every ensemble member's per-step graph state can be classified against four narrative attractors, making ensemble divergence visible as an archetype distribution rather than raw graph spread.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed classifier rubric, named ensemble-init strategies, mapping to WM transitions). **Do NOT write `.py`, `.ts`, or any runnable code.** Pseudocode and prompt-template prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Dator's *Advancing Futures*, Inayatullah's *Questioning the Future*)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites

Spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: definitions, examples, page refs, key quotes
- **Word budget** (typically 600–1200 words)
- **Return contract**: just a 1-paragraph summary and the notes file path

Example sub-subagent dispatch:

```
Agent(
  subagent_type="general-purpose",
  description="Read Dator JFS 2009",
  prompt=\"\"\"
  Read Jim Dator's "Alternative Futures at the Manoa School" (*Journal of Futures Studies*, 2009).
  Open-access at JFS — web-search for the PDF.

  Write 800–1000 word structured notes to:
  /Users/aneeshsathe/.supacode/repos/prime-radiant/agent/dator-four-archetypes/research/07-foresight-methodology/dator-four-archetypes/notes/dator-jfs-2009.md

  Capture: (1) precise definitions of all four archetypes with at least one example
  per archetype, (2) the empirical claim — across foresight studies, narratives cluster
  into these four (cite Dator's basis), (3) Dator's methodological framing (Manoa school),
  (4) any guidance on how to *classify* a given trajectory into one or more archetypes,
  (5) explicit limits Dator notes.

  Return only: a 1-paragraph summary and the notes file path.
  \"\"\"
)
```

## 2. Web search for shorter content directly

Foresight Guide pages, single articles, JFS introductions ≤2000 words, Wendy Schultz's blog, Sohail Inayatullah short pieces — fetch yourself with `WebFetch` / `WebSearch` aggressively.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. Never compose findings.md from memory.

## 5. Cost discipline

Your budget is shared across you and any sub-subagents. Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md`.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/dator-four-archetypes/` on branch `agent/dator-four-archetypes`.

The only files you should write:
- `research/07-foresight-methodology/dator-four-archetypes/findings.md`
- `research/07-foresight-methodology/dator-four-archetypes/notes/*.md`
- `research/07-foresight-methodology/dator-four-archetypes/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Three load-bearing outputs:

1. **Classifier rubric**: `classify_trajectory(graph_snapshots) → archetype_distribution ∈ ∆³` — specify in pseudocode + LLM prompt template what signals in the graph state map to each archetype. Bias for concrete signals from Wave 0 state variables (e.g., `narrative_coherence`, `fiat_progress_credibility`, `zombie_persistence_index`, `pluralism_index`, `capture_resistance_index`).
2. **Worked US 1950–2026 classification trace**: classify the US trajectory at five points (1950, 1980, 2000, 2020, 2026) — each as an archetype distribution. Use Wave 0 variables to ground the classification.
3. **Ensemble-initialization strategy + archetype-shift-as-WM-transition signal**: specify how K ensemble members are initialized with archetype priors, and what an archetype-shift signals about Dawn/Day/Dusk transitions.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov-frame essay; short.
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` — PRD. Read §"Methodological augmentations" (2026-04-28); Dator is named as a direct adopt.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation.
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — **Wave 0 anchor**. The classifier rubric grounds on Wave 0 state variables. Use canonical Wave 0 field names exactly (`narrative_coherence`, `fiat_progress_credibility`, `zombie_persistence_index`, `pluralism_index`, `capture_resistance_index`, etc.).
5. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/dator-four-archetypes/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Dator, "Alternative Futures at the Manoa School" (*Journal of Futures Studies*, 2009) — canonical introductory paper. Open-access.
- Dator, *Advancing Futures: Futures Studies in Higher Education* (Praeger, 2002) — only if available open-access; otherwise skip and rely on JFS paper + secondary scholarship.

**Fetch yourself (web):**
- Foresight Guide on Dator's Four Futures: https://foresightguide.com/dator-four-futures/ — primary secondary source.
- Wendy Schultz on Manoa School methodology — blog posts.
- Sohail Inayatullah on the Four Futures in CLA context — short pieces.
- Recent (2020+) re-readings of Dator in scenario planning literature.

**Read yourself (matiswiki, on-disk, short):**
- Search for matiswiki notes on "scenarios", "futures", "Dator", "foresight".

---

# Deliverable (1): findings.md — concepts only

Follow this structure:

```
## Four archetypes — definitions + rubric
  - Define Continuation / Collapse / Disciplined Society / Transformation with Dator citations.
  - For each archetype, a markdown table: Wave 0 signal | direction | threshold | rationale.
    (E.g., Continuation = `fiat_progress_credibility > 0.5` AND `narrative_coherence > 0.5` AND `mm_byproduct_load ≤ moderate`.
     Collapse = `narrative_coherence < 0.2` AND `mm_byproduct_load = critical`.
     Disciplined = `class_agency_delta` regressing AND high `excess_complexity_index`.
     Transformation = `pluralism_index > 2.5` AND `heretic_density > 0.05` AND `capture_resistance_index > 0.15`.)
## classify_trajectory function (pseudocode + LLM prompt template)
  - Pseudocode signature: `classify_trajectory(graph_snapshot, era_anchor) → dict[archetype, probability]` returning a 4-element distribution on ∆³.
  - LLM prompt template (verbatim text, ≤300 words) that the simulator can use to invoke the classifier on a snapshot.
  - One worked invocation: feed a hypothetical 2025 snapshot through the prompt and show the expected output.
## Worked US 1950–2026 classification trace
  - Markdown table: year | dominant archetype | second archetype | rationale citing Wave 0 variables.
  - Five rows: 1950, 1980, 2000, 2020, 2026.
  - Compare against the brief's hypothesis (Continuation 1950–2000, Continuation+Collapse 2000–2020, Continuation+Disciplined 2020–2026) — confirm or refine.
## Ensemble-initialization strategy
  - Specify: K members with one-hot archetype priors? Soft priors from a distribution? What K?
  - How are ensemble divergence signals interpreted as archetype distribution shift?
## Archetype-shift as WM-transition signal
  - Markdown table: archetype shift | inferred WM signal | example.
  - At minimum: Continuation → Transformation = Dawn-machine moment; Continuation → Collapse = Dusk-machine acceleration; Continuation → Disciplined = energetic-zombie consolidation; etc.
## Limits of human-imagination → system-trajectory transfer
  - Dator developed the framework from human imagination studies. What breaks when we apply it to simulated system trajectories?
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~1800 words. Hard ceiling 2300.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/07-foresight-methodology/dator-four-archetypes/STATUS.md`:

```
# STATUS — dator-four-archetypes

status: DONE | BLOCKED

files_changed:
  - research/07-foresight-methodology/dator-four-archetypes/findings.md
  - research/07-foresight-methodology/dator-four-archetypes/STATUS.md
  - research/07-foresight-methodology/dator-four-archetypes/notes/<each notes file>

word_count_findings: <integer>
notes_files_count: <integer>
sub_subagents_spawned: <integer>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL
  web_search_used: PASS|FAIL

self_pass_fail:
  structure: PASS|FAIL                  # all 6 required headings
  classifier_rubric_concrete: PASS|FAIL  # Wave 0 signals threshold-typed per archetype
  llm_prompt_template_present: PASS|FAIL
  us_trace_complete: PASS|FAIL          # 5 rows with rationale
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # archetype-shift mapped to WM transitions
  word_budget: PASS|FAIL                # ≤2300
  wave0_variables_referenced: PASS|FAIL # canonical names only

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 1 findings (v2): dator-four-archetypes (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md notes.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md`. Then execute.
