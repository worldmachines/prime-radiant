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
- `df2f787` chore(3.ai): AGENT_STATE initialised.
- `0516d00` data(cards): panini-sanskrit-grammar-class (MM class, -500-live, 1045 lines).
  13 citations all pinned, 23/23 spans, 3 intra + 1 cross (structural_homology ->
  icann-ietf-w3c-internet-governance-1998), 3 banners. Gate 0 hard / 0 soft.
- `a0fecba` data(cards): cairo-geniza-1000 (MM instance, 1000-1897, DEAD, 1291 lines).
  6 citations / 5 pinned / 1 unpinned (Goitein 6-vol set), 15/15 spans, 4 intra
  (incl. parallel_class -> dunhuang at window [1000,1000]) + 1 cross
  (structural_homology -> public-interest-internet-archive-class), 3 banners.
  Gate 0 hard / 1 soft (dangling dunhuang target — resolves in wave 2).
- `bfc17af` data(cards): dunhuang-mogao-cave-manuscripts-class (MM class, 400-1002, DEAD, 1341
  lines). 5 citations / 4 pinned / 1 unpinned (Rong 2013 monograph), 21/21 spans, 3 intra
  (incl. reciprocal parallel_class -> cairo-geniza at [1000,1002]) + 1 cross
  (structural_homology -> public-interest-internet-archive-class). 3 banners. 0 hard / 0 soft,
  and the geniza card's dangling target now resolves.
- `8ac10a8` data(cards): timbuktu-manuscripts-mali-class (MM class, 1300-live, 1344 lines).
  10 citations / 8 pinned / 2 unpinned (Hunwick 1999, Saad 1983 print), 21/21 spans, 3 intra +
  2 cross (substrate_provision -> internet-archive; structural_homology ->
  indigenous-data-sovereignty-class), 5 phase_snapshots (2012-13 occupation is #5), 3 banners.
  0 hard / 0 soft. Soft MachineCardWarning: 5 phase_snapshots vs the 2-4 default.
- `3ba44e6` chore: AGENT_STATE after the host kill.


## 3. IN PROGRESS
- Wave 3: `oed-oxford-english-dictionary-1857` dispatched to a Sonnet author (last card).
- Uncommitted paths: AGENT_STATE.md (this file).

## 4. NEXT
1. Wave 3: oed -> gate -> commit (hooks on).
2. Full suite credentials-blanked (>= 1850 passed / 3 skipped / 1 xfailed):
   export CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" ; uv run pytest -q
3. Close-out commit: STATUS.md §1.7.l -> 10/15, research/PROGRESS.md 3.ai row,
   phase-1-TODO-cards/outputs/v0.2-surfaces.md batch-3.ai section, delete AGENT_STATE.md.

## 5. HOW TO RESUME
- `git log --oneline` in this worktree tells you which cards landed.
- `ls data/01_raw/cards/ | grep -E 'panini|geniza|dunhuang|timbuktu|oed'` for on-disk state.
- Re-dispatch only the missing cards, in the brief's order.
- If a WIP checkpoint commit made with `--no-verify` exists: `git reset --soft` it and re-commit
  through the hooks.
- Orchestrator constraint (2026-09-11): NEVER edit pyproject.toml or uv.lock (another session
  owns them this cohort); never run ruff/any formatter or bulk fixer over the tree.
- Per-card gate: Pydantic round-trip; `uv run python scripts/gate_cards.py <stem>`;
  `uv run python scripts/snapshot_sources.py --verify <bare-stem>` (BARE stem, no `machine:` prefix);
  `uv run python scripts/bootstrap_aliases.py`; `uv run pytest tests/pipelines/test_ingest_e2e.py -q`;
  `uvx pre-commit run --files <changed files>`.
