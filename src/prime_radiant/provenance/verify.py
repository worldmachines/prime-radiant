"""Offline span verification — the check WS-N's Tier-0 layer calls.

``verify_span(citation)`` answers one question with no network: does the
citation's ``quoted_span`` occur verbatim in the snapshot named by its
``snapshot_sha256``? "Verbatim" means byte-identical after whitespace
collapsing; a second, *loose* pass folds curly quotes, dashes and Unicode
compatibility forms so a span copied from a rendered page still matches the
page's own punctuation. :func:`find_span` exposes which pass matched.

When neither pass matches, :attr:`SpanMatch.detail` says *how* it failed. The
snapshot is one block element per line (``docs/PROVENANCE.md`` §2), so a span
picked from what looks in a browser like one flowing sentence can straddle two
blocks and lose whatever the extractor dropped between them. That failure is
indistinguishable, at the gate, from a quote that is simply not in the source —
and §5 reads the second as fabrication. So a failed match tests the span's first
:data:`PREFIX_CHARS` characters as well: if the *prefix* is in the snapshot and
the whole span is not, the span diverges from the source part-way through, which
for this extractor almost always means a block boundary. The author is told to
pick a span that lies on one line rather than being told their quote is not in
the source. (Smoke report 3.w, A1: two of four authors hit this and both worked
around it by pre-testing candidate substrings in Python.)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional

from prime_radiant.provenance.store import SnapshotStore
from prime_radiant.provenance.text import normalize_loose, normalize_ws


#: How much of a failed span is tested on its own to tell a line-break straddle
#: from a quote that is not in the source at all. ~40 characters is long enough
#: to be unique in a page and short enough to sit inside one block element.
PREFIX_CHARS = 40

LINE_BREAK_DETAIL = (
    "span crosses a snapshot line break — pick a span on one line, or split the quote"
)
NOT_FOUND_DETAIL = "not found verbatim in its snapshot"


@dataclass(frozen=True)
class SpanMatch:
    found: bool
    mode: Optional[str]   # "strict" | "loose" | None
    offset: int = -1      # into the normalised text of the matching pass
    #: When not found: which of the two failures this is, in the author's words.
    detail: str = ""
    #: When not found: where the leading ``PREFIX_CHARS`` matched, or -1.
    prefix_offset: int = -1

    def __bool__(self) -> bool:  # pragma: no cover - trivial
        return self.found

    @property
    def crosses_line_break(self) -> bool:
        """True when the span starts in the snapshot but does not finish there."""
        return not self.found and self.prefix_offset >= 0


def leading_prefix(span: str, chars: int = PREFIX_CHARS) -> str:
    """The first ``chars`` characters of ``span``, cut back to a word boundary.

    Cutting mid-word would test a fragment that no line break could explain, so
    the last partial word is dropped unless that would leave nothing.
    """
    s = (span or "").strip()
    if len(s) <= chars:
        return s
    head = s[:chars]
    cut = head.rfind(" ")
    return head[:cut] if cut > 0 else head


def find_span(text: str, span: str, *, loose: bool = True) -> SpanMatch:
    """Locate ``span`` in ``text``. Strict pass first, loose pass if allowed.

    A miss carries ``detail`` (and ``prefix_offset``) saying whether the span's
    opening words are in the snapshot — see the module docstring.
    """
    if not span or not span.strip():
        return SpanMatch(False, None, detail=NOT_FOUND_DETAIL)
    hay = normalize_ws(text)
    needle = normalize_ws(span)
    i = hay.find(needle)
    if i >= 0:
        return SpanMatch(True, "strict", i)
    hay_l = needle_l = None
    if loose:
        hay_l = normalize_loose(text)
        needle_l = normalize_loose(span)
        i = hay_l.find(needle_l)
        if i >= 0:
            return SpanMatch(True, "loose", i)

    prefix = normalize_ws(leading_prefix(needle))
    if prefix and prefix != needle:
        at = hay.find(prefix)
        if at < 0 and hay_l is not None:
            at = hay_l.find(normalize_loose(leading_prefix(needle_l)))
        if at >= 0:
            return SpanMatch(False, None, detail=LINE_BREAK_DETAIL, prefix_offset=at)
    return SpanMatch(False, None, detail=NOT_FOUND_DETAIL)


def _field(citation: Any, name: str) -> Any:
    if isinstance(citation, Mapping):
        return citation.get(name)
    return getattr(citation, name, None)


def verify_span(citation: Any, store: SnapshotStore | None = None, *, loose: bool = True) -> bool:
    """True iff ``citation.quoted_span`` is found in its local snapshot.

    Accepts a ``SourceCitation`` or a plain dict. A citation with no
    ``quoted_span`` has nothing to verify and returns True; one whose
    ``snapshot_sha256`` is missing from the store returns False (unverifiable
    is not verified).
    """
    span = _field(citation, "quoted_span")
    if span is None:
        return True
    sha = _field(citation, "snapshot_sha256")
    if not sha:
        return False
    store = store or SnapshotStore()
    if not store.has(sha):
        return False
    return find_span(store.get_text(sha), span, loose=loose).found
