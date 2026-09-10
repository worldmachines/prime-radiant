"""Citation → fetch-target resolution, and ``snapshot_citation``.

This is where the *mechanical only* rule of the backfill lives. A citation is
pinnable to Wikipedia when either

1. ``wiki_path`` is set — the path names the article outright; or
2. ``author`` is exactly ``Wikipedia`` / ``Wikipedia contributors`` and ``work``
   is a single article title.

A ``work`` is *not* treated as a title when it lists several articles
(``A / B / C``), carries an em-dash section note (``Suez Canal — Traffic
Statistics``), or says ``(aggregate …)``. Trailing session annotations
(``(direct article WebFetch retrieval, session-verified 2026-08-27)``) and the
``(Wikipedia)`` / ``(German Wikipedia)`` suffixes are stripped — those are
annotations about *our* fetch, never part of a title — and the derivation is
reported so a reviewer can see it. Whatever survives must still resolve to a
real, non-disambiguation article; nothing is guessed.

:func:`url_doi_target` applies the same rule one step further out (decision D2
pass (i)): a citation is pinnable when the card already writes a resolvable URL
or DOI for the work — in a ``url``/``doi`` field, or in the ``work``/``notes``
prose. Two identifiers on one citation, or a ``notes`` transcript of a *failed*
pin attempt, are refused rather than picked between.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Mapping, Optional
from urllib.parse import unquote, urlparse

from prime_radiant.provenance.fetch import FetchResult, WikipediaFetcher, fetch_doi, fetch_url
from prime_radiant.provenance.store import SnapshotMeta, SnapshotStore

WIKIPEDIA_AUTHORS = frozenset({"wikipedia", "wikipedia contributors"})

# Parenthetical suffixes that annotate our verification, not the article.
_ANNOTATION_TOKENS = (
    "session-verified", "webfetch", "websearch", "dispatch-brief", "fact-check",
    "supervisor", "direct article", "direct fetch", "re-verified",
)
_TRAILING_PAREN = re.compile(r"\s*\(([^()]*)\)\s*$")
_LANG_SUFFIX = {
    "wikipedia": "en",
    "english wikipedia": "en",
    "german wikipedia": "de",
    "french wikipedia": "fr",
    "spanish wikipedia": "es",
    "portuguese wikipedia": "pt",
    "italian wikipedia": "it",
    "dutch wikipedia": "nl",
    "japanese wikipedia": "ja",
    "chinese wikipedia": "zh",
    "russian wikipedia": "ru",
}


@dataclass(frozen=True)
class WikiTarget:
    lang: str
    title: str
    derived_from: str            # "wiki_path" | "work" | "work-stripped"
    original: str


@dataclass
class PinResult:
    status: str                  # pinned | cached | skipped | missing | disambiguation | unsupported | error
    reason: str = ""
    fields: dict[str, Any] = field(default_factory=dict)
    target: Optional[WikiTarget] = None
    meta: Optional[SnapshotMeta] = None
    #: The raw fetch, when one happened. Carries the HTTP status and the
    #: ``archive_note`` a failure report needs — ``reason`` is prose, this is data.
    fetch: Optional[FetchResult] = None

    @property
    def ok(self) -> bool:
        return self.status in {"pinned", "cached"}

    @property
    def http_status(self) -> Any:
        return self.fetch.fetch_status if self.fetch is not None else None


def _get(cit: Any, name: str) -> Any:
    if isinstance(cit, Mapping):
        return cit.get(name)
    return getattr(cit, name, None)


# --------------------------------------------------------------------------- #
# Title derivation                                                            #
# --------------------------------------------------------------------------- #


def title_from_wiki_path(wiki_path: str) -> Optional[tuple[str, str]]:
    """``(lang, title)`` from any of the corpus's wiki_path shapes.

    Accepts ``https://en.wikipedia.org/wiki/X``, ``en.wikipedia.org/wiki/X``,
    ``/wiki/X``, ``wiki/X`` and a bare ``X``. Underscores become spaces,
    percent-escapes are decoded, fragments are dropped.
    """
    s = (wiki_path or "").strip()
    if not s:
        return None
    lang = "en"
    if "://" in s:
        u = urlparse(s)
        host, path = u.netloc, u.path
    elif re.match(r"^[a-z]{2,3}\.wikipedia\.org/", s):
        host, path = s.split("/", 1)
        path = "/" + path
    else:
        host, path = "", s
    if host:
        m = re.match(r"^([a-z]{2,3})\.(?:m\.)?wikipedia\.org$", host)
        if not m:
            return None
        lang = m.group(1)
    path = path.split("#", 1)[0]
    for prefix in ("/wiki/", "wiki/"):
        if path.startswith(prefix):
            path = path[len(prefix):]
            break
    path = path.lstrip("/")
    title = unquote(path).replace("_", " ").strip()
    return (lang, title) if title else None


def title_from_work(work: str) -> Optional[tuple[str, str, str]]:
    """``(lang, title, derived_from)`` or None when ``work`` is not one article.

    Refuses multi-article aggregates and section notes; strips only the known
    fetch-annotation parentheticals and ``(<Language> Wikipedia)`` suffixes.
    """
    w = (work or "").strip()
    if not w:
        return None
    if " / " in w or " — " in w or " – " in w or "(aggregate" in w.lower():
        return None
    lang = "en"
    derived = "work"
    # Peel trailing parentheticals that are annotations, not title parts.
    while True:
        m = _TRAILING_PAREN.search(w)
        if not m:
            break
        inner = m.group(1).strip()
        low = inner.lower()
        if low in _LANG_SUFFIX:
            lang = _LANG_SUFFIX[low]
            w = w[: m.start()].rstrip()
            derived = "work-stripped"
            continue
        if any(tok in low for tok in _ANNOTATION_TOKENS):
            w = w[: m.start()].rstrip()
            derived = "work-stripped"
            continue
        break   # a real disambiguator like "(China)" — keep it
    if not w or "(" in w and any(tok in w.lower() for tok in _ANNOTATION_TOKENS):
        return None
    return lang, w, derived


def wikipedia_target(citation: Any) -> Optional[WikiTarget]:
    """The Wikipedia article a citation names, or None if it names none."""
    wp = _get(citation, "wiki_path")
    if wp:
        r = title_from_wiki_path(str(wp))
        if r:
            return WikiTarget(lang=r[0], title=r[1], derived_from="wiki_path", original=str(wp))
    author = str(_get(citation, "author") or "").strip().lower()
    if author in WIKIPEDIA_AUTHORS:
        work = str(_get(citation, "work") or "")
        r = title_from_work(work)
        if r:
            return WikiTarget(lang=r[0], title=r[1], derived_from=r[2], original=work)
    return None


def wikipedia_lang_from_url(url: Optional[str]) -> str:
    if url:
        m = re.match(r"^https?://([a-z]{2,3})\.(?:m\.)?wikipedia\.org/", url)
        if m:
            return m.group(1)
    return "en"


# --------------------------------------------------------------------------- #
# URL / DOI identity (decision D2 pass (i))                                   #
# --------------------------------------------------------------------------- #
#
# Same *mechanical only* rule as the Wikipedia path, one step further out: a
# citation is pinnable when the card itself already writes down a resolvable
# identifier for the work being cited. Nothing is looked up, searched for or
# inferred from the title — if the identifier is not on the page, the citation
# is skipped and listed.
#
# Three ways to fail the test, all of them deliberate:
#
# * **More than one distinct identifier** in the scanned text. ``https://gitcoin.co;
#   https://optimism.io/rpgf`` names two works in one citation; picking either
#   would be a guess about which one the claim rests on.
# * **A failed-attempt transcript.** Several cards record, in ``notes``, the exact
#   ``snapshot_sources.py`` command that did *not* pin a source and why (HTTP 403,
#   pin fields left unset). Those URLs are evidence *about a fetch*, not the
#   citation's identity — and in the Zucman case the DOI in the note belongs to a
#   companion paper, not to the book being cited. Pinning either would attach a
#   snapshot to the wrong work.
# * **A Wikipedia citation**, which belongs to ``pin_wikipedia_citations.py``.

_URL_RE = re.compile(r"https?://[^\s<>\"'`\\|]+")
_DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s<>\"'`\\|]+")
_DOI_URL_RE = re.compile(r"^https?://(?:dx\.)?doi\.org/(10\..+)$", re.I)
_TRAILING_JUNK = ".,;:!?\"'`»”’>*"
_CLOSERS = {")": "(", "]": "[", "}": "{"}

#: Text that marks a URL as the record of a *failed* pin attempt rather than the
#: citation's identity. Matched case-insensitively against the whole field.
FAILED_ATTEMPT_MARKERS: tuple[str, ...] = (
    "snapshot_sources.py",
    "left unset",
    "left as unset",
    "not a resolvable",
    "bot-block",
    "bot block",
    "fetch returned http",
    "returned http 4",
    "returned http 5",
)

#: Hosts whose citations are the Wikipedia path's business, not this one.
_WIKIPEDIA_HOST_RE = re.compile(r"^https?://[a-z]{2,3}\.(?:m\.)?wikipedia\.org/", re.I)


@dataclass(frozen=True)
class UrlDoiTarget:
    """A resolvable identifier the card itself already wrote down."""

    kind: str                    # "url" | "doi"
    value: str                   # the URL, or the bare DOI
    source_field: str            # "url" | "doi" | "wiki_path" | "work" | "notes"
    original: str                # the text it was read out of

    @property
    def key(self) -> tuple[str, str]:
        """Cache/dedupe key — DOIs are case-insensitive, URLs are not."""
        return (self.kind, self.value.lower() if self.kind == "doi" else self.value)


@dataclass(frozen=True)
class UrlDoiScan:
    """The outcome of looking for an identifier on one citation."""

    target: Optional[UrlDoiTarget] = None
    reason: str = ""                       # why there is no target
    candidates: tuple[str, ...] = ()       # everything seen, for the report

    @property
    def ok(self) -> bool:
        return self.target is not None


def trim_identifier(raw: str) -> str:
    """Strip prose punctuation that a URL/DOI picked up from its sentence.

    Trailing sentence punctuation, quotes and Markdown back-ticks always go; a
    closing bracket goes only when it is unbalanced, so a DOI that genuinely
    ends ``…(2001)`` survives.
    """
    s = (raw or "").strip()
    while s:
        ch = s[-1]
        if ch in _TRAILING_JUNK:
            s = s[:-1]
            continue
        opener = _CLOSERS.get(ch)
        if opener is not None and s.count(ch) > s.count(opener):
            s = s[:-1]
            continue
        break
    return s


def normalise_doi(raw: str) -> Optional[str]:
    """A bare DOI from any of the written forms, or None if it is not one."""
    s = trim_identifier(raw)
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/",
                   "http://dx.doi.org/", "doi:"):
        if s.lower().startswith(prefix):
            s = s[len(prefix):]
            break
    return s if s.startswith("10.") and "/" in s else None


def identifiers_in_text(text: str) -> list[UrlDoiTarget]:
    """Every distinct URL/DOI written in one field, in the order they appear.

    URLs are matched first and blanked out before the DOI scan, so
    ``https://doi.org/10.1/x`` yields the DOI once rather than a URL *and* a DOI
    that would look like two competing identifiers.
    """
    found: list[UrlDoiTarget] = []
    seen: set[tuple[str, str]] = set()
    rest = list(text or "")

    def _add(t: UrlDoiTarget) -> None:
        if t.key not in seen:
            seen.add(t.key)
            found.append(t)

    for m in _URL_RE.finditer(text or ""):
        raw = trim_identifier(m.group(0))
        for i in range(m.start(), m.end()):
            rest[i] = " "
        if not raw:
            continue
        doi = _DOI_URL_RE.match(raw)
        if doi:
            bare = normalise_doi(raw)
            if bare:
                _add(UrlDoiTarget("doi", bare, "", raw))
            continue
        _add(UrlDoiTarget("url", raw, "", raw))
    for m in _DOI_RE.finditer("".join(rest)):
        bare = normalise_doi(m.group(0))
        if bare:
            _add(UrlDoiTarget("doi", bare, "", m.group(0)))
    return found


def url_doi_target(citation: Any) -> UrlDoiScan:
    """The URL or DOI a citation already carries, or why it carries none.

    Order: the ``doi`` and ``url`` fields (authored identity, believed as
    written) → a ``wiki_path`` that is a full non-Wikipedia URL → the single
    identifier written in ``work`` or ``notes``. Wikipedia citations, failed-pin
    transcripts and fields naming more than one work are refused, never guessed.
    """
    if wikipedia_target(citation) is not None:
        return UrlDoiScan(reason="Wikipedia citation (pin_wikipedia_citations.py owns it)")

    doi_field = _get(citation, "doi")
    if doi_field:
        bare = normalise_doi(str(doi_field))
        if bare:
            return UrlDoiScan(UrlDoiTarget("doi", bare, "doi", str(doi_field)))
    url_field = _get(citation, "url")
    if url_field:
        u = trim_identifier(str(url_field))
        if u.lower().startswith(("http://", "https://")):
            bare = normalise_doi(u)
            if bare:
                return UrlDoiScan(UrlDoiTarget("doi", bare, "url", u))
            return UrlDoiScan(UrlDoiTarget("url", u, "url", u))

    wp = str(_get(citation, "wiki_path") or "").strip()
    if wp.lower().startswith(("http://", "https://")) and not _WIKIPEDIA_HOST_RE.match(wp):
        return UrlDoiScan(UrlDoiTarget("url", trim_identifier(wp), "wiki_path", wp))

    seen: list[UrlDoiTarget] = []
    for field_name in ("work", "notes"):
        raw = _get(citation, field_name)
        if not isinstance(raw, str) or not raw.strip():
            continue
        hits = identifiers_in_text(raw)
        if not hits:
            continue
        low = raw.lower()
        marker = next((m for m in FAILED_ATTEMPT_MARKERS if m in low), None)
        if marker is not None:
            return UrlDoiScan(
                reason=f"`{field_name}` records a failed pin attempt ({marker!r}), "
                       f"not the citation's identity",
                candidates=tuple(t.value for t in hits),
            )
        seen.extend(UrlDoiTarget(t.kind, t.value, field_name, t.original) for t in hits)

    unique = {t.key: t for t in seen}
    if not unique:
        return UrlDoiScan(reason="no URL or DOI written on the citation")
    if len(unique) > 1:
        return UrlDoiScan(
            reason=f"{len(unique)} distinct identifiers on one citation — ambiguous, not guessed",
            candidates=tuple(t.value for t in unique.values()),
        )
    only = next(iter(unique.values()))
    return UrlDoiScan(only, candidates=(only.value,))


# --------------------------------------------------------------------------- #
# Snapshotting                                                                #
# --------------------------------------------------------------------------- #


def _fields_from(result: FetchResult, meta: SnapshotMeta) -> dict[str, Any]:
    f: dict[str, Any] = {"url": result.url, "retrieved": meta.retrieved,
                         "snapshot_sha256": meta.sha256}
    if result.oldid is not None:
        f["oldid"] = result.oldid
    if result.doi:
        f["doi"] = result.doi
    # Set only when the live URL refused us and the body came from a capture —
    # `archive_url` then says which bytes the snapshot_sha256 is actually of.
    archive_url = result.extra.get("archive_url")
    if archive_url:
        f["archive_url"] = archive_url
    return f


def snapshot_citation(
    citation: Any,
    store: SnapshotStore,
    *,
    wiki: WikipediaFetcher | None = None,
    session: Any = None,
    today: Optional[date] = None,
    wikipedia_only: bool = False,
    _cache: dict[tuple, PinResult] | None = None,
) -> PinResult:
    """Fetch (once) and store the source a citation names; return the pin fields.

    Resolution order: existing ``snapshot_sha256`` present in the store →
    ``oldid`` → Wikipedia title (``wiki_path`` / Wikipedia author + work) →
    ``doi`` → ``url``. ``wikipedia_only`` stops after the Wikipedia step (the
    backfill's mode). ``_cache`` dedupes identical targets within one run.
    """
    retrieved = (today or date.today()).isoformat()
    sha = _get(citation, "snapshot_sha256")
    if sha and store.has(sha):
        return PinResult("cached", "snapshot already present", meta=store.get_meta(sha))

    oldid = _get(citation, "oldid")
    target = wikipedia_target(citation)
    key: tuple
    if oldid:
        lang = wikipedia_lang_from_url(_get(citation, "url"))
        key = ("oldid", lang, int(oldid))
    elif target:
        key = ("title", target.lang, target.title)
    else:
        doi = _get(citation, "doi")
        url = _get(citation, "url")
        if wikipedia_only or not (doi or url):
            return PinResult("skipped", "no Wikipedia identifier", target=None)
        key = ("doi", doi) if doi else ("url", url)

    if _cache is not None and key in _cache:
        cached = _cache[key]
        return PinResult(cached.status if cached.status != "pinned" else "cached",
                         cached.reason, dict(cached.fields), cached.target or target,
                         cached.meta, cached.fetch)

    try:
        if key[0] == "oldid":
            existing = store.find(oldid=key[2], lang=key[1])
            if existing:
                result = PinResult("cached", "oldid already snapshotted",
                                   {"url": existing.url, "oldid": existing.oldid,
                                    "retrieved": existing.retrieved,
                                    "snapshot_sha256": existing.sha256}, target, existing)
            else:
                wiki = wiki or WikipediaFetcher(session=session)
                fr = wiki.fetch(oldid=key[2], lang=key[1])
                result = _finish(fr, store, retrieved, target)
        elif key[0] == "title":
            wiki = wiki or WikipediaFetcher(session=session)
            fr = wiki.fetch(title=target.title, lang=target.lang)
            result = _finish(fr, store, retrieved, target)
        elif key[0] == "doi":
            fr = fetch_doi(key[1], session=session)
            result = _finish(fr, store, retrieved, None)
        else:
            fr = fetch_url(key[1], session=session)
            result = _finish(fr, store, retrieved, None)
    except Exception as e:  # noqa: BLE001 - surfaced in the report, never raised mid-batch
        result = PinResult("error", f"{type(e).__name__}: {e}", target=target)

    if _cache is not None:
        _cache[key] = result
    return result


def snapshot_target(
    target: UrlDoiTarget,
    store: SnapshotStore,
    *,
    session: Any = None,
    limiter: Any = None,
    today: Optional[date] = None,
    allow_archive: bool = True,
    _cache: dict[tuple, PinResult] | None = None,
) -> PinResult:
    """Fetch and store one already-resolved URL/DOI target.

    The counterpart of :func:`snapshot_citation` for identifiers read out of a
    citation's *text* rather than its ``url``/``doi`` fields: the caller has
    already decided what the citation names (:func:`url_doi_target`), so this
    only fetches. ``_cache`` dedupes identical targets across a batch — eight
    citations naming one RFC repository cost one request, not eight.
    """
    retrieved = (today or date.today()).isoformat()
    key = target.key
    if _cache is not None and key in _cache:
        cached = _cache[key]
        return PinResult(cached.status if cached.status != "pinned" else "cached",
                         cached.reason, dict(cached.fields), cached.target,
                         cached.meta, cached.fetch)
    try:
        if target.kind == "doi":
            fr = fetch_doi(target.value, session=session, limiter=limiter,
                           allow_archive=allow_archive)
        else:
            fr = fetch_url(target.value, session=session, limiter=limiter,
                           allow_archive=allow_archive)
        result = _finish(fr, store, retrieved, None)
    except Exception as e:  # noqa: BLE001 - surfaced in the report, never raised mid-batch
        result = PinResult("error", f"{type(e).__name__}: {e}")
    if _cache is not None:
        _cache[key] = result
    return result


def _finish(fr: FetchResult, store: SnapshotStore, retrieved: str,
            target: Optional[WikiTarget]) -> PinResult:
    if fr.missing:
        # For a URL/DOI the status IS the finding ("this host refuses us" is a
        # different fact from "there is no such page"), and the archive note says
        # why the Wayback fallback did not rescue it. Both belong in the report.
        detail = f"no such page: {fr.title or fr.url}"
        if isinstance(fr.fetch_status, int):
            detail = f"HTTP {fr.fetch_status} for {fr.url}"
        note = fr.extra.get("archive_note")
        if note:
            detail = f"{detail}; archive fallback: {note}"
        return PinResult("missing", detail, target=target, fetch=fr)
    if fr.disambiguation:
        return PinResult("disambiguation", f"{fr.resolved_title!r} is a disambiguation page",
                         target=target, fetch=fr)
    if not fr.text:
        why = fr.extra.get("pdf_error")
        detail = f"{fr.content_type}: {why}" if why else str(fr.content_type)
        return PinResult("unsupported", f"no text extracted ({detail})", target=target, fetch=fr)
    meta = store.put(fr.text, fr.meta(retrieved))
    return PinResult("pinned", f"{fr.resolved_title or fr.resolved_url}",
                     _fields_from(fr, meta), target, meta, fetch=fr)
