"""Tests for the semantic embedding wrapper.

CF calls are stubbed via monkeypatch so the suite runs offline.
"""

from __future__ import annotations

import pytest

from prime_radiant.embeddings import semantic as semantic_mod
from prime_radiant.embeddings.semantic import (
    SEMANTIC_EMB_DIM,
    build_semantic_input,
    compute_semantic_emb,
)


def _venice_like_card() -> dict:
    return {
        "id": "machine:venice-1500-maritime-trade",
        "description": "Class card for the Venetian Republic.",
        "organizational_history": [
            {"notes": "Serrata 1297 — closed Patrician Republic"},
            {"notes": "Doge with consular checks 1032-1297"},
        ],
        "tool_set_generations": [
            {"notes": "Crusade-era tool set; Arsenal established 1104."},
            {"notes": "Apogee tool set; Aldine Press 1494."},
        ],
        "cross_era_couplings": [
            {"observable_signal": "Bills of exchange — Rialto circuit"}
        ],
    }


def test_build_semantic_input_concatenates_all_prose():
    text = build_semantic_input(_venice_like_card())
    assert "Venetian Republic" in text
    assert "Serrata" in text
    assert "Aldine Press" in text
    assert "Rialto" in text


def test_build_semantic_input_handles_empty_card():
    text = build_semantic_input({"id": "machine:empty"})
    assert text == ""


def test_compute_semantic_emb_returns_vectors(monkeypatch):
    """With a stubbed CF call, every card gets a 768d vector."""
    captured: list[list[str]] = []

    def fake_embed_batch(texts, **kwargs):
        captured.append(list(texts))
        return [[float(i) / SEMANTIC_EMB_DIM] * SEMANTIC_EMB_DIM for i in range(len(texts))]

    monkeypatch.setattr(semantic_mod, "embed_batch", fake_embed_batch)

    cards = [
        _venice_like_card(),
        {"id": "machine:b", "description": "Second card."},
    ]
    result = compute_semantic_emb(cards, batch_size=2)
    assert len(result) == 2
    assert [r[0] for r in result] == [
        "machine:venice-1500-maritime-trade",
        "machine:b",
    ]
    assert all(len(r[1]) == SEMANTIC_EMB_DIM for r in result)


def test_compute_semantic_emb_skips_cards_without_id(monkeypatch):
    monkeypatch.setattr(
        semantic_mod,
        "embed_batch",
        lambda texts, **kwargs: [[0.0] * SEMANTIC_EMB_DIM for _ in texts],
    )
    result = compute_semantic_emb([{"description": "no id here"}], batch_size=4)
    assert result == []


def test_compute_semantic_emb_graceful_on_cf_failure(monkeypatch):
    def fake_embed_batch(texts, **kwargs):
        raise RuntimeError("CF down")

    monkeypatch.setattr(semantic_mod, "embed_batch", fake_embed_batch)
    cards = [{"id": "machine:a", "description": "hello"}]
    result = compute_semantic_emb(cards, batch_size=4)
    assert len(result) == 1
    assert result[0][0] == "machine:a"
    assert result[0][1] == [0.0] * SEMANTIC_EMB_DIM


def test_compute_semantic_emb_empty_input():
    assert compute_semantic_emb([]) == []


def test_compute_semantic_emb_batches(monkeypatch):
    """Cards beyond ``batch_size`` are split into multiple CF calls."""
    call_count = {"n": 0}

    def fake_embed_batch(texts, **kwargs):
        call_count["n"] += 1
        return [[0.5] * SEMANTIC_EMB_DIM for _ in texts]

    monkeypatch.setattr(semantic_mod, "embed_batch", fake_embed_batch)
    cards = [{"id": f"machine:{i}", "description": f"card {i}"} for i in range(5)]
    compute_semantic_emb(cards, batch_size=2)
    assert call_count["n"] == 3  # 2 + 2 + 1
