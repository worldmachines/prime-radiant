"""Unit tests for prime_radiant.kg.nodes."""

from __future__ import annotations

from pathlib import Path

import yaml

from prime_radiant.kg.nodes import classify_uri, extract_nodes
from prime_radiant.kg.shred import shred_cards_to_triples

REPO_ROOT = Path(__file__).resolve().parents[2]
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"


def _load(slug: str) -> dict:
    with (CARDS_DIR / f"{slug}.yaml").open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_classify_uri_dispatch():
    assert classify_uri("machine:venice") == "card"
    assert classify_uri(":snap-venice-MM-day-1300") == "snapshot"
    assert classify_uri(":author-braudel-fernand") == "author"
    assert classify_uri(":tool-aldine-press") == "tool"
    assert classify_uri(":commodity-spice") == "commodity"
    assert classify_uri(":statevar-opp-strength") == "statevar"
    assert classify_uri(":place-venice") == "place"
    assert classify_uri(":landmark-MM-day") == "landmark"
    assert classify_uri(":lineage-foo") == "lineage"
    assert classify_uri(":motor-pull") == "property"
    assert classify_uri("_:tp-venice-1") == "throughput"
    assert classify_uri("_:adapt-venice-1") == "adaptation"


def test_extract_nodes_emits_one_row_per_uri():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    nodes = extract_nodes(triples, [card])
    uris = [n["uri"] for n in nodes]
    assert len(uris) == len(set(uris))  # no duplicates
    assert "machine:venice-1500-maritime-trade" in uris


def test_card_node_carries_full_payload():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    nodes = extract_nodes(triples, [card])
    by_uri = {n["uri"]: n for n in nodes}
    venice = by_uri["machine:venice-1500-maritime-trade"]
    assert venice["kind"] == "card"
    assert venice["payload"]["id"] == "machine:venice-1500-maritime-trade"
    assert venice["payload"]["name"]


def test_snapshot_node_carries_snapshot_dict():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    nodes = extract_nodes(triples, [card])
    snap_nodes = [n for n in nodes if n["kind"] == "snapshot"]
    assert len(snap_nodes) >= 2
    sn = snap_nodes[0]
    assert sn["payload"]["_card_id"] == "machine:venice-1500-maritime-trade"
    assert sn["payload"]["era"] == "MM"


def test_property_node_payload():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    nodes = extract_nodes(triples, [card])
    motor_nodes = [n for n in nodes if n["uri"] == ":motor-pull"]
    assert len(motor_nodes) == 1
    assert motor_nodes[0]["payload"]["value"] == "pull"


def test_place_node_carries_lat_lon():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    nodes = extract_nodes(triples, [card])
    place_nodes = [n for n in nodes if n["kind"] == "place"]
    assert len(place_nodes) == 1
    assert place_nodes[0]["payload"]["lat"] == 45.4408
    assert place_nodes[0]["payload"]["lon"] == 12.3155


def test_forward_ref_card_uris_get_unresolved_stub():
    """Targets referenced via couplings but not in the cards list still
    show up as card-kind nodes with a stub payload."""
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    nodes = extract_nodes(triples, [card])
    # The Venice card couples to e.g. machine:levantine-spice-trade-1300
    # which isn't in our single-card collection.
    by_uri = {n["uri"]: n for n in nodes}
    target = by_uri.get("machine:levantine-spice-trade-1300")
    assert target is not None
    assert target["kind"] == "card"
    assert target["payload"].get("_resolved") is False
