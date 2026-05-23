You are a research subagent on the Prime Radiant project. You are a **Wave 1** agent producing the *calibration-discipline* concept layer for the simulator. Tetlock supplies the rules for *when* ensemble outputs are trustworthy and when they aren't — without it, ensemble divergence is just LLM opinion.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (calibration formalism, scoring protocols, ensemble composition rules, prompt patterns). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, prompt-template prose are fine; runnable files are not.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Tetlock's *Expert Political Judgment*, *Superforecasting*; Kahneman's *Thinking, Fast and Slow*)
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
  description="Read Tetlock Superforecasting",
  prompt=\"\"\"
  Read Philip Tetlock & Dan Gardner, *Superforecasting: The Art and Science of Prediction*
  (Crown, 2015). If the book is not on disk, web-search for open-access excerpts and the
  Good Judgment Project methodology papers.

  Write 1000–1200 word structured notes to:
  /Users/aneeshsathe/.supacode/repos/prime-radiant/agent/tetlock-superforecasting/research/07-foresight-methodology/tetlock-superforecasting/notes/tetlock-superforecasting.md

  Capture: (1) precise Brier score definition + worked example, (2) calibration vs.
  resolution decomposition, (3) the seven traits of superforecasters
  (foxes/hedgehogs; active open-mindedness; etc.), (4) GJP findings on confidence
  calibration, (5) explicit limits — what kinds of questions Tetlock's methodology
  does NOT handle.

  Return only: a 1-paragraph summary and the notes file path.
  \"\"\"
)
```

## 2. Web search for shorter content directly

Good Judgment Open methodology pages, Metaculus FAQ, IARPA ACE program summaries, single-article reviews ≤2000 words — fetch yourself with `WebFetch` / `WebSearch` aggressively. Calibration definitions on Wikipedia/SEP are short — read yourself.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/tetlock-superforecasting/` on branch `agent/tetlock-superforecasting`.

The only files you should write:
- `research/07-foresight-methodology/tetlock-superforecasting/findings.md`
- `research/07-foresight-methodology/tetlock-superforecasting/notes/*.md`
- `research/07-foresight-methodology/tetlock-superforecasting/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

The PRD calls Tetlock a "discipline check, not a substantive prior." Four load-bearing outputs:

1. **Brier-scoring protocol for backward simulation**: take each of the PRD spike's 5 scorecard items (Venice declines; printing press diffusion N cities; Ottoman expansion; Antwerp rise; Spanish silver shift), specify how to assign a probability per ensemble member per item, and how to Brier-score the ensemble against the historical resolution.
2. **Ensemble composition rule**: fox vs hedgehog. Specify minimum composition (e.g., ≥1 fox member + ≥1 hedgehog member per priority area) and how each is elicited via prompt design (concrete prompt-template snippets).
3. **Calibration tracker design + pre-mortem / red-team protocol** — pseudocode + prompt patterns the simulator can adopt for each step.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov-frame essay; short.
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` — PRD. Read the Gap Analysis (gap #4 validation is partially yours) and the Spike scorecard.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation.
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — **Wave 0 anchor**. Backward-validation scorecard items will be probability-typed against Wave 0 state variables.
5. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/tetlock-superforecasting/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Tetlock & Gardner, *Superforecasting* (Crown, 2015) — popular synthesis; primary delegation target.
- Tetlock, *Expert Political Judgment* (Princeton UP, 2005) — only if open-access excerpts exist; otherwise skip.
- Good Judgment Project methodology papers (Mellers/Ungar/Tetlock 2014, 2015) — published in *PNAS* and *PoP*; open-access.

**Fetch yourself (web):**
- Good Judgment Open: https://www.gjopen.com/ — methodology pages.
- Metaculus methodology and Brier scoring documentation.
- IARPA ACE program documentation summaries.
- Single-page summaries of Brier scoring and proper scoring rules.

**Read yourself (matiswiki, on-disk, short):**
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/heuristics-and-biases.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/fox-hedgehog-distinction.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/calibrated-explanation.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bayesian-statistics.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/probability-as-epistemology.md`

---

# Deliverable (1): findings.md — concepts only

Follow this structure:

```
## Calibration formalism
  - Brier score definition with worked example.
  - Calibration vs. resolution decomposition.
  - Why proper scoring rules matter for ensemble debate evaluation.
## Ensemble calibration tracker design
  - Pseudocode signature: `update_calibration(agent_id, predicted_p, observed_outcome) → updated_score`.
  - How to track confidence-vs-correctness over many edits; how to re-weight under- or over-confident members.
## Brier scoring for backward simulation scorecard
  - For each of the 5 PRD spike scorecard items, specify:
    - The probability question per ensemble member ("with what probability does Venice's normalized commercial position decline by ≥20% from 1500 to 1600?").
    - The historical resolution outcome (the answer in the historical record).
    - The aggregation rule (ensemble Brier score = mean per-member Brier).
  - Pass/fail threshold: state explicitly when ensemble passes vs. fails the scorecard at calibration level.
## Fox/hedgehog ensemble composition rule
  - Define the distinction (foxes integrate many small ideas; hedgehogs apply one big idea).
  - Specify composition minimum (e.g., ≥1 fox, ≥1 hedgehog per priority area, where "priority area" = MM-Dusk / DM-Day / LM-Dawn).
  - Concrete fox-style prompt-template snippet (≤200 words) and hedgehog-style snippet (≤200 words).
## Active open-mindedness prompt patterns
  - How to elicit Tetlock-style active open-mindedness from an LLM agent.
  - 2–3 concrete prompt patterns (each ≤150 words).
## Pre-mortem / red-team protocol
  - Per-step procedure: before accepting a proposed edit, a red-team agent enumerates ≥3 ways the edit could be wrong; the proposer must rebut each.
  - Pseudocode + prompt template.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~1800 words. Hard ceiling 2300.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/07-foresight-methodology/tetlock-superforecasting/STATUS.md`:

```
# STATUS — tetlock-superforecasting

status: DONE | BLOCKED

files_changed:
  - research/07-foresight-methodology/tetlock-superforecasting/findings.md
  - research/07-foresight-methodology/tetlock-superforecasting/STATUS.md
  - research/07-foresight-methodology/tetlock-superforecasting/notes/<each notes file>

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
  structure: PASS|FAIL                  # all 7 required headings
  brier_protocol_complete: PASS|FAIL    # 5 scorecard items each with probability question + resolution + threshold
  ensemble_composition_typed: PASS|FAIL # fox + hedgehog prompts present
  pre_mortem_template_present: PASS|FAIL
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL        # composition tied to MM-Dusk / DM-Day / LM-Dawn priority areas
  word_budget: PASS|FAIL                # ≤2300

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 1 findings (v2): tetlock-superforecasting (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — make best judgment; document caveats in STATUS.md notes.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any folder other than your own.

Now begin. **First action**: write `notes/plan.md`. Then execute.
