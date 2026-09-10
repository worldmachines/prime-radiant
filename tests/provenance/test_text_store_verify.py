"""HTML → text extraction, the snapshot store round-trip, and verify_span."""

from __future__ import annotations

import json

import pytest

from prime_radiant import SourceCitation
from prime_radiant.provenance import html_to_text, normalize_ws, sha256_text
from prime_radiant.provenance.store import SnapshotStore
from prime_radiant.provenance.verify import find_span, verify_span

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
