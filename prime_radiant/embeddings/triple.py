"""TF-IDF + TruncatedSVD embedding over (predicate, object) bags.

Spec: docs/CARD_TO_KG.md §9 (``triple_emb``). 128d dense vector;
training is fit-once on the full card collection with no parameters
beyond the SVD rank.

Included in v0.1 even though ``graph_emb_*`` partially subsumes it —
cheap to drop later, expensive to retrofit.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


TRIPLE_EMB_DIM = 128


def fit_triple_emb(
    triples_by_card: dict[str, list[tuple[str, Any]]],
    dim: int = TRIPLE_EMB_DIM,
) -> tuple[dict[str, list[float]], Any]:
    """Fit TF-IDF + TruncatedSVD over all cards' triple bags.

    Returns ``(card_id → 128d vector, fitted_pipeline)``. The pipeline
    is returned so it can be persisted alongside the embeddings
    manifest (§10) for reproducibility.
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §9 — implemented in a later pass")


__all__ = ["TRIPLE_EMB_DIM", "fit_triple_emb"]
