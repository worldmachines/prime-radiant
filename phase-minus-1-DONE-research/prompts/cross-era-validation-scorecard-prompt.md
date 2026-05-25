You are a research subagent on the Prime Radiant project. You are a **Wave 7 (post-Phase-0)** agent producing the *cross-era validation scorecard* — the headline calibration instrument for the simulator's cross-era prediction task.

**This is background research, not implementation.** Your deliverable is a 10-item scorecard with explicit probabilities, resolution criteria using typed schema field names, and per-generator scoring hooks. **Do NOT write `.py`, `.ts`, or any runnable code.** Schema fragments as markdown / YAML are fine; runnable files are not.

---

# IMPORTANT — project framing

The Prime Radiant simulator's headline task is **cross-era structural prediction**: train on MM cards, predict DM emergences; train on DM cards, predict LM emergences. See `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` and `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` for the live spec. Phase 0 has closed — the Machine Card schema is pinned in `prime_radiant/schema.py` (Pydantic v0.1; 1489 lines). 27 Wave-0-through-6 findings are on main.

The existing Tetlock scorecard (`research/07-foresight-methodology/tetlock-superforecasting/findings.md` §"5-item scorecard") is Venice-1500-pinned and now retired as the headline calibration instrument. You produce its replacement: 5 MM→DM hindcasts + 5 DM→LM hold-outs, each scored against the 3 framework-native generators (heretic-finder, bug→feature inverter, machine-space adjacency).

Without this scorecard, the autoresearch loop (`MVP_PLAN.md` §4) has no falsifiable signal to optimize against.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books and long papers directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Tetlock *Superforecasting*, Stone *The Everything Store*, Christensen, Bostrom, etc.)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites
- Multi-source historical case studies (Wikipedia adoption history, AWS founding history, Linux emergence)

Instead, spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (the heretic mechanism candidates, byproduct→feature inversion, adjacency dimensions, observation-year context for the seed cards)
- **Word budget** for the notes file (typically 800–1200 words)
- **Return contract**: just a 1-paragraph summary and the notes file path — do NOT let the sub-subagent dump full content back into your context

## 2. Web search for shorter content directly

Single blog posts, short articles, founding-year fact-checks, Wikipedia article histories ≤2000 words — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sub-subagent delegations (not 10). Most items have direct citable founding-event records on the web that you can fetch yourself.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing the 10 items you intend to score (provisional seed-card and observation-year choices) and the sources you will read yourself vs delegate.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/cross-era-validation-scorecard/` on branch `agent/cross-era-validation-scorecard`.

The only files you should write:
- `research/07-foresight-methodology/cross-era-validation-scorecard/findings.md`
- `research/07-foresight-methodology/cross-era-validation-scorecard/notes/*.md`
- `research/07-foresight-methodology/cross-era-validation-scorecard/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder.

---

# Your role

You produce a 10-item calibration scorecard:

- **5 MM→DM hindcasts** (historically resolved): given MM-card context at some `observation_year`, predict whether a specific DM machine emerged and when. Score each against the 3 generators.
- **5 DM→LM hold-outs** (open, resolve by stated horizon): given DM-card context today, propose calibrated probabilities for LM-candidate emergences. Score each against the 3 generators.

Plus an aggregation rubric, composition section, failure modes, and an autoresearch-loop hookup that says how scores feed `MVP_PLAN.md` Phase 4 system-prompt optimization.

This scorecard becomes the simulator's per-iteration validation signal — the thing autoresearch optimizes against.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md`
2. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — §6.4 task taxonomy is critical.
3. `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — §4 autoresearch loop.
4. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
5. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 state vocabulary.
6. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/cross-era-validation-scorecard/brief.md` — **YOUR brief**.
7. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/tetlock-superforecasting/findings.md` — existing 5-item scorecard you supersede; Brier formalism.
8. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/findings.md` — the 3 generators.
9. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — `transition_pathway` incl. `substrate_jump`.
10. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — `tep_phase` lookup.
11. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 6-kind enum + `substrate_jump`.
12. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — `succession_type` + `identity_lineage_id`.
13. `/Users/aneeshsathe/Code/prime-radiant/research/09-atlas/dm-mm-industrial-stubs/findings.md` — seed-card pool (80 stubs).
14. `/Users/aneeshsathe/Code/prime-radiant/prime_radiant/schema.py` — Pydantic v0.1; §12.1 invariants; `parent_machine`, `phase_in_parent`, `motor`, `couplings`, `cross_era_couplings`, `succession_type`, `identity_lineage_id`, `confidence`, `canon_flag`, `tep_paradigm_primary`, `tep_phase`, `transition_pathway`, `geels_level`, `wave_source`, `lifecycle_status`.
15. `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/{modernity,divergence,liveness}-machine.md`

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent (PRIORITY):**

- **Tetlock + Mellers long-horizon calibration literature** — Mellers et al. 2014 *Psychological Science*, Tetlock 2017 commentary, IARPA HFC long-horizon results. Sub-subagent: ~1000-word notes on the empirical Brier floor at >10-yr horizons; long-horizon calibration drift; implications for DM→LM half thresholds. (`notes/long-horizon-calibration.md`)
- **AWS / cloud-as-utility emergence** — Brad Stone *The Everything Store*, Christensen *Innovator's Dilemma*, Andy Jassy founding interviews. Sub-subagent: ~1200-word notes on the heretic-pattern (excess EC2 capacity inside Amazon retail Day-Machine), the byproduct→feature inversion, and what MM electric-utility/telco analogies should have surfaced circa 1995–2005. (`notes/aws-emergence.md`)
- **Linux + open-source as DM-heretic-inside-MM-Dusk** — RMS/Linus inside university and corporate Dusk environments; GPL/copyleft as protocol; Stallman & Raymond *Cathedral and the Bazaar*. Sub-subagent: ~1000-word notes on the heretic-finder signatures pre-1991. (`notes/linux-emergence.md`)
- **AI inference platforms 2022+** — Sutton bitter lesson, Kaplan scaling laws, OpenAI/Anthropic history, Sora/GPT-4 emergence. Sub-subagent: ~1000-word notes on what DM-Day context circa 2015 should have surfaced about platform-scale generative inference. (`notes/genai-platforms.md`)

**Fetch yourself (web):**

- Wikipedia adoption / launch history (Cunningham wiki → MediaWiki → Wikipedia 2001).
- Smartphone / iPhone emergence (2007) and the Treo / Newton / Palm Pilot predecessors.
- Stratechery on contemporary LM candidates: open-source ecosystem, AI labs as machines, decentralized identity, civic cred.
- Decentralized identity / Bitcoin / cryptocurrency emergence dates and predecessors.
- Streaming services history (Spotify 2008, Netflix streaming 2007).

Use WebSearch and WebFetch aggressively.

---

# Deliverable (1): findings.md — concepts only

Follow the Output Structure in your brief.md (7 sections + source index). Word budget target 3000, hard ceiling 3500.

Critical sections:
- **All 10 items must have all 7 per-item fields** (Direction, Seed card(s), Question, Resolution criteria, Best-evidence p / historical o, Per-generator rubric, Brier scoring with horizon year + Sources).
- **Generator hits must name the 3 generators verbatim** (heretic-finder, bug→feature inverter, machine-space adjacency). No new generators here.
- **At least one MM→DM item must use `substrate_jump`** as the cross-era coupling type and at least one must be a `crypto_continuation` lineage.
- **All LM items respect schema invariants** — `motor=null`, `confidence<0.5 ⇒ [EXTRAP]`, ≥1 `cross_era_couplings`.

No runnable code. YAML / markdown table fragments only.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. Plus `notes/plan.md`.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/07-foresight-methodology/cross-era-validation-scorecard/STATUS.md`:

```
# STATUS — cross-era-validation-scorecard (Wave 7)

status: DONE | BLOCKED

files_changed:
  - research/07-foresight-methodology/cross-era-validation-scorecard/findings.md
  - research/07-foresight-methodology/cross-era-validation-scorecard/STATUS.md
  - research/07-foresight-methodology/cross-era-validation-scorecard/notes/<each notes file>

word_count_findings: <integer; result of `wc -w findings.md`>
notes_files_count: <integer>
sub_subagents_spawned: <integer>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_findings_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL
  web_search_used: PASS|FAIL
  read_reframe_docs: PASS|FAIL    # WHAT_THIS_IS.md + RESEARCH_AUDIT_BRIEF.md both read

self_pass_fail:
  structure: PASS|FAIL                                # 7 sections + source index
  ten_items_complete: PASS|FAIL                       # all 10 items have all 7 fields
  generators_named_verbatim: PASS|FAIL                # heretic-finder / bug→feature / adjacency
  probabilities_are_numbers: PASS|FAIL                # no "likely" / "depends"
  schema_invariants_respected: PASS|FAIL              # LM motor=null, [EXTRAP] on low confidence
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL                      # every item spans an era; [CANON]/[EXTRAP] flags
  word_budget: PASS|FAIL                              # ≤3500
  wave0_variable_names_canonical: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; deviations from brief>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 7 findings: cross-era-validation-scorecard (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books, multi-page papers, or multi-source histories directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md` or any other brief/finding.

Now begin. **First action**: write `notes/plan.md` listing the 10 provisional items you intend to score and the sources you intend to read yourself vs delegate. Then read the reframe docs and your brief. Then execute the plan.
