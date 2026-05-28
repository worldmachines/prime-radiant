"""Nodes for the ingest_cards pipeline.

These thin wrappers call into ``prime_radiant.kg.*`` primitives. Spec:
``docs/CARD_TO_KG.md`` §12.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from prime_radiant.kg.canonicalize import (
    canonicalize_authors,
    canonicalize_commodities,
    canonicalize_tools,
)
from prime_radiant.kg.currency import currency_index, is_currently_active
from prime_radiant.kg.edges import extract_edges as _extract_edges
from prime_radiant.kg.kedro_datasets import DuckDBTableDataset
from prime_radiant.kg.nodes import extract_nodes as _extract_nodes
from prime_radiant.kg.shred import (
    _card_slug,
    shred_cards_to_triples,
    snapshot_uri,
)
from prime_radiant.kg.validate import validate_cards as _validate_cards


# --------------------------------------------------------------------------- #
# 1. parse_card_yamls                                                          #
# --------------------------------------------------------------------------- #


def parse_card_yamls(cards: dict[str, Any]) -> list[dict[str, Any]]:
    """Materialize the ``PartitionedDataset`` into a list of card dicts.

    PartitionedDataset hands us a ``{partition_id: callable | data}`` map.
    """
    parsed: list[dict[str, Any]] = []
    for _slug, value in (cards or {}).items():
        data = value() if callable(value) else value
        if isinstance(data, dict):
            parsed.append(data)
    return parsed


# --------------------------------------------------------------------------- #
# 2. validate_cards                                                            #
# --------------------------------------------------------------------------- #


def validate_cards(
    cards: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Run §8.1 arrow-of-time checks. Cards always pass through; the
    error list is written to ``data/08_reporting/ingest_errors.json``."""
    errors = _validate_cards(cards)
    err_rows = [
        {
            "card_id": e.card_id,
            "field_path": e.field_path,
            "rule_violated": e.rule_violated,
            "value": e.value if _json_safe(e.value) else str(e.value),
        }
        for e in errors
    ]
    return cards, err_rows


def _json_safe(v: Any) -> bool:
    try:
        json.dumps(v)
    except (TypeError, ValueError):
        return False
    return True


# --------------------------------------------------------------------------- #
# 3. canonicalize aliases                                                      #
# --------------------------------------------------------------------------- #


def build_alias_maps(
    cards: list[dict[str, Any]],
    aliases_authors: dict[str, Any] | None,
    aliases_tools: dict[str, Any] | None,
    aliases_commodities: dict[str, Any] | None,
) -> dict[str, dict[str, str]]:
    """Resolve every raw author/tool/commodity to a canonical slug.

    Returns ``{"authors": {raw_lower: slug}, ...}`` for the shredder.
    """
    return {
        "authors": canonicalize_authors(cards, aliases_authors or {}),
        "tools": canonicalize_tools(cards, aliases_tools or {}),
        "commodities": canonicalize_commodities(cards, aliases_commodities or {}),
    }


# --------------------------------------------------------------------------- #
# 4. shred_to_triples                                                          #
# --------------------------------------------------------------------------- #


def shred_to_triples(
    cards: list[dict[str, Any]],
    alias_maps: dict[str, dict[str, str]],
) -> list[tuple]:
    """YAML → RDF triples. Uses the shredder's default predicate vocabulary."""
    return shred_cards_to_triples(cards, alias_maps=alias_maps)


# --------------------------------------------------------------------------- #
# 5. extract_card_rows                                                         #
# --------------------------------------------------------------------------- #


def extract_card_rows(
    cards: list[dict[str, Any]],
    ref_year: int = 2026,
    window_years: int = 200,
) -> list[dict[str, Any]]:
    """Build one DuckDB row per card with derived ``currency_index`` and
    ``is_currently_active`` columns."""
    rows: list[dict[str, Any]] = []
    for card in cards:
        cid = card.get("id")
        if not cid:
            continue
        ci = currency_index(card, ref_year=ref_year, window=window_years)
        active = is_currently_active(card, ref_year=ref_year)
        rows.append({
            "id": cid,
            "name": card.get("name"),
            "description": card.get("description"),
            "class_or_instance": "class" if card.get("class_card", True) else "instance",
            "parent_machine": _enum_value(card.get("parent_machine")),
            "phase_in_parent": _enum_value(card.get("phase_in_parent")),
            "t_emerge": _to_int(card.get("t_emerge")),
            "t_active_start": _to_int(card.get("t_active_start")),
            "t_active_end": _to_int(card.get("t_active_end")),
            "succeeded_by": _first_or_none(card.get("preceded_by")),
            "succeeds": _first_or_none(card.get("successor_of")),
            "identity_lineage_id": card.get("identity_lineage_id"),
            "currency_index": float(ci),
            "is_currently_active": bool(active),
            "payload": card,
            "semantic_emb": None,
            "state_emb": None,
            "triple_emb": None,
            "graph_emb_now": None,
            "graph_emb_causal": None,
        })
    return rows


# --------------------------------------------------------------------------- #
# 6. extract_snapshot_rows                                                     #
# --------------------------------------------------------------------------- #


def extract_snapshot_rows(
    cards: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Flatten ``phase_snapshots`` across all cards into DuckDB rows."""
    rows: list[dict[str, Any]] = []
    for card in cards:
        card_id = card.get("id")
        if not card_id:
            continue
        for snap in card.get("phase_snapshots") or []:
            era = _enum_value(snap.get("era")) or "na"
            phase = _enum_value(snap.get("phase")) or "na"
            yr = snap.get("year_range")
            year_from = _to_int(yr[0]) if isinstance(yr, (list, tuple)) and len(yr) >= 1 else None
            year_to = _to_int(yr[1]) if isinstance(yr, (list, tuple)) and len(yr) >= 2 else None
            uri = snapshot_uri(card_id, era, phase, year_from)
            rows.append({
                "id": uri,
                "card_id": card_id,
                "era": era,
                "phase": phase,
                "year_from": year_from,
                "year_to": year_to,
                "regime": _enum_value(snap.get("regime")),
                "state": snap,
                "state_emb": None,
            })
    return rows


# --------------------------------------------------------------------------- #
# 7. extract_nodes / extract_edges                                             #
# --------------------------------------------------------------------------- #


def extract_nodes(
    triples: list[tuple], cards: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    return _extract_nodes(triples, cards)


def extract_edges(triples: list[tuple]) -> list[dict[str, Any]]:
    return _extract_edges(triples)


# --------------------------------------------------------------------------- #
# 8. write_to_duckdb                                                           #
# --------------------------------------------------------------------------- #


def write_to_duckdb(
    card_rows: list[dict[str, Any]],
    snapshot_rows: list[dict[str, Any]],
    node_rows: list[dict[str, Any]],
    edge_rows: list[dict[str, Any]],
    db_path: str = "data/08_reporting/prime_radiant.duckdb",
) -> str:
    """Upsert each table via :class:`DuckDBTableDataset`.

    Cards are written first to satisfy the ``snapshots.card_id`` foreign key.
    Returns the DB path so the node has a downstream-visible output.
    """
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    DuckDBTableDataset(db_path, "cards").save(card_rows or [])
    DuckDBTableDataset(db_path, "nodes").save(node_rows or [])
    DuckDBTableDataset(db_path, "snapshots").save(snapshot_rows or [])
    DuckDBTableDataset(db_path, "edges").save(edge_rows or [])
    return db_path


# --------------------------------------------------------------------------- #
# helpers                                                                      #
# --------------------------------------------------------------------------- #


def _enum_value(v: Any) -> Any:
    if v is None:
        return None
    if hasattr(v, "value"):
        return v.value
    return v


def _to_int(v: Any) -> int | None:
    if v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _first_or_none(v: Any) -> str | None:
    if v is None:
        return None
    if isinstance(v, str):
        return v if v.strip() else None
    if isinstance(v, (list, tuple)):
        return next((str(x) for x in v if x), None)
    return None
