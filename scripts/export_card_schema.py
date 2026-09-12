"""Export the pinned Machine Card schema as JSON Schema for editor validation.

``src/prime_radiant/schema.py`` is the single source of truth for card shape,
but only Python can read it. This emits the same contract as JSON Schema so the
editor validates a card file as it is typed — unknown keys, misspelled enum
members, missing required fields — instead of waiting for the pre-commit gate.

Scope, deliberately: **shape only**. The cross-card rules in ``validators.py``
(alias resolution, two-sided windows, the ``structural_homology`` window
exemption) cannot be expressed in JSON Schema and stay in the card gate. A card
that passes this check can still fail ``validate_card_collection``.

The emitted file is committed so the editor works on a fresh clone with no
build step, which means it can drift from ``schema.py``. ``--check`` fails when
it has, and both pre-commit and CI run it.

Usage::

    uv run python scripts/export_card_schema.py            # write the file
    uv run python scripts/export_card_schema.py --check    # fail if stale
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant import Machine  # noqa: E402

DEFAULT_OUT = REPO_ROOT / "schema" / "machine-card.schema.json"

# Relative to the repo root, for the $id and the regeneration hint in the file.
_REL_SCRIPT = "scripts/export_card_schema.py"


def build_schema() -> dict:
    """Return the JSON Schema for one Machine Card, with provenance keys."""
    schema = Machine.model_json_schema(mode="validation")
    # Keys the editor and a human reader both want, injected in a fixed order so
    # the output is byte-stable across runs.
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://prime-radiant.invalid/schema/machine-card.schema.json",
        "$comment": (
            "GENERATED FILE — do not edit by hand. Produced from "
            "src/prime_radiant/schema.py by " + _REL_SCRIPT + ". Shape only; "
            "cross-card rules live in src/prime_radiant/validators.py and are "
            "enforced by the card gate, not here."
        ),
        **schema,
    }


def render(schema: dict) -> str:
    """Serialize deterministically: sorted keys, 2-space indent, trailing NL."""
    return json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--check",
        action="store_true",
        help="do not write; exit 1 if the committed file differs from a fresh export",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help=f"output path (default: {DEFAULT_OUT.relative_to(REPO_ROOT)})",
    )
    args = ap.parse_args()

    fresh = render(build_schema())
    rel = args.out.relative_to(REPO_ROOT) if args.out.is_absolute() else args.out

    if args.check:
        if not args.out.exists():
            print(f"FAIL: {rel} is missing. Run: uv run python {_REL_SCRIPT}",
                  file=sys.stderr)
            return 1
        current = args.out.read_text(encoding="utf-8")
        if current != fresh:
            print(
                f"FAIL: {rel} is stale — schema.py has changed since it was "
                f"generated.\n      Run: uv run python {_REL_SCRIPT}",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {rel} matches src/prime_radiant/schema.py")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(fresh, encoding="utf-8")
    defs = len(json.loads(fresh).get("$defs", {}))
    print(f"wrote {rel} — {defs} $defs, {len(fresh):,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
