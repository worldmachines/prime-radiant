"""The recorded live responses, held to the wire contract.

``tests/fixtures/live_ask_*.json`` are the verbatim bodies of two real
``POST /api/ask`` calls made against Gemma over HTTP on 2026-08-09 (corpus:
338 cards). They are the evidence that the endpoint works end to end, and they
double as a regression guard: the in-Atlas ask surface is built against this
exact shape, so a field that quietly disappears fails here.

No network, no DB — these tests only read the recorded JSON.
"""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
QUERY_FIXTURE = FIXTURES / "live_ask_query_amsterdam_1650.json"
STORY_FIXTURE = FIXTURES / "live_ask_story_wanderer_amsterdam_1650.json"

#: Every key POST /api/ask promises in a 200.
WIRE_KEYS = (
    "head",
    "text",
    "cited_card_ids",
    "trace",
    "sidecar",
    "trace_id",
    "trace_path",
    "turn_count",
    "stop_reason",
    "provider",
    "model",
    "corpus_manifest_hash",
    "context_assembler",
    "context_provenance",
)


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def query_result() -> dict:
    return _load(QUERY_FIXTURE)


@pytest.fixture(scope="module")
def story_result() -> dict:
    return _load(STORY_FIXTURE)


@pytest.mark.parametrize("fixture", [QUERY_FIXTURE, STORY_FIXTURE], ids=["query", "story"])
def test_every_wire_key_is_present(fixture: Path) -> None:
    body = _load(fixture)
    for key in WIRE_KEYS:
        assert key in body, f"{fixture.name} is missing {key!r}"


@pytest.mark.parametrize("fixture", [QUERY_FIXTURE, STORY_FIXTURE], ids=["query", "story"])
def test_the_run_really_reached_gemma(fixture: Path) -> None:
    body = _load(fixture)
    assert body["provider"] == "cf_workers"
    assert body["model"] == "@cf/google/gemma-4-26b-a4b-it"
    assert body["stop_reason"] == "final"


@pytest.mark.parametrize("fixture", [QUERY_FIXTURE, STORY_FIXTURE], ids=["query", "story"])
def test_citations_all_verified_against_the_kg(fixture: Path) -> None:
    inline = _load(fixture)["sidecar"]["inline_citations"]
    assert inline["verified"], "the run cited nothing"
    assert inline["unverified"] == [], "an unverifiable marker survived"


@pytest.mark.parametrize("fixture", [QUERY_FIXTURE, STORY_FIXTURE], ids=["query", "story"])
def test_atlas_view_points_at_the_pivot_year_and_a_cited_card(fixture: Path) -> None:
    body = _load(fixture)
    params = {k: v[0] for k, v in parse_qs(urlparse(body["sidecar"]["atlas_view"]).query).items()}

    assert body["sidecar"]["atlas_view"].startswith("/atlas/?")
    assert params["y"] == "1650"
    assert params["sel"] in body["cited_card_ids"]
    assert set(params["nodes"].split(",")) == set(body["cited_card_ids"])


def test_the_query_run_answered_from_the_corpus(query_result: dict) -> None:
    assert query_result["head"] == "query"
    assert "machine:amsterdam-bourse-1602" in query_result["cited_card_ids"]
    assert "Amsterdam" in query_result["text"]


def test_the_story_run_is_a_narrated_constraint_pack(story_result: dict) -> None:
    sidecar = story_result["sidecar"]

    assert story_result["head"] == "story"
    assert sidecar["narrator"]["key"] == "wanderer"
    assert sidecar["register"] == "wanderer"
    # The Wanderer was asked for explicitly at a year outside his band — the
    # explicit register beats the era, and the sidecar records which band the
    # voice belongs to so the reader can see the borrowing.
    assert sidecar["narrator"]["era_band"] == "1000–1500"
    assert sidecar["pivot_year"] == 1650


def test_the_story_gathered_a_pack_before_composing(story_result: dict) -> None:
    tools = [call["name"] for call in story_result["trace"]]
    assert "cards_active_at" in tools
    assert tools.index("cards_active_at") == 0, "the pack must precede the prose"
    assert len(story_result["sidecar"]["constraints"]) > 5


def test_the_story_cites_at_least_three_machine_states(story_result: dict) -> None:
    """MVP_PLAN's story pass criterion: 3+ machine-states legible in the prose."""
    assert len(story_result["cited_card_ids"]) >= 3
    for card_id in story_result["cited_card_ids"]:
        assert f"[cite_machine:{card_id}]" in story_result["text"]


def test_the_story_is_prose_not_apparatus(story_result: dict) -> None:
    text = story_result["text"]
    assert 400 <= len(text.split()) <= 1200
    assert not text.lstrip().startswith("#")
    assert "machine card" not in text.lower()
