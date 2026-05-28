"""Object-position canonicalization for the three open vocabularies.

Spec: docs/CARD_TO_KG.md §5. Authors, tools, and commodities are
normalized against versioned alias files in ``kg/aliases/``. Lookup is
exact-match-after-lower-strip for authors and commodities; tools use
rapidfuzz with a 0.92 acceptance threshold and a 0.85–0.92 manual-review
band.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


def canonicalize_authors(
    cards: list[dict[str, Any]],
    alias_map: dict[str, list[str]],
) -> dict[str, str]:
    """Resolve every author string on every card to its canonical slug.

    Returns a ``raw_string → canonical_slug`` map. Raises on unknown
    authors (no silent passthrough — spec §5 "Failure mode").
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §5 — implemented in a later pass")


def canonicalize_tools(
    cards: list[dict[str, Any]],
    alias_map: dict[str, list[str]],
    fuzzy_accept_threshold: float = 0.92,
    fuzzy_review_threshold: float = 0.85,
) -> dict[str, str]:
    """Resolve tool names via exact + rapidfuzz fuzzy match.

    Tools landing in the 0.85–0.92 band are written to
    ``kg/manual_review/tools.csv`` and treated as unresolved.
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §5 — implemented in a later pass")


def canonicalize_commodities(
    cards: list[dict[str, Any]],
    alias_map: dict[str, list[str]],
) -> dict[str, str]:
    """Resolve throughput-commodity strings to canonical commodity slugs."""
    raise NotImplementedError("docs/CARD_TO_KG.md §5 — implemented in a later pass")


__all__ = [
    "canonicalize_authors",
    "canonicalize_tools",
    "canonicalize_commodities",
]
