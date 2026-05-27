"""Measure the HTTP wire overhead of the local /api/retrieve endpoint.

Replaces bench_quack_overhead.py after the architecture pivot (see retrieval.sql
header). Runs the canonical hybrid SQL two ways, 100 trials each:

  1. Direct  : duckdb.connect(prime_radiant_poc.duckdb) — same process call.
  2. HTTP    : urllib POST to scripts/serve.sh's /api/retrieve endpoint.

Requires `bash scripts/serve.sh` running in another terminal.

Appends an "HTTP overhead" section to data/poc/BENCH_RESULTS.md.

Run: `uv run python scripts/bench_http_overhead.py`
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import duckdb
import yaml
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "poc" / "prime_radiant_poc.duckdb"
SQL_PATH = ROOT / "site" / "inquiry" / "retrieval.sql"
SCENARIOS_PATH = ROOT / "tests" / "scenarios.yaml"
OUT_PATH = ROOT / "data" / "poc" / "BENCH_RESULTS.md"

EMBED_MODEL = "text-embedding-3-small"
TRIALS = 100
K = 10


def load_sql() -> str:
    return SQL_PATH.read_text().replace("{S}", "")


def open_direct() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(DB_PATH), read_only=True)
    con.execute("LOAD vss")
    con.execute("LOAD fts")
    con.execute("SET hnsw_enable_experimental_persistence = true")
    return con


def http_url() -> str:
    host = os.environ.get("RETRIEVE_HOST", "127.0.0.1")
    port = int(os.environ.get("RETRIEVE_PORT", "8000"))
    if host == "0.0.0.0":
        host = "127.0.0.1"
    return f"http://{host}:{port}/api/retrieve"


def bench_direct(con, sql, qvec, qtext) -> list[float]:
    times = []
    for _ in range(TRIALS):
        t0 = time.perf_counter()
        con.execute(sql, {"qvec": qvec, "qtext": qtext, "k": K}).fetchall()
        times.append((time.perf_counter() - t0) * 1000.0)
    return times


def bench_http(url, qvec, qtext) -> list[float]:
    body = json.dumps({"qvec": qvec, "qtext": qtext, "k": K}).encode("utf-8")
    times = []
    for _ in range(TRIALS):
        req = urllib.request.Request(
            url, data=body, method="POST",
            headers={"Content-Type": "application/json"},
        )
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=10) as r:
            r.read()
        times.append((time.perf_counter() - t0) * 1000.0)
    return times


def append_to_report(direct_times: list[float], http_times: list[float] | None, error: str | None):
    lines = ["", "## HTTP wire overhead (was POC_PLAN §13c Quack overhead)", ""]
    lines.append(f"_{TRIALS} trials each, canonical hybrid SQL._")
    lines.append("")
    lines.append("| mode | median ms | p99 ms | min ms | max ms |")
    lines.append("|---|---:|---:|---:|---:|")

    def row(name, ts):
        ts2 = sorted(ts)
        med = statistics.median(ts2)
        p99 = ts2[int(0.99 * len(ts2)) - 1]
        return f"| {name} | {med:.2f} | {p99:.2f} | {min(ts2):.2f} | {max(ts2):.2f} |"

    lines.append(row("direct (in-process)", direct_times))
    if http_times is not None:
        lines.append(row("via HTTP /api/retrieve", http_times))
        med_d = statistics.median(direct_times)
        med_h = statistics.median(http_times)
        lines.append("")
        lines.append(f"**Median HTTP overhead: {med_h - med_d:+.2f} ms** ({(med_h / med_d):.2f}× direct).")
    else:
        lines.append("")
        lines.append(f"_HTTP measurement skipped: {error}_")

    if OUT_PATH.exists():
        existing = OUT_PATH.read_text()
        for marker in ("## HTTP wire overhead", "## Quack wire overhead"):
            if marker in existing:
                existing = existing.split(marker, 1)[0].rstrip() + "\n"
                break
        OUT_PATH.write_text(existing + "\n".join(lines) + "\n")
    else:
        OUT_PATH.write_text("\n".join(lines) + "\n")


def main():
    load_dotenv(ROOT / ".env")
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("ERROR: OPENAI_API_KEY missing from .env (needed for query embedding)")

    client = OpenAI()
    sc = yaml.safe_load(SCENARIOS_PATH.read_text())["scenarios"][0]
    qtext = sc["query"]
    qvec = client.embeddings.create(model=EMBED_MODEL, input=qtext).data[0].embedding
    print(f"[bench] using scenario `{sc['id']}` as the timing payload")

    print(f"[direct] running {TRIALS} trials")
    direct_con = open_direct()
    direct_times = bench_direct(direct_con, load_sql(), qvec, qtext)
    print(f"[direct] median={statistics.median(direct_times):.2f}ms")
    direct_con.close()

    http_times = None
    http_error = None
    url = http_url()
    try:
        print(f"[http] target {url}")
        warm_req = urllib.request.Request(
            url, data=json.dumps({"qvec": qvec, "qtext": qtext, "k": K}).encode("utf-8"),
            method="POST", headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(warm_req, timeout=10) as r:
            j = json.loads(r.read())
            print(f"[http] warm: {len(j.get('cards', []))} cards in {j.get('elapsed_ms')} ms server-side")
        print(f"[http] running {TRIALS} trials")
        http_times = bench_http(url, qvec, qtext)
        print(f"[http] median={statistics.median(http_times):.2f}ms")
    except (urllib.error.URLError, ConnectionError, OSError) as e:
        http_error = str(e)
        print(f"[http] SKIPPED: {e}", file=sys.stderr)

    append_to_report(direct_times, http_times, http_error)
    print(f"[done] appended to {OUT_PATH}")


if __name__ == "__main__":
    main()
