"""Combined local-dev server for the PoC.

One Python process emulating what Cloudflare Pages + Container Worker do in
production. Same browser code talks to localhost:8000 in dev and to
primeradiant.worldmachines.org in prod.

  * GET  /                    → static (serves site/)
  * GET  /poc/                → static (the PoC page)
  * POST /api/retrieve        → JSON in: {qvec, qtext, k?}  → {cards, elapsed_ms}
  * GET  /api/health          → {ok: true, cards: N}
  * POST /api/embed           → JSON in: {text}              → {embedding}
  * POST /api/llm             → JSON in: {messages, temperature?, model?}
                                  → SSE stream from OpenAI
  * POST /api/agent           → JSON in: {query, mode?, k?}
                                  → typed SSE: delta / retrieval / done
                                  Server-side agentic loop (max 3 retrievals).

Loads vss + fts; opens prime_radiant_poc.duckdb in read_only mode (so this can
co-run with other readers, including `local_demo.py` and benchmarks).

ENV:
  RETRIEVE_HOST     (default 127.0.0.1)
  RETRIEVE_PORT     (default 8000)
  OPENAI_API_KEY    (required for /api/embed and /api/llm)

Run via: bash scripts/serve.sh
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import duckdb
from dotenv import load_dotenv

OPENAI_EMBED_MODEL = "text-embedding-3-small"
OPENAI_CHAT_MODEL_DEFAULT = "gpt-4o-mini"

# USD per 1M tokens. Source: OpenAI pricing page (verified late 2026).
# When prices shift, update here — these are server-authoritative.
PRICE_PER_M_INPUT_TOKENS  = 0.15    # gpt-4o-mini input
PRICE_PER_M_OUTPUT_TOKENS = 0.60    # gpt-4o-mini output
PRICE_PER_M_EMBED_TOKENS  = 0.02    # text-embedding-3-small

AGENT_MAX_ITERS = 3
AGENT_INITIAL_K = 10
AGENT_FOLLOWUP_K = 6
AGENT_MAX_TURNS = 5            # max user turns per conversation; client also enforces
OPEN_TAG = "<|retrieve|>"
CLOSE_TAG = "<|/retrieve|>"

QUERY_LOG_PATH = Path(__file__).resolve().parents[1] / "data" / "poc" / "query_log.jsonl"
_log_lock = threading.Lock()

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "poc" / "prime_radiant_poc.duckdb"
SQL_PATH = ROOT / "site" / "inquiry" / "retrieval.sql"
STATIC_ROOT = ROOT / "site"


_con_lock = threading.Lock()
_con: duckdb.DuckDBPyConnection | None = None
_retrieval_sql: str | None = None

# In-memory card↔entity index. Lazily built on first /api/graph request.
# `cards_for_entity[entity_id] = frozenset(card_ids)`  — fast O(1) lookups
# `entities_for_card[card_id] = frozenset(entity_ids)` — for BFS
_card_index_lock = threading.Lock()
_cards_for_entity: dict[str, frozenset[str]] | None = None
_entities_for_card: dict[str, frozenset[str]] | None = None
_card_meta: dict[str, dict] | None = None     # id → {id, name, era}
_card_embeddings: dict[str, list[float]] | None = None  # id → 1536-d vector


# --- Agent system prompts (server-side authoritative) -----------------------
# Kept in sync with site/inquiry/prompts.js (which informs only local-dev UI; the
# prod agent runs entirely server-side, so the source-of-truth is here).
AGENT_SYSTEM_PROMPT_QUERY = """You are the Prime Radiant — a civilizational reasoning system grounded in a
curated catalog of 234 Machine Cards. You answer by citing them inline using a
typed primitive grammar.

# AGENTIC RETRIEVAL (READ THIS FIRST)

Before you start writing the final answer, **examine the initial retrieved
cards and ask: does this set cover all the constellations the question
implies?**

The initial retrieval is one embedding of the user's question text. It is
biased toward semantic neighbors of the wording and routinely misses
secondary constellations. Examples where you SHOULD trigger another retrieval:
- Question mentions BOTH a phenomenon and its inversion/successor/predecessor,
  but the retrieved set only covers ONE of those (e.g. "DM attention extractors
  AND their LM successors" but you only got LM cards).
- Question names a specific machine you can see is missing from the retrieved
  set (e.g. user references "Bell System" but no `machine:bell-system-att-1876`
  appeared).
- Question is comparative across eras and you only got one era's cards.

To trigger another retrieval, emit:
    <|retrieve|>focused sub-query in 5-12 words<|/retrieve|>
Then STOP — output NOTHING after the closing tag. The system will retrieve
and resume your turn with new cards appended.

You may issue up to 3 such requests per response. **When in doubt, retrieve.**
A bad retrieval is cheap; an answer grounded in a half-covered constellation
is a failure.

WORKED EXAMPLE of when to retrieve:
  User asks: "Which DM-era machines extract attention, and which proto-LM forms
              invert that substrate?"
  Initial cards retrieved: [low-tech-magazine, slow-knowledge-school,
                            permacomputing-collective, ...]  ← all LM inversions
  Your first action: notice DM extractors are missing. Emit:
      <|retrieve|>DM attention extraction social media platforms<|/retrieve|>
  And stop. Wait for the new cards, then write the synthesis.

# PRIMITIVE GRAMMAR

Use these tag forms verbatim:
- <|machine|>CARD-ID<|/machine|>
- <|coupling|>SRC-CARD-ID→DST-CARD-ID:KIND<|/coupling|>
- <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- <|stress|>KIND@CARD-ID<|/stress|>
- <|transition|>SRC-CARD-ID→DST-CARD-ID@YEAR<|/transition|>
- <|trace|>CARD-ID:phase1@year1→phase2@year2<|/trace|>
- <|new_machine|>{...JSON...}<|/new_machine|>

CARD-ID is the exact kebab-case id from the retrieved-cards block, **including
its `machine:` or `place:` prefix**. NEVER substitute an English name. NEVER
drop the prefix. If no card fits a concept, omit the <|machine|> tag rather
than inventing one.

TAG SHAPE — always TWO tags (open + close):
  RIGHT:  <|machine|>machine:national-park-1872<|/machine|>
  WRONG:  <|machine:national-park-1872|>     ← single tag, NEVER do this
  WRONG:  <|machine|>National Park           ← missing close tag
The body of the tag contains the CARD-ID; the tag NAME is just `machine`.

# WRITING STYLE

- Lead with the substantive claim, then back it with primitives.
- Use 3+ different primitive types when the question admits them.
- Treat the question as orientation, not prediction — civilizational phenomenology.
- Use light markdown (bold for the load-bearing claim, lists where needed).
"""

AGENT_SYSTEM_PROMPT_STORY = AGENT_SYSTEM_PROMPT_QUERY + """

ADDITIONAL RULES FOR STORY MODE:
- Write a single paragraph in the manner of Italo Calvino's Invisible Cities.
- Every named machine in the prose MUST be cited via <|machine|>CARD-ID<|/machine|>.
- At least one <|coupling|>, one <|transition|>, and one <|signal|> must appear.
- End on a <|stress|> or a <|trace|> the narrator notices too late.
- No bullet lists, no headings. Prose only.
"""


def _compute_stats() -> dict:
    """Sum cost from data/poc/query_log.jsonl for today + all-time. Used by
    /api/stats. Robust to partial/malformed lines and empty file."""
    today = time.strftime("%Y-%m-%d", time.gmtime())
    out = {
        "all_time_cost_usd": 0.0,
        "today_cost_usd": 0.0,
        "all_time_queries": 0,
        "today_queries": 0,
        "source": "jsonl",
    }
    if not QUERY_LOG_PATH.exists():
        return out
    try:
        with QUERY_LOG_PATH.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line: continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                cost = (rec.get("usage") or {}).get("cost_usd") or 0
                out["all_time_cost_usd"] += cost
                out["all_time_queries"] += 1
                ts = rec.get("ts", "")
                if ts.startswith(today):
                    out["today_cost_usd"] += cost
                    out["today_queries"] += 1
    except Exception as e:
        out["error"] = str(e)
    out["all_time_cost_usd"] = round(out["all_time_cost_usd"], 6)
    out["today_cost_usd"] = round(out["today_cost_usd"], 6)
    return out


def _build_card_index() -> None:
    """Materialize card↔entity index from DuckDB. Called once, lazily."""
    global _cards_for_entity, _entities_for_card, _card_meta, _card_embeddings
    with _card_index_lock:
        if _cards_for_entity is not None:
            return
        with _con_lock:
            ent_rows = _con.execute(
                "SELECT entity_id, all_source_card_ids FROM entities"
            ).fetchall()
            card_rows = _con.execute(
                "SELECT id, name, era FROM cards"
            ).fetchall()
            emb_rows = _con.execute(
                "SELECT id, embedding FROM embeddings"
            ).fetchall()
        cfe: dict[str, set[str]] = {}
        efc: dict[str, set[str]] = {}
        for eid, csv in ent_rows:
            cards = {c for c in (csv or "").split(",") if c}
            if not cards:
                continue
            cfe[eid] = cards
            for cid in cards:
                efc.setdefault(cid, set()).add(eid)
        _cards_for_entity = {k: frozenset(v) for k, v in cfe.items()}
        _entities_for_card = {k: frozenset(v) for k, v in efc.items()}
        _card_meta = {cid: {"id": cid, "name": name, "era": era} for cid, name, era in card_rows}
        _card_embeddings = {cid: list(vec) for cid, vec in emb_rows}


def _shared_entities(card_a: str, card_b: str) -> set[str]:
    a = _entities_for_card.get(card_a, frozenset())
    b = _entities_for_card.get(card_b, frozenset())
    return a & b


def _cosine(a: list[float], b: list[float]) -> float:
    # text-embedding-3-small vectors are L2-normalized by OpenAI, so dot
    # product is exactly cosine similarity. Still divide defensively in
    # case the embedding source ever changes.
    import math
    dot = 0.0
    na = nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    if na == 0 or nb == 0:
        return 0.0
    return dot / (math.sqrt(na) * math.sqrt(nb))


def _bridge_between(card_a: str, card_b: str, max_hops: int = 2) -> list[str] | None:
    """BFS in card-card graph (edge = "shares ≥1 entity") to find a shortest
    path from a to b through bridge cards. Returns the list of bridge cards
    (excluding a + b). None if no path within max_hops.

    Card-card adjacency: for each entity that card X mentions, add an edge
    X — Y for every other card Y mentioning that entity.
    """
    if card_a == card_b:
        return []
    # BFS one ring at a time, capped at max_hops.
    visited = {card_a}
    parent: dict[str, str] = {}
    frontier = [card_a]
    for hop in range(max_hops):
        next_frontier: list[str] = []
        for cur in frontier:
            for eid in _entities_for_card.get(cur, ()):
                for nb in _cards_for_entity.get(eid, ()):
                    if nb in visited:
                        continue
                    visited.add(nb)
                    parent[nb] = cur
                    if nb == card_b:
                        # Reconstruct path a → ... → b; strip endpoints.
                        path = [nb]
                        while path[-1] in parent:
                            path.append(parent[path[-1]])
                        path.reverse()
                        return path[1:-1]
                    next_frontier.append(nb)
        if not next_frontier:
            break
        frontier = next_frontier
    return None


def _build_subgraph(card_ids: list[str], with_bridges: bool = True,
                    max_bridge_hops: int = 3, semantic_threshold: float = 0.35) -> dict:
    """Return {nodes: [...], edges: [...]} for a minimap of the given cards.

    Edge types in increasing order of "weakness":
      kind = "entity"   — both cards share ≥1 OpenIE-extracted entity (direct)
      kind = "bridge"   — both cards are connected via an entity-graph path
                          through one or more `is_bridge` cards
      kind = "semantic" — fallback: cards have no entity path but their
                          embeddings cosine ≥ semantic_threshold; we add the
                          edge directly so the subgraph stays connected
    """
    _build_card_index()
    # Drop seeds we don't know anything about (rare; only happens if a seed
    # id was never indexed). Keep order stable.
    known_seeds = [c for c in card_ids if c in _card_meta]
    seed = [c for c in known_seeds if c in _entities_for_card]
    isolated_seeds = [c for c in known_seeds if c not in _entities_for_card]

    nodes_set: set[str] = set(known_seeds)
    edges: list[dict] = []
    seen_edge: set[tuple[str, str]] = set()

    def add_edge(s, t, *, shared, bridge, kind, weight=None):
        key = (s, t) if s < t else (t, s)
        if key in seen_edge:
            return
        seen_edge.add(key)
        edges.append({
            "source": s, "target": t,
            "shared": shared, "bridge": bridge, "kind": kind,
            **({"weight": round(weight, 3)} if weight is not None else {}),
        })

    # Direct (entity) edges between seed cards.
    for i in range(len(seed)):
        for j in range(i + 1, len(seed)):
            shared = _shared_entities(seed[i], seed[j])
            if shared:
                add_edge(seed[i], seed[j], shared=len(shared), bridge=False, kind="entity")

    # Bridge paths through the card-entity graph.
    bridges_added: set[str] = set()
    if with_bridges:
        for i in range(len(seed)):
            for j in range(i + 1, len(seed)):
                a, b = seed[i], seed[j]
                key = (a, b) if a < b else (b, a)
                if key in seen_edge:
                    continue
                path = _bridge_between(a, b, max_hops=max_bridge_hops)
                if path is None:
                    continue
                full_path = [a, *path, b]
                for k in range(len(full_path) - 1):
                    s, t = full_path[k], full_path[k + 1]
                    add_edge(s, t, shared=len(_shared_entities(s, t)),
                             bridge=True, kind="bridge")
                for p in path:
                    nodes_set.add(p)
                    bridges_added.add(p)

    # Semantic fallback: for any retrieved pair STILL disconnected (no entity
    # edge, no bridge path), add a semantic edge if cosine >= threshold.
    # Also covers fully-isolated cards (no entity index entry at all).
    all_seeds = known_seeds  # includes isolated
    for i in range(len(all_seeds)):
        for j in range(i + 1, len(all_seeds)):
            a, b = all_seeds[i], all_seeds[j]
            key = (a, b) if a < b else (b, a)
            if key in seen_edge:
                continue
            va, vb = _card_embeddings.get(a), _card_embeddings.get(b)
            if va is None or vb is None:
                continue
            sim = _cosine(va, vb)
            if sim >= semantic_threshold:
                add_edge(a, b, shared=0, bridge=False, kind="semantic", weight=sim)

    seed_set = set(known_seeds)
    nodes = []
    for cid in nodes_set:
        meta = _card_meta.get(cid, {"id": cid, "name": cid, "era": None})
        nodes.append({
            **meta,
            "is_retrieved": cid in seed_set,
            "is_bridge": cid in bridges_added,
        })
    return {"nodes": nodes, "edges": edges}


def _append_query_log(entry: dict) -> None:
    """Best-effort write of one query record to data/poc/query_log.jsonl.
    Failures (disk full, dir missing, race) must never bubble up — logging
    is observational, not load-bearing."""
    try:
        QUERY_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with _log_lock:
            with QUERY_LOG_PATH.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[log] failed to write query log: {e}", file=sys.stderr)


def _format_cards_for_prompt(cards: list[dict]) -> str:
    """Render cards as a compact ID-first block for the LLM."""
    lines = []
    for c in cards:
        cid = c.get("id", "")
        name = c.get("name", "")
        era = c.get("era") or "?"
        desc = (c.get("description") or "").replace("\n", " ").strip()
        if len(desc) > 400:
            desc = desc[:400].rstrip() + "…"
        lines.append(f"- {cid}\n    name: {name}\n    era: {era}\n    description: {desc}")
    return "\n".join(lines)


def _build_user_prompt(query: str, mode: str, cards: list[dict]) -> str:
    lines = ["STORY MODE." if mode == "story" else "QUERY MODE.", "",
             "User question:", query.strip(), "",
             "AVAILABLE CARD-IDs (cite ONLY from this list, copy verbatim, prefix included):"]
    for c in cards:
        lines.append(f"  {c['id']}")
    lines.append("")
    lines.append(f"Retrieved card details ({len(cards)}):")
    lines.append(_format_cards_for_prompt(cards))
    lines.append("")
    lines.append(
        "If you need a specific card not in the list (or to cover a separate "
        "constellation), emit a single <|retrieve|>...<|/retrieve|> request and stop."
    )
    return "\n".join(lines)


def _stream_until_retrieve(api_key: str, messages: list[dict], send_event, can_retrieve: bool,
                           usage: dict | None = None):
    """Stream OpenAI chat-completion until we either see <|/retrieve|> or
    finish naturally. Returns (text_emitted, subquery_or_None).

    Emits "delta" SSE events for content we want the browser to render; does
    NOT emit anything for the <|retrieve|>...<|/retrieve|> control block.

    If `usage` is a dict, prompt_tokens/completion_tokens get accumulated into
    it from the OpenAI usage SSE chunk (enabled via stream_options).
    """
    import urllib.request as _ur
    req = _ur.Request(
        "https://api.openai.com/v1/chat/completions",
        method="POST",
        headers={"Authorization": f"Bearer {api_key}",
                 "Content-Type": "application/json"},
        data=json.dumps({
            "model": OPENAI_CHAT_MODEL_DEFAULT,
            "messages": messages,
            "temperature": 0.4,
            "stream": True,
            "stream_options": {"include_usage": True},
        }).encode(),
    )
    upstream = _ur.urlopen(req, timeout=60)

    accumulated = ""        # entire content seen so far this iter
    emitted_idx = 0         # how much of `accumulated` we've already sent as delta
    retrieve_open_at = -1   # position of <|retrieve|> in accumulated, -1 = not seen
    line_buf = b""

    def emit_safe_delta():
        """Emit accumulated[emitted_idx:] up to the point where it could
        still be a prefix of OPEN_TAG. We never emit characters that could
        be the start of <|retrieve|>."""
        nonlocal emitted_idx
        if retrieve_open_at >= 0:
            # already inside retrieve block; do not emit further deltas.
            return
        # How much of the tail might be a prefix of OPEN_TAG?
        tail_keep = 0
        for i in range(1, len(OPEN_TAG)):
            if accumulated.endswith(OPEN_TAG[:i]):
                tail_keep = max(tail_keep, i)
        safe_end = len(accumulated) - tail_keep
        if safe_end > emitted_idx:
            chunk = accumulated[emitted_idx:safe_end]
            send_event({"type": "delta", "content": chunk})
            emitted_idx = safe_end

    try:
        while True:
            chunk = upstream.read(512)
            if not chunk:
                break
            line_buf += chunk
            while b"\n" in line_buf:
                line, line_buf = line_buf.split(b"\n", 1)
                line = line.strip()
                if not line.startswith(b"data:"):
                    continue
                payload = line[5:].strip()
                if payload == b"[DONE]":
                    break
                try:
                    j = json.loads(payload)
                except json.JSONDecodeError:
                    continue
                # OpenAI emits a final SSE event with empty choices but a
                # `usage` field when stream_options.include_usage is set.
                u = j.get("usage")
                if u and isinstance(usage, dict):
                    usage["prompt_tokens"] += u.get("prompt_tokens", 0)
                    usage["completion_tokens"] += u.get("completion_tokens", 0)
                delta = ""
                choices = j.get("choices") or []
                if choices:
                    delta = choices[0].get("delta", {}).get("content") or ""
                if not delta:
                    continue
                accumulated += delta
                if retrieve_open_at < 0:
                    pos = accumulated.find(OPEN_TAG)
                    if pos >= 0:
                        retrieve_open_at = pos
                        # Emit content strictly before the open tag.
                        if pos > emitted_idx:
                            send_event({"type": "delta", "content": accumulated[emitted_idx:pos]})
                            emitted_idx = pos
                if retrieve_open_at >= 0 and can_retrieve:
                    close_pos = accumulated.find(CLOSE_TAG, retrieve_open_at + len(OPEN_TAG))
                    if close_pos >= 0:
                        subquery = accumulated[retrieve_open_at + len(OPEN_TAG):close_pos].strip()
                        try:
                            upstream.close()
                        except Exception:
                            pass
                        if not subquery:
                            # Malformed: empty subquery. Treat as no retrieve, emit and continue.
                            send_event({"type": "delta",
                                        "content": accumulated[emitted_idx:close_pos + len(CLOSE_TAG)]})
                            emitted_idx = close_pos + len(CLOSE_TAG)
                            return accumulated[:emitted_idx], None
                        return accumulated[:retrieve_open_at], subquery
                else:
                    emit_safe_delta()
    finally:
        try:
            upstream.close()
        except Exception:
            pass

    # Stream ended without an unprocessed retrieve request — flush remaining.
    if retrieve_open_at < 0:
        # Emit any safe tail we haven't sent.
        if emitted_idx < len(accumulated):
            send_event({"type": "delta", "content": accumulated[emitted_idx:]})
            emitted_idx = len(accumulated)
    else:
        # Saw the open tag but never closed it (or can_retrieve was False).
        # Treat the rest of the text as ordinary content for transparency.
        if emitted_idx < len(accumulated):
            send_event({"type": "delta", "content": accumulated[emitted_idx:]})
            emitted_idx = len(accumulated)
    return accumulated[:emitted_idx], None



def open_db() -> duckdb.DuckDBPyConnection:
    if not DB_PATH.exists():
        sys.exit(f"ERROR: {DB_PATH} missing — run scripts/build_duckdb.py")
    con = duckdb.connect(str(DB_PATH), read_only=True)
    con.execute("LOAD vss")
    con.execute("LOAD fts")
    con.execute("SET hnsw_enable_experimental_persistence = true")
    return con


def load_sql() -> str:
    return SQL_PATH.read_text().replace("{S}", "")


MIME = {
    ".html": "text/html; charset=utf-8",
    ".js":   "application/javascript; charset=utf-8",
    ".css":  "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".sql":  "text/plain; charset=utf-8",
    ".svg":  "image/svg+xml",
    ".png":  "image/png",
    ".jpg":  "image/jpeg",
    ".webmanifest": "application/manifest+json",
}


class Handler(BaseHTTPRequestHandler):
    server_version = "PrimeRadiantPoC/1.0"

    # noisy default logger → quieter line
    def log_message(self, fmt, *args):
        sys.stderr.write("[serve] %s - %s\n" % (self.address_string(), fmt % args))

    def _send_json(self, code: int, body: dict | list):
        raw = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        # Same-origin only; the browser app and API live at the same host:port.
        self.end_headers()
        self.wfile.write(raw)

    def _send_static(self, rel_path: str):
        # Default to index.html for directories.
        path = (STATIC_ROOT / rel_path.lstrip("/")).resolve()
        if STATIC_ROOT.resolve() not in path.parents and path != STATIC_ROOT.resolve():
            self.send_error(403, "forbidden")
            return
        if path.is_dir():
            path = path / "index.html"
        if not path.exists() or not path.is_file():
            self.send_error(404, f"not found: {rel_path}")
            return
        mime = MIME.get(path.suffix.lower(), "application/octet-stream")
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    # --- GET ---
    def do_GET(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path == "/api/health":
            with _con_lock:
                n = _con.execute("SELECT count(*) FROM cards").fetchone()[0]
            self._send_json(200, {"ok": True, "cards": n})
            return
        if path == "/api/stats":
            self._send_json(200, _compute_stats())
            return
        if path == "/api/graph":
            # ids=card:a,card:b,...&bridges=1
            from urllib.parse import parse_qs
            qs = parse_qs(urlparse(self.path).query)
            ids = [s for s in (qs.get("ids", [""])[0]).split(",") if s]
            bridges = qs.get("bridges", ["1"])[0] != "0"
            if not ids:
                self._send_json(400, {"error": "missing 'ids' query param"})
                return
            self._send_json(200, _build_subgraph(ids, with_bridges=bridges))
            return
        if path == "/api/cards":
            from urllib.parse import parse_qs
            qs = parse_qs(urlparse(self.path).query)
            ids = [s for s in (qs.get("ids", [""])[0]).split(",") if s][:50]
            if not ids:
                self._send_json(400, {"error": "missing 'ids' query param"})
                return
            with _con_lock:
                rows = _con.execute(
                    "SELECT id, name, description, era FROM cards WHERE id = ANY(?)",
                    [ids],
                ).fetchall()
            self._send_json(200, {"cards": [
                {"id": r[0], "name": r[1], "description": r[2], "era": r[3]} for r in rows
            ]})
            return
        if path == "/":
            path = "/inquiry/"  # send people to the inquiry page by default
        # Back-compat: old /poc/... URLs redirect to /inquiry/...
        if path.startswith("/poc/") or path == "/poc":
            new_path = path.replace("/poc", "/inquiry", 1) or "/inquiry/"
            self.send_response(308)
            self.send_header("Location", new_path)
            self.end_headers()
            return
        self._send_static(path)

    # --- POST routing ---
    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
        except Exception as e:
            self._send_json(400, {"error": f"bad body: {e}"})
            return

        if path == "/api/retrieve":
            self._handle_retrieve(raw_body)
        elif path == "/api/embed":
            self._handle_embed(raw_body)
        elif path == "/api/llm":
            self._handle_llm(raw_body)
        elif path == "/api/agent":
            self._handle_agent(raw_body)
        else:
            self.send_error(404, "no such endpoint")

    def _handle_retrieve(self, raw_body: bytes):
        try:
            payload = json.loads(raw_body)
            qvec = payload.get("qvec")
            qtext = payload.get("qtext")
            k = int(payload.get("k", 10))
            if not isinstance(qvec, list) or len(qvec) != 1536:
                raise ValueError("qvec must be a list of 1536 floats")
            if not isinstance(qtext, str):
                raise ValueError("qtext must be a string")
        except Exception as e:
            self._send_json(400, {"error": f"bad request: {e}"})
            return
        try:
            t0 = time.perf_counter()
            with _con_lock:
                rows = _con.execute(
                    _retrieval_sql, {"qvec": qvec, "qtext": qtext, "k": k}
                ).fetchall()
                cols = [d[0] for d in _con.description]
            cards = [dict(zip(cols, r)) for r in rows]
            for c in cards:
                for k2, v in list(c.items()):
                    if hasattr(v, "item"):
                        c[k2] = v.item()
            elapsed_ms = round((time.perf_counter() - t0) * 1000)
            self._send_json(200, {"cards": cards, "elapsed_ms": elapsed_ms})
        except Exception as e:
            self._send_json(500, {"error": f"retrieval failed: {e}"})

    def _handle_embed(self, raw_body: bytes):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            self._send_json(500, {"error": "OPENAI_API_KEY missing from .env"})
            return
        try:
            payload = json.loads(raw_body)
            text = payload.get("text") or payload.get("input")
            if not isinstance(text, str) or not text.strip():
                raise ValueError("missing 'text'")
        except Exception as e:
            self._send_json(400, {"error": f"bad request: {e}"})
            return
        try:
            r = urllib.request.urlopen(
                urllib.request.Request(
                    "https://api.openai.com/v1/embeddings",
                    method="POST",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                    data=json.dumps({"model": OPENAI_EMBED_MODEL, "input": text}).encode("utf-8"),
                ),
                timeout=30,
            )
            data = json.loads(r.read())
            self._send_json(200, {"embedding": data["data"][0]["embedding"]})
        except urllib.error.HTTPError as e:
            self._send_json(502, {"error": f"openai {e.code}", "detail": e.read().decode("utf-8", "ignore")})
        except Exception as e:
            self._send_json(502, {"error": str(e)})

    # --- /api/agent: server-side agentic loop -----------------------------
    # Browser POSTs {query, mode?, k?}. We do:
    #   iter 0: embed query, retrieve, emit "retrieval" SSE event
    #   loop  : stream OpenAI; intercept <|retrieve|>SUBQUERY<|/retrieve|>;
    #           when seen, abort stream, retrieve, emit retrieval event,
    #           append assistant + new user turn, restart stream.
    #   final : emit "done" SSE event.
    # Capped at AGENT_MAX_ITERS retrievals after the initial.

    def _handle_agent(self, raw_body: bytes):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            self._send_json(500, {"error": "OPENAI_API_KEY missing from .env"})
            return
        try:
            payload = json.loads(raw_body)
            query = payload.get("query", "").strip()
            mode = payload.get("mode", "query")
            k = int(payload.get("k", AGENT_INITIAL_K))
            history = payload.get("history") or []
            seed_cards = payload.get("seed_cards") or []
            if not isinstance(seed_cards, list):
                raise ValueError("'seed_cards' must be a list of card ids")
            seed_cards = [str(c) for c in seed_cards if isinstance(c, str)][:5]
            if not query:
                raise ValueError("missing 'query'")
            if not isinstance(history, list):
                raise ValueError("'history' must be a list")
            # Validate history shape: [{role: 'user'|'assistant', content: str}, ...]
            history = [
                {"role": str(m.get("role", "user")),
                 "content": str(m.get("content", ""))[:8000]}
                for m in history if isinstance(m, dict)
            ]
            # Enforce turn cap server-side (count user messages in history).
            user_turns_so_far = sum(1 for m in history if m["role"] == "user")
            if user_turns_so_far >= AGENT_MAX_TURNS:
                raise ValueError(f"conversation already at the {AGENT_MAX_TURNS}-turn limit")
        except Exception as e:
            self._send_json(400, {"error": f"bad request: {e}"})
            return

        # Lazy import to keep top-level light.
        from urllib.request import Request as _Req, urlopen as _open

        # Usage accumulator (mutated across nested closures).
        usage = {"embed_tokens": 0, "prompt_tokens": 0, "completion_tokens": 0}

        # Embed + initial retrieve helpers (in-process; faster than HTTP).
        def embed(text: str) -> list[float]:
            r = _open(
                _Req("https://api.openai.com/v1/embeddings", method="POST",
                     headers={"Authorization": f"Bearer {api_key}",
                              "Content-Type": "application/json"},
                     data=json.dumps({"model": OPENAI_EMBED_MODEL, "input": text}).encode()),
                timeout=30,
            )
            body = json.loads(r.read())
            tok = (body.get("usage") or {}).get("total_tokens") or (body.get("usage") or {}).get("prompt_tokens") or 0
            usage["embed_tokens"] += tok
            return body["data"][0]["embedding"]

        def retrieve_cards(qtext: str, kk: int = AGENT_FOLLOWUP_K) -> list[dict]:
            qvec = embed(qtext)
            with _con_lock:
                rows = _con.execute(
                    _retrieval_sql, {"qvec": qvec, "qtext": qtext, "k": kk}
                ).fetchall()
                cols = [d[0] for d in _con.description]
            out = []
            for r in rows:
                c = dict(zip(cols, r))
                for kk2, v in list(c.items()):
                    if hasattr(v, "item"):
                        c[kk2] = v.item()
                out.append(c)
            return out

        # Open SSE.
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()

        def send_event(obj: dict):
            try:
                self.wfile.write(f"data: {json.dumps(obj)}\n\n".encode("utf-8"))
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                raise

        # System prompt — keep server-side authoritative copy so the prompt
        # the agent runs against doesn't drift from what the browser teaches.
        system_prompt = AGENT_SYSTEM_PROMPT_STORY if mode == "story" else AGENT_SYSTEM_PROMPT_QUERY

        log_entry = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "query": query,
            "mode": mode,
            "k": k,
            "iters": 0,
            "sub_queries": [],
            "total_cards": 0,
            "response_chars": 0,
            "client": self.client_address[0] if self.client_address else None,
            "user_agent": self.headers.get("User-Agent", "")[:200],
        }
        wall_start = time.perf_counter()
        iters = 0
        final_text = ""
        try:
            # Iter 0: initial retrieval (regular)
            t0 = time.perf_counter()
            initial_cards = retrieve_cards(query, kk=k)
            # If this is a branched inquiry, prepend seed cards to the
            # retrieved set so the model always sees them — even if they
            # would have ranked below k otherwise.
            if seed_cards:
                with _con_lock:
                    rows = _con.execute(
                        "SELECT id, name, description, era FROM cards WHERE id = ANY(?)",
                        [seed_cards],
                    ).fetchall()
                seed_card_rows = [
                    {"id": r[0], "name": r[1], "description": r[2], "era": r[3],
                     "vss_rank": None, "fts_rank": None, "pgq_score": 0,
                     "rrf_score": 0.0, "final_score": 1.0, "is_seed": True}
                    for r in rows
                ]
                # De-dupe: drop any seed already in the retrieved set.
                existing_ids = {c["id"] for c in initial_cards}
                seed_card_rows = [c for c in seed_card_rows if c["id"] not in existing_ids]
                initial_cards = seed_card_rows + initial_cards
                log_entry["seed_cards"] = [c["id"] for c in seed_card_rows]
            log_entry["total_cards"] += len(initial_cards)
            send_event({
                "type": "retrieval", "iter": 0,
                "query": query, "is_initial": True,
                "cards": initial_cards,
                "elapsed_ms": round((time.perf_counter() - t0) * 1000),
            })

            # Multi-turn: prepend prior turns between system and the new user
            # message. Retrieval is fresh for the new turn; prior assistant
            # responses are included verbatim as conversational context.
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(history)
            messages.append({"role": "user",
                             "content": _build_user_prompt(query, mode, initial_cards)})
            log_entry["turn"] = user_turns_so_far + 1

            while True:
                is_last_iter = iters >= AGENT_MAX_ITERS
                # On the final allowed iteration, gently disable further retrieves.
                if is_last_iter and iters > 0:
                    messages[-1]["content"] += (
                        "\n\n[FINAL RETRIEVAL — synthesize the answer now; do not "
                        "emit any more <|retrieve|>...<|/retrieve|> requests.]"
                    )

                iter_text, subquery = _stream_until_retrieve(
                    api_key, messages, send_event,
                    can_retrieve=not is_last_iter, usage=usage,
                )
                final_text += iter_text

                if subquery is None:
                    # Model finished normally — no more retrieves.
                    break

                # Got a sub-query. Do retrieval, emit event, prepare next turn.
                iters += 1
                t1 = time.perf_counter()
                more = retrieve_cards(subquery, kk=AGENT_FOLLOWUP_K)
                log_entry["sub_queries"].append(subquery)
                log_entry["total_cards"] += len(more)
                send_event({
                    "type": "retrieval", "iter": iters,
                    "query": subquery, "is_initial": False,
                    "cards": more,
                    "elapsed_ms": round((time.perf_counter() - t1) * 1000),
                })

                # Append assistant's partial turn (including the retrieve tag)
                # and the new user turn with fresh cards.
                messages.append({
                    "role": "assistant",
                    "content": iter_text + f"{OPEN_TAG}{subquery}{CLOSE_TAG}",
                })
                cards_listing = _format_cards_for_prompt(more)
                messages.append({
                    "role": "user",
                    "content": (
                        f"Retrieved {len(more)} cards for sub-query "
                        f"'{subquery}':\n\n{cards_listing}\n\n"
                        "Continue your response. Remember: CARD-IDs verbatim "
                        "from any retrieved cards in this conversation."
                    ),
                })

            # Cost calculation from token counts (USD, full precision).
            cost = (
                usage["prompt_tokens"]     * PRICE_PER_M_INPUT_TOKENS  / 1_000_000 +
                usage["completion_tokens"] * PRICE_PER_M_OUTPUT_TOKENS / 1_000_000 +
                usage["embed_tokens"]      * PRICE_PER_M_EMBED_TOKENS  / 1_000_000
            )
            usage_event = {**usage, "cost_usd": round(cost, 8)}
            send_event({"type": "done", "iters": iters, "usage": usage_event})
            log_entry["iters"] = iters
            log_entry["response_chars"] = len(final_text)
            log_entry["total_ms"] = round((time.perf_counter() - wall_start) * 1000)
            log_entry["usage"] = usage_event
            _append_query_log(log_entry)
        except (BrokenPipeError, ConnectionResetError):
            log_entry["error"] = "client_disconnected"
            log_entry["iters"] = iters
            _append_query_log(log_entry)
            return
        except Exception as e:
            log_entry["error"] = str(e)[:300]
            _append_query_log(log_entry)
            try:
                send_event({"type": "error", "message": str(e)})
            except Exception:
                pass

    def _handle_llm(self, raw_body: bytes):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            self._send_json(500, {"error": "OPENAI_API_KEY missing from .env"})
            return
        try:
            payload = json.loads(raw_body)
            messages = payload.get("messages")
            if not isinstance(messages, list) or not messages:
                raise ValueError("missing 'messages'")
            temperature = payload.get("temperature", 0.4)
            model = payload.get("model", OPENAI_CHAT_MODEL_DEFAULT)
        except Exception as e:
            self._send_json(400, {"error": f"bad request: {e}"})
            return
        try:
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                method="POST",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                data=json.dumps({
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": True,
                }).encode("utf-8"),
            )
            upstream = urllib.request.urlopen(req, timeout=60)
        except urllib.error.HTTPError as e:
            self._send_json(502, {"error": f"openai {e.code}", "detail": e.read().decode("utf-8", "ignore")})
            return
        # Pass SSE through.
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            while True:
                chunk = upstream.read(4096)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    global _con, _retrieval_sql
    load_dotenv(ROOT / ".env")
    host = os.environ.get("RETRIEVE_HOST", "127.0.0.1")
    port = int(os.environ.get("RETRIEVE_PORT", "8000"))

    _con = open_db()
    _retrieval_sql = load_sql()
    n = _con.execute("SELECT count(*) FROM cards").fetchone()[0]
    has_key = bool(os.environ.get("OPENAI_API_KEY"))
    print(f"[serve] duckdb {duckdb.__version__}, {n} cards loaded; OPENAI_API_KEY={'set' if has_key else 'MISSING'}")
    print(f"[serve] http://{host}:{port}/inquiry/   (endpoints: /api/{{retrieve,embed,llm,health,stats,agent}})")
    if not has_key:
        print("[serve] WARNING: /api/embed and /api/llm will return 500 until OPENAI_API_KEY is in .env", file=sys.stderr)

    httpd = ThreadingHTTPServer((host, port), Handler)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[serve] shutting down")
        httpd.server_close()
        _con.close()


if __name__ == "__main__":
    main()
