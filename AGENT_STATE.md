# AGENT_STATE — session 3.ag (Tier-1 authoring supervisor)

## Mission
Author the last five §1.7.k cards per `docs/briefs/2026-09-10/AUTHOR-cards-3ag.md`, closing the
cluster at 15/15 and the corpus at 469; commit one card at a time WITH hooks; close out
STATUS/PROGRESS/v0.2-surfaces; no push, no merge.

## DONE
- (nothing committed yet beyond this file)

## IN PROGRESS
- Orientation complete. Dispatch scaffolding written to scratch:
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3ag/`
  (`COMMON-DISPATCH.md`, `LIVE_PATCHES.md`).
- Uncommitted paths: `AGENT_STATE.md` only.

## NEXT (in order)
1. Dispatch Sonnet authors 1+2 concurrently: `vatican-holy-year-jubilee-administration-class` (MM
   class), `cao-dai-vietnamese-syncretism-1926` (MM instance). Gate + commit each.
2. Dispatch authors 3+4: `soka-gakkai-japan-1930`, `iskcon-hare-krishna-1966` (both DM). Gate + commit.
3. Dispatch author 5: `falun-gong-1992` (DM, LAST). Gate + commit.
4. Full suite credentials-blanked (baseline 1850 passed / 3 skipped / 1 xfailed).
5. Close-out commit: STATUS.md §1.7.k -> 15/15 CLOSED / corpus 469, research/PROGRESS.md 3.ag row,
   v0.2-surfaces.md batch-3.ag entry; DELETE this file in that commit.

## HOW TO RESUME
- Worktree: `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a9313c18f8130810a` (base main `6b9a1ca`, corpus 464).
- Read `docs/briefs/2026-09-10/AUTHOR-cards-3ag.md`, then the scratch `COMMON-DISPATCH.md` above.
- `ls data/01_raw/cards/ | wc -l` tells you how many of the five landed; `git log --oneline main..HEAD`
  names them. Re-dispatch only the missing ids, in the brief's order.
- Per-card gate: round-trip; `validate_card_collection`; `## Tensions` + `DISTINCT FROM` greps;
  `uv run python scripts/snapshot_sources.py --verify <stem>`; `uv run python scripts/bootstrap_aliases.py`;
  `uv run pytest tests/pipelines/test_ingest_e2e.py -q`; `uv run python scripts/gate_cards.py <id>`;
  `uvx pre-commit run --files <card>`. Commit WITH hooks; never `--no-verify`.
