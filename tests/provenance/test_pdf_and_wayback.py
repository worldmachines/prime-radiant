"""PDF extraction and the Wayback fallback (B3, from the session-3.w smoke report).

No test here touches the network. The HTTP layer is a stub session whose ``get``
answers from a small table; the PDF is generated in-process by
:func:`make_pdf`, so there is no binary fixture to keep in git and the bytes are
identical on every run.

What the smoke test found, and what these tests pin down:

* ``--url`` on a PDF was refused outright (``[unsupported] content-type:
  application/pdf``), so FATF/OECD/Max-Planck primary material could not be
  pinned at all — the opposite of what ``docs/PROVENANCE.md`` §7 asks authors
  to do.
* ``--url`` on ``fatf-gafi.org`` and ``oecd.org``, and ``--doi`` on a QJE
  article, returned HTTP 403. ``SourceCitation.archive_url`` existed for
  exactly this case and nothing ever wrote to it.
"""

from __future__ import annotations

import pytest
import requests

from prime_radiant.provenance.citations import snapshot_citation
from prime_radiant.provenance.fetch import (
    TransientFetchError,
    fetch_doi,
    fetch_url,
    wayback_lookup,
    wayback_raw_url,
)
from prime_radiant.provenance.text import (
    EXTRACTOR_VERSION,
    PdfExtractionError,
    looks_like_pdf,
    pdf_page_count,
    pdf_to_text,
)

from prime_radiant.provenance import fetch as fetch_mod

from .conftest import StubResponse


@pytest.fixture(autouse=True)
def no_retry_backoff(monkeypatch):
    """Skip tenacity's 1+2+4 s backoff — the retry *count* is what matters here.

    Without this the four 5xx / connection-error cases alone cost ~28 s.
    """
    monkeypatch.setattr(fetch_mod._get.retry, "sleep", lambda _s: None)


# --------------------------------------------------------------------------- #
# A tiny PDF, built by hand                                                   #
# --------------------------------------------------------------------------- #


def make_pdf(pages: list[list[str]]) -> bytes:
    """A minimal, valid, single-font PDF. ``pages`` is a list of lines per page.

    Hand-built rather than written with pypdf because pypdf's writer has no
    text-drawing API: laying down a content stream is the only way to give the
    file a text layer for ``extract_text`` to find. ~700 bytes for one page.
    """
    def esc(s: str) -> bytes:
        return s.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)").encode("latin-1")

    objects: list[bytes] = []
    n_pages = len(pages)
    page_obj_ids = [4 + 2 * i for i in range(n_pages)]        # page, then its content stream
    kids = b" ".join(b"%d 0 R" % i for i in page_obj_ids)

    objects.append(b"<</Type/Catalog/Pages 2 0 R>>")                                    # 1
    objects.append(b"<</Type/Pages/Kids[" + kids + b"]/Count %d>>" % n_pages)            # 2
    objects.append(b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>")                   # 3
    for i, lines in enumerate(pages):
        content = b"BT /F1 12 Tf 72 720 Td 14 TL\n"
        for line in lines:
            content += b"(" + esc(line) + b") Tj T*\n"
        content += b"ET\n"
        objects.append(
            b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]"
            b"/Resources<</Font<</F1 3 0 R>>>>/Contents %d 0 R>>" % (page_obj_ids[i] + 1)
        )
        objects.append(b"<</Length %d>>stream\n" % len(content) + content + b"endstream")

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for num, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj" % num + body + b"endobj\n"
    xref_at = len(out)
    out += b"xref\n0 %d\n" % (len(objects) + 1)
    out += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        out += b"%010d 00000 n \n" % off
    out += b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref_at)
    return bytes(out)


# Long enough to clear fetch.MIN_ARCHIVE_TEXT_CHARS, so the same bytes can stand
# in for a real report on both the live and the archive path.
PDF_LINES = ["Hello from a PDF.", "FATF typologies report, 2013.", "Page one, line three."] + [
    f"Hawala settles value without moving it, paragraph {i:02d}." for i in range(12)
]
PDF_BYTES = make_pdf([PDF_LINES])


# --------------------------------------------------------------------------- #
# text.pdf_to_text                                                            #
# --------------------------------------------------------------------------- #


def test_extractor_version_is_2_for_the_pdf_path():
    """v2 = v1's HTML/plain behaviour plus PDF, so v1 snapshots stay valid."""
    assert EXTRACTOR_VERSION == "2"


def test_pdf_to_text_extracts_every_line():
    text = pdf_to_text(PDF_BYTES)
    for line in PDF_LINES:
        assert line in text
    assert text.endswith("\n")
    assert "  " not in text                      # normalised like html_to_text


def test_pdf_to_text_is_deterministic():
    """The sha256 is the snapshot's address, so two extractions must agree."""
    assert pdf_to_text(PDF_BYTES) == pdf_to_text(make_pdf([PDF_LINES]))


def test_pdf_multi_page_keeps_document_order():
    data = make_pdf([["First page."], ["Second page."]])
    assert pdf_page_count(data) == 2
    text = pdf_to_text(data)
    assert text.index("First page.") < text.index("Second page.")


def test_pdf_to_text_rejects_non_pdf_bytes():
    assert not looks_like_pdf(b"<html><body>403 Forbidden</body></html>")
    with pytest.raises(PdfExtractionError):
        pdf_to_text(b"<html><body>403 Forbidden</body></html>")
    assert pdf_page_count(b"not a pdf") is None


# --------------------------------------------------------------------------- #
# fetch_url — the PDF path                                                    #
# --------------------------------------------------------------------------- #


class RouteSession:
    """Answers from ``routes``: url -> StubResponse, callable, or Exception."""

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


PDF_URL = "https://www.fatf-gafi.org/typologies.pdf"


def test_fetch_url_extracts_a_pdf_by_content_type(no_wait_limiter):
    s = RouteSession({"https://example.org/report": StubResponse(
        status=200, body=PDF_BYTES, content_type="application/pdf",
        url="https://example.org/report")})
    r = fetch_url("https://example.org/report", session=s, limiter=no_wait_limiter)
    assert r.ok and r.content_type == "application/pdf"
    assert "FATF typologies report, 2013." in r.text
    assert r.extra["pdf_pages"] == 1 and r.extra["fetched_via"] == "live"


def test_fetch_url_extracts_a_pdf_by_extension_when_the_type_is_generic(no_wait_limiter):
    s = RouteSession({PDF_URL: StubResponse(status=200, body=PDF_BYTES,
                                            content_type="application/octet-stream", url=PDF_URL)})
    r = fetch_url(PDF_URL, session=s, limiter=no_wait_limiter)
    assert r.ok and "Hello from a PDF." in r.text


def test_a_dot_pdf_url_serving_html_is_not_treated_as_a_pdf(no_wait_limiter):
    """The magic bytes are the tie-breaker, so a block page is still a block page."""
    s = RouteSession({PDF_URL: StubResponse(status=200, text="<p>Access denied</p>",
                                            content_type="text/html", url=PDF_URL)})
    r = fetch_url(PDF_URL, session=s, limiter=no_wait_limiter, allow_archive=False)
    assert r.content_type == "text/html" and r.text == "Access denied\n"


def test_a_pdf_with_no_text_layer_reports_why(no_wait_limiter):
    """A scan is unextractable, and must say so rather than look like a 404."""
    blank = make_pdf([[]])
    s = RouteSession({PDF_URL: StubResponse(status=200, body=blank,
                                            content_type="application/pdf", url=PDF_URL)})
    r = fetch_url(PDF_URL, session=s, limiter=no_wait_limiter)
    assert not r.ok and not r.missing
    assert "no text layer" in r.extra["pdf_error"]


def test_pdf_snapshot_hash_is_stable_across_fetches(store, no_wait_limiter):
    s = RouteSession({PDF_URL: StubResponse(status=200, body=PDF_BYTES,
                                            content_type="application/pdf", url=PDF_URL)})
    first = fetch_url(PDF_URL, session=s, limiter=no_wait_limiter)
    second = fetch_url(PDF_URL, session=s, limiter=no_wait_limiter)
    a = store.put(first.text, first.meta("2026-09-09"))
    b = store.put(second.text, second.meta("2026-09-10"))
    assert a.sha256 == b.sha256
    assert a.content_type == "application/pdf" and a.extra["pdf_pages"] == 1


# --------------------------------------------------------------------------- #
# fetch_url — the Wayback fallback                                            #
# --------------------------------------------------------------------------- #

BLOCKED = "https://www.oecd.org/en/topics/policy-issues/beps.html"
CAPTURE = "https://web.archive.org/web/20240117101112/https://www.oecd.org/en/topics/policy-issues/beps.html"
RAW = "https://web.archive.org/web/20240117101112id_/https://www.oecd.org/en/topics/policy-issues/beps.html"


def _available(url, params=None):
    return StubResponse({"url": params["url"], "archived_snapshots": {"closest": {
        "status": "200", "available": True, "timestamp": "20240117101112",
        "url": CAPTURE.replace("https://web.archive.org", "http://web.archive.org")}}},
        url="https://archive.org/wayback/available")


def _no_capture(url, params=None):
    return StubResponse({"url": params["url"], "archived_snapshots": {}},
                        url="https://archive.org/wayback/available")


# Substantial enough to clear fetch.MIN_ARCHIVE_TEXT_CHARS — the shell-page
# guard is exercised separately, below.
CAPTURE_TEXT = "Base erosion and profit shifting. " * 20
CAPTURE_BODY = StubResponse(status=200, text=f"<p>{CAPTURE_TEXT}</p>",
                            content_type="text/html", url=RAW)


def test_wayback_raw_url_uses_the_identity_modifier():
    """The default capture injects a toolbar; `id_` returns the original bytes."""
    assert wayback_raw_url(CAPTURE) == RAW
    assert wayback_raw_url(RAW) == RAW
    assert wayback_raw_url("https://example.org/x") == "https://example.org/x"


def test_403_falls_back_to_the_wayback_capture(no_wait_limiter):
    s = RouteSession({
        BLOCKED: StubResponse(status=403, text="Forbidden", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": CAPTURE_BODY,
    })
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.ok and r.text == CAPTURE_TEXT.strip() + "\n"
    assert r.url == BLOCKED                      # the citation still names the real source
    assert r.extra["fetched_via"] == "wayback"
    assert r.extra["archive_url"] == CAPTURE     # https, not the API's http
    assert r.extra["archive_timestamp"] == "20240117101112"
    assert r.extra["live_fetch_failure"] == "HTTP 403"
    assert any("id_/" in c for c in s.calls)     # fetched raw, not the rewritten capture


def test_a_5xx_that_survives_retries_falls_back_too(no_wait_limiter):
    s = RouteSession({
        BLOCKED: StubResponse(status=503, text="busy", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": CAPTURE_BODY,
    })
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.ok and r.extra["fetched_via"] == "wayback"
    assert r.extra["live_fetch_failure"].startswith("TransientFetchError")


def test_a_connection_error_falls_back_too(no_wait_limiter):
    s = RouteSession({
        BLOCKED: requests.ConnectionError("name resolution failed"),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": CAPTURE_BODY,
    })
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.ok and r.extra["fetched_via"] == "wayback"


def test_the_archive_can_serve_a_pdf_too(no_wait_limiter):
    s = RouteSession({
        PDF_URL: StubResponse(status=403, text="Forbidden", content_type="text/html", url=PDF_URL),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": StubResponse(status=200, body=PDF_BYTES,
                                                 content_type="application/pdf", url=RAW),
    })
    r = fetch_url(PDF_URL, session=s, limiter=no_wait_limiter)
    assert r.ok and r.content_type == "application/pdf"
    assert "FATF typologies report, 2013." in r.text
    assert r.extra["fetched_via"] == "wayback"


def test_no_capture_leaves_the_403_reported_as_before(no_wait_limiter):
    """The honest failure is the point: no capture must not become a fake pin."""
    s = RouteSession({
        BLOCKED: StubResponse(status=403, text="Forbidden", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _no_capture,
    })
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.missing and r.fetch_status == 403 and r.text == ""
    assert "archive_url" not in r.extra


def test_no_capture_after_a_connection_error_re_raises(no_wait_limiter):
    s = RouteSession({
        BLOCKED: requests.ConnectionError("name resolution failed"),
        "https://archive.org/wayback/available": _no_capture,
    })
    with pytest.raises(requests.ConnectionError):
        fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)


def test_no_capture_after_a_5xx_re_raises(no_wait_limiter):
    s = RouteSession({
        BLOCKED: StubResponse(status=503, text="busy", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _no_capture,
    })
    with pytest.raises(TransientFetchError):
        fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)


def test_a_shell_page_capture_is_refused_not_pinned(no_wait_limiter):
    """The fake-pin guard, measured live on doi:10.1093/qje/qjt012 (2026-09-09).

    The QJE landing page's capture extracts to the 11 characters "Loading...".
    Pinning that would satisfy every structural check while holding no source —
    manufactured verifiability, which docs/PROVENANCE.md §7 calls the worst
    outcome for a provenance system. It must fail instead.
    """
    s = RouteSession({
        BLOCKED: StubResponse(status=403, text="Forbidden", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": StubResponse(status=200, text="<div>Loading...</div>",
                                                 content_type="text/html", url=RAW),
    })
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.missing and r.fetch_status == 403
    assert "archive_url" not in r.extra
    assert "shell page" in r.extra["archive_note"] and "11 chars" in r.extra["archive_note"]


def test_a_substantial_capture_is_still_pinned(no_wait_limiter):
    """The guard is a floor on length, not a ban on archives."""
    body = "<p>" + ("Base erosion and profit shifting. " * 40) + "</p>"
    s = RouteSession({
        BLOCKED: StubResponse(status=403, text="Forbidden", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": StubResponse(status=200, text=body,
                                                 content_type="text/html", url=RAW),
    })
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.ok and r.extra["fetched_via"] == "wayback"


def test_the_resolved_url_is_also_looked_up(no_wait_limiter):
    """doi.org is rarely captured; the publisher page it redirects to usually is."""
    landing = "https://academic.oup.com/qje/article/128/3/1321/1851017"
    body = "<p>" + ("The missing wealth of nations. " * 40) + "</p>"
    seen: list[str] = []

    def availability(url, params=None):
        seen.append(params["url"])
        if params["url"] == landing:
            return _available(url, params)
        return _no_capture(url, params)

    s = RouteSession({
        "https://doi.org/10.1093/qje/qjt012": StubResponse(
            status=403, text="Forbidden", content_type="text/html", url=landing),
        "https://archive.org/wayback/available": availability,
        "https://web.archive.org/": StubResponse(status=200, text=body,
                                                 content_type="text/html", url=RAW),
    })
    r = fetch_doi("10.1093/qje/qjt012", session=s, limiter=no_wait_limiter)
    assert r.ok and r.extra["fetched_via"] == "wayback"
    assert seen == ["https://doi.org/10.1093/qje/qjt012", landing]
    assert r.url == "https://doi.org/10.1093/qje/qjt012"   # citation identity unchanged


def test_a_404_is_not_sent_to_the_archive(no_wait_limiter):
    """A page that never existed is a different fact from a page we are refused."""
    s = RouteSession({BLOCKED: StubResponse(status=404, text="gone",
                                            content_type="text/html", url=BLOCKED)})
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter)
    assert r.missing and r.fetch_status == 404
    assert not any("archive.org" in c for c in s.calls)


def test_no_archive_flag_disables_the_fallback(no_wait_limiter):
    s = RouteSession({BLOCKED: StubResponse(status=403, text="Forbidden",
                                            content_type="text/html", url=BLOCKED)})
    r = fetch_url(BLOCKED, session=s, limiter=no_wait_limiter, allow_archive=False)
    assert r.missing and not any("archive.org" in c for c in s.calls)


def test_a_broken_availability_api_is_just_no_capture(no_wait_limiter):
    s = RouteSession({
        BLOCKED: StubResponse(status=403, text="Forbidden", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": StubResponse(
            status=200, text="<html>not json</html>", content_type="text/html"),
    })
    assert wayback_lookup(BLOCKED, s, limiter=no_wait_limiter) is None
    assert fetch_url(BLOCKED, session=s, limiter=no_wait_limiter).missing


def test_fetch_doi_also_falls_back(no_wait_limiter):
    s = RouteSession({
        "https://doi.org/10.1093/qje/qjt012": StubResponse(
            status=403, text="Forbidden", content_type="text/html",
            url="https://academic.oup.com/qje/article/128/3/1321"),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": CAPTURE_BODY,
    })
    r = fetch_doi("10.1093/qje/qjt012", session=s, limiter=no_wait_limiter)
    assert r.ok and r.doi == "10.1093/qje/qjt012" and r.source_kind == "doi"
    assert r.extra["fetched_via"] == "wayback"


# --------------------------------------------------------------------------- #
# the pin path: archive_url reaches the citation fields                       #
# --------------------------------------------------------------------------- #


def test_snapshot_citation_records_archive_url(store, no_wait_limiter, monkeypatch):
    s = RouteSession({
        BLOCKED: StubResponse(status=403, text="Forbidden", content_type="text/html", url=BLOCKED),
        "https://archive.org/wayback/available": _available,
        "https://web.archive.org/": CAPTURE_BODY,
    })
    monkeypatch.setattr("prime_radiant.provenance.fetch._DEFAULT_LIMITER", no_wait_limiter)
    r = snapshot_citation({"author": "OECD", "work": "BEPS", "url": BLOCKED}, store, session=s)
    assert r.status == "pinned"
    assert r.fields["archive_url"] == CAPTURE
    assert r.fields["url"] == BLOCKED                       # the citation names the source
    assert store.has(r.fields["snapshot_sha256"])
    assert r.meta.extra["fetched_via"] == "wayback"


def test_snapshot_citation_pins_a_pdf(store, no_wait_limiter, monkeypatch):
    s = RouteSession({PDF_URL: StubResponse(status=200, body=PDF_BYTES,
                                            content_type="application/pdf", url=PDF_URL)})
    monkeypatch.setattr("prime_radiant.provenance.fetch._DEFAULT_LIMITER", no_wait_limiter)
    r = snapshot_citation({"author": "FATF", "work": "The Role of Hawala", "url": PDF_URL},
                          store, session=s)
    assert r.status == "pinned" and "archive_url" not in r.fields
    assert "FATF typologies report, 2013." in store.get_text(r.fields["snapshot_sha256"])


def test_snapshot_citation_reports_an_unextractable_pdf_honestly(store, no_wait_limiter, monkeypatch):
    s = RouteSession({PDF_URL: StubResponse(status=200, body=make_pdf([[]]),
                                            content_type="application/pdf", url=PDF_URL)})
    monkeypatch.setattr("prime_radiant.provenance.fetch._DEFAULT_LIMITER", no_wait_limiter)
    r = snapshot_citation({"author": "FATF", "work": "A scan", "url": PDF_URL}, store, session=s)
    assert r.status == "unsupported" and "no text layer" in r.reason
