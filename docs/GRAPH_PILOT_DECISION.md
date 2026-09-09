# Graph pilot decision memo — LadybugDB (WS-G)

Status: **IN PROGRESS** (skeleton committed with the install outcome; sections below fill in as the
pilot runs). Brief: `docs/briefs/2026-09-08/WS-G-ladybug-pilot.md`. Plan:
`docs/PLAN_PROVENANCE_AND_GRAPH.md` §3 "WS-G". Date: 2026-09-08.

The question this memo answers: does Phase 2 (WS-P3 interval constraint table, WS-P4 entity
identity, WS-P6 derived-layer tests) get written in **Cypher** against an embedded property graph, or
in **Python** against the existing DuckDB/Pydantic layer? The cards are the source of truth and
every store is derived, so either answer is reversible at no loss of data.

## 1. Install experience

| item | finding |
|---|---|
| PyPI package name | **`ladybug`** — verified against PyPI JSON on 2026-09-08. `ladybugdb` and `ladybug-db` do not exist. `real_ladybug` (0.15.3, repo `lbugdb/lbug`, last upload 2026-04-01) is an older fork name and is not what the brief meant. |
| Version pinned | **`ladybug==0.20.3`** (exact pin in `pyproject.toml`; `uv.lock` updated). The brief's 2026-08-27 verification was at v0.19.1; 0.20.0–0.20.3 shipped since, 0.20.3 uploaded 2026-09-08T02:50 UTC — i.e. the day of this pilot. Weekly-release cadence confirmed. |
| Python support | `requires_python: >=3.10,<3.15`. Prebuilt wheels for cp310–cp314 on `macosx_15_0_arm64`; 40 wheels total for 0.20.3. |
| Install on macOS arm64 / Python 3.13.0 (the venv's interpreter) | **Succeeded first try.** `uv add "ladybug==0.20.3"` resolved and installed in seconds from the binary wheel; no compilation, no fallback needed. |
| Import | `import ladybug` → `0.20.3`. Surface: `Database`, `Connection`, `AsyncConnection`, `PreparedStatement`, `QueryResult`, `ArrowQueryResult`, `CSRResult`, `torch_geometric_result_converter`. |
| License | MIT (PyPI metadata). |
| Repository | `github.com/LadybugDB/ladybug-python`; docs `docs.ladybugdb.com`. |

The upper bound `<3.15` is worth noting: the project's `requires-python` is `>=3.13` with no upper
bound, and the machine's system Python is already 3.14.7. A future `uv sync` on a 3.15 interpreter
would fail to resolve until Ladybug ships 3.15 wheels — an ordinary pre-1.0 lag risk, recorded here
so it is not rediscovered.

## 2. Load

_(to fill: node/edge counts, load time, DDL notes)_

## 3. Query ergonomics

_(to fill)_

## 4. Constraint suite — per-check line counts, Python vs Cypher

_(to fill: table)_

## 5. Disagreement analysis

_(to fill: every Python-vs-Cypher violation-set difference and which side is wrong)_

## 6. Dependency-risk assessment

_(to fill)_

## 7. Recommendation

_(to fill — one of: "Phase 2 targets Cypher" / "Phase 2 targets Python; delete `src/prime_radiant/graph/`")_
