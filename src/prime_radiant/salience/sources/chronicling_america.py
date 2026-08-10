"""Chronicling America — **NOT FETCHED** (licensing decision open).

The Library of Congress's digitized newspaper archive, 1756–1963. This is the
plan's *historical* news channel: the only candidate that can say how loud a
machine was in the century where neither Wikipedia (2015+) nor GDELT (1979+)
exists. For MM-era cards it is the difference between a salience arc and a
blank.

What is open:

* The LoC content is largely public-domain and the search API is open, but
  loc.gov publishes a rate/etiquette policy for bulk programmatic access that
  a corpus-wide pass would sit squarely inside.
* Hit counts from OCR'd newspaper text need a denominator (pages digitized per
  year, which varies by orders of magnitude) before they mean anything. That
  normalization choice is a methodology decision worth making with the user
  rather than silently inside a harvester.

**What flips on when it is decided.** Set
``salience.sources.chronicling_america.enabled: true``, pass a transport, and
add the per-year denominator to ``options`` so it lands in the fingerprint —
the normalizer already scales per-source, so a corrected series drops in
without touching anything downstream.
"""

from __future__ import annotations

from dataclasses import dataclass

from prime_radiant.salience.sources._gated import GatedHarvester


@dataclass
class ChroniclingAmericaHarvester(GatedHarvester):
    """Per-year newspaper hit counts, 1756–1963."""

    name: str = "chronicling_america"
    source_version: str = "loc-search-v1"
    fetches: bool = False
    granularity: str = "year"
    start: str = "1756"
    end: str = "1963"
    corpus: str = "chroniclingamerica"
    default_disabled_reason: str = (
        "NOT FETCHED — Chronicling America bulk-access + denominator decision "
        "open (plan §14 open question 2)"
    )
    licensing_note: str = (
        "NOT FETCHED. Content is largely public domain but loc.gov publishes a "
        "bulk-access etiquette policy, and raw OCR hit counts need a "
        "pages-digitized-per-year denominator before they are meaningful. Both "
        "are the user's call; enable via "
        "salience.sources.chronicling_america.enabled once decided."
    )


__all__ = ["ChroniclingAmericaHarvester"]
