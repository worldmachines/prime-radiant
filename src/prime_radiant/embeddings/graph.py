"""Graph embeddings: temporal node2vec via gensim Word2Vec.

Spec: docs/CARD_TO_KG.md §9 (``graph_emb_now`` + ``graph_emb_causal``).
Two passes share the walk infrastructure from
``prime_radiant.kg.temporal_walks`` but differ on start-node policy:

- ``graph_emb_now``    — only starts from ``is_currently_active(v0)``.
- ``graph_emb_causal`` — any node; ``t0`` sampled from v0's window.

Both produce 64d card-level vectors. Both train an independent gensim
``Word2Vec(sg=1)`` model on the walk corpus, then export the in-
vocabulary card-kind URIs as parallel ``[(card_id, vec)]`` lists.
"""

from __future__ import annotations

from typing import Any

import networkx as nx
from gensim.models import Word2Vec

from prime_radiant.kg.temporal_walks import temporal_walks

GRAPH_EMB_DIM = 64


def build_graph(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
) -> nx.MultiDiGraph:
    """Build the temporal MultiDiGraph from KG ``nodes`` and ``edges`` rows.

    Node-row shape (per ``kg/init_db.py::nodes``): ``{uri, kind, payload}``.
    The ``payload`` JSON for a card-kind node is expected to carry
    ``t_active_start`` / ``t_active_end`` (and the full card dict so
    ``is_currently_active`` can be applied).

    Edge-row shape (per ``kg/init_db.py::edges``): ``{src, dst,
    predicate, kind, weight, t_from, t_to, strength_samples, attrs}``.
    """
    g = nx.MultiDiGraph()
    for n in nodes or []:
        uri = n.get("uri")
        if not uri:
            continue
        payload = n.get("payload") or {}
        attrs: dict[str, Any] = {"kind": n.get("kind")}
        if isinstance(payload, dict):
            attrs["t_active_start"] = payload.get("t_active_start")
            attrs["t_active_end"] = payload.get("t_active_end")
            if attrs["t_active_start"] is None and "t_emerge" in payload:
                attrs["t_active_start"] = payload.get("t_emerge")
            if n.get("kind") == "card":
                attrs["card"] = payload
        g.add_node(uri, **attrs)

    for e in edges or []:
        src = e.get("src")
        dst = e.get("dst")
        if not src or not dst:
            continue
        edge_attrs: dict[str, Any] = {
            "predicate": e.get("predicate"),
            "kind": e.get("kind"),
            "weight": e.get("weight"),
            "t_from": e.get("t_from"),
            "t_to": e.get("t_to"),
            "strength_samples": e.get("strength_samples"),
        }
        # Ensure endpoints exist; missing endpoints get a wide-open
        # active window so the walk generator doesn't reject them.
        if not g.has_node(src):
            g.add_node(src, kind=None, t_active_start=None, t_active_end=None)
        if not g.has_node(dst):
            g.add_node(dst, kind=None, t_active_start=None, t_active_end=None)
        g.add_edge(src, dst, **edge_attrs)

    return g


def _card_uris(nodes: list[dict[str, Any]]) -> list[str]:
    return [n["uri"] for n in nodes or [] if n.get("kind") == "card" and n.get("uri")]


def _train_word2vec(
    walks: list[list[str]],
    *,
    embedding_dim: int,
    context_window: int,
    random_seed: int,
) -> Word2Vec | None:
    if not walks:
        return None
    return Word2Vec(
        sentences=walks,
        vector_size=embedding_dim,
        window=context_window,
        min_count=1,
        sg=1,
        workers=1,  # single-threaded → reproducible with seed
        seed=random_seed,
        epochs=5,
    )


def _vectors_for(
    model: Word2Vec | None,
    uris: list[str],
    embedding_dim: int,
) -> list[tuple[str, list[float]]]:
    """Extract per-URI vectors; URIs absent from the vocab get zero vectors."""
    zero = [0.0] * embedding_dim
    out: list[tuple[str, list[float]]] = []
    if model is None:
        return [(u, zero[:]) for u in uris]
    for u in uris:
        try:
            vec = model.wv[u]
        except KeyError:
            out.append((u, zero[:]))
            continue
        out.append((u, [float(x) for x in vec.tolist()]))
    return out


def compute_graph_embs(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    ref_year: int,
    walks_per_node: int = 20,
    walk_length: int = 40,
    embedding_dim: int = GRAPH_EMB_DIM,
    context_window: int = 5,
    random_seed: int = 42,
) -> tuple[list[tuple[str, list[float]]], list[tuple[str, list[float]]]]:
    """Return ``(graph_emb_now, graph_emb_causal)`` per §9.

    Both lists are sliced to card-kind URIs and ordered the same way
    (sorted by URI). Non-card walk targets contribute to training but
    not to the output.
    """
    graph = build_graph(nodes, edges)
    card_uris = sorted(_card_uris(nodes))

    walks_now = temporal_walks(
        graph,
        start_policy="now",
        walks_per_node=walks_per_node,
        walk_length=walk_length,
        ref_year=ref_year,
        random_seed=random_seed,
    )
    walks_causal = temporal_walks(
        graph,
        start_policy="causal",
        walks_per_node=walks_per_node,
        walk_length=walk_length,
        ref_year=ref_year,
        random_seed=random_seed,
    )

    model_now = _train_word2vec(
        walks_now,
        embedding_dim=embedding_dim,
        context_window=context_window,
        random_seed=random_seed,
    )
    model_causal = _train_word2vec(
        walks_causal,
        embedding_dim=embedding_dim,
        context_window=context_window,
        random_seed=random_seed,
    )

    return (
        _vectors_for(model_now, card_uris, embedding_dim),
        _vectors_for(model_causal, card_uris, embedding_dim),
    )


# Legacy / spec-friendly alias (single-pass form).
def build_graph_emb(
    graph: nx.MultiDiGraph,
    cards: list[dict[str, Any]],
    start_policy: str,
    ref_year: int,
    walks_per_node: int = 20,
    walk_length: int = 40,
    embedding_dim: int = GRAPH_EMB_DIM,
    context_window: int = 5,
    random_seed: int = 42,
) -> dict[str, list[float]]:
    """Train one channel against an externally-built graph.

    Kept for completeness; ``compute_graph_embs`` is the production
    entry point used by the Kedro pipeline.
    """
    walks = temporal_walks(
        graph,
        start_policy=start_policy,  # type: ignore[arg-type]
        walks_per_node=walks_per_node,
        walk_length=walk_length,
        ref_year=ref_year,
        random_seed=random_seed,
    )
    model = _train_word2vec(
        walks,
        embedding_dim=embedding_dim,
        context_window=context_window,
        random_seed=random_seed,
    )
    out: dict[str, list[float]] = {}
    zero = [0.0] * embedding_dim
    for card in cards:
        cid = card.get("id")
        if not cid:
            continue
        if model is None:
            out[cid] = zero[:]
            continue
        try:
            out[cid] = [float(x) for x in model.wv[cid].tolist()]
        except KeyError:
            out[cid] = zero[:]
    return out


__all__ = [
    "GRAPH_EMB_DIM",
    "build_graph",
    "compute_graph_embs",
    "build_graph_emb",
]
