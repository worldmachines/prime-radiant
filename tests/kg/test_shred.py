"""Unit tests for prime_radiant.kg.shred."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from prime_radiant.kg.shred import (
    PREDICATE_VOCAB,
    landmark_uri,
    shred_cards_to_triples,
    slugify,
    snapshot_uri,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"


def _load(slug: str) -> dict:
    with (CARDS_DIR / f"{slug}.yaml").open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_slugify_basic():
    assert slugify("Aldine Press") == "aldine-press"
    assert slugify("  Multi   spaces  ") == "multi-spaces"
    assert slugify("Foo/Bar_Baz") == "foo-bar-baz"
    assert slugify("") == ""


def test_snapshot_uri_format():
    uri = snapshot_uri("machine:venice-1500-maritime-trade", "MM", "day", 1300)
    assert uri == ":snap-venice-1500-maritime-trade-MM-day-1300"


def test_landmark_uri_format():
    assert landmark_uri("DM", "dawn") == ":landmark-DM-dawn"


def test_shred_emits_card_subject_for_literal_predicates():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    by_predicate = {p: (s, o) for s, p, o, _ in triples if p == ":hasName"}
    assert ":hasName" in by_predicate
    s, o = by_predicate[":hasName"]
    assert s == "machine:venice-1500-maritime-trade"
    assert "Venice" in str(o)


def test_shred_emits_holds_edges_for_enums():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    motor_triples = [t for t in triples if t[1] == PREDICATE_VOCAB["motor"]]
    assert len(motor_triples) == 1
    assert motor_triples[0][2] == ":motor-pull"


def test_shred_couplings_carry_strength_attrs():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    couplings = [t for t in triples if t[1] == ":coupledTo"]
    assert len(couplings) >= 5
    for s, p, o, attrs in couplings:
        assert s == "machine:venice-1500-maritime-trade"
        assert isinstance(o, str) and o.startswith("machine:")
        assert "strength" in attrs
        assert "kind" in attrs
        assert "coupling_id" in attrs


def test_shred_phase_snapshots_emit_hasSnapshot_and_inLandmark():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    snap_edges = [t for t in triples if t[1] == ":hasSnapshot"]
    assert len(snap_edges) >= 2
    landmark_edges = [t for t in triples if t[1] == ":inLandmark"]
    assert len(landmark_edges) == len(snap_edges)


def test_shred_coupling_strength_override_emitted_as_internal_triple():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    overrides = [t for t in triples if t[1] == ":couplingStrengthOverride"]
    assert len(overrides) >= 2
    for s, p, o, attrs in overrides:
        assert s.startswith(":snap-")
        assert attrs.get("coupling_id")
        assert attrs.get("strength") is not None
        assert attrs.get("year_from") is not None


def test_shred_state_var_weights_are_normalized():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    statevar_edges = [t for t in triples if t[1] == ":hasStateVar" and t[0].startswith("machine:")]
    assert statevar_edges
    for s, p, o, attrs in statevar_edges:
        w = attrs["weight"]
        if w is not None:
            assert 0.0 <= w <= 1.0


def test_shred_resolves_place_uri():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    place = [t for t in triples if t[1] == ":hasPlace"]
    assert len(place) == 1
    assert place[0][2].startswith(":place-")


def test_shred_emits_no_triples_for_missing_id():
    triples = shred_cards_to_triples([{"name": "no id"}])
    assert triples == []


def test_shred_tools_and_sources():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    tools = [t for t in triples if t[1] == ":hasTool"]
    assert len(tools) >= 5  # multiple generations × tools
    sources = [t for t in triples if t[1] == ":hasSource"]
    assert any(t[2].startswith(":author-") for t in sources)


def test_shred_plumbs_relation_direction_on_both_coupling_families():
    """v0.2 `relation_direction` must reach the triple attrs (WS-G, 2026-09-08).

    Before this the two coupling blocks in ``_shred_one`` enumerated their
    attributes explicitly and dropped the field, so the KG received one label
    with two meanings (handoff 2026-08-27, "new findings not yet actioned").
    No corpus card carries the field yet, hence the synthetic card.
    """
    card = {
        "id": "machine:test-src",
        "name": "Test source",
        "couplings": [
            {
                "id": "c-directed",
                "target_id": "machine:test-a",
                "kind": "substrate_provision",
                "temporal_window": [1900, 1950],
                "relation_direction": "target_to_source",
            },
            {
                "id": "c-undirected",
                "target_id": "machine:test-b",
                "kind": "mutualistic_coupling",
                "temporal_window": [1900, None],
            },
        ],
        "cross_era_couplings": [
            {
                "id": "x-directed",
                "target_id": "machine:test-c",
                "kind": "parasitic_extraction",
                "path_type": "material",
                "temporal_window": [2000, None],
                "relation_direction": "source_to_target",
            },
        ],
    }
    triples = shred_cards_to_triples([card])
    by_cid = {
        attrs["coupling_id"]: attrs
        for _, p, _, attrs in triples
        if p in (":coupledTo", ":crossEraCoupledTo")
    }
    assert by_cid["c-directed"]["relation_direction"] == "target_to_source"
    assert by_cid["x-directed"]["relation_direction"] == "source_to_target"
    # Absent on the card -> present-but-None on the edge, never a missing key,
    # so downstream consumers can rely on the attribute existing.
    assert "relation_direction" in by_cid["c-undirected"]
    assert by_cid["c-undirected"]["relation_direction"] is None
