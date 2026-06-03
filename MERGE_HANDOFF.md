# Merge handoff — in-flight worktree branches → main

**Written**: 2026-06-02. **For**: the agent (or human) who merges the parallel worktree
work back into `main` once the worktrees finish. **Read this before merging anything.**

This is a transient operational doc. Delete it once all branches below are merged and the
worktrees are cleaned up.

---

## TL;DR

Parallel work runs in supacode worktrees. None should be merged until its completion signal fires
and its validation gate passes. The DuckDB is git-tracked and **can conflict on merges that touch
it** — resolve by *regenerating from the YAML cards*, never by hand-merging the binary.

**Progress:**
- ✅ **`feat/jepa` MERGED** 2026-06-02 (merge commit `e15ad32`). Stopped at the Tier-0 gate by
  decision: Tier 1 not built. Finding — the intended target `graph_emb_causal` is already
  kNN-recoverable at 0.047 cosine (<< 0.3 "worth building" threshold); only `semantic` (0.43) and
  `triple` (0.41) carry real residual. If JEPA is revisited after more cards land, re-target
  semantic/triple and re-run Tier 0 first. Full suite green (213 passed). **Do not re-merge.**
- ⏳ **`create-cards` (+ `feat/cards-*` sub-sessions)** — card authoring still in flight. This is
  the only remaining merge. See section B.

---

## Branch / worktree inventory (snapshot at handoff)

| Branch | Worktree path | Purpose | Base | Status at handoff |
|---|---|---|---|---|
| `main` (local) | `/Users/aneeshsathe/Code/prime-radiant` | integration target | — | at `0093439`; **1 ahead of `origin/main`** (unpushed JEPA-doc commit) |
| `create-cards` | `.supacode/repos/prime-radiant/create-cards` | Phase 1 card meta-supervisor (authors toward 500 cards; runs §8.1 remediation first) | `origin/main` (`4996757`) + meta-supervisor prompt (`9d30b27`) | ahead 1 / behind 1 vs main; card sessions add commits on top |
| `feat/cards-fix-01` | `.supacode/repos/prime-radiant/pr-cards-fix-01` | one Phase-0 remediation session (fixes §8.1 arrow-of-time violations) | `create-cards` | same tip as `create-cards`; session in progress (no commit yet at handoff) |
| `feat/jepa` | `.supacode/repos/prime-radiant/pr-jepa` | JEPA Tier 0 kNN baseline (Tier 1 deferred) | `main` (`0093439`) | ✅ **MERGED `e15ad32`**. Worktree/tab/branch can be cleaned up (section D). |

The meta-supervisor may spawn further card sessions: `feat/cards-fix-NN` (more remediation) and
`feat/cards-3n`, `feat/cards-3o`, … (new-card authoring). Its design (see
`phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`) is to **fold each sub-session branch into
`create-cards` sequentially**, so by completion `create-cards` should carry ALL card work. **Verify
that** before merging — see runbook step C1.

---

## Completion signals (sentinels to watch)

Supacode-tab agents run outside the harness; poll these files (or arm a `Monitor`):

- **JEPA**: `/tmp/pr-jepa-DONE.txt`
  - `TIER0-GATE feat/jepa | <per-channel residuals> | verdict=… | recommend=…` → Tier 0 done,
    **agent paused for your go/no-go on Tier 1** (attach to tab `DB8D876F-854B-4757-AF31-5B7C64A5CA2E`).
  - `DONE feat/jepa | tier0=… tier1_…_residual=… beats_baseline=yes|no` → Tier 1 done.
  - `BLOCKED: no CF_AI_TOKEN …` → embeddings couldn't be built; the JEPA branch has no usable
    output yet. Set `CF_AI_TOKEN` in `.env` and let it resume before merging.
  - Prompt is at `/tmp/pr-jepa-prompt.txt`; tab id at `/tmp/pr-jepa-tab-id.txt`.
- **Card sessions**: `/tmp/pr-cards-fix-NN-DONE.txt`, `/tmp/pr-cards-3X-DONE.txt`
  (`DONE feat/cards-…` or `partial — <reason>`). The meta-supervisor consumes these itself to
  merge into `create-cards`; you only act on `create-cards` once the whole run is done.

---

## The tracked-DuckDB problem (read before any merge)

`data/08_reporting/prime_radiant.duckdb` is a **30 MB git-tracked binary**. All three streams
regenerate it (card branches via `ingest_cards`; JEPA via `embeddings`). Git cannot 3-way-merge
a binary, so **every merge below will conflict on this file**.

**Resolution — never hand-merge it. Regenerate it from source after merging the YAML:**

```sh
# after resolving all *text* conflicts (the cards YAML are the source of truth):
git checkout --theirs data/08_reporting/prime_radiant.duckdb   # or --ours; the value is discarded
git add data/08_reporting/prime_radiant.duckdb
# then rebuild it fresh from the merged YAML corpus:
uv run kedro run --pipeline=ingest_cards
uv run kedro run --pipeline=embeddings        # needs CF_AI_TOKEN for semantic_emb
git add data/08_reporting/prime_radiant.duckdb && git commit --amend --no-edit   # or a fresh commit
```

**Consider untracking it permanently** (`git rm --cached` + add to `.gitignore`) — it is fully
derived from the YAML + pipelines and only causes conflicts. Flag this to the user; don't do it
unilaterally mid-merge.

---

## Merge runbook

Work on `main` in the primary tree (`/Users/aneeshsathe/Code/prime-radiant`). Do these in order.

### A. Pre-flight (always)

```sh
cd /Users/aneeshsathe/Code/prime-radiant
git worktree list                 # see what's still open
git fetch origin                  # refresh origin/main
ls /tmp/pr-*-DONE.txt 2>/dev/null # which sentinels have fired
git status                        # main must be clean
```

Note: local `main` is **1 ahead of `origin/main`** (the `docs(jepa)` commit `0093439`). That is
intentional and unpushed. Don't be surprised; push it when the user okays pushing.

### B. (optional) Card work — merge `create-cards` → main

Only when the card run is declared complete (meta-supervisor wrote its final PROGRESS row /
renamed `phase-1-TODO-cards/ → phase-1-DONE-cards/`, or the user says so).

- **C1 — confirm all card sub-sessions are folded in.** Any `feat/cards-fix-*` / `feat/cards-3*`
  branch with commits not in `create-cards` must be merged into `create-cards` first
  (the meta-supervisor normally does this):
  ```sh
  for b in $(git for-each-ref --format='%(refname:short)' refs/heads/ | grep '^feat/cards'); do
    n=$(git rev-list --count create-cards..$b); echo "$b: $n commits not in create-cards"
  done
  ```
- **C2 — validate the corpus on the branch** (cross-card validators + §8.1 remediation effect):
  ```sh
  git checkout create-cards -- data/01_raw/cards/   # stage branch cards into main's tree to test
  uv run python -c "
  import yaml, glob, warnings
  from prime_radiant.schema import Machine, MachineCardWarning
  from prime_radiant.validators import validate_card_collection, CrossCardValidationError
  cards=[]
  for p in sorted(glob.glob('data/01_raw/cards/*.yaml')):
      with warnings.catch_warnings():
          warnings.simplefilter('ignore', MachineCardWarning)
          cards.append(Machine(**yaml.safe_load(open(p))))
  try: validate_card_collection(cards); print('PASS', len(cards), 'cards')
  except CrossCardValidationError as e: print('HARD-FAIL:', e)
  "
  git checkout main -- data/01_raw/cards/   # revert the probe
  ```
  Also confirm Phase-0 remediation worked: regenerate ingest and check the §8.1 count fell toward 0
  (`uv run kedro run --pipeline=ingest_cards` then inspect `data/08_reporting/ingest_errors.json`).
- **C3 — merge**: `git merge --no-ff create-cards` (expect a DuckDB conflict → resolve per the
  DuckDB section). Then `uv run pytest` must pass.

### C. JEPA — merge `feat/jepa` → main

Only after the JEPA agent reached at least the **Tier-0 gate** and you've decided what to keep:

- If the sentinel says **`BLOCKED: no CF_AI_TOKEN`** → there's nothing mergeable yet; fix `.env`,
  let it resume, then revisit.
- If only **Tier 0** landed → the branch holds `src/prime_radiant/jepa/baseline.py`,
  `tests/jepa/`, and `data/08_reporting/jepa_tier0_baseline.json`. Mergeable as-is (it's additive,
  new files only). Read the residual report first — it's the go/no-go evidence for whether Tier 1
  was even worth building.
- If **Tier 1** also landed → also includes `src/prime_radiant/tools/jepa.py` plus edits to
  `tools/schemas.py` + `tools/dispatcher.py` (the `check_stub_consistency` tool). Confirm the
  predictor beats the Tier-0 baseline residual (the branch's own success criterion) before trusting it.
- **Validate then merge**:
  ```sh
  uv run pytest tests/jepa -q      # JEPA tests
  git merge --no-ff feat/jepa      # DuckDB may conflict → resolve per the DuckDB section
  uv run pytest                    # full suite green
  ```

JEPA touches `src/prime_radiant/jepa/`, `tests/jepa/`, and (Tier 1) `tools/{jepa,schemas,dispatcher}.py`
— **disjoint from the card work** (`data/01_raw/cards/`, `phase-1-*`). The only overlap is the
tracked DuckDB. So merge order between B and C doesn't matter for text; just regenerate the DuckDB
**once, last**, after both are in.

### D. Finish

```sh
uv run pytest                      # whole suite green on main
# regenerate the DuckDB one final time so it reflects the fully-merged corpus + embeddings:
uv run kedro run --pipeline=ingest_cards && uv run kedro run --pipeline=embeddings
git add data/08_reporting/prime_radiant.duckdb && git commit -m "chore: rebuild DuckDB on merged corpus"
git push origin main               # ONLY if the user has asked you to push
# clean up worktrees + tabs (ask before deleting unmerged work):
supacode tab close -t <tab-id>     # e.g. the JEPA tab DB8D876F-854B-4757-AF31-5B7C64A5CA2E
supacode worktree delete -w <worktree-id>   # for each finished worktree
git worktree prune
git branch -d create-cards feat/jepa feat/cards-fix-01   # -d (safe; only if merged)
rm MERGE_HANDOFF.md && git commit -am "chore: remove merge handoff (work landed)"
```

---

## Gotchas

- **Don't merge a `partial —` sentinel** without reading why it stopped. A partial card session may
  have left uncommitted or half-validated cards.
- **JEPA pauses at the Tier-0 gate by design** — that's not a failure. Attach to its tab to greenlight
  Tier 1, or merge just the baseline if the residuals say JEPA isn't worth it.
- **`origin/main` lacks the JEPA doc commit** (`0093439`, local-main only). If you ever rebase a card
  branch onto `origin/main` instead of local `main`, you'll drop the doc. Use local `main` as the base.
- **Never push without explicit user say-so** (CLAUDE.md). Default to local merges.
- **The cards YAML are the source of truth**; the DuckDB and all embeddings are derived. When in doubt
  about any conflict in `data/`, trust the YAML and regenerate.
