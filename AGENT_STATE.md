# AGENT_STATE — session 3.aa (§1.7.j sub-batch 2 of 5, 5 cards)

## 1. Mission
Tier-1 authoring supervisor for session 3.aa: author 5 §1.7.j cards (anc-1912, viet-minh-1941,
algerian-fln-1954, cuban-26-of-july-1953, naacp-1909) via Sonnet sub-subagents, gate each, commit
per card WITH hooks, close out STATUS/PROGRESS/surfaces. No push, no merge.
Brief: `docs/briefs/2026-09-10/AUTHOR-cards-3aa.md`. Worktree base main `587b090` (corpus 437).

**SUCCESSOR NOTE**: the first 3.aa supervisor died at a session-limit 429 immediately after
orientation, before any card was written. This is supervisor #2 in the SAME worktree. Nothing was
lost — the predecessor's only artifacts were the two scratch files below, which are correct and in
use.

## 2. DONE
- `90e1926` chore(3.aa): agent state file — session start, corpus 437 (predecessor)
- Orientation re-done in full (brief 3.aa, briefs 3.x + 3.z, CLAUDE.md, HANDOFF_2026-09-10,
  COMMON.md §3/§6, meta-supervisor-prompt incl. Live patches, PROVENANCE, surfaces 3.x/3.y/3.z).
- Verified the predecessor's `live-patches.md` matches `meta-supervisor-prompt.md` VERBATIM.
- Pre-flight re-verified: corpus 437, none of the 5 ids on disk, `gate_cards.py --targets` green.

## 3. IN PROGRESS
- Cards 1+2 DISPATCHED (Sonnet, concurrent): `african-national-congress-anc-1912`,
  `vietnamese-viet-minh-1941`. Nothing committed yet for either. If this agent dies now, check
  `data/01_raw/cards/` for partial YAML of those two ids — gate whatever is there and either
  finish it with a fresh author told to preserve every good byte, or re-dispatch.
- Baseline suite line to meet at close-out: **1850 passed / 3 skipped / 1 xfailed** (never lower).

## 4. NEXT (in order)
1. Gate + commit anc-1912 and viet-minh-1941 as each returns.
2. Dispatch algerian-fln-1954 + cuban-26-of-july-movement-1953 (concurrent). Gate + commit each.
3. Dispatch naacp-civil-rights-1909. Gate + commit.
4. Full suite credentials-blanked:
   `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest -q`
   (timeout >= 400 s).
5. Close-out commit: STATUS.md §1.7.j -> 10/22, research/PROGRESS.md 3.aa row,
   phase-1-TODO-cards/outputs/v0.2-surfaces.md batch-3.aa section; delete this file.

## 5. HOW TO RESUME
- `git log --oneline main..HEAD` shows which cards are committed.
- Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3aa/`
  (`live-patches.md` = the verbatim Live patches block; `dispatch-common.md` = the shared dispatch
  text every Sonnet author is told to read as STEP 0 — reuse it as-is).
- Per-card gate: round-trip -> `validate_card_collection` -> Tensions/DISTINCT FROM grep ->
  `snapshot_sources.py --verify <id>` -> `bootstrap_aliases.py` -> `pytest tests/pipelines/test_ingest_e2e.py -q`
  -> `gate_cards.py <id>` -> `uvx pre-commit run --files <paths>` -> commit WITH hooks (never `-n`).
- Commit scope per card: `data/01_raw/cards/<id>.yaml`, `conf/base/aliases/`,
  `data/02_intermediate/source_snapshots/`, `AGENT_STATE.md`.
