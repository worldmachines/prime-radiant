"""Prime Radiant retrieval server — container build.

Adapted from scripts/_serve_app.py (the local-dev server). Differences:
  * No static-file serving (Cloudflare Pages handles site/).
  * No /api/embed or /api/llm (Pages Functions handle OpenAI).
  * .duckdb file lives at /app/prime_radiant_poc.duckdb (baked into image).
  * Reads retrieval SQL from an env var since site/inquiry/retrieval.sql isn't
    in the container; the SQL is short and rarely changes.

ENV:
  RETRIEVE_HOST  (default 0.0.0.0)
  RETRIEVE_PORT  (default 8000)
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import duckdb

DB_PATH = "/app/prime_radiant_poc.duckdb"

# Canonical hybrid retrieval SQL. Mirrors site/inquiry/retrieval.sql with the
# {S} placeholder substituted out. Inlined here so the container image
# doesn't need the rest of the repo. Update this whenever site/inquiry/retrieval.sql
# changes (deploy_container.sh diff-warns if they drift).
RETRIEVAL_SQL = """
WITH
vss_ranked AS (
    SELECT
        id AS card_id,
        row_number() OVER (ORDER BY array_cosine_distance(embedding, CAST($qvec AS FLOAT[1536]))) AS rank
    FROM embeddings
    QUALIFY rank <= 20
),
fts_scored AS (
    SELECT
        id AS card_id,
        fts_main_cards.match_bm25(id, $qtext) AS bm25
    FROM cards
    WHERE fts_main_cards.match_bm25(id, $qtext) IS NOT NULL
),
fts_ranked AS (
    SELECT
        card_id, bm25,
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
    FROM entities
    WHERE source_card_id IN (SELECT card_id FROM fused)
),
expanded_entities AS (
    SELECT object_id AS entity_id FROM edges
    WHERE subject_id IN (SELECT entity_id FROM seed_entities)
    UNION
    SELECT subject_id AS entity_id FROM edges
    WHERE object_id IN (SELECT entity_id FROM seed_entities)
),
pgq_cards AS (
    SELECT source_card_id AS card_id, COUNT(*) AS pgq_score
    FROM entities
    WHERE entity_id IN (SELECT entity_id FROM expanded_entities)
    GROUP BY source_card_id
)
SELECT
    c.id, c.name, c.description, c.era,
    f.vss_rank, f.fts_rank,
    COALESCE(p.pgq_score, 0) AS pgq_score,
    f.rrf_score,
    f.rrf_score AS final_score
FROM fused f
JOIN cards c ON c.id = f.card_id
LEFT JOIN pgq_cards p ON p.card_id = f.card_id
ORDER BY final_score DESC
LIMIT $k
"""


_con_lock = threading.Lock()
_con: duckdb.DuckDBPyConnection | None = None

_card_index_lock = threading.Lock()
_cards_for_entity: dict | None = None
_entities_for_card: dict | None = None
_card_meta: dict | None = None
_card_embeddings: dict | None = None


def _build_card_index():
    global _cards_for_entity, _entities_for_card, _card_meta, _card_embeddings
    with _card_index_lock:
        if _cards_for_entity is not None:
            return
        with _con_lock:
            ent_rows = _con.execute("SELECT entity_id, all_source_card_ids FROM entities").fetchall()
            card_rows = _con.execute("SELECT id, name, era FROM cards").fetchall()
            emb_rows = _con.execute("SELECT id, embedding FROM embeddings").fetchall()
        cfe, efc = {}, {}
        for eid, csv in ent_rows:
            cards = {c for c in (csv or "").split(",") if c}
            if not cards: continue
            cfe[eid] = cards
            for cid in cards:
                efc.setdefault(cid, set()).add(eid)
        _cards_for_entity = {k: frozenset(v) for k, v in cfe.items()}
        _entities_for_card = {k: frozenset(v) for k, v in efc.items()}
        _card_meta = {cid: {"id": cid, "name": name, "era": era} for cid, name, era in card_rows}
        _card_embeddings = {cid: list(vec) for cid, vec in emb_rows}


def _shared_entities(a, b):
    return _entities_for_card.get(a, frozenset()) & _entities_for_card.get(b, frozenset())


def _cosine(a, b):
    import math
    dot = na = nb = 0.0
    for x, y in zip(a, b):
        dot += x * y; na += x * x; nb += y * y
    return 0.0 if (na == 0 or nb == 0) else dot / (math.sqrt(na) * math.sqrt(nb))


def _bridge_between(a, b, max_hops=2):
    if a == b:
        return []
    visited = {a}
    parent = {}
    frontier = [a]
    for _ in range(max_hops):
        nxt = []
        for cur in frontier:
            for eid in _entities_for_card.get(cur, ()):
                for nb in _cards_for_entity.get(eid, ()):
                    if nb in visited: continue
                    visited.add(nb)
                    parent[nb] = cur
                    if nb == b:
                        path = [nb]
                        while path[-1] in parent: path.append(parent[path[-1]])
                        path.reverse()
                        return path[1:-1]
                    nxt.append(nb)
        if not nxt: break
        frontier = nxt
    return None


def _build_subgraph(card_ids, with_bridges=True, max_bridge_hops=3, semantic_threshold=0.35):
    _build_card_index()
    known = [c for c in card_ids if c in _card_meta]
    seed = [c for c in known if c in _entities_for_card]
    nodes_set = set(known)
    edges = []
    seen = set()

    def add(s, t, *, shared, bridge, kind, weight=None):
        key = (s, t) if s < t else (t, s)
        if key in seen: return
        seen.add(key)
        e = {"source": s, "target": t, "shared": shared, "bridge": bridge, "kind": kind}
        if weight is not None: e["weight"] = round(weight, 3)
        edges.append(e)

    for i in range(len(seed)):
        for j in range(i + 1, len(seed)):
            sh = _shared_entities(seed[i], seed[j])
            if sh:
                add(seed[i], seed[j], shared=len(sh), bridge=False, kind="entity")

    bridges_added = set()
    if with_bridges:
        for i in range(len(seed)):
            for j in range(i + 1, len(seed)):
                a, b = seed[i], seed[j]
                key = (a, b) if a < b else (b, a)
                if key in seen: continue
                path = _bridge_between(a, b, max_bridge_hops)
                if path is None: continue
                full = [a, *path, b]
                for k in range(len(full) - 1):
                    s, t = full[k], full[k + 1]
                    add(s, t, shared=len(_shared_entities(s, t)), bridge=True, kind="bridge")
                for p in path:
                    nodes_set.add(p)
                    bridges_added.add(p)

    # Semantic fallback for still-disconnected pairs (and fully-isolated cards).
    for i in range(len(known)):
        for j in range(i + 1, len(known)):
            a, b = known[i], known[j]
            key = (a, b) if a < b else (b, a)
            if key in seen: continue
            va, vb = _card_embeddings.get(a), _card_embeddings.get(b)
            if va is None or vb is None: continue
            sim = _cosine(va, vb)
            if sim >= semantic_threshold:
                add(a, b, shared=0, bridge=False, kind="semantic", weight=sim)

    seed_set = set(known)
    nodes = []
    for cid in nodes_set:
        meta = _card_meta.get(cid, {"id": cid, "name": cid, "era": None})
        nodes.append({**meta, "is_retrieved": cid in seed_set, "is_bridge": cid in bridges_added})
    return {"nodes": nodes, "edges": edges}


def open_db() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(DB_PATH, read_only=True)
    con.execute("LOAD vss")
    con.execute("LOAD fts")
    con.execute("SET hnsw_enable_experimental_persistence = true")
    return con


class Handler(BaseHTTPRequestHandler):
    server_version = "PrimeRadiantContainer/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[serve] %s - %s\n" % (self.address_string(), fmt % args))

    def _send_json(self, code, body):
        raw = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/api/health":
            with _con_lock:
                n = _con.execute("SELECT count(*) FROM cards").fetchone()[0]
            self._send_json(200, {"ok": True, "cards": n})
            return
        if path == "/api/graph":
            from urllib.parse import parse_qs
            qs = parse_qs(parsed.query)
            ids = [s for s in (qs.get("ids", [""])[0]).split(",") if s]
            bridges = qs.get("bridges", ["1"])[0] != "0"
            if not ids:
                self._send_json(400, {"error": "missing 'ids' query param"})
                return
            self._send_json(200, _build_subgraph(ids, with_bridges=bridges))
            return
        if path == "/api/cards":
            from urllib.parse import parse_qs
            qs = parse_qs(parsed.query)
            ids = [s for s in (qs.get("ids", [""])[0]).split(",") if s][:50]
            if not ids:
                self._send_json(400, {"error": "missing 'ids' query param"})
                return
            with _con_lock:
                rows = _con.execute(
                    "SELECT id, name, description, era FROM cards WHERE id = ANY(?)",
                    [ids],
                ).fetchall()
            cards = [{"id": r[0], "name": r[1], "description": r[2], "era": r[3]} for r in rows]
            self._send_json(200, {"cards": cards})
            return
        self.send_error(404, "no such endpoint")

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/retrieve":
            self.send_error(404, "no such endpoint")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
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
                    RETRIEVAL_SQL, {"qvec": qvec, "qtext": qtext, "k": k}
                ).fetchall()
                cols = [d[0] for d in _con.description]
            cards = [dict(zip(cols, r)) for r in rows]
            for c in cards:
                for k2, v in list(c.items()):
                    if hasattr(v, "item"):
                        c[k2] = v.item()
            self._send_json(200, {"cards": cards, "elapsed_ms": round((time.perf_counter() - t0) * 1000)})
        except Exception as e:
            self._send_json(500, {"error": f"retrieval failed: {e}"})


def main():
    global _con
    host = os.environ.get("RETRIEVE_HOST", "0.0.0.0")
    port = int(os.environ.get("RETRIEVE_PORT", "8000"))

    _con = open_db()
    n = _con.execute("SELECT count(*) FROM cards").fetchone()[0]
    print(f"[container] duckdb {duckdb.__version__}, {n} cards loaded; listening {host}:{port}", flush=True)

    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.serve_forever()


if __name__ == "__main__":
    main()
