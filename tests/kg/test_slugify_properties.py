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
from pathlib import Path

import yaml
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


def test_accented_latin_folds_to_its_ascii_base() -> None:
    """Accents are folded, not dropped.

    Before this was fixed, ``_SLUG_RE`` ran straight over the lower-cased string
    and every non-ASCII letter became a hyphen. That did two kinds of damage at
    once, and both were found in the live corpus:

      - it merged distinct names: "Müller" and "Möller" both gave ``m-ller``,
        one graph node for two people;
      - it split one name into two: "Gøsta" gave ``esping-andersen-g-sta`` while
        "Gosta" gave ``esping-andersen-gosta``, two nodes for one person. Six
        such pairs were sitting in conf/base/aliases/authors.yaml.
    """
    assert slugify("Müller") == "muller"
    assert slugify("Möller") == "moller"
    assert slugify("Müller") != slugify("Möller")

    assert slugify("Gøsta") == slugify("Gosta") == "gosta"
    assert slugify("Coedès") == slugify("Coedes") == "coedes"
    assert slugify("Académie des sciences") == "academie-des-sciences"
    assert slugify("İnalcık, Halil") == "inalcik-halil"


def test_non_latin_scripts_still_reduce_to_hyphens() -> None:
    """Pinned limit: folding is Latin-only, on purpose.

    Romanising Han, Cyrillic or Devanagari would invent a spelling nobody wrote,
    and the transliteration chosen would silently become the entity's identity.
    In this corpus those characters only ever appear as a parenthetical beside a
    Latin name, so dropping them costs nothing.
    """
    assert slugify("24 solar terms (節氣) intercalation framework") == (
        "24-solar-terms-intercalation-framework"
    )


@given(st.text())
@settings(max_examples=400)
def test_folding_never_introduces_a_non_ascii_character(value: str) -> None:
    assert all(ord(c) < 128 for c in slugify(value))


def test_alias_files_hold_one_key_per_entity() -> None:
    """Regression guard for the six duplicate authors this change merged.

    Two alias keys whose originals share a slug are two records for one entity.
    Because ``_merge`` preserves existing keys by design, nothing else would ever
    notice; the drift check only asks whether bootstrap is stable, and it was
    stable while wrong.
    """
    import collections

    aliases_dir = (
        Path(__file__).resolve().parents[2] / "conf" / "base" / "aliases"
    )
    offenders: dict[str, list] = {}
    for path in sorted(aliases_dir.glob("*.yaml")):
        by_slug: dict[str, set] = collections.defaultdict(set)
        for key, originals in (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).items():
            for original in originals or []:
                by_slug[slugify(str(original))].add(key)
        split = {slug: sorted(keys) for slug, keys in by_slug.items() if len(keys) > 1}
        if split:
            offenders[path.name] = sorted(split.items())

    assert not offenders, (
        "alias keys that are two records for one entity; merge them under the "
        f"shared slug and re-run scripts/bootstrap_aliases.py: {offenders}"
    )


def test_all_ascii_punctuation_collapses_to_empty() -> None:
    assert slugify("...") == ""
    assert slugify("") == ""
    assert slugify("   ") == ""
