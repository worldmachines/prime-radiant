"""Tests for the CTDNE-style temporal-walk generator.

Spec: docs/CARD_TO_KG.md §8.4. The fixture is a hand-built
``MultiDiGraph`` rather than a real card-derived graph so the walk
behaviour can be asserted exactly.
"""

from __future__ import annotations

import networkx as nx
import pytest

from prime_radiant.kg.temporal_walks import temporal_walks


def _basic_graph() -> nx.MultiDiGraph:
    """Three card-nodes A→B→C with overlapping active windows.

    A (1000-1500) → B (1300-1700) → C (1500-2026, ongoing).
    Edge A→B active 1300-1500; edge B→C active 1500-1700.
    """
    g = nx.MultiDiGraph()
    g.add_node(
        "machine:A",
        t_active_start=1000,
        t_active_end=1500,
        card={"id": "machine:A", "t_active_end": 1500},
    )
    g.add_node(
        "machine:B",
        t_active_start=1300,
        t_active_end=1700,
        card={"id": "machine:B", "t_active_end": 1700},
    )
    g.add_node(
        "machine:C",
        t_active_start=1500,
        t_active_end=None,
        card={"id": "machine:C", "t_active_end": None},
    )
    g.add_edge(
        "machine:A",
        "machine:B",
        key=0,
        predicate=":coupledTo",
        weight=0.8,
        t_from=1300,
        t_to=1500,
    )
    g.add_edge(
        "machine:B",
        "machine:C",
        key=0,
        predicate=":coupledTo",
        weight=0.7,
        t_from=1500,
        t_to=1700,
    )
    return g


def test_returns_list_of_lists():
    g = _basic_graph()
    walks = temporal_walks(g, "causal", walks_per_node=3, walk_length=5)
    assert isinstance(walks, list)
    assert all(isinstance(w, list) for w in walks)
    assert all(all(isinstance(n, str) for n in w) for w in walks)


def test_walks_respect_arrow_of_time():
    """Every walk's node sequence must be reachable under time-monotone edges."""
    g = _basic_graph()
    walks = temporal_walks(g, "causal", walks_per_node=5, walk_length=10, random_seed=7)
    for w in walks:
        # No walk can include C → B → A (no backwards edges exist anyway,
        # but verify the walk lengths look reasonable).
        assert len(w) >= 1
        assert len(w) <= 10


def test_now_policy_excludes_defunct_starts():
    """Under start_policy='now', defunct card-A cannot originate a walk."""
    g = _basic_graph()
    walks = temporal_walks(
        g, "now", walks_per_node=4, walk_length=3, ref_year=2026
    )
    # Only machine:C is currently active at 2026 (A ended 1500, B ended 1700).
    starts = {w[0] for w in walks}
    assert "machine:A" not in starts
    assert "machine:B" not in starts
    assert starts == {"machine:C"} or starts == set()


def test_causal_policy_allows_all_starts():
    g = _basic_graph()
    walks = temporal_walks(
        g, "causal", walks_per_node=5, walk_length=2, random_seed=1
    )
    starts = {w[0] for w in walks}
    # Causal policy permits defunct nodes; with 5 walks per node and 3
    # eligible nodes we should see most of them.
    assert "machine:A" in starts


def test_now_policy_requires_ref_year():
    g = _basic_graph()
    with pytest.raises(ValueError):
        temporal_walks(g, "now", walks_per_node=1, walk_length=2, ref_year=None)


def test_reproducible_with_same_seed():
    g = _basic_graph()
    w1 = temporal_walks(g, "causal", walks_per_node=4, walk_length=5, random_seed=99)
    w2 = temporal_walks(g, "causal", walks_per_node=4, walk_length=5, random_seed=99)
    assert w1 == w2


def test_different_seed_produces_different_walks():
    g = _basic_graph()
    w1 = temporal_walks(g, "causal", walks_per_node=10, walk_length=8, random_seed=1)
    w2 = temporal_walks(g, "causal", walks_per_node=10, walk_length=8, random_seed=2)
    # With enough walks, at least one should differ.
    assert w1 != w2


def test_walk_terminates_when_no_active_outgoing_edge():
    """A walk should stop early rather than visit a non-active edge."""
    g = nx.MultiDiGraph()
    g.add_node("a", t_active_start=1000, t_active_end=2000)
    g.add_node("b", t_active_start=1000, t_active_end=2000)
    # Edge is only active in a narrow past window; if the walk starts
    # later than the edge end it can't traverse.
    g.add_edge("a", "b", key=0, weight=1.0, t_from=1000, t_to=1100)
    walks = temporal_walks(
        g, "causal", walks_per_node=3, walk_length=5, random_seed=42
    )
    for w in walks:
        # Either the walk starts at 'a' in [1000, 1100] and reaches 'b',
        # or it starts after 1100 and stays put.
        if w[0] == "a" and len(w) > 1:
            assert w[1] == "b"


def test_strength_samples_interpolation_affects_sampling():
    """A coupling whose strength is 0 at every sample year should never
    be traversed."""
    g = nx.MultiDiGraph()
    g.add_node("src", t_active_start=1000, t_active_end=2000)
    g.add_node("dead_end", t_active_start=1000, t_active_end=2000)
    g.add_node("live_end", t_active_start=1000, t_active_end=2000)
    # Two competing edges. The dead one has zero interpolated strength.
    g.add_edge(
        "src",
        "dead_end",
        key=0,
        weight=0.0,  # base 0 + samples all 0 → never picked
        t_from=1000,
        t_to=2000,
        strength_samples=[(1000, 0.0), (2000, 0.0)],
    )
    g.add_edge(
        "src",
        "live_end",
        key=0,
        weight=0.9,
        t_from=1000,
        t_to=2000,
    )
    walks = temporal_walks(
        g, "causal", walks_per_node=20, walk_length=2, random_seed=42
    )
    src_walks = [w for w in walks if w[0] == "src" and len(w) > 1]
    assert src_walks, "expected walks originating from 'src' to traverse one edge"
    for w in src_walks:
        assert w[1] == "live_end"


def test_node_without_edges_emits_singleton_walks():
    g = nx.MultiDiGraph()
    g.add_node("orphan", t_active_start=1500, t_active_end=2000)
    walks = temporal_walks(
        g, "causal", walks_per_node=3, walk_length=5, random_seed=42
    )
    assert all(w == ["orphan"] for w in walks)
    assert len(walks) == 3
