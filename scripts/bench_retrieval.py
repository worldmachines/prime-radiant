"""Retrieval benchmark (POC_PLAN §13b).

Runs each scenario in tests/scenarios.yaml through 5 retrieval modes:

    plain        Brute-force array_distance (no HNSW).
    vss          HNSW cosine only (top-K).
    fts          BM25 only (top-K).
    hybrid       VSS + FTS via Reciprocal Rank Fusion (RRF, k=60).
    hybrid+pgq   hybrid + 1-hop edge expansion through entities table
                 (this is the canonical site/inquiry/retrieval.sql path).

For each (scenario, mode) pair records:
    - latency_ms
    - top-10 card IDs
    - recall@5 against must_appear_in_top_10
    - recall@10 against must_appear_in_top_10

Writes data/poc/BENCH_RESULTS.md with a summary table + per-scenario detail.

Embeddings for each scenario's query text are computed once using the OpenAI
realtime embedding API (text-embedding-3-small). Cost: ~$0.0002 per full run.

Run: `uv run python scripts/bench_retrieval.py`
"""

from __future__ import annotations

import os
import sys
import time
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
K = 10
TRIALS_PER_MODE = 3  # take median latency


def open_db() -> duckdb.DuckDBPyConnection:
    if not DB_PATH.exists():
        sys.exit(f"ERROR: {DB_PATH} missing — run scripts/build_duckdb.py")
    con = duckdb.connect(str(DB_PATH), read_only=True)
    con.execute("LOAD vss")
    con.execute("LOAD fts")
    con.execute("SET hnsw_enable_experimental_persistence = true")
    return con


def load_scenarios() -> list[dict]:
    data = yaml.safe_load(SCENARIOS_PATH.read_text())
    return data["scenarios"]


def load_hybrid_pgq_sql() -> str:
    return SQL_PATH.read_text().replace("{S}", "")


SQL_PLAIN = """
SELECT id, array_cosine_distance(embedding, CAST($qvec AS FLOAT[1536])) AS dist
FROM embeddings
ORDER BY dist
LIMIT $k
"""

SQL_VSS = """
SELECT id, array_cosine_distance(embedding, CAST($qvec AS FLOAT[1536])) AS dist
FROM embeddings
ORDER BY array_cosine_distance(embedding, CAST($qvec AS FLOAT[1536]))
LIMIT $k
"""

SQL_FTS = """
SELECT id, fts_main_cards.match_bm25(id, $qtext) AS bm25
FROM cards
WHERE fts_main_cards.match_bm25(id, $qtext) IS NOT NULL
  AND fts_main_cards.match_bm25(id, $qtext) > 0
ORDER BY bm25 DESC
LIMIT $k
"""

SQL_HYBRID = """
WITH
vss_ranked AS (
    SELECT id AS card_id,
           row_number() OVER (ORDER BY array_cosine_distance(embedding, CAST($qvec AS FLOAT[1536]))) AS rank
    FROM embeddings
    QUALIFY rank <= 20
),
fts_scored AS (
    SELECT id AS card_id, fts_main_cards.match_bm25(id, $qtext) AS bm25
    FROM cards
    WHERE fts_main_cards.match_bm25(id, $qtext) IS NOT NULL
),
fts_ranked AS (
    SELECT card_id, row_number() OVER (ORDER BY bm25 DESC) AS rank
    FROM fts_scored
    WHERE bm25 > 0
    QUALIFY rank <= 20
),
fused AS (
    SELECT card_id, SUM(1.0 / (60 + rank)) AS rrf_score
    FROM (
        SELECT card_id, rank FROM vss_ranked
        UNION ALL
        SELECT card_id, rank FROM fts_ranked
    )
    GROUP BY card_id
)
SELECT card_id AS id, rrf_score AS score
FROM fused
ORDER BY rrf_score DESC
LIMIT $k
"""


def explain_disable_hnsw(con):
    """For the 'plain' mode we want pure scan; HNSW would short-circuit array_distance.
    DuckDB picks HNSW automatically when an index exists. Drop the index in a
    side-table copy for the plain benchmark to be apples-to-apples.
    """
    con.execute("CREATE OR REPLACE TEMP TABLE plain_embeddings AS SELECT * FROM embeddings")
    return "plain_embeddings"


def time_query(con, sql, params, *, trials=TRIALS_PER_MODE):
    latencies = []
    last_rows = []
    for _ in range(trials):
        t0 = time.perf_counter()
        last_rows = con.execute(sql, params).fetchall()
        latencies.append((time.perf_counter() - t0) * 1000.0)
    latencies.sort()
    median = latencies[len(latencies) // 2]
    p99 = max(latencies)
    return median, p99, last_rows


def recall_at(retrieved_ids: list[str], must: list[str], k: int) -> float:
    if not must:
        return float("nan")
    top = set(retrieved_ids[:k])
    hit = sum(1 for m in must if m in top)
    return hit / len(must)


def embed_queries(client: OpenAI, scenarios: list[dict]) -> dict[str, list[float]]:
    """Batch embed all scenario queries in one realtime call (small enough)."""
    inputs = [s["query"] for s in scenarios]
    r = client.embeddings.create(model=EMBED_MODEL, input=inputs)
    return {s["id"]: r.data[i].embedding for i, s in enumerate(scenarios)}


def main():
    load_dotenv(ROOT / ".env")
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("ERROR: OPENAI_API_KEY missing from .env")
    client = OpenAI()

    scenarios = load_scenarios()
    print(f"[bench] {len(scenarios)} scenarios; embedding queries")
    qvecs = embed_queries(client, scenarios)

    con = open_db()
    plain_tbl = explain_disable_hnsw(con)
    sql_plain_temp = SQL_PLAIN.replace("embeddings", plain_tbl)
    hybrid_pgq_sql = load_hybrid_pgq_sql()

    # Per-mode params: DuckDB rejects unused named parameters.
    modes = [
        ("plain",      sql_plain_temp,  ("qvec",)),
        ("vss",        SQL_VSS,         ("qvec",)),
        ("fts",        SQL_FTS,         ("qtext",)),
        ("hybrid",     SQL_HYBRID,      ("qvec", "qtext")),
        ("hybrid+pgq", hybrid_pgq_sql,  ("qvec", "qtext")),
    ]

    results = []  # (scenario, mode, latency_ms, p99_ms, top_ids, recall@5, recall@10)

    for s in scenarios:
        qvec = qvecs[s["id"]]
        qtext = s["query"]
        must = s.get("must_appear_in_top_10") or []
        print(f"\n[scenario] {s['id']} ({s['category']}) must={len(must)}")
        for mode_name, sql, required in modes:
            full_params = {"qvec": qvec, "qtext": qtext, "k": K}
            params = {p: full_params[p] for p in required if p != "k"}
            params["k"] = K
            try:
                median, p99, rows = time_query(con, sql, params)
                top_ids = [r[0] for r in rows]
                r5 = recall_at(top_ids, must, 5)
                r10 = recall_at(top_ids, must, 10)
                print(f"   {mode_name:12s} median={median:7.2f}ms p99={p99:7.2f}ms r@5={r5:.2f} r@10={r10:.2f}")
                results.append({
                    "scenario": s["id"],
                    "category": s["category"],
                    "mode": mode_name,
                    "latency_ms": median,
                    "p99_ms": p99,
                    "top_ids": top_ids,
                    "must": must,
                    "recall_at_5": r5,
                    "recall_at_10": r10,
                })
            except Exception as e:
                print(f"   {mode_name:12s} ERROR: {e}")
                results.append({
                    "scenario": s["id"],
                    "category": s["category"],
                    "mode": mode_name,
                    "error": str(e),
                })

    write_report(results)
    print(f"\n[done] wrote {OUT_PATH}")


def write_report(results: list[dict]):
    import statistics
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    modes = ["plain", "vss", "fts", "hybrid", "hybrid+pgq"]
    by_mode: dict[str, list[dict]] = {m: [] for m in modes}
    for r in results:
        if "error" in r:
            continue
        by_mode[r["mode"]].append(r)

    lines = []
    lines.append("# Prime Radiant PoC — Retrieval Benchmark Results")
    lines.append("")
    lines.append(f"_Built from `tests/scenarios.yaml` ({sum(1 for r in results if r['mode'] == 'plain')} scenarios) ×"
                 f" 5 modes × {TRIALS_PER_MODE} trials (median latency reported)._")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| mode | median ms | p99 ms | recall@5 | recall@10 |")
    lines.append("|---|---:|---:|---:|---:|")
    for m in modes:
        rows = by_mode[m]
        if not rows:
            lines.append(f"| {m} | — | — | — | — |")
            continue
        med = statistics.median(r["latency_ms"] for r in rows)
        p99 = max(r["p99_ms"] for r in rows)
        r5 = statistics.mean(r["recall_at_5"] for r in rows)
        r10 = statistics.mean(r["recall_at_10"] for r in rows)
        lines.append(f"| {m} | {med:.2f} | {p99:.2f} | {r5:.3f} | {r10:.3f} |")
    lines.append("")
    lines.append("## Per-scenario detail")
    by_scenario: dict[str, list[dict]] = {}
    for r in results:
        by_scenario.setdefault(r["scenario"], []).append(r)
    for sid, rows in by_scenario.items():
        lines.append("")
        lines.append(f"### {sid}")
        must = rows[0].get("must") or []
        lines.append(f"`must_appear_in_top_10`: {', '.join(must) if must else '(none)'}")
        lines.append("")
        lines.append("| mode | ms | r@5 | r@10 | top-10 |")
        lines.append("|---|---:|---:|---:|---|")
        for r in rows:
            if "error" in r:
                lines.append(f"| {r['mode']} | — | — | — | ERROR: {r['error'][:80]} |")
            else:
                top = ", ".join(r["top_ids"][:10])
                lines.append(
                    f"| {r['mode']} | {r['latency_ms']:.1f} | {r['recall_at_5']:.2f} | "
                    f"{r['recall_at_10']:.2f} | {top} |"
                )

    lines.append("")
    lines.append("## Method notes")
    lines.append("- `plain` runs `array_distance` over a TEMP-table copy of `embeddings` so the HNSW index is bypassed (apples-to-apples scan).")
    lines.append("- `hybrid` is VSS-top20 + FTS-top20 fused with Reciprocal Rank Fusion (k=60), final top-10.")
    lines.append("- `hybrid+pgq` is the canonical `site/inquiry/retrieval.sql` — RRF fused, then 1-hop edge expansion through `entities`/`edges`, then re-score. (We use raw edge expansion instead of duckpgq GRAPH_TABLE per POC_PLAN §5's allowance to swap if simpler.)")
    lines.append("- Latency is median of N=3 trials; p99 reported as max-of-3. Run on the same machine as the .duckdb file (no Quack round-trip; see `bench_quack_overhead.py`).")

    OUT_PATH.write_text("\n".join(lines))


if __name__ == "__main__":
    main()
