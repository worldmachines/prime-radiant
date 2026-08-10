"""Shared body for sources that are implemented but not fetching.

A gated source is a *complete* harvester with one deliberate hole: ``fetch``
returns :data:`~prime_radiant.salience.harvest.STATUS_NOT_FETCHED` instead of
opening a socket. Everything else is real — it plans the requests it would
make, declares its window, granularity and corpus options, and its planned
requests fingerprint exactly as they will when it is switched on.

This is not ceremony. It buys three things:

1. **The gap is reported, not forgotten.** Every run's manifest and report
   names the gated sources and the reason, so "we have no pre-2015 coverage"
   is a standing finding rather than something a reader has to infer.
2. **Turning one on is a config change.** ``enabled: true`` plus a transport;
   no interface work, no new node, no schema migration.
3. **The gate stays where it belongs.** The licensing question is the user's
   (plan §14, open question 2). Code that quietly fetched would resolve it by
   accident.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from prime_radiant.salience.harvest import (
    STATUS_NOT_FETCHED,
    HarvestRequest,
    HarvestResult,
    Transport,
)


@dataclass
class GatedHarvester:
    """Base for the three licensing-gated sources.

    Subclasses set ``name``, ``source_version``, ``granularity``, the default
    window, ``default_disabled_reason`` and ``licensing_note``, and override
    :meth:`_options` if the source varies anything else.
    """

    name: str = "gated"
    source_version: str = "v0"
    #: False until the licensing decision lands — the budget never charges it.
    fetches: bool = False
    default_disabled_reason: str = "licensing decision open (plan §14.2)"
    licensing_note: str = ""

    transport: Transport | None = None
    granularity: str = "decade"
    start: str = "1800"
    end: str = "2019"
    max_terms: int = 3
    corpus: str = ""
    _extra: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def from_params(
        cls, cfg: Mapping[str, Any], *, transport: Transport | None = None
    ) -> "GatedHarvester":
        inst = cls(transport=transport)
        inst.granularity = str(cfg.get("granularity", inst.granularity))
        inst.start = str(cfg.get("start", inst.start))
        inst.end = str(cfg.get("end", inst.end))
        inst.max_terms = int(cfg.get("max_terms", inst.max_terms))
        inst.corpus = str(cfg.get("corpus", inst.corpus))
        inst._extra = dict(cfg)
        return inst

    def _options(self) -> dict[str, str]:
        return {"corpus": self.corpus} if self.corpus else {}

    def plan(
        self, term_set: Any, params: Mapping[str, Any] | None = None
    ) -> list[HarvestRequest]:
        """The requests this source *would* make — real, fingerprintable, unsent."""
        terms = list(getattr(term_set, "terms", ()) or ())
        options = self._options()
        return [
            HarvestRequest(
                source=self.name,
                source_version=self.source_version,
                card_id=getattr(term_set, "card_id", ""),
                term_set_id=getattr(term_set, "term_set_id", ""),
                term=term,
                granularity=self.granularity,
                start=self.start,
                end=self.end,
                options=options,
                attempt_rank=rank,
            )
            for rank, term in enumerate(terms[: max(0, self.max_terms)])
        ]

    def fetch(self, request: HarvestRequest) -> HarvestResult:
        return HarvestResult(
            request_fingerprint=request.fingerprint(),
            source=self.name,
            source_version=self.source_version,
            card_id=request.card_id,
            term_set_id=request.term_set_id,
            term=request.term,
            granularity=request.granularity,
            start=request.start,
            end=request.end,
            status=STATUS_NOT_FETCHED,
            detail=self.licensing_note or self.default_disabled_reason,
            requests_spent=0,
        )


__all__ = ["GatedHarvester"]
