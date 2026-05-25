# Schema Synthesis Agent — Brief

**Created**: 2026-05-24
**Dispatched by**: post-Wave-6 supervisor (per user instruction)
**Working environment**: supacode worktree on branch `agent/schema-synthesis` (off `main`)

> **Terminology note**: this brief uses **Steps 1–5** for the agent's internal work sequence to avoid confusion with the project's MVP Phases (−1, 0, 1, 2, 3, 4, 5) — see `MVP_PLAN.md` §2 for those.

---

## Mission

Produce **Machine Card schema v0.1** as a markdown specification (`schema_v0.1_draft.md`), synthesized **independently** from project research. You are not transcribing a pre-written spec; you are deriving the schema from the source material.

A subsequent agent (separate dispatch) will validate the schema against hand-authored worked-example cards and translate it to an implementation language (Pydantic, RDF + JSON-LD + OWL, or other — decision deferred). **Your job ends at the markdown spec + a reconciliation report against the prior supervisor's prescribed spec.**

---

## Why independent synthesis

The prior supervisor + a planning agent already produced a schema spec, now preserved as **Appendix A + Appendix B of `../brief.md`** (the Phase 0 supervisor brief at `phase-0-DONE-schema/brief.md`). The user wants the research-to-schema pipeline exercised *as originally designed* — research first, then derive schema — rather than transcribed from prior work.

Your independent synthesis serves as a check on that prior work:
- If your synthesis converges with the prescribed spec, that's strong validation.
- Where it diverges, the divergences are signal worth examining (either the prescribed spec missed something you caught, or the research underdetermines a choice the prior supervisor made on other grounds).

---

## Step 1 — Project context (no schema-shape inputs)

Read for grounding. These files inform *what the schema is for*; they do **not** prescribe its shape:

- `WHAT_THIS_IS.md`
- `Prime Radiant.md` (2-minute Asimov-frame essay)
- `RESEARCH_AUDIT_BRIEF.md` — live spec; §§2–4, 6 are load-bearing
- `MVP_PLAN.md` — read **TL;DR**, **§1 (core insight)**, **§3 (tech stack)**, **§4 (deferred)**, **§5 (risks)**. **Skip §2 MVP Phase 0** — it contains the prescribed schema sketch you must not inherit in Steps 2–4.
- `CLAUDE.md` — project conventions (no `.py` in research folders; sub-subagent discipline; etc.)

Take notes in `phase-0-DONE-schema/outputs/notes/01-context-<source>.md` per file.

**Where the schema comes from — strict**: every entity, field, enum, and constraint in Machine Card v0.1 must be derived from the research you read in Step 2 (every `findings.md` under `research/00-*` through `research/09-*`). Step 1's files only establish project goals and spec scope; they are **not** schema-shape inputs. Do **not** seed schema design from any early exploratory document. In particular: `chat_transcript.md` has been **archived as superseded** (`archive/chat_transcript.md`) — its early Machine-Card ontology has been replaced by the Wave 6 findings. Do not look for it or read it.

---

## Step 2 — Read all research 00–09

Read **every** `findings.md` under `research/00-*` through `research/09-*`. Per-source notes in `phase-0-DONE-schema/outputs/notes/<NN>-<topic>-<brief>.md`.

The research is summarized for project relevance, so most briefs you can read directly. **Long reads (full books, papers >2000 words, transcripts, multi-source aggregations) must be delegated to sub-subagents via the Agent tool**, per CLAUDE.md research phase rules. Sub-subagent budget is unlimited. Each sub-subagent writes back to a file in `notes/`; you compose by re-reading those files, not from context memory.

While reading, extract:

- **Entities** the schema must represent (machines, places, paths, snapshots, instances, ...)
- **Relations** the schema must encode (couplings, lineages, cross-era couplings, hosting, ...)
- **Attributes** entities carry (state variables, era/phase, motor, regime, ...)
- **Vocabularies / enums** the schema needs (the 23 canonical state vars, succession types, coupling kinds, transition pathways, ...)
- **Constraints** (cardinalities, mandatory-vs-optional, stub-validity thresholds, ...)
- **Tensions across briefs** — same surface modeled differently; decisions deferred to the schema; etc.

---

## Step 3 — Independent synthesis

**Forbidden in this step** — do not read:

- `../brief.md` Appendix A and Appendix B (prior supervisor's prescribed schema + reconciliation leans — at `phase-0-DONE-schema/brief.md`)
- `MVP_PLAN.md` §2 MVP Phase 0 (prescribed schema sketch)
- `research/SYNTHESIS.md` §2 (Venice-spec schema — biases the synthesis even though it's now superseded)

(You may read `research/SYNTHESIS.md` *outside* §2 for project context.)

Produce `schema_v0.1_draft.md`. Structure:

1. **Modeling stance** — what entities, relations, vocabularies the schema commits to, in ontology-grade language (entities + properties + relations + cardinalities + vocabulary). Design as if you were producing an OWL/RDF spec, even though the file is markdown. This keeps the design forward-compatible with RDF + JSON-LD + OWL even if the eventual implementation language is Pydantic.
2. **Per-entity field tables** — for each entity (Machine, MachineState, CrossEraCoupling, AdaptationEvent, ...), a table:
   `field | type | enum values | cardinality | required? | source brief(s) | rationale`
3. **Vocabularies** — every enum, listed with values + provenance + rationale for each value.
4. **Cross-brief tensions surfaced** — list every place two briefs modeled the same surface differently; record your reconciliation + rationale.
5. **The 5 reconciliations** (Step 4 below) — each as its own subsection.
6. **Open questions** — anything you couldn't resolve from research alone.

---

## Step 4 — The 5 reconciliations

Resolve each *from research*, not from prior supervisor leans (which you haven't seen yet):

1. **Coupling severity representation** — how should the schema encode the difference between a routine `substrate_provision` coupling and an existential single-node dependency (e.g., ASML → TSMC)? Options surfaced in the atlas include a new `black_hole_dependency` coupling kind, a `severity_scalar: float` field on existing couplings, or something else you derive.

2. **Fed Reserve typology breaks** — does Fed-1913 → Fed-Fiat-1971 → Fed-QE-2008 belong on one card (with tool/regime annotations) or on separate cards linked by lineage edges? Cite the lineage brief + atlas; decide.

3. **Hume/Smith DM-inside-MM** — how is an early DM-Dawn intellectual network hosted inside an MM institution represented in the schema? Options include: a dedicated DM-Dawn card with cross-era coupling back to the host MM card; a `crypto_continuation` lineage edge inside the MM card; something else.

4. **OpenAI nonprofit → capped-profit LP → PBC mutation** — typology break (3 cards in a lineage) or `organizational_history` sub-field on one card?

5. **ICANN / IETF / W3C** — under classes-first, does "internet-governance" warrant a class card with 3 instance stubs, or is it a tag on 3 instance cards with no parent class?

Each resolution gets: cited evidence, your decision, rationale, and (if the research is genuinely silent on a decision criterion) a flagged open question.

---

## Step 5 — Reconciliation with the prescribed spec

**Only after Step 4 ships to `schema_v0.1_draft.md`**, read:

- `../brief.md` Appendix A (prior prescribed schema) and Appendix B (prior reconciliation leans), at `phase-0-DONE-schema/brief.md`
- `MVP_PLAN.md` §2 MVP Phase 0 (prescribed schema sketch)
- `research/SYNTHESIS.md` §2 (Venice-spec baseline)

Produce `delta_report.md`. Structure:

1. **Convergences** — fields/enums/decisions where your independent synthesis matched the prescribed spec. (These are validation signals — flag them as such.)
2. **Your deviations** — where you went a different way. For each: what you proposed, what the prescribed spec proposed, why your reading of the research led you elsewhere.
3. **Their catches** — fields/considerations the prescribed spec includes that your synthesis missed. For each: was it a real gap (incorporate into the spec), a stack-level concern out of scope for the schema (note and move on), or genuine over-specification (call out)?
4. **Recommended next moves** — for each deviation: hold the line, accept the prescribed spec, or escalate to the user for arbitration.

---

## Deliverables

**Write everything under `phase-0-DONE-schema/outputs/`** in your worktree, committed to your branch:

- `phase-0-DONE-schema/outputs/STATUS.md` — step checkbox file the supervisor monitors
- `phase-0-DONE-schema/outputs/notes/*.md` — per-source notes from Steps 1 and 2
- `phase-0-DONE-schema/outputs/schema_v0.1_draft.md` — the spec (Steps 3 and 4)
- `phase-0-DONE-schema/outputs/delta_report.md` — reconciliation against the prescribed spec (Step 5)

**Do NOT write `STATUS.md`, `notes/`, or any deliverable at the worktree root.** Everything you produce goes inside `phase-0-DONE-schema/outputs/`. This keeps the agent's artifacts co-located with the phase folder on merge.

Do **not** create:

- `prime_radiant/schema.py` or any `.py` (handed off to a later agent)
- Hand-authored worked-example cards (handed off to a later agent)
- Any modification to `brief.md` / `findings.md` files
- Any new file under `research/`

---

## Boundaries

- Do not modify any `brief.md` or `findings.md`.
- Do not write `.py` / `.ts` / `.json` code.
- Do not dispatch Wave 7 or write SYNTHESIS v2.
- If a research brief is unclear, flag it in `schema_v0.1_draft.md` open questions — do not edit the brief.
- Do not pre-read forbidden material in Steps 1–4 (see Step 3 "Forbidden" block).

---

## Sub-subagent discipline (per CLAUDE.md)

- Delegate any single read plausibly >2000 words to a sub-subagent via the Agent tool. Unlimited budget.
- Each sub-subagent writes its notes to a file under `notes/` and returns a short summary.
- Compose your final deliverables by re-reading `notes/`, not from context memory.

---

## Status reporting

Create `phase-0-DONE-schema/outputs/STATUS.md` at session start with:

```
- [ ] Step 1: project context read
- [ ] Step 2: all research 00-09 read (notes in phase-0-DONE-schema/outputs/notes/)
- [ ] Step 3: schema_v0.1_draft.md sections 1-4 drafted
- [ ] Step 4: 5 reconciliations resolved (section 5 of schema_v0.1_draft.md)
- [ ] Step 5: delta_report.md produced
```

Mark each checkbox `[x]` as you complete the step. The supervisor watches this file via the Monitor tool. **Do not create a STATUS.md at the worktree root** — only the one inside `phase-0-DONE-schema/outputs/`.

---

## When you're done

Commit everything to your branch and update STATUS.md to all checked. The supervisor will review + escalate to the user for approval before merging. Do not push to main yourself.
