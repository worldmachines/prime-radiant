You are a research subagent on the Prime Radiant project. You are a **Wave 6 (post-reframe)** agent producing the *framework-native generators* concept layer for the simulator — the most load-bearing brief in Wave 6.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (three generator predicates as pseudocode + worked examples + training-data structure). **Do NOT write `.py`, `.ts`, or any runnable code.** Pseudocode signatures and adjacency-list prose are fine; runnable files are not.

---

# IMPORTANT — the project spec has been REFRAMED since the prior 23 briefs

The 23 merged research findings under `research/` were dispatched with **Venice 1500→1600 as the spike anchor**. The project's actual purpose, as of 2026-05-23, is **cross-era structural prediction** — train an AI on Modernity Machine (MM) cards to predict Divergence Machine (DM) emergences; train on DM to predict Liveness Machine (LM) emergences. See `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` and `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` for the live spec.

A prior supervisor audit identified that the corpus contains rich **filters** (Ritchey, Pearl, Smil, Bryant), **triggers** (Wave 0 transition mechanisms, Perez TP, Geels detectors), and **deformation trajectories** (DeLanda T/C, Castells RVSI) — but **no generator function** of the form `next_era_machine_candidates(prior_machine) → list[candidates]`. Without this, the project's headline task (generate new card stubs for the next era) has no causal kernel.

**The Rao world-machine framework DOES have native cross-era succession theory** — heretic-finder (Day-Machine heretics become Dawn-Machine founders); bug→feature inverter (Day-Machine bugs become Dawn-Machine features); plus Hidalgo's `can_produce_next` as a structural template for machine-machine adjacency. The previous research phase didn't operationalize these because the Venice spike didn't need them. You operationalize all three.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books and long papers directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Hidalgo *Why Information Grows*, Israel on Spinoza, Skinner/Pocock on Hume)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites
- **The Rao Contraptions essays** (each is ~3000–6000 words; delegate)

Instead, spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (definitions, formalism, page refs, key quotes, limits)
- **Word budget** for the notes file (typically 800–1500 words)
- **Return contract**: just a 1-paragraph summary and the notes file path — do NOT let the sub-subagent dump full content back into your context

## 2. Web search for shorter content directly

Single blog posts, short articles, definition pages, podcast transcripts ≤2000 words — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 4–6 highest-leverage sources (you have higher budget than most briefs because of the load-bearing role, but don't spawn 12 sub-subagents).

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing the sources you intend to (a) read yourself, (b) delegate.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/framework-native-generators/` on branch `agent/framework-native-generators`.

The only files you should write:
- `research/02-causal-substrate/framework-native-generators/findings.md`
- `research/02-causal-substrate/framework-native-generators/notes/*.md`
- `research/02-causal-substrate/framework-native-generators/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder.

---

# Your role

You produce three candidate generator predicates that, together, give the simulator a causal kernel for cross-era machine prediction:

1. **Heretic-finder** — given a Day-Machine card, identify heretic sub-machines = commits to next Dawn
2. **Bug→feature inverter** — given a Day-Machine's structural byproducts, predict which become next-Machine features
3. **Machine-space adjacency (Hidalgo lift)** — generalize `can_produce_next` from products to machines

Plus a **composite policy** matching each to `RESEARCH_AUDIT_BRIEF.md` §6.4 task taxonomy (a/b/c/d), and a **falsifiability sketch** showing how the MM-through-1900 → DM-2000-2025 backtest scores each generator.

This brief's outputs become the simulator's per-step generator suite (Brander pipeline Stage 5, "LLM edit agent proposes graph edits").

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` — structural prediction; falsifiability test design.
2. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — the reframe; §6.4 task taxonomy is critical for your composite-policy section.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; `heretic_density`, transition mechanisms, MM byproducts.
5. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/brief.md` — **YOUR brief**.
6. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/hidalgo-economic-complexity/findings.md` — `can_produce_next` predicate (your direct template); product-space adjacency.
7. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — LM landscape sensor; niche emergence; `transition_pathway`.
8. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — TEP phase-substitution; `tep_phase_to_wm_transition_probability` lookup.
9. `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` — RVSI; DM Day turn-on observable.
10. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md` — `translation_event`.
11. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` — territorialization-decoding.
12. `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/brander-deep-future/findings.md` — 7-stage pipeline; Stage 5 LLM edit agent is your generators' destination.
13. Matiswiki concept pages:
    - `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/modernity-machine.md`
    - `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/divergence-machine.md`
    - `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/liveness-machine.md`

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent (PRIORITY — these are the most leveraged):**

- **Rao Contraptions essays on MM/DM/LM** — *The Modernity Machine I/II/III*, *The Divergence Machine I/II*, *Engineering Liveness*. All ~3000–6000 words each on Substack. Sub-subagent: web-fetches each and produces notes specifically on the heretic-mechanism, byproduct-mechanism, and any cross-era succession logic Rao names verbatim. ~1500-word notes file (`notes/rao-essays.md`).
- **Hume/Smith as DM-heretics-inside-MM** — Israel *Enlightenment Contested* + *Radical Enlightenment* (on Spinoza); Pocock *Virtue, Commerce, History*; Skinner *Visions of Politics*. Sub-subagent: 1200-word notes on how canonical historians characterize these figures' relationship to their host institutions; the structural fingerprint of a heretic-inside-Day-Machine.
- **Hidalgo `can_produce_next` mathematical detail** — Hidalgo & Hausmann 2009 PNAS "The Building Blocks of Economic Complexity" + Hidalgo *Why Information Grows*. Sub-subagent: 1000-word notes on φ-matrix construction + density-ω formula + what generalizes to non-product domains.
- **Pearl on counterfactual generation** — Pearl's recent interviews + 2009 *Causality* on the third rung of the ladder of causation. Sub-subagent: 800-word notes specifically on what an LLM-as-generator should and should not be permitted to produce in the absence of a structural causal model. Relevant for failure-modes section.

**Fetch yourself (web):**

- Contemporary literature on "institutional emergence" (Hodgson, Beinhocker)
- "Novel institutions" prediction literature (any author, recent)
- Boyd & Richerson on cultural evolution as generator (short summary essays)
- Recent commentary on generative-AI hallucination as cross-domain generation
- Stratechery and similar on contemporary "candidate LM" machines (open-source ecosystems, AI labs as machines, decentralized identity)

**Use WebSearch and WebFetch aggressively.**

---

# Deliverable (1): findings.md — concepts only

Follow the Output Structure in your brief.md (7 sections + source index). Word budget target 4500, hard ceiling 5000.

Critical sections:
- **Each of the 3 generators** (§1, §2, §3) must have: signature in pseudocode; operational definition of the key concept (heresy / inversion / adjacency); ≥1 historical worked example; ≥1 forward-application worked example for LM-prediction; training-data structure (what triples form the supervision); explicit failure modes.
- **Composite policy** (§4) must map each generator to `RESEARCH_AUDIT_BRIEF.md` §6.4 task taxonomy (a/b/c/d) with rationale.
- **Falsifiability sketch** (§5) must propose ≥3 known DM emergences (Linux, Wikipedia, AWS, …) as concrete supervision pairs.

No runnable code. Pseudocode signatures only (e.g., `find_heretic_sub_machines(day_machine_card, observation_year) -> list[HereticCandidate]`).

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/02-causal-substrate/framework-native-generators/STATUS.md`:

```
# STATUS — framework-native-generators (Wave 6)

status: DONE | BLOCKED

files_changed:
  - research/02-causal-substrate/framework-native-generators/findings.md
  - research/02-causal-substrate/framework-native-generators/STATUS.md
  - research/02-causal-substrate/framework-native-generators/notes/<each notes file>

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
  three_generators_operationalized: PASS|FAIL         # signature + pseudocode + worked example + training data for each
  composite_policy_mapped_to_tasks: PASS|FAIL         # §6.4 task taxonomy explicit
  falsifiability_sketch_concrete: PASS|FAIL           # ≥3 backtest supervision pairs
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL                      # cross-era is the whole subject; [CANON]/[EXTRAP] flags
  word_budget: PASS|FAIL                              # ≤5000
  wave0_variable_names_canonical: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; deviations from brief>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 6 findings: framework-native-generators (post-reframe; concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification.
- **No `.py` / `.ts` / runnable code** — concepts only. Pseudocode signatures are fine.
- **No reading long books, multi-page papers, or Rao Contraptions essays directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md` or any other brief/finding.

Now begin. **First action**: write `notes/plan.md` listing the sources you intend to read yourself vs delegate. Then read the reframe docs and your brief. Then execute the plan.
