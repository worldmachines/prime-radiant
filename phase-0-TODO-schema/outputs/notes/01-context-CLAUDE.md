# Notes — CLAUDE.md (project conventions)

Already in context as project-instructions injection. Schema-relevant conventions only.

## Schema-relevant conventions

- Schema lives at `prime_radiant/schema.py` (Pydantic v2) — but **I do not write this file**. My deliverable is `schema_v0.1_draft.md`.
- Schema is downstream of research findings; field names must be traceable to research source.
- Wave 0 (`00-world-machines-eras`) defines required schema fields: `regime`, `pace_layer`, `machine_lifespan`, `[CANON]`/`[EXTRAP]` flags.
- Wave 1 ontology (`bryant-onto-cartography`, `delanda-assemblage`) defines load-bearing Machine/Path/Place distinction.
- Compile `field_name → research_source → constraint` table before pinning.
- Hand-author Venice 1500 Maritime Trade reference card to validate fields. (Out of scope for me — Phase 0 A.3.)

## Research-phase rules (apply to me indirectly)

- No runnable code in `research/<brief>/`. Don't add `.py` files.
- Sub-subagents for long reads (books, papers >2000 words, transcripts).
- Don't modify any `brief.md`.
- `archive/chat_transcript.md` is **superseded** — do not seed schema from it.

## Document hierarchy (which doc owns what)

- `MVP_PLAN.md` — today's build plan; supersedes spike spec in `2026-04-27.md`.
- `RESEARCH_AUDIT_BRIEF.md` — live spec; the reframe document.
- `research/SYNTHESIS.md` — current schema baseline (§2 is what I must NOT read in Step 3).
- `research/PROGRESS.md` — live status of research agents.
- `archive/chat_transcript.md` — archived as superseded; do not seed.

## Net effect on the schema synthesis

- The schema must be derivable from the 27 `findings.md` files plus Wave 0 vocabulary.
- I am writing markdown; another agent translates to Pydantic.
- I owe a `field_name → research_source → constraint` table.
