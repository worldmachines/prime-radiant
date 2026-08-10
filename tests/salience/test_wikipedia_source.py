"""The one live source, driven entirely offline (WS2 — sources/wikipedia.py)."""

from __future__ import annotations

import json

from prime_radiant.salience.harvest import (
    STATUS_ERROR,
    STATUS_NOT_FOUND,
    STATUS_OK,
    HarvestRequest,
    Response,
    TransportError,
)
from prime_radiant.salience.sources.wikipedia import (
    DATA_FLOOR,
    WikipediaPageviewsHarvester,
    article_title,
)
from prime_radiant.salience.terms import TermSet

from .conftest import FakeTransport, ok


def _request(term: str = "ChatGPT", **kw) -> HarvestRequest:
    base = dict(
        source="wikipedia_pageviews",
        source_version="rest_v1/per-article",
        card_id="machine:a",
        term_set_id="t",
        term=term,
        granularity="month",
        start="2015-07",
        end="2016-06",
        options={"project": "en.wikipedia", "access": "all-access", "agent": "user"},
    )
    base.update(kw)
    return HarvestRequest(**base)


# --- URL construction ------------------------------------------------------ #


def test_title_uses_underscores_and_keeps_corpus_casing():
    # Wikipedia capitalizes the first character itself and resolves redirects,
    # so rewriting the corpus's casing would turn hits into misses.
    assert article_title("Bretton Woods System") == "Bretton_Woods_System"
    assert article_title("ChatGPT") == "ChatGPT"
    assert article_title("  spaced   out  ") == "spaced_out"


def test_url_encodes_the_title_and_the_window():
    h = WikipediaPageviewsHarvester(transport=FakeTransport())
    url = h.url_for(_request("Bretton Woods System"))
    assert "/en.wikipedia/all-access/user/Bretton_Woods_System/monthly/" in url
    assert url.endswith("/2015070100/2016062800")


def test_slash_in_a_title_is_percent_encoded():
    h = WikipediaPageviewsHarvester(transport=FakeTransport())
    url = h.url_for(_request("AC/DC"))
    assert "AC%2FDC" in url


def test_start_is_clamped_to_the_api_floor():
    """A card's window may be era-shaped; the API's floor is 2015-07 and asking
    earlier is a guaranteed error, so the clamp applies at config *and* at use."""
    configured = WikipediaPageviewsHarvester.from_params(
        {"start": "1900-01"}, transport=FakeTransport()
    )
    assert configured.start == DATA_FLOOR

    h = WikipediaPageviewsHarvester(transport=FakeTransport(), start="1900-01")
    assert "/2015070100/" in h.url_for(_request(start="1900-01"))
    assert h.plan(
        TermSet(card_id="m", terms=("A",), title_candidates=("Aaa",)), {}
    )[0].start == DATA_FLOOR


# --- planning -------------------------------------------------------------- #


def test_plans_one_request_per_title_candidate_in_rank_order():
    ts = TermSet(
        card_id="machine:a",
        terms=("A Long Name", "A Long", "A"),
        title_candidates=("A Long Name", "A Long"),
    )
    requests = WikipediaPageviewsHarvester(transport=FakeTransport()).plan(ts, {})
    assert [r.term for r in requests] == ["A Long Name", "A Long"]
    assert [r.attempt_rank for r in requests] == [0, 1]
    # Every planned request carries the options that shape the answer.
    assert requests[0].options["agent"] == "user"


def test_max_titles_bounds_the_per_card_spend():
    ts = TermSet(
        card_id="machine:a",
        terms=("A", "B", "C"),
        title_candidates=("Aaa", "Bbb", "Ccc"),
    )
    h = WikipediaPageviewsHarvester(transport=FakeTransport(), max_titles=2)
    assert len(h.plan(ts, {})) == 2


# --- parsing --------------------------------------------------------------- #


def test_parses_a_recorded_live_response(recorded_pageviews):
    """The fixture is a real capture of the ChatGPT article, Nov 2022-Apr 2023."""
    transport = FakeTransport(
        {"ChatGPT": Response(200, json.dumps(recorded_pageviews))}
    )
    result = WikipediaPageviewsHarvester(transport=transport).fetch(_request())
    assert result.status == STATUS_OK
    assert [p.period for p in result.points] == [
        "2022-12",
        "2023-01",
        "2023-02",
        "2023-03",
        "2023-04",
    ]
    # Monotonic rise off a standing start is the shape this article should have.
    assert [p.value for p in result.points] == sorted(p.value for p in result.points)
    assert result.requests_spent == 1


def test_404_is_a_settled_answer_not_an_error():
    result = WikipediaPageviewsHarvester(transport=FakeTransport()).fetch(
        _request("Nonexistent")
    )
    assert result.status == STATUS_NOT_FOUND
    assert "Nonexistent" in result.detail


def test_200_with_no_items_reads_as_a_gap():
    transport = FakeTransport({"Empty": Response(200, json.dumps({"items": []}))})
    result = WikipediaPageviewsHarvester(transport=transport).fetch(_request("Empty"))
    assert result.status == STATUS_NOT_FOUND


def test_unparsable_body_is_an_error_not_a_crash():
    transport = FakeTransport({"Broken": Response(200, "<html>oops")})
    result = WikipediaPageviewsHarvester(transport=transport).fetch(_request("Broken"))
    assert result.status == STATUS_ERROR


def test_a_surviving_429_is_reported_as_an_error():
    """Retries happen in the transport; a 429 that survives them is an error
    the run loop must re-ask later, never a fact about the term."""
    transport = FakeTransport({"Busy": Response(429, "")})
    result = WikipediaPageviewsHarvester(transport=transport).fetch(_request("Busy"))
    assert result.status == STATUS_ERROR
    assert "429" in result.detail


def test_transport_failure_becomes_an_error_result():
    transport = FakeTransport({"Down": TransportError("connection reset")})
    result = WikipediaPageviewsHarvester(transport=transport).fetch(_request("Down"))
    assert result.status == STATUS_ERROR
    assert "connection reset" in result.detail


def test_duplicate_timestamps_are_summed_not_dropped():
    body = json.dumps(
        {
            "items": [
                {"timestamp": "2015070100", "views": 10},
                {"timestamp": "2015070100", "views": 5},
                {"timestamp": "2015080100", "views": 7},
            ]
        }
    )
    transport = FakeTransport({"Dup": Response(200, body)})
    result = WikipediaPageviewsHarvester(transport=transport).fetch(_request("Dup"))
    assert [(p.period, p.value) for p in result.points] == [
        ("2015-07", 15.0),
        ("2015-08", 7.0),
    ]


def test_fetch_without_a_transport_is_a_loud_failure():
    import pytest

    with pytest.raises(RuntimeError, match="transport"):
        WikipediaPageviewsHarvester().fetch(_request())
