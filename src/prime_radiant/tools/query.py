"""Query tools — KG retrieval surface for the Gemma 4 loop.

Skeleton only on this branch: the implementations depend on the KG
infrastructure (``prime_radiant.kg.*``) being landed by the Foundation
subagent. Once merged, fill these in and remove the
``NotImplementedError`` raises.

See ``docs/CARD_TO_KG.md`` §13.2 for the contract each function honors.
"""

from __future__ import annotations

from typing import Any, Literal

_PENDING = "depends on KG infrastructure from skel/foundation; implement after merge"


def query_neighbors(
    context,
    *,
    card_id: str,
    hops: int = 1,
    kind: str | None = None,
) -> list[dict]:
    """Return CardSummary list of neighbors within ``hops``, optionally filtered by edge kind."""
    raise NotImplementedError(_PENDING)


def query_by_property(context, *, predicate: str, value: str) -> list[dict]:
    """Return cards holding ``predicate = value`` (closed-set enum predicates)."""
    raise NotImplementedError(_PENDING)


def causal_path(
    context,
    *,
    src_id: str,
    dst_id: str,
    max_hops: int = 8,
) -> list[dict] | None:
    """Return a temporally monotone causal path between two cards, or None."""
    raise NotImplementedError(_PENDING)


def cards_active_at(
    context,
    *,
    year: int,
    place: str | None = None,
    era: str | None = None,
) -> list[dict]:
    """Return CardSummary list of cards active at ``year`` filtered by place/era."""
    raise NotImplementedError(_PENDING)


def retrieve_similar(
    context,
    *,
    card_id: str,
    channel: Literal["semantic", "state", "triple", "graph_now", "graph_causal"],
    k: int = 5,
) -> list[dict]:
    """Return ``k`` nearest cards by HNSW lookup on the named embedding channel."""
    raise NotImplementedError(_PENDING)


def fetch_snapshot(context, *, card_id: str, year: int) -> dict:
    """Return the snapshot at-or-before ``year`` for ``card_id``."""
    raise NotImplementedError(_PENDING)


def fetch_card_payload(context, *, id: str) -> dict:
    """Return the full Machine Card payload (Pydantic JSON dump) for ``id``."""
    raise NotImplementedError(_PENDING)
