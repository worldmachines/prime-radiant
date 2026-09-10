# AGENT_STATE — Remediation R2

**Mission**: items 1–6 of `docs/briefs/2026-09-10/REMEDIATION-R2.md` (judgement edits over cards,
post-R1). Opus supervisor, Sonnet sub-subagents for card edits, commit per item, no push/merge.

Branch: `worktree-agent-a45f31ecf190698c1`, based on main `2ca75c0`.

## DONE
- (nothing committed yet)

## IN PROGRESS
- Discovery complete. Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/r2/`
  - `dump_mbc.py` → 24 `marginal_benefit_of_complexity` entries / 7 cards (item 1)
  - `par2.json` → 119 `parasitic_extraction` couplings, prose lives in `observable_signal`
    + YAML comments (CrossEraCoupling has NO `description` field) (item 2)
  - `direction.json` → backfill dry run: 19 indeterminate (15 dangling target, 4 equal-start) (item 3)
  - `dangling.py` → corpus-wide 161 dangling edges / 132 targets (OUT OF SCOPE, report only)

## NEXT
1. item 6 (medellin comment) — trivial, commit first
2. item 1 — mbc zero-centred, 24 entries / 7 cards + DATA_DICTIONARY entry
3. item 2 — parasitic_extraction prose vs relation_direction
4. item 3 — 19 indeterminate directions + dangling re-point/decline
5. item 4 — citations (GRO ×7, Bazalgette ×1, Aquaculture ×3, 4 unpinnable notes)
6. item 5 — hawala signal_arbitrage edge + 7 structural_homology twins

## HOW TO RESUME
- Read the brief + this file. `git log --oneline 2ca75c0..HEAD` shows which items landed.
- Gate: `uv run python scripts/gate_cards.py --all` (must exit 0);
  `uv run python scripts/bootstrap_aliases.py` (no drift).
- Final: `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest -q`
  baseline 1850 passed / 3 skipped / 1 xfailed.
