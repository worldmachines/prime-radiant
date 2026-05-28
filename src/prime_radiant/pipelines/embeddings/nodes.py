"""Nodes for the embeddings pipeline.

Calls into ``prime_radiant.embeddings.*`` primitives + ``prime_radiant.cf_workers``
for the semantic channel. v0.1: signatures only — see ``docs/CARD_TO_KG.md`` §9.
"""

from __future__ import annotations

from typing import Any


def compute_semantic_emb(cards: list[dict[str, Any]]) -> list[dict]:
    """768d via @cf/google/embeddinggemma-300m. See CARD_TO_KG §9, §10."""
    raise NotImplementedError("CARD_TO_KG §9 — Phase 2")


def compute_state_emb(cards: list[dict[str, Any]], snapshots: list[dict]) -> list[dict]:
    """Deterministic 53d per snapshot + per card. CARD_TO_KG §7."""
    raise NotImplementedError("CARD_TO_KG §7 — Phase 2")


def compute_triple_emb(triples: list[dict]) -> list[dict]:
    """TF-IDF → TruncatedSVD to 128d. CARD_TO_KG §9."""
    raise NotImplementedError("CARD_TO_KG §9 — Phase 2")


def compute_graph_embs(
    nodes: list[dict], edges: list[dict], ref_year: int
) -> tuple[list[dict], list[dict]]:
    """Two channels: graph_emb_now + graph_emb_causal. CARD_TO_KG §8.4."""
    raise NotImplementedError("CARD_TO_KG §8.4 — Phase 2")


def write_embeddings(
    semantic: list[dict],
    state: list[dict],
    triple: list[dict],
    graph_now: list[dict],
    graph_causal: list[dict],
) -> dict:
    """Write all 5 channels into the cards table + return manifest."""
    raise NotImplementedError("CARD_TO_KG §12 — Phase 2")
