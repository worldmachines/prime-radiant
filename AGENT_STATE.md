# AGENT_STATE — session 3.ak (§1.7.m sub-batch 1 of 3)

## 1. Mission
Tier-1 supervisor for Prime Radiant card-authoring session **3.ak**: author the five MM
state-intelligence machines of `docs/briefs/2026-09-10/AUTHOR-cards-3ak.md` (§1.7.m, 5/14),
corpus 484 -> 489, on branch `worktree-agent-aa2f73bfa66f900f9` cut from main at `52df551`.
No push, no merge, no touching main.

## 2. DONE
- (nothing yet — orientation complete: brief 3.ak, 3.x/3.aj "How to run it", meta-supervisor
  prompt incl. Live patches, card-authoring-guide, HANDOFF_2026-09-10 tail, COMMON.md §3)
- `uv sync` clean in this worktree.
- Sibling era/window spot-check run against disk: the brief's pre-flighted list is accurate.

## 3. IN PROGRESS
- **Wave 1 dispatched** (2 concurrent Sonnet authors via the Agent tool, `model: sonnet`, no
  worktree isolation, writing into this worktree):
  - `machine:five-eyes-anglo-intelligence-1946` -> `data/01_raw/cards/five-eyes-anglo-intelligence-1946.yaml`
  - `machine:kgb-fsb-svr-russian-intelligence-class` -> `data/01_raw/cards/kgb-fsb-svr-russian-intelligence-class.yaml`
  Authors do NOT commit; the supervisor gates and commits each card as it lands.
  On resume after a kill: a card file present but uncommitted must be gated and committed; a card
  file absent must be re-dispatched FRESH (never trust a dead author's partial draft). Orphan
  content-addressed snapshots under `data/02_intermediate/source_snapshots/` are safe to keep —
  re-pinning reuses them.

## 4. NEXT (in order)
1. Gate + commit each wave-1 card separately, hooks ON, subject date = the card's
   `t_active_start` (1946 for five-eyes, 1917 for the KGB class).
2. Stage snapshots and aliases WITH the card (pre-commit stash hazard):
   `scripts/bootstrap_aliases.py` first, then add
   `data/02_intermediate/source_snapshots/` + `conf/base/aliases/` in the same commit.
3. Wave 2: `machine:mossad-aman-shin-bet-israeli-intelligence-class` +
   `machine:isi-pakistani-intelligence-1948`.
4. Wave 3: `machine:raw-india-research-analysis-1968` (LAST; reuses ISI's pinned sources).
5. Close-out commit: `phase-1-TODO-cards/STATUS.md` §1.7.m row -> 5/14;
   `research/PROGRESS.md` 3.ak row (corpus 489);
   `phase-1-TODO-cards/outputs/v0.2-surfaces.md` batch-3.ak section; delete this file.
6. Full suite credentials-blanked before close-out; worktree baseline ~1867 passed / 3 skipped /
   1 xfailed (`tests/jepa/test_baseline.py::test_run_baseline_on_real_db` skips without a DuckDB).

## 5. HOW TO RESUME
- `cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-aa2f73bfa66f900f9`
- `git log --oneline` -> which cards are committed; `ls data/01_raw/cards/ | wc -l` -> corpus count
  (484 at session start; 489 at close).
- `git status` -> any uncommitted card. If a `--no-verify` WIP commit exists, `git reset --soft`
  it and re-commit through the hooks.
- Re-read `docs/briefs/2026-09-10/AUTHOR-cards-3ak.md`, then re-dispatch only the cards missing
  from disk. Trust this file and `git log`, never a memory of the dead transcript.
- Gate per card: Pydantic round-trip; `uv run python scripts/gate_cards.py <stem>`;
  `uv run python scripts/snapshot_sources.py --verify <bare-stem>`;
  `uv run python scripts/bootstrap_aliases.py`;
  `uv run pytest tests/pipelines/test_ingest_e2e.py tests/kg/test_slugify_properties.py -q`;
  `uvx pre-commit run --files <changed files>`.
