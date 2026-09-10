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
- `3c03f4d` chore(3.aa): agent state — successor supervisor
- **`c14411b` card 1/5 `vietnamese-viet-minh-1941`** [MM instance, 1941-1951 DEAD, 1057 lines].
  4/4 sources pinned, 17/17 spans, 3 intra + 0 cross (all 10 eligible declined by name),
  6 banners, collapse_mode UNSET. gate PASS 0 hard / 1 justified soft.
- **`dc32876` card 2/5 `african-national-congress-anc-1912`** [MM instance, 1912-live, 1448 lines].
  10/10 sources pinned, 26/26 spans, 3 intra + 2 cross, 6 banners, 4 commodity STUBs.
  gate PASS 0 hard / 0 soft. Author corrected the brief (ANC lost its majority in 2024, GNU).
- Orientation re-done in full (brief 3.aa, briefs 3.x + 3.z, CLAUDE.md, HANDOFF_2026-09-10,
  COMMON.md §3/§6, meta-supervisor-prompt incl. Live patches, PROVENANCE, surfaces 3.x/3.y/3.z).
- Verified the predecessor's `live-patches.md` matches `meta-supervisor-prompt.md` VERBATIM.
- Pre-flight re-verified: corpus 437, none of the 5 ids on disk, `gate_cards.py --targets` green.

## 3. IN PROGRESS
- Cards 3+4 DISPATCHED (Sonnet, concurrent): `algerian-fln-1954` [MM, 1954-live],
  `cuban-26-of-july-movement-1953` [**DM**, 1953-~1965, dead]. Nothing committed yet for either.
  If this agent dies now, check `data/01_raw/cards/` for partial YAML of those two ids — gate
  whatever is there and either finish it with a fresh author told to preserve every good byte,
  or re-dispatch.
- **KNOWN RACE**: `data/02_intermediate/source_snapshots/index.jsonl` is appended by the running
  Sonnet authors and races the `cards-gate` pre-commit hook ("files were modified by this hook").
  It is deliberately NOT in the anc commit. Fix: retry the commit (it lands within 1-2 attempts),
  and stage index.jsonl in a commit made while NO author is running (the close-out commit).
  **Never use `-n` / `--no-verify`.**
- Baseline suite line to meet at close-out: **1850 passed / 3 skipped / 1 xfailed** (never lower).

## 4. NEXT (in order)
1. Gate + commit algerian-fln-1954 and cuban-26-of-july-movement-1953 as each returns.
2. Dispatch naacp-civil-rights-1909 (banner vs underground-railroad-1830 and vs ANC).
   Gate + commit.
3. Commit `data/02_intermediate/source_snapshots/index.jsonl` + any stray snapshot blobs.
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
