# Prime Radiant PoC — DuckDB + OpenAI + Cloudflare

**Branch:** `poc/duckdb-cf-demo`
**Created:** 2026-05-26
**Purpose:** Validate the "thinking with machine primitives" idea on the current 234-card corpus, with a deployable demo on Cloudflare, before investing in the full HippoRAG + local-llama stack from `MVP_PLAN.md`.

This document is the **single source of truth for the PoC build**. A fresh session should be able to execute it end to end without re-deliberating architecture decisions. Decisions already made are flagged **[LOCKED]**; deferred questions are flagged **[OPEN]**.

---

## 0. The one-sentence summary

A static page on `site/poc/` loads DuckDB-Wasm in the user's browser, queries parquet files of cards + embeddings served from the same origin, sends the top retrieved cards + the query to a thin Cloudflare Pages Function that proxies OpenAI, and renders the response with inline primitive-grammar tokens (`<|machine|>`, `<|coupling|>`, …) highlighted.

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
   │  ├── duckdb-wasm (loaded from jsdelivr CDN)                 │
   │  ├── fetches /poc/data/cards.parquet (same-origin)          │
   │  ├── fetches /poc/data/embeddings.parquet                   │
   │  └── runs SQL: vector seed (cosine) → assemble context      │
   │                       │                                      │
   └───────────────────────┼──────────────────────────────────────┘
                           │  POST {query, retrieved_cards}
                           ▼
   ┌────────────────────────────────────────────────────────────┐
   │  site/functions/api/llm.js  (Cloudflare Pages Function)     │
   │  ├── reads secret bound to env.OPENAI_API_KEY               │
   │  ├── builds system prompt with primitive grammar            │
   │  ├── calls OpenAI chat completions (streaming)              │
   │  └── streams SSE back to browser                            │
   └────────────────────────────────────────────────────────────┘
                           │
                           ▼
                         OpenAI
```

**Deploy target [LOCKED]:** Cloudflare Pages (which already auto-deploys from the repo on push). Pages Functions handle the Worker side. No new infra to provision.

**Embedding model [LOCKED]:** `text-embedding-3-small` (1536 dims). Computed **offline** once at build time. Cards re-embedded only when their content changes.

**Reasoning model [LOCKED for PoC]:** `gpt-4o-mini`. If a newer/cheaper model exists at execution time (knowledge cutoff Jan 2026), the fresh session may swap — keep model id in a single constant `POC_MODEL` so it is one-line change.

**Retrieval algorithm [LOCKED for Stage 1]:** brute-force cosine similarity in DuckDB SQL over the embeddings column (`list_cosine_similarity(query_vec, embedding)`). At ≤485 cards × 1536 dims this is sub-millisecond and avoids the VSS-extension limitation in browser duckdb-wasm.

**Graph traversal [DEFERRED to Stage 2]:** no entity-graph PPR for Stage 1. We retrieve by card-level vector similarity only. This is enough to test the primitives-grammar hypothesis. Graph comes back in Stage 2 (see §8).

---

## 3. Repository layout (what the PoC adds)

```
prime-radiant/
├── scripts/
│   └── build_poc_data.py        # NEW: cards/*.yaml → parquet + OpenAI embeddings
├── site/
│   ├── poc/                     # NEW: the demo page
│   │   ├── index.html
│   │   ├── app.js               # duckdb-wasm + UI logic
│   │   ├── prompts.js           # primitive-grammar system prompt
│   │   └── data/                # NEW: built artifacts (parquet)
│   │       ├── cards.parquet
│   │       ├── embeddings.parquet
│   │       └── BUILD_INFO.json  # git sha + card count + model versions
│   └── functions/               # NEW: Cloudflare Pages Functions
│       └── api/
│           └── llm.js           # OpenAI streaming proxy
├── POC_PLAN.md                  # THIS FILE
└── .env.example                 # UPDATE: add OPENAI_API_KEY + CF_SECRET_OPENAI_API_KEY_NAME
```

**Why `site/poc/data/` and not `data/cards/`:** the existing `data/cards/*.yaml` are the *source* of truth; the parquet built artifacts belong in `site/` so Cloudflare Pages serves them at `/poc/data/cards.parquet` for the browser to fetch. `site/poc/data/` is gitignored — `scripts/build_poc_data.py` regenerates it. (Decision: do **not** commit parquet to the repo. CI / Pages build step regenerates.)

**Wait — Pages build step?** Yes. Cloudflare Pages can run a build command before publish. We will add a Pages build that runs `python scripts/build_poc_data.py` and outputs into `site/`. See §6.

---

## 4. The Machine Card → parquet pipeline **[LOCKED]**

`scripts/build_poc_data.py` (≈150 lines, no new heavy deps beyond `pyarrow`, `openai`, `pyyaml` which is already in `pyproject.toml` via the existing schema work).

```python
# pseudocode — fresh session implements
def main():
    cards = load_all_yaml("data/cards/")               # → list[dict]
    cards = [normalize_card(c) for c in cards]          # flatten nested fields for parquet

    embedding_text = lambda c: f"{c['name']}. {c['description']}"
    embeddings = batch_embed(                           # OpenAI batch API: ~$0.01 for 485 cards
        [embedding_text(c) for c in cards],
        model="text-embedding-3-small",
    )

    # cards.parquet: id, name, description, era, regime, pace_layer, sources_json, full_yaml
    # embeddings.parquet: id, embedding (LIST<FLOAT>[1536])
    # (kept in two tables so the embeddings table can be re-built independently)

    write_parquet(cards, "site/poc/data/cards.parquet")
    write_parquet(embeddings, "site/poc/data/embeddings.parquet")

    write_build_info("site/poc/data/BUILD_INFO.json", {
        "card_count": len(cards),
        "embedding_model": "text-embedding-3-small",
        "git_sha": git_head_sha(),
        "built_at": utc_now_iso(),
    })
```

**Idempotency:** check existing `BUILD_INFO.json`; if card content hashes match, skip re-embedding. Saves money on repeated Pages builds.

**Cost estimate:** 485 cards × ~1500 tokens avg = 730K tokens × $0.02/M = **$0.015 for full re-embed**. Trivial.

---

## 5. The browser app **[LOCKED shape]**

`site/poc/app.js` does:

1. On page load, import duckdb-wasm from jsDelivr (`@duckdb/duckdb-wasm@latest`).
2. Initialize a duckdb-wasm instance with the `mvp` bundle (no VSS, no duckpgq — by design).
3. Run `CREATE VIEW cards AS SELECT * FROM read_parquet('/poc/data/cards.parquet')` (same-origin, no CORS issue).
4. Likewise for `embeddings`.
5. On user query submit:
   a. POST query text to `/api/embed` (a second Pages function — see §7) to get a query embedding.
   b. Run `SELECT c.id, c.name, c.description, list_cosine_similarity(e.embedding, $query_vec) AS sim FROM cards c JOIN embeddings e USING (id) ORDER BY sim DESC LIMIT 10`.
   c. POST {query, retrieved_cards[10]} to `/api/llm`.
   d. Stream the SSE response into the page, tokenizing as primitives arrive.

**UI [LOCKED minimum]:** single textarea for the query, two-button mode switch (Query / Story), main panel for the streamed response, side panel listing retrieved cards with links to the existing `phase-1/cards/<slug>.html` pages. Use the existing `site/styles.css` design tokens — do not reinvent visual style.

**Primitive token highlighting [LOCKED]:** simple regex post-process. Tokens are literal strings `<|machine|>`, `<|coupling|>`, etc.; wrap each in a `<span class="prim prim-machine">…</span>`. Style in CSS with the existing accent palette.

---

## 6. Cloudflare Pages build configuration **[LOCKED]**

The existing repo deploys to Cloudflare Pages via repo-pull (confirmed: no `wrangler.toml`, no `_redirects`, no `functions/` — the site is published as static files from `site/`).

For the PoC, add Pages build settings (done in Cloudflare dashboard, **not** in repo, the first time only):

| Setting | Value |
|---|---|
| Framework preset | None |
| Build command | `uv sync --frozen && uv run python scripts/build_poc_data.py` |
| Build output directory | `site` |
| Root directory | (empty / repo root) |
| Env var: `OPENAI_API_KEY` | the actual key, also bound as Pages **secret** for Functions |

**The key is needed at build time** (to call OpenAI embeddings) **and at runtime** (for the LLM proxy Function). Same secret, two scopes. In Cloudflare Pages dashboard:
- *Settings → Environment variables → Production*: add `OPENAI_API_KEY` for both *Production* and *Production build*.

`.env` already contains `CF_SECRET_OPENAI_API_KEY_NAME` — this PoC plan **standardizes the Cloudflare-side secret name to `OPENAI_API_KEY`** to match conventional Workers code. Fresh session should:
1. Read `CF_SECRET_OPENAI_API_KEY_NAME` from `.env` to know which existing CF secret holds the key.
2. Either (a) re-bind that same secret value under the name `OPENAI_API_KEY` in the Pages project, or (b) update the Function code to read `env[process.env.CF_SECRET_OPENAI_API_KEY_NAME]`. **Prefer (a)** — clearer code.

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

## 8. Stage 2 — entity graph + Quack scaling path **[DEFERRED, documented]**

This section is **not part of the executable PoC**. It exists so we know where we are going if Stage 1 succeeds. A fresh session implementing Stage 1 should *not* start this until §10 success criteria are met.

### 8a. Add an entity graph (still in browser, plain SQL)

If primitives work but we want true multi-hop reasoning:

1. Offline (`scripts/build_poc_data.py` extended): for each card, call `gpt-4o-mini` with an OpenIE-style prompt: *"Extract (subject, predicate, object) triples from this card. Subjects and objects must be canonical entity names; predicates are short verb phrases."* — store as `triples.parquet`.
2. Derive `entities.parquet` (unique entities + their text + their embedding) and `edges.parquet` (subject_id, predicate, object_id, source_card_id).
3. Browser-side retrieval becomes:
   - Query → embedding → seed entities by cosine.
   - Recursive CTE expands 2 hops over `edges`.
   - Cards are scored by how many expanded entities they mention.
4. PPR-lite is doable as a fixed-iteration power iteration directly in SQL with recursive CTEs (4-5 iterations is enough at this scale), or in JS over the edge list (~30 lines, `numjs` not needed).

Cost: one-time ~$0.50 in OpenAI calls to extract triples across 485 cards. Re-run only when cards change.

### 8b. Quack server with full extensions (when scale demands)

When cards exceed ~5K, or we want HNSW indexes for sub-ms vector search at 100K+ embeddings, or we want duckpgq's real PPR:

- Build a **Cloudflare Container** running native DuckDB v1.5.3+ with the Quack server on port 9494 (HTTP). Container image: ~80MB (Alpine + DuckDB + extensions VSS, FTS, duckpgq).
- Browser duckdb-wasm runs: `INSTALL quack; LOAD quack; ATTACH 'quack://pr-data.qureator.com:9494' AS pr;` then `SELECT * FROM pr.cards JOIN pr.embeddings …` and the heavy lifting happens server-side.
- A Worker fronts the container with auth + rate limiting (Quack itself has no auth in beta — **do not expose Quack publicly without a Worker in front**).

**Risk:** Quack is in beta until DuckDB v2.0 (Sept 2026). For a public demo, this is acceptable; for a paid product, wait for stable.

**Why not start with Quack?** At 485 cards the round-trip latency (browser → CF container → browser) is slower than just doing brute-force cosine in browser-WASM. Quack pays off when the data does not fit in the user's RAM or when many users share the cache; neither applies at PoC scale.

### 8c. The other deferred path: Worker-side DuckDB

`@ducklings/workers` lets a Worker run DuckDB-Wasm natively, querying parquet directly from R2 via httpfs. **Not recommended for this PoC** because (a) it costs Workers Paid plan, (b) the 9.6MB WASM in the Worker eats cold-start CPU time, (c) it duplicates work the browser can do for free. Documented here for completeness — if `@ducklings/workers` ships VSS/duckpgq pre-compiled in a future release, revisit.

---

## 9. Setup commands (run in order)

Fresh session, after `git checkout poc/duckdb-cf-demo`:

```sh
# 1. Python deps — add the few new packages
uv add openai pyarrow                    # pyyaml is already present via the schema work
uv sync

# 2. .env: confirm OPENAI_API_KEY is set locally (the fresh session needs it for building)
#    If only CF_SECRET_OPENAI_API_KEY_NAME is set, the user must add OPENAI_API_KEY too.

# 3. Build the parquet artifacts locally to validate before pushing
uv run python scripts/build_poc_data.py
ls -lh site/poc/data/                    # should show cards.parquet + embeddings.parquet

# 4. Local preview — serve site/ via any static server
python -m http.server 8000 --directory site
# open http://localhost:8000/poc/index.html
# The /api/* routes will 404 locally — that is expected. Use wrangler for Functions preview.

# 5. Preview Functions locally with wrangler (already installed + authed per user)
wrangler pages dev site --compatibility-date=2026-05-01
# This serves site/ AND runs site/functions/* — full demo at http://localhost:8788/poc/

# 6. Deploy: push to the branch. Cloudflare Pages should auto-deploy a preview at
#    <branch>.<project>.pages.dev. If preview deploys are not enabled for this branch,
#    enable them in the Pages dashboard, OR deploy explicitly:
git push -u origin poc/duckdb-cf-demo
# or:
wrangler pages deploy site --branch=poc/duckdb-cf-demo

# 7. After first successful preview deploy, verify the Function:
curl -X POST https://<preview-url>/api/embed \
  -H 'content-type: application/json' \
  -d '{"text":"Amsterdam global city hub"}' | jq '.embedding | length'
# expect: 1536
```

---

## 10. Validation gate before declaring PoC success

Run these checks in the deployed preview, not just locally. Record results in `POC_RESULTS.md` (new file, branch only).

1. **Cold load:** open the page in an incognito window with cache disabled. Confirm duckdb-wasm + parquet finish loading in < 5s on a typical broadband connection. Record load time.
2. **Retrieval sanity (3 queries):**
   - `"How did Venice 1500 couple to Antwerp 1585?"` → expect Venice, Antwerp, Genoa, bills-of-exchange cards in top 10.
   - `"What signals predicted the decline of the Bell System?"` → expect bell-system-att-1876 in top 5.
   - `"Which DM-era machines extracted attention as a resource?"` → expect platform/attention-economy cards.
3. **Primitive emission:** for each of the 3 queries, count the number of `<|machine|>`, `<|coupling|>`, etc. tokens in the response. Expect ≥ 3 distinct primitive types used per response. Confirm at least 80% of `<|machine|>` references resolve to a card ID present in the retrieved-cards list (no hallucinated cards).
4. **Latency:** end-to-end time from query submit to first streamed token < 2s. Total time to complete response < 15s.
5. **Cost:** record OpenAI dashboard spend after 20 test queries. Expect < $0.10.

**If 1-5 pass:** the primitives-grammar hypothesis is validated for the current corpus. Proceed to Stage 2 (entity graph) **or** return to `MVP_PLAN.md` Phase 2 with confidence.

**If primitives fail (hallucinated cards, no primitives emitted, garbled output):** the failure is the load-bearing finding. Document in `POC_RESULTS.md` what failed and which prompt variants were tried. Do **not** patch with prompt engineering for more than 2-3 iterations — the point of the PoC is to find out, not to force a pass.

---

## 11. Open questions for the user **[OPEN]**

These do **not** block Stage 1 execution but should be resolved before Stage 2:

1. **Public vs. gated demo.** The OpenAI API key is in the Worker; that is fine. But the demo URL itself — public or password-gated? At ~$0.005/query and gpt-4o-mini, abuse cost is bounded but not zero. Recommend: rate-limit by Cloudflare Turnstile or a simple header check for the public URL.
2. **Card selection for Stage 1.** Use all 234 cards, or curate ~50 cross-era exemplars? Recommendation: all 234 — the cost difference is $0.005 vs $0.015 in embeddings, and a broader corpus is more honest about retrieval quality.
3. **Domain.** Where does the demo live? Same domain as existing `site/` (whatever Pages project hosts it), or a subdomain? Affects only the user-visible URL.
4. **Stage 2 trigger.** What threshold of Stage-1 success commits us to Stage 2 vs. returning to the original MVP_PLAN local-llama path? Worth deciding before starting, to avoid sunk-cost continuation.

---

## 12. Decision log (so a fresh session does not re-litigate)

- **Why not HippoRAG-the-library?** Python-heavy, can't run in browser or Cloudflare Workers without Containers. Its core algorithm is reproducible in ~100 lines of SQL + JS at this scale. Revisit if cards > 5K.
- **Why not local llama.cpp now?** That's the MVP_PLAN.md endgame. The PoC tests whether the *interaction shape* (primitive grammar + retrieved cards) works at all; if it does, the cost of swapping gpt-4o-mini for a local 4B model later is small.
- **Why not VSS / duckpgq in browser?** Not in the duckdb-wasm default bundle. Custom builds are possible but unnecessary at 485 cards.
- **Why not Quack now?** Beta protocol, requires a Container deployment, no scale need at 485 cards.
- **Why Pages over Workers Sites?** Pages already auto-deploys this repo. Workers Sites would need a new wrangler setup with no benefit at this scale.
- **Why parquet over JSON?** DuckDB-Wasm reads parquet directly with one SQL call. JSON would need a parse step and lose embedding storage efficiency (parquet stores float arrays compactly).
- **Why same-origin parquet over R2?** Pages serves static files at the same origin → no CORS, no R2 bucket setup, repo-pull deploy already handles it. Move to R2 only if parquet exceeds Pages free-tier per-file limit (~25MB; we are nowhere near).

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

1. Read this file.
2. Skim `MVP_PLAN.md` §1 and §4 (primitive grammar + system prompt) — only those sections.
3. Skim 2-3 cards in `data/cards/` to understand schema flatness needed for parquet (`amsterdam-1650.yaml` is a good representative).
4. `uv add openai pyarrow && uv sync`.
5. Implement `scripts/build_poc_data.py` per §4.
6. Run it; confirm parquet output.
7. Implement `site/poc/index.html`, `site/poc/app.js`, `site/poc/prompts.js` per §5.
8. Implement `site/functions/api/embed.js` and `site/functions/api/llm.js` per §7.
9. `wrangler pages dev site` — verify locally.
10. Push branch; verify Pages preview.
11. Run §10 validation. Write `POC_RESULTS.md`.
12. Report back to user with the validation results.

**Do not** modify files under `research/`, `phase-*-TODO-*/`, or `prime_radiant/`. The PoC is additive to `site/` and `scripts/` only. The PoC must not affect any other phase of the project.
