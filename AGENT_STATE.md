# AGENT_STATE — session 3.y (Tier-1 authoring supervisor)

## 1. Mission
Author the 4 remaining §1.7.i criminal / shadow-economy cards named in
`docs/briefs/2026-09-10/AUTHOR-cards-3y.md` (`russian-laundromat-money-laundering-2008`,
`conti-ransomware-collective-2020`, `lazarus-group-north-korean-apt-class`,
`wildlife-trafficking-network-class`) via Sonnet sub-subagents, gate each, commit per card with
hooks, close out STATUS/PROGRESS/surfaces. No push, no merge.

## 2. DONE
- Orientation: brief 3.y, brief 3.x, CLAUDE.md, HANDOFF_2026-09-10, COMMON.md §3/§6,
  meta-supervisor-prompt in full incl. Live patches, PROVENANCE §6/§7, v0.2-surfaces batch-3.x,
  STATUS §1.7.i, batch-3-plan §1.7.i seed list. `451ed0e`.
- Dispatch material written to `<scratchpad>/3y/`: `dispatch-common.md` (= common head +
  **Live patches verbatim** + session addenda A–I), `siblings.md` (pre-flighted era-tagged
  targets + session-sibling table), `live-patches.md`, `targets-bratva.txt`.
- Sonnet authors 1 + 2 dispatched concurrently (Agent tool, model sonnet, no worktree isolation):
  `russian-laundromat-money-laundering-2008` and `conti-ransomware-collective-2020`.

## 3. IN PROGRESS
- Worktree `.claude/worktrees/agent-a7fded0d68eedd470`, branch
  `worktree-agent-a7fded0d68eedd470`, based on main `73bcbcb` (corpus 428).
- `.venv` was rebuilt by the first `uv run` (fresh worktree); `gate_cards.py --targets` verified;
  pre-commit hooks confirmed FIRING on this worktree (4 hooks, skipped on a docs-only commit).
- Awaiting authors 1 + 2. Their card files are the only uncommitted paths expected:
  `data/01_raw/cards/russian-laundromat-money-laundering-2008.yaml`,
  `data/01_raw/cards/conti-ransomware-collective-2020.yaml`, plus new snapshots under
  `data/02_intermediate/source_snapshots/`.

## 4. NEXT (in order)
1. Gate + commit each card as it lands (round-trip, cross-card validators, Tensions grep,
   DISTINCT FROM grep, `snapshot_sources.py --verify`, `bootstrap_aliases.py`,
   `tests/pipelines/test_ingest_e2e.py`, `gate_cards.py <id>`, `uvx pre-commit run --files ...`).
2. Dispatch `lazarus-group-north-korean-apt-class` (banners against conti, both directions).
3. Dispatch `wildlife-trafficking-network-class` last.
4. Full suite credentials-blanked (baseline 1850 passed / 3 skipped / 1 xfailed — never lower).
5. Close-out commit: STATUS §1.7.i → 12/12, PROGRESS 3.y row, v0.2-surfaces batch-3.y section,
   delete this file.

## 5. HOW TO RESUME
```sh
cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a7fded0d68eedd470
git log --oneline -10
ls data/01_raw/cards/ | wc -l            # 428 + however many 3.y cards landed
cat docs/briefs/2026-09-10/AUTHOR-cards-3y.md
```
Re-read `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` (MODE=AUTHOR + Live patches) and
`docs/briefs/2026-09-10/AUTHOR-cards-3x.md`. Any card already committed is done — never re-author.
