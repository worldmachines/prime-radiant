# Phase 1 — Bootstrap 200–500 Machine Cards

**MVP phase**: 1 (per `MVP_PLAN.md` §2 "Phase 1 — Bootstrap 200–500 cards")
**Position in plan**: BLOCKED on Phase 0 (schema must commit in implementation form).
**Status**: TODO (skeleton; rename to `phase-1-DONE-cards/` when complete)
**Created**: 2026-05-24

---

## 1. Authoritative spec

`MVP_PLAN.md` §2 "Phase 1 — Bootstrap 200–500 cards" is authoritative. This file orients; defer details to MVP_PLAN to avoid drift.

## 2. Sequence (per MVP_PLAN.md Phase 1)

1. Confirm Phase 0 schema committed in implementation form.
2. Wire Claude Sonnet API client for bulk generation.
3. Generate cards in batches of ~20 from seed sources:
   - 80 stubs from `research/09-atlas/dm-mm-industrial-stubs/findings.md` (already produced; promote stubs to full cards)
   - ~60–80 from `seeds/mm_dawn_day.txt` (hand-curated)
   - ~40–60 from `seeds/lm_dawn.txt` (hand-curated; all `[EXTRAP]`)
   - ~20–80 instance expansions where singularly load-bearing
4. Second pass: resolve dangling couplings (create `stub_flag=True` placeholders or drop).
5. Lineage-link audit: every `succeeds`/`succeeded_by` closes.
6. Cross-era coupling audit: every LM card declares ≥3 couplings to active MM/DM machines.
7. Manual review of 10 random cards before mass-loading.

## 3. Prep (do during Phase 0)

See `prep.md` (sibling) — stack validation + seed file creation. Originally extracted from the obsolete `PHASE_0_HANDOFF.md` Part A.

## 4. Inputs

- Phase 0 implementation file (`prime_radiant/<schema-file>`)
- `seeds/mm_dawn_day.txt`, `seeds/lm_dawn.txt`, `seeds/instances.txt` (from `prep.md`)
- `research/09-atlas/dm-mm-industrial-stubs/findings.md` (80 stub seeds)
- `research/SYNTHESIS.md` v2 (after Phase −1 closes) — granularity + class-first guidance
- `RESEARCH_AUDIT_BRIEF.md` §6.1 (classes-first), §6.5 (stub-validity gradient)

## 5. Deliverables

- `data/cards/*.json` — one file per card (audit trail)
- `data/prime_radiant.duckdb` populated with all cards (initial load — embeddings come in Phase 2)
- Lineage closure report
- Cross-era coupling audit report

## 6. Prompts

To be drafted when phase activates. Place in `prompts/`. Likely shape:
- `bulk-card-gen-prompt-template.md` — the Sonnet prompt per `MVP_PLAN.md` Phase 1 illustrative template
- `lineage-audit-agent.md` — verification pass

## 7. Boundaries

- No code in `research/<brief>/` (per `CLAUDE.md`).
- Cost track: 500 cards × ~3k tokens × multi-snapshot ≈ $20–40 on Sonnet. Switch to Haiku if it balloons (per `MVP_PLAN.md` §5 Risk 9).
- Don't auto-promote LLM-emitted `<|new_machine|>` stubs — they go to `proposals/` queue for human review (per `MVP_PLAN.md` Phase 4 parser).

## 8. Risks (per MVP_PLAN.md §5)

- Card-gen hallucinating couplings (esp. cross-era) → two-pass generation; cross-era audit.
- Classes-vs-instances granularity wrong → start with ~60 classes + ~20 instances; revisit after first batch.
- Phase-snapshot generation expensive → 2–4 snapshots per card by default; sparse OK.
- Cross-era coupling graph too dense → ≤8 cross_era couplings per card; edge-pruning pass.
