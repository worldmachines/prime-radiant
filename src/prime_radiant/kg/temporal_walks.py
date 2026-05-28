"""Temporal random-walk generator for CTDNE-style graph embeddings.

Spec: docs/CARD_TO_KG.md §8.4. Walks respect arrow-of-time:
``tk >= t_{k-1}`` for all ``k`` and each traversed edge must be active
at the chosen time. Two start-node policies are supported:

- ``"now"`` — start node must satisfy ``is_currently_active(v0, ref_year)``;
  defunct nodes appear only as terminal destinations.
- ``"causal"`` — any node; ``t0`` is sampled from the node's active window.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any, Literal

try:
    import networkx as nx
except ImportError:  # pragma: no cover — declared in pyproject
    nx = None  # type: ignore[assignment]


def temporal_walks(
    graph: "nx.MultiDiGraph",
    start_policy: Literal["now", "causal"],
    walks_per_node: int,
    walk_length: int,
    ref_year: int | None = None,
) -> list[list[str]]:
    """Generate walks suitable for skip-gram (gensim Word2Vec) training.

    ``ref_year`` is required when ``start_policy == "now"``. The walks
    are emitted as flat lists of node URIs; the time component is
    threaded internally but not surfaced to the caller (gensim ignores
    it).
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §8.4 — implemented in a later pass")


__all__ = ["temporal_walks"]
