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

    @property
    def ok(self) -> bool:
        return self.status in {"pinned", "cached"}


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
                         cached.reason, dict(cached.fields), cached.target or target, cached.meta)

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


def _finish(fr: FetchResult, store: SnapshotStore, retrieved: str,
            target: Optional[WikiTarget]) -> PinResult:
    if fr.missing:
        return PinResult("missing", f"no such page: {fr.title or fr.url}", target=target)
    if fr.disambiguation:
        return PinResult("disambiguation", f"{fr.resolved_title!r} is a disambiguation page", target=target)
    if not fr.text:
        why = fr.extra.get("pdf_error")
        detail = f"{fr.content_type}: {why}" if why else str(fr.content_type)
        return PinResult("unsupported", f"no text extracted ({detail})", target=target)
    meta = store.put(fr.text, fr.meta(retrieved))
    return PinResult("pinned", f"{fr.resolved_title or fr.resolved_url}", _fields_from(fr, meta), target, meta)
