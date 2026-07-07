"""Tests for the Tier 0 kNN baseline (``prime_radiant.jepa.baseline``)."""

from __future__ import annotations

import numpy as np
import pytest

from prime_radiant.jepa import baseline as b

DB_PATH = "data/08_reporting/prime_radiant.duckdb"


def _embeddings_populated() -> bool:
    """True only if the DB exists AND its channels are non-null.

    The populated embeddings are a regenerable Step-0 artifact and are NOT
    committed (208 MB blob). On a fresh checkout the channels are NULL, so the
    integration test skips rather than fails. Run the embeddings pipeline to
    enable it: ``uv run kedro run --nodes=...,write_embeddings``.
    """
    from pathlib import Path

    if not Path(DB_PATH).exists():
        return False
    import duckdb

    con = duckdb.connect(DB_PATH, read_only=True)
    try:
        n = con.execute("SELECT count(*) FROM cards WHERE semantic_emb IS NOT NULL").fetchone()[0]
    except Exception:
        return False
    finally:
        con.close()
    return n > 0


# --------------------------------------------------------------------------- #
# unit: core math
# --------------------------------------------------------------------------- #
def test_cosine_distance_identical_is_zero():
    v = np.array([1.0, 2.0, 3.0])
    assert b.cosine_distance(v, v) == pytest.approx(0.0, abs=1e-9)


def test_cosine_distance_orthogonal_is_one():
    assert b.cosine_distance(np.array([1.0, 0.0]), np.array([0.0, 1.0])) == pytest.approx(1.0)


def test_cosine_distance_zero_vector_is_one():
    assert b.cosine_distance(np.zeros(3), np.array([1.0, 0.0, 0.0])) == 1.0


def test_onehot_shape_and_binary():
    keys = [("MM", "day", "corporeal"), ("MM", "day", "incorporeal")]
    m = b.onehot(keys)
    assert m.shape == (2, 4)  # MM, day, corporeal, incorporeal
    assert set(np.unique(m)).issubset({0.0, 1.0})
    assert m.sum() == 6  # 3 ones per row


def test_knn_residual_perfect_grouping_is_low():
    # Two categorical groups, each with a distinct constant embedding.
    # The k-NN mean over same-group neighbours reproduces the embedding -> ~0.
    rng = np.random.default_rng(0)
    a = np.tile([1.0, 0.0, 0.0, 0.0], (10, 1)) + rng.normal(0, 1e-4, (10, 4))
    c = np.tile([0.0, 1.0, 0.0, 0.0], (10, 1)) + rng.normal(0, 1e-4, (10, 4))
    embs = np.vstack([a, c])
    keys = [("g1",)] * 10 + [("g2",)] * 10
    res = b.knn_residuals(embs, b.onehot(keys), k=5)
    assert res.mean() < 0.05


def test_knn_residual_unstructured_is_high():
    # Random embeddings, single group -> neighbours carry no info -> high residual.
    rng = np.random.default_rng(1)
    embs = rng.normal(0, 1, (40, 16))
    keys = [("g",)] * 40
    res = b.knn_residuals(embs, b.onehot(keys), k=5)
    assert res.mean() > 0.3


def test_knn_excludes_self():
    # If self were included, a unique embedding would pull its own residual to 0.
    embs = np.array([[5.0, 5.0], [1.0, 0.0], [1.0, 0.0], [1.0, 0.0]])
    keys = [("g",)] * 4
    res = b.knn_residuals(embs, b.onehot(keys), k=3)
    # item 0's neighbours are all [1,0]; mean != [5,5] so residual is large.
    assert res[0] > 0.0


def test_summary_keys_and_verdict():
    s = b._summary(np.array([0.1, 0.1, 0.1]))
    assert s["verdict"] == "signal" and s["mean"] == pytest.approx(0.1)
    s2 = b._summary(np.array([0.5, 0.5, 0.5]))
    assert s2["verdict"] == "weak"


# --------------------------------------------------------------------------- #
# integration: real DuckDB (embeddings must be populated)
# --------------------------------------------------------------------------- #
@pytest.mark.skipif(
    not _embeddings_populated(),
    reason="embeddings not populated (regenerable Step-0 artifact, uncommitted)",
)
def test_run_baseline_on_real_db():
    # expected count = the source-of-truth card corpus, not a frozen snapshot
    from pathlib import Path

    n_corpus = len(list(Path("data/01_raw/cards").glob("*.yaml")))
    rep = b.run_baseline(DB_PATH, k=5)
    assert rep["n_cards"] == n_corpus
    assert set(rep["per_channel"]) == set(b.CHANNELS)
    for ch, s in rep["per_channel"].items():
        assert 0.0 <= s["mean"] <= 2.0, ch
        assert s["n"] == n_corpus, ch
    assert rep["snapshot_state_emb"]["n"] == rep["n_snapshots"]
    assert rep["verdict"] in {"signal", "weak", "mixed"}
