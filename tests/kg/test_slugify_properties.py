"""Property-based tests for the slug functions in ``kg.shred``.

Why these functions and not others: ``slugify`` keys the alias files in
``conf/base/aliases/``, and ``canonicalize`` fails closed on an unknown author
or tool. So a slug that changes shape, or two different names that collapse onto
one slug, does not produce a wrong answer — it breaks ingest or silently merges
two actors. That makes the function's exact behaviour a contract worth pinning
against generated input rather than a handful of examples.

These are properties, not examples: hypothesis searches for the input that
breaks them. ``tests/test_roundtrip.py`` covers the example-based side.
"""

from __future__ import annotations

import re

from hypothesis import given, settings
from hypothesis import strategies as st

from prime_radiant.kg.shred import _card_slug, slugify

# A slug is empty, or hyphen-separated runs of lowercase alphanumerics with no
# leading, trailing or doubled hyphen.
SLUG_SHAPE = re.compile(r"^$|^[a-z0-9]+(-[a-z0-9]+)*$")

NAMESPACE_PREFIXES = ("machine:", "place:", "path:")


@given(st.text())
@settings(max_examples=400)
def test_slug_shape_holds_for_any_text(value: str) -> None:
    """Whatever goes in, the output is a well-formed slug."""
    assert SLUG_SHAPE.match(slugify(value)), f"{value!r} -> {slugify(value)!r}"


@given(st.text())
@settings(max_examples=400)
def test_slugify_is_idempotent(value: str) -> None:
    """Slugging a slug must change nothing.

    This is the property the alias files depend on: bootstrap_aliases writes
    slugs, and later passes slug the same values again.
    """
    once = slugify(value)
    assert slugify(once) == once


@given(st.text())
def test_slugify_never_has_edge_hyphens(value: str) -> None:
    out = slugify(value)
    assert not out.startswith("-")
    assert not out.endswith("-")
    assert "--" not in out


@given(st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126)))
def test_slugify_is_case_insensitive(value: str) -> None:
    """Case carries no information in a slug, so two casings must agree."""
    assert slugify(value.upper()) == slugify(value.lower())


@given(st.text(min_size=1).filter(lambda s: not s.startswith(NAMESPACE_PREFIXES)))
def test_card_slug_leaves_unprefixed_ids_alone(card_id: str) -> None:
    assert _card_slug(card_id) == card_id


@given(
    st.sampled_from(NAMESPACE_PREFIXES),
    st.text(min_size=1).filter(lambda s: not s.startswith(NAMESPACE_PREFIXES)),
)
def test_card_slug_strips_exactly_one_prefix(prefix: str, tail: str) -> None:
    assert _card_slug(prefix + tail) == tail


def test_card_slug_strips_only_the_outer_prefix() -> None:
    """Pinned behaviour: the strip is single-pass, not a loop."""
    assert _card_slug("machine:machine:x") == "machine:x"


def test_non_ascii_letters_are_dropped_not_transliterated() -> None:
    """PINNED HAZARD, not an endorsement.

    ``_SLUG_RE`` is ``[^a-z0-9]+``, applied after ``.lower()``, so any letter
    outside plain ASCII is replaced by a hyphen rather than transliterated:
    "Ström" becomes "str-m", and "Ström"/"Strom" do NOT collide while
    "Ström"/"Str m" do. For a corpus carrying non-English author names this is a
    real collision surface — two distinct authors can land on one slug and be
    silently merged by canonicalize.

    This test exists so that adding transliteration is a deliberate change that
    has to update a test, rather than a quiet shift in every alias key.
    """
    assert slugify("Ström") == "str-m"
    assert slugify("ÜBER--Ström") == "ber-str-m"
    assert slugify("Ström") != slugify("Strom")


def test_all_ascii_punctuation_collapses_to_empty() -> None:
    assert slugify("...") == ""
    assert slugify("") == ""
    assert slugify("   ") == ""
