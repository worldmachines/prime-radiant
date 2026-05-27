"""Build data/poc/prime_radiant_poc.duckdb from the parquet artifacts.

Stage 1, POC_PLAN §4c:
  - Load vss + fts + duckpgq (+ quack on the server side; not required here).
  - Materialize cards / embeddings / entities / edges as tables.
  - Build HNSW vector index on embeddings.embedding (cosine).
  - Build HNSW vector index on entity_embeddings.embedding (cosine).
  - Build FTS BM25 index on cards (name + description).
  - duckpgq PROPERTY GRAPH definitions are session-scoped, so they live in
    serve_quack.sh (re-issued per server start), NOT here.

Idempotent: drops + recreates tables/indexes on every run.

Run: `uv run python scripts/build_duckdb.py`
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "poc"
DB_PATH = OUT_DIR / "prime_radiant_poc.duckdb"


REQUIRED_PARQUETS = [
    "cards.parquet",
    "embeddings.parquet",
    "entities.parquet",
    "edges.parquet",
    "entity_embeddings.parquet",
]


def load_extension(con, name: str, *, community: bool = False) -> None:
    """Install + load. Try core, fall back to community if requested."""
    try:
        if community:
            con.execute(f"INSTALL {name} FROM community")
        else:
            con.execute(f"INSTALL {name}")
        con.execute(f"LOAD {name}")
        print(f"[ext] loaded {name}{' (community)' if community else ''}")
    except Exception as e:
        if not community:
            print(f"[ext] core install of {name} failed ({e}); trying community", file=sys.stderr)
            con.execute(f"INSTALL {name} FROM community")
            con.execute(f"LOAD {name}")
            print(f"[ext] loaded {name} (community fallback)")
        else:
            raise


def main():
    print(f"[duckdb] version={duckdb.__version__}")
    for f in REQUIRED_PARQUETS:
        if not (OUT_DIR / f).exists():
            print(f"ERROR: missing {OUT_DIR / f} — run build_poc_data.py + extract_triples.py", file=sys.stderr)
            sys.exit(1)

    # Fresh build: overwrite the .duckdb file so HNSW/FTS indexes are clean.
    if DB_PATH.exists():
        DB_PATH.unlink()
        print(f"[reset] removed prior {DB_PATH.name}")

    con = duckdb.connect(str(DB_PATH))

    # --- extensions ---
    load_extension(con, "vss")
    load_extension(con, "fts")
    # NOTE: duckpgq has no osx_arm64 build for DuckDB 1.5.3 (verified via
    # INSTALL probe). retrieval.sql uses raw edges-table 1-hop expansion
    # instead of GRAPH_TABLE; POC_PLAN §5 explicitly allows this swap.
    # quack is needed only by the server, not at build time, so skip here.

    # HNSW persistence to disk requires this PRAGMA (experimental flag in 1.5.x).
    con.execute("SET hnsw_enable_experimental_persistence = true")

    # --- tables from parquet ---
    print("[load] cards / embeddings / entities / edges / entity_embeddings")
    con.execute(f"CREATE OR REPLACE TABLE cards    AS SELECT * FROM '{OUT_DIR / 'cards.parquet'}'")
    con.execute(f"""
        CREATE OR REPLACE TABLE embeddings AS
        SELECT id, input_sha, embedding::FLOAT[1536] AS embedding
        FROM '{OUT_DIR / 'embeddings.parquet'}'
    """)
    con.execute(f"CREATE OR REPLACE TABLE entities AS SELECT * FROM '{OUT_DIR / 'entities.parquet'}'")
    con.execute(f"CREATE OR REPLACE TABLE edges    AS SELECT * FROM '{OUT_DIR / 'edges.parquet'}'")
    con.execute(f"""
        CREATE OR REPLACE TABLE entity_embeddings AS
        SELECT entity_id, embedding::FLOAT[1536] AS embedding
        FROM '{OUT_DIR / 'entity_embeddings.parquet'}'
    """)

    # Sanity sizes.
    sizes = {}
    for t in ("cards", "embeddings", "entities", "edges", "entity_embeddings"):
        sizes[t] = con.sql(f"SELECT count(*) FROM {t}").fetchone()[0]
    print(f"[count] {sizes}")

    # --- HNSW vector index over card embeddings ---
    print("[index] HNSW cards (cosine)")
    con.execute("""
        CREATE INDEX cards_hnsw ON embeddings
        USING HNSW (embedding) WITH (metric = 'cosine')
    """)

    print("[index] HNSW entities (cosine)")
    con.execute("""
        CREATE INDEX entities_hnsw ON entity_embeddings
        USING HNSW (embedding) WITH (metric = 'cosine')
    """)

    # --- FTS BM25 over card name + description ---
    print("[index] FTS BM25 over cards(name, description)")
    con.execute("PRAGMA create_fts_index('cards', 'id', 'name', 'description', overwrite = 1)")

    # Smoke-test the FTS index.
    bm25 = con.sql("""
        SELECT id, fts_main_cards.match_bm25(id, 'amsterdam bourse') AS score
        FROM cards
        WHERE score > 0
        ORDER BY score DESC LIMIT 3
    """).fetchall()
    print(f"[smoke] bm25 'amsterdam bourse' top-3: {bm25}")

    # Smoke-test HNSW search.
    hnsw_smoke = con.sql("""
        SELECT id
        FROM embeddings
        ORDER BY array_cosine_distance(embedding, (SELECT embedding FROM embeddings WHERE id = 'place:amsterdam-1650'))
        LIMIT 5
    """).fetchall()
    print(f"[smoke] HNSW near amsterdam-1650: {[r[0] for r in hnsw_smoke]}")

    con.close()

    # Update BUILD_INFO
    info_path = OUT_DIR / "BUILD_INFO.json"
    info = json.loads(info_path.read_text()) if info_path.exists() else {}
    info["duckdb_built"] = True
    info["duckdb_table_sizes"] = sizes
    info_path.write_text(json.dumps(info, indent=2))
    print(f"[done] wrote {DB_PATH} ({DB_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
