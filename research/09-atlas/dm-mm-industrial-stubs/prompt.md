You are a research subagent on the Prime Radiant project. You are a **Wave 6 (post-reframe)** agent producing the *DM and MM-industrial Machine-Card stub atlas* — the catalog seed list and schema stress test for the project.

**This is background research, not implementation.** Your deliverable is the 80 Machine Card stubs (40 MM-industrial + 40 DM) plus a schema-stress report. **Do NOT write `.py`, `.ts`, `.json`, or any runnable code.** All stubs as markdown tables or tight stub blocks.

---

# IMPORTANT — the project spec has been REFRAMED since the prior 23 briefs

The 23 merged research findings under `research/` were dispatched with **Venice 1500→1600 as the spike anchor**. The project's actual purpose, as of 2026-05-23, is **cross-era structural prediction** — train an AI on Modernity Machine (MM) cards to predict Divergence Machine (DM) emergences; train on DM to predict Liveness Machine (LM) emergences. See `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` and `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` for the live spec.

A prior supervisor audit found two structural gaps:
- **Industrial-MM hole (1750–1970).** Schema predicates have never been instantiated on industrial-era MM machines. Most worked examples are pre-modern OR present-day.
- **DM atlas thin.** Rich signal-level coverage (Castells RVSI, Sassen expulsion) but no actual Machine Cards for Walmart / AWS / TSMC / Visa / ICANN.

Your atlas closes both gaps. The 80 stubs are **the seed list** for the Phase 1 Sonnet-bulk-generation step (per MVP_PLAN.md) AND the **schema stress test** — if the schema can't represent these machines cleanly, the schema is wrong.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. This brief has the heaviest research-bulk of any Wave 6 brief; you will likely need 8–12 sub-subagents. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool) — heavily

For any of these source types, **do NOT read them yourself**:
- Books (Chandler, Ferguson, Levinson, Stone, etc.)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites
- Corporate filings

Instead, spawn a sub-subagent via the `Agent` tool. **Each sub-subagent gets a TIGHT extraction brief: stub-relevant fields only; do not request "everything about Standard Oil"; do not exceed 1000 words of notes.** Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of stub-required fields with one-line each (motor, optimization_target, primary_inputs, primary_outputs, representative_couplings, wave0_state_variable_signature, tep_paradigm, wallerstein_position)
- **Word budget**: 800–1000 words
- **Return contract**: just a 1-paragraph summary and the notes file path

## 2. Web search for shorter content directly

Wikipedia article histories of specific machines, corporate-history blog posts, contemporary news analysis — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/`. **Each notes file maps to 3–8 stubs** (one notes file per "cluster" — e.g., `notes/platform-corporations.md` covers Amazon/Google/Apple/Meta/ByteDance/Tencent stubs).

## 4. Compose findings.md (= the atlas) from your notes files

When ready: `ls notes/`, read each notes file in turn, fill the stubs from the notes. **Never compose stubs from memory** — fabrication is the biggest risk in this brief, and the corpus-quality gate will catch it.

## 5. Cost discipline

You have higher subagent budget than most briefs (bulk research). Pick 8–12 sub-subagents covering high-leverage clusters of stubs. Do not spawn one per stub.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing:
- The 80 stubs you plan to produce (with the required slate + your additions)
- The cluster grouping for sub-subagent delegation (≤12 clusters)
- Per-cluster: which sub-subagent prompt and what source

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/dm-mm-industrial-stubs/` on branch `agent/dm-mm-industrial-stubs`.

The only files you should write:
- `research/09-atlas/dm-mm-industrial-stubs/findings.md` (= the atlas + stress report)
- `research/09-atlas/dm-mm-industrial-stubs/notes/*.md`
- `research/09-atlas/dm-mm-industrial-stubs/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder.

---

# Your role

You produce:
- 40 MM-industrial-era Machine-Card stubs (1750–1970)
- 40 DM-era Machine-Card stubs (1980–2026)
- A schema-stress report documenting field-level failures, enum gaps, coupling typology gaps, class-vs-instance disagreements, granularity issues, cross-era coupling density assessment
- A coverage report (TEP distribution, wallerstein_position distribution, non-Western count, artifact_type distribution)

The required slate is in your brief.md §1 and §2 — use them AT LEAST, augment as needed to reach 80 total.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` — what the project actually is.
2. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — the reframe; §6.1 classes-first, §6.5 stub-validity gradient.
3. `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` §0 + Phase 0 schema sketch (the schema you're stress-testing).
4. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
5. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor.
6. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema.
7. `/Users/aneeshsathe/Code/prime-radiant/research/09-atlas/dm-mm-industrial-stubs/brief.md` — **YOUR brief**.
8. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — TEP 1–5 paradigm assignment for `tep_paradigm` field.
9. `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/chase-dunn-wallerstein-arrighi/findings.md` — `wallerstein_position` for MM-industrial stubs.
10. `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/sassen-global-cities/findings.md` — DM city instances; GlobalCity sub-type.
11. `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` — DM `Flow` sub-class; RVSI for artifact_type_in_2026 calibration.
12. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` — energy throughputs for industrial-era stubs.
13. `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/hidalgo-economic-complexity/findings.md` — DM economic-complexity context.
14. `/Users/aneeshsathe/Code/prime-radiant/research/SYNTHESIS.md` — current schema baseline.

---

# Sources to investigate (apply the methodology — bulk research; 8–12 sub-subagents)

Suggested cluster grouping (you may revise in `notes/plan.md`):

**MM-industrial clusters:**

1. **British Empire / EIC complex** — Ferguson *Empire*, Jasanoff, Cain & Hopkins *British Imperialism*. Sub-subagent → 800-word notes on EIC, British civil service, Royal Navy. (3 stubs)
2. **German industrial complex** — Aftalion *History of the International Chemical Industry*, Krupp + BASF corporate histories. Sub-subagent → notes on German chemical industry, Krupp armaments. (2 stubs)
3. **US industrial-corporate complex** — Chandler *The Visible Hand*, Hounshell *From the American System*. Sub-subagent → notes on Bell System, Standard Oil, Ford System, GM Sloan-organization. (4 stubs)
4. **Soviet planning complex** — Gregory & Stuart, Allen *Farm to Factory*. Sub-subagent → notes on Gosplan, USSR military-industrial complex. (2 stubs)
5. **MM monetary / financial system** — Eichengreen *Globalizing Capital*, Conway *The Summit*. Sub-subagent → notes on Bank of England, Federal Reserve, Gold Standard, Bretton Woods, World Bank/IMF, NYSE. (6 stubs)
6. **MM information / knowledge institutions** — Kerr *Uses of the University*, Wu *The Master Switch*, Wikipedia "history of broadcasting / wire services / Encyclopedia Britannica". Sub-subagent. (5 stubs)
7. **MM distribution / logistics** — Levinson *The Box* (container shipping), interstate highway history. Sub-subagent. (5 stubs)
8. **MM infrastructure + non-Western MM stubs** — Insull on electrical grid, Hughes *Networks of Power*; Meiji Japan (Beasley); Qing→Republican China (Spence). Sub-subagent. (≥6 stubs incl. 3 non-Western)

**DM clusters:**

9. **Platform corporations** — Stone *The Everything Store*, Galloway *The Four*, Doctorow on enshittification. Sub-subagent → notes on Amazon, Google, Apple, Meta, Walmart, Uber, Airbnb. (≥7 stubs)
10. **Cloud / semiconductor infra** — Cusumano, Stratechery on TSMC/ASML/SMIC. Sub-subagent → notes on AWS, Azure, GCP, Cloudflare, TSMC, ASML, SMIC, Foxconn. (≥8 stubs)
11. **DM financial / payment rails** — Stearns *Electronic Value Exchange*, Eaglesham *Power and the Money*. Sub-subagent → notes on Visa/Mastercard, SWIFT, Fed QE, BlackRock, Vanguard, CBDC, stablecoin issuers, JPMorgan complex. (≥7 stubs)
12. **DM knowledge / governance / AI / non-Western** — Reagle *Good Faith Collaboration* (Wikipedia), Coleman *Coding Freedom* (open-source); NYT/Bloomberg on AI labs; McGregor *The Party* (Tencent/Alibaba). Sub-subagent → notes on Wikipedia, GitHub, Stack Overflow, arXiv, X/Twitter, YouTube, Substack, Linux, ICANN/IETF/W3C/IPCC/WTO/EU/COP/BRICS+/OECD, OpenAI/Anthropic/DeepMind/Meta-AI/xAI/Mistral/Chinese-AI-labs, ByteDance/TikTok/Tencent/Alibaba, Belt-and-Road, mRNA-platform consortium, climate-adaptation NGO network. (rest of 40 DM stubs)

**Use WebSearch and WebFetch aggressively.** Especially for contemporary DM machines where books don't exist yet — corporate blogs, Stratechery, recent news, Wikipedia article histories.

---

# Deliverable (1): findings.md — the atlas + stress report

Follow the Output Structure in your brief.md (5 sections + source index). Word budget target 5000, hard ceiling 6000.

The atlas itself (§1 + §2) is the bulk. Use a tight tabular format — markdown tables with one stub per row — OR compact stub blocks (≤50 words per stub). At 80 stubs × ~35 words avg = 2800 words for the stubs themselves. The rest goes to the stress report (§3), coverage (§4), and methodology (§5).

**Every claim on every stub must trace to a source.** If you cannot source a field, mark it `[UNKNOWN]` rather than guessing. Fabrication is the biggest risk in this brief.

The schema-stress report is **not optional** — without it, the schema-pinning team has no signal about what to fix. Be concrete: name fields, name enums, name machines that triggered the issue.

---

# Deliverable (2): notes/ folder

One notes file per cluster (≤12 notes files corresponding to ≤12 sub-subagents).

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/09-atlas/dm-mm-industrial-stubs/STATUS.md`:

```
# STATUS — dm-mm-industrial-stubs (Wave 6)

status: DONE | BLOCKED

files_changed:
  - research/09-atlas/dm-mm-industrial-stubs/findings.md
  - research/09-atlas/dm-mm-industrial-stubs/STATUS.md
  - research/09-atlas/dm-mm-industrial-stubs/notes/<each notes file>

word_count_findings: <integer; result of `wc -w findings.md`>
stub_count_mm: <integer; target 40>
stub_count_dm: <integer; target 40>
notes_files_count: <integer>
sub_subagents_spawned: <integer>

methodology_applied:
  delegated_long_reading: PASS|FAIL
  wrote_notes_to_files: PASS|FAIL
  composed_stubs_from_notes: PASS|FAIL
  no_runnable_code: PASS|FAIL
  no_json_files: PASS|FAIL
  web_search_used: PASS|FAIL
  read_reframe_docs: PASS|FAIL

self_pass_fail:
  structure: PASS|FAIL                                # 5 sections + source index
  stub_count: PASS|FAIL                               # 40 MM + 40 DM
  stub_fields_populated: PASS|FAIL                    # stub-required field set per brief
  schema_stress_report_concrete: PASS|FAIL            # named fields/enums/machines, not generalities
  coverage_targets_met: PASS|FAIL                     # TEP distribution + wallerstein distribution + ≥6 non-Western
  no_fabrication: PASS|FAIL                           # every claim sourced; [UNKNOWN] used when unsourceable
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL                      # parent_machine + phase_in_parent_seeded + artifact_type_in_2026 correct
  word_budget: PASS|FAIL                              # ≤6000
  wave0_variable_names_canonical: PASS|FAIL           # under wave0_state_variable_signature

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; deviations from required slate>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 6 findings: dm-mm-industrial-stubs atlas (80 stubs + schema-stress report; no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification.
- **No `.py` / `.ts` / `.json` / runnable code or data files** — all stubs in markdown.
- **No reading long books, papers, or corporate filings directly** — delegate via `Agent` tool.
- **Write notes for every cluster** before composing the atlas.
- **No fabrication** — `[UNKNOWN]` over guessing.
- Do NOT modify `brief.md` or any other brief/finding.

Now begin. **First action**: write `notes/plan.md` listing the 80 stubs you plan to produce (with required slate + your additions), the ≤12-cluster grouping for sub-subagent delegation, and the per-cluster sub-subagent prompt + source plan. Then read the reframe docs and your brief. Then execute the plan.
