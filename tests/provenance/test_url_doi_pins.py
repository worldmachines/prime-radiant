"""Decision D2 pass (i): `scripts/pin_url_doi_citations.py` and the identifier
rule it rests on (``provenance.citations.url_doi_target``).

No test here touches the network — the HTTP layer is ``RouteSession`` from
``conftest``. What these tests hold down is the *refusal* half of the rule as
much as the pinning half: the pass exists to resolve identifiers the card
already wrote down, and a citation naming two works, or one whose ``notes`` are
the transcript of a failed fetch, must come out unpinned and listed rather than
guessed at.
"""

from __future__ import annotations

import shutil
import sys
import warnings
from datetime import date
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import pin_url_doi_citations as pin  # noqa: E402

from prime_radiant import Machine, MachineCardWarning  # noqa: E402
from prime_radiant.provenance import fetch as fetch_mod  # noqa: E402
from prime_radiant.provenance.citations import (  # noqa: E402
    identifiers_in_text,
    normalise_doi,
    trim_identifier,
    url_doi_target,
)
from prime_radiant.provenance.yaml_edit import find_citation_nodes, only_added_keys  # noqa: E402

from .conftest import FIXTURES, RouteSession, StubResponse  # noqa: E402

TODAY = date(2026, 9, 10)


def _body(what: str) -> str:
    """A page long enough to clear ``fetch.MIN_ARCHIVE_TEXT_CHARS``, and distinct
    per URL — the store is content-addressed, so identical bodies would collapse
    into one snapshot and hide whether fetches were deduped by target."""
    return "<p>" + (f"{what} defines an extension point. " * 40) + "</p>"


@pytest.fixture(autouse=True)
def no_retry_backoff(monkeypatch):
    """Skip tenacity's 1+2+4 s backoff; the retry *count* is what matters here."""
    monkeypatch.setattr(fetch_mod._get.retry, "sleep", lambda _s: None)


@pytest.fixture
def url_doi_cards(tmp_path):
    """A scratch copy of the URL/DOI fixture card (tests rewrite it)."""
    dst = tmp_path / "url_doi_cards"
    shutil.copytree(FIXTURES / "url_doi_cards", dst)
    return dst


def _html(body: str, url: str) -> StubResponse:
    return StubResponse(status=200, text=body, content_type="text/html", url=url)


@pytest.fixture
def routes():
    """Every host the fixture card names. ``blocked.example.org`` refuses us and
    has no capture, which is the honest-unpinnable path."""
    return {
        "https://example.org/spec/activitypub": _html(_body("ActivityPub"), "https://example.org/spec/activitypub"),
        "https://example.org/spec": _html(_body("The Example Specification"), "https://example.org/spec"),
        "https://example.org/rfcs": _html(_body("The RFC process"), "https://example.org/rfcs"),
        "https://doi.org/10.1234/journal.pmed.0020124": _html(
            _body("The paper"), "https://journals.example.org/pmed.0020124"),
        "https://blocked.example.org/report": StubResponse(
            status=403, text="Forbidden", content_type="text/html",
            url="https://blocked.example.org/report"),
        "https://archive.org/wayback/available": StubResponse(
            payload={"archived_snapshots": {}}, url="https://archive.org/wayback/available"),
    }


def _cards(d: Path) -> list[Path]:
    return sorted(d.glob("*.yaml"))


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# The identifier rule                                                         #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("raw,want", [
    ("https://example.org/a.html`", "https://example.org/a.html"),
    ("https://example.org/a,", "https://example.org/a"),
    ("10.1017/S0305741000001351.", "10.1017/S0305741000001351"),
    ("https://example.org/a).", "https://example.org/a"),
    ("https://example.org/a_(b)", "https://example.org/a_(b)"),   # balanced: kept
])
def test_trim_identifier_strips_prose_punctuation_but_keeps_balanced_brackets(raw, want):
    assert trim_identifier(raw) == want


@pytest.mark.parametrize("raw,want", [
    ("https://doi.org/10.1371/journal.pmed.0020124", "10.1371/journal.pmed.0020124"),
    ("doi:10.1126/science.aac4716", "10.1126/science.aac4716"),
    ("10.1353/tech.2001.0150.", "10.1353/tech.2001.0150"),
    ("https://example.org/paper", None),
    ("1234/not-a-doi", None),
])
def test_normalise_doi(raw, want):
    assert normalise_doi(raw) == want


def test_a_doi_org_url_counts_once_not_as_url_and_doi():
    """Otherwise one written identifier would look like two and be refused."""
    hits = identifiers_in_text("PLoS Medicine 2005. https://doi.org/10.1371/journal.pmed.0020124")
    assert [(h.kind, h.value) for h in hits] == [("doi", "10.1371/journal.pmed.0020124")]


def test_url_field_is_believed_as_written():
    scan = url_doi_target({"author": "W3C", "work": "ActivityPub", "url": "https://www.w3.org/TR/activitypub/"})
    assert scan.ok and scan.target.kind == "url" and scan.target.source_field == "url"


def test_doi_field_wins_over_url_field():
    scan = url_doi_target({"author": "A", "work": "B", "doi": "10.1/x", "url": "https://example.org/"})
    assert scan.target.kind == "doi" and scan.target.value == "10.1/x"


def test_a_url_in_work_is_the_identity():
    scan = url_doi_target({"author": "Rust RFC Process",
                           "work": "https://github.com/rust-lang/rfcs — RFC process documentation"})
    assert scan.target.value == "https://github.com/rust-lang/rfcs"
    assert scan.target.source_field == "work"


def test_wikipedia_citations_are_left_to_the_wikipedia_pass():
    scan = url_doi_target({"author": "Wikipedia", "work": "Qanat",
                           "wiki_path": "en.wikipedia.org/wiki/Qanat"})
    assert not scan.ok and "Wikipedia" in scan.reason


def test_two_identifiers_on_one_citation_are_refused_not_picked_between():
    scan = url_doi_target({"author": "Gitcoin", "work": "Grants",
                           "notes": "Funding networks. https://gitcoin.co; https://optimism.io/rpgf"})
    assert not scan.ok and "ambiguous" in scan.reason
    assert len(scan.candidates) == 2


def test_a_failed_pin_transcript_is_not_an_identity():
    """The URL in these notes is evidence about a fetch, not the cited work —
    and in the Zucman case the DOI belongs to a companion paper entirely."""
    scan = url_doi_target({
        "author": "OECD", "work": "BEPS Project",
        "notes": "Tried `uv run python scripts/snapshot_sources.py --url https://www.oecd.org/beps.html` "
                 "— HTTP 403. Per guide B.4.1 point 4, pin fields left UNSET.",
    })
    assert not scan.ok and "failed pin attempt" in scan.reason
    assert scan.candidates  # the URL is still shown to the reviewer


def test_a_book_with_no_identifier_is_simply_out_of_scope():
    scan = url_doi_target({"author": "Braudel, Fernand", "work": "The Mediterranean"})
    assert not scan.ok and scan.candidates == () and "no URL or DOI" in scan.reason


# --------------------------------------------------------------------------- #
# The script                                                                  #
# --------------------------------------------------------------------------- #


def test_dry_run_plans_without_fetching_or_writing(url_doi_cards, store, routes):
    session = RouteSession(routes)
    before = {p: p.read_text(encoding="utf-8") for p in _cards(url_doi_cards)}

    report = pin.run(_cards(url_doi_cards), store, session=session, today=TODAY, dry_run=True)

    assert session.calls == []
    assert report["cards_rewritten"] == []
    assert all(p.read_text(encoding="utf-8") == t for p, t in before.items())
    assert len(store) == 0
    # 6 citations carry one identifier each; 2 of them name the same spec.
    assert report["candidates"] == 6
    assert report["distinct_targets"] == 5


def test_pins_are_written_and_fetches_deduped(url_doi_cards, store, routes, no_wait_limiter):
    session = RouteSession(routes)
    paths = _cards(url_doi_cards)
    before = {p: _load(p) for p in paths}

    report = pin.run(paths, store, session=session, limiter=no_wait_limiter, today=TODAY)

    assert report["write_failures"] == []
    # 5 of the 6 candidates pin; blocked.example.org 403s with no capture.
    assert report["citations_pinned"] == 5
    assert len(store) == 4                      # two citations share one spec URL
    fetched = [c for c in session.calls if "archive.org" not in c]
    assert len(fetched) == len(set(fetched)) == 5   # 4 pinned targets + the 403
    assert [p.name for p in paths] == report["cards_rewritten"]

    for p in paths:
        after = _load(p)
        assert only_added_keys(before[p], after) == []
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            Machine(**after)

    by_work = {n.data["work"]: n.data for n in find_citation_nodes(paths[0].read_text(encoding="utf-8"))}
    pinned = by_work["The Example Specification"]
    assert pinned["url"] == "https://example.org/spec"
    assert pinned["retrieved"] == "2026-09-10"
    assert len(pinned["snapshot_sha256"]) == 64
    # the DOI citation records the bare DOI, not just the doi.org URL
    assert by_work["Why Most Published Research Findings Are False"]["doi"] == "10.1234/journal.pmed.0020124"


def test_a_flow_style_citation_stays_on_one_line(url_doi_cards, store, routes, no_wait_limiter):
    paths = _cards(url_doi_cards)
    pin.run(paths, store, session=RouteSession(routes), limiter=no_wait_limiter, today=TODAY)
    line = next(ln for ln in paths[0].read_text(encoding="utf-8").splitlines() if "flow style" in ln)
    assert line.rstrip().endswith("}") and "snapshot_sha256:" in line


def test_a_blocked_source_with_no_capture_is_reported_with_its_status(
    url_doi_cards, store, routes, no_wait_limiter
):
    """The citation is left exactly as authored — that is the correct answer."""
    paths = _cards(url_doi_cards)
    report = pin.run(paths, store, session=RouteSession(routes), limiter=no_wait_limiter, today=TODAY)

    blocked = [s for s in report["skipped"] if "blocked.example.org" in str(s.get("target"))]
    assert len(blocked) == 1
    assert blocked[0]["http_status"] == 403
    assert "HTTP 403" in blocked[0]["reason"]
    assert "no Wayback capture" in blocked[0]["reason"]

    cit = next(n.data for n in find_citation_nodes(paths[0].read_text(encoding="utf-8"))
               if n.data["work"] == "A Report Nobody Can Fetch")
    assert "snapshot_sha256" not in cit and "url" not in cit


def test_ambiguous_and_failed_attempt_citations_are_listed_never_pinned(
    url_doi_cards, store, routes, no_wait_limiter
):
    paths = _cards(url_doi_cards)
    report = pin.run(paths, store, session=RouteSession(routes), limiter=no_wait_limiter, today=TODAY)

    reasons = {s["work"]: s["reason"] for s in report["skipped"]}
    assert "ambiguous" in reasons["Gitcoin Grants / Optimism RPGF Documentation"]
    assert "failed pin attempt" in reasons["Base Erosion and Profit Shifting (BEPS) Project"]
    # the book is out of scope entirely — not noise in the skip list
    assert "The Mediterranean and the Mediterranean World" not in reasons

    cits = {n.data["work"]: n.data for n in find_citation_nodes(paths[0].read_text(encoding="utf-8"))}
    for work in ("Gitcoin Grants / Optimism RPGF Documentation",
                 "Base Erosion and Profit Shifting (BEPS) Project"):
        assert "snapshot_sha256" not in cits[work]


def test_limit_caps_distinct_fetches(url_doi_cards, store, routes, no_wait_limiter):
    paths = _cards(url_doi_cards)
    report = pin.run(paths, store, session=RouteSession(routes), limiter=no_wait_limiter,
                     today=TODAY, limit=1)
    assert len(store) == 1
    assert report["not_attempted"] >= 1


def test_a_second_run_pins_nothing_new(url_doi_cards, store, routes, no_wait_limiter):
    """Already-pinned citations are skipped by ``snapshot_sha256``, so the pass
    is idempotent and re-running it costs no fetches."""
    paths = _cards(url_doi_cards)
    pin.run(paths, store, session=RouteSession(routes), limiter=no_wait_limiter, today=TODAY)
    text_after_first = paths[0].read_text(encoding="utf-8")

    second_session = RouteSession(routes)
    report = pin.run(paths, store, session=second_session, limiter=no_wait_limiter, today=TODAY)

    assert report["citations_pinned"] == 0
    assert paths[0].read_text(encoding="utf-8") == text_after_first
    # only the still-unpinnable blocked host is retried
    assert all("blocked.example.org" in c or "archive.org" in c for c in second_session.calls)
