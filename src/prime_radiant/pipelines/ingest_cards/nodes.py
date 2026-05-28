"""Nodes for the ingest_cards pipeline.

These thin wrappers call into ``prime_radiant.kg.*`` primitives. The actual
KG logic (shred, canonicalize, edge extraction, validation, init_db) lives
under the library modules so it can also be invoked at runtime from the
tool dispatcher.

v0.1: signatures only. Implementations land in Phase 0/1 once the schema
is pinned. See ``docs/CARD_TO_KG.md`` §12 for the node DAG.
"""

from __future__ import annotations

from typing import Any


def parse_card_yamls(cards: dict[str, Any]) -> list[dict[str, Any]]:
    """Partitioned-set load → list of card dicts. See CARD_TO_KG §12 step 1."""
    raise NotImplementedError("CARD_TO_KG §12 step 1 — Phase 0/1")


def validate_cards(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Run prime_radiant.kg.validate.validate_cards. CARD_TO_KG §8.1."""
    raise NotImplementedError("CARD_TO_KG §12 step 2")


def shred_to_triples(cards: list[dict[str, Any]], predicate_vocab: dict) -> list[dict]:
    """YAML → RDF triples. See CARD_TO_KG §2 and prime_radiant.kg.shred."""
    raise NotImplementedError("CARD_TO_KG §12 step 4")


def extract_nodes(triples: list[dict]) -> list[dict]:
    """Triples → node rows for the `nodes` table. See CARD_TO_KG §3."""
    raise NotImplementedError("CARD_TO_KG §12")


def extract_edges(triples: list[dict]) -> list[dict]:
    """Triples → edge rows (including strength_samples merge). See §4."""
    raise NotImplementedError("CARD_TO_KG §12")


def write_to_duckdb(
    cards: list[dict], snapshots: list[dict], edges: list[dict], nodes: list[dict]
) -> str:
    """Bulk-insert into the DuckDB tables; create HNSW indices. Returns db path."""
    raise NotImplementedError("CARD_TO_KG §12 step 8")
