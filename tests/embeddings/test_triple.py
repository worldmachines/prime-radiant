"""Tests for the TF-IDF + SVD triple embedding."""

from __future__ import annotations

import pickle
from pathlib import Path

from prime_radiant.embeddings.triple import (
    TRIPLE_EMB_DIM,
    compute_triple_emb,
    fit_triple_emb,
    save_triple_pipeline,
)


def _toy_triples() -> list[dict]:
    """Five tiny "cards" with overlapping predicate/object pairs."""
    return [
        {"subject": "machine:a", "predicate": ":hasMotor", "object": ":motor-pull"},
        {"subject": "machine:a", "predicate": ":hasEra", "object": ":era-mm"},
        {"subject": "machine:a", "predicate": ":hasTool", "object": "arsenal"},
        {"subject": "machine:b", "predicate": ":hasMotor", "object": ":motor-pull"},
        {"subject": "machine:b", "predicate": ":hasEra", "object": ":era-mm"},
        {"subject": "machine:b", "predicate": ":hasTool", "object": "bourse"},
        {"subject": "machine:c", "predicate": ":hasMotor", "object": ":motor-push"},
        {"subject": "machine:c", "predicate": ":hasEra", "object": ":era-dm"},
        {"subject": "machine:c", "predicate": ":hasTool", "object": "steam_engine"},
        {"subject": "machine:d", "predicate": ":hasMotor", "object": ":motor-push"},
        {"subject": "machine:d", "predicate": ":hasEra", "object": ":era-dm"},
        {"subject": "machine:e", "predicate": ":hasMotor", "object": ":motor-coast"},
        {"subject": "machine:e", "predicate": ":hasEra", "object": ":era-lm"},
        {"subject": "machine:e", "predicate": ":hasTool", "object": "neural_net"},
    ]


def test_returns_dim_vectors_per_card():
    vectors = compute_triple_emb(_toy_triples())
    assert len(vectors) == 5
    for cid, vec in vectors:
        assert isinstance(cid, str)
        assert len(vec) == TRIPLE_EMB_DIM
        assert all(isinstance(x, float) for x in vec)


def test_card_ids_are_sorted():
    vectors = compute_triple_emb(_toy_triples())
    ids = [cid for cid, _ in vectors]
    assert ids == sorted(ids)


def test_empty_triples_returns_empty_list():
    assert compute_triple_emb([]) == []


def test_pipeline_is_fitted_and_picklable(tmp_path: Path):
    vectors, pipeline = fit_triple_emb(_toy_triples())
    assert pipeline is not None
    path = tmp_path / "triple_svd.pkl"
    save_triple_pipeline(pipeline, path)
    assert path.exists()
    with path.open("rb") as fh:
        loaded = pickle.load(fh)
    assert hasattr(loaded, "transform")


def test_deterministic_given_corpus():
    """Same triples → same vectors (random_state pinned in fit_triple_emb)."""
    v1, _ = fit_triple_emb(_toy_triples())
    v2, _ = fit_triple_emb(_toy_triples())
    for (id1, vec1), (id2, vec2) in zip(v1, v2):
        assert id1 == id2
        for a, b in zip(vec1, vec2):
            assert abs(a - b) < 1e-9


def test_handles_tuple_form_triples():
    triples = [
        ("machine:a", ":hasMotor", ":motor-pull"),
        ("machine:b", ":hasMotor", ":motor-push"),
    ]
    vectors = compute_triple_emb(triples)
    assert len(vectors) == 2


def test_persist_to_writes_pickle(tmp_path: Path):
    out = tmp_path / "svd.pkl"
    compute_triple_emb(_toy_triples(), persist_to=str(out))
    assert out.exists() and out.stat().st_size > 0
