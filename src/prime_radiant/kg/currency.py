"""Currency-index and active-now signals.

Spec: docs/CARD_TO_KG.md §8.2 (``is_currently_active``) and §8.3
(``currency_index``). Both functions are pure: they operate on a single
card dict and a ``ref_year`` integer, with no I/O.

The Pydantic schema in ``prime_radiant.schema`` uses ``preceded_by`` for
the list of cards that come *after* this card in the lineage chain (i.e.
the spec's ``succeeded_by``); we treat either spelling as the same
signal so the ingest layer is robust to both authoring conventions.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any

DEFAULT_REF_YEAR = 2026
DEFAULT_WINDOW = 200


def _has_successor(card: dict[str, Any]) -> bool:
    """True if the card declares any forward-pointing successor.

    The spec calls this ``succeeded_by``; the on-disk schema spells it
    ``preceded_by`` (a misnomer that survived from the earlier ontology).
    Both are honoured so authors can use either name.
    """
    for key in ("succeeded_by", "preceded_by"):
        v = card.get(key)
        if v is None:
            continue
        if isinstance(v, str) and v.strip():
            return True
        if isinstance(v, (list, tuple)) and any(v):
            return True
    return False


def is_currently_active(
    card: dict[str, Any], ref_year: int = DEFAULT_REF_YEAR
) -> bool:
    """Implement §8.2.

    A card is currently active at ``ref_year`` iff its active window is
    open at that year AND it has no forward-pointing successor.
    """
    t_end = card.get("t_active_end")
    window_open = (t_end is None) or (int(t_end) >= ref_year)
    return window_open and not _has_successor(card)


def _latest_tool_year(card: dict[str, Any], ref_year: int) -> int | None:
    gens = card.get("tool_set_generations")
    if not gens:
        return None
    years: list[int] = []
    for g in gens:
        yr = g.get("year_range")
        if isinstance(yr, (list, tuple)) and len(yr) >= 2:
            years.append(int(yr[1]) if yr[1] is not None else ref_year)
    return max(years) if years else None


def _latest_org_year(card: dict[str, Any], ref_year: int) -> int | None:
    forms = card.get("organizational_history")
    if not forms:
        return None
    years: list[int] = []
    for f in forms:
        end = f.get("year_end")
        years.append(int(end) if end is not None else ref_year)
    return max(years) if years else None


def currency_index(
    card: dict[str, Any],
    ref_year: int = DEFAULT_REF_YEAR,
    window: int = DEFAULT_WINDOW,
) -> float:
    """Implement §8.3.

    Aggregates up to four signals (tools, organizational history,
    notable-instance liveness, adaptation events) with equal weight and
    returns their mean ∈ [0, 1]. Signals are skipped when the
    corresponding card section is empty; the notable-instances signal is
    always included so cards without instances cleanly score 0 there.
    """
    signals: list[float] = []

    latest_tool_year = _latest_tool_year(card, ref_year)
    if latest_tool_year is not None:
        signals.append(1.0 if (ref_year - latest_tool_year) < window else 0.0)

    latest_org_year = _latest_org_year(card, ref_year)
    if latest_org_year is not None:
        signals.append(1.0 if (ref_year - latest_org_year) < window else 0.0)

    instances = card.get("notable_instances") or []
    null_end = sum(1 for i in instances if i.get("t_active_end") is None)
    signals.append(min(null_end / 3, 1.0))

    adaptations = card.get("adaptation_events")
    if adaptations:
        recent = sum(
            1
            for a in adaptations
            if a.get("year") is not None and int(a["year"]) > ref_year - window
        )
        signals.append(min(recent / 3, 1.0))

    if not signals:
        return 0.0
    return sum(signals) / len(signals)


__all__ = ["currency_index", "is_currently_active"]
