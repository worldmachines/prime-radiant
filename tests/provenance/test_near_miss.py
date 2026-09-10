"""Decision D2 pass (ii): the 25 near-miss Wikipedia titles.

`docs/PROVENANCE.md` §6 left 25 citations whose ``work`` is a near-miss of a real
article — ``History of Coffee`` for ``History of coffee``, ``William Farr
(statistician)`` for ``William Farr``. ``pin_wikipedia_citations.py --near-miss``
resolves those, and the point of these tests is the *narrowness* of the rule:
search suggests, it never decides. A hit is accepted only when it is the cited
title up to case and a trailing parenthetical, or when the wiki itself says the
cited title is a redirect. A plausible-but-different hit must come back unpinned
and listed with its pair.

No network: the MediaWiki API is ``StubSession`` from ``conftest``.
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

import pin_wikipedia_citations as pin  # noqa: E402

from prime_radiant import Machine, MachineCardWarning  # noqa: E402
from prime_radiant.provenance.citations import resolve_near_miss, titles_match  # noqa: E402
from prime_radiant.provenance.yaml_edit import find_citation_nodes, only_added_keys  # noqa: E402

from .conftest import FIXTURES  # noqa: E402

TODAY = date(2026, 9, 10)


@pytest.fixture
def near_miss_cards(tmp_path):
    dst = tmp_path / "near_miss_cards"
    shutil.copytree(FIXTURES / "near_miss_cards", dst)
    return dst


def _cards(d: Path) -> list[Path]:
    return sorted(d.glob("*.yaml"))


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _citations(path: Path) -> dict:
    return {n.data["work"]: n.data for n in find_citation_nodes(path.read_text(encoding="utf-8"))}


# --------------------------------------------------------------------------- #
# titles_match — the whole rule                                               #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("cited,candidate", [
    ("History of Coffee", "History of coffee"),
    ("William Farr (statistician)", "William Farr"),
    ("General Register Office (United Kingdom)", "General Register Office"),
    ("William Farr", "William Farr (statistician)"),      # either side may carry it
    ("history_of_coffee", "History of coffee"),           # underscores are title syntax
])
def test_titles_match_accepts_case_and_a_trailing_parenthetical(cited, candidate):
    assert titles_match(cited, candidate)


@pytest.mark.parametrize("cited,candidate", [
    ("History of Coffee", "Coffee"),
    ("Coffee", "History of coffee"),
    ("William Farr", "William Farr Jr."),
    ("Sprocket", "Widget society"),
    ("Aquaculture", "Aquaculture in China"),
])
def test_titles_match_refuses_anything_that_needs_a_judgement_call(cited, candidate):
    assert not titles_match(cited, candidate)


def test_resolve_near_miss_prefers_the_wikis_own_redirect(wiki):
    r = resolve_near_miss("Widget Guild", wiki)
    assert r.ok and r.title == "Widget society" and r.how == "redirect"


def test_resolve_near_miss_accepts_a_search_hit_that_passes_the_test(wiki):
    r = resolve_near_miss("History of Widget Society", wiki)
    assert r.ok and r.title == "History of widget society" and r.how == "search"


def test_resolve_near_miss_refuses_an_unrelated_top_hit_and_names_the_pair(wiki):
    r = resolve_near_miss("Sprocket", wiki)
    assert not r.ok and r.hit == "Widget society"
    assert "needs a human" in r.reason


def test_resolve_near_miss_with_no_search_result(wiki):
    r = resolve_near_miss("Nothing At All", wiki)
    assert not r.ok and r.hit is None and r.reason == "no search result"


# --------------------------------------------------------------------------- #
# The --near-miss mode                                                        #
# --------------------------------------------------------------------------- #


def test_without_the_flag_a_missing_title_stays_missing(near_miss_cards, store, wiki):
    paths = _cards(near_miss_cards)
    before = {p: p.read_text(encoding="utf-8") for p in paths}

    report = pin.run(paths, store, wiki=wiki, today=TODAY)

    assert report["near_miss_mode"] is False
    assert report["near_miss"] == {}
    cits = _citations(paths[0])
    for work in ("History of Widget Society", "Widget Guild", "Sprocket"):
        assert "snapshot_sha256" not in cits[work]
    # the card is rewritten for its resolvable Wikipedia citations only
    assert all(before[p] != p.read_text(encoding="utf-8") for p in paths)


def test_near_miss_resolves_the_three_resolvable_titles_and_refuses_the_rest(
    near_miss_cards, store, wiki
):
    paths = _cards(near_miss_cards)
    before = {p: _load(p) for p in paths}

    report = pin.run(paths, store, wiki=wiki, today=TODAY, near_miss=True)

    assert report["write_failures"] == []
    resolved = {k: v["resolved_to"] for k, v in report["near_miss"].items() if v["resolved_to"]}
    assert resolved == {
        "en:History of Widget Society": "History of widget society",
        "en:Widget Society (industrial)": "Widget society",
        "en:Widget Guild": "Widget society",
    }
    refused = {k for k, v in report["near_miss"].items() if not v["resolved_to"]}
    assert refused == {"en:Sprocket", "en:Nothing At All"}
    assert report["near_miss_resolved"] == 3 and report["near_miss_skipped"] == 2

    cits = _citations(paths[0])
    for work in ("History of Widget Society", "Widget Society (industrial)", "Widget Guild"):
        assert len(cits[work]["snapshot_sha256"]) == 64
        assert cits[work]["retrieved"] == "2026-09-10"
    for work in ("Sprocket", "Nothing At All"):
        assert "snapshot_sha256" not in cits[work]

    for p in paths:
        assert only_added_keys(before[p], _load(p)) == []
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            Machine(**_load(p))


def test_the_url_written_is_the_resolved_article_not_the_cited_near_miss(
    near_miss_cards, store, wiki
):
    """The pin must name the article the snapshot is actually of."""
    paths = _cards(near_miss_cards)
    pin.run(paths, store, wiki=wiki, today=TODAY, near_miss=True)
    cit = _citations(paths[0])["History of Widget Society"]
    assert cit["url"] == "https://en.wikipedia.org/wiki/History_of_widget_society"
    assert cit["oldid"] == "6060"


def test_a_refused_title_is_listed_with_the_hit_that_was_considered(
    near_miss_cards, store, wiki
):
    paths = _cards(near_miss_cards)
    report = pin.run(paths, store, wiki=wiki, today=TODAY, near_miss=True)
    assert report["near_miss"]["en:Sprocket"]["top_hit"] == "Widget society"
    sprocket = next(s for s in report["skipped"] if s.get("work") == "Sprocket")
    assert "near-miss unresolved" in sprocket["reason"]


def test_each_near_miss_title_is_looked_up_once(near_miss_cards, store, wiki, stub_session):
    """Two citations of one bad title cost one lookup, as the fetches do."""
    paths = _cards(near_miss_cards)
    pin.run(paths, store, wiki=wiki, today=TODAY, near_miss=True)
    searches = [c for c in stub_session.calls if c["params"].get("list") == "search"]
    assert len(searches) == len({c["params"]["srsearch"] for c in searches})
