# AGENT_STATE — session 3.al (§1.7.m sub-batch 2 of 3)

**Mission**: Tier-1 supervisor authoring 4 DM cards for §1.7.m (state security + population-scale
surveillance) in worktree `agent-afc9e4e70c5f74a4b`, branch `worktree-agent-afc9e4e70c5f74a4b`.
Corpus 489 → 493. Brief: `docs/briefs/2026-09-10/AUTHOR-cards-3al.md`.

## DONE
- Fast-forwarded the branch from `c1d9045` to main tip `2ffc41c` (the worktree was cut 11 commits
  behind main and was missing all five 3.ak cards, which 3.al's banners name). Pure `--ff-only`;
  main untouched.
- `uv sync` clean.
- Read: 3.al brief, 3.x §"How to run it", 3.ak brief, meta-supervisor-prompt MODE=AUTHOR +
  Live patches (lines 423–509), HANDOFF_2026-09-10 STOPPED HERE / PAUSED / 3.ai / 3.aj,
  COMMON.md §3, v0.2-surfaces 3.ak block.
- Built the carried-forward claimed-cross-era-target list from the five 3.ak cards (differentiation
  step, 3.ak POSITIVE surface). Scratch: `.../scratchpad/3al/`.
- `eeb540b` — AGENT_STATE committed.

## IN PROGRESS
- **Wave 1 dispatched** (two Sonnet authors, Agent tool, no worktree isolation, both writing into
  this worktree): `mss-china-state-security-1983` and `us-nsa-section-702-surveillance-2008`.
  Uncommitted paths to expect: `data/01_raw/cards/mss-china-state-security-1983.yaml`,
  `data/01_raw/cards/us-nsa-section-702-surveillance-2008.yaml`,
  `data/02_intermediate/source_snapshots/*`.
- **Do not commit while authors are mid-flight** — pre-commit stashes unstaged changes and can
  clobber an author's in-flight file. Commit between waves.

## NEXT (in order)
1. Wave 1 returns → supervisor review (coupling polarity by hand; coupling count vs the 5–6 its
   3.ak siblings carry; differentiation against the claimed-target list), gate, commit per card.
2. Wave 2: `indian-aadhaar-biometric-id-2009` + `chinese-social-credit-system-2014` (social credit
   LAST). Hand the wave-1 authors' shared-pin lists to the wave-2 authors (mirror-pin pattern).
   NOTE for the Aadhaar author: `indian-aanganwadi-childcare-1975` is **DM**, so the "welfare
   machine gated by Aadhaar" edge the brief names is INTRA-era — `substrate_provision` is a
   CrossEraCouplingKind and is not available there; use an open-vocabulary `Coupling.kind`.
3. Full suite credentials-blanked (worktree baseline 1867 passed / 3 skipped / 1 xfailed).
4. Close-out commit: STATUS.md §1.7.m → 9/14, research/PROGRESS.md 3.al row (corpus 493),
   v0.2-surfaces additions, delete this file.

## HOW TO RESUME
- `cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-afc9e4e70c5f74a4b`
- `git log --oneline main..HEAD` — one commit per card lands there; re-dispatch only what is missing.
- Per-card gate: round-trip → `uv run python scripts/gate_cards.py <stem>` →
  `uv run python scripts/snapshot_sources.py --verify <BARE stem>` →
  `uv run python scripts/bootstrap_aliases.py` →
  `uv run pytest tests/pipelines/test_ingest_e2e.py tests/kg/test_slugify_properties.py -q` →
  `uvx pre-commit run --files <changed>`. Commit WITH hooks; subject date = the card's
  `t_active_start`; `git add -A data/02_intermediate/source_snapshots/ conf/base/aliases/` with it.
- NO push, NO merge, NO touching main. Never edit `pyproject.toml`, `uv.lock`, a script, a test,
  or any existing card.
