"""Unit tests for prime_radiant.kg.edges."""

from __future__ import annotations

from pathlib import Path

import yaml

from prime_radiant.kg.edges import extract_edges, merge_strength_samples
from prime_radiant.kg.shred import shred_cards_to_triples

REPO_ROOT = Path(__file__).resolve().parents[2]
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"


def _load(slug: str) -> dict:
    with (CARDS_DIR / f"{slug}.yaml").open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_merge_strength_samples_orders_by_year_dedupes():
    samples = merge_strength_samples(0.5, [(1500, 0.8), (1300, 0.6), (1300, 0.65)])
    assert samples == [(1300, 0.65), (1500, 0.8)]


def test_merge_strength_samples_empty():
    assert merge_strength_samples(0.5, []) == []


def test_extract_edges_skips_literal_predicates():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    edges = extract_edges(triples)
    predicates = {e["predicate"] for e in edges}
    assert ":hasName" not in predicates
    assert ":hasDescription" not in predicates
    assert ":couplingStrengthOverride" not in predicates


def test_extract_edges_coupling_carries_strength_samples():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    edges = extract_edges(triples)
    couplings = [e for e in edges if e["predicate"] == ":coupledTo"]
    assert couplings
    # At least one coupling should have non-empty strength_samples (the
    # snapshot overrides for `coupling:venice-instruments-rialto-banking`).
    with_samples = [e for e in couplings if e["strength_samples"]]
    assert with_samples, "expected at least one coupling with strength_samples"


def test_extract_edges_state_var_carries_weight():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    edges = extract_edges(triples)
    statevar = [e for e in edges if e["predicate"] == ":hasStateVar"]
    assert statevar
    weights = [e["weight"] for e in statevar if e["weight"] is not None]
    assert all(0.0 <= w <= 1.0 for w in weights)


def test_extract_edges_coupling_carries_relation_direction():
    """v0.2 `relation_direction` must survive shred -> edges -> DuckDB `attrs`.

    `kg/shred.py` has emitted it on the triple since WS-G (2026-09-08), but
    `_coupling_edge`'s attrs allowlist dropped it until the D4 backfill gave the
    field values. Without this the whole backfill is invisible to the KG.
    """
    card = _load("adyen-merchant-payments-2006")
    triples = shred_cards_to_triples([card])
    edges = extract_edges(triples)
    cross = [e for e in edges if e["predicate"] == ":crossEraCoupledTo"]
    assert cross
    by_id = {e["attrs"]["coupling_id"]: e for e in cross}
    edge = by_id["cross_era:adyen-substrate-provision-federal-reserve"]
    assert edge["attrs"]["relation_direction"] == "target_to_source"
    # Every coupling edge carries the key, present or None — the KG must be able
    # to tell "no direction authored" from "the column is missing".
    assert all("relation_direction" in e["attrs"] for e in cross)


def test_extract_edges_enum_holds_edges():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    edges = extract_edges(triples)
    holds = [e for e in edges if e["predicate"].startswith(":holds-")]
    assert holds
    assert all(e["weight"] == 1.0 for e in holds)


def test_extract_edges_ids_are_stable():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    e1 = extract_edges(triples)
    e2 = extract_edges(triples)
    assert [e["edge_id"] for e in e1] == [e["edge_id"] for e in e2]


def test_extract_edges_snapshot_chain():
    card = _load("venice-1500-maritime-trade")
    triples = shred_cards_to_triples([card])
    edges = extract_edges(triples)
    precedes = [e for e in edges if e["predicate"] == ":precedes"]
    landmark = [e for e in edges if e["predicate"] == ":inLandmark"]
    assert precedes  # 3 snapshots → ≥2 precedes
    assert landmark  # one per snapshot
