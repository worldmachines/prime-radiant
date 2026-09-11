# AGENT_STATE — session 3.ag (Tier-1 authoring supervisor)

## Mission
Author the last five §1.7.k cards per `docs/briefs/2026-09-10/AUTHOR-cards-3ag.md`, closing the
cluster at 15/15 and the corpus at 469; commit one card at a time WITH hooks; close out
STATUS/PROGRESS/v0.2-surfaces; no push, no merge.

## DONE
- `b8eb586` chore(3.ag): AGENT_STATE
- `45064a5` data(cards): vatican-holy-year-jubilee-administration-class (MM class, 1300-live, 1159
  lines, 14 works / 12 pinned, 15/15 spans, gate PASS 0 hard 0 soft)
- `c6fba90` data(cards): cao-dai-vietnamese-syncretism-1926 (MM instance, 1926-live, 950 lines,
  12 works / 9 pinned, 24/24 spans, gate PASS 0 hard 1 justified soft)
- Pre-session full-suite baseline measured on this worktree at 464 cards:
  **1850 passed / 3 skipped / 1 xfailed**. gate_cards.py --all PASS, ratchet 397 waived / 0 hard.

## IN PROGRESS
- Sonnet authors 3 + 4 dispatched concurrently: `soka-gakkai-japan-1930` (DM instance) and
  `iskcon-hare-krishna-1966` (DM instance). Nothing uncommitted in the tree except whatever those
  two agents are writing (`data/01_raw/cards/<id>.yaml` + `data/02_intermediate/source_snapshots/`).
- Dispatch scaffolding (reusable for a successor):
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3ag/`
  (`COMMON-DISPATCH.md`, `LIVE_PATCHES.md`).

## NEXT (in order)
1. Gate + commit soka, then iskcon (one commit each, hooks on, never --no-verify).
2. Dispatch author 5: `falun-gong-1992` (DM, LAST). Gate + commit.
3. Full suite credentials-blanked; compare against 1850 / 3 / 1.
4. Close-out commit: STATUS.md §1.7.k -> 15/15 CLOSED / corpus 469, research/PROGRESS.md 3.ag row,
   v0.2-surfaces.md batch-3.ag entry in the 3.af entry's shape; DELETE this file in that commit.

## HOW TO RESUME
- Worktree: `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a9313c18f8130810a` (base main `6b9a1ca`, corpus was 464).
- `ls data/01_raw/cards/ | wc -l` and `git log --oneline main..HEAD` tell you what landed.
  Re-dispatch only the missing ids, in the brief's order, using the scratch COMMON-DISPATCH.md.
- Per-card gate: round-trip; `validate_card_collection`; `## Tensions` + `DISTINCT FROM` greps;
  `uv run python scripts/snapshot_sources.py --verify <bare-stem>`; `uv run python scripts/bootstrap_aliases.py`;
  `uv run pytest tests/pipelines/test_ingest_e2e.py -q`; `uv run python scripts/gate_cards.py <machine:id>`;
  `git add <card>` + `git add -A data/02_intermediate/source_snapshots/ conf/base/aliases/`;
  `uvx pre-commit run --files <card>`; commit WITH hooks.
