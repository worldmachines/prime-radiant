"""WikipediaFetcher (stubbed session), rate limiter, and citation resolution."""

from __future__ import annotations

from datetime import date

import pytest

from prime_radiant.provenance.citations import (
    snapshot_citation,
    title_from_wiki_path,
    title_from_work,
    wikipedia_target,
)
from prime_radiant.provenance.fetch import RateLimiter, fetch_url

from .conftest import StubResponse


# --------------------------------------------------------------------------- #
# fetcher                                                                     #
# --------------------------------------------------------------------------- #


def test_fetch_by_title_records_current_revision(wiki, stub_session):
    r = wiki.fetch(title="Widget society")
    assert r.ok and r.oldid == 4242 and r.resolved_title == "Widget society"
    assert r.url == "https://en.wikipedia.org/wiki/Widget_society"
    assert r.resolved_url == "https://en.wikipedia.org/w/index.php?oldid=4242"
    assert r.text.startswith("Widget society\n")
    assert "George Fox" in r.text
    assert len(stub_session.calls) == 1                       # one request per page
    p = stub_session.calls[0]["params"]
    assert p["action"] == "parse" and p["page"] == "Widget society" and p["redirects"] == "1"


def test_fetch_by_oldid_is_pinned(wiki, stub_session):
    r = wiki.fetch(oldid=1003)
    assert r.ok and r.oldid == 1003 and r.resolved_title == "Napoleonic Code"
    assert stub_session.calls[0]["params"]["oldid"] == "1003"
    assert "page" not in stub_session.calls[0]["params"]


def test_fetch_redirect_is_reported(wiki):
    r = wiki.fetch(title="Quakers")
    assert r.ok and r.resolved_title == "Religious Society of Friends"
    assert r.redirected_from == "Quakers" and r.oldid == 1001


def test_fetch_missing_and_disambiguation(wiki):
    assert wiki.fetch(title="No Such Page Zzz").missing is True
    assert wiki.fetch(oldid=99).missing is True
    d = wiki.fetch(title="Mercury")
    assert d.disambiguation is True and not d.ok


def test_fetch_lang_selects_wiki(wiki, stub_session):
    wiki.fetch(title="Widget society", lang="de")
    assert stub_session.calls[0]["url"] == "https://de.wikipedia.org/w/api.php"


def test_fetch_requires_exactly_one_selector(wiki):
    with pytest.raises(ValueError):
        wiki.fetch()
    with pytest.raises(ValueError):
        wiki.fetch(title="x", oldid=1)


def test_rate_limiter_spaces_calls():
    slept, now = [], [100.0]
    rl = RateLimiter(min_interval=1.0, sleep=lambda s: (slept.append(s), now.__setitem__(0, now[0] + s)),
                     clock=lambda: now[0])
    rl.wait(); rl.wait()
    now[0] += 0.25
    rl.wait()
    assert [round(s, 2) for s in slept] == [1.0, 0.75]


def test_fetch_url_html_and_binary(no_wait_limiter):
    class S:
        headers = {}
        def get(self, url, **kw):
            if url.endswith(".pdf"):
                return StubResponse(status=200, text="%PDF-1.4", content_type="application/pdf", url=url)
            return StubResponse(status=200, text="<html><body><p>Hello <b>world</b></p></body></html>",
                                content_type="text/html; charset=utf-8", url=url + "?resolved")
    r = fetch_url("https://example.org/page", session=S(), limiter=no_wait_limiter)
    assert r.text == "Hello world\n" and r.content_type == "text/html"
    assert r.resolved_url.endswith("?resolved") and r.fetch_status == 200
    # A truncated PDF (magic bytes and nothing else) still yields no text, but
    # since B3 it says *why* instead of being silently "unsupported".
    # Real PDF extraction is covered in test_pdf_and_wayback.py.
    pdf = fetch_url("https://example.org/doc.pdf", session=S(), limiter=no_wait_limiter,
                    allow_archive=False)
    assert pdf.text == "" and pdf.content_type == "application/pdf" and not pdf.ok
    assert "pdf_error" in pdf.extra


# --------------------------------------------------------------------------- #
# title derivation (the "mechanical only" rules)                              #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("wp, expected", [
    ("https://en.wikipedia.org/wiki/Trans-Siberian_Railway", ("en", "Trans-Siberian Railway")),
    ("en.wikipedia.org/wiki/Lutheran_World_Federation", ("en", "Lutheran World Federation")),
    ("/wiki/Kota,_Rajasthan", ("en", "Kota, Rajasthan")),
    ("Hindu_Marriage_Act,_1955", ("en", "Hindu Marriage Act, 1955")),
    ("National_Health_Service_(England)", ("en", "National Health Service (England)")),
    ("https://de.wikipedia.org/wiki/Pflegeversicherung_(Deutschland)#Geschichte", ("de", "Pflegeversicherung (Deutschland)")),
    ("https://en.wikipedia.org/wiki/Caf%C3%A9", ("en", "Café")),
    ("", None),
    ("https://example.org/wiki/Not_Wikipedia", None),
])
def test_title_from_wiki_path(wp, expected):
    assert title_from_wiki_path(wp) == expected


@pytest.mark.parametrize("work, expected", [
    ("Pellagra", ("en", "Pellagra", "work")),
    ("Grand Canal (China)", ("en", "Grand Canal (China)", "work")),
    ("Chinampa (session-verified 2026-08-27)", ("en", "Chinampa", "work-stripped")),
    ("Rio Tinto (corporation) (direct article WebFetch retrieval, session-verified 2026-08-27)",
     ("en", "Rio Tinto (corporation)", "work-stripped")),
    ("Medisave (Wikipedia)", ("en", "Medisave", "work-stripped")),
    ("Pflegeversicherung (Deutschland) (German Wikipedia)", ("de", "Pflegeversicherung (Deutschland)", "work-stripped")),
    # refused: aggregates, section notes, empty
    ("Coffee in Brazil (aggregate topic, supervisor-verified facts)", None),
    ("Opium Wars / Bengal opium monopoly (aggregate topic)", None),
    ("Suez Canal — Traffic Statistics", None),
    ("Trans-Siberian Railway – electrification", None),
    ("", None),
])
def test_title_from_work(work, expected):
    assert title_from_work(work) == expected


def test_wikipedia_target_rules():
    # wiki_path wins even for a non-Wikipedia author
    t = wikipedia_target({"author": "Domesday Book (primary)", "work": "Domesday Book", "wiki_path": "Domesday_Book"})
    assert t.title == "Domesday Book" and t.derived_from == "wiki_path"
    # exact Wikipedia author + single title
    assert wikipedia_target({"author": "Wikipedia", "work": "Napoleonic Code"}).title == "Napoleonic Code"
    assert wikipedia_target({"author": "wikipedia contributors", "work": "Qanat"}).title == "Qanat"
    # composite authors are not Wikipedia
    assert wikipedia_target({"author": "Wikipedia / ACP", "work": "Panama Canal"}) is None
    assert wikipedia_target({"author": "Wikipedia Foundation", "work": "Wikipedia"}) is None
    # non-Wikipedia author without wiki_path never resolves
    assert wikipedia_target({"author": "Smil, Vaclav", "work": "Energy and Civilization"}) is None


# --------------------------------------------------------------------------- #
# snapshot_citation                                                           #
# --------------------------------------------------------------------------- #


def test_snapshot_citation_pins_and_caches(store, wiki, stub_session):
    cache: dict = {}
    today = date(2026, 9, 8)
    cit = {"author": "Wikipedia contributors", "work": "Widget society"}
    r = snapshot_citation(cit, store, wiki=wiki, today=today, _cache=cache)
    assert r.status == "pinned"
    assert r.fields == {"url": "https://en.wikipedia.org/wiki/Widget_society", "oldid": 4242,
                        "retrieved": "2026-09-08", "snapshot_sha256": r.meta.sha256}
    assert store.has(r.meta.sha256)
    # second citation of the same page: no new request, same fields
    r2 = snapshot_citation(dict(cit, confidence=0.5), store, wiki=wiki, today=today, _cache=cache)
    assert r2.status == "cached" and r2.fields == r.fields
    assert len(stub_session.calls) == 1
    # a citation that already carries the sha is left alone
    r3 = snapshot_citation(dict(cit, snapshot_sha256=r.meta.sha256), store, wiki=wiki, today=today)
    assert r3.status == "cached"


def test_snapshot_citation_by_oldid_reuses_store(store, wiki, stub_session):
    cit = {"author": "Wikipedia", "work": "Napoleonic Code", "oldid": 1003,
           "url": "https://en.wikipedia.org/wiki/Napoleonic_Code"}
    r = snapshot_citation(cit, store, wiki=wiki, today=date(2026, 9, 8))
    assert r.status == "pinned" and r.fields["oldid"] == 1003
    r2 = snapshot_citation(cit, store, wiki=wiki, today=date(2026, 9, 9))
    assert r2.status == "cached" and r2.fields["snapshot_sha256"] == r.fields["snapshot_sha256"]
    assert len(stub_session.calls) == 1


def test_snapshot_citation_skips_missing_disambiguation_and_non_wikipedia(store, wiki):
    today = date(2026, 9, 8)
    assert snapshot_citation({"author": "Wikipedia", "work": "No Such Page Zzz"}, store, wiki=wiki, today=today).status == "missing"
    assert snapshot_citation({"author": "Wikipedia", "work": "Mercury"}, store, wiki=wiki, today=today).status == "disambiguation"
    assert snapshot_citation({"author": "Wikipedia", "work": "A / B (aggregate topic)"}, store, wiki=wiki, today=today).status == "skipped"
    r = snapshot_citation({"author": "Smil", "work": "Energy", "url": "https://x.org"}, store, wiki=wiki,
                          today=today, wikipedia_only=True)
    assert r.status == "skipped"
    assert len(store) == 0
