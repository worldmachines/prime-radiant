# CI and pre-commit

Workstream WS-P2 (`docs/briefs/2026-09-08/WS-P2-ci-precommit.md`), landed 2026-09-09. Two layers,
both offline (no DuckDB, no network, no Kedro):

1. **`.pre-commit-config.yaml`** — fast, local, runs on `git commit`. Catches a structurally broken
   card before it ever reaches a branch.
2. **`.github/workflows/ci.yml`** — full suite + whole-corpus gate, runs on every push/PR to `main`.
   Catches anything the local hook didn't see (a card edited without the hook installed, a
   cross-card rule that only shows up corpus-wide, a dependency drift).

## What runs where

| Check | Pre-commit (staged files only) | CI (whole corpus) |
|---|---|---|
| YAML syntax (`conf/**`, cards) | yes — `precommit_check_cards.py --yaml-syntax` | yes — same script, all files |
| Card gate (10 per-card checks + `validate_card_collection`) | yes, on staged cards — `precommit_check_cards.py <files>` | yes, on all 420 — `gate_cards.py --all` |
| Alias bootstrap drift | yes, on any alias-relevant change — `precommit_check_cards.py --check-aliases` | yes — same |
| `tests/test_schema_invariants.py` | yes, only when schema/validators/that test file/a card changes | yes, plus `tests/test_gate_cards.py` |
| Full `uv run pytest` | no (too slow for a commit hook) | yes — `test` job |
| Property-graph constraint suite (WS-G) | no | not yet — `graph` job is commented out until the `graph` Kedro pipeline exists |

## The gate: `scripts/gate_cards.py`

The single source of truth for "is this card structurally sound," used by both layers via
`run_gate()`. Ten per-card checks (Pydantic round-trip, §8.1 arrow-of-time, empty-window scan,
§12.1.6 cross/intra-era target rules, cross-era `kind`/`path_type`, §B.3 density, motor/regime era
rules, Tensions heading grammar, `DISTINCT FROM` banner, dangling-target/soft checks) plus
`validate_card_collection` over the whole corpus. Full check list and rationale: the module
docstring at the top of `scripts/gate_cards.py`.

**Family-(2) exemption.** The empty-window scan (check 3) does not apply to the inheritance /
succession / descent / template family (`INHERITANCE_FAMILY_KINDS` / `is_inheritance_family()` in
`gate_cards.py`, mirroring the comment block above `class Coupling` in `src/prime_radiant/schema.py`
around lines 1013–1160 — **not edited by this workstream**). For those kinds the coupling window
marks the moment of inheriting and may legitimately postdate either endpoint's `t_active_end`.
Before the exemption, a corpus-wide run reported **523 hard failures** (126 of them EMPTY WINDOW,
once intra-era windows were fixed to actually be scanned — the 3.v-era gate silently skipped them).
After the exemption: **397 hard failures**, 0 EMPTY WINDOW. WS-P3 will replace this allowlist with a
per-kind Allen-interval table; until then this file is the only place family-(2) membership is
executable, and it is intentionally *not* schema.py (schema.py is WS-P1's only, and only for
`SourceCitation`).

**Baseline / ratchet — `scripts/gate_cards_baseline.json`.** The 397 post-exemption hard failures
are pre-existing legacy defects (mostly missing `DISTINCT FROM` banners on cards from before that
requirement, plus era-boundary intra-era couplings and one malformed Tensions block) — real, but not
this workstream's to fix, and not something a corpus-wide gate can flag as new. Every exact failure
message in the baseline is **waived** (reported, not fatal) so `--all` exits 0 today; anything NOT in
the baseline is a hard failure and reds out CI or blocks the commit. With the baseline applied:
**0 hard failures**. The file may only ever shrink — regenerate it with `--write-baseline` after
actually fixing cards, never to hide a new defect; `--no-baseline` shows the raw, unwaived picture.
A failure that stops reproducing shows up in the report as `stale_baseline` (a nudge to re-snapshot,
not an error).

```sh
uv run python scripts/gate_cards.py <card-id> [<card-id> ...]   # gate named cards
uv run python scripts/gate_cards.py --all                        # gate every card, human-readable
uv run python scripts/gate_cards.py --all --json                 # machine-readable report
uv run python scripts/gate_cards.py --all --quiet-soft            # suppress the per-card SOFT listing
uv run python scripts/gate_cards.py --all --no-baseline           # raw picture, baseline ignored
uv run python scripts/gate_cards.py --all --write-baseline        # re-snapshot (only after real fixes)
```

Card ids may be bare stems, `machine:`/`place:`-prefixed ids, or paths — all three resolve to the
same card. In zsh, pass each id as a separate argument (unquoted `$VAR` does not word-split).

YAML is parsed with the libyaml `CSafeLoader` when available: ~1.7–1.8 s over 420 cards, against
~14 s for the pure-Python loader. That difference is most of what makes a corpus-wide hook or CI
step viable at all.

## The hook: `scripts/precommit_check_cards.py`

Three modes, dispatched by `.pre-commit-config.yaml`, all offline:

- `precommit_check_cards.py CARD.yaml [...]` — gate exactly the staged cards (round-trip + all
  per-card checks) plus `validate_card_collection` over the whole corpus (cross-card rules can't be
  checked one card at a time). Uses the same baseline as the gate: a *legacy* failure on a card you
  touched only mechanically is waived, a *new* hard failure blocks the commit.
- `precommit_check_cards.py --yaml-syntax FILE [...]` — parse-only syntax check via the C loader, no
  Pydantic. Runs over `conf/**` and the cards.
- `precommit_check_cards.py --check-aliases` — recomputes what `scripts/bootstrap_aliases.py` would
  write for `conf/base/aliases/*.yaml` and fails if the on-disk file would change.
  `canonicalize()` fails closed on an unknown author/tool, so a card commit without a bootstrap
  breaks ingest for everyone; this catches it pre-commit rather than at the next `kedro run`.

Exit codes: 0 clean, 1 findings, 2 usage.

### Install and run

```sh
uvx pre-commit install              # once per clone — wires .git/hooks/pre-commit
uvx pre-commit run --all-files      # run every hook over the whole corpus by hand
uvx pre-commit run --files data/01_raw/cards/<card>.yaml   # one card
```

Every hook is `repo: local` + `language: system` (`entry: uv run --no-sync python ...`) — pre-commit
installs no hook environments and touches no network; it just runs the project venv. `--no-sync`
skips the lockfile re-sync on every invocation. If the venv is missing or stale: `uv sync` once, then
re-run.

**Confirm the install actually succeeded.** `uvx pre-commit install` prints
`pre-commit installed at .git/hooks/pre-commit` on success — anything else means no hook is wired.

### Gotcha: if the hooks never fire

A stale `core.hooksPath` makes git run **zero** hooks, silently. This repo carried one from before
it was moved: `.git/config` pointed `core.hooksPath` at `/Users/aneeshsathe/Code/prime-radiant/.git/hooks`,
a directory that no longer exists. The symptoms are two, and the second is the dangerous one:

1. `uvx pre-commit install` refuses outright — `[ERROR] Cowardly refusing to install hooks with
   'core.hooksPath' set.`
2. Every commit in the repository (and in every worktree of it — `core.hooksPath` lives in the
   shared repo config) runs no hooks at all. Not "bypassable": inert. `--no-verify` is not needed
   because there is nothing to bypass. Session 3.w found the pre-commit layer had never executed on
   a real commit path in this clone.

```sh
git config core.hooksPath                 # any output here is the bug; empty is correct
git config --unset core.hooksPath && uvx pre-commit install
git config --show-origin --get core.hooksPath   # confirm it is gone (exit 1, no output)
```

Then prove it with a real commit: touch a card, `git commit`, and check the hook output appears.
The `uvx pre-commit run --files <paths>` form needs no installation and exercises the same four
hooks, so it is the correct workaround while the key is set — but it is a workaround, not the hook.

### Timing (measured 2026-09-09, Apple silicon, 420-card corpus)

| Hook | Cost |
|---|---|
| YAML syntax | ~1.9 s (all cards + conf) |
| Card gate | ~2.0 s (one staged card, round-trip + checks + `validate_card_collection`) |
| Alias drift | ~2.0–2.2 s |
| Schema invariants (`pytest tests/test_schema_invariants.py`) | included in the above; fast |
| **Whole hook set, one-card commit, end to end** | **~4.6 s** (`time uvx pre-commit run --files <card>`), well under the 15 s budget |

If any hook creeps past ~10 s as the corpus grows, move it to CI instead of keeping it here — a slow
hook gets bypassed with `--no-verify`, which is worse than no hook.

### Demonstrated: an uncommittable defect

```sh
# copy a card, break its YAML syntax, try the hook
$ uv run --no-sync python scripts/precommit_check_cards.py path/to/broken-card.yaml
precommit: FAIL — fix the card(s) above. ...
  HARD (1) — commit blocked:
    X broken-card: round-trip FAIL ParserError: while parsing a flow sequence
$ echo $?
1
```
Any hard, non-baseline failure — broken YAML, a missing required field, a Tensions block that
doesn't match the grammar, a cross-era coupling with matching `parent_machine`, etc. — exits 1 and
blocks the commit the same way.

## CI: `.github/workflows/ci.yml`

Triggers: push and pull_request to `main`, plus manual `workflow_dispatch`. A newer push to the same
ref cancels the in-flight run (`concurrency` + `cancel-in-progress`). All provider credentials
(`CF_AI_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `ANTHROPIC_API_KEY`,
`OPENAI_API_KEY`) are pinned to `""` in the workflow `env:` so a stray secret can never turn a unit
test into a billed provider call — tests that need one skip themselves via their own `skipif`
markers, and `tests/conftest.py` additionally patches `cf_workers._post` to refuse. `-rs` on the
pytest invocation prints every skip with its reason, so a credential-gated skip is visible in the
log instead of silently absent.

**`test` job** — `astral-sh/setup-uv@v6` (Python 3.13, uv cache keyed on `uv.lock`), `uv sync
--frozen`, then `uv run pytest -q -rs -p no:cacheprovider` (the full suite).

**`corpus` job** — same setup, then in order: YAML syntax over `conf/` + cards; `gate_cards.py --all
--json` (report saved, then re-run human-readable with `--quiet-soft` for the exit code — the JSON
report is uploaded as a build artifact, `gate_report.json`, 14-day retention); alias-bootstrap drift;
`tests/test_schema_invariants.py` + `tests/test_gate_cards.py`. Red on any hard failure not already
in `scripts/gate_cards_baseline.json`.

**`graph` job** — reserved for WS-G (LadybugDB pilot). Left fully commented out at the bottom of the
workflow file with a note on what it should do once the `graph` Kedro pipeline exists (build the
property graph, run the Cypher constraint suite, diff its findings against `gate_report.json` — they
must agree on every known defect). WS-G owns uncommenting it; nobody else edits that block.

### Validating the workflow without `act`

`act` was not available in this environment. Validated by hand instead: `.github/workflows/ci.yml`
parses as well-formed YAML (`python -c "import yaml; yaml.safe_load(open(...))"`), and every shell
step's command was run directly and timed:

| Step | Result |
|---|---|
| `uv sync --frozen` | succeeds from `uv.lock` as committed |
| Full `uv run pytest` (no credentials) | see baseline in `AGENT_STATE.md` / final report |
| `gate_cards.py --all --json` | exit 0, ~1.8 s |
| `gate_cards.py --all --quiet-soft` | exit 0 |
| `precommit_check_cards.py --check-aliases` | exit 0, ~2.0 s ("2174 canonical author slugs, no drift"; "4567 tools"; "25 commodities") |
| `pytest tests/test_schema_invariants.py tests/test_gate_cards.py -q` | passes |

## Adding a check

- A new **per-card structural rule**: add a check function in `scripts/gate_cards.py`'s `run_gate()`
  and a fixture pair (passing + failing) in `tests/test_gate_cards.py`. It is picked up by both the
  hook and CI automatically — they both call `run_gate()`.
- A new **offline, fast, corpus-independent** rule (e.g. another syntax-only pass): add a mode to
  `scripts/precommit_check_cards.py` and a stanza to `.pre-commit-config.yaml`. Keep it under the
  ~10 s creep threshold above, or put it in CI instead.
- A new **whole-suite or slow** check: add a step to the `corpus` (or a new) job in
  `.github/workflows/ci.yml`, not to pre-commit.
- A genuinely **pre-existing, out-of-scope defect** surfaced by tightening a check: do not add it to
  the codebase's exemptions casually. Confirm with the user, then `--write-baseline` to waive it
  explicitly, with the reason recorded in `scripts/gate_cards_baseline.json`'s `_comment`.

## How to bypass (you don't)

There is no supported bypass. `--no-verify` skips the local hook but not CI, which will still go red
on `main`; a baseline waiver is not a bypass mechanism, it only papers over failures that are already
known, tracked, and out of scope for the current change. If a hook or CI step is wrong — flags a
false positive, or is unreasonably slow — fix the check or open the discussion in
`docs/PLAN_PROVENANCE_AND_GRAPH.md`'s open items; don't route around it silently.
