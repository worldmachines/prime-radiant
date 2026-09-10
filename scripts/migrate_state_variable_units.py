#!/usr/bin/env python3
"""Move prose out of ``StateVariable.unit`` into ``StateVariable.note``.

Why
---
`docs/DATA_DICTIONARY.md` §0.5 and §9.2: ``unit`` is free text, and a large
minority of the entries that set it use it as an author's note ("normalized
index — deliberately LOW, the sharpest single-number inversion against both
SB5 siblings") rather than as a unit. That is why `mixed_unit` and
`unit_is_prose` between them flag 33 of the 56 registry names, and it is what
blocks §9.2 step B (closing ``unit`` to a twelve-member enum).

What this does
--------------
For every ``state_variables[]`` entry — card-level and inside
``phase_snapshots[]`` — whose ``unit`` is **not** one of the closed vocabulary
values:

1. the string moves verbatim to ``note`` (a new optional field on the model);
2. ``unit`` is set from ``STATE_VARIABLE_DOMAINS[name]``, which is generated
   from the dictionary and is therefore the authoritative unit for that
   variable.

**The dictionary's unit wins.** Where the prose plainly names a *different*
unit (``unit: "count (distinct protocol families with >=1000 active users)"``
on a variable the dictionary declares a ``fraction``), the prose is still kept
in ``note``, the dictionary unit is still written, and the entry is listed
under CONTRADICTIONS in the report so a human can re-author the value later.
This script never changes a ``value``.

Edits are style-preserving: `prime_radiant.provenance.yaml_edit` locates each
mapping in the source text and splices at character offsets, so block and flow
entries, comments, quoting and indentation all survive. After each file the
parsed before/after documents are compared and the write is rejected unless the
only differences are the intended ``unit`` rewrite and the added ``note``.

Usage
-----
    uv run python scripts/migrate_state_variable_units.py --dry-run
    uv run python scripts/migrate_state_variable_units.py
    uv run python scripts/migrate_state_variable_units.py --card foo.yaml
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant.provenance import yaml_edit  # noqa: E402
from prime_radiant.schema import (  # noqa: E402
    STATE_VAR_ALIAS_MAP,
    STATE_VARIABLE_DOMAINS,
)

#: The closed vocabulary of §9.2 — the twelve tokens the corpus actually uses
#: as units. An entry already carrying one of these is left alone.
CLOSED_UNITS: frozenset[str] = frozenset({
    "fraction", "normalized_index", "count", "bits", "years", "erg/s/g",
    "multiplier", "signed_score", "sigma", "simplex", "bool", "enum",
})

#: Prose spellings that *are* a unit token, only written the long way. A head
#: matching one of these is a spelling variant, not a contradiction — but the
#: whole string still moves to `note`, because the rest of it is commentary.
_HEAD_SPELLINGS: tuple[tuple[str, str], ...] = (
    (r"normali[sz]ed[ _-]?index", "normalized_index"),
    (r"normali[sz]ed", "normalized_index"),
    (r"index", "normalized_index"),
    (r"fraction", "fraction"),
    (r"share", "fraction"),
    (r"proportion", "fraction"),
    (r"percent(age)?", "fraction"),
    (r"counts?", "count"),
    (r"bits?", "bits"),
    (r"shannon", "bits"),
    (r"years?", "years"),
    (r"yr", "years"),
    (r"erg/s/g", "erg/s/g"),
    (r"multiplier", "multiplier"),
    (r"ratio", "multiplier"),
    (r"signed[ _-]?score", "signed_score"),
    (r"sigma", "sigma"),
    (r"z-?score", "sigma"),
    (r"simplex", "simplex"),
    (r"bool(ean)?", "bool"),
    (r"enum", "enum"),
)

#: Only the first few words of the prose are read for a unit token: a unit named
#: mid-sentence ("...relative to the 1970 count...") is commentary, not a claim
#: about this entry's unit.
_HEAD_WORDS = 3

#: Pairs that name the SAME stored scale, so a mismatch between them is a
#: definitional quibble rather than a contradiction. `fraction` and
#: `normalized_index` are both [0, 1]; the dictionary separates them by whether
#: there is a named denominator, and authors writing "normalized index" over a
#: `fraction` variable were glossing the scale, not disputing the unit. These
#: are counted in the report but not listed entry by entry.
_SAME_SCALE: tuple[frozenset[str], ...] = (
    frozenset({"fraction", "normalized_index"}),
)


def declared_unit(name: str) -> Optional[str]:
    """The dictionary's unit for a registry name (aliases resolved)."""
    canonical = STATE_VAR_ALIAS_MAP.get(name, name)
    row = STATE_VARIABLE_DOMAINS.get(canonical)
    return None if row is None else row[0]


def prose_head_unit(prose: str) -> Optional[str]:
    """The unit token the prose *opens* with, if any; else ``None``."""
    head = " ".join(prose.split()[:_HEAD_WORDS]).lower()
    for pattern, unit in _HEAD_SPELLINGS:
        if re.match(rf"^\(?{pattern}\b", head):
            return unit
    return None


class Change:
    """One planned edit, kept for the report."""

    def __init__(self, card: str, path: tuple, name: str, prose: str,
                 new_unit: str, head_unit: Optional[str]) -> None:
        self.card = card
        self.path = path
        self.name = name
        self.prose = prose
        self.new_unit = new_unit
        self.head_unit = head_unit

    @property
    def mismatched(self) -> bool:
        """The prose opens with a unit token that is not the dictionary's."""
        return self.head_unit is not None and self.head_unit != self.new_unit

    @property
    def contradicts(self) -> bool:
        """...and the two tokens are not two names for the same stored scale."""
        if not self.mismatched:
            return False
        pair = frozenset({self.head_unit, self.new_unit})
        return not any(pair <= equiv for equiv in _SAME_SCALE)

    @property
    def where(self) -> str:
        return "snapshot" if "phase_snapshots" in self.path else "card"


def plan(text: str, card: str) -> list[tuple[yaml_edit.CitationNode, Change]]:
    """Every entry in one card that needs migrating, with its located mapping."""
    out: list[tuple[yaml_edit.CitationNode, Change]] = []
    for node in yaml_edit.find_state_variable_nodes(text):
        unit = node.data.get("unit")
        if not isinstance(unit, str) or unit in CLOSED_UNITS:
            continue
        if "unit" not in node.value_spans:
            continue  # non-scalar unit: nothing sane to do, and none exist
        name = node.data.get("name") or ""
        new_unit = declared_unit(name)
        if new_unit is None:
            print(f"  ! {card}: '{name}' has no dictionary domain row — skipped", file=sys.stderr)
            continue
        out.append((node, Change(card, node.path, name, unit, new_unit, prose_head_unit(unit))))
    return out


def apply(text: str, planned: list[tuple[yaml_edit.CitationNode, Change]]) -> str:
    """Apply every planned edit to one document, highest offset first.

    ``note`` goes directly after ``unit`` — the field it is taking the prose
    out of, and the field it follows on the model. Its insertion point is at or
    after the end of the ``unit`` value, so doing the insertion first keeps the
    replacement's offsets valid.
    """
    for node, change in sorted(planned, key=lambda e: e[0].start, reverse=True):
        text = yaml_edit.insert_fields(text, node, {"note": change.prose}, after="unit")
        text = yaml_edit.replace_scalar(text, node, "unit", change.new_unit)
    return text


def diff_problems(before: Any, after: Any, _path: str = "$", _in_sv: bool = False) -> list[str]:
    """Differences other than the intended unit rewrite + added note.

    Empty list ⇒ the edit did exactly what it said it would.
    """
    problems: list[str] = []
    if isinstance(before, dict) and isinstance(after, dict):
        is_sv = _in_sv and "name" in before and "wave_source" in before
        for k in before:
            if k not in after:
                problems.append(f"{_path}.{k}: removed")
            elif is_sv and k == "unit":
                continue  # the intended rewrite; the value is checked below
            else:
                problems.extend(
                    diff_problems(before[k], after[k], f"{_path}.{k}", k == "state_variables")
                )
        for k in after:
            if k not in before and not (is_sv and k == "note"):
                problems.append(f"{_path}.{k}: unexpected added key")
        if is_sv and "note" not in before and "note" in after:
            if after["note"] != before.get("unit"):
                problems.append(f"{_path}.note: not the original unit prose")
            if after.get("unit") not in CLOSED_UNITS:
                problems.append(
                    f"{_path}.unit: {after.get('unit')!r} is not a closed-vocabulary unit"
                )
        elif is_sv and before.get("unit") != after.get("unit"):
            problems.append(f"{_path}.unit: rewritten without moving the prose to note")
    elif isinstance(before, list) and isinstance(after, list):
        if len(before) != len(after):
            problems.append(f"{_path}: length {len(before)} → {len(after)}")
        for i, (b, a) in enumerate(zip(before, after)):
            problems.extend(diff_problems(b, a, f"{_path}[{i}]", _in_sv))
    else:
        if before != after:
            problems.append(f"{_path}: {before!r} → {after!r}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="report, write nothing")
    ap.add_argument("--card", action="append", default=None,
                    help="limit to these card filenames (repeatable)")
    args = ap.parse_args()

    paths = sorted(CARDS_DIR.glob("*.yaml"))
    if args.card:
        wanted = {Path(c).name for c in args.card}
        paths = [p for p in paths if p.name in wanted]

    changes: list[Change] = []
    cards_touched = 0
    total_entries = 0
    unit_set = 0

    for path in paths:
        text = path.read_text(encoding="utf-8")
        nodes = yaml_edit.find_state_variable_nodes(text)
        total_entries += len(nodes)
        unit_set += sum(1 for n in nodes if isinstance(n.data.get("unit"), str))
        planned = plan(text, path.name)
        if not planned:
            continue
        cards_touched += 1
        changes.extend(c for _, c in planned)
        new_text = apply(text, planned)
        problems = diff_problems(yaml.safe_load(text), yaml.safe_load(new_text))
        if problems:
            print(f"REFUSED {path.name}: unintended difference(s):", file=sys.stderr)
            for p in problems[:10]:
                print(f"    {p}", file=sys.stderr)
            return 1
        if not args.dry_run:
            path.write_text(new_text, encoding="utf-8")

    contradictions = [c for c in changes if c.contradicts]
    same_scale = [c for c in changes if c.mismatched and not c.contradicts]
    print(f"cards scanned                 : {len(paths)}")
    print(f"state_variables[] entries     : {total_entries}")
    print(f"  ... with a unit set         : {unit_set}")
    print(f"  ... unit outside vocabulary : {len(changes)}")
    print(f"cards touched                 : {cards_touched}")
    print(f"  card-level entries          : {sum(1 for c in changes if c.where == 'card')}")
    print(f"  phase_snapshots entries     : {sum(1 for c in changes if c.where == 'snapshot')}")
    print(f"same-scale glosses (fraction ↔ normalized_index, not listed): {len(same_scale)}")
    print(f"CONTRADICTIONS (prose names a different scale): {len(contradictions)} "
          f"in {len({c.card for c in contradictions})} card(s)")
    for c in sorted(contradictions, key=lambda c: (c.card, c.name)):
        print(f"  {c.card} :: {c.name} ({c.where}) :: prose says {c.head_unit!r}, "
              f"dictionary says {c.new_unit!r}")
        print(f"      {c.prose[:140]}")
    if args.dry_run:
        print("\n(dry run — nothing written)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
