"""``docs/DATA_DICTIONARY.md`` — bidirectional sync with the state-variable registry.

WS-P5 (plan ``docs/PLAN_PROVENANCE_AND_GRAPH.md`` §3) closes escalation #3 by giving
every canonical state-variable name a written definition, unit and normalisation rule.
The dictionary is normative for *meaning*; ``schema.py`` is normative for *names*. These
tests keep the two from drifting: a name added to
:data:`prime_radiant.schema.CANONICAL_STATE_VARIABLE_NAMES` without a dictionary entry
fails here, and so does a dictionary entry for a name the registry does not carry.

The parse is deliberately shallow — an entry is an ``### `name``` heading, its fields are
``- **Label**:`` bullets — so that prose can be edited freely without breaking the test.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from prime_radiant.schema import CANONICAL_STATE_VARIABLE_NAMES, STATE_VAR_ALIAS_MAP

DICTIONARY_PATH = Path(__file__).resolve().parents[1] / "docs" / "DATA_DICTIONARY.md"

#: The fixed entry template, in order (``docs/DATA_DICTIONARY.md`` §1).
REQUIRED_FIELDS: tuple[str, ...] = (
    "Definition",
    "Unit",
    "Range",
    "Normalisation rule",
    "Direction",
    "Era affinity",
    "Coining source",
    "Worked example",
    "Known conflicting uses",
    "Status",
)

#: The status legend (``docs/DATA_DICTIONARY.md`` §1).
VALID_STATUSES = frozenset({"stable", "contested", "needs-schema-change"})

_ENTRY_RE = re.compile(r"^### `([a-z0-9_]+)`\s*$", re.MULTILINE)
# A Status bullet may carry trailing commentary after the backticked token.
_STATUS_RE = re.compile(r"^- \*\*Status\*\*: `([a-z-]+)`", re.MULTILINE)


def _read() -> str:
    assert DICTIONARY_PATH.is_file(), f"missing {DICTIONARY_PATH}"
    return DICTIONARY_PATH.read_text(encoding="utf-8")


def _entries() -> dict[str, str]:
    """Map entry name -> the body text between its heading and the next heading."""
    text = _read()
    matches = list(_ENTRY_RE.finditer(text))
    bodies: dict[str, str] = {}
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        name = m.group(1)
        assert name not in bodies, f"duplicate dictionary entry for '{name}'"
        bodies[name] = text[m.end() : end]
    return bodies


@pytest.fixture(scope="module")
def entries() -> dict[str, str]:
    return _entries()


def test_dictionary_exists_and_is_parseable(entries: dict[str, str]) -> None:
    assert entries, "no `### `name`` entries parsed out of docs/DATA_DICTIONARY.md"


def test_every_registry_name_has_an_entry(entries: dict[str, str]) -> None:
    missing = sorted(CANONICAL_STATE_VARIABLE_NAMES - set(entries))
    assert not missing, (
        f"{len(missing)} canonical state-variable name(s) have no docs/DATA_DICTIONARY.md "
        f"entry: {missing}. Add a '### `<name>`' section with the full §1 template."
    )


def test_every_entry_names_a_registry_variable(entries: dict[str, str]) -> None:
    extra = sorted(set(entries) - CANONICAL_STATE_VARIABLE_NAMES)
    assert not extra, (
        f"docs/DATA_DICTIONARY.md documents {len(extra)} name(s) that are not in "
        f"CANONICAL_STATE_VARIABLE_NAMES: {extra}. Either add them to the registry in "
        f"src/prime_radiant/schema.py or remove the entries."
    )


def test_entry_count_matches_registry_size(entries: dict[str, str]) -> None:
    assert len(entries) == len(CANONICAL_STATE_VARIABLE_NAMES)


def test_every_entry_carries_the_full_template(entries: dict[str, str]) -> None:
    problems: list[str] = []
    for name, body in sorted(entries.items()):
        for label in REQUIRED_FIELDS:
            if f"- **{label}**:" not in body:
                problems.append(f"{name}: missing '{label}'")
    assert not problems, "incomplete dictionary entries:\n  " + "\n  ".join(problems)


def test_statuses_use_the_legend_vocabulary(entries: dict[str, str]) -> None:
    problems: list[str] = []
    for name, body in sorted(entries.items()):
        m = _STATUS_RE.search(body)
        if m is None:
            problems.append(f"{name}: Status bullet has no backticked status token")
        elif m.group(1) not in VALID_STATUSES:
            problems.append(f"{name}: status '{m.group(1)}' not in {sorted(VALID_STATUSES)}")
    assert not problems, "bad Status values:\n  " + "\n  ".join(problems)


def test_alias_targets_are_documented(entries: dict[str, str]) -> None:
    """Every ``STATE_VAR_ALIAS_MAP`` target resolves to a documented name.

    The alias rewrite in ``StateVariable._alias_and_validate_name`` is silent, so a
    shorthand that maps onto an undocumented name would reach the corpus with no
    definition behind it.
    """
    undocumented = sorted(
        {target for target in STATE_VAR_ALIAS_MAP.values() if target not in entries}
    )
    assert not undocumented, f"alias targets with no dictionary entry: {undocumented}"


def test_registry_size_label_is_not_hardcoded_wrong() -> None:
    """The dictionary states the registry size; it must match the registry.

    ``schema.py``'s validator message still says '51-name closed registry' while the set
    holds 56 (§9.1 proposes the fix; ``schema.py`` is not this workstream's to edit). The
    dictionary must not repeat the stale number.
    """
    text = _read()
    n = len(CANONICAL_STATE_VARIABLE_NAMES)
    assert f"has {n} entries" in text or f"registry has {n} names" in text.lower(), (
        f"docs/DATA_DICTIONARY.md §0 must state the registry size as {n}"
    )
