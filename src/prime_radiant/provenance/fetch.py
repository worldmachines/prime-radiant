"""Network fetchers — the only module in the package that goes online.

Three entry points, all returning :class:`FetchResult`:

- :meth:`WikipediaFetcher.fetch` — MediaWiki ``action=parse``; pins by ``oldid``,
  and when given only a title resolves the current revision and records its id.
  One request per page. Missing titles and disambiguation pages are reported,
  never guessed around.
- :func:`fetch_url` — plain GET; HTML is rendered to text, ``text/*`` kept as is.
- :func:`fetch_doi` — resolves ``https://doi.org/<doi>`` and snapshots the landing page.

Every request goes through a shared :class:`RateLimiter` (≤ 1 request/second by
default, per COMMON.md) and a tenacity retry on transient failures (network
errors, 429, 5xx). The User-Agent identifies the project, as Wikimedia asks.

Tests never call these; they monkeypatch ``session`` with a stub whose ``get``
returns canned responses (see ``tests/provenance/``).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Optional
from urllib.parse import quote

import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from prime_radiant.provenance.text import html_to_text, plain_to_text

USER_AGENT = (
    "PrimeRadiant-provenance/0.1 (https://github.com/aneeshsathe/prime-radiant; "
    "research corpus source pinning; contact: aneesh.sathe@qureator.com)"
)
DEFAULT_TIMEOUT = 30.0


class TransientFetchError(RuntimeError):
    """Retryable: network error, 429, or 5xx."""


class FetchError(RuntimeError):
    """Not retryable: 4xx other than 429, API error, unsupported content."""


class RateLimiter:
    """Blocking limiter: at most one call per ``min_interval`` seconds."""

    def __init__(self, min_interval: float = 1.0, sleep: Callable[[float], None] = time.sleep,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.min_interval = min_interval
        self._sleep = sleep
        self._clock = clock
        self._last: float | None = None

    def wait(self) -> None:
        now = self._clock()
        if self._last is not None:
            gap = self.min_interval - (now - self._last)
            if gap > 0:
                self._sleep(gap)
                now = self._clock()
        self._last = now


_DEFAULT_LIMITER = RateLimiter()


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    return s


@dataclass
class FetchResult:
    url: str
    resolved_url: str
    text: str
    content_type: Optional[str]
    fetch_status: Any
    source_kind: str = "url"
    oldid: Optional[int] = None
    doi: Optional[str] = None
    title: Optional[str] = None
    resolved_title: Optional[str] = None
    lang: Optional[str] = None
    missing: bool = False
    disambiguation: bool = False
    redirected_from: Optional[str] = None
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.missing and not self.disambiguation and bool(self.text)

    def meta(self, retrieved: str) -> dict[str, Any]:
        """The sidecar dict for :meth:`SnapshotStore.put`."""
        d: dict[str, Any] = {
            "url": self.url,
            "resolved_url": self.resolved_url,
            "retrieved": retrieved,
            "fetch_status": self.fetch_status,
            "content_type": self.content_type,
            "oldid": self.oldid,
            "doi": self.doi,
            "title": self.title,
            "resolved_title": self.resolved_title,
            "lang": self.lang,
            "source_kind": self.source_kind,
        }
        if self.redirected_from:
            d["redirected_from"] = self.redirected_from
        d.update(self.extra)
        return d


def _raise_for_transient(resp: requests.Response) -> None:
    if resp.status_code == 429 or resp.status_code >= 500:
        raise TransientFetchError(f"HTTP {resp.status_code} for {resp.url}")


_retrying = retry(
    reraise=True,
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=1, max=20),
    retry=retry_if_exception_type((TransientFetchError, requests.ConnectionError, requests.Timeout)),
)


@_retrying
def _get(session: requests.Session, url: str, *, params: dict | None = None,
         limiter: RateLimiter = _DEFAULT_LIMITER, headers: dict | None = None,
         timeout: float = DEFAULT_TIMEOUT) -> requests.Response:
    limiter.wait()
    resp = session.get(url, params=params, headers=headers, timeout=timeout, allow_redirects=True)
    _raise_for_transient(resp)
    return resp


# --------------------------------------------------------------------------- #
# Wikipedia                                                                   #
# --------------------------------------------------------------------------- #


def wikipedia_article_url(title: str, lang: str = "en") -> str:
    return f"https://{lang}.wikipedia.org/wiki/{quote(title.replace(' ', '_'), safe=':/(),!$&*+;=@')}"


def wikipedia_permalink(oldid: int, lang: str = "en") -> str:
    return f"https://{lang}.wikipedia.org/w/index.php?oldid={oldid}"


class WikipediaFetcher:
    """``action=parse`` client. ``lang`` selects the wiki (``en`` by default)."""

    def __init__(self, session: requests.Session | None = None, lang: str = "en",
                 limiter: RateLimiter | None = None) -> None:
        self.session = session or make_session()
        self.lang = lang
        self.limiter = limiter or _DEFAULT_LIMITER

    def api_url(self, lang: str | None = None) -> str:
        return f"https://{lang or self.lang}.wikipedia.org/w/api.php"

    def fetch(self, title: str | None = None, oldid: int | None = None,
              lang: str | None = None) -> FetchResult:
        """Fetch one page — by ``oldid`` (pinned) or by ``title`` (current revision).

        Returns a result with ``missing=True`` for unknown titles/revisions and
        ``disambiguation=True`` for disambiguation pages; neither is an error.
        """
        if (title is None) == (oldid is None):
            raise ValueError("give exactly one of title / oldid")
        lang = lang or self.lang
        params = {
            "action": "parse",
            "format": "json",
            "formatversion": "2",
            "prop": "text|revid|properties|displaytitle",
            "disabletoc": "1",
            "disableeditsection": "1",
        }
        if oldid is not None:
            params["oldid"] = str(oldid)
        else:
            params["page"] = title
            params["redirects"] = "1"
        resp = _get(self.session, self.api_url(lang), params=params, limiter=self.limiter)
        requested_url = wikipedia_permalink(oldid, lang) if oldid is not None else wikipedia_article_url(title, lang)
        try:
            payload = resp.json()
        except ValueError as e:
            raise FetchError(f"non-JSON response from {resp.url}: {e}") from e

        if "error" in payload:
            code = payload["error"].get("code", "")
            if code in {"missingtitle", "nosuchrevid", "invalidtitle"}:
                return FetchResult(
                    url=requested_url, resolved_url=requested_url, text="",
                    content_type=None, fetch_status=code, source_kind="wikipedia",
                    oldid=oldid, title=title, lang=lang, missing=True,
                )
            raise FetchError(f"MediaWiki error {code}: {payload['error'].get('info')}")

        parse = payload["parse"]
        resolved_title = parse.get("title") or title
        revid = int(parse["revid"])
        props = parse.get("properties") or {}
        if isinstance(props, list):   # formatversion=1 shape, defensive
            props = {p.get("name"): p.get("*") for p in props}
        is_disambig = "disambiguation" in props
        redirected_from = None
        for r in parse.get("redirects") or []:
            redirected_from = r.get("from")
        text = html_to_text(parse.get("text") or "")
        if text and resolved_title:
            text = f"{resolved_title}\n{text}"
        return FetchResult(
            url=wikipedia_article_url(resolved_title, lang),
            resolved_url=wikipedia_permalink(revid, lang),
            text=text,
            content_type="text/html",
            fetch_status=resp.status_code,
            source_kind="wikipedia",
            oldid=revid,
            title=title,
            resolved_title=resolved_title,
            lang=lang,
            disambiguation=is_disambig,
            redirected_from=redirected_from,
            extra={"pageid": parse.get("pageid")},
        )


# --------------------------------------------------------------------------- #
# Generic URL + DOI                                                           #
# --------------------------------------------------------------------------- #


def _body_to_text(resp: requests.Response) -> tuple[str, str]:
    ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
    if ctype in {"text/html", "application/xhtml+xml"} or (not ctype and resp.text.lstrip().startswith("<")):
        return html_to_text(resp.text), ctype or "text/html"
    if ctype.startswith("text/") or ctype in {"application/json", "application/xml"}:
        return plain_to_text(resp.text), ctype
    # PDFs and binaries: no extractor available without a new dependency.
    return "", ctype or "application/octet-stream"


def fetch_url(url: str, session: requests.Session | None = None,
              limiter: RateLimiter | None = None) -> FetchResult:
    """GET a URL and render it to text. Non-text bodies return ``text=""``."""
    session = session or make_session()
    resp = _get(session, url, limiter=limiter or _DEFAULT_LIMITER,
                headers={"Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.5"})
    if resp.status_code >= 400:
        return FetchResult(url=url, resolved_url=resp.url, text="", content_type=None,
                           fetch_status=resp.status_code, missing=True)
    text, ctype = _body_to_text(resp)
    return FetchResult(url=url, resolved_url=resp.url, text=text, content_type=ctype,
                       fetch_status=resp.status_code, source_kind="url")


def fetch_doi(doi: str, session: requests.Session | None = None,
              limiter: RateLimiter | None = None) -> FetchResult:
    """Resolve a DOI through doi.org and snapshot the landing page."""
    doi = doi.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):]
    r = fetch_url(f"https://doi.org/{doi}", session=session, limiter=limiter)
    r.doi = doi
    r.source_kind = "doi"
    return r
