# AGENT_STATE — session 3.af (Tier-1 authoring supervisor)

## Mission
Author the five §1.7.k sub-batch-2 cards (tibetan-monastic-geluk-1409, sikh-khalsa-panth-1699,
lds-mormon-salt-lake-1830, jehovahs-witnesses-watch-tower-1879, bahai-administrative-order-1844)
in this worktree, gate + commit one card at a time, close out STATUS/PROGRESS/surfaces.

## DONE
- `d1b07b6` data(cards): 3.af §1.7.k — tibetan-monastic-geluk-1409 (MM instance, 1409–live), 1112
  lines, 17/19 works pinned, 18/18 spans verify, 3 intra-era couplings, cross-era justified-EMPTY.
- `e6ebaca` data(cards): 3.af §1.7.k — sikh-khalsa-panth-1699 (MM instance, 1699–live), 872 lines,
  23 titles pinned / 2 print monographs unpinned, 12/12 spans verify, 3 intra + 1 cross-era
  (`structural_homology` → mutual-aid-network-scale-class).
- Corpus is at 461 cards on this branch.

## IN PROGRESS
- Two Sonnet authors running concurrently (dispatched, not yet returned):
  `lds-mormon-salt-lake-1830` and `jehovahs-witnesses-watch-tower-1879`. Their card files land at
  `data/01_raw/cards/<id>.yaml`; snapshots accumulate under
  `data/02_intermediate/source_snapshots/` (untracked until I commit).

## NEXT
1. When both return: gate each (round-trip; validate_card_collection; `## Tensions` + `DISTINCT
   FROM` greps; `uv run python scripts/snapshot_sources.py --verify <stem>`;
   `uv run python scripts/bootstrap_aliases.py`; `uv run pytest tests/pipelines/test_ingest_e2e.py -q`;
   `uv run python scripts/gate_cards.py <ids>`), then commit each card separately WITH hooks.
   Before each commit: `git add -A data/02_intermediate/source_snapshots/ conf/base/aliases/`.
2. Dispatch the last card, `bahai-administrative-order-1844`; gate + commit.
3. Full suite credentials-blanked:
   `export CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY=""; uv run pytest -q`
   Baseline 1850 passed / 3 skipped / 1 xfailed.
4. Close-out commit: `phase-1-TODO-cards/STATUS.md` (§1.7.k -> 10/15, corpus 464),
   `research/PROGRESS.md` 3.af row, `phase-1-TODO-cards/outputs/v0.2-surfaces.md` batch-3.af entry
   in the 3.ae entry's shape. DELETE this file in that commit.
5. No push, no merge — the orchestrator merges.

## Surfaces accumulated so far (for the close-out v0.2 entry)
- destructive-interference coupling-kind gap, SIXTH consecutive session: tibetan lost 3 edges
  (1959 uprising + Cultural Revolution; ongoing PRC enrolment caps; 1995 Panchen Lama recognition
  capture — no PRC-state card on disk, so no endpoint either way); sikh lost 2 (Mughal executions
  of Guru Arjan 1606 / Guru Tegh Bahadur 1675 + 18th-c. campaigns vs
  `machine:mughal-revenue-jagir-system-1556`; Operation Blue Star + 1984 vs
  `machine:indian-national-congress-inc-1885` — **both endpoints on disk, a real loss**).
- `Commodity` enum gap, TENTH consecutive session: tibetan ×2 (geshe-degree credential output;
  diaspora cash-donation input), sikh ×4.
- `Substrate.institutional` gap: 1 per card so far.
- NEW stub kind seen: `[STUB-dynamics-enum-gap]` ×1 on tibetan (hybrid dynamics; the author says it
  matches an identical workaround on a sibling — verify before logging).
- Line budget: tibetan 1112 (inside the 1,100–1,450 realistic figure), sikh 872 (below it, not
  padded — all content sourced). Eighth consecutive session the nominal 650–900 misfits.
- `structural_homology` again the only cross-era kind reached for (sikh → mutual-aid-network-scale-class),
  continuing 3.ae's homology-sink observation; tibetan authored a justified-EMPTY cross-era list.

## HOW TO RESUME
- Worktree: /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a2f732f0efbaac858
- Brief: `docs/briefs/2026-09-10/AUTHOR-cards-3af.md`
- Shared dispatch block for Sonnet authors:
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3af/AUTHOR-COMMON.md`
  (plus `live-patches.md` beside it — extracted verbatim from `meta-supervisor-prompt.md` lines
  423–507).
- `ls data/01_raw/cards/ | wc -l` — 459 at base, 464 when the session is complete.
- `git log --oneline main..HEAD` shows which cards are committed.
- NEVER recover a pre-commit rollback with `--no-verify`; stage the snapshot store and aliases and
  retry instead.
