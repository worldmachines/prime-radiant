"""WS-S story head (plan §12) — prompt assembly, narrator choice, sidecar.

No network: every run drives :class:`~prime_radiant.reasoning.adapter.FakeAdapter`
against the in-memory ``seeded_duckdb`` fixture, with ``root`` pinned to
``tmp_path`` so config, digest artifacts and traces stay in the sandbox.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk.api import TrunkError, ask
from prime_radiant.trunk.heads import get_head
from prime_radiant.trunk.story import (
    NARRATORS,
    STORY_NARRATORS,
    constraint_pack_from_trace,
    narrator_for_year,
    resolve_narrator,
    story_sidecar,
    story_system_prompt,
)

_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _story_script() -> FakeAdapter:
    """The shape §12 demands: gather the pack, then compose with markers."""
    return FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 1500}, call_id="c1"),
            tool_turn("fetch_card_payload", {"id": _VENICE}, call_id="c2"),
            final_turn(
                "The galleys came in on the flood tide and the whole basin smelled "
                f"of tar and pepper. [cite_machine:{_VENICE}] The bell that "
                "ordered the day was not the Republic's but the parish's, and no "
                f"one thought to ask which owned the hour. [cite_machine:{_CHURCH}]"
            ),
        ]
    )


def _ask_story(sandbox: Path, conn, adapter, **kwargs):
    return ask(
        "Tell the story of a rope-maker in Venice, 1500.",
        head="story",
        conn=conn,
        adapter=adapter,
        root=sandbox,
        **kwargs,
    )


# --- the head is built ------------------------------------------------------ #


def test_story_head_is_implemented() -> None:
    spec = get_head("story")
    assert spec.implemented
    assert spec.missing_dependency is None
    assert spec.registers == STORY_NARRATORS


def test_story_head_runs_end_to_end(sandbox, seeded_duckdb) -> None:
    result = _ask_story(sandbox, seeded_duckdb, _story_script(), pivot_year=1500)

    assert result.head == "story"
    assert result.stop_reason == "final"
    assert result.text.startswith("The galleys")
    # Inline markers were verified against the KG, so they became citations.
    assert result.cited_card_ids == [_VENICE, _CHURCH]


def test_an_invented_card_id_never_becomes_a_citation(sandbox, seeded_duckdb) -> None:
    """Story is not a licence to invent corpus facts (§12)."""
    adapter = FakeAdapter(
        [final_turn("A guild of moon-brokers met at dusk. [cite_machine:machine:moon-brokers-1500]")]
    )
    result = _ask_story(sandbox, seeded_duckdb, adapter, pivot_year=1500)

    assert result.cited_card_ids == []
    assert result.cited is False
    unverified = result.sidecar["inline_citations"]["unverified"]
    assert "machine:moon-brokers-1500" in unverified[0]["reason"]


# --- narrator succession (PRD §210–220) ------------------------------------- #


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (1000, "wanderer"),
        (1350, "wanderer"),
        (1500, "chronicler"),
        (1650, "chronicler"),
        (1800, "historian"),
        (2000, "documentarian"),
        (2026, "documentarian"),
        (2100, "cartographer"),
        (2400, "cartographer"),
        (900, "wanderer"),  # below the first band
    ],
)
def test_narrator_for_year_partitions_all_time(year, expected) -> None:
    assert narrator_for_year(year) == expected


def test_narrator_defaults_to_the_corpus_present_without_a_year() -> None:
    assert narrator_for_year(None) == "documentarian"


def test_explicit_register_beats_the_era_band() -> None:
    assert resolve_narrator("wanderer", 2200) == "wanderer"
    assert resolve_narrator(None, 2200) == "cartographer"


def test_unknown_narrator_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown narrator"):
        resolve_narrator("polo", 1300)


def test_bad_register_is_rejected_by_ask(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="unknown register"):
        _ask_story(sandbox, seeded_duckdb, FakeAdapter([]), register="seldon")


# --- prompt assembly -------------------------------------------------------- #


def test_prompt_carries_the_active_narrator_only_once() -> None:
    prompt = story_system_prompt(register="wanderer", pivot_year=1300)

    assert "ACTIVE NARRATOR — THE WANDERER (wanderer)" in prompt
    assert NARRATORS["wanderer"].stance in prompt
    assert NARRATORS["wanderer"].tense in prompt
    # The whole succession is still listed for context …
    for key in STORY_NARRATORS:
        assert NARRATORS[key].title in prompt
    # … but only one narrator gets an ACTIVE block.
    assert prompt.count("ACTIVE NARRATOR") == 1


def test_prompt_states_the_constraint_pack_discipline() -> None:
    prompt = story_system_prompt(register="chronicler", pivot_year=1650)

    assert "cannot think thoughts the world's machinic state has not permitted" in prompt
    assert "cards_active_at" in prompt and "fetch_card_payload" in prompt
    assert "constraints logged, tensions named" in prompt
    assert "[cite_machine:machine:some-card-1650]" in prompt


def test_prompt_carries_the_craft_rules() -> None:
    """The 2026-08-10 bake-off block: cold-reader introductions + pull.

    One assertion per rule that live-tested as load-bearing, plus the two
    guards written against observed failure modes (a variant that skipped
    Phase 1 when the craft rules displaced it, and a variant that leaked
    'SCENE BEAT' as a section heading into the story).
    """
    prompt = story_system_prompt(register="historian", pivot_year=1830)

    # A — machine-before-its-name, self-standing citing sentences.
    assert "meets its pressure before its name" in prompt
    assert "it must still teach a stranger what the thing is" in prompt
    # B — corpus vocabulary stays in the trace.
    assert "trace-language, not story-language" in prompt
    # C — a want, early.
    assert "Someone wants something, early" in prompt
    # D + E — scene and rhythm.
    assert "Scene beats summary" in prompt
    assert "after a long one, a short one" in prompt
    # The worked contrasts ride along in every narrator's prompt.
    assert "example-canal-network-1761" in prompt
    # Guard 1: gather-first restated at the end, after the craft rules.
    assert "Your first action in every run is a tool call" in prompt
    assert prompt.index("Your first action") > prompt.index("Scene beats summary")
    # Guard 2: the craft vocabulary may not surface in the story itself.
    assert "scaffolding, never content" in prompt
    # The craft rules bend to the voice, not the reverse.
    assert "the narrator's voice, never instead of it" in prompt


def test_craft_rules_do_not_displace_the_constraint_discipline() -> None:
    """PRD §199 survives the craft pass verbatim, for every narrator."""
    for key in STORY_NARRATORS:
        prompt = story_system_prompt(register=key, pivot_year=None)
        assert "cannot think thoughts the world's machinic state has not permitted" in prompt
        assert "at least three distinct cards" in prompt


def test_prompt_includes_the_hearer_when_given() -> None:
    assert "a Genoese factor" in story_system_prompt(
        register="wanderer", pivot_year=1300, hearer="a Genoese factor"
    )
    assert "HEARER" not in story_system_prompt(register="wanderer", pivot_year=1300)


def test_narrator_reaches_the_system_prompt_through_ask(sandbox, seeded_duckdb) -> None:
    adapter = _story_script()
    _ask_story(sandbox, seeded_duckdb, adapter, register="cartographer", pivot_year=2200)

    system = adapter.received[0]["messages"][0]["content"]
    assert system.startswith("You are the STORY head")
    assert "ACTIVE NARRATOR — THE CARTOGRAPHER" in system
    # The corpus index is still appended below the head prompt.
    assert "CORPUS INDEX" in system and _VENICE in system


def test_the_era_picks_the_narrator_when_no_register_is_given(sandbox, seeded_duckdb) -> None:
    adapter = _story_script()
    result = _ask_story(sandbox, seeded_duckdb, adapter, pivot_year=1650)

    assert "ACTIVE NARRATOR — THE CHRONICLER" in adapter.received[0]["messages"][0]["content"]
    assert result.sidecar["narrator"]["key"] == "chronicler"


# --- the sidecar (§12 fields, §17.2 contract) ------------------------------- #


def test_sidecar_carries_narrator_constraints_and_cited_cards(sandbox, seeded_duckdb) -> None:
    result = _ask_story(sandbox, seeded_duckdb, _story_script(), pivot_year=1500)
    sidecar = result.sidecar

    for field in get_head("story").sidecar_fields:
        assert field in sidecar

    assert sidecar["narrator"]["title"] == "The Chronicler"
    assert sidecar["narrator"]["era_band"] == "1500–1800"
    assert sidecar["cited_cards"] == [_VENICE, _CHURCH]

    ids = {c["id"] for c in sidecar["constraints"]}
    assert _VENICE in ids and _CHURCH in ids
    venice = next(c for c in sidecar["constraints"] if c["id"] == _VENICE)
    assert "cards_active_at" in venice["gathered_by"]
    assert "fetch_card_payload" in venice["gathered_by"]


def test_constraint_coverage_reports_the_citability_ratio(sandbox, seeded_duckdb) -> None:
    result = _ask_story(sandbox, seeded_duckdb, _story_script(), pivot_year=1500)
    coverage = result.sidecar["constraint_coverage"]

    assert coverage["gathered"] >= coverage["cited"] == 2
    assert 0.0 < coverage["cited_fraction"] <= 1.0


def test_constraint_pack_ignores_failed_and_non_pack_calls() -> None:
    class Rec:
        def __init__(self, name, ok, result):
            self.name, self.ok, self.response = name, ok, {"result": result}

    records = [
        Rec("cards_active_at", True, [{"id": _VENICE, "name": "Venice"}]),
        Rec("cards_active_at", False, [{"id": "machine:ghost"}]),  # failed
        Rec("cite_machine", True, {"ack": True, "id": "machine:cited-not-gathered"}),
    ]
    pack = constraint_pack_from_trace(records)

    assert [c["id"] for c in pack] == [_VENICE]


def test_a_place_filter_argument_is_not_mistaken_for_a_gathered_card() -> None:
    class Rec:
        name = "cards_active_at"
        ok = True
        arguments = {"year": 1650, "place": ":place-amsterdam"}
        response = {"result": [{"id": "machine:bank-of-amsterdam-1609"}]}

    assert [c["id"] for c in constraint_pack_from_trace([Rec()])] == [
        "machine:bank-of-amsterdam-1609"
    ]


def test_story_sidecar_is_pure() -> None:
    """Callable without a run — the renderer can rebuild it from a stored trace."""
    sidecar = story_sidecar([], register=None, pivot_year=2150, cited_card_ids=[])

    assert sidecar["narrator"]["key"] == "cartographer"
    assert sidecar["constraints"] == []
    assert sidecar["constraint_coverage"]["cited_fraction"] == 0.0
