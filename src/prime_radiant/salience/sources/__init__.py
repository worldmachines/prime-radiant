"""Salience sources — one module per public record, one shared interface.

Exactly one source fetches today:

============================  =======  ==================================
source                        fetches  why
============================  =======  ==================================
``wikipedia_pageviews``       yes      Wikimedia REST, keyless, CC0 counts
``books_ngrams``              no       licensing decision open (plan §14.2)
``gdelt``                     no       licensing decision open
``chronicling_america``       no       licensing decision open
============================  =======  ==================================

The three gated sources are *implemented*, not absent: they plan real requests,
declare their windows and granularity, and return
:data:`~prime_radiant.salience.harvest.STATUS_NOT_FETCHED` with the reason.
That keeps the gap visible in every report instead of invisible in a TODO, and
means flipping ``enabled: true`` in ``parameters_salience.yml`` after the user
decides is the whole change — no new interface work.

The decision itself is the user's (plan §14 open question 2: "WS2 source
licensing check before SalienceBench is published externally"). It is not
resolved here.
"""

from __future__ import annotations

from typing import Any, Mapping

from prime_radiant.salience.sources.books_ngrams import BooksNgramsHarvester
from prime_radiant.salience.sources.chronicling_america import (
    ChroniclingAmericaHarvester,
)
from prime_radiant.salience.sources.gdelt import GdeltHarvester
from prime_radiant.salience.sources.wikipedia import WikipediaPageviewsHarvester

#: name → harvester class. The pipeline instantiates from this by name, so a
#: new source is one module plus one entry.
SOURCE_REGISTRY: dict[str, type] = {
    WikipediaPageviewsHarvester.name: WikipediaPageviewsHarvester,
    BooksNgramsHarvester.name: BooksNgramsHarvester,
    GdeltHarvester.name: GdeltHarvester,
    ChroniclingAmericaHarvester.name: ChroniclingAmericaHarvester,
}


def build_harvesters(
    params: Mapping[str, Any],
    *,
    transport: Any | None = None,
) -> tuple[list[Any], list[dict[str, Any]]]:
    """Instantiate every enabled source. Returns ``(harvesters, disabled)``.

    ``disabled`` is not a discard pile — it is carried into the manifest and
    the report so that "we did not look at books ngrams" is a stated finding
    with a stated reason, not a silent absence.
    """
    sources_cfg = dict((params or {}).get("sources") or {})
    harvesters: list[Any] = []
    disabled: list[dict[str, Any]] = []
    for name in sorted(SOURCE_REGISTRY):
        cfg = dict(sources_cfg.get(name) or {})
        cls = SOURCE_REGISTRY[name]
        if not cfg.get("enabled", False):
            disabled.append(
                {
                    "source": name,
                    "reason": cfg.get("disabled_reason")
                    or getattr(cls, "default_disabled_reason", "disabled in params"),
                    "fetches": bool(getattr(cls, "fetches", False)),
                }
            )
            continue
        harvesters.append(cls.from_params(cfg, transport=transport))
    return harvesters, disabled


__all__ = [
    "BooksNgramsHarvester",
    "ChroniclingAmericaHarvester",
    "GdeltHarvester",
    "SOURCE_REGISTRY",
    "WikipediaPageviewsHarvester",
    "build_harvesters",
]
