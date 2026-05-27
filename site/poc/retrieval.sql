-- Prime Radiant PoC canonical hybrid retrieval SQL (POC_PLAN §5).
--
-- Loaded by:
--   - scripts/_serve_app.py (HTTP /api/retrieve — runs the SQL natively)
--   - scripts/local_demo.py (native DuckDB, single connection)
--   - scripts/bench_retrieval.py (native DuckDB)
--
-- The caller string-replaces `{S}` with its schema prefix; all current
-- callers use the empty string (single-DB form).
--
-- ARCHITECTURE DEVIATION FROM POC_PLAN [LOCKED]:
--   POC_PLAN §0 specified `ATTACH 'quack://localhost:9494' AS pr` with the
--   browser running duckdb-wasm + Quack. Discovered at Stage 1 implementation
--   that (a) Quack's ATTACH protocol surfaces tables but does NOT push down
--   server-side FTS/VSS function calls (`fts_main_cards.match_bm25` fails),
--   and (b) the working alternative — `quack_query('uri', '<sql>')` table
--   function — requires LOAD quack on the client, which duckdb-wasm doesn't
--   ship. Pivoted to a tiny same-process HTTP endpoint (`scripts/serve.sh`
--   serves both static site/ and POST /api/retrieve). Browser is now a thin
--   fetch() client; no duckdb-wasm. Stage 2: swap the URL for a CF Worker.
--
-- Named parameters:
--   $qvec  FLOAT[1536]  - user's query embedding
--   $qtext VARCHAR      - user's query text (for BM25)
--   $k     INTEGER      - final result count
--
-- Returns columns:
--   id, name, description, era, vss_rank, fts_rank, pgq_score,
--   rrf_score, final_score.
--
-- Stages:
--   1. vss_seeds : top-20 cards by HNSW cosine.
--   2. fts_seeds : top-20 cards by BM25 (NULL/zero filtered).
--   3. fused    : Reciprocal Rank Fusion of (1)+(2), k=60.
--   4. expand   : 1-hop edge neighborhood of seed cards' mentioned entities.
--   5. pgq_cards: cards re-surfaced through the expanded entity set.
--   6. final    : rrf_score (pgq_score returned for display only — see note).
--
-- Notes vs. POC_PLAN §5:
--   * Raw `edges` 1-hop expansion instead of duckpgq GRAPH_TABLE — the plan
--     explicitly allows the swap. duckpgq has no osx_arm64/1.5.3 build, and
--     Quack interop with session-scoped property graphs is unproven.
--   * pgq score does NOT contribute to final_score. Per POC_PLAN §13b's
--     decision rule, bench_retrieval.py showed hybrid+pgq under-performs
--     hybrid alone (r@10 0.73 vs 0.80) — pgq promotes graph-adjacent but
--     irrelevant cards. We still compute it so the UI can surface
--     "this card is graph-connected to your seeds" chips.

WITH
vss_ranked AS (
    SELECT
        id AS card_id,
        row_number() OVER (ORDER BY array_cosine_distance(embedding, CAST($qvec AS FLOAT[1536]))) AS rank
    FROM {S}embeddings
    QUALIFY rank <= 20
),
fts_scored AS (
    SELECT
        id AS card_id,
        fts_main_cards.match_bm25(id, $qtext) AS bm25
    FROM {S}cards
    WHERE fts_main_cards.match_bm25(id, $qtext) IS NOT NULL
),
fts_ranked AS (
    SELECT
        card_id,
        bm25,
        row_number() OVER (ORDER BY bm25 DESC) AS rank
    FROM fts_scored
    WHERE bm25 > 0
    QUALIFY rank <= 20
),
fused AS (
    SELECT
        card_id,
        SUM(1.0 / (60 + rank)) AS rrf_score,
        MAX(CASE WHEN src = 'vss' THEN rank END) AS vss_rank,
        MAX(CASE WHEN src = 'fts' THEN rank END) AS fts_rank
    FROM (
        SELECT card_id, rank, 'vss' AS src FROM vss_ranked
        UNION ALL
        SELECT card_id, rank, 'fts' AS src FROM fts_ranked
    )
    GROUP BY card_id
),
seed_entities AS (
    SELECT DISTINCT entity_id
    FROM {S}entities
    WHERE source_card_id IN (SELECT card_id FROM fused)
),
expanded_entities AS (
    SELECT object_id AS entity_id
    FROM {S}edges
    WHERE subject_id IN (SELECT entity_id FROM seed_entities)
    UNION
    SELECT subject_id AS entity_id
    FROM {S}edges
    WHERE object_id IN (SELECT entity_id FROM seed_entities)
),
pgq_cards AS (
    SELECT source_card_id AS card_id, COUNT(*) AS pgq_score
    FROM {S}entities
    WHERE entity_id IN (SELECT entity_id FROM expanded_entities)
    GROUP BY source_card_id
)
SELECT
    c.id,
    c.name,
    c.description,
    c.era,
    f.vss_rank,
    f.fts_rank,
    COALESCE(p.pgq_score, 0) AS pgq_score,
    f.rrf_score,
    -- pgq_score returned for UI display, NOT used for ranking (see header note).
    f.rrf_score AS final_score
FROM fused f
JOIN {S}cards c ON c.id = f.card_id
LEFT JOIN pgq_cards p ON p.card_id = f.card_id
ORDER BY final_score DESC
LIMIT $k;
