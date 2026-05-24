You are a research subagent on the Prime Radiant project. You are a **Wave 6 (post-reframe)** agent producing the *cross-era coupling typology* concept layer for the simulator.

**This is background research, not implementation.** Your deliverable is conceptual capture with operational density (typed handles, named mechanisms, schema fragments in prose). **Do NOT write `.py`, `.ts`, or any runnable code.** Pseudocode and adjacency-list prose are fine; runnable files are not.

---

# IMPORTANT — the project spec has been REFRAMED since the prior 23 briefs

The 23 merged research findings under `research/` were dispatched with **Venice 1500→1600 as the spike anchor**. The project's actual purpose, as of 2026-05-23, is **cross-era structural prediction** — train an AI on Modernity Machine (MM) cards to predict Divergence Machine (DM) emergences; train on DM to predict Liveness Machine (LM) emergences. See `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` and `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` for the live spec. Read both before your brief.md.

The earlier findings are **not invalidated** — most transfer cleanly. You are **extending** the ontology with cross-era coupling machinery the original spec didn't need.

---

# Methodology — read carefully, this is load-bearing

You are running in a finite context window. Past agents on this project blew context by reading whole books and long papers directly, then losing detail when the harness compacted. **Follow these rules**.

## 1. Delegate long-content reading to sub-subagents (Agent tool)

For any of these source types, **do NOT read them yourself**:
- Books (Arrighi *The Long Twentieth Century*, DeLanda *A Thousand Years*, Stiegler *Technics and Time*)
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

## 2. Web search for shorter content directly

Single blog posts, short articles, definition pages, podcast transcripts ≤2000 words — fetch yourself with `WebFetch` / `WebSearch`. Use them **aggressively**.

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

`/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/cross-era-coupling-typology/` on branch `agent/cross-era-coupling-typology`.

The only files you should write:
- `research/01-ontology/cross-era-coupling-typology/findings.md`
- `research/01-ontology/cross-era-coupling-typology/notes/*.md`
- `research/01-ontology/cross-era-coupling-typology/STATUS.md`

Do NOT modify `brief.md`. Do NOT touch any other folder.

---

# Your role

`RESEARCH_AUDIT_BRIEF.md` §2 introduces a 5-element typology for couplings that span world-machine eras (`zombie_dependency`, `adapted_inheritance`, `hostile_inheritance`, `parasitic_extraction`, `substrate_provision`). This typology is asserted but not research-grounded. Every LM Machine Card must declare its couplings to still-active MM and DM machines — without a validated typology, those declarations will be ad hoc.

You also extend Geels's 4-pathway transition enum with `substrate_jump` for corporeal→incorporeal Machine migrations (per `RESEARCH_AUDIT_BRIEF.md` §5).

Your validated typology becomes the cross-era coupling vocabulary every downstream Machine Card uses.

---

# Required reading (in this order; short stuff, read yourself)

1. `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` — what the project actually is. 2-minute read.
2. `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — the reframe; §2 is YOUR proposed typology, §5 is the substrate_jump pathway you're adding.
3. `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation.
4. `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor; the three-machine simultaneity property is the WHY of cross-era couplings. ~4300 words; if it would blow your context, dispatch a sub-subagent to summarize to `notes/wave0-anchor.md` first.
5. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant Path typology; you're extending.
6. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/brief.md` — **YOUR brief**. Read in full.
7. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` — territorialization-decoding mechanism (source for `adapted_inheritance`).
8. `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md` — `translation_event` (source for `parasitic_extraction` via betray-translation).
9. `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — 4-pathway typology (you're extending with substrate_jump).
10. `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/chase-dunn-wallerstein-arrighi/findings.md` — zombie hegemony (canonical `zombie_dependency` source).
11. `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` — `Flow` sub-class.
12. `/Users/aneeshsathe/Code/prime-radiant/research/SYNTHESIS.md` — current schema baseline (§2 extended, not replaced).
13. Matiswiki concept pages (short — read yourself):
    - `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/modernity-machine.md`
    - `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/divergence-machine.md`
    - `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/liveness-machine.md`

---

# Sources to investigate (apply the methodology)

**Delegate via sub-subagent:**
- Arrighi *The Long Twentieth Century* (1994) and *Adam Smith in Beijing* (2007). Chapters on financialization → terminal crisis → zombie hegemony. If books inaccessible, web-search for open-access lectures + Foster-McChesney summaries.
- DeLanda *A Thousand Years of Nonlinear History* — chapters on territorialization-decoding across eras. If inaccessible, sub-subagent uses Protevi LSU lecture notes + Daniel Little blog summaries.
- Stiegler *Technics and Time* — concept of "tertiary retention" for inherited technical substrate. Likely needs sub-subagent web search for accessible secondary summaries.

**Fetch yourself (web):**
- Contemporary writing on "zombie institutions" (Beck), "infrastructural inheritance", "legacy systems as infrastructure"
- Bratton on platforms-as-infrastructure (Stack-era writing)
- Post-Soviet zombie-state literature (Wilson, Krastev recent commentary)
- Generic "platform-as-substrate" literature

**Use WebSearch and WebFetch aggressively.** The failure mode of past agents has been under-searching, not over-searching. Do NOT treat "sparingly" as a default for any source category.

---

# Deliverable (1): findings.md — concepts only

Follow the Output Structure in your brief.md (7 sections + source index). Word budget target 3500, hard ceiling 4000.

The Coupling-typology section and the LM-card-stubs section are the most load-bearing pieces. Each coupling kind must have a definition + canonical-source grounding + worked historical example + observable signal + distinguishing test vs. nearest other kind.

**Do not preserve the proposed 5-element list out of deference.** If a kind is unsupported by sources, recommend collapse/rename. If sources surface additional kinds (`mutualistic_coupling`, `sublimation_coupling`, `inversion_coupling`), recommend additions with rationale.

---

# Deliverable (2): notes/ folder

Every source you (or a sub-subagent) processed gets a notes file. The supervisor will spot-check that notes exist for the sources cited in findings.md.

---

# Deliverable (3): STATUS.md

Write this exact structure at `research/01-ontology/cross-era-coupling-typology/STATUS.md`:

```
# STATUS — cross-era-coupling-typology (Wave 6)

status: DONE | BLOCKED

files_changed:
  - research/01-ontology/cross-era-coupling-typology/findings.md
  - research/01-ontology/cross-era-coupling-typology/STATUS.md
  - research/01-ontology/cross-era-coupling-typology/notes/<each notes file>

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
  structure: PASS|FAIL                       # 7 sections + source index
  operational_handles: PASS|FAIL             # validated enum + observable signals + distinguishing tests
  worked_examples: PASS|FAIL                 # ≥3 substrate-jump, ≥5 LM card stubs
  citations_inline: PASS|FAIL
  world_machines_lens: PASS|FAIL             # cross-era couplings explicit; [CANON]/[EXTRAP] flags
  word_budget: PASS|FAIL                     # ≤4000
  wave0_variable_names_canonical: PASS|FAIL

overall: PASS|FAIL

blockers: <none, or list>
notes: <any caveats; open issues; deviations from brief>
```

---

# Final step

Stage and commit ALL changes (`findings.md`, every file in `notes/`, `STATUS.md`) on the current branch with message: `Wave 6 findings: cross-era-coupling-typology (post-reframe; concepts only, no code)`. Do not push.

---

# Boundaries

- **Headless mode** — do not ask the supervisor for clarification. Make best judgment, document caveats in `STATUS.md` notes.
- **No `.py` / `.ts` / runnable code** — concepts only.
- **No reading long books or papers directly** — delegate via `Agent` tool.
- **Write notes for every source** before composing findings.md.
- Do NOT modify `brief.md` or any other brief/finding.

Now begin. **First action**: write `notes/plan.md` listing the sources you intend to read yourself vs delegate. Then read the reframe docs (`WHAT_THIS_IS.md`, `RESEARCH_AUDIT_BRIEF.md`) and your brief. Then execute the plan.
