# Phase 4 — Reasoning with primitive grammar

**MVP phase**: 4 (per `MVP_PLAN.md` §2 "Phase 4 — Reasoning with primitive grammar")
**Position in plan**: BLOCKED on Phase 3 (retrieval must work).
**Status**: TODO (skeleton; rename to `phase-4-DONE-reasoning/` when complete)
**Created**: 2026-05-24

---

## 1. Authoritative spec

`MVP_PLAN.md` §2 "Phase 4" is authoritative.

## 2. User-owned scope (DO NOT do)

The **autoresearch judge rubric design is user-owned** and explicitly out of supervisor scope (per `MVP_PLAN.md` Phase 4 + the boundary in `phase-0-DONE-schema/brief.md` §7). Do not draft prompts or pseudocode for the rubric.

## 3. Three interaction modes

- **Query mode**: explain how X coupled to Y.
- **Story mode** (Calvino layer): `(era, year, city, POV)` → constrained narrative from retrieved subgraph.
- **Cross-era prediction mode** (the headline): predict successor / emergent machines, each with `<|trace|>` justification.

## 4. Primitive grammar (per MVP_PLAN.md §1)

Seven tag types: `<|machine|>`, `<|coupling|>`, `<|signal|>`, `<|stress|>`, `<|transition|>`, `<|trace|>`, `<|new_machine|>`. System prompt teaches all seven; parser extracts and validates.

## 5. Causal kernel

`framework-native-generators` findings (Wave 6 — at `research/02-causal-substrate/framework-native-generators/findings.md`) supply the typed generation procedures the LLM runs for task (a) stub generation. The LLM does NOT free-associate stubs.

## 6. Deliverables (supervisor scope)

- `prime_radiant/reason.py` — Gemma / Sonnet reasoning loop
- `prime_radiant/parse.py` — parse 7-primitive grammar; validate against schema; route `<|new_machine|>` to `proposals/`
- `prime_radiant/judge.py` — Opus judge harness (calls user-owned rubric)
- `prime_radiant/autoresearch.py` — prompt-variant search loop

## 7. Boundaries

- Per `MVP_PLAN.md` §7.
- Autoresearch rubric is user-owned; supervisor wires harness, user authors rubric content.
- `<|new_machine|>` proposals go to `proposals/` queue — not auto-merged into the card set.
