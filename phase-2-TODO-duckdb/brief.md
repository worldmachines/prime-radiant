# Phase 2 — DuckDB + VSS + multi-view embeddings

**MVP phase**: 2 (per `MVP_PLAN.md` §2 "Phase 2 — DuckDB + VSS + multi-view embeddings")
**Position in plan**: BLOCKED on Phase 1 (cards must be loaded).
**Status**: TODO (skeleton; rename to `phase-2-DONE-duckdb/` when complete)
**Created**: 2026-05-24

---

## 1. Authoritative spec

`MVP_PLAN.md` §2 "Phase 2" is authoritative.

## 2. Three embedding pipelines (order matters)

1. **`semantic_emb`** (768d) — gemma3-embedding via `llama-cpp-python` over each card's `description`. Local-only. ~300 cards × ~250 tokens → <10 min on Apple Silicon.
2. **`state_emb`** (~50d) — deterministic: normalize each of the 23 Wave 0 state variables to [0,1] (per-variable ranges from `research/SYNTHESIS.md` v2 §3); concat with 3-element era one-hot + 3-element phase one-hot. Per snapshot, latest-snapshot per card stored on `cards` table.
3. **`graph_emb`** (~64d) — node2vec over the populated coupling graph. **Must run after all cards generated and edges resolved** (depends on Phase 1 edge-resolution pass).

## 3. DuckDB schema

Per `MVP_PLAN.md` §2 Phase 2: `cards` + `snapshots` + `edges` tables; three HNSW indices over the three embedding columns. Note: `payload` JSON column carries full Pydantic/RDF dump for round-trip.

## 4. Build-time analysis (audit gap 5)

State-variable orthogonality — empirical covariance of the 23 Wave 0 state variables across cards. Variables that always co-move add noise to state_emb. Candidates for PCA reduction OR dropping from state_emb (still kept in schema for human readability). Run **before finalizing state_emb dimensionality**.

## 5. Deliverables

- `prime_radiant/load.py` — DuckDB ingest + semantic_emb
- `prime_radiant/state_emb.py` — deterministic state_emb pipeline
- `prime_radiant/graph_emb.py` — node2vec graph_emb pipeline
- `data/prime_radiant.duckdb` populated with all 3 embeddings + HNSW indices
- State-variable orthogonality report

## 6. Prompts

Not LLM-driven; this is straight code. Likely no `prompts/` contents needed unless a dispatch sub-agent helps wire pipelines.

## 7. Boundaries

- Per `MVP_PLAN.md` §7.
- Don't fold state_emb dimensionality decisions into schema without orthogonality analysis first.
