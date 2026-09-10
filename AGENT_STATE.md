# AGENT_STATE — mechanical follow-ups (D1 / D3 / D4)

**Mission**: execute decisions D1, D3, D4 from `docs/PLAN_PROVENANCE_AND_GRAPH.md` §6 as three
separate commits on this branch, full suite green after each.

## DONE
- Commit 1 (D1) `fdb06c9` — LadybugDB pilot deleted; checks salvaged to
  `src/prime_radiant/checks.py` + `_gate.py` + `tests/test_checks.py`.
  Suite 1711 passed, 3 skipped, 1 xfailed.

## IN PROGRESS
- Commit 2 (D3) — applied and green (1747 passed, 3 skipped, 1 xfailed), not yet committed.

## NEXT
1. Commit D3.
2. D4: `uv run python scripts/backfill_coupling_direction.py` (dry run first), verify
   round-trip / gate / bootstrap_aliases / ingest e2e / DuckDB non-null count, commit.
3. Delete this file in the final commit.

## HOW TO RESUME
- `uv sync` if `.venv` is missing.
- Tests: `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest`.
- Regenerate the domain table: `uv run python scripts/gen_state_variable_domains.py`
  (`--check` for drift, `--corpus` to scan the cards).
