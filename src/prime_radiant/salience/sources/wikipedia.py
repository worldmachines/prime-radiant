"""Wikipedia pageviews — the one source that fetches (WS2, plan §7).

Why this source first, and alone: it is the only one of the four in the plan
that is **clearly open and keyless**. The Wikimedia REST API needs no account,
no token and no licence negotiation; the aggregate counts it returns are
published under CC0. The other three sit behind a licensing decision that
belongs to the user, not to this module (see ``sources/__init__.py``).

Endpoint::

    GET https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article
        /{project}/{access}/{agent}/{article}/{granularity}/{start}/{end}

Two properties of the data shape everything downstream:

* **The floor is 2015-07-01.** The pageviews API simply has nothing before it.
  Any question this source can answer is a question about the last decade, so
  a salience *arc* from it resolves decades only at 2010s-vs-2020s. Rows carry
  their window; the report says so; SalienceBench scores within it and states
  the limit rather than pretending to a century of coverage.
* **404 is an answer, not a failure.** It means "no article by that title" —
  a fact about the term, cached like any other, never retried. That is why
  term derivation ranks candidates: a 404 on rank 0 costs one request and the
  next rank is tried, and a card that 404s on every rank is a reported gap
  with the exact titles that were tried.

``agent=user`` by default: automated and spider traffic is bot noise, and
salience means *people* looking.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping
from urllib.parse import quote

from prime_radiant.salience.harvest import (
    STATUS_ERROR,
    STATUS_NOT_FOUND,
    STATUS_OK,
    HarvestPoint,
    HarvestRequest,
    HarvestResult,
    Response,
    Transport,
    TransportError,
)

API_ROOT = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"

#: The API has no data before this month. Requests are clamped to it rather
#: than rejected, so a card's configured window can stay era-shaped.
DATA_FLOOR = "2015-07"


def _month_to_api(period: str, *, end_of_month: bool = False) -> str:
    """``'2015-07'`` → ``'2015070100'`` (or the 28th, for a safe window end)."""
    year, _, month = period.partition("-")
    day = "28" if end_of_month else "01"
    return f"{int(year):04d}{int(month or 1):02d}{day}00"


def _timestamp_to_period(ts: str, granularity: str) -> str:
    """API ``'2015070100'`` → ``'2015-07'`` (monthly) or ``'2015'`` (yearly)."""
    ts = str(ts)
    if granularity == "year":
        return ts[:4]
    return f"{ts[:4]}-{ts[4:6]}"


def _clamp_start(start: str) -> str:
    return max(str(start or DATA_FLOOR), DATA_FLOOR)


def article_title(term: str) -> str:
    """Term → the article title form: spaces to underscores, nothing else.

    Wikipedia capitalizes the first character itself and resolves redirects, so
    the corpus's own casing is the right thing to send. Rewriting it (title-
    casing, lowercasing) would turn hits into misses.
    """
    return " ".join((term or "").split()).replace(" ", "_")


@dataclass
class WikipediaPageviewsHarvester:
    """Plans one request per ranked title candidate; fetches the first that exists."""

    name: str = "wikipedia_pageviews"
    source_version: str = "rest_v1/per-article"
    fetches: bool = True
    default_disabled_reason: str = "disabled in params"

    transport: Transport | None = None
    project: str = "en.wikipedia"
    access: str = "all-access"
    agent: str = "user"
    granularity: str = "month"
    start: str = DATA_FLOOR
    end: str = "2026-08"
    timeout_s: float = 30.0
    max_titles: int = 3
    api_root: str = API_ROOT
    _extra: Mapping[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------ #

    @classmethod
    def from_params(
        cls, cfg: Mapping[str, Any], *, transport: Transport | None = None
    ) -> "WikipediaPageviewsHarvester":
        return cls(
            transport=transport,
            project=str(cfg.get("project", "en.wikipedia")),
            access=str(cfg.get("access", "all-access")),
            agent=str(cfg.get("agent", "user")),
            granularity=str(cfg.get("granularity", "month")),
            start=_clamp_start(str(cfg.get("start", DATA_FLOOR))),
            end=str(cfg.get("end", "2026-08")),
            timeout_s=float(cfg.get("timeout_s", 30.0)),
            max_titles=int(cfg.get("max_titles", 3)),
            api_root=str(cfg.get("api_root", API_ROOT)),
        )

    # ------------------------------------------------------------------ #

    def plan(
        self, term_set: Any, params: Mapping[str, Any] | None = None
    ) -> list[HarvestRequest]:
        """One request per title candidate, in the term set's own rank order."""
        candidates = list(getattr(term_set, "title_candidates", ()) or ())
        options = {
            "project": self.project,
            "access": self.access,
            "agent": self.agent,
        }
        return [
            HarvestRequest(
                source=self.name,
                source_version=self.source_version,
                card_id=getattr(term_set, "card_id", ""),
                term_set_id=getattr(term_set, "term_set_id", ""),
                term=term,
                granularity=self.granularity,
                start=_clamp_start(self.start),
                end=self.end,
                options=options,
                attempt_rank=rank,
            )
            for rank, term in enumerate(candidates[: max(0, self.max_titles)])
        ]

    def url_for(self, request: HarvestRequest) -> str:
        title = quote(article_title(request.term), safe="")
        api_granularity = "monthly" if request.granularity == "month" else "daily"
        return (
            f"{self.api_root}/{request.options.get('project', self.project)}"
            f"/{request.options.get('access', self.access)}"
            f"/{request.options.get('agent', self.agent)}"
            f"/{title}/{api_granularity}"
            f"/{_month_to_api(_clamp_start(request.start))}"
            f"/{_month_to_api(request.end, end_of_month=True)}"
        )

    def fetch(self, request: HarvestRequest) -> HarvestResult:
        if self.transport is None:
            raise RuntimeError(
                "WikipediaPageviewsHarvester needs a transport; the pipeline "
                "builds one from params:salience.harvest.transport."
            )
        url = self.url_for(request)
        base = dict(
            request_fingerprint=request.fingerprint(),
            source=self.name,
            source_version=self.source_version,
            card_id=request.card_id,
            term_set_id=request.term_set_id,
            term=request.term,
            granularity=request.granularity,
            start=_clamp_start(request.start),
            end=request.end,
            requests_spent=1,
        )
        try:
            resp = self.transport.get(url, headers={}, timeout=self.timeout_s)
        except TransportError as exc:
            return HarvestResult(status=STATUS_ERROR, detail=str(exc), **base)
        return self._parse(resp, request, base)

    # ------------------------------------------------------------------ #

    def _parse(
        self,
        resp: Response,
        request: HarvestRequest,
        base: Mapping[str, Any],
    ) -> HarvestResult:
        if resp.status_code == 404:
            return HarvestResult(
                status=STATUS_NOT_FOUND,
                detail=f"no article for title {article_title(request.term)!r}",
                **base,
            )
        if resp.status_code != 200:
            return HarvestResult(
                status=STATUS_ERROR,
                detail=f"HTTP {resp.status_code}",
                **base,
            )
        try:
            payload = resp.json() or {}
        except ValueError as exc:
            return HarvestResult(
                status=STATUS_ERROR, detail=f"unparsable body: {exc}", **base
            )
        items = payload.get("items") if isinstance(payload, dict) else None
        if not items:
            # A 200 with no items is a real "nobody looked", not an error; it
            # is still a gap for a *series*, so it reads as not_found.
            return HarvestResult(
                status=STATUS_NOT_FOUND, detail="empty items", **base
            )
        by_period: dict[str, float] = {}
        for item in items:
            if not isinstance(item, dict):
                continue
            ts = item.get("timestamp")
            views = item.get("views")
            if ts is None or views is None:
                continue
            period = _timestamp_to_period(ts, request.granularity)
            by_period[period] = by_period.get(period, 0.0) + float(views)
        points = tuple(
            HarvestPoint(period, by_period[period]) for period in sorted(by_period)
        )
        if not points:
            return HarvestResult(
                status=STATUS_NOT_FOUND, detail="no usable points", **base
            )
        return HarvestResult(status=STATUS_OK, points=points, **base)


__all__ = [
    "API_ROOT",
    "DATA_FLOOR",
    "WikipediaPageviewsHarvester",
    "article_title",
]
