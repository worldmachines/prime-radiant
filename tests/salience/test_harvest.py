"""The harvester seam: fingerprints, cache idempotency, budget, resume (WS2)."""

from __future__ import annotations

import json

import pytest

from prime_radiant.salience.harvest import (
    STATUS_ERROR,
    STATUS_NOT_FETCHED,
    STATUS_NOT_FOUND,
    STATUS_OK,
    Budget,
    HarvestCache,
    HarvestPoint,
    HarvestRequest,
    HarvestResult,
    RequestsTransport,
    Response,
    TransportError,
    run_harvest,
)
from prime_radiant.salience.sources.wikipedia import WikipediaPageviewsHarvester
from prime_radiant.salience.terms import TermSet

from .conftest import FakeTransport, ok


def _term_set(card_id: str, *terms: str) -> TermSet:
    return TermSet(card_id=card_id, terms=terms, title_candidates=terms)


def _harvester(transport, **kw) -> WikipediaPageviewsHarvester:
    return WikipediaPageviewsHarvester(
        transport=transport, start="2015-07", end="2016-06", **kw
    )


# --- fingerprints ---------------------------------------------------------- #


def test_fingerprint_covers_everything_that_changes_the_answer():
    base = dict(
        source="wikipedia_pageviews",
        source_version="rest_v1/per-article",
        card_id="machine:a",
        term_set_id="abc",
        term="ChatGPT",
        granularity="month",
        start="2015-07",
        end="2026-08",
        options={"project": "en.wikipedia"},
    )
    ref = HarvestRequest(**base).fingerprint()

    # Same question asked for a different card is the same request.
    assert HarvestRequest(**{**base, "card_id": "machine:b"}).fingerprint() == ref
    assert HarvestRequest(**{**base, "term_set_id": "zzz"}).fingerprint() == ref

    # Anything that could change the answer changes the key.
    for field, value in [
        ("term", "GPT-4"),
        ("granularity", "year"),
        ("start", "2016-01"),
        ("end", "2025-01"),
        ("source_version", "v2"),
        ("options", {"project": "de.wikipedia"}),
    ]:
        assert HarvestRequest(**{**base, field: value}).fingerprint() != ref, field


# --- cache ----------------------------------------------------------------- #


def test_cache_round_trips_and_marks_replays(tmp_path):
    cache = HarvestCache(tmp_path / "c.jsonl")
    result = HarvestResult(
        request_fingerprint="fp1",
        source="s",
        source_version="v",
        card_id="machine:a",
        term_set_id="t",
        term="Alpha",
        granularity="month",
        start="2015-07",
        end="2016-06",
        status=STATUS_OK,
        points=(HarvestPoint("2015-07", 10.0), HarvestPoint("2015-08", 20.0)),
        harvested_at="2026-08-09T00:00:00+00:00",
        requests_spent=1,
    )
    cache.put(result)
    assert cache.flush() == 1

    replayed = HarvestCache(tmp_path / "c.jsonl").get("fp1")
    assert replayed.status == STATUS_OK
    assert replayed.points == result.points
    assert replayed.harvested_at == result.harvested_at
    # A replay is free and says so.
    assert replayed.from_cache is True
    assert replayed.requests_spent == 0


def test_cache_replays_the_last_record_for_a_fingerprint(tmp_path):
    path = tmp_path / "c.jsonl"
    path.write_text(
        json.dumps({"request_fingerprint": "fp", "status": "not_found", "points": []})
        + "\n"
        + json.dumps(
            {"request_fingerprint": "fp", "status": "ok", "points": [["2015-07", 5]]}
        )
        + "\n",
        encoding="utf-8",
    )
    assert HarvestCache(path).get("fp").status == STATUS_OK


def test_cache_ignores_corrupt_lines(tmp_path):
    path = tmp_path / "c.jsonl"
    path.write_text(
        "not json\n" + json.dumps({"request_fingerprint": "fp", "status": "ok"}) + "\n",
        encoding="utf-8",
    )
    cache = HarvestCache(path).load()
    assert len(cache) == 1


# --- the run loop ---------------------------------------------------------- #


def test_stops_a_source_at_its_first_success(tmp_path):
    transport = FakeTransport({"Beta": ok("Beta", {"2015-07": 5, "2015-08": 6})})
    harvester = _harvester(transport)
    results, log = run_harvest(
        [_term_set("machine:a", "Alpha", "Beta", "Gamma")],
        [harvester],
        cache=HarvestCache(tmp_path / "c.jsonl"),
        budget=Budget(10),
    )
    # Alpha 404s, Beta hits, Gamma is never asked.
    assert [r.status for r in results] == [STATUS_NOT_FOUND, STATUS_OK]
    assert log["requests_spent"] == 2
    assert not any("Gamma" in call for call in transport.calls)


def test_re_harvest_with_unchanged_inputs_spends_nothing(tmp_path):
    routes = {"Alpha": ok("Alpha", {"2015-07": 5, "2015-08": 6})}
    cache_path = tmp_path / "c.jsonl"
    term_sets = [_term_set("machine:a", "Alpha")]

    first_transport = FakeTransport(routes)
    _, first_log = run_harvest(
        term_sets,
        [_harvester(first_transport)],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )
    assert first_log["requests_spent"] == 1
    assert first_log["cache_written"] == 1

    second_transport = FakeTransport(routes)
    results, second_log = run_harvest(
        term_sets,
        [_harvester(second_transport)],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )
    assert second_transport.calls == []
    assert second_log["requests_spent"] == 0
    assert second_log["cache_hits"] == 1
    assert results[0].status == STATUS_OK
    # The evidence timestamp is the first read, not the replay.
    assert results[0].harvested_at


def test_a_404_is_cached_so_it_is_never_re_asked(tmp_path):
    cache_path = tmp_path / "c.jsonl"
    term_sets = [_term_set("machine:a", "Nope")]
    run_harvest(
        term_sets,
        [_harvester(FakeTransport())],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )
    transport = FakeTransport()
    _, log = run_harvest(
        term_sets,
        [_harvester(transport)],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )
    assert transport.calls == []
    assert log["cache_hits"] == 1


def test_transport_errors_are_retried_on_the_next_run(tmp_path):
    cache_path = tmp_path / "c.jsonl"
    term_sets = [_term_set("machine:a", "Alpha")]
    run_harvest(
        term_sets,
        [_harvester(FakeTransport({"Alpha": TransportError("boom")}))],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )
    transport = FakeTransport({"Alpha": ok("Alpha", {"2015-07": 1, "2015-08": 2})})
    results, log = run_harvest(
        term_sets,
        [_harvester(transport)],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )
    assert len(transport.calls) == 1
    assert results[-1].status == STATUS_OK


def test_two_cards_asking_the_same_term_share_one_answer(tmp_path):
    """The fingerprint is the *question*, not the card. Asking "Uber" for two
    cards is one request, and the second card gets the cached series."""
    transport = FakeTransport({"Alpha": ok("Alpha", {"2015-07": 3, "2015-08": 4})})
    results, log = run_harvest(
        [_term_set("machine:a", "Alpha"), _term_set("machine:b", "Alpha")],
        [_harvester(transport)],
        cache=HarvestCache(tmp_path / "c.jsonl"),
        budget=Budget(10),
    )
    assert len(transport.calls) == 1
    assert log["cache_hits"] == 1
    assert [r.status for r in results] == [STATUS_OK, STATUS_OK]


def test_budget_stops_the_run_and_records_where_to_resume(tmp_path):
    term_sets = [_term_set(f"machine:{c}", f"Nope{c}") for c in "abcd"]
    transport = FakeTransport()
    _, log = run_harvest(
        term_sets,
        [_harvester(transport)],
        cache=HarvestCache(tmp_path / "c.jsonl"),
        budget=Budget(2),
    )
    assert log["requests_spent"] == 2
    assert log["budget_exhausted"] is True
    assert log["stopped_at_card"] == "machine:c"
    assert log["budget_remaining"] == 0


def test_resume_continues_from_where_the_budget_ran_out(tmp_path):
    cache_path = tmp_path / "c.jsonl"
    term_sets = [_term_set(f"machine:{c}", f"Nope{c}") for c in "abcd"]
    run_harvest(
        term_sets,
        [_harvester(FakeTransport())],
        cache=HarvestCache(cache_path),
        budget=Budget(2),
    )
    transport = FakeTransport()
    _, log = run_harvest(
        term_sets,
        [_harvester(transport)],
        cache=HarvestCache(cache_path),
        budget=Budget(2),
    )
    # The first two cards replay for free; the budget buys the next two.
    assert log["cache_hits"] == 2
    assert log["requests_spent"] == 2
    assert log["budget_exhausted"] is False


def test_an_exhausted_budget_stops_fetching_but_not_replaying(tmp_path):
    """Regression: an exhausted budget used to break the whole loop, so a
    zero-budget (offline) run returned nothing even though every answer was
    sitting in the cache. Cache replays are free and must keep happening."""
    cache_path = tmp_path / "c.jsonl"
    term_sets = [_term_set(f"machine:{c}", f"Term{c}") for c in "abcd"]
    routes = {
        f"Term{c}": ok(f"Term{c}", {"2015-07": 1, "2015-08": 2}) for c in "abcd"
    }
    run_harvest(
        term_sets,
        [_harvester(FakeTransport(routes))],
        cache=HarvestCache(cache_path),
        budget=Budget(10),
    )

    transport = FakeTransport(routes)
    results, log = run_harvest(
        term_sets,
        [_harvester(transport)],
        cache=HarvestCache(cache_path),
        budget=Budget(0),
    )
    assert transport.calls == []
    assert log["cache_hits"] == 4
    assert len([r for r in results if r.status == STATUS_OK]) == 4


def test_stopped_at_card_names_the_first_unaffordable_card(tmp_path):
    term_sets = [_term_set(f"machine:{c}", f"Nope{c}") for c in "abcd"]
    _, log = run_harvest(
        term_sets,
        [_harvester(FakeTransport())],
        cache=HarvestCache(tmp_path / "c.jsonl"),
        budget=Budget(2),
    )
    # Not the last card it walked past — the first one it could not pay for.
    assert log["stopped_at_card"] == "machine:c"
    assert log["cards_attempted"] == 4


def test_gated_sources_never_charge_the_budget(tmp_path):
    from prime_radiant.salience.sources.books_ngrams import BooksNgramsHarvester

    results, log = run_harvest(
        [_term_set("machine:a", "Alpha", "Beta")],
        [BooksNgramsHarvester()],
        cache=HarvestCache(tmp_path / "c.jsonl"),
        budget=Budget(10),
    )
    assert {r.status for r in results} == {STATUS_NOT_FETCHED}
    assert log["requests_spent"] == 0
    assert log["not_fetched"] == 2
    assert "NOT FETCHED" in results[0].detail


# --- transport ------------------------------------------------------------- #


def test_requests_transport_retries_5xx_then_returns(monkeypatch):
    calls: list[str] = []

    class _Resp:
        def __init__(self, code):
            self.status_code = code
            self.text = "{}"

    codes = iter([503, 503, 200])

    def fake_get(url, headers=None, timeout=None):
        calls.append(url)
        return _Resp(next(codes))

    import requests as requests_mod

    monkeypatch.setattr(requests_mod, "get", fake_get)
    transport = RequestsTransport(
        user_agent="test/1.0", min_interval_s=0, sleep=lambda _: None
    )
    resp = transport.get("https://x/y", headers={}, timeout=1)
    assert resp.status_code == 200
    assert len(calls) == 3


def test_requests_transport_sends_the_configured_user_agent(monkeypatch):
    seen: dict[str, str] = {}

    class _Resp:
        status_code = 200
        text = "{}"

    def fake_get(url, headers=None, timeout=None):
        seen.update(headers or {})
        return _Resp()

    import requests as requests_mod

    monkeypatch.setattr(requests_mod, "get", fake_get)
    RequestsTransport(user_agent="PrimeRadiant/0.1 (contact)", min_interval_s=0).get(
        "https://x", headers={}, timeout=1
    )
    assert seen["User-Agent"] == "PrimeRadiant/0.1 (contact)"


def test_requests_transport_raises_after_exhausting_retries(monkeypatch):
    import requests as requests_mod

    def fake_get(url, headers=None, timeout=None):
        raise OSError("connection reset")

    monkeypatch.setattr(requests_mod, "get", fake_get)
    transport = RequestsTransport(
        user_agent="t", min_interval_s=0, max_attempts=2, sleep=lambda _: None
    )
    with pytest.raises(TransportError):
        transport.get("https://x", headers={}, timeout=1)
