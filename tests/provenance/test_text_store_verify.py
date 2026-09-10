"""HTML → text extraction, the snapshot store round-trip, and verify_span."""

from __future__ import annotations

import json

import pytest

from prime_radiant import SourceCitation
from prime_radiant.provenance import html_to_text, normalize_ws, sha256_text
from prime_radiant.provenance.store import SnapshotStore
from prime_radiant.provenance.verify import (
    LINE_BREAK_DETAIL,
    NOT_FOUND_DETAIL,
    PREFIX_CHARS,
    find_span,
    leading_prefix,
    verify_span,
)

from .conftest import ARTICLE_HTML


# --------------------------------------------------------------------------- #
# text                                                                        #
# --------------------------------------------------------------------------- #


def test_html_to_text_keeps_prose_drops_chrome():
    t = html_to_text(ARTICLE_HTML)
    assert "Widgets were first described in 1652 by George Fox." in t
    assert "[1]" not in t                      # reference superscript dropped
    assert "[edit]" not in t                   # edit-section link dropped
    assert "Some reference text" not in t      # reflist dropped
    assert "Navigation junk" not in t          # navbox dropped
    assert "alert(1)" not in t                 # script dropped
    assert ".ib{display:none}" not in t        # style dropped
    assert "Founded\n1652\n" in t              # infobox rows kept, one cell per line
    assert "Second item" in t                  # internal whitespace collapsed
    assert "60,000 members by 1680 — a “remarkable” figure." in t  # nbsp → space, quotes kept


def test_html_to_text_is_deterministic_and_line_normalised():
    a, b = html_to_text(ARTICLE_HTML), html_to_text(ARTICLE_HTML)
    assert a == b
    assert sha256_text(a) == sha256_text(b)
    assert all(line == line.strip() and "  " not in line for line in a.splitlines())
    assert a.endswith("\n")


def test_normalize_ws():
    assert normalize_ws("  a \n\t b   c ") == "a b c"


# --------------------------------------------------------------------------- #
# store                                                                       #
# --------------------------------------------------------------------------- #


def test_store_put_get_index_round_trip(store):
    text = html_to_text(ARTICLE_HTML)
    meta = store.put(text, {"url": "https://en.wikipedia.org/wiki/Widget_society",
                            "resolved_url": "https://en.wikipedia.org/w/index.php?oldid=4242",
                            "oldid": 4242, "retrieved": "2026-09-08", "fetch_status": 200,
                            "content_type": "text/html", "source_kind": "wikipedia", "lang": "en",
                            "title": "Widget society", "resolved_title": "Widget society"})
    sha = sha256_text(text)
    assert meta.sha256 == sha and meta.text_length == len(text)
    assert store.has(sha)
    assert store.get_text(sha) == text
    assert store.text_path(sha).name == f"{sha}.txt"
    side = json.loads(store.meta_path(sha).read_text())
    assert side["oldid"] == 4242 and side["sha256"] == sha and side["text_length"] == len(text)
    for key in ("url", "resolved_url", "retrieved", "fetch_status", "content_type", "text_length"):
        assert key in side

    # index.jsonl has exactly one line, and a fresh store reads it back
    lines = store.index_path.read_text().splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["sha256"] == sha
    fresh = SnapshotStore(store.root)
    assert fresh.get_meta(sha).oldid == 4242
    assert fresh.find(oldid=4242).sha256 == sha
    assert fresh.find(oldid=4242, lang="de") is None
    assert fresh.find(url="https://en.wikipedia.org/wiki/Widget_society").sha256 == sha
    assert fresh.find(title="Widget society").sha256 == sha
    assert len(fresh) == 1


def test_store_put_is_idempotent(store):
    store.put("hello\n", {"url": "u", "resolved_url": "u", "retrieved": "2026-09-08",
                          "fetch_status": 200, "content_type": "text/plain"})
    store.put("hello\n", {"url": "u", "resolved_url": "u", "retrieved": "2026-09-09",
                          "fetch_status": 200, "content_type": "text/plain"})
    assert len(store.index_path.read_text().splitlines()) == 1
    assert store.get_meta(sha256_text("hello\n")).retrieved == "2026-09-09"   # sidecar refreshed


def test_store_rebuild_index_and_integrity(store):
    m = store.put("body\n", {"url": "u", "resolved_url": "u", "retrieved": "2026-09-08",
                             "fetch_status": 200, "content_type": "text/plain"})
    store.index_path.unlink()
    fresh = SnapshotStore(store.root)
    assert len(fresh) == 0
    assert fresh.rebuild_index() == 1
    assert fresh.get_meta(m.sha256).url == "u"
    assert fresh.verify_integrity() == []
    fresh.text_path(m.sha256).write_text("tampered\n")
    assert fresh.verify_integrity() == [m.sha256]
    assert fresh.total_bytes() > 0


# --------------------------------------------------------------------------- #
# verify_span                                                                 #
# --------------------------------------------------------------------------- #


@pytest.fixture
def snap(store):
    text = html_to_text(ARTICLE_HTML)
    return store.put(text, {"url": "u", "resolved_url": "u", "retrieved": "2026-09-08",
                            "fetch_status": 200, "content_type": "text/html"})


def test_find_span_strict_and_loose(snap, store):
    text = store.get_text(snap.sha256)
    assert find_span(text, "first described in 1652 by George Fox").mode == "strict"
    assert find_span(text, "first   described in\n1652").mode == "strict"        # whitespace-insensitive
    assert find_span(text, 'a "remarkable" figure').mode == "loose"              # straight vs curly quotes
    assert find_span(text, "1680 - a").mode == "loose"                           # hyphen vs em dash
    assert find_span(text, 'a "remarkable" figure', loose=False).found is False
    assert not find_span(text, "described in 1653").found
    assert not find_span(text, "").found


# --------------------------------------------------------------------------- #
# A1: telling a line-break straddle from a quote that is not in the source     #
# --------------------------------------------------------------------------- #

# One paragraph, a heading, another paragraph — exactly what the extractor emits
# for a page whose two sentences a reader sees as one flowing passage. The span
# below reads as continuous in a browser and is three lines in the snapshot.
STRADDLE_HTML = (
    "<p>The Registrar General's annual report for 1842 recorded a crude mortality rate "
    "of 22.4 per thousand across the metropolitan districts.</p>"
    "<h2><span class=\"mw-headline\">Reception</span></h2>"
    "<p>Farr attributed the excess to the density of the courts and alleys.</p>"
)
STRADDLING_SPAN = (
    "The Registrar General's annual report for 1842 recorded a crude mortality rate of "
    "22.4 per thousand across the metropolitan districts. Farr attributed the excess to "
    "the density of the courts and alleys."
)


def test_a_straddling_span_is_reported_as_a_line_break_not_as_a_missing_quote():
    """The two failures are different findings: docs/PROVENANCE.md §5 reads
    'not found verbatim' as fabrication, which a block boundary is not."""
    m = find_span(html_to_text(STRADDLE_HTML), STRADDLING_SPAN)
    assert not m.found
    assert m.crosses_line_break and m.prefix_offset == 0
    assert m.detail == LINE_BREAK_DETAIL
    assert "pick a span on one line" in m.detail


def test_a_span_that_is_simply_absent_still_says_so():
    m = find_span(html_to_text(STRADDLE_HTML),
                  "Farr never wrote anything of the kind about metropolitan mortality.")
    assert not m.found and not m.crosses_line_break
    assert m.prefix_offset == -1 and m.detail == NOT_FOUND_DETAIL


def test_a_span_on_one_line_still_matches(snap, store):
    """The new branch runs only after both matching passes have failed."""
    m = find_span(html_to_text(STRADDLE_HTML), "recorded a crude mortality rate")
    assert m.found and m.mode == "strict" and m.detail == "" and not m.crosses_line_break


@pytest.mark.parametrize("span,want", [
    ("short", "short"),
    ("The Registrar General's annual report for 1842 recorded",
     "The Registrar General's annual report"),        # cut back to a word boundary
    ("Supercalifragilisticexpialidociousandthensomemoreletters", "Supercalifragilisticexpialido"),
])
def test_leading_prefix_never_cuts_mid_word_unless_there_is_no_boundary(span, want):
    assert leading_prefix(span, 29 if span.startswith("Super") else PREFIX_CHARS) == want


def test_a_loose_only_straddle_is_detected_too():
    """The prefix test runs on both normalisations, so curly quotes in the span
    do not turn a line-break straddle back into 'quote not found'."""
    html = ("<p>The society grew to about 60,000 members by 1680 - a remarkable figure "
            "for a movement of that age.</p><h2>Later</h2><p>It declined thereafter.</p>")
    span = ("The society grew to about 60,000 members by 1680 \u2014 a remarkable figure for a "
            "movement of that age. It declined thereafter.")
    m = find_span(html_to_text(html), span)
    assert not m.found and m.crosses_line_break and m.detail == LINE_BREAK_DETAIL


def test_verify_span_positive_negative(snap, store):
    ok = SourceCitation(author="Wikipedia contributors", work="Widget society",
                        quoted_span="60,000 members by 1680", snapshot_sha256=snap.sha256)
    assert verify_span(ok, store) is True
    bad = SourceCitation(author="Wikipedia contributors", work="Widget society",
                         quoted_span="600,000 members by 1680", snapshot_sha256=snap.sha256)
    assert verify_span(bad, store) is False
    # dict input works too; a missing snapshot is "not verified", not an error
    assert verify_span({"quoted_span": "1652", "snapshot_sha256": "b" * 64}, store) is False
    # nothing quoted → nothing to verify
    assert verify_span({"author": "A", "work": "B"}, store) is True
