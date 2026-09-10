# Graph pilot decision memo — LadybugDB (WS-G)

> **Verdict executed** by the commit `refactor(D1): delete the LadybugDB pilot; salvage the
> structural checks` (2026-09-10; `git log --diff-filter=D -- src/prime_radiant/graph/` finds it),
> per decision D1 in `docs/PLAN_PROVENANCE_AND_GRAPH.md` §6:
> `src/prime_radiant/graph/`, `src/prime_radiant/pipelines/graph/`,
> `conf/base/{catalog,parameters}_graph.yml`, `tests/graph/` and the `ladybug` pin are deleted.
> §7's keep list survives as `src/prime_radiant/checks.py`, `src/prime_radiant/_gate.py` and
> `tests/test_checks.py`. This memo is history — read it for the evidence, not for the file layout.

Status: **COMPLETE**. Brief: `docs/briefs/2026-09-08/WS-G-ladybug-pilot.md`. Plan:
`docs/PLAN_PROVENANCE_AND_GRAPH.md` §3 "WS-G". Dates: 2026-09-08 (install, load, Cypher suite) / 2026-09-09 (Python suite, harness, verdict).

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

The graph is built from the **same shred** as DuckDB: the `ingest_cards` pipeline's
`shred_to_triples` output, persisted as `data/03_primary/triples.pkl` by
`conf/base/catalog_graph.yml`. Nothing in `src/prime_radiant/graph/` re-parses YAML, so the two
stores cannot disagree about what the cards say.

| item | value |
|---|---|
| Corpus | 420 cards → 38,889 triples |
| `Machine` nodes | **552** — 420 cards + **132 stub nodes**, one per coupling/succession target that is not a card |
| `COUPLES_TO` | 1,958 |
| `CROSS_ERA_COUPLES_TO` | 1,159 |
| `SUCCEEDS` | 22 |
| Load time (rows → parquet → `COPY` → counts) | **0.282 s** (0.018 fold triples, 0.074 DDL, 0.156 `COPY`) |
| Whole `kedro run --pipeline=graph` (load + 12 Cypher runs + full Python suite + diff) | **4.2 s** |
| On-disk size | 5.1 MB (the DuckDB store, which also carries embeddings and the vector indices, is 81 MB) |

Two load-time decisions are worth recording because both were forced, not chosen:

* **Stub nodes.** A Ladybug rel table cannot reference a node that does not exist, so a dangling
  `target_id` would silently *drop the edge* — the exact opposite of what a dangling-target check
  wants. Every non-card target is therefore minted as a `Machine` with `is_stub = true`. That turns
  gate check 10 into `WHERE t.is_stub` and keeps every other check honest, because a check that
  should skip dangling targets says so explicitly rather than getting the skip for free.
* **parquet, not DataFrames.** `COPY <table> FROM <pandas DataFrame>` aborts with an internal
  `UNREACHABLE_CODE` assertion in ladybug 0.20.3 when a column uses pandas' nullable `Int64` dtype
  — and nullable years (`t_active_end` on a still-living machine) are the normal case here. Writing
  pyarrow tables to a temp parquet file and `COPY … FROM '<file>'` loads without incident.

**`relation_direction`**: the one change WS-G was allowed to make to `kg/shred.py` is landed, and
the column is now carried card → triple → parquet → graph. It is **empty**: `grep -l
relation_direction data/01_raw/cards/*.yaml` returns nothing, so 0 of 3,117 coupling edges have a
value. The plumbing is right and the corpus has not caught up; WS-P3 inherits a live but null
column, not a missing one. `tests/graph/test_constraints.py::test_relation_direction_column_is_carried`
pins both halves of that statement.

## 3. Query ergonomics

Good, with two hard edges hit inside the first hour.

**What works well.** Multi-label rel patterns (`[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]`) let one query
cover both coupling families, which in Python is two loops with duplicated bodies. `label(c)` gives
the family back as a column. `UNWIND [a, b] AS rule … WHERE rule IS NOT NULL` is a clean way to emit
one row per *rule* rather than one per edge, so a two-sided check (arrow-of-time against both
endpoints) reads as one pattern instead of two `if`s. `OPTIONAL MATCH … WITH s, count(c) AS n WHERE
n < 3` expresses the density floors almost verbatim from §B.3. Parameters work (`$apply_exemption`),
so the exemption-on / exemption-off pair is one file run twice rather than two files.

**Hard edge 1 — a 30-hop ceiling on recursive bounds.** `MATCH (a)-[:SUCCEEDS*1..40]->(a)` is
rejected at bind time: `Binder exception: Upper bound of rel exceeds maximum: 30`. Not a warning, not
a tuning knob — 30 is the compiled-in maximum. It does not bite this corpus (22 succession edges) but
it is a fixed ceiling on exactly the capability a property graph is bought for.

**Hard edge 2 — the DataFrame `COPY` crash** described in §2. Both edges were found by writing eleven
ordinary queries against one small graph, which is not an encouraging discovery rate.

**Ergonomic cost that does not show up in a line count.** Because the graph is a *second* derived
store, a constraint written in Cypher cannot run in `scripts/precommit_check_cards.py`, which gates a
single edited card in ~2 s. Making it run there means rebuilding or incrementally updating a second
store on every commit. Every check in this suite is today reachable from `Machine` objects the hook
already has in memory.

## 4. Constraint suite — per-check line counts, Python vs Cypher

Cypher = non-blank, non-`//` lines of the `.cypher` file. Python = non-blank, non-comment,
non-docstring lines of the corresponding function in `src/prime_radiant/graph/python_checks.py`
(the structured port written for this harness). Both numbers come from the harness itself
(`compare.line_count_table()`), not from counting by hand, and
`tests/graph/test_constraints.py::test_cypher_is_shorter_than_python` asserts the totals stay in
this order.

| check | Cypher | Python | ratio |
|---|---:|---:|---:|
| `gate_check2_arrow_of_time` | 9 | 17 | 1.9× |
| `gate_check3_empty_window` | 10 | 21 | 2.1× |
| `gate_check4_parent_machine` | 9 | 20 | 2.2× |
| `gate_check5_cross_era_kind_path_type` | 7 | 12 | 1.7× |
| `gate_check6_density` | 14 | 20 | 1.4× |
| `gate_check10_dangling_targets` | 4 | 11 | 2.8× |
| `handoff_inverted_window` | 4 | 12 | 3.0× |
| `handoff_tool_set_evolution_newer_target` | 4 | 16 | 4.0× |
| `validate_lineage_dag` | **2** | **26** | **13.0×** |
| `validate_lineage_temporal_order` | 4 | 16 | 4.0× |
| `validate_tool_set_evolution_targets` | 5 | 17 | 3.4× |
| **total** | **72** | **188** | **2.6×** |

Two corrections that matter before that 2.6× is used to decide anything.

*The Python column is not the incumbent.* `python_checks.py` emits structured rows so the sets can be
diffed; the code that ships today emits prose and is smaller. Measured on the same rules: 70 lines in
`scripts/gate_cards.py` (17 in `_window_checks` for checks 2–3, 53 inline in `gate_card` for checks
4/5/6/10) plus 123 lines in `validators.py` for the four cross-card rules — **193 lines against
Cypher's 72**, so the honest rule-level ratio is **2.7×**, near enough the same. Cypher really is
about a third the size at the rule level.

*The Cypher column omits its own scaffolding.* Those 72 lines are not runnable alone. They need
`ddl.py` (105), `loader.py` (255), `runner.py` (51) and the Kedro pipeline (65) — **476 lines of
Python infrastructure** — plus the `ladybug` dependency. The Python checks need a `dict[str,
Machine]`, which `gate_cards.load_all` already builds. Counted end to end the comparison is 72 + 476
Cypher-side against 193 Python-side.

## 5. Disagreement analysis

**There are none.** Over all 420 cards, every check's violation set is identical on both sides, keyed
by `(rule, src, coupling_id, dst)`. Harness output, `data/08_reporting/graph/comparison_report.json`:

| check | Python | Cypher | agree |
|---|---:|---:|:--:|
| `gate_check2_arrow_of_time` | 0 | 0 | ✓ |
| `gate_check3_empty_window` | 0 | 0 | ✓ |
| `gate_check3_empty_window__no_exemption` | **140** | **140** | ✓ |
| `gate_check4_parent_machine` | **29** | **29** | ✓ |
| `gate_check5_cross_era_kind_path_type` | 0 | 0 | ✓ |
| `gate_check6_density` | 0 | 0 | ✓ |
| `gate_check10_dangling_targets` | **161** | **161** | ✓ |
| `handoff_inverted_window` | **1** | **1** | ✓ |
| `handoff_tool_set_evolution_newer_target` | **6** | **6** | ✓ |
| `validate_lineage_dag` | 0 | 0 | ✓ |
| `validate_lineage_temporal_order` | 0 | 0 | ✓ |
| `validate_tool_set_evolution_targets` | **3** | **3** | ✓ |

Agreement is only worth something if the numbers are right and the sets are non-empty, so three
things back it up.

1. **The Python side is anchored to the real gate, not to itself.** `compare.gate_crosscheck` runs
   `scripts/gate_cards.py` corpus-wide with no baseline and counts its raw prose messages by
   signature, then compares against the structured row counts. All ten signatures match exactly
   (29 intra-era, 115 + 46 = 161 dangling, 0 for the rest). Without this the harness would only prove
   that two things one agent wrote in one sitting agree with each other.
2. **The exemption is imported, not re-typed.** `prime_radiant.graph._gate` loads
   `scripts/gate_cards.py` from its path and calls its `is_inheritance_family`; the loader sets a
   per-edge `co_liveness_required` boolean from it, and the Cypher filters on that property rather
   than on kind spelling. `ddl.mirror_is_inheritance_family` exists only for the case where
   `scripts/` is absent, and a test asserts the mirror and the gate agree on every kind. A re-typed
   copy would already have drifted: the gate's allowlist carries `modelled_on` (the British spelling
   present in the corpus), which the first draft of this pilot's list did not.
3. **Six of the eleven checks return zero on both sides, and agreement on an empty set is not
   evidence.** `tests/graph/` therefore carries a five-card fixture corpus built to be defective in
   exactly eleven ways; `test_every_check_fires` fails if any check is vacuous on it, and both suites
   are asserted against one shared expected-violation list.

**Independent corroboration of the two large numbers.** 140 un-exempted empty-window violations is
precisely the figure WS-P2 records in the `gate_cards.py` docstring ("126 … 140 edges once intra-era
windows are scanned too"), reached here by a completely different route. 29 is the count of era-boundary
intra-era couplings already waived in `scripts/gate_cards_baseline.json`.

**One check cannot be exercised from a card at all.** `CrossEraCoupling.kind` and `.path_type` are
non-optional enums in `schema.py`, so a cross-era coupling missing either fails the Pydantic
round-trip (gate check 1) and never reaches gate check 5. Check 5 is dead code on the card path in
both languages. `test_check5_fires_on_a_synthetic_graph` proves both implementations are nonetheless
correct, on triples built by hand. Worth a line in WS-P3's notes; not worth a fix.

**Three places where the corpus differs from `HANDOFF_2026-08-27`.** Reported as measurements, not as
corrections to the handoff — the handoff may have been counting something narrower.

* *"7 of 8 `tool_set_evolution_of` edges point at a newer target"* → measured **6 of 8**. The two that
  do not are `federal-reserve-qe-2008 → central-bank-fiat-post-nixon-1971` and
  `tyson-broiler-chicken-system-1935 → ford-motor-system-1908`. Note that
  `central-bank-fiat-post-nixon-1971 → federal-reserve-qe-2008` also exists, so that pair is a
  mutual edge of which exactly one direction is wrong.
* *"13 dangling `target_id`s"* → measured **132 distinct dangling targets across 161 edges** (115
  intra-era, 46 cross-era), matching the live gate's own soft output exactly. If 13 was the intended
  number, something has regressed badly since 2026-08-27; more likely the two counts scope different
  things.
* The single inverted window is `song-paper-money-jiaozi-1023 → silk-spice-route-eastward-1500`,
  window `[1300, 1279]` — not the `tokyo-stock-exchange → amsterdam-bourse [1878, 1795]` edge the
  handoff names. That edge is not in the corpus today.

## 6. Dependency-risk assessment

| risk | assessment |
|---|---|
| Pre-1.0, fast cadence | 0.20.3 was uploaded **the morning of the pilot**; the brief's own verification eight days earlier was at 0.19.1. Four releases in eight days. Minor bumps are not contract-stable pre-1.0. |
| Single dominant author | Unchanged from the brief. A successor-to-an-archived-project (`kuzudb/kuzu`) whose docs do not mention the predecessor is a project that has already been abandoned once. |
| Python upper bound | `requires_python >=3.10,<3.15`. This project pins `>=3.13` with no upper bound and the machine's system Python is already 3.14.7. A future `uv sync` on 3.15 fails to resolve until Ladybug ships wheels. |
| Platform coverage | 40 wheels for 0.20.3 (cp310–cp314, macOS arm64 + linux). CI on `ubuntu-latest` / 3.13 would install fine today. |
| Correctness surface | Two defects found in one session of ordinary use: the `UNREACHABLE_CODE` crash on the documented DataFrame `COPY` path, and a compiled-in 30-hop ceiling on recursive bounds. Both have workarounds; neither is documented. |
| Blast radius if it breaks | **Low, by construction.** The cards are the source of truth and the graph is fully derived; deleting `src/prime_radiant/graph/` costs nothing but the pilot. This is the one genuinely reassuring row, and it is why the experiment was worth running. |

## 7. Recommendation

The brief's acceptance clause — *"agrees with the Python suite on all known defects and is shorter and
clearer"* — is **met on its own terms**. Agreement is total, the rule-level code is 2.7× smaller, and
on the one recursive check Cypher is 13× smaller and unarguably clearer: `MATCH (a)-[:SUCCEEDS*1..30]->(a)`
against a hand-rolled tri-colour DFS.

I still recommend Python, on four pieces of evidence the acceptance clause does not weigh:

1. **The corpus has no multi-hop defects.** Every real violation found — 140 empty windows, 161
   dangling targets, 29 era-boundary couplings, 6 backwards tool-set evolutions, 3 lineage
   mismatches, 1 inverted window — is a *single-hop* pattern that Python expresses in a nested loop.
   The one check where Cypher wins decisively, `validate_lineage_dag`, returns **zero** rows and
   ranges over **22** edges. The property graph's whole value proposition is reachability, and after
   420 cards there is nothing to reach.
2. **The scaffolding outweighs the saving.** 476 lines of loader/DDL/runner/pipeline, kept in sync
   with a second derived store, to host 72 lines of Cypher that replace 193 lines already running.
   That is a net *increase* of roughly 350 lines and one dependency.
3. **Phase 2's actual work is not path-shaped.** WS-P3 is a per-kind Allen-interval *table* —
   relational. WS-P6 is derived-layer tests over objects that already exist in memory. Only WS-P4
   (entity identity) is plausibly graph-shaped, and it is one workstream of three.
4. **Cypher cannot run where these checks pay off.** The pre-commit hook gates one edited card in
   ~2 s from Pydantic objects it already holds. A Cypher check requires rebuilding a second store
   first, so the constraint that catches a defect earliest would be the one Cypher cannot serve.

**What would flip this.** If WS-P4 identity resolution turns out to need transitive closure over a
large identity-edge set, or if the corpus grows a genuinely deep lineage (say >50 succession edges
with chains past 3 hops), re-run this harness — it is preserved for exactly that. The 30-hop ceiling
would then need checking first.

**What to keep when `src/prime_radiant/graph/` is deleted.** `python_checks.py` should move
(unchanged) to `src/prime_radiant/checks.py`: it is the structured, diffable form of the gate that
WS-P6 needs for derived-layer tests, and `gate_cards.py` should eventually emit its prose *from*
those rows instead of building strings inline. `tests/graph/conftest.py`'s five-card defective
fixture should survive as `tests/fixtures/` — it is the only corpus in the repo that exercises every
structural rule. `_gate.py`'s import trick is what keeps the family-(2) exemption single-sourced and
is worth keeping wherever the checks land. The `relation_direction` shred fix and the `triples`
catalog entry are independent of the verdict and stay.

**The `graph` CI job stays commented out** in `.github/workflows/ci.yml`. It was reserved for this
pilot and this pilot says no; uncommenting it would put a pre-1.0 dependency and a 476-line second
store on the critical path of every pull request in order to re-derive findings the `corpus` job
already produces.

**Phase 2 targets Python; delete `src/prime_radiant/graph/`.**
