"""The lenient ``## Tensions`` parser + the flag-gated miner (WS1, plan §5/§6).

Synthetic fixtures only. **No card in the corpus carries the heading today** —
the batch augmentation runs post-merge — so the empty-corpus path is tested as
carefully as the populated one.
"""

from __future__ import annotations

import pytest

from prime_radiant.ledger.tensions import (
    PROVENANCE_HEADING,
    PROVENANCE_MINED,
    TENSION_KINDS,
    TENSION_PHASES,
    CompletionTensionMiner,
    build_miner,
    build_tensions,
    candidate_pairs,
    extract_tensions_section,
    mine_tensions,
    parse_card_tensions,
)

WELL_FORMED = """\
A machine that does things.

## Tensions
- kind: zombie_load_bearing
  counterparty: machine:other-thing
  claim: The registry is dead but every downstream system still reads from it.
  rupture_signal: A migration attempt stalls and is silently rolled back.
  phase: loading
"""


def _card(description: str, card_id: str = "machine:a") -> dict:
    return {"id": card_id, "name": "A", "description": description}


# --------------------------------------------------------------------------- #
# Section extraction                                                           #
# --------------------------------------------------------------------------- #


def test_extracts_the_section_body() -> None:
    section = extract_tensions_section(WELL_FORMED)
    assert section is not None
    assert "kind: zombie_load_bearing" in section
    assert "A machine that does things." not in section


def test_section_stops_at_the_next_heading() -> None:
    text = WELL_FORMED + "\n## Sources\n- kind: legitimacy_debt\n  claim: Not a tension.\n"
    rows, _ = parse_card_tensions(_card(text))
    assert len(rows) == 1
    assert rows[0]["kind"] == "zombie_load_bearing"


@pytest.mark.parametrize(
    "heading",
    ["## Tensions", "###  Tensions", "# tensions", "##TENSIONS", "   ## Tensions  ",
     "## Tensions:"],
)
def test_heading_variants_are_all_recognized(heading: str) -> None:
    text = f"{heading}\n- kind: legitimacy_debt\n  claim: Consent was never renewed.\n"
    rows, failures = parse_card_tensions(_card(text))
    assert len(rows) == 1, failures


def test_no_heading_yields_nothing_and_no_failure() -> None:
    assert parse_card_tensions(_card("Just prose, no heading.")) == ([], [])


def test_missing_description_is_safe() -> None:
    assert extract_tensions_section(None) is None
    assert parse_card_tensions({"id": "machine:a"}) == ([], [])


# --------------------------------------------------------------------------- #
# Well-formed parsing                                                          #
# --------------------------------------------------------------------------- #


def test_well_formed_entry_populates_every_field() -> None:
    rows, failures = parse_card_tensions(_card(WELL_FORMED))
    assert failures == []
    assert len(rows) == 1
    row = rows[0]
    assert row["kind"] == "zombie_load_bearing"
    assert row["claim"].startswith("The registry is dead")
    assert row["rupture_signal"].startswith("A migration attempt stalls")
    assert row["phase"] == "loading"
    assert row["source_card"] == "machine:a"
    assert row["provenance"] == PROVENANCE_HEADING
    assert row["machines"] == ["machine:a", "machine:other-thing"]
    assert set(row) == {
        "id", "machines", "kind", "claim", "rupture_signal", "phase",
        "source_card", "provenance",
    }


def test_multiple_entries_are_all_parsed() -> None:
    text = """\
## Tensions
- kind: legitimacy_debt
  claim: First contradiction.
  phase: latent
- kind: heretic_incubation
  claim: Second contradiction.
  phase: rupturing
"""
    rows, _ = parse_card_tensions(_card(text))
    assert [r["kind"] for r in rows] == ["legitimacy_debt", "heretic_incubation"]
    assert [r["phase"] for r in rows] == ["latent", "rupturing"]


@pytest.mark.parametrize("kind", TENSION_KINDS)
def test_every_documented_kind_parses(kind: str) -> None:
    text = f"## Tensions\n- kind: {kind}\n  claim: A claim.\n"
    rows, _ = parse_card_tensions(_card(text))
    assert rows[0]["kind"] == kind


@pytest.mark.parametrize("phase", TENSION_PHASES)
def test_every_documented_phase_parses(phase: str) -> None:
    text = f"## Tensions\n- kind: legitimacy_debt\n  claim: A claim.\n  phase: {phase}\n"
    rows, _ = parse_card_tensions(_card(text))
    assert rows[0]["phase"] == phase


# --------------------------------------------------------------------------- #
# Leniency                                                                     #
# --------------------------------------------------------------------------- #


def test_field_order_does_not_matter() -> None:
    text = """\
## Tensions
- phase: resolved
  claim: Order-shuffled but complete.
  rupture_signal: Something observable.
  kind: coupling_divergence
  counterparty: free text counterparty
"""
    rows, _ = parse_card_tensions(_card(text))
    assert rows[0]["kind"] == "coupling_divergence"
    assert rows[0]["phase"] == "resolved"
    assert rows[0]["claim"] == "Order-shuffled but complete."


@pytest.mark.parametrize("bullet", ["-", "*", "+"])
def test_bullet_marker_variants(bullet: str) -> None:
    text = f"## Tensions\n{bullet} kind: legitimacy_debt\n  claim: A claim.\n"
    rows, _ = parse_card_tensions(_card(text))
    assert len(rows) == 1


def test_stray_whitespace_and_quotes_are_stripped() -> None:
    text = """\
##   Tensions

  -    kind :   legitimacy_debt
         claim :  "A quoted claim."   ,
         phase:      loading
"""
    rows, failures = parse_card_tensions(_card(text))
    assert len(rows) == 1, failures
    assert rows[0]["claim"] == "A quoted claim."
    assert rows[0]["phase"] == "loading"


def test_key_spelling_variants_are_normalized() -> None:
    text = """\
## Tensions
- Kind: Legitimacy-Debt
  Claim: A claim.
  rupture signal: An observable.
  Phase: Loading
"""
    rows, _ = parse_card_tensions(_card(text))
    assert rows[0]["kind"] == "legitimacy_debt"
    assert rows[0]["rupture_signal"] == "An observable."
    assert rows[0]["phase"] == "loading"


def test_a_claim_containing_a_colon_is_not_split() -> None:
    """Only recognized keys start a new field — everything else continues one."""
    text = """\
## Tensions
- kind: telos_flow_contradiction
  claim: The stated telos is growth: the actual flow is extraction.
"""
    rows, _ = parse_card_tensions(_card(text))
    assert rows[0]["claim"] == "The stated telos is growth: the actual flow is extraction."


def test_wrapped_values_are_joined() -> None:
    text = """\
## Tensions
- kind: coupling_divergence
  claim: A very long contradiction that the author
    wrapped across two lines for readability.
  phase: latent
"""
    rows, _ = parse_card_tensions(_card(text))
    assert rows[0]["claim"] == (
        "A very long contradiction that the author wrapped across two lines "
        "for readability."
    )


def test_prose_before_the_first_bullet_is_ignored() -> None:
    text = """\
## Tensions
This card carries the following tensions:
- kind: legitimacy_debt
  claim: A claim.
"""
    rows, failures = parse_card_tensions(_card(text))
    assert len(rows) == 1, failures


# --------------------------------------------------------------------------- #
# Missing / invalid fields                                                     #
# --------------------------------------------------------------------------- #


def test_optional_fields_may_be_absent() -> None:
    text = "## Tensions\n- kind: legitimacy_debt\n  claim: Bare minimum entry.\n"
    rows, failures = parse_card_tensions(_card(text))
    assert len(rows) == 1
    assert rows[0]["rupture_signal"] is None
    assert rows[0]["phase"] is None
    assert rows[0]["machines"] == ["machine:a"]
    # Absent rupture_signal is a warning, not an error: it cannot arm a window.
    assert [f.severity for f in failures] == ["warning"]
    assert "rupture_signal" in failures[0].reason


def test_missing_kind_drops_the_entry_with_an_error() -> None:
    text = "## Tensions\n- claim: A claim with no kind.\n"
    rows, failures = parse_card_tensions(_card(text))
    assert rows == []
    assert failures[0].severity == "error"
    assert failures[0].source_card == "machine:a"
    assert "kind" in failures[0].reason


def test_missing_claim_drops_the_entry_with_an_error() -> None:
    text = "## Tensions\n- kind: legitimacy_debt\n  phase: latent\n"
    rows, failures = parse_card_tensions(_card(text))
    assert rows == []
    assert failures[0].severity == "error"
    assert "claim" in failures[0].reason


def test_unresolved_enum_menu_is_reported_distinctly() -> None:
    """The author copied the format spec instead of choosing a value."""
    text = """\
## Tensions
- kind: zombie_load_bearing | telos_flow_contradiction | coupling_divergence
  claim: A claim.
"""
    rows, failures = parse_card_tensions(_card(text))
    assert rows == []
    assert "enum menu" in failures[0].reason


def test_unrecognized_kind_is_an_error() -> None:
    text = "## Tensions\n- kind: vibes_mismatch\n  claim: A claim.\n"
    rows, failures = parse_card_tensions(_card(text))
    assert rows == []
    assert "unrecognized kind" in failures[0].reason


def test_unrecognized_phase_is_a_warning_and_the_entry_survives() -> None:
    """Nothing is silently defaulted — the phase stays absent, not fabricated."""
    text = """\
## Tensions
- kind: legitimacy_debt
  claim: A claim.
  rupture_signal: An observable.
  phase: simmering
"""
    rows, failures = parse_card_tensions(_card(text))
    assert len(rows) == 1
    assert rows[0]["phase"] is None
    assert [f.severity for f in failures] == ["warning"]
    assert "unrecognized phase" in failures[0].reason


def test_heading_with_no_entries_is_reported() -> None:
    text = "## Tensions\n\nNothing here yet.\n"
    rows, failures = parse_card_tensions(_card(text))
    assert rows == []
    assert failures[0].severity == "error"
    assert "no bulleted entries" in failures[0].reason


def test_entry_with_no_recognized_fields_is_reported() -> None:
    text = "## Tensions\n- just a prose bullet with no fields\n"
    rows, failures = parse_card_tensions(_card(text))
    assert rows == []
    assert "no recognized" in failures[0].reason


def test_unresolvable_counterparty_is_kept_as_free_text_with_a_warning() -> None:
    """§5 explicitly allows a counterparty that has no card yet."""
    text = """\
## Tensions
- kind: coupling_divergence
  counterparty: the informal remittance networks
  claim: A claim.
  rupture_signal: An observable.
"""
    rows, failures = parse_card_tensions(
        _card(text), known_card_ids={"machine:a", "machine:b"}
    )
    assert rows[0]["machines"] == ["machine:a", "the informal remittance networks"]
    assert [f.severity for f in failures] == ["warning"]
    assert "does not resolve" in failures[0].reason


def test_resolvable_counterparty_raises_no_warning() -> None:
    text = """\
## Tensions
- kind: coupling_divergence
  counterparty: machine:b
  claim: A claim.
  rupture_signal: An observable.
"""
    rows, failures = parse_card_tensions(
        _card(text), known_card_ids={"machine:a", "machine:b"}
    )
    assert rows[0]["machines"] == ["machine:a", "machine:b"]
    assert failures == []


def test_failures_carry_the_card_id_and_serialize() -> None:
    rows, failures = parse_card_tensions(
        _card("## Tensions\n- claim: no kind\n", card_id="machine:zzz")
    )
    payload = failures[0].as_dict()
    assert payload["source_card"] == "machine:zzz"
    assert set(payload) == {"source_card", "reason", "severity", "excerpt"}


# --------------------------------------------------------------------------- #
# Ids + corpus-level behaviour                                                 #
# --------------------------------------------------------------------------- #


def test_ids_are_content_addressed_and_stable_under_reordering() -> None:
    a = """\
## Tensions
- kind: legitimacy_debt
  claim: First.
- kind: heretic_incubation
  claim: Second.
"""
    b = """\
## Tensions
- kind: heretic_incubation
  claim: Second.
- kind: legitimacy_debt
  claim: First.
"""
    rows_a, _ = parse_card_tensions(_card(a))
    rows_b, _ = parse_card_tensions(_card(b))
    assert {r["id"] for r in rows_a} == {r["id"] for r in rows_b}


def test_identical_entries_on_one_card_get_distinct_ids() -> None:
    text = """\
## Tensions
- kind: legitimacy_debt
  claim: Same claim.
- kind: legitimacy_debt
  claim: Same claim.
"""
    rows, _ = parse_card_tensions(_card(text))
    assert len({r["id"] for r in rows}) == 2


def test_empty_corpus_is_a_normal_outcome() -> None:
    """Today's real state: no card carries the heading yet."""
    assert build_tensions([]) == ([], [])
    cards = [_card("No heading here.", "machine:a"),
             _card("Nor here.", "machine:b")]
    rows, failures = build_tensions(cards)
    assert rows == []
    assert failures == []


def test_build_tensions_is_deterministic_across_card_order() -> None:
    cards = [
        _card(WELL_FORMED, "machine:b"),
        _card(WELL_FORMED, "machine:a"),
        _card("no heading", "machine:c"),
    ]
    first, _ = build_tensions(cards)
    second, _ = build_tensions(list(reversed(cards)))
    assert first == second
    assert [r["source_card"] for r in first] == ["machine:a", "machine:b"]


# --------------------------------------------------------------------------- #
# The miner seam (default OFF)                                                 #
# --------------------------------------------------------------------------- #


def test_miner_is_disabled_by_default() -> None:
    assert build_miner({}) is None
    assert build_miner(None) is None
    assert build_miner({"miner": {"enabled": False}}) is None


def test_mining_without_a_miner_is_a_no_op() -> None:
    cards = [_card("no heading", "machine:a"), _card("no heading", "machine:b")]
    assert mine_tensions(cards, miner=None) == ([], [])


class _StubMiner:
    """Records the pairs it saw and returns one fixed proposal each time."""

    def __init__(self) -> None:
        self.seen: list[tuple[str, str]] = []

    def propose(self, card_a: dict, card_b: dict) -> list[dict]:
        self.seen.append((card_a["id"], card_b["id"]))
        return [{
            "kind": "coupling_divergence",
            "claim": f"{card_a['id']} and {card_b['id']} are drifting apart.",
            "rupture_signal": "Shared protocol version diverges.",
            "phase": "loading",
        }]


def _coupled_card(card_id: str, target: str, description: str = "no heading") -> dict:
    return {
        "id": card_id,
        "name": card_id,
        "description": description,
        "couplings": [{"target_id": target, "kind": "material"}],
    }


def test_mined_rows_are_marked_with_mined_provenance() -> None:
    cards = [_coupled_card("machine:a", "machine:b"), _coupled_card("machine:b", "machine:a")]
    miner = _StubMiner()
    rows, failures = mine_tensions(cards, miner=miner)
    assert failures == []
    assert len(rows) == 1
    assert rows[0]["provenance"] == PROVENANCE_MINED
    assert rows[0]["kind"] == "coupling_divergence"
    assert rows[0]["phase"] == "loading"
    assert rows[0]["machines"] == ["machine:a", "machine:b"]


def test_mined_proposals_go_through_the_same_validation_as_authored_ones() -> None:
    class _BadMiner:
        def propose(self, card_a: dict, card_b: dict) -> list[dict]:
            return [
                {"kind": "not_a_kind", "claim": "rejected"},
                {"kind": "legitimacy_debt", "claim": ""},
                {"kind": "legitimacy_debt", "claim": "accepted"},
            ]

    cards = [_coupled_card("machine:a", "machine:b"), _coupled_card("machine:b", "machine:a")]
    rows, failures = mine_tensions(cards, miner=_BadMiner())
    assert [r["claim"] for r in rows] == ["accepted"]
    assert len(failures) == 2
    assert all(f.severity == "error" for f in failures)


def test_miner_skips_pairs_where_either_card_already_has_a_heading() -> None:
    cards = [
        _coupled_card("machine:a", "machine:b", description=WELL_FORMED),
        _coupled_card("machine:b", "machine:a"),
        _coupled_card("machine:c", "machine:b"),
    ]
    miner = _StubMiner()
    mine_tensions(cards, miner=miner)
    assert ("machine:a", "machine:b") not in miner.seen
    assert ("machine:b", "machine:c") in miner.seen


def test_candidate_pairs_are_deduped_ordered_and_capped() -> None:
    cards = [
        _coupled_card("machine:a", "machine:b"),
        _coupled_card("machine:b", "machine:a"),  # same pair, other direction
        _coupled_card("machine:c", "machine:a"),
    ]
    pairs = candidate_pairs(cards)
    assert [(a["id"], b["id"]) for a, b in pairs] == [
        ("machine:a", "machine:b"),
        ("machine:a", "machine:c"),
    ]
    assert len(candidate_pairs(cards, max_pairs=1)) == 1


def test_candidate_pairs_ignore_targets_with_no_card() -> None:
    cards = [_coupled_card("machine:a", "machine:missing")]
    assert candidate_pairs(cards) == []


def test_completion_miner_reuses_the_authored_format_parser() -> None:
    """The provider seam is a plain callable — no provider is named anywhere."""
    captured: list[str] = []

    def _complete(prompt: str) -> str:
        captured.append(prompt)
        return (
            "- kind: heretic_incubation\n"
            "  claim: The heretics have their own funding now.\n"
            "  rupture_signal: A rival standard body is chartered.\n"
            "  phase: loading\n"
        )

    miner = CompletionTensionMiner(_complete)
    out = miner.propose({"id": "machine:a", "description": "A"},
                        {"id": "machine:b", "description": "B"})
    assert len(out) == 1
    assert out[0]["kind"] == "heretic_incubation"
    assert out[0]["counterparty"] == "machine:b"
    assert "machine:a" in captured[0] and "machine:b" in captured[0]


def test_completion_miner_tolerates_an_empty_model_response() -> None:
    miner = CompletionTensionMiner(lambda prompt: "")
    assert miner.propose({"id": "machine:a"}, {"id": "machine:b"}) == []
