"""Temporal random-walk generator for CTDNE-style graph embeddings.

Spec: docs/CARD_TO_KG.md §8.4. Walks respect arrow-of-time:
``tk >= t_{k-1}`` for all ``k`` and each traversed edge must be active
at the chosen time. Two start-node policies are supported:

- ``"now"`` — start node must satisfy ``is_currently_active(v0, ref_year)``;
  defunct nodes appear only as terminal destinations.
- ``"causal"`` — any node; ``t0`` is sampled from the node's active window.

Node and edge attributes consumed:

- ``graph.nodes[uri]``: ``t_active_start`` / ``t_active_end`` (years),
  ``card`` (the dict — only present for card-kind nodes; needed to apply
  ``is_currently_active`` for the ``"now"`` policy).
- ``graph[u][v][key]``: ``t_from`` / ``t_to`` (years; ``t_to`` ``None``
  means open-ended), ``weight`` (the base sampling weight; floats ∈
  [0,1] for couplings, ``None`` or ``1.0`` for plain edges),
  ``strength_samples`` (optional ``[(year, strength), ...]`` JSON-like
  list for piecewise-linear interpolation; clamps to ``weight`` outside
  the sample range).
"""

from __future__ import annotations

import random
from typing import Any, Literal

try:
    import networkx as nx
except ImportError:  # pragma: no cover — declared in pyproject
    nx = None  # type: ignore[assignment]

from prime_radiant.kg.currency import is_currently_active

_INF = 10**9  # sentinel year for open-ended windows (well past ref_year)


def _node_active_window(graph: "nx.MultiDiGraph", uri: str) -> tuple[int, int]:
    """Return ``(start, end)`` years for a node, defaulting wide-open."""
    data = graph.nodes.get(uri, {})
    start = data.get("t_active_start")
    end = data.get("t_active_end")
    start_i = int(start) if start is not None else -_INF
    end_i = int(end) if end is not None else _INF
    return start_i, end_i


def _edge_window(edge_attrs: dict[str, Any]) -> tuple[int, int]:
    t_from = edge_attrs.get("t_from")
    t_to = edge_attrs.get("t_to")
    a = int(t_from) if t_from is not None else -_INF
    b = int(t_to) if t_to is not None else _INF
    return a, b


def _interp_strength(
    edge_attrs: dict[str, Any], year: int, base_weight: float
) -> float:
    """Piecewise-linear interpolation of ``strength_samples`` at ``year``.

    Outside the sample range, value clamps to ``base_weight`` per §4.
    """
    samples = edge_attrs.get("strength_samples")
    if not samples:
        return base_weight
    # Normalize and sort by year.
    pts = sorted(
        ((int(y), float(s)) for y, s in samples if y is not None and s is not None),
        key=lambda p: p[0],
    )
    if not pts:
        return base_weight
    if year <= pts[0][0] or year >= pts[-1][0]:
        return base_weight
    for (y0, s0), (y1, s1) in zip(pts, pts[1:]):
        if y0 <= year <= y1:
            if y1 == y0:
                return s0
            frac = (year - y0) / (y1 - y0)
            return s0 + frac * (s1 - s0)
    return base_weight  # unreachable


def _candidate_edges(
    graph: "nx.MultiDiGraph", current: str, current_time: int
) -> list[tuple[str, dict[str, Any], float]]:
    """Outgoing edges from ``current`` that (a) are active at ``current_time``
    and (b) lead to nodes whose active window contains ``current_time``.

    Returns ``[(neighbor_uri, edge_attrs, sampling_weight), ...]``.
    """
    out: list[tuple[str, dict[str, Any], float]] = []
    if not graph.has_node(current):
        return out
    for _, nbr, attrs in graph.out_edges(current, data=True):
        e_start, e_end = _edge_window(attrs)
        if not (e_start <= current_time <= e_end):
            continue
        n_start, n_end = _node_active_window(graph, nbr)
        if not (n_start <= current_time <= n_end):
            continue
        base_w = attrs.get("weight")
        base_wf = float(base_w) if base_w is not None else 1.0
        w = _interp_strength(attrs, current_time, base_wf)
        if w <= 0.0:
            continue
        out.append((nbr, attrs, w))
    return out


def _sample_next_time(
    edge_attrs: dict[str, Any],
    nbr_uri: str,
    graph: "nx.MultiDiGraph",
    current_time: int,
    rng: random.Random,
) -> int | None:
    """Pick a new walk-time in the intersection of the edge's active window,
    the next node's window, and ``[current_time, +∞)``.

    Returns ``None`` if the intersection is empty (shouldn't happen given
    ``_candidate_edges`` already filtered, but defensive).
    """
    e_start, e_end = _edge_window(edge_attrs)
    n_start, n_end = _node_active_window(graph, nbr_uri)
    lo = max(current_time, e_start, n_start)
    hi = min(e_end, n_end)
    if lo > hi:
        return None
    if hi == lo:
        return lo
    # Cap an open-ended upper bound to a reasonable horizon to avoid
    # astronomically large sample years.
    capped_hi = min(hi, current_time + 10_000)
    if capped_hi <= lo:
        return lo
    return rng.randint(lo, capped_hi)


def _weighted_choice(
    options: list[tuple[str, dict[str, Any], float]],
    rng: random.Random,
) -> tuple[str, dict[str, Any], float]:
    total = sum(w for _, _, w in options)
    r = rng.uniform(0.0, total)
    upto = 0.0
    for nbr, attrs, w in options:
        upto += w
        if upto >= r:
            return nbr, attrs, w
    return options[-1]


def _sample_start_time(
    graph: "nx.MultiDiGraph",
    start: str,
    start_policy: Literal["now", "causal"],
    ref_year: int | None,
    rng: random.Random,
) -> int | None:
    """Pick the initial walk-time for ``start`` under ``start_policy``."""
    n_start, n_end = _node_active_window(graph, start)
    if start_policy == "now":
        # Walk-time anchors at ref_year (clamped into the node window).
        if ref_year is None:
            return None
        if ref_year < n_start or ref_year > n_end:
            return None
        return int(ref_year)
    # "causal": sample uniformly inside the node's window. Cap open
    # upper bound to ref_year (when given) or to start + 10_000.
    horizon = ref_year if ref_year is not None else n_start + 10_000
    hi = min(n_end, horizon)
    lo = n_start
    if hi < lo:
        return None
    if hi == lo:
        return lo
    return rng.randint(lo, hi)


def _is_eligible_start(
    graph: "nx.MultiDiGraph",
    uri: str,
    start_policy: Literal["now", "causal"],
    ref_year: int | None,
) -> bool:
    """Apply the start-node policy filter (§8.4)."""
    if start_policy == "causal":
        return True
    # "now": only nodes for which ``is_currently_active(card, ref_year)``.
    if ref_year is None:
        return False
    card = graph.nodes.get(uri, {}).get("card")
    if not card:
        # Non-card nodes (snapshots, places, …) act as "currently active"
        # if their declared window covers ref_year. Cards must satisfy
        # the stronger §8.2 rule including successor handling.
        n_start, n_end = _node_active_window(graph, uri)
        return n_start <= ref_year <= n_end
    return is_currently_active(card, ref_year=ref_year)


def temporal_walks(
    graph: "nx.MultiDiGraph",
    start_policy: Literal["now", "causal"],
    walks_per_node: int,
    walk_length: int,
    ref_year: int | None = None,
    random_seed: int = 42,
) -> list[list[str]]:
    """Generate walks suitable for skip-gram (gensim Word2Vec) training.

    ``ref_year`` is required when ``start_policy == "now"`` (defunct
    nodes cannot originate walks under that policy). The walks are
    emitted as flat lists of node URIs; the time component is threaded
    internally but not surfaced.

    Each walk visits at most ``walk_length`` nodes. When no time-and-
    space-respecting outgoing edge exists, the walk terminates early.
    """
    if nx is None:  # pragma: no cover
        raise RuntimeError("networkx is required for temporal_walks")
    if start_policy == "now" and ref_year is None:
        raise ValueError("start_policy='now' requires a ref_year")

    rng = random.Random(random_seed)
    walks: list[list[str]] = []

    eligible_starts = [
        uri
        for uri in graph.nodes
        if _is_eligible_start(graph, uri, start_policy, ref_year)
    ]
    # Deterministic ordering: sort by URI so the walk corpus is stable.
    eligible_starts.sort()

    for start in eligible_starts:
        for _ in range(walks_per_node):
            t0 = _sample_start_time(graph, start, start_policy, ref_year, rng)
            if t0 is None:
                continue
            current = start
            current_time = t0
            walk = [current]
            for _step in range(walk_length - 1):
                candidates = _candidate_edges(graph, current, current_time)
                if not candidates:
                    break
                nbr, edge_attrs, _w = _weighted_choice(candidates, rng)
                next_time = _sample_next_time(
                    edge_attrs, nbr, graph, current_time, rng
                )
                if next_time is None:
                    break
                walk.append(nbr)
                current = nbr
                current_time = next_time
            walks.append(walk)
    return walks


__all__ = ["temporal_walks"]
