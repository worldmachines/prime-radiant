# Implementation Tiers — what each `kedro run` needs

**Status**: Tiers 1–3 LANDED; only Tier 4 (autoresearch) remains. Its judge rubric was drafted 2026-07-06 (`phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`, user-authorized) — **Tier 4 implementation is unblocked**.
**Companion to**: `docs/CARD_TO_KG.md` (the authoritative spec — every implementation detail cites a section there).
**Last updated**: 2026-07-06.

## Quick status (2026-07-06)

| Tier | Branch | Status | Notes |
|---|---|---|---|
| Tier 1 — ingest_cards | `feat/tier1-ingest` (merged `1a8a7e8`) | ✓ **DONE** | 234 cards / 610 snapshots / 1057 couplings loaded. 9-node Kedro pipeline. 357 §8.1 violations recorded — see Q7. |
| Tier 2 — embeddings | `feat/tier2-embeddings` (merged `857de9c`) | ✓ **DONE** | All four embedding channels populated. Two open questions: Q8 (which 23 of 51 state vars) + Q9 (5-value Phase enum vs 3 one-hot dims). |
| Tier 3 — query tools | `feat/tier3-query-tools` (merged `05752fd`) | ✓ **DONE** | All 7 query_* tools live. 28 new tests against the seeded_duckdb fixture. |
| Tier 4 — autoresearch | not started | **UNBLOCKED — rubric v0.1 drafted 2026-07-06** | Implement to `phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`; user review of its §9 decision points pending but not blocking. |

**Test suite as of last full run (2026-07-06)**: 214 passed, 1 xfailed (Fed 1913 / Q5/Q6). CF integration tests pass live.

This document tells the next agent which files to fill in, in which order, and what `kedro run …` becomes possible after each tier lands. It assumes you have read `docs/CARD_TO_KG.md` end-to-end and have the Kedro restructure (commit `9fcbe30`) checked out.

---

## Current state at a glance

| Component | Status |
|---|---|
| `src/prime_radiant/schema.py` (Pydantic MachineCard) | ✓ implemented (1489 lines) |
| `src/prime_radiant/kg/{currency,validate,init_db}.py` | ✓ implemented |
| `src/prime_radiant/cf_workers.py` (CF Workers AI client) | ✓ implemented (live-verified contract) |
| `src/prime_radiant/tools/{schemas,dispatcher,citation,construction}.py` | ✓ implemented |
| `src/prime_radiant/drafter/{spawn,registry,prompt_template}` | ✓ implemented |
| KG primitives (`shred`, `canonicalize`, `nodes`, `edges`, `temporal_walks`) | ✓ implemented (Tier 1) |
| Embedding primitives (`semantic`, `state`, `triple`, `graph`) | ✓ implemented (Tier 2) |
| Query tools (`tools/query.py`) | ✓ implemented (Tier 3) |
| `ingest_cards` + `embeddings` pipeline node bodies | ✓ implemented |
| Autoresearch pipeline | ✗ wired but all 6 node bodies raise `NotImplementedError` (Tier 4) |
| JEPA Tier 0 baseline (`jepa/baseline.py`) | ✓ implemented (exploratory; Tier 1+ deferred) |
| Alias YAML files (`conf/base/aliases/`) | ✓ populated; self-heals via `scripts/bootstrap_aliases.py` per card batch |
| Cards | ✓ 255 YAMLs in `data/01_raw/cards/` (authoring in progress toward 500) |
| Assembled reasoning entrypoint (query/story/prediction modes) | ✗ not built — primitives only |
| Tests (current) | 214 passed, 1 xfailed (Fed 1913 — see CARD_TO_KG_QUESTIONS Q5) |

CF integration tests require `CLOUDFLARE_ACCOUNT_ID` + `CF_AI_TOKEN` (token must have `Workers AI: Run` scope). Without those they skip cleanly.

---

## Tier 1 — gates `kedro run --pipeline=ingest_cards`

**Goal**: 209 YAML cards → populated DuckDB tables (`cards`, `snapshots`, `edges`, `nodes`). Verifiable: `duckdb data/08_reporting/prime_radiant.duckdb -c "SELECT COUNT(*) FROM cards;"` returns ~209.

**Estimated size**: ~900 LOC across 6 library files + 1 pipeline-nodes file + alias YAML population.

### Files to implement

| File | Spec section | What goes in it |
|---|---|---|
| `src/prime_radiant/kg/shred.py` | `CARD_TO_KG.md` §2 | `shred_cards_to_triples(cards: list[MachineCard], predicate_vocab: dict) -> list[Triple]`. Implements the YAML-key → predicate-URI mapping table from §2 exhaustively. Output is a flat list of `(subject, predicate, object, attrs)` tuples covering all listed YAML keys including snapshot expansion, throughput blank-node generation, coupling fields, lineage links, etc. |
| `src/prime_radiant/kg/canonicalize.py` | `CARD_TO_KG.md` §5 | `canonicalize_authors`, `canonicalize_tools`, `canonicalize_commodities`. Each takes a raw string + the alias map (loaded from `conf/base/aliases/<kind>.yaml`) and returns a canonical URI slug. Use `rapidfuzz.fuzz.ratio` for fuzzy fallback at threshold ≥0.92; write borderline matches (0.85–0.92) to `data/manual_review/<kind>.csv`. Fail closed on unknown objects unless the alias map opts in to "auto-accept new". |
| `src/prime_radiant/kg/nodes.py` | `CARD_TO_KG.md` §3 | `extract_nodes(triples) -> list[NodeRow]`. Walks the triple stream and emits a row per distinct URI in subject/object position. Each row gets a `kind` (card / property / snapshot / place / landmark / lineage / author / tool / commodity / throughput / adaptation) and the `payload` JSON appropriate to that kind. |
| `src/prime_radiant/kg/edges.py` | `CARD_TO_KG.md` §4 | `extract_edges(triples) -> list[EdgeRow]` + `merge_strength_samples(card_couplings, snapshot_coupling_strengths) -> dict`. The merger consumes (a) each card's `couplings[]` (which carries one `strength`) and (b) the per-snapshot `coupling_strengths` overrides, and produces a single `strength_samples: JSON [(year, strength), ...]` per coupling edge. State-var edges get the raw value as `weight`. Coupling edges get the merged sample list plus the card-level `strength` as default. |
| `src/prime_radiant/kg/kedro_datasets.py` | `CARD_TO_KG.md` §11 | `DuckDBTableDataset(filepath, table)`. Subclass of `kedro_datasets.AbstractDataset`. `_load()` returns the table as a list-of-dicts (or pandas DataFrame). `_save(data)` does an upsert (DuckDB `INSERT … ON CONFLICT DO UPDATE`). First write to the file calls `prime_radiant.kg.init_db.init_database()` to create the schema. Foundation left this stubbed — see the existing `_load`/`_save` shells. |
| `src/prime_radiant/pipelines/ingest_cards/nodes.py` | `CARD_TO_KG.md` §12 | Thin wrappers: each node function loads its inputs, calls into the library primitives above, returns the output. 6 functions: `parse_card_yamls`, `validate_cards`, `shred_to_triples`, `extract_nodes`, `extract_edges`, `write_to_duckdb`. The Pipeline definition is already wired in `pipeline.py` — only the bodies are missing. |

### Alias / blocklist content

`conf/base/aliases/{authors,tools,commodities}.yaml` are currently `{}`. They need at least seed entries derived from the 209 cards' content. Two paths:

1. **Bootstrap script** — write a one-shot `scripts/bootstrap_aliases.py` that scans all cards, extracts every distinct `sources[].author`, `tool_set_generations[].tools[]`, and `inputs/outputs[].commodity`, slugs them, and writes initial `{slug: [exact_match]}` maps. Operator then adds known aliases by hand.
2. **Empty-map graceful mode** — `canonicalize.py` accepts an empty alias map by auto-slugging every input string and returning it. Simpler but risks duplication ("Braudel" vs "Fernand Braudel" become two separate URIs).

Recommend path (1) for v0.1 quality; path (2) only as a temporary unblock.

`conf/base/blocklist_predicates.yaml` should list `:hasName`, `:hasDescription`, `:schema_version`, and anything with df/N > 0.6 (computed at build time — see §6).

### Acceptance criteria

- `uv run kedro run --pipeline=ingest_cards` completes without exception.
- `data/08_reporting/prime_radiant.duckdb` exists; `SELECT COUNT(*) FROM cards;` ≥ 209.
- `SELECT COUNT(*) FROM snapshots;` ≥ 500 (each card has 2–4 snapshots).
- `SELECT COUNT(*) FROM edges WHERE predicate = ':coupledTo';` ≥ 500.
- `SELECT COUNT(*) FROM nodes WHERE kind = 'snapshot';` matches snapshot count.
- `data/08_reporting/ingest_errors.json` is empty (no arrow-of-time violations) OR documented exceptions are listed.
- New pytest in `tests/pipelines/test_ingest_e2e.py` runs the pipeline end-to-end against `data/01_raw/cards/` and asserts the above counts. Must run in CI / `uv run pytest`.

### Out of scope for Tier 1

- Embeddings (Tier 2)
- Query tools (Tier 3)
- Autoresearch (Tier 4)
- Place hierarchy auto-derivation from lat/lon (deferred, see §16)

---

## Tier 2 — gates `kedro run --pipeline=embeddings`

**Depends on**: Tier 1 (needs populated `cards` / `snapshots` / `edges` / `nodes` tables).

**Goal**: every card has all five embedding columns populated. Verifiable: `SELECT array_length(semantic_emb), array_length(state_emb), array_length(triple_emb), array_length(graph_emb_now), array_length(graph_emb_causal) FROM cards LIMIT 1;` returns `(768, 53, 128, 64, 64)`.

**Estimated size**: ~500 LOC across 5 library files + 1 pipeline-nodes file.

### Files to implement

| File | Spec section | What goes in it |
|---|---|---|
| `src/prime_radiant/kg/temporal_walks.py` | `CARD_TO_KG.md` §8.4 | `temporal_walks(graph, start_policy, walks_per_node, walk_length, ref_year=None) -> list[list[str]]`. Custom Python (~150 LOC) implementing CTDNE-style monotone-time random walks. Two start policies: `"now"` (start only from nodes where `is_currently_active(node, ref_year)`) and `"causal"` (start anywhere). At each step: sample an outgoing edge active at the current walk-time (interpolating `strength_samples`); reject moves backward in time. |
| `src/prime_radiant/embeddings/semantic.py` | `CARD_TO_KG.md` §9 + §10 | Thin wrapper. `compute_semantic_emb(cards: list[dict]) -> list[(card_id, 768d vector)]`. Concatenates `description` + each coupling's `observable_signal` + `organizational_history.notes` + `tool_set_generations.notes` into one prose blob per card. Calls `cf_workers.embed_batch(...)` with `batch_size=16`. |
| `src/prime_radiant/embeddings/state.py` | `CARD_TO_KG.md` §7 | Deterministic. `compute_state_emb(card_or_snapshot) -> list[float]` (length 53). Layout: 23 normalized state-var values (min-max via `normalization_range` from `SYNTHESIS.md` §3) + 3 era one-hot + 3 phase one-hot + 1 `currency_index` + 23 mask bits. Missing values → 0.0 with mask bit = 0. Per-snapshot AND card-level (latest snapshot's vector). |
| `src/prime_radiant/embeddings/triple.py` | `CARD_TO_KG.md` §9 | `compute_triple_emb(triples) -> list[(card_id, 128d vector)]`. Bag-of-predicate-object pairs per card → `sklearn.feature_extraction.text.TfidfVectorizer` → `sklearn.decomposition.TruncatedSVD(n_components=128)`. Deterministic given the corpus; persist the SVD model to `data/06_models/triple_svd.pkl` for reproducibility. |
| `src/prime_radiant/embeddings/graph.py` | `CARD_TO_KG.md` §8.4 + §9 | `compute_graph_embs(nodes, edges, ref_year) -> tuple[list[(card_id, 64d)], list[(card_id, 64d)]]`. Builds a NetworkX `MultiDiGraph` from `edges` (with edge attrs: `weight`, `t_from`, `t_to`, `strength_samples`). Calls `temporal_walks` twice (start_policy `"now"` and `"causal"`). Trains a gensim `Word2Vec` over each walk corpus (`vector_size=64`, `window=5`, `min_count=1`). Returns two parallel embedding lists, sliced to card-kind URIs only. |
| `src/prime_radiant/pipelines/embeddings/nodes.py` | `CARD_TO_KG.md` §12 | 5 thin wrappers: `compute_semantic_emb`, `compute_state_emb`, `compute_triple_emb`, `compute_graph_embs`, `write_embeddings`. Wiring already in `pipeline.py`. |

### Catalog updates

`conf/base/catalog.yml` likely needs intermediate datasets registered for the embedding outputs (parquet files under `data/04_feature/` and `data/07_model_output/`) before they land in DuckDB. Pattern: `state_emb: type: pandas.ParquetDataset filepath: data/04_feature/state_emb.parquet`. Add as you implement.

### Acceptance criteria

- `uv run kedro run --pipeline=embeddings` completes without exception (after Tier 1 has populated the DB).
- All five embedding columns non-null for every card.
- HNSW indices populated: `SELECT index_name FROM duckdb_indexes() WHERE table_name = 'cards';` returns 5 entries.
- `data/08_reporting/embeddings_manifest.json` written with model versions + card count.
- Spot-check: `retrieve_similar(card_id='venice-1500-maritime-trade', channel='semantic', k=5)` (when Tier 3 query tools land) returns sensible neighbours.
- New pytest `tests/pipelines/test_embeddings_e2e.py` runs end-to-end against an in-memory DuckDB seeded with 3–5 sample cards.

---

## Tier 3 — gates the multi-turn reasoning loop

**Independent of Tier 1/2 at the file level, but the bodies need a populated DuckDB to test.** Implementable in parallel with Tier 2 if you mock the DB for tests.

**Goal**: the Gemma 4 tool dispatcher has functional query tools so the reasoning loop can actually retrieve from the KG mid-thinking.

**Estimated size**: ~250 LOC across one file + tests.

### Files to implement

| File | Stubs | What goes in each function |
|---|---|---|
| `src/prime_radiant/tools/query.py` | 8 | See `CARD_TO_KG.md` §13.2. Each function takes the `ToolContext` (which carries the live DuckDB connection) and returns structured JSON. |

Per-function detail:

- `query_neighbors(card_id, hops=1, kind=None)` — SQL: select edges WHERE src=card_id OR dst=card_id, optionally filter by `kind` (the coupling kind enum), expand `hops` levels. Return list of CardSummary dicts.
- `query_by_property(predicate, value)` — find all cards holding `(card → predicate → :<value-slug>)` edge. Use the `nodes` table for the property URI + the `edges` table for the link.
- `causal_path(src_id, dst_id, max_hops=8)` — BFS over `edges` respecting `t_from ≤ t_to` ordering. Return list of PathStep `{card_id, year, edge_kind}` or `None` if unreachable.
- `cards_active_at(year, place=None, era=None)` — filter `cards WHERE (t_active_end IS NULL OR t_active_end >= year) AND t_active_start <= year`. Optional join on `:hasPlace` and `parent_machine` filters.
- `retrieve_similar(card_id, channel, k=5)` — DuckDB VSS `array_cosine_distance` query against the appropriate HNSW index. Channel ∈ `{semantic, state, triple, graph_now, graph_causal}`.
- `fetch_snapshot(card_id, year)` — `SELECT * FROM snapshots WHERE card_id = ? AND year_from <= ? ORDER BY year_from DESC LIMIT 1`. Return the JSON payload.
- `fetch_card_payload(card_id)` — `SELECT payload FROM cards WHERE id = ?`. Return the full Pydantic dump as a dict.
- `tools/dispatcher.py` — has 1 remaining stub; check what it is and fill in.

### Acceptance criteria

- All 8 query tools have unit tests against an in-memory DuckDB seeded with ~5 cards.
- The dispatcher can route a structured `query_neighbors` tool call end-to-end through `chat_with_tools` (mock the CF call but use the real dispatcher + tool implementation).
- Optional: an end-to-end smoke test that calls CF Gemma 4 with a real prompt and verifies the query tool gets invoked. Skip when no `CF_AI_TOKEN`.

---

## Tier 4 — gates `kedro run --pipeline=autoresearch`

**Depends on**: Tier 1 + Tier 2 + Tier 3 (uses everything).

**Goal**: training-data assembly via the holdout-and-predict loop. Largest tier by complexity; deferrable until v0.2.

**Estimated size**: ~700+ LOC + user-owned judge rubric design.

### What's needed

| Component | Spec section | Notes |
|---|---|---|
| `src/prime_radiant/pipelines/autoresearch/nodes.py` (6 stubs) | `CARD_TO_KG.md` §14.3 | The six pipeline-step bodies: `select_holdout`, `render_prompt_variants`, `run_inference_batch`, `expand_drafts`, `score_predictions`, `rank_variants`. |
| `src/prime_radiant/pipelines/autoresearch/assemble_training_data.py` (7 stubs) | Same | Legacy orchestrator from feat/drafter — re-evaluate whether to keep as a standalone Python entry point or fully merge into the Kedro nodes. |
| **Opus judge rubric** | `phase-4-TODO-reasoning/prompts/opus-prediction-judge.md` | **Drafted 2026-07-06 (v0.1, user-authorized).** Implement `score_predictions` to its §4 output contract; do not change weights/bands without a version bump (its §7). |
| Prompt variant mutator | §14.3 step 2 | LLM-edit pass (Claude Sonnet via Anthropic SDK) that takes a seed prompt and produces N variants. |
| `data/autoresearch/{run_id}/` artefact layout | §14.3 final block | Output JSONL files and the `best_prompt.txt` winner. |
| Conf entry for `params:autoresearch.*` (already referenced in `pipelines/autoresearch/pipeline.py`) | §14.3 | Add `pivot_year`, `k_variants`, `k_runs`, `seed_prompts`, `score_weights` to `conf/base/parameters.yml`. |

### Acceptance criteria

- `uv run kedro run --pipeline=autoresearch --params=autoresearch.pivot_year=2010,autoresearch.k_variants=3,autoresearch.k_runs=2` completes.
- Output written to `data/autoresearch/{run_id}/`: `prompt_variants.jsonl`, `predictions/`, `scores.jsonl`, `best_prompt.txt`, `manifest.json`.
- Top-quartile prompt outperforms baseline on the same held-out set when re-tested.
- Cost report: each full run is bounded (Sonnet for mutator + drafters, Opus for judge, CF for Gemma 4 inference).

### Rubric status (resolved 2026-07-06)

The judge rubric was user-owned and blocking; on 2026-07-06 the user authorized Claude (Fable 5) to draft it. v0.1 is at `phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`. Its §9 lists decision points awaiting user sign-off (dimension weights, timing bands, pivot year) — implement to the v0.1 spec now and absorb any §9 answers as a v0.2 bump. Its §6 calibration protocol MUST be executed at the first `select_holdout` run.

---

## Recommended dispatch pattern (post-2026-05-27)

Per the worktree rule in the project `CLAUDE.md`, every implementation subagent runs in its **own supacode worktree** (not a tab in the shared tree):

```sh
WT=$(supacode repo worktree-new --branch <feat-branch> --base main --name <folder>)
# Then inside that worktree:
supacode tab new -i 'claude --dangerously-skip-permissions "$(cat /tmp/pr-<name>-prompt.txt)"'
```

Sentinel-file completion: agent writes `DONE <branch>` to `/tmp/pr-<name>-DONE.txt`.

Suggested parallelism:

- **Tier 1 + Tier 2** can go to two parallel worktrees from main. Tier 2's tests need Tier 1's library primitives only at integration time — until merge, Tier 2 mocks the DB layer.
- **Tier 3** can run in parallel with Tier 1+2 (independent file scope: `tools/query.py` only).
- **Tier 4** should wait until 1+2+3 land + the user finalises the judge rubric.

---

## Anti-patterns to avoid

- **Don't** launch implementation subagents as tabs in the shared worktree. See the 2026-05-27 incident in `CLAUDE.md` and the `feedback-supacode-interactive-agents` memory.
- **Don't** modify the judge rubric's weights, bands, or hard-fails without a version bump (`opus-prediction-judge.md §7`) — autoresearch trajectory comparisons depend on judge stability.
- **Don't** bucket continuous values anywhere — preserve them losslessly as edge weights (§7).
- **Don't** silently auto-accept new authors/tools/commodities in `canonicalize.py`. Fail closed; require the operator to update the alias file.
- **Don't** modify `docs/CARD_TO_KG.md` to make implementation easier. The doc is the contract. If you find an ambiguity, append to `docs/CARD_TO_KG_QUESTIONS.md` and ask before changing the spec.

---

## Where to find things while implementing

| Need | File |
|---|---|
| Full DuckDB schema | `docs/CARD_TO_KG.md` §11 |
| Predicate vocabulary (RDF shred) | `docs/CARD_TO_KG.md` §2 |
| Node taxonomy | §3 |
| Edge taxonomy + strength_samples | §4 |
| Canonicalisation rules | §5 |
| IDF / high-cardinality handling | §6 |
| Continuous-value edge weights | §7 |
| Arrow-of-time invariants | §8.1 |
| `is_currently_active` + `currency_index` | §8.2–8.3 |
| Temporal random walks (CTDNE) | §8.4 |
| Four embedding channels | §9 |
| Cloudflare wire contract (verified) | §10 + `cf_workers.py` docstring |
| Kedro pipeline DAG | §12 |
| Tool families (17 tools) | §13 |
| Machine proposal lifecycle | §14 |
| Project layout | §15 |
| Open questions log | `docs/CARD_TO_KG_QUESTIONS.md` |
| Schema (Pydantic) | `src/prime_radiant/schema.py` |
| Validation invariants | `src/prime_radiant/kg/validate.py` |
| Currency derivation | `src/prime_radiant/kg/currency.py` |
| CF API client | `src/prime_radiant/cf_workers.py` |
| Tool schemas (JSON Schema per tool) | `src/prime_radiant/tools/schemas.py` |
| Tool dispatcher | `src/prime_radiant/tools/dispatcher.py` |
