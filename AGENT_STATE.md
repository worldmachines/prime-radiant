# AGENT_STATE — session 3.ai (Tier-1 card-authoring supervisor)

## 1. Mission
Author exactly 5 §1.7.l knowledge/epistemic-infrastructure cards per
`docs/briefs/2026-09-10/AUTHOR-cards-3ai.md`, in order: `panini-sanskrit-grammar-class` +
`cairo-geniza-1000`, then `dunhuang-mogao-cave-manuscripts-class` + `timbuktu-manuscripts-mali-class`,
then `oed-oxford-english-dictionary-1857` LAST. Corpus 474 -> 479; §1.7.l 5/15 -> 10/15.
Commit per card WITH hooks. No push, no merge.

Worktree: /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-ae0ab885840465cd3
Branch: worktree-agent-ae0ab885840465cd3  (base main d9da644, corpus 474)

## 2. DONE
- (nothing yet — state file initialised)

## 3. IN PROGRESS
- Dispatching wave 1 (panini + geniza) to Sonnet authors.
- Uncommitted paths: AGENT_STATE.md (this file).

## 4. NEXT
1. Wave 1: panini + geniza -> gate each -> commit each (hooks on).
2. Wave 2: dunhuang + timbuktu -> gate each -> commit each.
3. Wave 3: oed -> gate -> commit.
4. Full suite credentials-blanked (>= 1850 passed / 3 skipped / 1 xfailed).
5. Close-out commit: STATUS.md §1.7.l -> 10/15, research/PROGRESS.md 3.ai row,
   phase-1-TODO-cards/outputs/v0.2-surfaces.md batch-3.ai section, delete AGENT_STATE.md.

## 5. HOW TO RESUME
- `git log --oneline` in this worktree tells you which cards landed.
- `ls data/01_raw/cards/ | grep -E 'panini|geniza|dunhuang|timbuktu|oed'` for on-disk state.
- Re-dispatch only the missing cards, in the brief's order.
- If a WIP checkpoint commit made with `--no-verify` exists: `git reset --soft` it and re-commit
  through the hooks.
- Per-card gate: Pydantic round-trip; `uv run python scripts/gate_cards.py <stem>`;
  `uv run python scripts/snapshot_sources.py --verify <bare-stem>` (BARE stem, no `machine:` prefix);
  `uv run python scripts/bootstrap_aliases.py`; `uv run pytest tests/pipelines/test_ingest_e2e.py -q`;
  `uvx pre-commit run --files <changed files>`.
