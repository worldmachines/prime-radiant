# AGENT_STATE — session 3.ad (Tier-1 authoring supervisor)

## Mission
Author the last three §1.7.j seeds (trade unions / class struggle) — `iww-wobblies-1905`,
`indian-aituc-citu-trade-union-class`, `south-african-cosatu-1985` — closing §1.7.j at 22/22 and
taking the corpus 451 -> 454. Brief: `docs/briefs/2026-09-10/AUTHOR-cards-3ad.md`.

## DONE
- Orientation complete: 3.ad brief, 3.x + 3.ac pattern briefs, COMMON.md (2026-09-08),
  meta-supervisor-prompt.md MODE=AUTHOR + Live patches, PLAN_PROVENANCE_AND_GRAPH.md §2/§6,
  PROVENANCE.md §1/§2/§7, v0.2-surfaces.md 3.ac entry, STATUS.md §1.7.j.
- Pre-flight: all three target ids confirmed ABSENT from `data/01_raw/cards/` (451 on disk);
  `gate_cards.py --targets mm-25-trade-union-act-1871` runs clean.
- Dispatch scaffolding written to scratchpad `3ad/`: `live-patches.md`, `dispatch-common.md`.
- Baseline full suite confirmed on this worktree at 451 cards: **1850 passed / 3 skipped /
  1 xfailed** (242 s, credentials blanked).
- Dispatched both first-wave Sonnet authors (iww + aituc-citu), concurrent, model sonnet.
- **`d214c0b` data(cards): indian-aituc-citu-trade-union-class** — 1120 lines, 13 sources
  (11 pinned / 2 print-monograph exceptions), 22/22 spans verify, gate PASS, corpus 452,
  all 4 pre-commit hooks Passed.

- **`2c1919f` data(cards): iww-wobblies-1905** — 1440 lines, 9 sources all pinned, 35/35 spans
  verify, gate PASS, corpus 453, all 4 pre-commit hooks Passed.

## IN PROGRESS
- `south-african-cosatu-1985` — Sonnet author running (DM instance, 1985–live). Nothing
  uncommitted beyond this file.

## NEXT
1. When the cosatu author reports: gate + commit `south-african-cosatu-1985` (corpus -> 454).
2. Gate = round-trip; validate_card_collection; Tensions + DISTINCT FROM greps (check they are
   inside `description`); `snapshot_sources.py --verify <BARE STEM>`; `bootstrap_aliases.py`;
   `pytest tests/pipelines/test_ingest_e2e.py -q`; `gate_cards.py <id>`; commit WITH hooks
   (no `--no-verify`), staging the card + `conf/base/aliases/` + `data/02_intermediate/source_snapshots/`.
3. Full suite credentials-blanked (baseline 1850 passed / 3 skipped / 1 xfailed).
5. Close-out commit: STATUS.md §1.7.j -> 22/22 CLOSED corpus 454, research/PROGRESS.md 3.ad row,
   v0.2-surfaces.md batch-3.ad entry, DELETE this file.

## HOW TO RESUME
```sh
cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a4df3d299341e01be
git log --oneline -10                 # which cards already landed
ls data/01_raw/cards/ | wc -l         # 451 at start, 454 at close
cat docs/briefs/2026-09-10/AUTHOR-cards-3ad.md
cat /private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3ad/dispatch-common.md
```
Re-dispatch only the cards not yet on disk, in brief order. Never push, never merge.

**Known hazard**: committing while another author agent is still fetching sources makes
pre-commit stash the agent's in-flight untracked snapshots, see the tree change under it, and
roll the commit back ("files were modified by this hook", both hooks internally PASS). The card
stays staged, nothing is lost. Fix: `git add -A data/02_intermediate/source_snapshots/
conf/base/aliases/` so nothing is left unstaged, then re-commit. Snapshots are content-addressed
and additive, so committing another agent's captures early is harmless.
