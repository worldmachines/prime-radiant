# WS-P2 — CI and pre-commit

Plan section: `docs/PLAN_PROVENANCE_AND_GRAPH.md` §3 "WS-P2". Phase 0. Read `COMMON.md` first.

## Mission

Make it impossible to commit a card with a known structural defect, and make `main` red on any
corpus violation — without a hook so slow that people bypass it with `--no-verify`.

## You own

- `.github/workflows/` (new), `.pre-commit-config.yaml` (new).
- `scripts/gate_cards.py` — the corpus gate (promoted from `gate_3v.py` on 2026-08-27).
- `scripts/precommit_check_cards.py` (new) — the fast hook entrypoint.
- `tests/test_gate_cards.py` (new).
- `docs/CI.md` (new).
- `.gitignore` — additive lines only, if needed.

Not yours: `pyproject.toml` (WS-G owns it). If you want `pre-commit` as a dev dependency, write the
exact `uv add --dev pre-commit` line into your report; until then invoke it as `uvx pre-commit`.

## Current state

- No `.github/`, no pre-commit config. The gate runs only when someone remembers.
- `scripts/gate_cards.py` takes bare card ids and runs 10 checks per card plus
  `validate_card_collection` over the whole corpus. Read its docstring: **KNOWN LIMITATION** — the
  empty-window scan (check 3) has no exemption for the inheritance / succession / descent / template
  family, so run corpus-wide it reports ~143 legitimate edges as hard failures. The plan assigns
  fixing this to you.
- The family definition lives in `src/prime_radiant/schema.py` in the comment block above
  `class Coupling` (around lines 1013–1160): family (1) concurrent-interaction kinds require
  co-liveness (two-sided check); family (2) inheritance kinds mark the moment of inheriting and may
  postdate the target's end; sub-family (2b) is the name-invisible set `modeled_on`,
  `tool_set_evolution_of`, `instance_of`. Test what a relation *means*, never how its name is
  spelled; the family is not closed. **Do not edit schema.py** — express the family membership as
  an explicit allowlist constant in `gate_cards.py` (or import one if the schema already exports it),
  with a comment pointing at the schema block and at WS-P3, which will replace this allowlist with a
  per-kind Allen-interval table.
- Baseline: `uv run pytest` → 1549 passed, 1 xfailed. Some tests (`tests/cf_workers`,
  `tests/pipelines/test_embeddings_e2e.py`, server-live tests) may need credentials or network —
  find out by running the suite with no `.env`; CI must skip those cleanly, not fail.
- `test_ingest_e2e` fails with `UnknownAliasError` unless `conf/base/aliases/*.yaml` is current;
  `scripts/bootstrap_aliases.py` regenerates it. Consider a CI step that runs bootstrap in check mode
  (fails if it would change anything) so a card commit without an alias bootstrap is caught.

## Steps

1. **Gate: add the family-(2) exemption** to check 3 so the corpus-wide run reports zero false
   positives on the known-legitimate ~143 edges. Add a `--all` flag that gates every card. Add
   `--json` output. Exit code non-zero on any hard failure. Record the pre-fix vs post-fix hard
   failure counts in your report — if real defects remain corpus-wide after the exemption, list them
   (do not fix cards; the handoff §"Open items" already names several known ones such as the
   inverted `tokyo-stock-exchange→amsterdam-bourse` window).
2. **Fast pre-commit hook** — `scripts/precommit_check_cards.py`: given the staged card paths (from
   pre-commit's filename args), run Pydantic round-trip + the per-card checks on those cards only,
   then `validate_card_collection` over the corpus (measure it; if it is > ~10 s find the cheap
   subset). Offline only; no DuckDB, no network. Also hook: YAML syntax check on `conf/**` and
   `data/01_raw/cards/**`; `uv run python -m pytest tests/test_schema_invariants.py -q` if it is
   fast. Target: the whole hook under 15 s on a typical one-card commit. Document how to run it
   manually (`uvx pre-commit run --all-files`).
3. **CI** — `.github/workflows/ci.yml`: on push and PR to `main`: `uv sync --frozen`; full
   `uv run pytest`; `scripts/gate_cards.py --all`; alias bootstrap drift check; and a second job
   `graph` placeholder left commented/skipped with a note that WS-G will fill it. Use
   `astral-sh/setup-uv`. Cache uv. Python 3.13. Tests requiring secrets must be skipped, not red
   — use whatever skip markers already exist, or add `pytest.mark.skipif` on the missing env var
   inside those test modules **only if** they are outside every other agent's subtree (they are:
   `tests/` is not owned by WS-P1/P5/G except `tests/provenance/`, `tests/graph/`).
4. **Tests** — `tests/test_gate_cards.py`: fixture cards exercising each check (one passing, one
   failing per check), the family-(2) exemption positive and negative, the CLI exit code.
5. **Docs** — `docs/CI.md`: what runs where, timings, how to bypass legitimately (never), how to
   add a check.

## Acceptance (from the plan)

A card with a known defect cannot be committed (demonstrate with a fixture and the hook); CI red on
a corpus violation (demonstrate by describing the failing path — you cannot run Actions locally, so
also run `act` if available, otherwise validate the workflow YAML and run each step's command by hand
and paste the timings).
