"""GDELT — **NOT FETCHED** (licensing decision open).

GDELT is the plan's candidate for the *news* channel: worldwide broadcast,
print and web coverage, indexed since 1979 (and the Summary/DOC 2.0 APIs give
a term's share of global coverage as a time series). It is the natural
counterweight to Wikipedia — a machine can be loud in the press and quiet on
an encyclopedia, and the difference is itself a salience signal.

What is open:

* GDELT's data is free to use for academic and non-commercial purposes with
  attribution; the terms for redistributing a *derived* series inside a
  published benchmark are the part that needs the user's reading.
* The query APIs have an undocumented rate ceiling and a 250-result cap that
  shapes how many requests a full corpus pass costs. That is a budget question,
  not a code question, but it wants deciding at the same time.

**What flips on when it is decided.** Set
``salience.sources.gdelt.enabled: true`` and pass a transport. ``plan()``
already emits one request per term with the mode in ``options`` and the window
in the fingerprint; ``fetch`` needs a body that maps the timeline JSON onto
:class:`~prime_radiant.salience.harvest.HarvestPoint`. Coverage would extend
the observatory's floor from 2015 back to 1979 for every card, which is what
makes DM-era arcs resolvable at decade granularity.
"""

from __future__ import annotations

from dataclasses import dataclass

from prime_radiant.salience.sources._gated import GatedHarvester


@dataclass
class GdeltHarvester(GatedHarvester):
    """Share-of-global-news-coverage timeline for a term."""

    name: str = "gdelt"
    source_version: str = "doc-2.0-timelinevol"
    fetches: bool = False
    granularity: str = "month"
    start: str = "1979-01"
    end: str = "2026-08"
    corpus: str = "timelinevol"
    default_disabled_reason: str = (
        "NOT FETCHED — GDELT licensing/redistribution decision open "
        "(plan §14 open question 2)"
    )
    licensing_note: str = (
        "NOT FETCHED. Free for academic/non-commercial use with attribution; "
        "redistribution of derived series inside a published benchmark needs "
        "the user's reading of the terms. Enable via "
        "salience.sources.gdelt.enabled once decided."
    )

    def _options(self) -> dict[str, str]:
        return {"mode": self.corpus or "timelinevol"}


__all__ = ["GdeltHarvester"]
