# AGENT_STATE — session 3.ag (Tier-1 authoring supervisor)

## Mission
Author the last five §1.7.k cards per `docs/briefs/2026-09-10/AUTHOR-cards-3ag.md`, closing the
cluster at 15/15 and the corpus at 469; commit one card at a time WITH hooks; close out
STATUS/PROGRESS/v0.2-surfaces; no push, no merge.

## DONE
- `b8eb586` / `fbdb017` chore(3.ag): AGENT_STATE checkpoints
- `45064a5` vatican-holy-year-jubilee-administration-class (MM class, 1300-live, 1159 lines,
  14 works / 12 pinned, 15/15 spans, gate PASS 0 hard 0 soft)
- `c6fba90` cao-dai-vietnamese-syncretism-1926 (MM instance, 1926-live, 950 lines, 12/9 pinned,
  24/24 spans, gate PASS 0 hard 1 justified soft)
- `ab05e4c` soka-gakkai-japan-1930 (DM instance, 1930-live, 1012 lines, 17/14 pinned, 16/16 spans,
  gate PASS 0 hard 1 soft — dangling falun-gong target, resolves when card 5 lands)
- `bdfca32` iskcon-hare-krishna-1966 (DM instance, 1966-live, 945 lines, 12/9 pinned, 14/14 spans,
  gate PASS 0 hard 0 soft)
- Corpus now 468. Pre-session full-suite baseline on this worktree at 464: **1850 passed /
  3 skipped / 1 xfailed**; gate_cards.py --all PASS, ratchet 397 waived / 0 hard.

## IN PROGRESS
- Sonnet author 5 dispatched (LAST card): `falun-gong-1992` (DM instance, 1992-live). Its file and
  any new `data/02_intermediate/source_snapshots/` entries are the only uncommitted paths.

## NEXT (in order)
1. Gate + commit `falun-gong-1992` (hooks on; `git add` the card then
   `git add -A data/02_intermediate/source_snapshots/ conf/base/aliases/`). Corpus -> 469.
   Re-run `gate_cards.py machine:soka-gakkai-japan-1930` afterwards: its dangling-target SOFT
   should clear once falun-gong is on disk.
2. Full suite credentials-blanked; compare against 1850 / 3 / 1.
3. Close-out commit: STATUS.md §1.7.k -> 15/15 CLOSED / corpus 469, research/PROGRESS.md 3.ag row,
   v0.2-surfaces.md batch-3.ag entry in the 3.af entry's shape; DELETE this file in that commit.

## HOW TO RESUME
- Worktree: `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a9313c18f8130810a` (base main `6b9a1ca`, corpus was 464).
- `ls data/01_raw/cards/ | wc -l` and `git log --oneline main..HEAD` tell you what landed.
  Re-dispatch only missing ids using the scratch `COMMON-DISPATCH.md` + `LIVE_PATCHES.md` in
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3ag/`.
- Per-card gate: round-trip; `validate_card_collection`; `## Tensions` + `DISTINCT FROM` greps;
  `uv run python scripts/snapshot_sources.py --verify <bare-stem>`; `uv run python scripts/bootstrap_aliases.py`;
  `uv run pytest tests/pipelines/test_ingest_e2e.py -q`; `uv run python scripts/gate_cards.py <machine:id>`;
  `uvx pre-commit run --files <card>`; commit WITH hooks, never --no-verify.
