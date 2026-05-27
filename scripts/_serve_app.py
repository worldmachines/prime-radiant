"""Combined local-dev server for the PoC.

One Python process emulating what Cloudflare Pages + Container Worker do in
production. Same browser code talks to localhost:8000 in dev and to
primeradiant.aneeshsathe.com in prod.

  * GET  /                    → static (serves site/)
  * GET  /poc/                → static (the PoC page)
  * POST /api/retrieve        → JSON in: {qvec, qtext, k?}  → {cards, elapsed_ms}
  * GET  /api/health          → {ok: true, cards: N}
  * POST /api/embed           → JSON in: {text}              → {embedding}
                                  (in prod, this lives in functions/api/embed.js)
  * POST /api/llm             → JSON in: {messages, temperature?, model?}
                                  → SSE stream from OpenAI
                                  (in prod, this lives in functions/api/llm.js)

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

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "poc" / "prime_radiant_poc.duckdb"
SQL_PATH = ROOT / "site" / "poc" / "retrieval.sql"
STATIC_ROOT = ROOT / "site"


_con_lock = threading.Lock()
_con: duckdb.DuckDBPyConnection | None = None
_retrieval_sql: str | None = None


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
        if path == "/":
            path = "/poc/"  # send people to the PoC by default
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
    print(f"[serve] http://{host}:{port}/poc/   (endpoints: /api/{{retrieve,embed,llm,health}})")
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
