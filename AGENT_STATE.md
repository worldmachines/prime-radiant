# AGENT_STATE — mechanical follow-ups (D1 / D3 / D4)

**Mission**: execute decisions D1, D3, D4 from `docs/PLAN_PROVENANCE_AND_GRAPH.md` §6 as three
separate commits on this branch, full suite green after each.

## DONE
- (nothing yet)

## IN PROGRESS
- Commit 1 (D1): delete the LadybugDB pilot, salvage `graph/python_checks.py` →
  `src/prime_radiant/checks.py` + `src/prime_radiant/_gate.py`.

## NEXT
1. D1 commit.
2. D3 commit (§9.1, §9.3, §9.6 of `docs/DATA_DICTIONARY.md` only).
3. D4 commit (`scripts/backfill_coupling_direction.py`).

## HOW TO RESUME
- `uv sync` if `.venv` is missing.
- Tests: `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest`
  (baseline 1718 passed, 2 skipped, 1 xfailed).
- Read the brief context in `docs/PLAN_PROVENANCE_AND_GRAPH.md` §6 and
  `docs/DATA_DICTIONARY.md` §9.1/§9.3/§9.6.
