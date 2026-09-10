# AGENT_STATE — session 3.ab (Tier-1 authoring supervisor)

## 1. Mission
Author exactly 5 §1.7.j cards (sncc, black-panther-party, aim, un-drips, idle-no-more) on this
worktree branch per `docs/briefs/2026-09-10/AUTHOR-cards-3ab.md`; gate + commit per card; close-out
rows; no push, no merge.

## 2. DONE
- Orientation complete (brief 3.ab, 3.x/3.z/3.aa, CLAUDE.md, HANDOFF 2026-09-10, COMMON.md,
  meta-supervisor-prompt incl. Live patches, guide section map, PROVENANCE §2/§3/§7,
  surfaces 3.x/3.z/3.aa). Base commit de35d18, corpus 442.

## 3. IN PROGRESS
- Dispatching Tier-2 Sonnet authors: card 1 `sncc-snic-1960` + card 2 `black-panther-party-1966`.

## 4. NEXT
1. Gate + commit card 1, card 2.
2. Dispatch cards 3 (`american-indian-movement-aim-1968`) + 4 (`un-drips-indigenous-2007`); gate + commit.
3. Dispatch card 5 (`idle-no-more-canada-2012`, LM — every field needs an EXTRAP component); gate + commit.
4. Full suite credentials-blanked (baseline 1850 passed / 3 skipped / 1 xfailed).
5. Close-out commit: STATUS §1.7.j -> 15/22, research/PROGRESS.md 3.ab row, v0.2-surfaces batch-3.ab;
   delete this file in that commit.

## 5. HOW TO RESUME
- `git log --oneline` on this branch shows which cards are committed; `git status` shows uncommitted.
- Per-card gate: round-trip; `validate_card_collection`; `grep -L '## Tensions'` / `'DISTINCT FROM'`;
  `uv run python scripts/snapshot_sources.py --verify <ids>`; `uv run python scripts/bootstrap_aliases.py`;
  `uv run pytest tests/pipelines/test_ingest_e2e.py -q`; `uv run python scripts/gate_cards.py <ids>`;
  `uvx pre-commit run --files data/01_raw/cards/<id>.yaml ...`. Commit WITH hooks.
- Scratch: /private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3ab/.
