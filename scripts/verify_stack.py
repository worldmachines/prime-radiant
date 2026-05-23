"""Verify the DuckDB+VSS plumbing works end-to-end.

Creates / replaces data/prime_radiant.duckdb with a *probe* table only —
no real card schema yet (that's Phase 0, gated on research findings).
Builds an HNSW index over 3 synthetic 768-dim vectors and runs a
nearest-neighbor query as a smoke test.

Run from the project root:
    uv run python scripts/verify_stack.py
"""
from __future__ import annotations

import os
from pathlib import Path

import duckdb
import numpy as np

DB_PATH = Path(os.environ.get("DUCKDB_PATH", "data/prime_radiant.duckdb"))
DIM = 768  # gemma3-embedding output dimensionality


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    con = duckdb.connect(str(DB_PATH))

    con.execute("INSTALL vss;")
    con.execute("LOAD vss;")
    con.execute("SET hnsw_enable_experimental_persistence = true;")

    con.execute(
        f"""
        CREATE TABLE probe (
            id        VARCHAR PRIMARY KEY,
            label     VARCHAR,
            embedding FLOAT[{DIM}]
        );
        """
    )

    rng = np.random.default_rng(seed=42)
    rows = [
        ("probe-a", "synthetic-modernity", rng.standard_normal(DIM).astype("float32").tolist()),
        ("probe-b", "synthetic-divergence", rng.standard_normal(DIM).astype("float32").tolist()),
        ("probe-c", "synthetic-liveness", rng.standard_normal(DIM).astype("float32").tolist()),
    ]
    con.executemany("INSERT INTO probe VALUES (?, ?, ?);", rows)

    con.execute("CREATE INDEX probe_hnsw ON probe USING HNSW (embedding);")

    query = rng.standard_normal(DIM).astype("float32").tolist()
    result = con.execute(
        f"""
        SELECT id, label, array_distance(embedding, ?::FLOAT[{DIM}]) AS dist
        FROM probe
        ORDER BY dist
        LIMIT 1;
        """,
        [query],
    ).fetchall()

    con.close()

    assert len(result) == 1, "VSS query returned no rows"
    rid, label, dist = result[0]
    print(f"VSS probe OK — nearest: id={rid} label={label} dist={dist:.4f}")
    print(f"DuckDB file written to: {DB_PATH.resolve()}")


if __name__ == "__main__":
    main()
