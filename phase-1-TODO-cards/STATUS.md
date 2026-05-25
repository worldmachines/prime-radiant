# Phase 1 — Status

**Created**: 2026-05-24
**Phase brief**: `brief.md` (sibling)
**Closes when**: ≥200 cards loaded, lineage + cross-era audits PASS, manual review of 10-card sample PASS.
**Blocked by**: Phase 0 implementation file commit.

## Prep checkboxes (from `prep.md`)

- [ ] DuckDB + VSS smoke test passes (`scripts/verify_stack.py` extended)
- [ ] llama.cpp + gemma3-embedding round-trip confirmed
- [ ] Gemma 3 4B no-context prompt produces coherent text
- [ ] `seeds/mm_dawn_day.txt` populated
- [ ] `seeds/lm_dawn.txt` populated
- [ ] `seeds/instances.txt` populated

## Phase 1 sub-checkboxes

- [ ] Phase 0 closed (precondition)
- [ ] Sonnet bulk-gen prompt drafted (`prompts/`)
- [ ] First batch of 20 cards generated and inspected
- [ ] All ~80 atlas stubs promoted to full cards
- [ ] MM-Dawn / MM-Day cards generated from `seeds/mm_dawn_day.txt`
- [ ] LM-Dawn cards generated from `seeds/lm_dawn.txt`
- [ ] Instance cards generated from `seeds/instances.txt`
- [ ] Dangling couplings resolved (second pass)
- [ ] Lineage-link audit PASS
- [ ] Cross-era coupling audit PASS (every LM card ≥3 MM/DM couplings)
- [ ] Manual review of 10 random cards PASS
- [ ] All cards loaded into `data/prime_radiant.duckdb`
- [ ] Phase 1 close: PROGRESS row appended + directory renamed `phase-1-DONE-cards/`

## Notes

(Append observations, blockers, decisions here as they arise.)
