# AGENT_STATE — session 3.z (Tier-1 authoring supervisor)

## 1. Mission
Author the five §1.7.j subaltern/resistance/liberation cards named in
`docs/briefs/2026-09-10/AUTHOR-cards-3z.md` (palmares, jamaica-maroons, saramaccan,
underground-railroad, INC) on this worktree branch, gate each, commit per card with hooks,
close out STATUS/PROGRESS/surfaces. No push, no merge.

## 2. DONE
- (nothing yet — orientation reads complete: brief 3.z/3.x/3.y, CLAUDE.md, HANDOFF_2026-09-10,
  COMMON.md, meta-supervisor-prompt.md incl. Live patches, PROVENANCE.md §2/§3/§5/§7,
  v0.2-surfaces 3.x + 3.y close-outs, batch-3-plan §1.7.j, exemplar bratva card.)
- Pre-flight verified: corpus 432 on disk; none of the five target ids present; all named
  sibling targets present.

## 3. IN PROGRESS
Cards 1 + 2 dispatched to Sonnet sub-subagents (2 concurrent, no worktree isolation):
`palmares-quilombo-brazil-1605` and `jamaica-maroons-windward-leeward-class`.
Nothing uncommitted in the repo yet — the authors write only
`data/01_raw/cards/<id>.yaml` + `data/02_intermediate/source_snapshots/`.

Scratchpad `3z/` holds the reusable dispatch material:
- `dispatch-common.md` — shared block (paths, provenance, **Live patches** verbatim, gate, reply format)
- `prompt-card3-saramaccan.md`, `prompt-card4-underground-railroad.md`, `prompt-card5-inc.md`
  — the three remaining dispatch prompts, written and ready to send as-is.

## 4. NEXT
1. (running) cards 1 + 2.
2. Gate + commit each (round-trip, cross-card, Tensions grep, DISTINCT FROM grep,
   `snapshot_sources.py --verify`, `bootstrap_aliases.py`, `test_ingest_e2e`, `gate_cards.py <ids>`,
   `uvx pre-commit run --files ...`).
3. Dispatch card 3 saramaccan + card 4 underground-railroad; gate + commit.
4. Dispatch card 5 indian-national-congress-inc-1885; gate + commit.
5. Full suite credentials-blanked (baseline 1850 passed / 3 skipped / 1 xfailed — never lower).
6. Close-out commit: STATUS §1.7.j → 5/22, PROGRESS 3.z row, v0.2-surfaces batch-3.z; delete this file.

## 5. HOW TO RESUME
Read this file, then `docs/briefs/2026-09-10/AUTHOR-cards-3z.md`, then
`git log --oneline main..HEAD` for what already landed. Scratch:
`/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3z/`.
Worktree: `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-ab41828a7d33160e5`.
