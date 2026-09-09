# WS-G — LadybugDB pilot (decision gate)

Plan section: `docs/PLAN_PROVENANCE_AND_GRAPH.md` §3 "WS-G". Phase 1 decision gate; dispatched
concurrently with Phase 0 because its subtree is independent. Read `COMMON.md` first.

## Mission

Stand up an embedded property graph of the corpus **alongside** the existing DuckDB build, port the
known structural-constraint checks to Cypher, and produce an evidence-backed **decision memo**:
does Phase 2 (WS-P3 interval table, WS-P4 identity, WS-P6 derived-layer tests) get written in
Cypher or in Python? This is a reversible experiment — the cards are the source of truth, every
store is derived.

**Timebox: this one session.** If Ladybug cannot be installed and loaded with the corpus within
your first ~quarter of effort, write the memo recommending Python, keep whatever comparison
harness you built, and stop. A clear "no" is a full success of this workstream.

## You own

- `pyproject.toml` + `uv.lock` — you are the **only** agent in this cohort allowed to `uv add`.
  Pin the exact Ladybug version (pre-1.0 minors break).
- `src/prime_radiant/graph/` (new) — loader, schema DDL, Cypher constraint suite, comparison harness.
- `src/prime_radiant/pipelines/graph/` (new) — Kedro `graph` pipeline, auto-discovered by
  `pipeline_registry.py` (`find_pipelines()`); it needs `create_pipeline()` in `pipeline.py`.
- `conf/base/catalog_graph.yml`, `conf/base/parameters_graph.yml` (new).
- `src/prime_radiant/kg/shred.py` — **one change only**: plumb `relation_direction` from
  coupling dicts into the emitted edge attributes (lines ~406–450 enumerate coupling attributes
  explicitly and currently drop it). The handoff flags this as a required follow-up "belonging with
  WS-G/WS-P3". Add a test in `tests/kg/test_shred.py` for it — that file is yours for this one test.
- `tests/graph/` (new).
- `docs/GRAPH_PILOT_DECISION.md` (new) — the memo.
- `.gitignore` — additive line for the graph database directory.

## Facts to work from

- LadybugDB: embedded property graph, Cypher, MIT, successor to the archived `kuzudb/kuzu`.
  Verified 2026-08-27 at v0.19.1 with Python bindings. Risks: single dominant author, pre-1.0, docs
  do not mention Kuzu. **Verify the current PyPI package name and version yourself before adding
  it** (search PyPI; do not trust this brief). If the Python binding fails to install on macOS
  arm64 / Python 3.13, that is a first-class finding — try one fallback (a wheel one minor back),
  then stop and write the memo.
- Corpus: 420 cards, DuckDB build reports 14,406 nodes / 35,948 edges. A cross-era coupling carries
  ~13 attributes — that is why a property graph fits and RDF does not (plan §4).
- Existing derived pipeline: `ingest_cards` (shred → canonicalize → nodes/edges → DuckDB) in
  `src/prime_radiant/pipelines/ingest_cards/` and `src/prime_radiant/kg/`. Read `docs/CARD_TO_KG.md`
  §12 for the node/edge tables. Reuse the shredded nodes/edges datasets as your pipeline's inputs
  rather than re-parsing YAML, so both stores are built from one shred.
- The Python-side reference checks you must reproduce in Cypher: `scripts/gate_cards.py` checks
  2–6 and 10 (arrow-of-time both directions; two-sided empty window; §12.1.6 parent-machine rules;
  cross-era kind + path_type present; §B.3 density DM ≥ 1 / LM ≥ 3; dangling target ids), and
  `src/prime_radiant/validators.py` (lineage DAG, lineage temporal order, DM/LM cross-era targets,
  `tool_set_evolution_of` targets). Also the two handoff findings: `tool_set_evolution_of` edges
  pointing at a *newer* target (7 of 8), and the 13 dangling `target_id`s.
- WS-P2 is concurrently adding an inheritance-family exemption to the gate's empty-window check
  (family (2) per the comment block above `class Coupling` in `schema.py`, lines ~1013–1160). Your
  Cypher version should express the same exemption as a per-kind property or allowlist.

## Steps

1. Install + pin; write `docs/GRAPH_PILOT_DECISION.md` skeleton immediately with the install
   outcome (commit — it is a finding even if everything else fails).
2. `graph` Kedro pipeline: DDL for `Machine` nodes and `COUPLES_TO` / `CROSS_ERA_COUPLES_TO`
   edges with all attributes including `relation_direction`; load from the shredded datasets;
   database directory under `data/08_reporting/graph/` (gitignored). Must run with
   `uv run kedro run --pipeline=graph` after `ingest_cards`.
3. Cypher constraint suite in `src/prime_radiant/graph/constraints/*.cypher` (one file per check,
   named after the Python check) plus a runner that returns rows per violation.
4. Comparison harness: run the Python checks and the Cypher checks over the same corpus and diff the
   violation sets. Agreement on every known defect is the acceptance bar; disagreements must be
   explained (which side is wrong). Report line counts of each check in both languages.
5. Tests in `tests/graph/`: load a 5-card fixture, run every constraint, assert the expected
   violations; skip cleanly if the Ladybug import fails so CI on another platform is not red.
6. The memo: install experience, load time, query ergonomics, per-check line counts side by side,
   the disagreement analysis, the dependency-risk assessment, and a **recommendation** with the
   sentence "Phase 2 targets Cypher" or "Phase 2 targets Python; delete `src/prime_radiant/graph/`".
   Do not consolidate the vector layer — DuckDB VSS stays regardless.

## Acceptance (from the plan)

Cypher constraint suite agrees with the Python suite on all known defects and is shorter and
clearer → Cypher. Otherwise → Python, and Ladybug is deleted at no loss. Either answer, backed by
the harness output, is complete.
