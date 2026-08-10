"""Holdout split, question derivation and slate assembly."""

from __future__ import annotations

import pytest

from prime_radiant.autoresearch import slate as slate_mod
from prime_radiant.autoresearch.cells import TournamentCell


def test_split_at_pivot_partitions_visible_and_emerged(cards):
    visible, emerged = slate_mod.split_at_pivot(
        cards, 1963, target_year=2026, eras=("DM", "LM")
    )
    visible_ids = {row["id"] for row in visible}
    emerged_ids = {row["id"] for row in emerged}

    # Active at 1963 (started before, not yet ended).
    assert "machine:telephone-network" in visible_ids
    assert "machine:mainframe-bureau" in visible_ids
    # Ended before the pivot -> neither side.
    assert "machine:steam-loom" not in visible_ids | emerged_ids
    # Started after the pivot, within the target window, right era.
    assert emerged_ids == {
        "machine:packet-network",
        "machine:platform-firm",
        "machine:solar-commons",
    }
    # Undated cards can be neither shown as visible nor scored as emergent.
    assert "machine:undated" not in visible_ids | emerged_ids


def test_split_respects_era_filter_and_target_year(cards):
    _, emerged = slate_mod.split_at_pivot(cards, 1963, target_year=1990, eras=("DM",))
    assert {row["id"] for row in emerged} == {"machine:packet-network"}


def test_questions_are_ranked_not_sampled(cards):
    visible, _ = slate_mod.split_at_pivot(cards, 1963, target_year=2026)
    first = slate_mod.derive_questions(
        visible, pivot_year=1963, target_year=2026, limit=2
    )
    second = slate_mod.derive_questions(
        list(reversed(visible)), pivot_year=1963, target_year=2026, limit=2
    )
    assert first == second, "question derivation must not depend on row order"
    # Highest currency index first.
    assert first[0]["subject_card_id"] == "machine:telephone-network"
    assert "1963" in first[0]["question"] and "2026" in first[0]["question"]
    assert first[0]["mode"] == "hindcast"


def test_open_mode_when_no_target_year(cards):
    visible, _ = slate_mod.split_at_pivot(cards, 1963)
    questions = slate_mod.derive_questions(
        visible, pivot_year=1963, target_year=None, limit=1
    )
    assert questions[0]["mode"] == "open"
    assert "1963" not in questions[0]["question"]


@pytest.mark.parametrize(
    "arm,expected",
    [
        ("prophecy/seldon@causal_chain", ("prophecy", "seldon", "causal_chain")),
        ("query", ("query", None, None)),
        ({"head": "query", "grammar": "digest"}, ("query", None, None)),
        ({"head": "story", "register": "chronicler"}, ("story", "chronicler", None)),
    ],
)
def test_normalise_arms_accepts_shorthand_and_mappings(arm, expected):
    (parsed,) = slate_mod.normalise_arms([arm])
    assert (parsed["head"], parsed["register"], parsed.get("grammar")) == expected


def test_build_slate_is_the_full_cross_product(cards):
    visible, emerged = slate_mod.split_at_pivot(cards, 1963, target_year=2026)
    questions = slate_mod.derive_questions(
        visible, pivot_year=1963, target_year=2026, limit=2
    )
    arms = slate_mod.normalise_arms(
        [
            {"head": "query", "grammar": None},
            {"head": "query", "grammar": "causal_chain"},
            {"head": "prophecy", "register": "seldon"},
        ]
    )
    cells = slate_mod.build_slate(
        questions=questions,
        arms=arms,
        slate_id="s",
        pivot_year=1963,
        target_year=2026,
        ground_truth_ids=slate_mod.ground_truth_for(emerged, limit=3),
    )
    assert len(cells) == 6
    assert {cell.arm_id for cell in cells} == {
        "query@digest",
        "query@causal_chain",
        "prophecy/seldon@digest",
    }
    # The record travels on the cell but is never part of the question.
    assert cells[0].ground_truth_ids[0] == "machine:packet-network"
    assert "packet-network" not in cells[0].question


def test_slate_fingerprint_is_stable_and_sensitive():
    def cell(question: str) -> TournamentCell:
        return TournamentCell(slate_id="s", question=question, head="query")

    a = [cell("one"), cell("two")]
    b = [cell("one"), cell("two")]
    c = [cell("one"), cell("three")]
    assert slate_mod.slate_fingerprint(a) == slate_mod.slate_fingerprint(b)
    assert slate_mod.slate_fingerprint(a) != slate_mod.slate_fingerprint(c)
