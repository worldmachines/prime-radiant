"""The harvester seam: one interface, many sources (WS2, plan §7).

Every source the Observatory can ask — Wikipedia pageviews today, Google Books
ngrams / GDELT / Chronicling America once their licensing is settled — is the
same shape:

    plan(term_set)  -> [HarvestRequest]      what would you ask, and for what
    fetch(request)  -> HarvestResult         one attempt, one answer

Three things live around that seam and are the reason it exists:

**Fingerprints.** ``HarvestRequest.fingerprint()`` hashes everything that could
change the answer — source, source version, the term, the window, the
granularity and any source-specific options. It is the cache key, it is stored
on every row of ``salience_series``, and it is what makes re-harvest idempotent:
unchanged inputs hash the same, hit the cache, and cost zero requests.

**Budget.** A harvest run is bounded by a request count, not by wall clock.
Cache hits are free; only attempts that reach the transport are spent. When the
budget runs out the run stops cleanly and records where it stopped, so the next
run resumes from there rather than starting over. That is what "budgeted,
resumable" means in the pipeline spec.

**Transport.** No harvester calls ``requests`` directly; each takes a transport
object. Production passes :class:`RequestsTransport` (User-Agent, rate limit,
retry); tests pass a fake with recorded responses and never open a socket.
"""

from __future__ import annotations

import hashlib
import json
import random
import time
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Protocol, Sequence

__all__ = [
    "Budget",
    "HarvestCache",
    "HarvestPoint",
    "HarvestRequest",
    "HarvestResult",
    "Harvester",
    "RequestsTransport",
    "Response",
    "STATUS_ERROR",
    "STATUS_NOT_FETCHED",
    "STATUS_NOT_FOUND",
    "STATUS_OK",
    "Transport",
    "TransportError",
    "run_harvest",
    "utc_now",
]

STATUS_OK = "ok"
STATUS_NOT_FOUND = "not_found"
STATUS_ERROR = "error"
#: The source is implemented but deliberately not fetching — see the licensing
#: gate in ``sources/`` and plan §14 open question 2.
STATUS_NOT_FETCHED = "not_fetched"


def utc_now() -> str:
    """ISO-8601 UTC to the second. Injected, never called inside pure code."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


# --------------------------------------------------------------------------- #
# Transport                                                                    #
# --------------------------------------------------------------------------- #


class TransportError(RuntimeError):
    """A network-level failure that survived the transport's own retries."""


def _retry_after_seconds(headers: Mapping[str, str]) -> float | None:
    """Parse ``Retry-After`` (delta-seconds form only). ``None`` if absent."""
    for key, value in (headers or {}).items():
        if key.lower() == "retry-after":
            try:
                return max(0.0, float(str(value).strip()))
            except (TypeError, ValueError):
                return None
    return None


@dataclass(frozen=True)
class Response:
    """The only thing a harvester is allowed to see of the network."""

    status_code: int
    body: str = ""
    url: str = ""
    headers: Mapping[str, str] = field(default_factory=dict)

    def json(self) -> Any:
        return json.loads(self.body) if self.body else None


class Transport(Protocol):
    """A GET-only HTTP seam."""

    def get(self, url: str, *, headers: Mapping[str, str], timeout: float) -> Response:
        ...


@dataclass
class RequestsTransport:
    """``requests``-backed transport: identified, rate-limited, retried.

    * **User-Agent** — Wikimedia's REST policy asks every client to identify
      itself with a contact; an anonymous client is throttled or blocked. The
      value comes from params so it is the operator's identity, not a constant
      baked into a library.
    * **Rate limit** — a minimum interval between requests, enforced against a
      monotonic clock. The default is a full second, which is slower than it
      needs to be by any published ceiling and was still arrived at
      empirically: the first live harvest ran at 0.25s and collected 19
      consecutive HTTP 429s once a burst allowance ran out. A research harvest
      of a few hundred requests loses nothing by being a quiet neighbour.
    * **Retry** — bounded exponential backoff with jitter on 429/5xx and on
      transport exceptions, and a ``Retry-After`` header always wins over the
      computed backoff. 404 is *not* retried: it is a real answer (no such
      article) that the caller records as a gap.
    """

    user_agent: str
    min_interval_s: float = 1.0
    timeout_s: float = 30.0
    max_attempts: int = 5
    backoff_base_s: float = 2.0
    backoff_max_s: float = 60.0
    sleep: Callable[[float], None] = time.sleep
    clock: Callable[[], float] = time.monotonic
    _rng: random.Random = field(default_factory=lambda: random.Random(0))
    _last_call: float | None = field(default=None, init=False, repr=False)

    def _throttle(self) -> None:
        if self._last_call is not None:
            wait = self.min_interval_s - (self.clock() - self._last_call)
            if wait > 0:
                self.sleep(wait)
        self._last_call = self.clock()

    def get(self, url: str, *, headers: Mapping[str, str], timeout: float) -> Response:
        import requests  # local import: the seam must import cleanly offline

        hdrs = {"User-Agent": self.user_agent, "Accept": "application/json"}
        hdrs.update(headers or {})
        last_detail = ""
        for attempt in range(1, max(1, self.max_attempts) + 1):
            self._throttle()
            retry_after: float | None = None
            try:
                resp = requests.get(url, headers=hdrs, timeout=timeout or self.timeout_s)
                resp_headers = dict(getattr(resp, "headers", {}) or {})
                if resp.status_code == 429 or 500 <= resp.status_code < 600:
                    last_detail = f"HTTP {resp.status_code}"
                    if attempt >= self.max_attempts:
                        return Response(
                            resp.status_code, resp.text, url, resp_headers
                        )
                    retry_after = _retry_after_seconds(resp_headers)
                else:
                    return Response(resp.status_code, resp.text, url, resp_headers)
            except Exception as exc:  # noqa: BLE001 — normalized into TransportError
                last_detail = f"{type(exc).__name__}: {exc}"
                if attempt >= self.max_attempts:
                    raise TransportError(last_detail) from exc
            delay = min(self.backoff_max_s, self.backoff_base_s * 2 ** (attempt - 1))
            delay *= 0.5 + self._rng.random() / 2
            # The server's own instruction outranks our guess.
            if retry_after is not None:
                delay = max(delay, min(self.backoff_max_s, retry_after))
            self.sleep(delay)
        raise TransportError(last_detail or "exhausted retries")


# --------------------------------------------------------------------------- #
# Requests and results                                                         #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class HarvestRequest:
    """One question for one source. Its fingerprint is the cache key.

    ``options`` carries whatever else that source varies (Wikipedia's project /
    access / agent, an ngram corpus id, a GDELT mode). It is folded into the
    fingerprint, so changing an option is a different question and re-fetches
    rather than silently reusing an answer to a different one.
    """

    source: str
    source_version: str
    card_id: str
    term_set_id: str
    term: str
    granularity: str
    start: str
    end: str
    options: Mapping[str, str] = field(default_factory=dict)
    attempt_rank: int = 0

    def fingerprint(self) -> str:
        payload = json.dumps(
            {
                "source": self.source,
                "source_version": self.source_version,
                "term": self.term,
                "granularity": self.granularity,
                "start": self.start,
                "end": self.end,
                "options": {str(k): str(v) for k, v in sorted(self.options.items())},
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


@dataclass(frozen=True)
class HarvestPoint:
    """One measurement. ``period`` is ``YYYY-MM``, ``YYYY`` or ``YYYY0`` (decade)."""

    period: str
    value: float


@dataclass(frozen=True)
class HarvestResult:
    """The answer to one request, cacheable and self-describing.

    ``harvested_at`` is set once, when the answer first came off the network,
    and then travels with the cached record forever. A re-run from cache is
    therefore byte-identical — the timestamp is evidence of when the public
    record was read, not of when the pipeline last ran.
    """

    request_fingerprint: str
    source: str
    source_version: str
    card_id: str
    term_set_id: str
    term: str
    granularity: str
    start: str
    end: str
    status: str
    points: tuple[HarvestPoint, ...] = ()
    harvested_at: str = ""
    detail: str | None = None
    requests_spent: int = 0
    from_cache: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "request_fingerprint": self.request_fingerprint,
            "source": self.source,
            "source_version": self.source_version,
            "card_id": self.card_id,
            "term_set_id": self.term_set_id,
            "term": self.term,
            "granularity": self.granularity,
            "start": self.start,
            "end": self.end,
            "status": self.status,
            "points": [[p.period, p.value] for p in self.points],
            "harvested_at": self.harvested_at,
            "detail": self.detail,
            "requests_spent": self.requests_spent,
        }

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "HarvestResult":
        return cls(
            request_fingerprint=str(d.get("request_fingerprint") or ""),
            source=str(d.get("source") or ""),
            source_version=str(d.get("source_version") or ""),
            card_id=str(d.get("card_id") or ""),
            term_set_id=str(d.get("term_set_id") or ""),
            term=str(d.get("term") or ""),
            granularity=str(d.get("granularity") or ""),
            start=str(d.get("start") or ""),
            end=str(d.get("end") or ""),
            status=str(d.get("status") or STATUS_ERROR),
            points=tuple(
                HarvestPoint(str(p[0]), float(p[1]))
                for p in (d.get("points") or [])
                if isinstance(p, (list, tuple)) and len(p) >= 2
            ),
            harvested_at=str(d.get("harvested_at") or ""),
            detail=d.get("detail"),
            requests_spent=int(d.get("requests_spent") or 0),
        )


class Harvester(Protocol):
    """What every source implements. Two methods, no state the caller can see."""

    name: str
    source_version: str
    fetches: bool

    def plan(self, term_set: Any, params: Mapping[str, Any]) -> list[HarvestRequest]:
        """Ordered attempts for this card. Ordered = the order budget is spent."""

    def fetch(self, request: HarvestRequest) -> HarvestResult:
        """Make (at most) one logical request and normalize the answer."""


# --------------------------------------------------------------------------- #
# Budget                                                                       #
# --------------------------------------------------------------------------- #


@dataclass
class Budget:
    """A request allowance for one harvest run.

    Cache hits never touch this; only attempts that reach a transport do. The
    counter is the honest one — a source that internally retried three times
    reports the retries through ``HarvestResult.requests_spent`` and they are
    charged here.
    """

    max_requests: int
    spent: int = 0

    @property
    def remaining(self) -> int:
        return max(0, self.max_requests - self.spent)

    @property
    def exhausted(self) -> bool:
        return self.spent >= self.max_requests

    def spend(self, n: int = 1) -> None:
        self.spent += max(0, int(n))


# --------------------------------------------------------------------------- #
# Cache                                                                        #
# --------------------------------------------------------------------------- #


class HarvestCache:
    """Append-only JSONL of harvest results, keyed by request fingerprint.

    JSONL rather than one file per fingerprint on purpose: this cache is the
    project's *committed evidence* that the public record said what it said, so
    it has to be reviewable in a diff and cheap to carry in git. Later records
    win on replay, which makes a deliberate re-harvest (append a new record)
    work without rewriting history.

    Records whose status is not ``ok`` are cached too — a 404 is a real answer
    about a term, and re-asking it every run would burn the budget on a
    question already settled. What is **not** cached is a transient failure
    (``error``): a 429 or a dropped connection says nothing about the term, so
    persisting it would grow the committed evidence with noise and, on the next
    run, hand back a "result" that was only ever a bad afternoon. Those are
    re-asked, which is what ``retry_statuses`` names.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._entries: dict[str, HarvestResult] = {}
        self._loaded = False
        self._pending: list[HarvestResult] = []

    def load(self) -> "HarvestCache":
        self._entries.clear()
        if self.path.exists():
            with self.path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    result = HarvestResult.from_dict(rec)
                    if result.request_fingerprint:
                        self._entries[result.request_fingerprint] = result
        self._loaded = True
        return self

    def get(self, fingerprint: str) -> HarvestResult | None:
        if not self._loaded:
            self.load()
        hit = self._entries.get(fingerprint)
        if hit is None:
            return None
        return replace(hit, from_cache=True, requests_spent=0)

    def put(self, result: HarvestResult) -> None:
        if not self._loaded:
            self.load()
        self._entries[result.request_fingerprint] = result
        self._pending.append(result)

    def flush(self) -> int:
        """Append pending records. Returns how many were written."""
        if not self._pending:
            return 0
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            for result in self._pending:
                fh.write(
                    json.dumps(result.as_dict(), sort_keys=True, ensure_ascii=False)
                    + "\n"
                )
        written = len(self._pending)
        self._pending = []
        return written

    def __len__(self) -> int:
        if not self._loaded:
            self.load()
        return len(self._entries)


# --------------------------------------------------------------------------- #
# The run loop                                                                 #
# --------------------------------------------------------------------------- #


def run_harvest(
    term_sets: Sequence[Any],
    harvesters: Iterable[Harvester],
    *,
    cache: HarvestCache,
    budget: Budget,
    params: Mapping[str, Any] | None = None,
    retry_statuses: Iterable[str] = (STATUS_ERROR,),
    now: Callable[[], str] = utc_now,
) -> tuple[list[HarvestResult], dict[str, Any]]:
    """Harvest every planned request, cache-first and budget-bounded.

    The loop is **card-major**: all sources for card 1, then card 2. When the
    budget runs out mid-run that leaves a prefix of cards fully harvested
    rather than every card half-harvested — which is what makes the next run's
    resume useful instead of merely cheaper.

    Within a card a source's attempts are tried **in plan order and stop at the
    first success**: the plan is a ranked list of surface forms, so a hit on
    rank 0 makes ranks 1..n pointless and the budget goes to the next card.

    An exhausted budget stops **fetching**, not iterating. Cache replays are
    free, so a run continues to land every already-harvested series after the
    budget is gone — which is also what makes a zero budget a legitimate
    offline mode rather than a no-op. ``stopped_at_card`` records the first
    card that wanted a request it could not afford.
    """
    p = dict(params or {})
    retry = {s for s in retry_statuses}
    results: list[HarvestResult] = []
    log: dict[str, Any] = {
        "requests_spent": 0,
        "cache_hits": 0,
        "fetched": 0,
        "not_found": 0,
        "errors": 0,
        "not_fetched": 0,
        "budget_max": budget.max_requests,
        "budget_exhausted": False,
        "cards_planned": len(term_sets),
        "cards_attempted": 0,
        "stopped_at_card": None,
        "per_source": {},
    }
    harvester_list = list(harvesters)

    def bump(source: str, key: str, n: int = 1) -> None:
        bucket = log["per_source"].setdefault(
            source,
            {"requests_spent": 0, "cache_hits": 0, "ok": 0, "not_found": 0,
             "errors": 0, "not_fetched": 0},
        )
        bucket[key] = bucket.get(key, 0) + n

    for term_set in term_sets:
        log["cards_attempted"] += 1
        for harvester in harvester_list:
            requests_planned = harvester.plan(term_set, p)
            for request in requests_planned:
                fingerprint = request.fingerprint()
                cached = cache.get(fingerprint)
                if cached is not None and cached.status not in retry:
                    log["cache_hits"] += 1
                    bump(harvester.name, "cache_hits")
                    results.append(cached)
                    if cached.status == STATUS_OK:
                        break
                    continue
                if harvester.fetches and budget.exhausted:
                    log["budget_exhausted"] = True
                    if log["stopped_at_card"] is None:
                        log["stopped_at_card"] = getattr(term_set, "card_id", None)
                    # Stop *this source* for this card; later cards may still
                    # have cached answers worth replaying for free.
                    break
                result = harvester.fetch(request)
                if not result.harvested_at:
                    result = replace(result, harvested_at=now())
                if harvester.fetches:
                    budget.spend(result.requests_spent or 1)
                    log["requests_spent"] += result.requests_spent or 1
                    bump(harvester.name, "requests_spent", result.requests_spent or 1)
                # Settled answers are evidence; transient failures are not.
                if result.status not in retry:
                    cache.put(result)
                results.append(result)
                if result.status == STATUS_OK:
                    log["fetched"] += 1
                    bump(harvester.name, "ok")
                    break
                if result.status == STATUS_NOT_FOUND:
                    log["not_found"] += 1
                    bump(harvester.name, "not_found")
                elif result.status == STATUS_NOT_FETCHED:
                    log["not_fetched"] += 1
                    bump(harvester.name, "not_fetched")
                else:
                    log["errors"] += 1
                    bump(harvester.name, "errors")

    log["cache_written"] = cache.flush()
    log["cache_size"] = len(cache)
    log["budget_remaining"] = budget.remaining
    return results, log
