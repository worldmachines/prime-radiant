"""Network fetchers — the only module in the package that goes online.

Three entry points, all returning :class:`FetchResult`:

- :meth:`WikipediaFetcher.fetch` — MediaWiki ``action=parse``; pins by ``oldid``,
  and when given only a title resolves the current revision and records its id.
  One request per page. Missing titles and disambiguation pages are reported,
  never guessed around.
- :func:`fetch_url` — plain GET; HTML is rendered to text, ``text/*`` kept as is,
  ``application/pdf`` extracted with pypdf. When the live host blocks us (403,
  429, 5xx, or a connection error) it falls back to the Wayback Machine: the
  availability API is asked for the closest capture, the capture is fetched in
  its raw ``id_`` form, and the sidecar records ``fetched_via: wayback`` plus
  the ``archive_url`` that goes into the citation. No capture ⇒ the original
  error, unchanged.
- :func:`fetch_doi` — resolves ``https://doi.org/<doi>`` and snapshots the landing page.

Every request goes through a shared :class:`RateLimiter` (≤ 1 request/second by
default, per COMMON.md) and a tenacity retry on transient failures (network
errors, 429, 5xx). The User-Agent identifies the project, as Wikimedia asks. It
is descriptive and truthful, and is never disguised as a browser to get past a
block: a host that refuses this client is refused right back, and the archive is
the answer rather than a lie about who we are.

Tests never call these; they monkeypatch ``session`` with a stub whose ``get``
returns canned responses (see ``tests/provenance/``).
"""

from __future__ import annotations

import re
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

from prime_radiant.provenance.text import (
    PdfExtractionError,
    html_to_text,
    looks_like_pdf,
    pdf_page_count,
    pdf_to_text,
    plain_to_text,
)

USER_AGENT = (
    "PrimeRadiant-provenance/0.1 (https://github.com/aneeshsathe/prime-radiant; "
    "research corpus source pinning; contact: aneesh.sathe@qureator.com)"
)
DEFAULT_TIMEOUT = 30.0

PDF_CONTENT_TYPES = frozenset({"application/pdf", "application/x-pdf"})
# Statuses that mean "this host will not serve us", as opposed to "there is no
# such page". Only these send us to the archive; a 404 is answered honestly.
ARCHIVE_FALLBACK_STATUSES = frozenset({401, 403, 406, 429, 451})
WAYBACK_AVAILABILITY_API = "https://archive.org/wayback/available"
# A capture shorter than this is refused rather than pinned: publisher pages
# behind a JS shell archive as "Loading..." (11 chars), which would pass every
# structural check while containing no source. Measured live on
# doi:10.1093/qje/qjt012, 2026-09-09.
MIN_ARCHIVE_TEXT_CHARS = 500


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


    def redirect_target(self, title: str, lang: str | None = None) -> Optional[str]:
        """The article ``title`` redirects to, or None if it is not a redirect.

        ``action=query&redirects=1`` — one request. A title that does not exist
        at all, or that is a real article rather than a redirect, both answer
        None: the caller must not treat "exists" as "is the same page".
        """
        params = {"action": "query", "format": "json", "formatversion": "2",
                  "titles": title, "redirects": "1"}
        resp = _get(self.session, self.api_url(lang), params=params, limiter=self.limiter)
        try:
            payload = resp.json()
        except ValueError as e:
            raise FetchError(f"non-JSON response from {resp.url}: {e}") from e
        for r in ((payload.get("query") or {}).get("redirects") or []):
            if str(r.get("from", "")).lower() == title.lower() and r.get("to"):
                return str(r["to"])
        return None

    def search(self, query: str, lang: str | None = None, limit: int = 1) -> list[str]:
        """Article titles for ``query``, best first (``action=query&list=search``).

        Search is a *suggestion*, never an answer: the caller decides whether a
        hit is close enough to the cited title to be the same work.
        """
        params = {"action": "query", "format": "json", "formatversion": "2",
                  "list": "search", "srsearch": query, "srlimit": str(max(1, limit)),
                  "srnamespace": "0"}
        resp = _get(self.session, self.api_url(lang), params=params, limiter=self.limiter)
        try:
            payload = resp.json()
        except ValueError as e:
            raise FetchError(f"non-JSON response from {resp.url}: {e}") from e
        hits = ((payload.get("query") or {}).get("search") or [])
        return [str(h["title"]) for h in hits if h.get("title")]

# --------------------------------------------------------------------------- #
# Generic URL + DOI                                                           #
# --------------------------------------------------------------------------- #


def _response_bytes(resp: Any) -> bytes:
    """The raw body, whatever kind of response object this is."""
    raw = getattr(resp, "content", None)
    if isinstance(raw, (bytes, bytearray)):
        return bytes(raw)
    return (resp.text or "").encode("utf-8", "replace")


def _is_pdf(resp: Any, url: str, ctype: str) -> bool:
    """PDF iff the server says so, or the URL ends ``.pdf``, or the magic is there.

    The magic check is the tie-breaker in both directions: a ``.pdf`` URL that
    actually served an HTML block page is not treated as a PDF, and an
    ``application/octet-stream`` body that really is one still gets extracted.
    """
    if ctype in PDF_CONTENT_TYPES:
        return True
    path_is_pdf = url.split("?", 1)[0].split("#", 1)[0].lower().endswith(".pdf")
    if path_is_pdf or ctype in {"", "application/octet-stream", "binary/octet-stream"}:
        return looks_like_pdf(_response_bytes(resp))
    return False


ACCEPT_HEADER = "text/html,application/xhtml+xml,application/pdf;q=0.9,text/plain;q=0.9,*/*;q=0.5"


def _body_to_text(resp: Any, url: str = "") -> tuple[str, str, dict[str, Any]]:
    """``(text, content_type, extra)`` for one response body."""
    ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
    if _is_pdf(resp, url, ctype):
        data = _response_bytes(resp)
        extra: dict[str, Any] = {"pdf_pages": pdf_page_count(data)}
        try:
            text = pdf_to_text(data)
        except PdfExtractionError as e:
            return "", ctype or "application/pdf", {**extra, "pdf_error": str(e)}
        if not text:
            extra["pdf_error"] = "no text layer (scanned image?)"
        return text, ctype or "application/pdf", extra
    if ctype in {"text/html", "application/xhtml+xml"} or (not ctype and resp.text.lstrip().startswith("<")):
        return html_to_text(resp.text), ctype or "text/html", {}
    if ctype.startswith("text/") or ctype in {"application/json", "application/xml"}:
        return plain_to_text(resp.text), ctype, {}
    return "", ctype or "application/octet-stream", {}


# --------------------------------------------------------------------------- #
# Wayback fallback                                                            #
# --------------------------------------------------------------------------- #


_TIMESTAMPED = re.compile(r"^(https?://web\.archive\.org/web/)(\d{4,14})(id_|if_|im_)?/(.*)$")


def wayback_raw_url(capture_url: str) -> str:
    """The ``id_`` (identity) form of a capture URL — original bytes, no banner.

    The rewritten capture that ``archive.org`` serves by default injects a
    toolbar and rewrites every link, which would both pollute the extracted
    text and make the sha256 depend on the archive's own chrome. ``id_`` returns
    exactly what was captured.
    """
    m = _TIMESTAMPED.match(capture_url)
    if not m:
        return capture_url
    return f"{m.group(1)}{m.group(2)}id_/{m.group(4)}"


def wayback_lookup(url: str, session: requests.Session, *,
                   limiter: RateLimiter | None = None) -> Optional[dict[str, Any]]:
    """The closest available capture for ``url``, or None if there is none.

    Never raises: the fallback must not turn one failure into two. A malformed
    or unavailable availability API simply means "no capture".
    """
    try:
        resp = _get(session, WAYBACK_AVAILABILITY_API, params={"url": url},
                    limiter=limiter or _DEFAULT_LIMITER)
        if resp.status_code >= 400:
            return None
        closest = ((resp.json() or {}).get("archived_snapshots") or {}).get("closest") or {}
    except Exception:  # noqa: BLE001 - "no capture" is the only useful answer here
        return None
    if not closest.get("available") or not closest.get("url"):
        return None
    return {"url": str(closest["url"]).replace("http://web.archive.org", "https://web.archive.org"),
            "timestamp": closest.get("timestamp"), "status": closest.get("status")}


def _fetch_from_wayback(url: str, session: requests.Session, limiter: RateLimiter,
                        *, reason: str, also: Optional[str] = None,
                        note: Optional[list[str]] = None) -> Optional[FetchResult]:
    """Fetch ``url`` from the closest Wayback capture. None ⇒ no usable capture.

    ``also`` is the URL the request actually landed on after redirects. It
    matters for DOIs: ``doi.org/10.…`` is rarely captured, while the publisher
    landing page it redirects to usually is, and that page is the one that
    refused us. The citation still records the requested ``url``.

    ``note`` collects a one-line explanation of *why* a capture was rejected,
    so the caller can say so instead of reporting a bare "no capture".
    """
    def _note(msg: str) -> None:
        if note is not None:
            note.append(msg)

    capture = wayback_lookup(url, session, limiter=limiter)
    if capture is None and also and also != url:
        capture = wayback_lookup(also, session, limiter=limiter)
    if capture is None:
        _note("no Wayback capture exists for this URL")
        return None
    raw = wayback_raw_url(capture["url"])
    try:
        resp = _get(session, raw, limiter=limiter, headers={"Accept": ACCEPT_HEADER})
    except (TransientFetchError, requests.ConnectionError, requests.Timeout) as e:
        _note(f"the capture {capture['url']} could not be fetched ({type(e).__name__})")
        return None
    if resp.status_code >= 400:
        _note(f"the capture {capture['url']} returned HTTP {resp.status_code}")
        return None
    text, ctype, extra = _body_to_text(resp, raw)
    if not text:
        _note(f"the capture {capture['url']} has no extractable text ({ctype})")
        return None
    if len(text) < MIN_ARCHIVE_TEXT_CHARS:
        # Guard against the fake pin. Publisher landing pages captured behind a
        # JS shell archive as literally "Loading..." — 11 characters that would
        # satisfy every structural check while containing no source at all.
        # A too-short capture is refused; an honestly unpinned citation is a far
        # better artefact than a snapshot that manufactures verifiability.
        _note(f"the capture {capture['url']} extracted to only {len(text)} chars "
              f"({text.strip()[:60]!r}) — refused as a shell page, not the source")
        return None
    return FetchResult(
        url=url, resolved_url=capture["url"], text=text, content_type=ctype,
        fetch_status=resp.status_code, source_kind="url",
        extra={**extra, "fetched_via": "wayback", "archive_url": capture["url"],
               "archive_timestamp": capture.get("timestamp"),
               "live_fetch_failure": reason},
    )


def fetch_url(url: str, session: requests.Session | None = None,
              limiter: RateLimiter | None = None, *,
              allow_archive: bool = True) -> FetchResult:
    """GET a URL and render it to text. Non-text bodies return ``text=""``.

    HTML, ``text/*``, JSON/XML and PDF are all extracted. If the live host
    refuses us (403/429/5xx, or the connection fails) and ``allow_archive``,
    the closest Wayback capture is used instead and the result carries
    ``extra['fetched_via'] == 'wayback'`` plus the ``archive_url`` to record on
    the citation. With no capture available the original failure stands, so a
    blocked source is still reported as blocked rather than quietly dropped —
    and the result's ``extra['archive_note']`` says why the archive did not
    rescue it.
    """
    session = session or make_session()
    limiter = limiter or _DEFAULT_LIMITER
    note: list[str] = []
    try:
        resp = _get(session, url, limiter=limiter, headers={"Accept": ACCEPT_HEADER})
    except (TransientFetchError, requests.ConnectionError, requests.Timeout) as e:
        if allow_archive:
            archived = _fetch_from_wayback(url, session, limiter, note=note,
                                           reason=f"{type(e).__name__}: {e}")
            if archived is not None:
                return archived
        raise
    if resp.status_code >= 400:
        if allow_archive and resp.status_code in ARCHIVE_FALLBACK_STATUSES:
            archived = _fetch_from_wayback(url, session, limiter, note=note,
                                           reason=f"HTTP {resp.status_code}",
                                           also=getattr(resp, "url", None))
            if archived is not None:
                return archived
        return FetchResult(url=url, resolved_url=resp.url, text="", content_type=None,
                           fetch_status=resp.status_code, missing=True,
                           extra={"archive_note": note[0]} if note else {})
    text, ctype, extra = _body_to_text(resp, url)
    return FetchResult(url=url, resolved_url=resp.url, text=text, content_type=ctype,
                       fetch_status=resp.status_code, source_kind="url",
                       extra={**extra, "fetched_via": "live"})


def fetch_doi(doi: str, session: requests.Session | None = None,
              limiter: RateLimiter | None = None, *,
              allow_archive: bool = True) -> FetchResult:
    """Resolve a DOI through doi.org and snapshot the landing page.

    Publisher landing pages are among the most reliably bot-blocked on the web
    (session 3.w hit HTTP 403 on a QJE DOI), so the Wayback fallback matters
    here as much as it does for ``--url``.
    """
    doi = doi.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):]
    r = fetch_url(f"https://doi.org/{doi}", session=session, limiter=limiter,
                  allow_archive=allow_archive)
    r.doi = doi
    r.source_kind = "doi"
    return r
