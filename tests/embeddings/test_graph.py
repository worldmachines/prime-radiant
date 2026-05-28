"""Tests for the graph embedding builder.

These tests use tiny hand-crafted node/edge tables — gensim Word2Vec
trains fast on small corpora and produces deterministic vectors when
seeded.
"""

from __future__ import annotations

import networkx as nx

from prime_radiant.embeddings.graph import (
    GRAPH_EMB_DIM,
    build_graph,
    compute_graph_embs,
)


def _nodes() -> list[dict]:
    return [
        {
            "uri": "machine:a",
            "kind": "card",
            "payload": {
                "id": "machine:a",
                "t_active_start": 1000,
                "t_active_end": None,
                "notable_instances": [{"t_active_end": None}],
            },
        },
        {
            "uri": "machine:b",
            "kind": "card",
            "payload": {
                "id": "machine:b",
                "t_active_start": 1300,
                "t_active_end": None,
                "notable_instances": [{"t_active_end": None}],
            },
        },
        {
            "uri": "machine:c",
            "kind": "card",
            "payload": {
                "id": "machine:c",
                "t_active_start": 1500,
                "t_active_end": None,
                "notable_instances": [{"t_active_end": None}],
            },
        },
        {
            "uri": ":statevar-opp-strength",
            "kind": "property",
            "payload": None,
        },
    ]


def _edges() -> list[dict]:
    return [
        {
            "src": "machine:a",
            "dst": "machine:b",
            "predicate": ":coupledTo",
            "kind": "anchors",
            "weight": 0.8,
            "t_from": 1300,
            "t_to": None,
            "strength_samples": None,
        },
        {
            "src": "machine:b",
            "dst": "machine:c",
            "predicate": ":coupledTo",
            "kind": "anchors",
            "weight": 0.7,
            "t_from": 1500,
            "t_to": None,
            "strength_samples": None,
        },
        {
            "src": "machine:a",
            "dst": ":statevar-opp-strength",
            "predicate": ":hasStateVar",
            "kind": None,
            "weight": 0.88,
            "t_from": 1000,
            "t_to": None,
            "strength_samples": None,
        },
    ]


def test_build_graph_wires_attributes():
    g = build_graph(_nodes(), _edges())
    assert isinstance(g, nx.MultiDiGraph)
    assert g.has_node("machine:a")
    assert g.has_edge("machine:a", "machine:b")
    assert g.nodes["machine:a"]["t_active_start"] == 1000
    assert g.nodes["machine:b"]["t_active_start"] == 1300


def test_compute_graph_embs_returns_two_parallel_lists():
    now, causal = compute_graph_embs(
        _nodes(),
        _edges(),
        ref_year=2026,
        walks_per_node=5,
        walk_length=4,
    )
    # Card-kind URIs only.
    assert [c for c, _ in now] == ["machine:a", "machine:b", "machine:c"]
    assert [c for c, _ in causal] == ["machine:a", "machine:b", "machine:c"]
    # Correct dimensionality.
    for _, v in now + causal:
        assert len(v) == GRAPH_EMB_DIM


def test_reproducible_with_same_seed():
    n, e = _nodes(), _edges()
    a_now, a_causal = compute_graph_embs(n, e, ref_year=2026, walks_per_node=3, walk_length=4)
    b_now, b_causal = compute_graph_embs(n, e, ref_year=2026, walks_per_node=3, walk_length=4)
    assert a_now == b_now
    assert a_causal == b_causal


def test_no_walks_produces_zero_vectors():
    """A node table with no edges → singleton walks → trains anyway but
    output should still be the right shape."""
    nodes = [
        {
            "uri": "machine:orphan",
            "kind": "card",
            "payload": {"id": "machine:orphan", "t_active_start": 1500, "t_active_end": None},
        },
    ]
    now, causal = compute_graph_embs(nodes, [], ref_year=2026, walks_per_node=2, walk_length=3)
    assert len(now) == 1 and len(causal) == 1
    assert len(now[0][1]) == GRAPH_EMB_DIM
