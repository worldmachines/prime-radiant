# Prime Radiant PoC — DuckDB + OpenAI + Cloudflare

**Branch:** `poc/duckdb-cf-demo`
**Created:** 2026-05-26
**Purpose:** Validate the "thinking with machine primitives" idea on the current 234-card corpus, with a deployable demo on Cloudflare, before investing in the full HippoRAG + local-llama stack from `MVP_PLAN.md`.

This document is the **single source of truth for the PoC build**. A fresh session should be able to execute it end to end without re-deliberating architecture decisions. Decisions already made are flagged **[LOCKED]**; deferred questions are flagged **[OPEN]**.

---

## 0. The one-sentence summary

**Stage 1 (strictly local):** a static `site/poc/` page served via plain `python -m http.server` runs DuckDB-Wasm in the browser, `ATTACH 'quack://localhost:9494'`-es to a native DuckDB instance running on the same laptop with **VSS (HNSW) + FTS (BM25) + duckpgq (property graph + PageRank) + json/parquet** loaded; hybrid vector+keyword retrieval + graph expansion happens server-side with full extension power; the browser calls OpenAI directly (key in local-only gitignored `config.js`) and renders `gpt-4o-mini` output with primitive-grammar tokens highlighted. No Cloudflare, no wrangler, no Pages Functions in Stage 1. **Stage 2 (deploy):** introduce Pages Functions to proxy OpenAI (so the key isn't in the browser), deploy the static site to Cloudflare Pages, and move the Quack server into a Cloudflare Container.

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

### Stage 1 (local only, no Cloudflare in the picture)

```
                              browser (localhost:8000)
   ┌──────────────────────────────────────────────────────────────┐
   │  site/poc/index.html                                          │
   │  ├── duckdb-wasm (lightweight; from jsdelivr CDN)             │
   │  ├── reads OPENAI_API_KEY from site/poc/config.js (gitignored)│
   │  ├── INSTALL quack; LOAD quack;                               │
   │  ├── CREATE SECRET (TYPE quack, TOKEN 'dev-token');           │
   │  ├── ATTACH 'quack://localhost:9494' AS pr;                   │
   │  ├── SQL on pr.* uses server-side extensions:                 │
   │  │     • VSS HNSW: top-K seed cards by embedding cosine       │
   │  │     • FTS BM25: top-K seed cards by keyword match          │
   │  │     • Reciprocal Rank Fusion (SQL CTE) merges seeds        │
   │  │     • duckpgq 2-hop / pagerank expand via entity-graph     │
   │  ├── fetch('https://api.openai.com/v1/embeddings') directly   │
   │  └── fetch('https://api.openai.com/v1/chat/completions')      │
   └────────────┬────────────────────────────────┬────────────────┘
                │                                │
                ▼                                ▼
   ┌─────────────────────────┐         ┌─────────────────┐
   │ Quack server (localhost)│         │ OpenAI API      │
   │ native DuckDB v1.5.3+   │         │ (direct browser │
   │ extensions loaded:      │         │  call, key from │
   │   vss, fts, duckpgq,    │         │  config.js)     │
   │   json, parquet, icu    │         └─────────────────┘
   │ tables: cards,          │
   │   embeddings (HNSW),    │
   │   entities (HNSW),      │
   │   edges (pgq graph)     │
   └─────────────────────────┘
```

Static `site/` is served by `python -m http.server 8000 --directory site`. Nothing else runs.

### Stage 2 (deferred — added when going public)

When deploying, three things change at once:
1. Browser code switches from direct OpenAI calls to fetch(`/api/embed`) and fetch(`/api/llm`).
2. Cloudflare Pages Functions `site/functions/api/embed.js` and `/llm.js` are added to proxy OpenAI (key moves from `config.js` into a Pages secret).
3. The Quack server moves off the laptop into a Cloudflare Container; `QUACK_HOST` env var flips from `localhost` to the Container hostname.

`config.js` is regenerated for Stage 2 *without* `OPENAI_API_KEY` (the browser no longer needs it; the Function holds it). Diagram for Stage 2 is in §8.

**Why this shape:** the user explicitly asked to take *maximum* advantage of DuckDB extension affordances. Browser DuckDB-Wasm cannot load VSS, FTS, or duckpgq (not in the default bundle, no runtime extension loading in WASM is limited to a small whitelist). Quack solves this cleanly: the heavy DB lives where it can load anything, the browser is a thin Quack client. Same SQL across dev/demo/prod — no dual retrieval implementation to maintain.

**Two deployment configurations, same code [LOCKED]:**

| Config | Stage | Quack host | Use case |
|---|---|---|---|
| `dev` | **Stage 1** | `localhost:9494` (your laptop) | `wrangler pages dev` — browser at `localhost:8788`. Entire system runs on your laptop. |
| `prod` | **Stage 2** | `quack.<your-domain>` → Cloudflare Container | Always-on public demo |

The browser app reads `QUACK_HOST` from `site/poc/config.js` (generated from env vars). Switching configs = redeploy with a different value.

**Stage 1 ends at fully-working local demo via `wrangler pages dev`. No Cloudflare deployment in Stage 1.** Stage 2 is where the system goes public (web app to Pages + Quack into Container, together).

**Deploy target for the static site + Functions [LOCKED for Stage 2]:** Cloudflare Pages (auto-deploys from repo on push). In Stage 1 we only run via `wrangler pages dev`.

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
│   └── poc/                     # NEW: the demo page
│       ├── index.html
│       ├── app.js               # duckdb-wasm + Quack client + direct OpenAI calls
│       ├── retrieval.sql        # NEW: the canonical hybrid+graph SQL, loaded by app.js
│       ├── prompts.js           # primitive-grammar system prompts
│       └── config.js            # NEW, GITIGNORED: holds OPENAI_API_KEY + QUACK_HOST for Stage 1
# (Stage 2 adds site/functions/api/{embed,llm}.js — not in Stage 1)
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
5. On user query submit (Stage 1 — browser calls OpenAI directly):
   a. `fetch('https://api.openai.com/v1/embeddings', { headers: { Authorization: 'Bearer ' + OPENAI_API_KEY } })` to embed the query text → 1536-dim vector.
   b. Bind `$qvec` and `$qtext` into the prepared statement, execute against `pr.*` over Quack — single round-trip returns top-10 cards with score breakdown (vss_rank, fts_rank, pgq_rank).
   c. `fetch('https://api.openai.com/v1/chat/completions', { stream: true, ... })` with `{system: SYSTEM_PROMPT, user: formatPrompt(query, retrieved)}`.
   d. Stream the SSE response, tokenizing primitives as they arrive.
   (In Stage 2 these direct calls become `fetch('/api/embed')` and `fetch('/api/llm')`. ~30 lines of code change.)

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

**UI [LOCKED minimum]:**

- **Top:** masthead matching existing `site/` styling.
- **Onboarding panel (left or top):** "Try a scenario" — renders the 15 entries from `tests/scenarios.yaml` (fetched at page load) as clickable cards grouped by `category`. Each card shows its `label` and a one-line preview of the `query`. Click → query auto-fills + auto-submits. **This panel is non-optional** — users will not invent good primitive-grammar queries on their own; the scenarios teach the interaction shape by example.
- **Query input:** textarea + mode switch (Query / Story). Persisted across page reloads via `localStorage` so refreshing doesn't erase a half-written query.
- **Response panel:** streamed `gpt-4o-mini` output with primitive-token highlighting.
- **Retrieval panel (side):** retrieved cards ranked, with three score columns (VSS / FTS / pgq) visible — so the user can *see* which extensions surfaced which cards. Each card title links to the existing `phase-1/cards/<slug>.html`.
- **Footer hint:** "New to Prime Radiant? Start with the scenarios above. The system reasons in inline primitives — `<|machine|>`, `<|coupling|>`, `<|stress|>`, `<|transition|>`, `<|signal|>` — referencing the curated card corpus."

Use existing `site/styles.css` tokens. Do not reinvent visual style.

**Primitive token highlighting [LOCKED]:** regex post-process wraps `<|machine|>{id}`, `<|coupling|>{…}`, etc. in `<span class="prim prim-machine">…</span>` with style in `site/styles.css`.

---

## 6. Local environment configuration **[Stage 1]**

Stage 1 runs entirely locally. **No Cloudflare, no wrangler, no Pages Functions.** All config lives in `.env` (Python scripts) and `site/poc/config.js` (browser, gitignored).

`.env` keys:

| Name | Used by | Source |
|---|---|---|
| `OPENAI_API_KEY` | `scripts/*.py` (build) AND injected into `site/poc/config.js` (browser) | Pulled from the existing CF secret whose name is in `CF_SECRET_OPENAI_API_KEY_NAME`. Copy the value into local `.env`. |
| `QUACK_HOST` | `site/poc/config.js` (generated) | `localhost` |
| `QUACK_TOKEN` | `serve_quack.sh`, `site/poc/config.js` | Throw-away token for local dev, e.g. `dev-token` |

`scripts/generate_config_js.py` reads `.env` and writes `site/poc/config.js`:

```python
# scripts/generate_config_js.py — run once after editing .env
import os, dotenv
dotenv.load_dotenv()
open("site/poc/config.js","w").write(f"""\
export const OPENAI_API_KEY = {os.environ['OPENAI_API_KEY']!r};
export const QUACK_HOST     = {os.environ['QUACK_HOST']!r};
export const QUACK_TOKEN    = {os.environ['QUACK_TOKEN']!r};
""")
```

**CRITICAL — gitignore enforcement:** `site/poc/config.js` contains the OpenAI key in Stage 1. It MUST be in `.gitignore`. The fresh session should:
1. Verify `.gitignore` contains `site/poc/config.js` (add it if not).
2. Verify `git status` does not list `config.js` as tracked.
3. Add a `git check-ignore site/poc/config.js` step to the build to catch regressions.

Because the file holds a real secret, **never** browse the demo from a network the laptop is not exclusively on, and **never** commit the file. Stage 2 removes the key from `config.js` entirely.

## 6b. Cloudflare Pages configuration **[Stage 2 — for reference only]**

When Stage 2 begins, do four things together:

1. Write `site/functions/api/embed.js` and `site/functions/api/llm.js` (see §7 — only built in Stage 2).
2. Modify `site/poc/app.js` to fetch `/api/embed` and `/api/llm` instead of calling OpenAI directly. Remove `OPENAI_API_KEY` from `config.js`.
3. Set Pages env vars in the CF dashboard (*Settings → Environment variables → Production*):

| Name | Type |
|---|---|
| `OPENAI_API_KEY` | secret (used by Functions only) |
| `QUACK_HOST` | env var — the CF Container's public hostname |
| `QUACK_TOKEN` | secret |

This PoC **standardizes the Cloudflare-side secret name to `OPENAI_API_KEY`** to match conventional Workers code. If `CF_SECRET_OPENAI_API_KEY_NAME` holds a different name, re-bind the key under `OPENAI_API_KEY` in the Pages project.

4. Push the branch. Cloudflare Pages auto-deploys.

`QUACK_TOKEN` is visible to the browser by design — it is a rate-limiting handle, not a strong secret. Stage 2 also adds a Worker reverse-proxy (§8b) that holds the real token and issues per-session tickets.

---

## 7. The Pages Functions **[Stage 2 — not in Stage 1]**

These do NOT exist in Stage 1. Stage 1's browser code calls OpenAI directly. Below is the Stage 2 spec, kept here so the migration is mechanical when the time comes.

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

## 8. Stage 2 — deployment **[DEFERRED, documented]**

Stage 2 bundles three things together: write the Pages Functions, deploy the static site to Cloudflare Pages, and move the Quack server into a Cloudflare Container.

### 8a. Add Pages Functions to proxy OpenAI

The Pages Functions don't exist in Stage 1. Add them now (specs in §7):

1. Create `site/functions/api/embed.js` and `site/functions/api/llm.js` per §7.
2. Modify `site/poc/app.js` — replace direct `fetch('https://api.openai.com/...')` calls with `fetch('/api/embed')` and `fetch('/api/llm')`. The Quack/SQL code is unchanged.
3. Remove `OPENAI_API_KEY` from `scripts/generate_config_js.py` output. The key now lives in Pages secrets, accessed by the Function via `env.OPENAI_API_KEY`.
4. Test locally with `wrangler pages dev site` (this is when wrangler enters the picture).

### 8b. Cloudflare Container for the Quack server

Replace `serve_quack.sh` on the laptop with a CF Container running the same DuckDB binary. Image is small: Alpine + DuckDB v1.5.3+ + the four extensions + the `prime_radiant_poc.duckdb` file. Roughly 80MB. Wrangler config binds the container to a Worker route. The `QUACK_HOST` env var swaps from `localhost` to the container's public URL.

**Trigger:** Stage 1 validation passes AND we want a shareable URL.

### 8c. Worker reverse-proxy for Quack

Currently the browser holds `QUACK_TOKEN` and any client can read/write. Stage 2 fronts Quack with a Worker that:

1. Validates `Origin` and a Turnstile token before forwarding.
2. Strips non-SELECT statements at the Quack-protocol layer (or runs the container DB in read-only mode — simpler).
3. Rate-limits per-IP with a Durable Object counter.

After this, the Worker holds the real Quack token; the browser holds a per-session ticket. Documented in CF docs as "Securing Quack with a Reverse Proxy" — we follow that pattern.

### 8d. Embeddings → custom Worker AI (optional, cheaper)

Cloudflare Workers AI ships embedding models (e.g. `@cf/baai/bge-base-en-v1.5`, 768 dim). Free up to a daily quota. If the embedding budget ever becomes a concern (it will not at PoC scale, but might at the Liveness Machine demo scale), swap `/api/embed` to use Workers AI and re-embed the corpus with a Workers AI model. Dimension change = re-build embeddings + HNSW index.

### 8e. Switch reasoning model

`POC_MODEL = "gpt-4o-mini"` is fine for the PoC. If/when we want to demonstrate the **local-llama endgame** from `MVP_PLAN.md`, swap `/api/llm` for a route that calls a llama.cpp server (could even be another CF Container running Gemma 3 4B GGUF). Same SSE contract — only the upstream changes.

### 8f. What is **explicitly not** in Stage 2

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

# === Phase D: browser locally ===

# 9. Configure local browser → local Quack
echo "QUACK_HOST=localhost"   >> .env
echo "QUACK_TOKEN=dev-token"  >> .env
# OPENAI_API_KEY is already in .env from earlier steps.

# 10. Verify .gitignore protects the generated config file
grep -q '^site/poc/config.js$' .gitignore || echo 'site/poc/config.js' >> .gitignore
git check-ignore site/poc/config.js     # must print the path (= it IS ignored)

# 11. Generate site/poc/config.js from .env (writes OPENAI_API_KEY + QUACK_* into JS)
uv run python scripts/generate_config_js.py

# 12. Serve site/ statically. No wrangler, no Functions, just files.
python -m http.server 8000 --directory site
# Demo at http://localhost:8000/poc/
# Browser DuckDB-Wasm connects to localhost:9494 Quack and calls OpenAI directly.
# Stage 1 is now fully operational locally.
```

**Stage 1 ends here.** When ready to make it public, follow Stage 2 in §8.

---

## 10. Stage 1 validation gate

Two layers: quantitative (from §13 benchmark) + qualitative (running the scenarios from §14 in the local browser via `wrangler pages dev`). Record everything in `POC_RESULTS.md` on the branch.

**Quantitative gate** (from `data/poc/BENCH_RESULTS.md`):
1. Best retrieval mode achieves **recall@10 ≥ 0.7** on the `must_appear_in_top_10` set in `tests/scenarios.yaml`.
2. Best retrieval mode achieves **recall@5 ≥ 0.5** on the same set.
3. Server-side retrieval latency p99 < 50ms (native), < 200ms (over Quack from same machine).

**Qualitative gate** (from the local browser at `http://localhost:8000/poc/` running each of the §14 scenarios end-to-end):
4. **Cold load:** duckdb-wasm + Quack handshake finish in < 3s on localhost.
5. **Primitive emission per scenario:** the response emits **at least the primitive types listed in `expected_primitives`** for that scenario (each scenario declares which primitives it should elicit).
6. **No hallucinated cards:** ≥ 90% of `<|machine|>` references resolve to a card ID actually in the retrieved-cards list (locally we can be strict — no network variance).
7. **End-to-end latency:** time from query submit to first streamed token < 2s. Total response < 15s.
8. **Cost:** OpenAI dashboard spend after running all 15 scenarios < $0.10.

**Per-scenario pass/fail:** a scenario passes if (a) all `must_appear_in_top_10` cards appear AND (b) at least 2/3 of the `expected_primitives` types are emitted AND (c) the response is not obvious nonsense. Target: **≥ 12 of 15 scenarios pass**.

**If gate passes:** primitives-grammar hypothesis is validated. Decide between Stage 2 (deploy) or returning to `MVP_PLAN.md` Phase 2 (local llama).

**If quantitative fails but qualitative passes:** retrieval is mediocre, LLM compensates. Tune `retrieval.sql` weights before victory call.

**If qualitative fails (hallucinated cards, no primitives, garbled output):** that is the load-bearing finding. Document in `POC_RESULTS.md` what failed and prompt variants tried. **Do not** prompt-engineer for more than 2-3 iterations — the PoC is to learn, not force a pass.

---

## 11. Open questions for the user **[OPEN]**

These do **not** block Stage 1 execution. Most resolve when Stage 2 starts:

1. **Card selection.** Use all 234 cards, or curate ~50 cross-era exemplars for the PoC? Recommendation: **all 234**. Total OpenAI cost (cards + triples, Batch API) ~ $0.13. Broader corpus = more honest retrieval signal.
2. **Scenario authoring co-author session.** The 15 §14 drafts need a human pass against `data/cards/` to verify the `must_appear` IDs match real cards and the wording reads natural. Estimate: ~2 hours pairing. **When?** Recommend: at the start of Stage 1, before any code, so the spec is locked.
3. **Stage 2 trigger.** What level of Stage-1 success commits us to Stage 2 (Pages + CF Container) vs. returning to `MVP_PLAN.md` Phase 2 (local llama)? Worth deciding *before* validation to avoid sunk-cost in either direction. Recommend a concrete number — e.g., "≥12/15 scenarios pass + qualitative-gate clean → Stage 2".
4. **Public vs. gated demo URL** *(Stage 2 question, not Stage 1).* At ~$0.005/query × gpt-4o-mini, abuse cost is bounded but nonzero. Plan for Cloudflare Turnstile or header-check on the Functions.
5. **Domain** *(Stage 2 question).* Where does the deployed demo live — same domain as existing `site/`, a subdomain, or a separate Pages project?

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

### 13a. `tests/scenarios.yaml` — shared test corpus + user onboarding cards

15 hand-crafted scenarios serve **two purposes simultaneously**:

1. **Retrieval recall ground truth.** Each scenario lists `must_appear_in_top_10` card IDs for `bench_retrieval.py`.
2. **Primitive-emission ground truth.** Each scenario declares which primitive types a correct response *should* emit.
3. **UI onboarding.** The browser app reads `scenarios.yaml` and renders each as a clickable card grouped by category — so first-time users (who do not yet know how to talk to a primitive-grammar reasoning system) can run examples to see the system in action.

Coverage of the 15 scenarios is designed across the **eight modes of Prime Radiant reasoning**. See §14 for the full set. Schema:

```yaml
- id: cross-era-amsterdam-analog
  category: cross-era-analogy
  label: "What's the DM-era Amsterdam?"     # shown as the UI chip / card title
  query: "Amsterdam 1650 was the apex MM-Day global-city hub coordinating Baltic grain, VOC spices, and Iberian silver via the Wisselbank and Bourse. Which DM-Day machine plays the structurally equivalent global-clearing-and-coordination role today, and how does it differ?"
  mode: query
  must_appear_in_top_10:
    - place:amsterdam-1650
    - machine:bank-of-amsterdam-1609
    - machine:amsterdam-bourse-1602
  should_appear_in_top_10:
    - machine:aws-cloud-infrastructure-2006
    - machine:alibaba-commerce-ecosystem-1999
  expected_primitives:
    - machine          # references named machines on both sides
    - transition       # MM→DM cross-era succession
    - coupling         # how flows are coupled
```

Authoring all 15 takes ~2 hours (with the user, drawing from real cards in `data/cards/`). Worth every minute — these are the artifact the PoC is measured against, AND the artifact users meet first.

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

If all three work locally (no Pages deploy in Stage 1), the architecture is end-to-end validated and Stage 1 is complete.

---

## 14. The 15 scenarios (drafted) **[author + user finalize together]**

These are **starter drafts** for `tests/scenarios.yaml`. They are designed to (a) exercise every Prime Radiant reasoning mode, (b) cover MM/DM/LM eras roughly evenly, (c) elicit each primitive type at least 3 times across the set, and (d) read as natural curiosity questions a human would actually ask. **The fresh session and the user should refine these together before benchmarking** — the wording and expected-card-IDs need a human pass against the actual `data/cards/` content.

### Category: cross-era analogy (3 scenarios)

> Tests whether the system can map machines across MM/DM/LM substrate shifts. Expected primitives: `machine`, `transition`, `coupling`.

1. **What's the DM-era Amsterdam?** — *"Amsterdam 1650 was the apex MM-Day global-city hub coordinating Baltic grain, VOC spices, and Iberian silver via the Wisselbank and Bourse. Which DM-Day machine plays the structurally equivalent global-clearing-and-coordination role today, and how does it differ in substrate?"*
2. **Bell System's DM successor.** — *"The Bell System (1876-1984) coupled physical-substrate switching to a regulated monopoly on long-distance signaling. Which DM-era platform inherits the equivalent gate-keeping coupling on signaling at scale, and what changed about the substrate?"*
3. **MM analog of TSMC.** — *"TSMC's EUV monopoly is the DM-era's apex extraction-cost-of-replication machine. What MM machine played a structurally similar role of monopolizing the marginal cost of reproducing the era's most valuable artifacts?"*

### Category: succession trace (2 scenarios)

> Tests whether the system reconstructs Braudel-style hub successions and predicts the next link. Expected: `machine`, `transition`, `signal`.

4. **Hub succession to LM.** — *"Trace the world-economy hub succession Venice 1500 → Antwerp 1585 → Amsterdam 1650 → London 1750 → New York 1950 → ?. What signals in 2026 indicate the next hub form, and is it a Place, a Machine, or something else under LM substrate?"*
5. **Currency-of-trust succession.** — *"Bills of exchange (1300s) → Wisselbank bank-money (1609) → sterling bills (1750s) → eurodollar (1960s) → ? What is the current candidate, and what stresses are pressing it?"*

### Category: coupling trace (2 scenarios)

> Tests whether the system explains how two named machines are coupled. Expected: `machine`, `coupling`.

6. **TSMC ↔ Apple.** — *"How are the ASML→TSMC EUV monopoly and Apple's device-services complex coupled? Name the specific coupling kinds (extraction, clearing, signaling, …) and which flows pass through them."*
7. **AWS ↔ everything.** — *"AWS sits beneath roughly half of DM-era platforms. Enumerate the distinct coupling kinds AWS has with three downstream platforms of your choice from the corpus."*

### Category: stress identification (2 scenarios)

> Tests whether the system surfaces stresses pressing on a machine. Expected: `stress`, `signal`, `machine`.

8. **Bell System pattern reappearing.** — *"What stresses precipitated the 1984 Bell System breakup, and what 2026 signals indicate the same pattern reappearing on a DM-era platform?"*
9. **VOC-style overstretch in DM.** — *"The Dutch VOC's late-1700s decline involved over-extension of coercive peripheral extraction outpacing institutional capacity. Which DM-era machines are currently exhibiting analogous overstretch signals?"*

### Category: substrate analysis (2 scenarios)

> Tests whether the system reasons about substrate (corporeal/social/semiotic) as a load-bearing concept. Expected: `machine`, `signal`.

10. **Attention-extraction machines.** — *"Which DM-Day machines in the corpus have attention as their primary extracted resource, and what corporeal/semiotic substrate inversion would mark an LM-era successor that no longer requires attention extraction?"*
11. **Bioregional rewilding as proto-LM.** — *"Bioregional rewilding (2020) is tagged as a proto-LM machine. What substrate inversion does it perform relative to MM/DM modes, and which DM machines would it most directly substitute for if it scaled?"*

### Category: counterfactual (1 scenario)

> Tests historical-counterfactual reasoning. Expected: `machine`, `transition`, `coupling`.

12. **No Bourse, 1602.** — *"If the Amsterdam Bourse hadn't been instituted in 1602, which MM machines from the corpus would most plausibly have absorbed its joint-stock liquidity function, and how would that have altered the Amsterdam → London succession?"*

### Category: new-machine proposal (1 scenario)

> Tests whether the system can responsibly propose a `<|new_machine|>` token referencing a real proto-form. Expected: `new_machine`, `machine`, `signal`.

13. **2026 proto-LM candidates.** — *"Identify 2-3 proto-machines in 2026 that exhibit Liveness-coded substrate properties (corporeal+bioregional+semiotic continuity over generations) and propose them as new machine cards. Each proposal must reference at least one stress in an existing DM machine that the proto-LM form addresses."*

### Category: story mode (2 scenarios)

> Tests Calvino-layer narrative constrained to retrieved subgraph. Expected: `machine`, `coupling`, `transition`, `signal`.

14. **An Invisible City under attention extraction.** — *"Write a one-paragraph Calvino-style description of a 2050 city whose primary metabolism is the inversion of attention-extraction machines (#10). Every named machine in the description must be from the corpus."*
15. **The day the global-city hub fell.** — *"In the manner of Calvino's Invisible Cities, narrate the moment a 2030s candidate global-city hub (#4) realizes its succession has slipped to a non-place substrate. Reference at least three cards from the retrieved subgraph."*

### Coverage check

| Primitive type | Scenarios using it (target ≥3) |
|---|---|
| `machine` | 1-15 (all) ✓ |
| `coupling` | 1, 2, 6, 7, 12, 14 ✓ |
| `transition` | 1, 2, 3, 4, 5, 12, 14, 15 ✓ |
| `stress` | 8, 9 ✓ (note: target met, expand if needed) |
| `signal` | 4, 5, 8, 9, 10, 13, 14 ✓ |
| `new_machine` | 13 ✓ (single but appropriate) |

| Era coverage | Scenarios |
|---|---|
| MM-heavy | 1, 3, 4, 5, 12 |
| DM-heavy | 2, 6, 7, 8, 9, 10 |
| LM-projecting | 4, 5, 10, 11, 13, 14, 15 |

Roughly balanced — neither MM-nostalgia nor LM-speculation is overweighted.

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

## Appendix B — fresh-session execution checklist (Stage 1, local-only)

Step order. **No Cloudflare deploy steps in Stage 1.**

1. Read this file end-to-end (the source of truth; **do not** improvise around it).
2. Skim `MVP_PLAN.md` §1 and §4 (primitive grammar + system prompt).
3. Skim 2-3 cards in `data/cards/` (`amsterdam-1650.yaml` is representative) to understand schema flatness for parquet.
4. **Author `tests/scenarios.yaml`** by starting from the §14 drafts. Open `data/cards/` and confirm each scenario's `must_appear_in_top_10` IDs match actual cards in the corpus (some drafts will need adjustment). **Bring the user into this step** — the scenarios are the spec; the user should see and approve them before downstream work. This typically takes one session of pairing.
5. `uv add openai pyarrow duckdb && uv sync`.
6. Implement `scripts/build_poc_data.py`, `scripts/extract_triples.py`, `scripts/build_duckdb.py`, `scripts/serve_quack.sh`, `scripts/generate_config_js.py` per §4 and §6.
7. Run the build (uses Batch API, polls for minutes); confirm `data/poc/prime_radiant_poc.duckdb` exists with HNSW + FTS + pgq.
8. Implement `scripts/local_demo.py`, `scripts/bench_retrieval.py`, `scripts/bench_quack_overhead.py` per §13.
9. Run benchmarks. Commit `data/poc/BENCH_RESULTS.md` to the branch (this is committed; parquet and .duckdb are not).
10. **Gate check:** if §10 quantitative gates fail, debug retrieval (tune RRF weights, pgq score multiplier in `retrieval.sql`) before any browser work. Iterate on benchmarks until ≥12/15 scenarios show their `must_appear` cards in top-10.
11. Implement `site/poc/{index.html, app.js, retrieval.sql, prompts.js}` per §5. **The onboarding panel that renders scenarios is non-optional** — users need scaffolding for the novel interaction shape. Browser code makes direct `fetch` calls to `https://api.openai.com/...` using `OPENAI_API_KEY` from `config.js`.
12. **Do NOT** implement `site/functions/api/*` — those are Stage 2 only.
13. Run `scripts/generate_config_js.py`. Verify `site/poc/config.js` is gitignored (`git check-ignore site/poc/config.js` must print the path).
14. `python -m http.server 8000 --directory site` — full local demo at `http://localhost:8000/poc/`.
15. **Manual run-through:** click through all 15 scenarios in the local browser. Record per-scenario pass/fail (per §10 criteria) in `POC_RESULTS.md`.
16. Report back to user with: benchmark numbers, scenario pass-rate, and a recommendation (proceed to Stage 2 / iterate / pivot to local llama).

**Do not** modify files under `research/`, `phase-*-TODO-*/`, or `prime_radiant/`. The PoC is additive to `site/`, `scripts/`, `tests/`, and `data/poc/` only.

**Do not** install wrangler, write Pages Functions, run `cloudflared tunnel`, or set up CF Containers as part of Stage 1. Those are Stage 2 (§8).

**Do not** commit `site/poc/config.js` — it contains the OpenAI API key in Stage 1. Verify gitignore at every step where config is regenerated.
