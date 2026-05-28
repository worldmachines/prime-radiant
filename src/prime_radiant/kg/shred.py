"""RDF-style shredding of YAML Machine Cards into (s, p, o) triples.

Spec: docs/CARD_TO_KG.md §2. Each YAML key maps to a single predicate
URI; the mapping is one-to-one and frozen for v0.1.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


def shred_cards_to_triples(
    cards: list[dict[str, Any]],
    predicate_vocab: dict[str, str],
) -> list[tuple[str, str, Any]]:
    """Convert each card into a list of (subject, predicate, object) triples.

    ``predicate_vocab`` is the YAML-key → predicate-URI map from §2.
    Keys not in the vocabulary are skipped (their values remain
    accessible via ``cards.payload`` JSON for round-trip).

    Returns a flat list of triples; the caller groups by subject as
    needed for downstream node/edge extraction.
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §2 — implemented in a later pass")


__all__ = ["shred_cards_to_triples"]
