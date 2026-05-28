"""Edge taxonomy extraction + strength_samples merge.

Spec: docs/CARD_TO_KG.md §4. Every edge carries ``(predicate, src,
dst)`` plus ``weight``, ``t_from``, ``t_to``; specific edge kinds carry
more attributes (``kind`` enum, ``strength_samples`` JSON,
``path_type``, etc.).
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


def extract_edges(
    triples: list[tuple[str, str, Any]],
) -> list[dict[str, Any]]:
    """Group object-position triples into typed edges.

    Continuous-valued state variables become weighted edges (the value
    is carried on the edge, never bucketed). Closed-set enum predicates
    become unit-weight ``:holds-*`` edges. Couplings keep their
    ``kind`` / ``strength_samples`` / ``t_from`` / ``t_to`` attributes.
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §4 — implemented in a later pass")


def merge_strength_samples(
    base_strength: float | None,
    per_snapshot_strengths: list[tuple[int, float]],
) -> list[tuple[int, float]]:
    """Merge a card-level coupling strength with per-snapshot overrides.

    Result is a sorted ``[(year, strength), ...]`` array suitable for
    piecewise-linear query-time interpolation; outside the samples,
    queries clamp to ``base_strength``.
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §4 — implemented in a later pass")


__all__ = ["extract_edges", "merge_strength_samples"]
