"""End-to-end test for the ``ingest_cards`` Kedro pipeline.

Runs the real pipeline against ``data/01_raw/cards/`` into a temporary
DuckDB file. Verifies the Tier 1 acceptance criteria from
``docs/IMPLEMENTATION_TIERS.md``.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def ingest_db(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Run the ingest pipeline once per module into a temp DuckDB.

    Uses ``KedroSession`` against an overridden ``params:duckdb_path`` so
    the run doesn't pollute ``data/08_reporting/``.
    """
    # Import lazily so this module can still be collected when kedro is
    # missing from the environment (the catch is `import kedro`).
    from kedro.framework.session import KedroSession  # noqa: WPS433
    from kedro.framework.startup import bootstrap_project  # noqa: WPS433

    bootstrap_project(REPO_ROOT)

    tmp_dir = tmp_path_factory.mktemp("ingest_e2e")
    db_path = tmp_dir / "prime_radiant.duckdb"
    # The pipeline also writes ingest_errors.json under the project — we
    # don't want the test polluting that. Run from a clean cwd.
    cwd = os.getcwd()
    os.chdir(REPO_ROOT)
    try:
        with KedroSession.create(
            project_path=REPO_ROOT,
            runtime_params={"duckdb_path": str(db_path)},
        ) as session:
            session.run(pipeline_name="ingest_cards")
    finally:
        os.chdir(cwd)

    assert db_path.exists(), "pipeline did not create the DuckDB file"
    return db_path


def _count(conn: duckdb.DuckDBPyConnection, sql: str) -> int:
    return conn.execute(sql).fetchone()[0]


def test_cards_count_at_least_209(ingest_db: Path) -> None:
    conn = duckdb.connect(str(ingest_db))
    try:
        assert _count(conn, "SELECT COUNT(*) FROM cards") >= 209
    finally:
        conn.close()


def test_snapshots_count_at_least_500(ingest_db: Path) -> None:
    conn = duckdb.connect(str(ingest_db))
    try:
        assert _count(conn, "SELECT COUNT(*) FROM snapshots") >= 500
    finally:
        conn.close()


def test_coupled_to_edges_count_at_least_500(ingest_db: Path) -> None:
    conn = duckdb.connect(str(ingest_db))
    try:
        assert _count(
            conn, "SELECT COUNT(*) FROM edges WHERE predicate = ':coupledTo'"
        ) >= 500
    finally:
        conn.close()


def test_snapshot_nodes_match_snapshot_count(ingest_db: Path) -> None:
    conn = duckdb.connect(str(ingest_db))
    try:
        n_snap = _count(conn, "SELECT COUNT(*) FROM snapshots")
        n_snap_nodes = _count(
            conn, "SELECT COUNT(*) FROM nodes WHERE kind = 'snapshot'"
        )
        assert n_snap_nodes == n_snap
    finally:
        conn.close()


def test_embedding_columns_are_null_in_tier1(ingest_db: Path) -> None:
    """Tier 2 populates these; Tier 1 must leave all five NULL."""
    conn = duckdb.connect(str(ingest_db))
    try:
        for col in (
            "semantic_emb",
            "state_emb",
            "triple_emb",
            "graph_emb_now",
            "graph_emb_causal",
        ):
            n_non_null = _count(
                conn, f"SELECT COUNT(*) FROM cards WHERE {col} IS NOT NULL"
            )
            assert n_non_null == 0, f"{col} should be NULL after Tier 1 ingest"
    finally:
        conn.close()


def test_cards_have_currency_index_and_is_active_set(ingest_db: Path) -> None:
    """Derived columns (§8.2 / §8.3) must be populated on every row."""
    conn = duckdb.connect(str(ingest_db))
    try:
        n_total = _count(conn, "SELECT COUNT(*) FROM cards")
        n_ci_null = _count(
            conn, "SELECT COUNT(*) FROM cards WHERE currency_index IS NULL"
        )
        n_active_null = _count(
            conn, "SELECT COUNT(*) FROM cards WHERE is_currently_active IS NULL"
        )
        assert n_total > 0
        assert n_ci_null == 0
        assert n_active_null == 0
    finally:
        conn.close()


def test_payload_is_round_trippable_json(ingest_db: Path) -> None:
    conn = duckdb.connect(str(ingest_db))
    try:
        payload = conn.execute(
            "SELECT payload FROM cards WHERE id = 'machine:venice-1500-maritime-trade'"
        ).fetchone()
        assert payload is not None
        # DuckDB returns JSON as a Python value already parsed.
        import json
        v = payload[0]
        if isinstance(v, str):
            v = json.loads(v)
        assert v.get("id") == "machine:venice-1500-maritime-trade"
    finally:
        conn.close()
