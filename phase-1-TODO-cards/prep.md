# Phase 1 — Prep (stack validation + seed lists)

**Source**: extracted 2026-05-24 from `PHASE_0_HANDOFF.md` Part A (now in `archive/`). Originally framed as "Phase 0-independent prep" — moved to Phase 1 because validation work fails fast and the seed files feed Phase 1 bulk-gen.

**Audience**: future agent picking up Phase 1 (or any earlier prep window). These tasks are independent of schema pinning and can be done any time the local stack is in flight.

**Status**: partially started — `scripts/verify_stack.py` exists from earlier work. Verify what's done before re-running.

---

## Tasks

These are quick and worth front-loading because they fail fast if the local stack is broken:

### 1. DuckDB + VSS smoke test

Extend `scripts/verify_stack.py` (or write a new one) that:

- `INSTALL vss; LOAD vss;` in a fresh DuckDB
- Creates a table with three FLOAT[] columns sized 50, 64, 768 (placeholder embeddings for state_emb / graph_emb / semantic_emb)
- Inserts synthetic vectors
- Creates HNSW indices on each
- Runs a nearest-neighbor query against each
- Persists to a throwaway `.duckdb` file; confirms round-trip

### 2. llama.cpp + gemma3-embedding round-trip

Confirm `LLAMA_EMBEDDING_BIN` + `EMBEDDING_MODEL_PATH` (from `.env`) work end-to-end:
- Call the binary on a dummy string
- Get a 768d float vector
- Insert into DuckDB FLOAT[768]
- Retrieve, compare element-wise (no precision loss beyond float32)

### 3. Gemma 3 4B no-context prompt

Confirm `LLAMA_CPP_BIN` + `GEMMA_MODEL_PATH` produce coherent text. Bonus: test whether the model can emit primitive-grammar tag syntax (`<|machine|>`, `<|trace|>`) without few-shot priming. Just note the drift level — informs Phase 4 prompt design later.

### 4. Hand-curated seed files

Create:

- `seeds/mm_dawn_day.txt` — ~60–80 concept names per `MVP_PLAN.md` Phase 1 starter list
- `seeds/lm_dawn.txt` — ~40–60 LM-Dawn concept names (all `[EXTRAP]`)
- `seeds/instances.txt` — singularly load-bearing instances (Wikipedia is canonical; add others only with clear evidence per `RESEARCH_AUDIT_BRIEF.md` §6.1)

One concept per line; `#` comments allowed.

---

## Why this is in Phase 1 (not Phase 0)

The schema pin (Phase 0) doesn't depend on a working local stack — it's a markdown + Pydantic/RDF exercise. But the moment we hit Phase 1 (bulk card gen + DuckDB ingest) or Phase 2 (embeddings), every minute the stack is broken is a minute the bulk-gen pipeline is stalled. Running these checks early lets bugs surface before they block production work.

Per `MVP_PLAN.md` §6 ("First concrete action"), these were originally framed as wait-window prep during Phase −1 research. With Wave 7 still pending, this window is still open.
