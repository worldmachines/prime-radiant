"""Which cards get the budget (WS2, plan §7).

The corpus is 350+ cards and a live harvest is a few hundred requests, so every
run picks a subset. The pick has to be deterministic — a run whose card set
drifts cannot be compared to the previous one — and it has to be *principled*,
because an arbitrary subset would make coverage numbers meaningless.

The rule, in priority order:

1. **Bench cards first.** SalienceBench's cases are the run's only accuracy
   signal; a run that spends its budget elsewhere scores nothing.
2. **Then the living machines, most recent first.** The one live source begins
   in 2015-07. A card whose machine went inactive in 1750 has no arc there to
   find, so spending requests on it buys a guaranteed 404. Recency is the
   proxy that matches the instrument.
3. **Then everything else, most recent first.** Reached only when the budget
   is large enough to have exhausted the living cards.

Ties break on ``card_id`` throughout, so the order is total.

When a century-scale source is enabled this priority inverts for that source —
which is a reason it lives in one function with a parameter rather than being
spread through the harvest loop.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

__all__ = ["select_cards"]


def select_cards(
    term_sets: Sequence[Any],
    cards: Iterable[Mapping[str, Any]],
    *,
    max_cards: int,
    priority_ids: Sequence[str] = (),
    prefer: str = "recent_active",
) -> list[Any]:
    """Return the term sets to harvest, in spend order.

    ``prefer`` selects the tier-2/3 sort: ``recent_active`` (the default,
    matching a 2015-floor source) or ``oldest_first`` (what a century-scale
    source should use once one is enabled).
    """
    by_id = {str(c.get("id")): c for c in cards or []}
    priority = [p for p in priority_ids or [] if p]
    priority_rank = {card_id: i for i, card_id in enumerate(priority)}

    def start_year(card_id: str) -> int:
        card = by_id.get(card_id) or {}
        value = card.get("t_active_start")
        try:
            return int(value)
        except (TypeError, ValueError):
            return -9999

    def is_living(card_id: str) -> bool:
        card = by_id.get(card_id) or {}
        return card.get("t_active_end") in (None, "")

    def sort_key(term_set: Any) -> tuple:
        card_id = str(getattr(term_set, "card_id", ""))
        tier = priority_rank.get(card_id)
        if tier is not None:
            return (0, tier, card_id)
        living = 0 if is_living(card_id) else 1
        year = start_year(card_id)
        recency = -year if prefer == "recent_active" else year
        return (1, living, recency, card_id)

    ordered = sorted(term_sets or [], key=sort_key)
    if max_cards is None or max_cards < 0:
        return ordered
    return ordered[:max_cards]
