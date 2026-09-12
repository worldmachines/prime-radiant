"""Tests for the exported JSON Schema (scripts/export_card_schema.py).

Two things must hold for the editor-side card validation to be worth having:

1. The committed ``schema/machine-card.schema.json`` matches ``schema.py``.
   A stale file silently validates cards against last month's contract.

2. It produces **no false positives** on the real corpus. An editor that
   underlines correct cards is worse than no editor check at all — the authoring
   agent learns to ignore the channel. So every card in data/01_raw/cards must
   validate clean.

It is still only a shape check; cross-card rules live in validators.py.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO_ROOT / "schema" / "machine-card.schema.json"
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"
EXPORTER = REPO_ROOT / "scripts" / "export_card_schema.py"

jsonschema = pytest.importorskip("jsonschema")


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


def test_committed_schema_is_not_stale() -> None:
    """--check must pass against the committed file."""
    result = subprocess.run(
        [sys.executable, str(EXPORTER), "--check"],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    assert result.returncode == 0, (
        f"schema/machine-card.schema.json is stale.\n"
        f"Run: uv run python scripts/export_card_schema.py\n"
        f"{result.stdout}{result.stderr}"
    )


def test_schema_is_well_formed(validator) -> None:
    """The schema itself must be a legal draft 2020-12 document."""
    jsonschema.Draft202012Validator.check_schema(validator.schema)


def test_schema_forbids_unknown_keys(validator) -> None:
    """additionalProperties must stay false, or typo'd field names slip through."""
    assert validator.schema.get("additionalProperties") is False


def test_every_card_validates_clean(validator) -> None:
    """No false positives on the real corpus — this is the load-bearing one."""
    cards = sorted(CARDS_DIR.glob("*.yaml"))
    assert cards, f"no cards found in {CARDS_DIR}"

    failures: dict[str, list[str]] = {}
    for path in cards:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        errors = sorted(validator.iter_errors(raw), key=lambda e: list(e.absolute_path))
        if errors:
            failures[path.name] = [
                f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
                for e in errors[:3]
            ]

    assert not failures, (
        f"{len(failures)} of {len(cards)} cards fail the exported JSON Schema. "
        f"Either the schema export is wrong or these cards are: "
        f"{json.dumps(failures, indent=2)[:2000]}"
    )


def test_schema_rejects_a_bad_enum(validator) -> None:
    """Sanity check the other direction: a bad enum value must be caught."""
    card = yaml.safe_load(next(iter(sorted(CARDS_DIR.glob("*.yaml")))).read_text())
    card["regime"] = "not-a-real-regime"
    errors = list(validator.iter_errors(card))
    assert errors, "schema accepted an invalid regime value"
