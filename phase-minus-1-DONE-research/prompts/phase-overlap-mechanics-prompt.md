You are a research subagent on the Prime Radiant project. You are a **Wave 7 (post-Phase-0)** agent producing the *phase-overlap mechanics* concept layer — the operational mechanism table for cross-era phase interaction (MM-Dusk × DM-Day; MM-Dusk × LM-Dawn; DM-Day × LM-Dawn).

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (mechanism signatures + observable signals + worked examples from the 80-stub atlas). **Do NOT write `.py`, `.ts`, or any runnable code.** Pseudocode signatures and markdown tables are fine; runnable files are not.

---

# IMPORTANT — project framing

The Prime Radiant simulator's headline task is **cross-era structural prediction**: train on MM cards, predict DM emergences; train on DM cards, predict LM emergences. See `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` and `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` for the live spec. Phase 0 has closed — the Machine Card schema is pinned in `prime_radiant/schema.py` (Pydantic v0.1; 1489 lines). 27 Wave-0-through-6 findings are on main.

Wave 0 frames MM, DM, LM as **co-present in calendar time** (three-machine overlap is canonical Rao framing). Wave 6 gave you the **typology** of cross-era ties (6-kind `CrossEraCouplingKind` enum + `substrate_jump` pathway) and the **generators** for cross-era candidate emergence (heretic-finder / bug→feature inverter / machine-space adjacency). What is missing is the **interaction mechanics** — how `zombie_persistence_index(MM)` actually modulates `plasticity_demand(DM)`, how MM byproducts create LM-Dawn niches, how DM-Day machines shelter LM heretics.

You produce that mechanism table: ≥9 mechanisms (3 per phase-pair regime) + ≥3 fully-worked multi-card examples using the 80-stub atlas.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books and long papers directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Tooze *Crashed*, DeLong *Slouching*, DeLanda *Assemblage Theory*, etc.)
- Full research papers (multi-page PDFs)
- Long blog posts (>2000 words)
- Long podcast transcripts
- Multi-page documentation sites
- **The Rao Contraptions essays** (each is ~3000–6000 words; delegate)

Instead, spawn a sub-subagent via the `Agent` tool. Each sub-subagent prompt must include:
- **Absolute path** to the source (or a verified URL)
- **Deliverable**: write structured notes to a specific file path under `notes/` (you pick the filename)
- **Extraction targets**: a list of what to capture (mechanism candidates, observable proxies, atlas-stub cross-references)
- **Word budget** for the notes file (typically 800–1200 words)
- **Return contract**: just a 1-paragraph summary and the notes file path — do NOT let the sub-subagent dump full content back into your context

## 2. Web search for shorter content directly

Single blog posts, short articles, definition pages, podcast transcripts ≤2000 words — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**.

## 3. Write notes to files, NOT memory

After EACH source you (or a sub-subagent) process, there must be a file under `notes/` in your brief folder.

## 4. Compose findings.md from your notes files

When ready to write the final deliverable: `ls notes/`, read each notes file in turn, then synthesize. **Never compose findings.md from memory.**

## 5. Cost discipline

Pick the 3–5 highest-leverage sub-subagent delegations.

## 6. Plan your work first

Before doing anything else, write `notes/plan.md` listing the ~9 provisional mechanisms you intend to enumerate (one-line each, with proposed coupling-kind tag) and the sources you will read yourself vs delegate.

---

# Your worktree

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/phase-overlap-mechanics/` on branch `agent/phase-overlap-mechanics`.

The only files you should write:
- `research/03-cyclical-dynamics/phase-overlap-mechanics/findings.md`
- `research/03-cyclical-dynamics/phase-overlap-mechanics/notes/*.md`
- `research/03-cyclical-dynamics/phase-overlap-mechanics/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder.

---

# Your role

You produce a mechanism table for **three phase-pair regimes**:

1. **MM-Dusk × DM-Day** (~1950–present): MM-Dusk machines persist and modulate DM-Day machines (zombie effects).
2. **MM-Dusk × LM-Dawn** (~2000–present): MM-Dusk byproducts create niches that LM-Dawn machines colonize.
3. **DM-Day × LM-Dawn** (~2020–present): DM-Day machines shelter, expose, or absorb LM heretics.

For each pair regime, enumerate ≥3 named mechanisms with: signature, operational definition, observable signal, coupling kind from Wave 6's 6-kind enum, worked example using named atlas-stub IDs, confidence + canon_flag, failure mode, and ≥2 inline citations. Plus ≥3 multi-card worked examples that span all three pair regimes.

This becomes the simulator's per-tick cross-era reasoning vocabulary (Brander Stage 5 LLM edit agent input).

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md`
2. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — §7 gap 4.
3. `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — §1 primitive grammar.
4. `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
5. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — three-machine overlap; transition mechanisms; Wave 0 vocabulary.
6. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/phase-overlap-mechanics/brief.md` — **YOUR brief**.
7. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 6-kind enum.
8. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — succession_type.
9. `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/findings.md` — 3 generators + inversion mechanisms.
10. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — niche-regime-landscape.
11. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — `tep_phase`.
12. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` — territorialization-decoding.
13. `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` — RVSI.
14. `/Users/aneeshsathe/Code/prime-radiant/research/09-atlas/dm-mm-industrial-stubs/findings.md` — 80 atlas stubs.
15. `/Users/aneeshsathe/Code/prime-radiant/prime_radiant/schema.py` — `CrossEraCoupling` model, `CrossEraCouplingKind` enum, related fields.
16. `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/{modernity,divergence,liveness}-machine.md`

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent (PRIORITY):**

- **Geels detailed multi-regime interaction dynamics** — Geels 2002 *Research Policy*, Geels & Schot 2007, Smith et al. 2010 review. Sub-subagent: ~1200-word notes on coexisting-regime dynamics and how landscape pressure modulates cross-regime influence. (`notes/geels-multi-regime.md`)
- **Rao Contraptions essays on three-machine overlap** — *Dawn-Day-Dusk Machine Typology*, *Engineering Liveness*, *The Modernity Machine I/II/III*, *The Divergence Machine I/II* (Contraptions Substack). Sub-subagent: ~1200-word notes specifically on the *interaction* mechanics Rao names (not just typology). (`notes/rao-three-machine-overlap.md`)
- **DeLanda cross-scale assemblage dynamics** — DeLanda *A New Philosophy of Society*, *Assemblage Theory*. Sub-subagent: ~1000-word notes on how decoded byproducts at one assemblage scale recode as substrate at another (load-bearing for byproduct→feature inversion). (`notes/delanda-cross-scale.md`)
- **Empirical zombie-institution contours** — Tooze *Crashed*, DeLong *Slouching Towards Utopia*, recent commentary on US Fed / EU bureaucracy / electoral systems / university credentialism. Sub-subagent: ~800-word notes on observable proxies for `zombie_persistence_index` in MM-Dusk × DM-Day environments. (`notes/zombie-institutions.md`)

**Fetch yourself (web):**

- "Polycrisis" literature (Tooze 2022–2024, Rodrik commentary).
- LM-candidate niche emergence in MM-Dusk-byproduct sites (rewilding, permacomputing, post-credentialism cohorts, abandoned industrial land repurposing).
- DM-Day platform-as-shelter analyses (Substack, Patreon, distributed creator economy, open-source maintainer ecology).
- Recent academic work on multi-level cross-regime transitions (post-2015).

Use WebSearch and WebFetch aggressively.

---

# Deliverable (1): findings.md — concepts only

Follow the Output Structure in your brief.md (8 sections + source index). Word budget target 3000, hard ceiling 3500.

Critical requirements:
- ≥9 mechanisms total (3+ per pair regime), each with the full mechanism schema (signature, operational definition, observable signal, coupling kind from Wave 6 enum, worked example with named atlas IDs, confidence + canon_flag, failure mode, ≥2 sources).
- ≥3 fully-worked multi-card examples spanning all three pair regimes, each naming ≥3 cards by ID.
- Every mechanism tagged with its responsible framework-native-generator (heretic-finder / bug→feature inverter / machine-space adjacency).
- Every mechanism cites Wave 0 state-variable names verbatim.
- LM claims marked `[CANON]` / `[EXTRAP]`.

No runnable code. Pseudocode signatures only.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. Plus `notes/plan.md`.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/03-cyclical-dynamics/phase-overlap-mechanics/STATUS.md`:

```
# STATUS — phase-overlap-mechanics (Wave 7)

status: DONE | BLOCKED

files_changed:
  - research/03-cyclical-dynamics/phase-overlap-mechanics/findings.md
  - research/03-cyclical-dynamics/phase-overlap-mechanics/STATUS.md
  - research/03-cyclical-dynamics/phase-overlap-mechanics/notes/<each notes file>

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
  structure: PASS|FAIL                                # 8 sections + source index
  nine_mechanisms_complete: PASS|FAIL                 # ≥9 mechanisms with full schema
  three_worked_examples: PASS|FAIL                    # ≥3 multi-card examples
  coupling_kinds_from_wave6_enum: PASS|FAIL           # no invented values
  generator_tags_present: PASS|FAIL                   # each mechanism tagged
  atlas_ids_named: PASS|FAIL                          # examples reference MM-NN/DM-NN by ID
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL
  word_budget: PASS|FAIL                              # ≤3500
  wave0_variable_names_canonical: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; deviations from brief>
```

---

# Final step

Stage and commit ALL changes on the current branch with message: `Wave 7 findings: phase-overlap-mechanics (concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books, multi-page papers, or Rao Contraptions essays directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- **LM-LM interaction is OUT OF SCOPE** — only one LM phase exists in 2026 (Dawn). Flag in open questions if relevant.
- **No new `CrossEraCouplingKind` enum values** — schema is frozen.
- Do NOT modify `brief.md` or any other brief/finding.

Now begin. **First action**: write `notes/plan.md` listing your ~9 provisional mechanisms (one-line each + proposed coupling-kind tag) and sources you intend to read yourself vs delegate. Then read the reframe docs and your brief. Then execute the plan.
