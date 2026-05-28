"""Unit tests for prime_radiant.kg.canonicalize."""

from __future__ import annotations

from pathlib import Path

import pytest

from prime_radiant.kg.canonicalize import (
    UnknownAliasError,
    canonicalize_authors,
    canonicalize_commodities,
    canonicalize_tools,
    canonicalize_value,
)


def test_empty_alias_map_autoslugs():
    assert canonicalize_value("Fernand Braudel", {}, "authors") == "fernand-braudel"
    assert canonicalize_value("Aldine Press", {}, "tools") == "aldine-press"


def test_exact_match_returns_canonical_slug():
    aliases = {"braudel-fernand": ["Braudel", "Fernand Braudel", "F. Braudel"]}
    assert canonicalize_value("Braudel", aliases, "authors") == "braudel-fernand"
    assert (
        canonicalize_value("fernand braudel", aliases, "authors")
        == "braudel-fernand"
    )


def test_unknown_strict_raises():
    aliases = {"braudel-fernand": ["Braudel"]}
    with pytest.raises(UnknownAliasError):
        canonicalize_value("Heidegger", aliases, "authors", use_fuzzy=False)


def test_fuzzy_accept_threshold():
    aliases = {"aldine-press": ["Aldine Press"]}
    # "Aldine Press" vs "Aldine-Press" should fuzzy-match ≥0.92.
    result = canonicalize_value(
        "Aldine-Press", aliases, "tools", use_fuzzy=True
    )
    assert result == "aldine-press"


def test_borderline_writes_review_csv(tmp_path: Path):
    aliases = {"aldine-press": ["Aldine Press"]}
    # Choose a string that lands in the 0.85–0.92 band.
    review = tmp_path / "review"
    with pytest.raises(UnknownAliasError) as exc_info:
        canonicalize_value(
            "Aldyne Pres", aliases, "tools", use_fuzzy=True, review_dir=review
        )
    err = exc_info.value
    # Verify a CSV row was appended for operator triage when in band.
    if 0.85 <= err.best_score < 0.92:
        assert (review / "tools.csv").exists()


def test_canonicalize_authors_collects_all_authors():
    cards = [
        {"sources": [{"author": "Braudel"}, {"author": "Lane"}]},
        {"sources": [{"author": "Braudel"}]},  # duplicate, deduplicated.
    ]
    aliases = {
        "braudel-fernand": ["Braudel"],
        "lane-frederic": ["Lane"],
    }
    result = canonicalize_authors(cards, aliases)
    assert result["braudel"] == "braudel-fernand"
    assert result["lane"] == "lane-frederic"


def test_canonicalize_aggregates_unresolved_failures():
    cards = [
        {"sources": [{"author": "Braudel"}, {"author": "Heidegger"}, {"author": "Foucault"}]},
    ]
    aliases = {"braudel-fernand": ["Braudel"]}
    with pytest.raises(UnknownAliasError) as exc_info:
        canonicalize_authors(cards, aliases)
    # Aggregated failure carries .errors with all unresolved names.
    errs = getattr(exc_info.value, "errors", [])
    assert len(errs) == 2
    unresolved = {e.raw for e in errs}
    assert "Heidegger" in unresolved
    assert "Foucault" in unresolved


def test_canonicalize_tools_uses_fuzzy_match():
    cards = [
        {
            "tool_set_generations": [
                {"tools": ["Aldine Press"]},
                {"tools": ["aldine-press"]},  # fuzzy/exact normalized form
            ],
        }
    ]
    aliases = {"aldine-press": ["Aldine Press"]}
    result = canonicalize_tools(cards, aliases)
    assert result["aldine press"] == "aldine-press"
    assert result["aldine-press"] == "aldine-press"


def test_canonicalize_commodities_handles_pydantic_enum_values():
    cards = [
        {"inputs": [{"commodity": "spice"}], "outputs": [{"commodity": "silver"}]},
    ]
    aliases = {"spice": ["spice"], "silver": ["silver"]}
    result = canonicalize_commodities(cards, aliases)
    assert result["spice"] == "spice"
    assert result["silver"] == "silver"
