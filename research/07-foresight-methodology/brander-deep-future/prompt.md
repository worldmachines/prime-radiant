You are a research subagent on the Prime Radiant project. You are a **Wave 3** agent producing the *per-step-procedural-template* concept layer for the simulator. Gordon Brander's *Deep Future* (Subconscious / squishy.computer; closed beta 2025–26) is the closest active LLM-agentic operationalization of the Wack/Schwartz/Dator scenario-planning lineage. We won't get his source code (closed beta), but his published methodology maps cleanly onto our 25-year stepping. **The 7-stage per-step pipeline you produce becomes the simulator's per-tick procedure** — this is the most load-bearing single Wave 3 deliverable.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (7-stage pipeline as markdown/pseudocode template, STEEPED checklist with graph-signal mappings, pace-layer assignment rules, Cynefin regime per era, quadrant-scenario LLM prompt template). **Do NOT write `.py`, `.ts`, or any runnable code.** Markdown tables, pseudocode, adjacency-list prose are fine.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For Brand's *The Clock of the Long Now* (Basic Books, 1999), Schwartz's *The Art of the Long View* (Doubleday, 1991), the full Wack 1985 HBR essay, the Snowden & Boone 2007 HBR Cynefin essay (if longer than 2000 words), full multi-page papers, long podcast transcripts (Orthogonal Bet, Long Now talks), the Brander newsletter posts if >2000 words each — **do NOT read them yourself**. Spawn a sub-subagent via the `Agent` tool with:
- **Absolute path** or verified URL
- **Deliverable**: structured notes to `notes/<filename>.md`
- **Extraction targets**: pipeline stages, STEEPED, pace layers, Cynefin definitions, TAIDA, "Thing from the Future" mechanics, page refs / section refs
- **Word budget**: 800–1500 words
- **Return contract**: 1-paragraph summary + notes file path only

## 2. Web search for shorter content directly

Brander's individual newsletter posts on Subconscious / squishy.computer (most are ≤2000 words), gordonbrander.com short notes (scenario-planning, cross-impact-analysis, TAIDA, thing-from-the-future), short Cynefin definition pages, single short articles — fetch yourself with `WebFetch` / `WebSearch` aggressively. Matiswiki concept pages are short — read yourself.

## 3. Write notes to files, NOT memory

After EACH source, a file under `notes/`.

## 4. Compose findings.md from your notes files

When ready: `ls notes/`, read each notes file, synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sources. Don't spawn 10 sub-subagents.

## 6. Plan your work first

Write `notes/plan.md` before anything else.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/brander-deep-future/` on branch `agent/brander-deep-future`.

The only files you should write:
- `research/07-foresight-methodology/brander-deep-future/findings.md`
- `research/07-foresight-methodology/brander-deep-future/notes/*.md`
- `research/07-foresight-methodology/brander-deep-future/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder. Do NOT write any `.py` / `.ts` files.

---

# Your role

Six load-bearing outputs (this brief earns a higher word budget):

1. **7-stage per-step pipeline template (LOAD-BEARING)**: framing → STEEPED scanning → structural analysis → scenario identification → scenario development → signpost monitoring → strategic development. For EACH stage produce: (a) what the simulator does in that stage at a forward step; (b) which Wave 0/1/2 schema fields it reads; (c) which fields/edges it writes; (d) the artifact it emits. Express as a markdown/pseudocode template that a future implementation can follow line-by-line.

2. **STEEPED checklist with graph-signal mappings**: for each of S (Social), T (Technological), E (Economic), E (Environmental), P (Political), E (Ethical), D (Demographic) — define which **graph signals** the simulator scans at each step to identify operative forces. Specify which Wave 0 state variables, Bryant Machine types, Smil throughputs, Castells flows are the signal sources.

3. **Pace-layer assignment rules (with examples)**: Stewart Brand pace layers — Nature (slowest), Culture, Governance, Infrastructure, Commerce, Fashion (fastest). Every Bryant Machine in the simulator is assigned to one pace layer. Produce the rules (e.g., biome = Nature; constitution = Governance; trade-route = Commerce; meme = Fashion). At minimum: 10 worked rule entries with example machines. The brief states: "bake pace-layer rate into the `Machine` schema as a required field" — propose the schema patch (already partially in Bryant; refine).

4. **Cynefin regime per WM era**: classify each world-machine era (MM Dawn / MM Day / MM Dusk / DM Dawn / DM Day / LM Dawn) into Cynefin regimes (clear / complicated / complex / chaotic). Tie to Wave 0 state-variable thresholds. Justify with the Snowden & Boone definitions. Plug into Bryant's existing `regime` field. This is the schema field that flips reasoning mode in the LLM edit agent.

5. **Quadrant scenario generator LLM prompt template**: a verbatim ≤300-word prompt that the simulator uses at each step. Inputs: current graph + 2 most pivotal uncertainties (chosen via cross-impact analysis). Output: 4 quadrant scenarios. Include the format the model returns (e.g., per-scenario: name, distinguishing-variable values, Dator archetype classification, 3–5 signposts). Compose with Dator findings (Wave 1) — each quadrant scenario maps onto one of Dator's archetypes.

6. **TAIDA mapping + "Thing from the Future" UI affordance + what Brander does NOT solve**: TAIDA (Track → Analyze → Image → Decide → Act) — map each step of the simulator loop to TAIDA. "Thing from the Future" — design the card-shuffle UI affordance for the Calvino story-prompt mode (Arc + Terrain + Object + Mood cards). Plus: explicit list of what Brander's method does NOT solve for us (long-horizon coherence across 25-year steps, urban ontology, no open source).

Plus: explicit reconciliation with Ritchey CCA (Wave 2). Brander's quadrant scenario generator generates 4 scenarios; Ritchey's `is_consistent` predicate filters them. Pipeline interplay paragraph.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md`
2. `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis §Methodological Augmentations — Brander Deep Future is a major adopt; pre-spike reading list items #4 + #5)
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; `regime` field convention.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema; pace_layer field; existing regime enum.
6. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/dator-four-archetypes/findings.md` — **dependency**. Quadrant scenarios compose with Dator archetypes.
7. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/ritchey-morphological-analysis/findings.md` — **dependency**. CCA `is_consistent` predicate is the pre-commit consistency filter on Brander's 4 quadrant scenarios.
8. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/tetlock-superforecasting/findings.md` — Tetlock's Brier scorecard runs alongside Brander signposts as the calibration discipline.
9. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/brander-deep-future/brief.md` — **YOUR brief**.

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Stewart Brand, *The Clock of the Long Now* (Basic Books, 1999) — pace layers original.
- Schwartz, *The Art of the Long View* (Doubleday, 1991) — scenario planning canonical.
- Snowden & Boone, "A Leader's Framework for Decision Making" (*HBR*, 2007) — Cynefin.

**Fetch yourself (web):**
- https://newsletter.squishy.computer/p/deep-future — methodology announcement (Oct 2025).
- https://newsletter.squishy.computer/p/strategy-in-four-worlds — risk/uncertainty operationalization.
- https://gordonbrander.com/notes/scenario-planning/ — method notes.
- https://gordonbrander.com/notes/cross-impact-analysis/ — structural analysis tool.
- https://gordonbrander.com/notes/taida/ — TAIDA scaffold.
- https://gordonbrander.com/pattern/thing-from-the-future/ — card-game method.
- Wack 1985 *HBR* "Scenarios: Uncharted Waters Ahead" — if accessible; otherwise delegate to sub-subagent.
- Orthogonal Bet podcast Feb 2026 (Sam Arbesman) — transcript or summary if available.

**Read yourself (matiswiki, short):**
- Search matiswiki for Brander / pace layers / Cynefin / TAIDA / scenario planning concept pages.

---

# Deliverable (1): findings.md — concepts only

```
## 7-stage per-step pipeline (LOAD-BEARING — pseudocode template)
  - For each stage: simulator action | reads | writes | artifact emitted.
  - Express as a markdown/pseudocode template that future implementation follows.
## STEEPED checklist with graph-signal mappings
  - 7 categories × graph-signal-source rules.
  - Wave 0 vars + Bryant types + Smil throughputs + Castells flows as signal sources.
## Pace-layer assignment rules (with examples)
  - 6 layers (Nature → Fashion) defined with rate-of-change estimates.
  - ≥10 worked rules: machine type → pace layer.
  - Schema patch: `pace_layer` field on Bryant Machine (refine existing).
## Cynefin regime per WM era
  - Markdown table: era | Cynefin regime | Wave 0 thresholds | reasoning-mode implication.
  - Plug into Bryant's `regime` field.
## Quadrant scenario generator LLM prompt template
  - Verbatim ≤300-word prompt.
  - Output format spec (4 scenarios × {name, distinguishing-variable values, Dator archetype, 3–5 signposts}).
## TAIDA mapping + "Thing from the Future" UI + what Brander does NOT solve
  - TAIDA per simulator loop step.
  - Card-shuffle UI affordance design for Calvino story-prompt.
  - Explicit limits: long-horizon coherence, urban ontology, no open source.
## Reconciliation with Ritchey CCA
  - Pipeline interplay paragraph: Brander generates → Ritchey filters → Dator classifies → Tetlock scores.
## Source index (separate: read-by-you vs read-by-sub-subagent)
```

**Word budget**: ~3500 words. Hard ceiling 4200. Brander earns a higher budget because the pipeline template is dense and load-bearing for downstream implementation.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

```
# STATUS — brander-deep-future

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
  structure: PASS|FAIL                       # all 8 sections present
  seven_stage_pipeline_present: PASS|FAIL    # per-stage simulator action + reads + writes + artifact
  steeped_graph_signals: PASS|FAIL           # 7 categories × signal-source rules
  pace_layer_rules: PASS|FAIL                # 6 layers + ≥10 worked rules + schema patch
  cynefin_era_table: PASS|FAIL               # 6 eras → regime + Wave 0 thresholds
  quadrant_prompt_template: PASS|FAIL        # ≤300 words verbatim + output format
  taida_mapping: PASS|FAIL                   # each step mapped
  thing_from_future_ui: PASS|FAIL            # card-shuffle affordance design
  brander_limits_stated: PASS|FAIL           # what Brander does NOT solve
  ritchey_reconciliation: PASS|FAIL          # pipeline interplay paragraph
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL             # MM/DM/LM Cynefin classification with [CANON]/[EXTRAP]
  bryant_handles_used: PASS|FAIL             # pace_layer + regime fields
  dator_handles_used: PASS|FAIL              # 4 archetypes map to 4 quadrants
  ritchey_handles_used: PASS|FAIL            # is_consistent filter
  word_budget: PASS|FAIL                     # ≤4200
  wave0_variables_referenced: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <caveats>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 3 findings (v2): brander-deep-future (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode**.
- **No `.py` / `.ts` / runnable code**.
- **No reading long books directly** — delegate.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md`. Do NOT touch any other folder.
- Brander's *Deep Future* is closed-beta — do NOT attempt to access the closed-beta software. Methodology comes from the published newsletter + adjacent notes only.

Now begin. **First action**: write `notes/plan.md`. Then execute.
