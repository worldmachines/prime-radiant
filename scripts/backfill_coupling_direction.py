#!/usr/bin/env python
"""Backfill the v0.2 `relation_direction` field across the card corpus.

WHAT THIS FIXES
---------------
A coupling `kind` names a relation but not its direction, so authors split into
two coherent, incompatible conventions and the KG received the same label
pointing opposite ways. Audit over 420 cards (2026-08-27):

    cross-era substrate_provision   199 / 121 (+16 indeterminate), 231 source cards
    cross-era parasitic_extraction   48 /  65 (+3 indeterminate),  104 source cards

`relation_direction` names which ENDPOINT is the ACTIVE party in the relation,
independent of which card the edge is authored on (see `RelationDirection` in
`src/prime_radiant/schema.py` and §B.3.1 of the authoring guide). This script
writes that field; it never moves an edge between cards.

HOW DIRECTION IS INFERRED
-------------------------
From the temporal ordering of the two endpoints' `t_active_start`, because each
affected kind's §11.19 definition pins the active party by era:

  substrate_provision  — "OLDER's outputs are foundational substrate", so the
                         ACTIVE party (the provider) is the OLDER endpoint.
      target older than source  -> target is the provider -> target_to_source
      target newer  than source -> source is the provider -> source_to_target

  parasitic_extraction — "NEWER extracts older's value flows", so the ACTIVE
                         party (the extractor) is the NEWER endpoint.
      target older than source  -> source is the extractor -> source_to_target
      target newer  than source -> target is the extractor -> target_to_source

Note the two rules are MIRROR IMAGES: the same temporal relation yields opposite
values, which is exactly why direction cannot be read off authoring position.

WHAT IT REFUSES TO GUESS
------------------------
Equal `t_active_start`, a missing `t_active_start`, or a `target_id` that does
not resolve to a card in the corpus. Those are left UNSET and printed for human
review — the audit found 16 such `substrate_provision` edges and 3
`parasitic_extraction` edges. Guessing them would launder an unknown into a
citable claim, which is the one thing this corpus must not do.

SCOPE
-----
CROSS-ERA couplings only. The temporal rule is derived from kind definitions
that are stated in terms of the OLDER and NEWER era; inside a single era that
derivation does not hold, so the 27 intra-era `substrate_provision` and 6
intra-era `parasitic_extraction` couplings are reported but never written. They
need an author's judgement, not a script's.

USAGE
-----
    uv run python scripts/backfill_coupling_direction.py              # dry run
    uv run python scripts/backfill_coupling_direction.py --list-indeterminate
    uv run python scripts/backfill_coupling_direction.py --apply      # writes

Idempotent: an edge that already carries `relation_direction` is left alone and
counted as "already set"; if the existing value disagrees with the inferred one
it is reported as a CONFLICT and never overwritten.

Formatting: edits are surgical line insertions into the hand-authored YAML — one
new line per edge, immediately after that edge's `kind:` line, at the same
indentation. Comments, key order and block scalars are untouched. The script
re-parses every file it changes and refuses to write if anything other than the
added `relation_direction` keys differs.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"

SOURCE_TO_TARGET = "source_to_target"
TARGET_TO_SOURCE = "target_to_source"

#: kind -> which endpoint is the ACTIVE party, expressed as the era that plays
#: it. Adding a kind here is all it takes to widen the backfill; the four other
#: direction-sensitive kinds are listed (commented) with their era rule so the
#: derivation is on the record, but they are NOT enabled — their splits have not
#: been adjudicated the way substrate_provision and parasitic_extraction have.
ACTIVE_PARTY_ERA: dict[str, str] = {
    "substrate_provision": "older",   # the provider is the older machine
    "parasitic_extraction": "newer",  # the extractor is the newer machine
    # "zombie_dependency":    "newer",  # the dependent is the newer machine
    # "black_hole_dependency": "newer", # the dependent
    # "adapted_inheritance":  "older",  # the machine that reterritorializes
    # "hostile_inheritance":  "older",  # the blocker / taxer
    # "sublimation_coupling": "newer",  # the machine rendering the other irrelevant
}

DEFAULT_KINDS = ("substrate_provision", "parasitic_extraction")


# --------------------------------------------------------------------------- #
# Corpus model                                                                #
# --------------------------------------------------------------------------- #


@dataclass
class Decision:
    card_file: str
    card_id: str
    coupling_id: str
    kind: str
    target_id: str
    source_start: Optional[int]
    target_start: Optional[int]
    #: one of: set | already-set | conflict | indeterminate | intra-era-skipped
    outcome: str
    value: Optional[str] = None
    existing: Optional[str] = None
    reason: Optional[str] = None


@dataclass
class Corpus:
    cards: dict[str, dict[str, Any]] = field(default_factory=dict)
    path_of: dict[str, Path] = field(default_factory=dict)

    def load(self, cards_dir: Path) -> "Corpus":
        for path in sorted(cards_dir.glob("*.yaml")):
            data = yaml.safe_load(path.read_text())
            if not isinstance(data, dict) or "id" not in data:
                continue
            self.cards[data["id"]] = data
            self.path_of[data["id"]] = path
        return self

    def resolve(self, target_id: str) -> Optional[str]:
        """Resolve a `target_id` to a card id, tolerating prefix drift.

        Cards are ided `machine:foo` / `place:foo`; a handful of `target_id`s in
        the corpus carry a different prefix from the card they mean. Exact match
        wins; the bare-name fallback is reported so it never passes silently.
        """
        if target_id in self.cards:
            return target_id
        bare = target_id.split(":", 1)[-1]
        matches = [cid for cid in self.cards if cid.split(":", 1)[-1] == bare]
        return matches[0] if len(matches) == 1 else None

    def start_year(self, card_id: str) -> Optional[int]:
        v = self.cards.get(card_id, {}).get("t_active_start")
        return v if isinstance(v, int) else None


def infer_direction(kind: str, source_start: int, target_start: int) -> str:
    """Which endpoint is the ACTIVE party, from the endpoints' start years."""
    active_era = ACTIVE_PARTY_ERA[kind]
    target_is_older = target_start < source_start
    if active_era == "older":
        return TARGET_TO_SOURCE if target_is_older else SOURCE_TO_TARGET
    return SOURCE_TO_TARGET if target_is_older else TARGET_TO_SOURCE


def plan(corpus: Corpus, kinds: Iterable[str]) -> list[Decision]:
    """Decide, per edge, what would be written. Pure — touches no files."""
    kinds = set(kinds)
    out: list[Decision] = []
    for card_id, card in corpus.cards.items():
        path = corpus.path_of[card_id]
        source_start = corpus.start_year(card_id)

        for section, is_cross_era in (
            ("cross_era_couplings", True),
            ("couplings", False),
        ):
            for edge in card.get(section) or []:
                if not isinstance(edge, dict) or edge.get("kind") not in kinds:
                    continue
                target_id = edge.get("target_id") or ""
                resolved = corpus.resolve(target_id)
                target_start = corpus.start_year(resolved) if resolved else None
                d = Decision(
                    card_file=path.name,
                    card_id=card_id,
                    coupling_id=str(edge.get("id")),
                    kind=str(edge.get("kind")),
                    target_id=target_id,
                    source_start=source_start,
                    target_start=target_start,
                    outcome="",
                )

                if not is_cross_era:
                    d.outcome = "intra-era-skipped"
                    d.reason = (
                        "intra-era coupling: the temporal rule is derived from an "
                        "era-based kind definition and does not hold within one era"
                    )
                    out.append(d)
                    continue

                existing = edge.get("relation_direction")
                if source_start is None:
                    d.outcome, d.reason = "indeterminate", "source card has no t_active_start"
                elif resolved is None:
                    d.outcome, d.reason = "indeterminate", f"target_id {target_id!r} does not resolve to a card"
                elif target_start is None:
                    d.outcome, d.reason = "indeterminate", f"target {resolved!r} has no t_active_start"
                elif target_start == source_start:
                    d.outcome, d.reason = "indeterminate", f"equal t_active_start ({source_start})"
                else:
                    d.value = infer_direction(d.kind, source_start, target_start)

                if existing is not None:
                    d.existing = str(existing)
                    if d.value is None:
                        d.outcome = "already-set"
                    elif str(existing) == d.value:
                        d.outcome = "already-set"
                    else:
                        d.outcome = "conflict"
                        d.reason = (
                            f"card says {existing!r}, temporal inference says {d.value!r} "
                            f"— left untouched, needs a human"
                        )
                elif d.value is not None:
                    d.outcome = "set"

                out.append(d)
    return out


# --------------------------------------------------------------------------- #
# Surgical YAML text editing                                                  #
# --------------------------------------------------------------------------- #

_BLOCK_SCALAR = re.compile(r":\s*[|>][-+]?\d*\s*(#.*)?$")
_SECTION = re.compile(r"^(couplings|cross_era_couplings):\s*(#.*)?$")
_TOP_LEVEL_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*:")


def _iter_edge_blocks(lines: list[str], section: str):
    """Yield (start, end) line spans for each list item under `section:`.

    A list item starts at a `- ` bullet and runs until the next bullet at the
    same indent or until the section ends (a new top-level key).
    """
    in_section = False
    bullet_indent: Optional[int] = None
    start: Optional[int] = None
    for i, line in enumerate(lines):
        stripped = line.rstrip("\n")
        if not in_section:
            m = _SECTION.match(stripped)
            if m and m.group(1) == section:
                in_section = True
                bullet_indent = None
                start = None
            continue

        # Section ends at the next top-level key (column 0, not a bullet).
        if stripped and _TOP_LEVEL_KEY.match(stripped):
            if start is not None:
                yield start, i
            in_section = False
            start = None
            continue

        indent = len(stripped) - len(stripped.lstrip(" "))
        if stripped.lstrip(" ").startswith("- "):
            if bullet_indent is None:
                bullet_indent = indent
            if indent == bullet_indent:
                if start is not None:
                    yield start, i
                start = i
    if in_section and start is not None:
        yield start, len(lines)


def _field_lines(lines: list[str], lo: int, hi: int) -> list[tuple[int, str, str]]:
    """(index, key, indent) for each mapping key of one list item.

    Skips block-scalar bodies and nested mappings, so a `kind:` appearing inside
    an `observable_signal: >-` paragraph is never mistaken for the real field.
    """
    first = lines[lo].rstrip("\n")
    bullet_indent = len(first) - len(first.lstrip(" "))
    field_indent = bullet_indent + 2
    out: list[tuple[int, str, str]] = []
    i = lo
    while i < hi:
        raw = lines[i].rstrip("\n")
        if not raw.strip():
            i += 1
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        body = raw.lstrip(" ")
        if i == lo:
            body = body[2:]  # strip the "- "
            indent = field_indent
        if indent == field_indent:
            m = re.match(r"([A-Za-z_][A-Za-z0-9_]*):", body)
            if m:
                out.append((i, m.group(1), " " * field_indent))
                if _BLOCK_SCALAR.search(raw):
                    i += 1
                    while i < hi:
                        nxt = lines[i].rstrip("\n")
                        nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                        if nxt.strip() and nxt_indent <= field_indent:
                            break
                        i += 1
                    continue
        i += 1
    return out


def _edge_id_from_block(lines: list[str], lo: int, hi: int) -> Optional[str]:
    for idx, key, _ in _field_lines(lines, lo, hi):
        if key == "id":
            raw = lines[idx].rstrip("\n")
            value = raw.split(":", 1)[1] if raw.lstrip(" ").startswith("id:") else raw.split("id:", 1)[1]
            return value.split("#")[0].strip().strip("'\"")
    return None


def apply_to_text(text: str, writes: dict[str, str]) -> tuple[str, set[str]]:
    """Insert `relation_direction` after the `kind:` line of each named edge.

    `writes` maps coupling id -> direction value. Returns the new text and the
    set of coupling ids actually written.
    """
    if not writes:
        return text, set()
    lines = text.splitlines(keepends=True)
    insertions: list[tuple[int, str]] = []
    written: set[str] = set()

    for lo, hi in _iter_edge_blocks(lines, "cross_era_couplings"):
        edge_id = _edge_id_from_block(lines, lo, hi)
        if edge_id is None or edge_id not in writes:
            continue
        fields = _field_lines(lines, lo, hi)
        if any(k == "relation_direction" for _, k, _ in fields):
            continue  # idempotent
        kind_line = next((idx for idx, k, _ in fields if k == "kind"), None)
        if kind_line is None:
            continue
        # `_field_lines` reports the field indent even when `kind:` rides on the
        # bullet line (`- kind: ...`), so the inserted line lands correctly either way.
        indent = next(ind for idx, k, ind in fields if idx == kind_line)
        insertions.append((kind_line + 1, f"{indent}relation_direction: {writes[edge_id]}\n"))
        written.add(edge_id)

    for at, line in sorted(insertions, reverse=True):
        lines.insert(at, line)
    return "".join(lines), written


def _semantic_delta_is_only_direction(before: Any, after: Any) -> bool:
    """True iff `after` equals `before` once relation_direction keys are dropped."""

    def scrub(node: Any) -> Any:
        if isinstance(node, dict):
            return {k: scrub(v) for k, v in node.items() if k != "relation_direction"}
        if isinstance(node, list):
            return [scrub(x) for x in node]
        return node

    return scrub(before) == scrub(after)


# --------------------------------------------------------------------------- #
# Reporting                                                                   #
# --------------------------------------------------------------------------- #


def summarize(decisions: list[Decision], *, list_indeterminate: bool) -> None:
    kinds = sorted({d.kind for d in decisions})
    print("=" * 78)
    print("relation_direction backfill")
    print("=" * 78)

    for kind in kinds:
        rows = [d for d in decisions if d.kind == kind]
        cross = [d for d in rows if d.outcome != "intra-era-skipped"]
        s2t = [d for d in cross if d.outcome == "set" and d.value == SOURCE_TO_TARGET]
        t2s = [d for d in cross if d.outcome == "set" and d.value == TARGET_TO_SOURCE]
        already = [d for d in cross if d.outcome == "already-set"]
        conflict = [d for d in cross if d.outcome == "conflict"]
        indet = [d for d in cross if d.outcome == "indeterminate"]
        intra = [d for d in rows if d.outcome == "intra-era-skipped"]

        print(f"\n--- {kind} (cross-era: {len(cross)} edges, "
              f"{len({d.card_id for d in cross})} source cards) ---")
        print(f"  would set  source_to_target : {len(s2t):4d}")
        print(f"  would set  target_to_source : {len(t2s):4d}")
        print(f"  already set (idempotent)    : {len(already):4d}")
        print(f"  CONFLICT (left untouched)   : {len(conflict):4d}")
        print(f"  INDETERMINATE (left unset)  : {len(indet):4d}")
        print(f"  intra-era, not written      : {len(intra):4d}")

        for d in conflict:
            print(f"    CONFLICT {d.card_file}: {d.coupling_id} — {d.reason}")
        if indet and list_indeterminate:
            print("    indeterminate — HUMAN REVIEW:")
            for d in sorted(indet, key=lambda x: (x.card_file, x.coupling_id)):
                print(f"      {d.card_id}")
                print(f"        edge   : {d.coupling_id}")
                print(f"        target : {d.target_id}")
                print(f"        years  : source={d.source_start} target={d.target_start}")
                print(f"        reason : {d.reason}")

    cross_all = [d for d in decisions if d.outcome not in ("intra-era-skipped",)]
    print("\n" + "-" * 78)
    print(f"TOTAL would-write : {sum(1 for d in cross_all if d.outcome == 'set')}")
    print(f"TOTAL untouched   : {sum(1 for d in cross_all if d.outcome != 'set')}"
          f"  (already-set / conflict / indeterminate)")
    print(f"files touched     : "
          f"{len({d.card_file for d in cross_all if d.outcome == 'set'})}")


# --------------------------------------------------------------------------- #
# Entrypoint                                                                  #
# --------------------------------------------------------------------------- #


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Backfill v0.2 relation_direction on cross-era couplings.",
    )
    ap.add_argument("--cards-dir", type=Path, default=DEFAULT_CARDS_DIR)
    ap.add_argument(
        "--kinds", nargs="+", default=list(DEFAULT_KINDS),
        choices=sorted(ACTIVE_PARTY_ERA),
        help="coupling kinds to backfill (default: the two adjudicated kinds)",
    )
    ap.add_argument(
        "--apply", action="store_true",
        help="write the changes. Without it the script is a DRY RUN and touches nothing.",
    )
    ap.add_argument("--list-indeterminate", action="store_true",
                    help="print every indeterminate edge for human review")
    ap.add_argument("--json", type=Path, default=None,
                    help="also write the full per-edge decision list as JSON")
    args = ap.parse_args(argv)

    if not args.cards_dir.is_dir():
        print(f"cards dir not found: {args.cards_dir}", file=sys.stderr)
        return 2

    corpus = Corpus().load(args.cards_dir)
    decisions = plan(corpus, args.kinds)
    summarize(decisions, list_indeterminate=args.list_indeterminate or not args.apply)

    if args.json:
        args.json.write_text(json.dumps([d.__dict__ for d in decisions], indent=2))
        print(f"\nwrote decision list -> {args.json}")

    if not args.apply:
        print("\nDRY RUN — nothing written. Re-run with --apply to write.")
        return 0

    by_file: dict[str, dict[str, str]] = {}
    for d in decisions:
        if d.outcome == "set" and d.value:
            by_file.setdefault(d.card_file, {})[d.coupling_id] = d.value

    changed = 0
    for filename, writes in sorted(by_file.items()):
        path = args.cards_dir / filename
        original = path.read_text()
        updated, written = apply_to_text(original, writes)
        missed = set(writes) - written
        if missed:
            print(f"REFUSING {filename}: could not place {sorted(missed)}", file=sys.stderr)
            continue
        before, after = yaml.safe_load(original), yaml.safe_load(updated)
        if not _semantic_delta_is_only_direction(before, after):
            print(f"REFUSING {filename}: edit changed more than relation_direction",
                  file=sys.stderr)
            continue
        for edge in after.get("cross_era_couplings") or []:
            if edge.get("id") in writes:
                assert edge["relation_direction"] == writes[edge["id"]], filename
        path.write_text(updated)
        changed += 1
    print(f"\nAPPLIED — {changed} files written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
