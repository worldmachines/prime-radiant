"""Semantic embedding channel — CF Workers AI embeddinggemma-300m.

Spec: docs/CARD_TO_KG.md §9 (``semantic_emb``). 768d MRL-truncatable
vector built from the card's prose: description + concatenated coupling
``observable_signal`` + organizational_history notes + tool_set notes.

Cloudflare-only; no local fallback in v0.1. Batch size 16, exponential
backoff on transient errors via ``tenacity``. See §10 for the model id.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


def build_semantic_input(card: dict[str, Any]) -> str:
    """Concatenate the card's prose-bearing fields into the embedding input."""
    raise NotImplementedError("docs/CARD_TO_KG.md §9 — implemented in a later pass")


def embed_semantic(
    cards: list[dict[str, Any]],
    cf_account_id: str,
    cf_api_token: str,
    batch_size: int = 16,
    model: str = "@cf/google/embeddinggemma-300m",
) -> dict[str, list[float]]:
    """Embed each card's prose; return ``card_id → 768d vector``."""
    raise NotImplementedError("docs/CARD_TO_KG.md §9 + §10 — implemented in a later pass")


__all__ = ["build_semantic_input", "embed_semantic"]
