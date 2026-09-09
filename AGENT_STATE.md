# AGENT_STATE — WS-G LadybugDB pilot

Branch: `worktree-agent-a31470e9b9f64559b` (worktree at
`.claude/worktrees/agent-a31470e9b9f64559b`). Delete this file in the final commit.

## 1. Mission

Stand up a LadybugDB property graph of the corpus alongside DuckDB, port the structural-constraint
checks to Cypher, run a Python-vs-Cypher comparison harness, and write
`docs/GRAPH_PILOT_DECISION.md` ending in "Phase 2 targets Cypher" or "Phase 2 targets Python;
delete `src/prime_radiant/graph/`". Brief: `docs/briefs/2026-09-08/WS-G-ladybug-pilot.md`.

## 2. DONE

- Fast-forwarded branch onto `main` (de6b243) to pick up the briefs.
- Verified PyPI: package is `ladybug`, latest 0.20.3 (cp313 macOS-arm64 wheel). Pinned
  `ladybug==0.20.3` in `pyproject.toml` + `uv.lock`; import verified on Python 3.13.0.
- `kg/shred.py`: `relation_direction` plumbed into both coupling attribute dicts (the one allowed
  change). Test appended to `tests/kg/test_shred.py`.
- `conf/base/catalog_graph.yml` (persists `triples` as pickle + three report datasets),
  `conf/base/parameters_graph.yml`, `.gitignore` lines.
- `docs/GRAPH_PILOT_DECISION.md` skeleton with §1 install experience filled.

## 3. IN PROGRESS

- DuckDB + `data/03_primary/triples.pkl` being built from scratch
  (`uv run kedro run --pipeline=ingest_cards`, background).
- Nothing uncommitted beyond what this commit carries.

## 4. NEXT (in order)

1. `src/prime_radiant/graph/`: `schema.py` (DDL), `loader.py` (triples → Ladybug), `constraints/`
   (`*.cypher`, one per check) + `runner.py`, `python_checks.py` (faithful port of gate checks
   2–6, 10 + validators + two handoff findings), `compare.py` (harness).
2. `src/prime_radiant/pipelines/graph/` Kedro pipeline: `build_graph` → `run_constraints` →
   `compare_with_python`; must run via `uv run kedro run --pipeline=graph` after `ingest_cards`.
3. `tests/graph/`: 5-card fixture, every constraint, expected violations; `pytest.importorskip`
   on `ladybug`.
4. Run the harness over the 420-card corpus; fill memo §2–§7 with numbers; recommendation.
5. Full `uv run pytest` with no `.env` exported; final commit deletes this file.

## 5. HOW TO RESUME

```sh
cd .claude/worktrees/agent-a31470e9b9f64559b && uv sync
rm -f data/08_reporting/prime_radiant.duckdb; uv run kedro run --pipeline=ingest_cards
uv run kedro run --pipeline=graph        # once src/prime_radiant/pipelines/graph exists
uv run pytest tests/kg/test_shred.py tests/graph
```
Read `docs/GRAPH_PILOT_DECISION.md` for what is already established; do not redo §1.
