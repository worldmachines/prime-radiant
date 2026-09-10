"""Fixtures for the provenance tests. No test here touches the network: the
MediaWiki API is replaced by :class:`StubSession`, whose ``get`` answers from a
small table of canned pages."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from prime_radiant.provenance.fetch import RateLimiter, WikipediaFetcher
from prime_radiant.provenance.store import SnapshotStore

FIXTURES = Path(__file__).resolve().parent / "fixtures"

# A page body shaped like MediaWiki ``action=parse`` HTML output.
ARTICLE_HTML = """
<div class="mw-parser-output">
<style data-mw-deduplicate="TemplateStyles:r1">.ib{display:none}</style>
<table class="infobox"><tbody><tr><th>Founded</th><td>1652</td></tr></tbody></table>
<p><b>Widgets</b> were first described in <i>1652</i> by George Fox.<sup class="reference"
id="cite_ref-1"><a href="#cite_note-1">[1]</a></sup> The society grew to about
60,000 members by 1680&#160;— a “remarkable” figure.</p>
<h2><span class="mw-headline">History</span><span class="mw-editsection">[edit]</span></h2>
<ul><li>First item</li><li>Second   item</li></ul>
<div class="reflist"><ol><li id="cite_note-1">Some reference text</li></ol></div>
<div class="navbox">Navigation junk</div>
<script>alert(1)</script>
</div>
"""

PAGES = {
    # title -> (resolved title, revid, html, redirect_from, properties)
    "Widget society": ("Widget society", 4242, ARTICLE_HTML, None, {}),
    "Religious Society of Friends": ("Religious Society of Friends", 1001, ARTICLE_HTML, None, {}),
    "American Friends Service Committee": ("American Friends Service Committee", 1002, ARTICLE_HTML, None, {}),
    "Napoleonic Code": ("Napoleonic Code", 1003, ARTICLE_HTML, None, {}),
    "Quakers": ("Religious Society of Friends", 1001, ARTICLE_HTML, "Quakers", {}),
    "History of Widgets": ("History of widgets", 5151, ARTICLE_HTML, "History of Widgets", {}),
    "Mercury": ("Mercury", 7777, "<p>Mercury may refer to:</p>", None, {"disambiguation": ""}),
}
REVISIONS = {4242: "Widget society", 1001: "Religious Society of Friends", 1003: "Napoleonic Code"}


class StubResponse:
    """A canned ``requests.Response``.

    ``content`` is the raw body: pass ``body=`` bytes for a binary response (a
    PDF), otherwise it is the UTF-8 encoding of ``text``, as requests does.
    """

    def __init__(self, payload=None, status=200, text="", content_type="application/json",
                 url="", body=None):
        self._payload = payload
        self.status_code = status
        self.text = text if payload is None else json.dumps(payload)
        self.headers = {"Content-Type": content_type}
        self.url = url
        self.content = body if body is not None else self.text.encode("utf-8")

    def json(self):
        if self._payload is None:
            raise ValueError("not json")
        return self._payload


class StubSession:
    """Answers MediaWiki ``action=parse`` requests from ``PAGES``; records calls."""

    def __init__(self):
        self.calls: list[dict] = []
        self.headers = {}

    def get(self, url, params=None, headers=None, timeout=None, allow_redirects=True):
        self.calls.append({"url": url, "params": dict(params or {})})
        params = params or {}
        if params.get("action") != "parse":
            return StubResponse(status=404, text="not found", content_type="text/plain", url=url)
        if "oldid" in params:
            revid = int(params["oldid"])
            title = REVISIONS.get(revid)
            if title is None:
                return StubResponse({"error": {"code": "nosuchrevid", "info": "no such revision"}}, url=url)
            resolved, _, html, _, props = PAGES[title]
            return StubResponse({"parse": {"title": resolved, "pageid": 1, "revid": revid,
                                           "text": html, "properties": props}}, url=url)
        title = params.get("page")
        if title not in PAGES:
            return StubResponse({"error": {"code": "missingtitle", "info": "The page you specified doesn't exist."}}, url=url)
        resolved, revid, html, redirect_from, props = PAGES[title]
        parse = {"title": resolved, "pageid": 1, "revid": revid, "text": html, "properties": props}
        if redirect_from:
            parse["redirects"] = [{"from": redirect_from, "to": resolved}]
        return StubResponse({"parse": parse}, url=url)


class RouteSession:
    """Answers from ``routes``: url prefix -> StubResponse, callable, or Exception.

    The generic counterpart of :class:`StubSession` (which speaks MediaWiki):
    used by every test that exercises ``fetch_url`` / ``fetch_doi``, the Wayback
    fallback, or the URL/DOI backfill.
    """

    def __init__(self, routes):
        self.routes = routes
        self.calls: list[str] = []
        self.headers: dict = {}

    def get(self, url, params=None, headers=None, timeout=None, allow_redirects=True):
        full = url
        if params:
            full = url + "?" + "&".join(f"{k}={v}" for k, v in params.items())
        self.calls.append(full)
        for prefix, answer in self.routes.items():
            if url.startswith(prefix):
                if isinstance(answer, Exception):
                    raise answer
                if callable(answer):
                    return answer(url, params)
                return answer
        return StubResponse(status=404, text="no route", content_type="text/plain", url=url)


@pytest.fixture
def stub_session():
    return StubSession()


@pytest.fixture
def no_wait_limiter():
    return RateLimiter(min_interval=0.0, sleep=lambda s: None)


@pytest.fixture
def wiki(stub_session, no_wait_limiter):
    return WikipediaFetcher(session=stub_session, limiter=no_wait_limiter)


@pytest.fixture
def store(tmp_path):
    return SnapshotStore(tmp_path / "snapshots")


@pytest.fixture
def cards_dir(tmp_path):
    """A scratch copy of the fixture cards (tests may rewrite them)."""
    dst = tmp_path / "cards"
    shutil.copytree(FIXTURES / "cards", dst)
    return dst
