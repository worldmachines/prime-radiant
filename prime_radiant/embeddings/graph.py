"""Graph embeddings: temporal node2vec via gensim Word2Vec.

Spec: docs/CARD_TO_KG.md §9 (``graph_emb_now`` + ``graph_emb_causal``).
Two passes share the walk infrastructure from
``prime_radiant.kg.temporal_walks`` but differ on start-node policy:

- ``graph_emb_now``    — only starts from ``is_currently_active(v0)``.
- ``graph_emb_causal`` — any node; ``t0`` sampled from v0's window.

Both produce 64d card-level vectors. Properties with df/N > 0.6 are
excluded from the walk graph (§6 IDF cutoff).
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any, Literal

try:
    import networkx as nx
except ImportError:  # pragma: no cover
    nx = None  # type: ignore[assignment]


GRAPH_EMB_DIM = 64


def build_graph_emb(
    graph: "nx.MultiDiGraph",
    cards: list[dict[str, Any]],
    start_policy: Literal["now", "causal"],
    ref_year: int,
    walks_per_node: int = 20,
    walk_length: int = 40,
    embedding_dim: int = GRAPH_EMB_DIM,
    context_window: int = 5,
) -> dict[str, list[float]]:
    """Generate walks and train a skip-gram model on them.

    Returns ``card_id → 64d vector``. The walk generator is
    ``prime_radiant.kg.temporal_walks.temporal_walks``; training is
    ``gensim.models.Word2Vec`` with ``sg=1`` (skip-gram).
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §9 — implemented in a later pass")


__all__ = ["GRAPH_EMB_DIM", "build_graph_emb"]
