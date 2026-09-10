"""Offline span verification — the check WS-N's Tier-0 layer calls.

``verify_span(citation)`` answers one question with no network: does the
citation's ``quoted_span`` occur verbatim in the snapshot named by its
``snapshot_sha256``? "Verbatim" means byte-identical after whitespace
collapsing; a second, *loose* pass folds curly quotes, dashes and Unicode
compatibility forms so a span copied from a rendered page still matches the
page's own punctuation. :func:`find_span` exposes which pass matched.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional

from prime_radiant.provenance.store import SnapshotStore
from prime_radiant.provenance.text import normalize_loose, normalize_ws


@dataclass(frozen=True)
class SpanMatch:
    found: bool
    mode: Optional[str]   # "strict" | "loose" | None
    offset: int = -1      # into the normalised text of the matching pass

    def __bool__(self) -> bool:  # pragma: no cover - trivial
        return self.found


def find_span(text: str, span: str, *, loose: bool = True) -> SpanMatch:
    """Locate ``span`` in ``text``. Strict pass first, loose pass if allowed."""
    if not span or not span.strip():
        return SpanMatch(False, None)
    hay = normalize_ws(text)
    needle = normalize_ws(span)
    i = hay.find(needle)
    if i >= 0:
        return SpanMatch(True, "strict", i)
    if loose:
        hay_l = normalize_loose(text)
        needle_l = normalize_loose(span)
        i = hay_l.find(needle_l)
        if i >= 0:
            return SpanMatch(True, "loose", i)
    return SpanMatch(False, None)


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
