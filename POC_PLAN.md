# Prime Radiant PoC — DuckDB + OpenAI + Cloudflare

**Branch:** `poc/duckdb-cf-demo`
**Created:** 2026-05-26
**Purpose:** Validate the "thinking with machine primitives" idea on the current 234-card corpus, with a deployable demo on Cloudflare, before investing in the full HippoRAG + local-llama stack from `MVP_PLAN.md`.

This document is the **single source of truth for the PoC build**. A fresh session should be able to execute it end to end without re-deliberating architecture decisions. Decisions already made are flagged **[LOCKED]**; deferred questions are flagged **[OPEN]**.

---

## 0. The one-sentence summary

A static page on `site/poc/` loads a lightweight DuckDB-Wasm in the user's browser, which `ATTACH 'quack://…'`-es to a native DuckDB instance (local → tunneled → eventually CF Container) that has **VSS (HNSW) + FTS (BM25) + duckpgq (property graph + PageRank) + json/parquet** loaded — so hybrid vector+keyword retrieval and graph expansion all happen server-side with full extension power; the browser only assembles the retrieved subgraph and posts {query, retrieved} to a Cloudflare Pages Function that streams `gpt-4o-mini` back with inline primitive-grammar tokens (`<|machine|>`, `<|coupling|>`, …) highlighted in the UI.

---

## 1. What we are validating

The **load-bearing hypothesis** of Prime Radiant is *"a small LLM, prompted with the primitive grammar and given retrieved cards, will emit coherent inline primitive tokens that ground its reasoning in the card corpus."* The full MVP plan invests heavily in local llama.cpp + HippoRAG + DuckDB+VSS before that hypothesis is tested. The PoC tests it cheaply.

**Success criteria (eyeball, not metric):**
1. Given a query like *"How does Amsterdam 1650 couple to Venice 1500?"*, the system retrieves 5-10 relevant cards.
2. The OpenAI response uses `<|machine|>`/`<|coupling|>`/`<|signal|>`/`<|stress|>`/`<|transition|>` tokens that reference cards by ID, not by hallucinated names.
3. The retrieved cards in the response are correctly cited (no fabricated cards).
4. A query in Calvino-story mode produces a narrative whose causal moves correspond to actual edges in the retrieved subgraph.

**Non-goals for the PoC:** full HippoRAG, PPR, local-only inference, formal eval. Those come back in Phase 2-4 of `MVP_PLAN.md` if the PoC succeeds.

---

## 2. Architecture **[LOCKED]**

```
                              browser
   ┌────────────────────────────────────────────────────────────┐
   │  site/poc/index.html                                        │
   │  ├── duckdb-wasm (lightweight; from jsdelivr CDN)           │
   │  ├── INSTALL quack; LOAD quack;                             │
   │  ├── CREATE SECRET (TYPE quack, TOKEN 'demo-token');        │
   │  ├── ATTACH 'quack://<env-host>:9494' AS pr;                │
   │  ├── POST query text → /api/embed → 1536-dim vector         │
   │  ├── SQL on pr.* uses server-side extensions:               │
   │  │     • VSS HNSW: top-K seed cards by embedding cosine     │
   │  │     • FTS BM25: top-K seed cards by keyword match        │
   │  │     • Reciprocal Rank Fusion (SQL CTE) merges seeds      │
   │  │     • duckpgq pagerank() or 2-hop traversal expands      │
   │  │       to neighbors via entity-graph                      │
   │  └── POST {query, mode, retrieved[]} → /api/llm             │
   └──────────────┬─────────────────────────┬───────────────────┘
                  │                         │
                  ▼                         ▼
   ┌─────────────────────────┐   ┌────────────────────────────────┐
   │ Quack server            │   │ Pages Functions                │
   │ native DuckDB v1.5.3+   │   │ /api/embed → OpenAI embeddings │
   │ extensions loaded:      │   │ /api/llm   → gpt-4o-mini (SSE) │
   │   vss, fts, duckpgq,    │   │ uses OPENAI_API_KEY secret     │
   │   json, parquet, icu    │   └────────────────┬───────────────┘
   │ tables:                 │                    │
   │   cards (FTS index)     │                    ▼
   │   embeddings (HNSW)     │                  OpenAI
   │   entities (HNSW)       │
   │   edges (pgq graph)     │
   │ hosted: dev=localhost,  │
   │   demo=cloudflared      │
   │   tunnel, prod=CF       │
   │   Container             │
   └─────────────────────────┘
```

**Why this shape:** the user explicitly asked to take *maximum* advantage of DuckDB extension affordances. Browser DuckDB-Wasm cannot load VSS, FTS, or duckpgq (not in the default bundle, no runtime extension loading in WASM is limited to a small whitelist). Quack solves this cleanly: the heavy DB lives where it can load anything, the browser is a thin Quack client. Same SQL across dev/demo/prod — no dual retrieval implementation to maintain.

**Three deployment configurations, same code [LOCKED]:**

| Config | Quack host | Use case |
|---|---|---|
| `dev` | `localhost:9494` (your laptop) | Local development; browser at `localhost:8788` (`wrangler pages dev`) |
| `demo` | `quack.<tunnel>.trycloudflare.com` via `cloudflared` | Shareable preview demos while laptop is running |
| `prod` | `quack.<your-domain>` → CF Container | Always-on public demo |

The browser app reads `QUACK_HOST` from a `<meta>` tag injected at build time (or from `BUILD_INFO.json`). Switching configs = redeploy Pages with a different env var. **Stage 1 ships dev + demo. Prod (CF Container) is Stage 2.**

**Deploy target for the static site + Functions [LOCKED]:** Cloudflare Pages (auto-deploys from repo on push).

**Embedding model [LOCKED]:** `text-embedding-3-small` (1536 dims). Computed **offline** for cards via the **OpenAI Batch API** (50% discount, ≤24h SLA; for 485 cards in a single request, real turnaround is typically minutes). Query-time embedding for the user's query goes through the non-batch API via `/api/embed` (latency-sensitive). Re-embedded only when card content changes.

**Reasoning model [LOCKED for PoC]:** `gpt-4o-mini`. Held in a single `POC_MODEL` constant for one-line swap.

**Retrieval algorithm [LOCKED]:** hybrid VSS+FTS with graph expansion.

1. **Seed by vector:** `SELECT card_id FROM embeddings ORDER BY array_distance(embedding, $qvec, 'cosine') LIMIT 20` over the HNSW index (VSS extension).
2. **Seed by keyword:** `SELECT card_id FROM cards WHERE fts_main_cards.match_bm25(card_id, $qtext) > 0 ORDER BY 2 DESC LIMIT 20` (FTS extension).
3. **Fuse:** Reciprocal Rank Fusion combines (1) and (2) into a single ranked list of ~30 candidate cards.
4. **Graph expand (duckpgq):** seed entities are cards' top mentioned entities; `CALL pagerank(graph_name => 'card_graph', personalization => seeds)` (or 2-hop neighborhood query in PGQ MATCH syntax) produces 5-10 additional cards reachable from seeds. Add to candidates.
5. **Final select:** top-10 cards by fused score, with rationale columns showing which signal(s) surfaced each.

This single SQL pipeline runs against `pr.*` over Quack, so the browser sees one result set.

**Triple extraction [LOCKED, Stage 1]:** for the entity graph, run gpt-4o-mini in Batch mode over all 485 cards with an OpenIE prompt: *"Extract (subject_entity, predicate, object_entity) triples …"*. Yields `entities.parquet` + `edges.parquet` (with source_card_id provenance). One-time cost ~$0.12 in batch. Re-run only when cards change.

---

## 3. Repository layout (what the PoC adds)

```
prime-radiant/
├── scripts/
│   ├── build_poc_data.py        # NEW: cards/*.yaml → parquet + OpenAI embeddings (Batch API)
│   ├── extract_triples.py       # NEW: cards → (entity, predicate, entity) triples via gpt-4o-mini Batch
│   ├── build_duckdb.py          # NEW: parquet → prime_radiant_poc.duckdb with HNSW + FTS + pgq
│   ├── serve_quack.sh           # NEW: starts native DuckDB with quack_serve on :9494
│   ├── bench_retrieval.py       # NEW: benchmarks plain SQL vs VSS vs FTS vs hybrid vs +pgq
│   ├── bench_quack_overhead.py  # NEW: native vs quack round-trip latency
│   └── local_demo.py            # NEW: end-to-end CLI demo (no browser) for fast iteration
├── data/
│   ├── cards/                   # existing yaml sources
│   └── poc/                     # NEW: gitignored built artifacts
│       ├── cards.parquet
│       ├── embeddings.parquet
│       ├── entities.parquet
│       ├── edges.parquet
│       ├── prime_radiant_poc.duckdb   # native DB with HNSW + FTS + pgq materialized
│       └── BUILD_INFO.json
├── tests/
│   └── gold_queries.yaml        # NEW: hand-picked queries with expected top-K cards (recall eval)
├── site/
│   ├── poc/                     # NEW: the demo page
│   │   ├── index.html
│   │   ├── app.js               # duckdb-wasm + Quack client + UI
│   │   ├── retrieval.sql        # NEW: the canonical hybrid+graph SQL, loaded by app.js
│   │   ├── prompts.js           # primitive-grammar system prompts
│   │   └── config.js            # NEW: reads QUACK_HOST from build-injected meta
│   └── functions/               # NEW: Cloudflare Pages Functions
│       └── api/
│           ├── embed.js         # OpenAI embeddings proxy (query-time)
│           └── llm.js           # OpenAI chat completions streaming proxy
├── POC_PLAN.md                  # THIS FILE
└── .env.example                 # UPDATE: add OPENAI_API_KEY, QUACK_HOST, QUACK_TOKEN
```

**Why `data/poc/` and not `site/poc/data/`:** the browser never fetches parquet directly anymore — it goes through Quack. The parquet + duckdb files are workspace artifacts for the Quack server (which lives on the laptop/tunnel/container, not in the static `site/`). `data/poc/` is gitignored; `scripts/build_poc_data.py` regenerates it.

**No Pages build step for the PoC.** The browser does not need the parquet files at deploy time; it talks to Quack at runtime. `site/poc/` is shipped as static files, full stop. The build runs locally (`uv run scripts/build_poc_data.py && uv run scripts/build_duckdb.py`), and the resulting `prime_radiant_poc.duckdb` is served via Quack from whichever host config is active.

---

## 4. The Machine Card → DuckDB pipeline **[LOCKED]**

Three scripts, run in sequence. All use **OpenAI Batch API** (50% discount, async).

### 4a. `scripts/build_poc_data.py` — yaml → parquet + embeddings (Batch)

```python
# pseudocode — fresh session implements (~120 lines)
def main():
    cards = [normalize_card(load_yaml(p)) for p in glob("data/cards/*.yaml")]

    embed_inputs = [f"{c['name']}. {c['description']}" for c in cards]

    # Idempotency: hash each input; reuse prior embedding if hash matches BUILD_INFO.
    new_inputs, reuse = split_changed_inputs(embed_inputs, BUILD_INFO_PATH)

    # Submit Batch job (50% off). Polls every 30s; typical turnaround minutes, SLA 24h.
    batch_id = openai.batches.create(
        input_file = upload_jsonl(new_inputs, "/v1/embeddings",
                                  body_template={"model":"text-embedding-3-small"}),
        endpoint = "/v1/embeddings",
        completion_window = "24h",
    ).id
    poll_until_complete(batch_id)
    new_embeds = parse_batch_output(openai.batches.retrieve(batch_id))

    embeds = merge(reuse, new_embeds)            # 1536-dim arrays

    write_parquet(cards,  "data/poc/cards.parquet")
    write_parquet(embeds, "data/poc/embeddings.parquet")   # id, embedding LIST<FLOAT>[1536]
    write_build_info(...)
```

**Cost:** 485 × ~1500 tokens × $0.01/M (Batch) = **~$0.0075**. Trivial.

### 4b. `scripts/extract_triples.py` — cards → entities + edges (Batch)

```python
# pseudocode (~150 lines)
PROMPT = """Extract (subject_entity, predicate, object_entity) triples from this Machine Card.
Entities must be canonical names (use the form "Amsterdam Wisselbank (1609)", not "the bank").
Predicates are 1-3 word verb phrases ("clears", "extracts attention from", "succeeds").
Output strict JSON list. Max 12 triples per card. Skip if no clear factual relation.
CARD: {card_yaml}"""

# Batch all 485 cards through gpt-4o-mini.
# Output: triples.parquet (source_card_id, subject, predicate, object)
# Derive: entities.parquet (entity_id, name, embedding via Batch embed of name)
#         edges.parquet (subject_id, predicate, object_id, source_card_id)
```

**Cost:** 485 × ~1500 in + ~500 out × Batch rates = **~$0.12**. One-time.

### 4c. `scripts/build_duckdb.py` — parquet → loaded DuckDB

```python
# pseudocode (~80 lines)
con = duckdb.connect("data/poc/prime_radiant_poc.duckdb")

con.sql("INSTALL vss; LOAD vss;")
con.sql("INSTALL fts; LOAD fts;")
con.sql("INSTALL duckpgq FROM community; LOAD duckpgq;")
con.sql("INSTALL quack; LOAD quack;")  # bundled core extension as of v1.5.3

# Materialize tables from parquet
con.sql("CREATE TABLE cards AS SELECT * FROM 'data/poc/cards.parquet'")
con.sql("""CREATE TABLE embeddings AS
           SELECT id, embedding::FLOAT[1536] AS embedding
           FROM 'data/poc/embeddings.parquet'""")
con.sql("CREATE TABLE entities AS SELECT * FROM 'data/poc/entities.parquet'")
con.sql("CREATE TABLE edges    AS SELECT * FROM 'data/poc/edges.parquet'")

# HNSW vector index over card embeddings
con.sql("CREATE INDEX cards_hnsw ON embeddings USING HNSW (embedding) WITH (metric='cosine')")
con.sql("""CREATE TABLE entity_embeddings AS
           SELECT entity_id, embedding::FLOAT[1536] FROM 'data/poc/entity_embeddings.parquet'""")
con.sql("CREATE INDEX entities_hnsw ON entity_embeddings USING HNSW (embedding) WITH (metric='cosine')")

# FTS BM25 index over card text
con.sql("PRAGMA create_fts_index('cards', 'id', 'name', 'description')")

# duckpgq property graph
con.sql("""CREATE PROPERTY GRAPH card_graph
           VERTEX TABLES (entities LABEL entity)
           EDGE TABLES (edges SOURCE KEY (subject_id) REFERENCES entities (entity_id)
                              DESTINATION KEY (object_id) REFERENCES entities (entity_id)
                              LABEL relates)""")

con.close()
```

**Idempotent.** Re-run anytime; HNSW + FTS indexes are persisted to the .duckdb file.

---

## 5. The browser app **[LOCKED shape]**

`site/poc/app.js` does:

1. On page load, import duckdb-wasm from jsDelivr (`@duckdb/duckdb-wasm@latest`).
2. Initialize duckdb-wasm with the default `mvp` bundle (lightweight; we are not loading server-side extensions in the browser).
3. Load the Quack extension into duckdb-wasm:
   ```sql
   INSTALL quack; LOAD quack;
   CREATE SECRET (TYPE quack, TOKEN '${QUACK_TOKEN}');
   ATTACH 'quack://${QUACK_HOST}:9494' AS pr;
   ```
   `QUACK_HOST` and `QUACK_TOKEN` come from `site/poc/config.js`, which is generated at build time from env vars.
4. Load the canonical retrieval SQL once from `site/poc/retrieval.sql` (a single parameterized prepared statement that does VSS seed + FTS seed + RRF + pgq expand — all executed server-side on the native DuckDB via Quack).
5. On user query submit:
   a. POST query text to `/api/embed` (Pages Function — see §7) to get a 1536-dim vector.
   b. Bind `$qvec` and `$qtext` into the prepared statement, execute against `pr.*` — single round-trip over Quack returns the top-10 cards with score breakdown (vss_rank, fts_rank, pgq_rank).
   c. POST `{query, mode, retrieved}` to `/api/llm`.
   d. Stream the SSE response, tokenizing primitives as they arrive.

**The canonical retrieval SQL [LOCKED] — `site/poc/retrieval.sql`:**

```sql
-- Parameters: $qvec FLOAT[1536], $qtext VARCHAR, $k INT DEFAULT 10
WITH
vss_seeds AS (
  SELECT id AS card_id,
         row_number() OVER (ORDER BY array_distance(embedding, $qvec, 'cosine')) AS rank
  FROM pr.embeddings ORDER BY rank LIMIT 20
),
fts_seeds AS (
  SELECT id AS card_id,
         row_number() OVER (ORDER BY fts_main_cards.match_bm25(id, $qtext) DESC) AS rank
  FROM pr.cards
  WHERE fts_main_cards.match_bm25(id, $qtext) > 0
  LIMIT 20
),
fused AS (
  SELECT card_id, SUM(1.0 / (60 + rank)) AS rrf_score
  FROM (SELECT * FROM vss_seeds UNION ALL SELECT * FROM fts_seeds)
  GROUP BY card_id
),
pgq_expand AS (
  -- entities mentioned by seed cards become PPR personalization vector
  SELECT * FROM GRAPH_TABLE (pr.card_graph
    MATCH (a:entity)-[r:relates]->(b:entity)
    WHERE a.entity_id IN (SELECT entity_id FROM pr.entities
                          WHERE source_card_id IN (SELECT card_id FROM fused))
    COLUMNS (b.entity_id AS expanded_entity)
  )
),
pgq_cards AS (
  SELECT source_card_id AS card_id, COUNT(*) AS pgq_score
  FROM pr.entities
  WHERE entity_id IN (SELECT expanded_entity FROM pgq_expand)
  GROUP BY source_card_id
)
SELECT c.id, c.name, c.description, c.era,
       f.rrf_score, COALESCE(p.pgq_score, 0) AS pgq_score,
       f.rrf_score + 0.1 * COALESCE(p.pgq_score, 0) AS final_score
FROM fused f
JOIN pr.cards c ON c.id = f.card_id
LEFT JOIN pgq_cards p ON p.card_id = f.card_id
ORDER BY final_score DESC
LIMIT $k;
```

Exact pgq syntax may need adjustment based on duckpgq's current MATCH dialect — the bench script (§13) is where we validate the exact form. If duckpgq `pagerank()` proves easier than MATCH, swap; either works.

**UI [LOCKED minimum]:** single textarea for query, two-button mode switch (Query / Story), main panel for streamed response, side panel listing retrieved cards with the three score columns (VSS / FTS / pgq) shown — so the user can *see* which extensions are contributing to which retrievals. Links to existing `phase-1/cards/<slug>.html`. Use existing `site/styles.css` tokens.

**Primitive token highlighting [LOCKED]:** regex post-process wraps `<|machine|>{id}`, `<|coupling|>{…}`, etc. in `<span class="prim prim-machine">…</span>` with style in `site/styles.css`.

---

## 6. Cloudflare Pages configuration **[LOCKED]**

The existing repo deploys to Cloudflare Pages via repo-pull (confirmed: no `wrangler.toml`, no `_redirects`, no `functions/` — the site is published as static files from `site/`).

No build command is required (the parquet/duckdb artifacts are NOT in the deployed site; they live with the Quack server). Pages just serves `site/` static + runs `site/functions/*`.

Pages env vars / secrets (set in Cloudflare dashboard, *Settings → Environment variables → Production*):

| Name | Type | Used by |
|---|---|---|
| `OPENAI_API_KEY` | secret | `/api/embed`, `/api/llm` |
| `QUACK_HOST` | env var (plain) | injected into `site/poc/config.js` at build via a tiny prepublish script, or read at runtime by a Pages Function that serves `/poc/config.js` |
| `QUACK_TOKEN` | secret | same as above |

`.env` already contains `CF_SECRET_OPENAI_API_KEY_NAME` — this PoC **standardizes the Cloudflare-side secret name to `OPENAI_API_KEY`** to match conventional Workers code. Fresh session should:
1. Read `CF_SECRET_OPENAI_API_KEY_NAME` from `.env` to know which existing CF secret holds the key.
2. Re-bind that same key value under the name `OPENAI_API_KEY` in the Pages project. (Cleaner than parameterizing the Function code.)

**Important: `QUACK_TOKEN` is visible to the browser by design.** It's a soft auth (rate-limiting handle), not a strong secret. Treat the Quack server as semi-public. Stage 2 hardening (§8) adds proper auth via a Worker reverse-proxy that strips writes and validates origin.

---

## 7. The Pages Functions **[LOCKED]**

Two functions, both ~30-50 lines.

### `site/functions/api/embed.js`

```js
// POST /api/embed { text: string } → { embedding: number[] }
export async function onRequestPost({ request, env }) {
  const { text } = await request.json();
  const r = await fetch("https://api.openai.com/v1/embeddings", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: "text-embedding-3-small",
      input: text,
    }),
  });
  const data = await r.json();
  return Response.json({ embedding: data.data[0].embedding });
}
```

### `site/functions/api/llm.js`

```js
// POST /api/llm { query, mode: "query"|"story", retrieved: Card[] } → SSE stream
import { SYSTEM_PROMPT_QUERY, SYSTEM_PROMPT_STORY } from "../../poc/prompts.js";
// (or inline — Functions can import from site if Pages build resolves it; if not, duplicate)

export async function onRequestPost({ request, env }) {
  const { query, mode, retrieved } = await request.json();
  const system = mode === "story" ? SYSTEM_PROMPT_STORY : SYSTEM_PROMPT_QUERY;
  const user = formatUserPrompt(query, retrieved);  // includes card IDs + descriptions

  const r = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: "gpt-4o-mini",                    // POC_MODEL
      messages: [
        { role: "system", content: system },
        { role: "user", content: user },
      ],
      stream: true,
      temperature: 0.4,
    }),
  });

  // Pipe SSE straight through — OpenAI's SSE format is what we want on the client too.
  return new Response(r.body, {
    headers: {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
    },
  });
}
```

**System prompt for Query mode [LOCKED — taken verbatim from MVP_PLAN.md §4]:** copy the system prompt block from `MVP_PLAN.md` lines containing the primitive grammar. Place in `site/poc/prompts.js` as a single exported string. Do **not** improvise — the primitive grammar table is the artifact being validated and must match the spec.

**System prompt for Story mode:** same grammar, but instructs Calvino-style narrative tone constrained by retrieved cards. The MVP_PLAN may not yet have a Story-mode prompt finalized; if so, mark `SYSTEM_PROMPT_STORY` as a TODO and ship Query-mode first.

---

## 8. Stage 2 — production hardening **[DEFERRED, documented]**

Stage 1 already uses VSS + FTS + duckpgq + Quack. Stage 2 is **not new features** — it is **moving the Quack server off the laptop and locking down access**.

### 8a. Cloudflare Container for the Quack server

Replace `serve_quack.sh` on the laptop with a CF Container running the same DuckDB binary. Image is small: Alpine + DuckDB v1.5.3+ + the four extensions + the `prime_radiant_poc.duckdb` file. Roughly 80MB. Wrangler config binds the container to a Worker route. The `QUACK_HOST` env var swaps from the cloudflared tunnel to the container's public URL.

**Trigger to do this:** demo usage outgrows the laptop being on, OR the user wants a public demo URL that survives restarts.

### 8b. Worker reverse-proxy for Quack

Currently the browser holds `QUACK_TOKEN` and any client can read/write. Stage 2 fronts Quack with a Worker that:

1. Validates `Origin` and a Turnstile token before forwarding.
2. Strips non-SELECT statements at the Quack-protocol layer (or runs the container DB in read-only mode — simpler).
3. Rate-limits per-IP with a Durable Object counter.

After this, the Worker holds the real Quack token; the browser holds a per-session ticket. Documented in CF docs as "Securing Quack with a Reverse Proxy" — we follow that pattern.

### 8c. Embeddings → custom Worker AI (optional, cheaper)

Cloudflare Workers AI ships embedding models (e.g. `@cf/baai/bge-base-en-v1.5`, 768 dim). Free up to a daily quota. If the embedding budget ever becomes a concern (it will not at PoC scale, but might at the Liveness Machine demo scale), swap `/api/embed` to use Workers AI and re-embed the corpus with a Workers AI model. Dimension change = re-build embeddings + HNSW index.

### 8d. Switch reasoning model

`POC_MODEL = "gpt-4o-mini"` is fine for the PoC. If/when we want to demonstrate the **local-llama endgame** from `MVP_PLAN.md`, swap `/api/llm` for a route that calls a llama.cpp server (could even be another CF Container running Gemma 3 4B GGUF). Same SSE contract — only the upstream changes.

### 8e. What is **explicitly not** in Stage 2

- @ducklings/workers (Worker-side DuckDB-Wasm). Documented earlier but superseded by the Quack-server design; we now own a full DuckDB.
- Migrating retrieval into the Worker. The whole point of Quack is to keep retrieval in DuckDB. Don't reinvent.
- Local llama in the PoC path. That belongs in `MVP_PLAN.md` Phase 2, post-validation.

---

## 9. Setup commands (run in order)

Fresh session, after `git checkout poc/duckdb-cf-demo`:

```sh
# === Phase A: native DuckDB stack on the laptop ===

# 1. Python deps — add the few new packages
uv add openai pyarrow duckdb             # pyyaml already present
uv sync

# 2. .env: confirm OPENAI_API_KEY is set locally (build scripts need it).
#    If only CF_SECRET_OPENAI_API_KEY_NAME is set, copy that key's value into OPENAI_API_KEY too.

# 3. Build parquet artifacts (Batch API; will poll OpenAI for a few minutes)
uv run python scripts/build_poc_data.py
uv run python scripts/extract_triples.py
uv run python scripts/build_duckdb.py
ls -lh data/poc/                         # cards/embeddings/entities/edges parquet + .duckdb

# 4. Sanity-check the loaded DuckDB by hand
duckdb data/poc/prime_radiant_poc.duckdb -c "SELECT count(*) FROM cards; SELECT count(*) FROM edges;"

# === Phase B: local Quack server + local demo (NO BROWSER YET) ===

# 5. Start the Quack server
bash scripts/serve_quack.sh              # starts native DuckDB with CALL quack_serve('quack:localhost', token='demo-token')
# Leave running in this terminal.

# 6. In another terminal, run the CLI demo to validate end-to-end before any browser work
uv run python scripts/local_demo.py "How did Venice 1500 couple to Antwerp 1585?"
# Connects to localhost:9494 via Quack from a Python duckdb client, runs retrieval SQL,
# calls OpenAI, prints colored primitive-grammar output. ~3-5s total.

# === Phase C: local benchmark ===

# 7. Run the retrieval benchmark to see what each extension contributes
uv run python scripts/bench_retrieval.py
# Outputs data/poc/BENCH_RESULTS.md with mode × {p50_ms, p99_ms, recall@5, recall@10}

# 8. Measure Quack overhead vs native
uv run python scripts/bench_quack_overhead.py
# Outputs the wire-protocol cost in ms for typical queries.

# === Phase D: browser + Pages Functions, still local ===

# 9. Configure local browser → local Quack
echo "QUACK_HOST=localhost" >> .env
echo "QUACK_TOKEN=demo-token" >> .env

# 10. Preview with wrangler (already authed)
wrangler pages dev site --compatibility-date=2026-05-01
# Demo at http://localhost:8788/poc/

# === Phase E: shareable preview via cloudflared tunnel ===

# 11. In another terminal, tunnel the local Quack server
cloudflared tunnel --url http://localhost:9494
# Note the printed URL, e.g. https://abc-xyz.trycloudflare.com

# 12. Set Pages env vars in the Cloudflare dashboard:
#       OPENAI_API_KEY = <secret>
#       QUACK_HOST     = abc-xyz.trycloudflare.com
#       QUACK_TOKEN    = demo-token
# Then deploy:
git push -u origin poc/duckdb-cf-demo
# Pages auto-deploys preview at poc-duckdb-cf-demo.<project>.pages.dev

# 13. Smoke test deployed:
curl -X POST https://<preview-url>/api/embed \
  -H 'content-type: application/json' \
  -d '{"text":"Amsterdam global city hub"}' | jq '.embedding | length'
# expect: 1536
```

---

## 10. Validation gate before declaring PoC success

Two layers: quantitative (from §13 benchmark) + qualitative (eyeball). Record everything in `POC_RESULTS.md` on the branch.

**Quantitative gate** (from `data/poc/BENCH_RESULTS.md`):
1. Best retrieval mode achieves **recall@10 ≥ 0.7** on the `must_appear_in_top_10` set in `tests/gold_queries.yaml`.
2. Best retrieval mode achieves **recall@5 ≥ 0.5** on the same set.
3. Server-side retrieval latency p99 < 50ms (native), < 200ms (over Quack).

**Qualitative gate** (from deployed preview, in an incognito window):
4. **Cold load:** duckdb-wasm + Quack handshake finish in < 5s on broadband. Record load time.
5. **Primitive emission** for 5 hand-tested queries: ≥ 3 distinct primitive types used per response; ≥ 80% of `<|machine|>` references resolve to a card ID present in the retrieved-cards list (no hallucinated cards).
6. **End-to-end latency:** time from query submit to first streamed token < 2s. Total time to complete response < 15s.
7. **Cost:** OpenAI dashboard spend after 20 test queries < $0.10.

**If all pass:** primitives-grammar hypothesis is validated. Either move to Stage 2 hardening (§8) or return to `MVP_PLAN.md` Phase 2 (local llama) with confidence.

**If quantitative fails but qualitative passes:** retrieval is mediocre but the LLM compensates. Tune the hybrid weights / pgq influence in `retrieval.sql` before declaring victory.

**If qualitative fails (hallucinated cards, no primitives emitted, garbled output):** that is the load-bearing finding. Document in `POC_RESULTS.md` exactly what failed and which prompt variants were tried. **Do not** prompt-engineer for more than 2-3 iterations — the point of the PoC is to learn, not to force a pass.

---

## 11. Open questions for the user **[OPEN]**

These do **not** block Stage 1 execution. Resolve before Stage 2:

1. **Demo deploy config.** Which is the target for the first shareable URL — `dev` (you only), `demo` (cloudflared tunnel from laptop), or jump straight to `prod` (CF Container)? Recommendation: `dev` while iterating, `demo` for first stakeholder share. Prod only after Stage 1 validates.
2. **Public vs. gated demo URL.** At ~$0.005/query × gpt-4o-mini, abuse cost is bounded but nonzero. Recommend Cloudflare Turnstile or a header-check on the Pages Functions for any public URL.
3. **Card selection.** Use all 234 cards, or curate ~50 cross-era exemplars? Recommendation: all 234. Total OpenAI cost for cards + triples ~ $0.13 in Batch. Broader corpus = more honest retrieval signal.
4. **Domain.** Where does the demo live — same domain as existing `site/` (the current Pages project), a subdomain, or a separate Pages project? Affects DNS + which Pages project holds the env vars.
5. **Stage 2 trigger.** What threshold of Stage-1 success commits us to Stage 2 (CF Container hardening) vs. returning to `MVP_PLAN.md` Phase 2 (local llama)? Worth deciding *before* validation, to avoid sunk-cost continuation in either direction.

---

## 12. Decision log (so a fresh session does not re-litigate)

- **Why Quack from day one?** User explicitly asked to take maximum advantage of DuckDB extension affordances. Browser DuckDB-Wasm cannot load VSS, FTS, or duckpgq. Quack lets the browser stay thin while the heavy DB runs anywhere it can load anything. Same SQL across dev/demo/prod. The "is this overkill at 485 cards" concern is real but the user has accepted it consciously.
- **Why not HippoRAG-the-library?** Python-heavy framework. We reproduce its three load-bearing ideas (OpenIE triple extraction, embedding-based entity linking, PageRank-style multi-hop expansion) directly in DuckDB + duckpgq. Cheaper, faster, plays well with everything else.
- **Why not local llama.cpp now?** That's `MVP_PLAN.md` Phase 2-4 endgame. The PoC tests whether the *interaction shape* (primitive grammar + retrieved cards) works at all. Swapping `gpt-4o-mini` for a local 4B model later is a one-route change.
- **Why Batch API for embeddings + triples?** 50% off. The build script is offline, so the ≤24h SLA is irrelevant (real turnaround is minutes for small jobs). Query-time embedding still uses the non-batch API at `/api/embed`.
- **Why Pages over Workers Sites?** Pages already auto-deploys this repo. No new wrangler setup.
- **Why cloudflared tunnel for `demo` config?** Lets us share a public URL without standing up a CF Container yet. Tunnel runs while the laptop is on — acceptable for stakeholder reviews, not for unsupervised public use.
- **Why is Quack OK in beta for this PoC?** It's stable enough for prototyping (DuckDB team explicitly endorses this use). Stable release lands with DuckDB v2.0 in Sept 2026. The PoC is internal-validation, not a paid product.
- **Why is `QUACK_TOKEN` in the browser?** It's a rate-limiting handle, not a real secret. Stage 2's Worker reverse-proxy moves the real token server-side and issues per-session tickets.

---

## 13. Local benchmark + Quack experiment **[REQUIRED before deploy]**

This section produces empirical data that informs (a) whether the extensions actually help at this scale, (b) the Quack round-trip cost, and (c) whether retrieval quality is good enough for the LLM step to matter.

### 13a. `tests/gold_queries.yaml`

Hand-crafted 10-15 query → expected-top-K pairs. Example:

```yaml
- query: "How did Venice 1500 couple to Antwerp 1585 in Braudel's world-economy succession?"
  must_appear_in_top_10:
    - place:venice-1500
    - place:antwerp-1500-1568
    - machine:bills-of-exchange-1300s
  should_appear_in_top_10:
    - place:amsterdam-1650
- query: "What signals predicted the decline of the Bell System?"
  must_appear_in_top_10:
    - machine:bell-system-att-1876
  should_appear_in_top_10:
    - machine:apple-device-services-complex-1984
```

Authoring takes ~30 min and is throw-away if Stage 1 succeeds. Worth the investment.

### 13b. `scripts/bench_retrieval.py`

Loads `tests/gold_queries.yaml`, runs each query through 5 retrieval modes against `prime_radiant_poc.duckdb`:

| Mode | What it does |
|---|---|
| `plain` | Brute-force `array_distance(embedding, $qvec, 'cosine')` — no HNSW |
| `vss` | Same metric, but using HNSW index |
| `fts` | BM25 only |
| `hybrid` | VSS+FTS via Reciprocal Rank Fusion |
| `hybrid+pgq` | The full pipeline from §5 (canonical retrieval SQL) |

For each (query, mode) pair, records: latency (ms), top-10 card IDs, recall@5, recall@10. Writes `data/poc/BENCH_RESULTS.md` with a summary table + per-query breakdown.

**Decision the benchmark drives:**

- If `vss` ≈ `plain` in recall AND `plain` p99 < 5ms → VSS adds nothing at this scale (interesting datum, but we keep VSS for code-shape symmetry).
- If `hybrid` > `vss` in recall → FTS earning its keep, ship.
- If `hybrid+pgq` > `hybrid` in recall by ≥10% on must-appear → pgq earning its keep, ship.
- If `hybrid+pgq` adds latency but no recall → keep `hybrid`, drop pgq from retrieval (but keep it loaded — useful for future query types and for exploratory SQL).

### 13c. `scripts/bench_quack_overhead.py`

Same retrieval SQL, two ways:

1. Python `duckdb.connect("data/poc/prime_radiant_poc.duckdb")` and `.sql(retrieval_sql)`.
2. Python `duckdb.connect()` + `ATTACH 'quack://localhost:9494' AS pr` and `.sql(retrieval_sql)`.

100 trials each. Reports the wire overhead in ms. **Expected:** 5-30ms per query. If significantly higher (>100ms), investigate.

### 13d. `scripts/local_demo.py`

Not a benchmark — a fast-iteration tool that runs the *full* pipeline (Quack retrieval + OpenAI call + ANSI-colored primitive output) from the command line. Lets us tune the system prompt without rebuilding the browser app.

Usage: `uv run python scripts/local_demo.py "your query here" [--mode story]`.

### 13e. The Quack local experiment

The point: prove the full architecture works without any cloud deploy. Steps:

1. Terminal 1: `bash scripts/serve_quack.sh` — local Quack server on `localhost:9494`.
2. Terminal 2: `duckdb -c "INSTALL quack; LOAD quack; CREATE SECRET (TYPE quack, TOKEN 'demo-token'); ATTACH 'quack://localhost:9494' AS pr; SELECT count(*) FROM pr.cards;"` — confirms client-server connection.
3. Terminal 3: `wrangler pages dev site` — Pages dev server + Functions on `localhost:8788`.
4. Browser → `http://localhost:8788/poc/` — duckdb-wasm in browser connects to local Quack, hits Pages Function for OpenAI calls.

If all three work, the architecture is end-to-end validated. Push to a branch; Pages auto-deploys; same architecture works in the cloud config.

---

## Appendix A — primitive grammar reference

The canonical primitive tokens (from `MVP_PLAN.md` §1; do not modify here, modify there and re-copy):

| Token | Meaning |
|---|---|
| `<|machine|>{id}` | reference an existing Machine Card by id |
| `<|coupling|>{id_a}{kind}{id_b}` | reference a coupling between two machines |
| `<|signal|>{description}` | reference an observable signal in the substrate |
| `<|stress|>{description}` | name a stress / instability in a machine |
| `<|transition|>{from_id}{to_id}` | reference a machine succession |
| `<|new_machine|>{proposal_json}` | propose a new machine card (Stage 2+) |

Fresh session: **copy the table from MVP_PLAN.md §1 verbatim into `site/poc/prompts.js`** — this table is the spec the LLM is being tested against.

---

## Appendix B — fresh-session execution checklist

A truly fresh session can read this doc and execute. The order:

1. Read this file end-to-end (it is the source of truth; **do not** improvise around it).
2. Skim `MVP_PLAN.md` §1 and §4 (primitive grammar + system prompt) — only those sections.
3. Skim 2-3 cards in `data/cards/` (`amsterdam-1650.yaml` is representative) to understand schema flatness for parquet.
4. `uv add openai pyarrow duckdb && uv sync`.
5. Implement `scripts/build_poc_data.py`, `scripts/extract_triples.py`, `scripts/build_duckdb.py`, `scripts/serve_quack.sh` per §4.
6. Run the build; confirm `data/poc/prime_radiant_poc.duckdb` exists with HNSW + FTS + pgq.
7. Author `tests/gold_queries.yaml` (15 queries; reuse the examples in §13a).
8. Implement `scripts/local_demo.py`, `scripts/bench_retrieval.py`, `scripts/bench_quack_overhead.py` per §13.
9. Run benchmarks. Commit `data/poc/BENCH_RESULTS.md` to the branch (this one IS committed, unlike parquet).
10. If retrieval quality looks good, proceed. If not, debug retrieval before any browser work.
11. Implement `site/poc/{index.html, app.js, retrieval.sql, prompts.js, config.js}` and `site/functions/api/{embed.js, llm.js}` per §5 and §7.
12. `wrangler pages dev site` — verify locally with local Quack.
13. `cloudflared tunnel --url http://localhost:9494` — get a tunnel URL.
14. Set Pages env vars; push branch; verify preview deployment.
15. Run §10 validation. Write `POC_RESULTS.md`.
16. Report back to user with validation + benchmark results.

**Do not** modify files under `research/`, `phase-*-TODO-*/`, or `prime_radiant/`. The PoC is additive to `site/`, `scripts/`, `tests/`, and `data/poc/` only.
