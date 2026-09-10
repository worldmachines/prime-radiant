#!/usr/bin/env python3
"""Derive ``schema.STATE_VARIABLE_DOMAINS`` from ``docs/DATA_DICTIONARY.md``.

`docs/DATA_DICTIONARY.md` §9.3 asks for a per-variable ``(unit, lo, hi)`` domain
next to the registry, and asks that it be *generated* from the dictionary rather
than hand-maintained so the two cannot drift. This script is that generator, and
`tests/test_state_variable_domains.py` re-runs it to assert the checked-in table
still equals what the dictionary says.

Usage
-----
    uv run python scripts/gen_state_variable_domains.py            # print the table
    uv run python scripts/gen_state_variable_domains.py --check    # exit 1 on drift
    uv run python scripts/gen_state_variable_domains.py --corpus   # scan the cards

Parsing rules (deliberately narrow — a rule that cannot read a Range yields NO
bound rather than a guessed one)
--------------------------------------------------------------------------------
* **Unit** is the first backticked token of the ``- **Unit**:`` bullet. Everything
  after it in that bullet is commentary about the raw observation.
* **Range** is read from the *declared* head of the ``- **Range**:`` bullet — the
  text before the first ``;``, ``:``, ``—``, ``(`` or sentence-ending ``. ``.
  Everything after those is the dictionary's commentary ("observed 0–10",
  "bounded in practice by...", "the corpus declares..."), which describes the
  corpus rather than bounding the variable, and must not become a hard bound.
* Within that head, in order:
  1. ``sign-centred``            -> no bounds (the sign is the diagnostic).
  2. ``{a, b}``                  -> no bounds (a non-numeric enum/bool domain).
  3. ``[lo, hi]`` / ``[lo, hi)`` -> those bounds; ``∞`` becomes an open bound,
     ``~`` and ``+`` are dropped, ``−``/``–`` are read as minus, and digit-group
     commas ("100,000") are stripped.
  4. ``integer LO–HI``           -> those bounds.
  5. ``≥ N`` / ``> N``           -> lower bound only.
  6. ``open`` + ``positive``     -> ``(0.0, None)``.
  7. anything else               -> no bounds, and the name is listed in
     :data:`UNBOUNDED_BY_PROSE` so the omission is visible rather than silent.
* Finally, if the Range bullet admits a **raw** observation alongside the stored
  index ("[0.0, 1.0] stored; raw counts must declare `normalization_range`"), the
  domain is the union of the two forms — floored at zero, open above — because
  both scales are genuinely on disk. Exactly two entries are written that way and
  both are `contested` for that reason.

The domains are a *superset* of current corpus usage by construction: this table
is meant to catch a future author typing 45 into a ``fraction``, not to relitigate
values already on disk. `--corpus` proves that.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
DICTIONARY_PATH = REPO_ROOT / "docs" / "DATA_DICTIONARY.md"
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant.schema import StateVariableUnit  # noqa: E402

Domain = tuple[StateVariableUnit, Optional[float], Optional[float]]

#: Names whose Range bullet states no machine-readable bound. Listed explicitly so
#: that a dictionary edit which *adds* a bound (or silently loses one) shows up as
#: a test failure rather than as a quietly missing constraint.
#:
#: ``eci`` is a z-score: the dictionary gives "σ-normalised (mean 0, sd 1)" and an
#: *observed* ≈[−2.5, +2.5], which is a description of the world, not a bound on
#: the variable. §9.3's illustrative row proposed [−3, +3]; the dictionary does
#: not say that, so nothing is written. See the discrepancy note in that section.
UNBOUNDED_BY_PROSE: frozenset[str] = frozenset({"eci"})

_ENTRY_RE = re.compile(r"^### `([a-z0-9_]+)`\s*$", re.MULTILINE)
_UNIT_RE = re.compile(r"^- \*\*Unit\*\*:\s*`([^`]+)`", re.MULTILINE)
_RANGE_RE = re.compile(r"^- \*\*Range\*\*:(.*?)(?=^- \*\*|\Z)", re.MULTILINE | re.DOTALL)

_INTERVAL_RE = re.compile(r"\[\s*([^,\[\]]+?)\s*,\s*([^,\[\]]+?)\s*[\]\)]")
_INT_SPAN_RE = re.compile(r"integer\s+(-?[\d,]+)\s*[–—-]\s*(-?[\d,]+)")
_GE_RE = re.compile(r"[≥>]=?\s*(-?[\d,.]+)")
_RAW_ALTERNATIVE_RE = re.compile(r"\braw\b", re.IGNORECASE)


def _num(tok: str) -> Optional[float]:
    """One interval endpoint -> float, or ``None`` for an open bound."""
    t = tok.strip().replace("~", "").replace(",", "").replace("+", "")
    t = t.replace("−", "-").replace("–", "-").replace("—", "-")
    if "∞" in t or t in {"", "-"}:
        return None
    try:
        return float(t)
    except ValueError:
        return None


def _declared_head(range_text: str) -> str:
    """The bullet's declared range, with the dictionary's commentary cut off."""
    head = " ".join(range_text.split())
    # "100,000" -> "100000", so a digit-group comma is not read as a separator.
    head = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", head)
    for delim in (";", ":", " — ", "(", ". "):
        idx = head.find(delim)
        if idx != -1:
            head = head[:idx]
    return head.strip()


def parse_range(range_text: str) -> tuple[Optional[float], Optional[float]]:
    lo, hi = _parse_declared(range_text)
    if _RAW_ALTERNATIVE_RE.search(range_text):
        # The bullet admits a RAW observation alongside the stored index
        # ("[0.0, 1.0] stored; raw counts must declare `normalization_range`";
        # "[0, ∞) raw; [0,1] normalized"). Both raw forms are counts, so the
        # domain is the union: bounded below at zero, open above. Exactly two
        # entries are written this way — excess_complexity_index and
        # push_fragmentation_count — and both are `contested` precisely because
        # the two scales coexist on disk. A closed [0,1] here would reject the
        # 31 raw-count entries already committed; see the §9.3 note in the D3
        # commit message.
        lo = 0.0 if lo is None else min(lo, 0.0)
        hi = None
    return lo, hi


def _parse_declared(range_text: str) -> tuple[Optional[float], Optional[float]]:
    head = _declared_head(range_text)
    low = head.lower()

    if "sign-centred" in low or "sign-centered" in low:
        return None, None
    if head.startswith("{"):
        return None, None

    m = _INTERVAL_RE.search(head)
    if m:
        return _num(m.group(1)), _num(m.group(2))

    m = _INT_SPAN_RE.search(low)
    if m:
        return _num(m.group(1)), _num(m.group(2))

    m = _GE_RE.search(head)
    if m:
        return _num(m.group(1)), None

    if "open" in low and "positive" in low:
        return 0.0, None

    return None, None


def parse_dictionary(path: Path = DICTIONARY_PATH) -> dict[str, Domain]:
    """``{registry name: (unit, lo, hi)}`` for every entry in the dictionary."""
    text = path.read_text(encoding="utf-8")
    matches = list(_ENTRY_RE.finditer(text))
    out: dict[str, Domain] = {}
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.start(): end]
        name = m.group(1)
        unit_m = _UNIT_RE.search(body)
        range_m = _RANGE_RE.search(body)
        if unit_m is None or range_m is None:  # pragma: no cover — the sync test
            raise ValueError(f"{name}: dictionary entry is missing Unit or Range")
        lo, hi = parse_range(range_m.group(1))
        out[name] = (parse_unit(name, unit_m.group(1)), lo, hi)
    return out


def parse_unit(name: str, token: str) -> StateVariableUnit:
    """The Unit bullet's token as a `StateVariableUnit`, or a hard failure.

    §9.2 closed the vocabulary, so a dictionary entry naming a thirteenth unit
    is a dictionary bug: it would put a value in the domain table that no card
    could ever legally carry.
    """
    try:
        return StateVariableUnit(token)
    except ValueError:
        raise ValueError(
            f"{name}: Unit '{token}' is not a StateVariableUnit member. The unit "
            f"vocabulary is closed (docs/DATA_DICTIONARY.md §9.2): "
            f"{', '.join(u.value for u in StateVariableUnit)}"
        ) from None


def render(domains: dict[str, Domain]) -> str:
    """The table as it appears in ``schema.py`` (source order = dictionary order)."""
    lines = [
        "STATE_VARIABLE_DOMAINS: dict[str, tuple[StateVariableUnit, "
        "Optional[float], Optional[float]]] = {"
    ]
    for name, (unit, lo, hi) in domains.items():
        lo_s = "None" if lo is None else repr(lo)
        hi_s = "None" if hi is None else repr(hi)
        lines.append(f'    "{name}": (StateVariableUnit.{unit.name}, {lo_s}, {hi_s}),')
    lines.append("}")
    return "\n".join(lines)


def _scan_corpus() -> int:
    """Report every card state-variable value outside its domain. 0 = clean."""
    import yaml

    domains = parse_dictionary()
    bad = 0
    for path in sorted(CARDS_DIR.glob("*.yaml")):
        card = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for sv in card.get("state_variables") or []:
            name, value = sv.get("name"), sv.get("value")
            dom = domains.get(name)
            if dom is None or isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            _unit, lo, hi = dom
            if (lo is not None and value < lo) or (hi is not None and value > hi):
                print(f"{path.name}: {name} = {value} outside [{lo}, {hi}]")
                bad += 1
    print(f"{bad} out-of-domain value(s)")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="compare with schema.STATE_VARIABLE_DOMAINS; exit 1 on drift")
    ap.add_argument("--corpus", action="store_true",
                    help="scan data/01_raw/cards for out-of-domain values")
    args = ap.parse_args()

    if args.corpus:
        return 1 if _scan_corpus() else 0

    domains = parse_dictionary()
    if args.check:
        from prime_radiant.schema import STATE_VARIABLE_DOMAINS

        if STATE_VARIABLE_DOMAINS == domains:
            print(f"in sync ({len(domains)} rows)")
            return 0
        for name in sorted(set(domains) | set(STATE_VARIABLE_DOMAINS)):
            a, b = domains.get(name), STATE_VARIABLE_DOMAINS.get(name)
            if a != b:
                print(f"{name}: dictionary {a} != schema {b}")
        return 1

    print(render(domains))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
