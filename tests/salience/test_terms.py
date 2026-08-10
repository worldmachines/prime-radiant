"""Term derivation, rule by rule (WS2 — salience/terms.py)."""

from __future__ import annotations

import json

from prime_radiant.salience.terms import (
    TERM_RULES_VERSION,
    TermSet,
    derive_term_set,
    derive_term_sets,
    head_word,
    split_segments,
    strip_dash_tail,
    strip_parentheticals,
    trim_generic_tail,
)


# --- the individual rules -------------------------------------------------- #


def test_n1_cuts_spaced_dash_but_keeps_compound_hyphen():
    assert strip_dash_tail("Amsterdam Bourse — World's First Exchange") == (
        "Amsterdam Bourse"
    )
    # An unspaced hyphen is inside a compound and must survive.
    assert strip_dash_tail("Anglo-Dutch Wars") == "Anglo-Dutch Wars"
    assert strip_dash_tail("GPT-4") == "GPT-4"


def test_n2_removes_parentheticals_including_nested_free_brackets():
    assert strip_parentheticals("ChatGPT (OpenAI Product, 2022)").strip() == "ChatGPT"
    assert strip_parentheticals("Douyin [抖音] (2016)").strip() == "Douyin"


def test_n3_splits_slash_names():
    assert split_segments("ByteDance / TikTok Algorithm") == [
        "ByteDance",
        "TikTok Algorithm",
    ]
    assert split_segments("Bretton Woods System") == ["Bretton Woods System"]


def test_n4a_trims_trailing_analyst_nouns_only():
    generic = ["system", "platform", "algorithm"]
    assert trim_generic_tail("Bretton Woods System", generic) == "Bretton Woods"
    assert trim_generic_tail("TikTok Algorithm", generic) == "TikTok"
    # Never strips down to nothing: two words must remain.
    assert trim_generic_tail("Platform", generic) == "Platform"
    assert trim_generic_tail("Payment System Platform", generic) == "Payment"


def test_n4b_head_word_needs_three_words():
    assert head_word("OpenAI Foundation Model Lab") == "OpenAI"
    # Two-word proper names must not lose their tail — this is the whole
    # reason for the floor.
    assert head_word("Bretton Woods") == ""
    assert head_word("ChatGPT") == ""


# --- the derivation as a whole --------------------------------------------- #


def test_derives_ranked_candidates_for_a_compound_name():
    card = {
        "id": "machine:openai-foundation-model-lab-2015",
        "name": "OpenAI Foundation Model Lab (2015)",
        "payload": json.dumps({"notable_instances": [{"name": "GPT-3 (May 2020)"}]}),
    }
    ts = derive_term_set(card)
    assert ts.title_candidates == (
        "OpenAI Foundation Model Lab",
        "OpenAI Foundation Model",
        "OpenAI",
    )
    # Fuller forms always precede their own reductions: budget is spent
    # most-specific-first.
    assert ts.terms.index("OpenAI Foundation Model Lab") < ts.terms.index("OpenAI")
    assert "GPT-3" in ts.terms


def test_slash_name_yields_both_machines_and_drops_the_joined_form():
    card = {
        "id": "machine:bytedance-tiktok-algorithm-2012",
        "name": "ByteDance / TikTok Algorithm (2012)",
        "payload": "{}",
    }
    ts = derive_term_set(card)
    assert ts.title_candidates == ("ByteDance", "TikTok Algorithm", "TikTok")
    # The joined form stays in `terms` for sources that match text, but never
    # costs a page request — it is a guaranteed 404 as a title.
    assert "ByteDance / TikTok Algorithm" in ts.terms
    assert not any("/" in t for t in ts.title_candidates)


def test_short_numeric_and_dropped_terms_are_filtered():
    card = {"id": "machine:x-twitter-2006", "name": "X / Twitter (2006)", "payload": "{}"}
    ts = derive_term_set(card)
    assert "X" not in ts.terms  # below min_term_chars
    assert "Twitter" in ts.terms

    dropped = derive_term_set(card, drop_terms=["twitter"])
    assert "Twitter" not in dropped.terms


def test_instances_are_capped_and_cleaned():
    card = {
        "id": "machine:bretton-woods-system-1944",
        "name": "Bretton Woods System (1944)",
        "payload": json.dumps(
            {
                "notable_instances": [
                    {"name": "Bretton Woods Conference (July 1944)"},
                    {"name": "International Monetary Fund (IMF, founded 1945)"},
                    {"name": "IBRD / World Bank Group (1945)"},
                    {"name": "Nixon Shock (15 August 1971)"},
                ]
            }
        ),
    }
    ts = derive_term_set(card, max_instance_terms=2)
    assert "Bretton Woods Conference" in ts.terms
    assert "International Monetary Fund" in ts.terms
    assert "Nixon Shock" not in ts.terms


def test_id_form_is_the_last_resort():
    card = {"id": "machine:some-obscure-thing-1850", "name": "", "payload": "{}"}
    ts = derive_term_set(card)
    assert ts.terms == ("Some Obscure Thing",)


# --- identity -------------------------------------------------------------- #


def test_term_set_id_is_stable_and_content_addressed():
    card = {"id": "machine:a-1900", "name": "Alpha Beta System (1900)", "payload": "{}"}
    first = derive_term_set(card)
    second = derive_term_set(card)
    assert first.term_set_id == second.term_set_id
    assert len(first.term_set_id) == 16

    # A different rule outcome is a different question, and says so.
    changed = derive_term_set(card, generic_tail_words=[])
    assert changed.term_set_id != first.term_set_id


def test_rules_version_participates_in_the_id():
    ts = TermSet(card_id="machine:a", terms=("Alpha",), title_candidates=("Alpha",))
    bumped = TermSet(
        card_id="machine:a",
        terms=("Alpha",),
        title_candidates=("Alpha",),
        rules_version="v99",
    )
    assert ts.rules_version == TERM_RULES_VERSION
    assert ts.term_set_id != bumped.term_set_id


def test_round_trips_through_dict():
    card = {"id": "machine:a-1900", "name": "Alpha Beta System (1900)", "payload": "{}"}
    original = derive_term_set(card)
    restored = TermSet.from_dict(original.as_dict())
    assert restored.terms == original.terms
    assert restored.term_set_id == original.term_set_id


def test_derive_term_sets_sorts_by_card_id_and_drops_idless_rows(cards):
    out = derive_term_sets(cards + [{"name": "no id"}])
    assert [ts.card_id for ts in out] == sorted(ts.card_id for ts in out)
    assert all(ts.card_id for ts in out)
    assert len(out) == len(cards)


def test_accepts_a_raw_card_dict_as_well_as_a_kg_row():
    """The KG row nests the card under `payload`; a raw card does not."""
    raw = {
        "id": "machine:a-1900",
        "name": "Alpha (1900)",
        "notable_instances": [{"name": "Alpha One (1901)"}],
    }
    ts = derive_term_set(raw)
    assert "Alpha" in ts.terms
    assert "Alpha One" in ts.terms
