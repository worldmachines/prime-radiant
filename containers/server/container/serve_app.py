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
        path = urlparse(self.path).path
        if path == "/api/health":
            with _con_lock:
                n = _con.execute("SELECT count(*) FROM cards").fetchone()[0]
            self._send_json(200, {"ok": True, "cards": n})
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
