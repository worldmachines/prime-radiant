#!/usr/bin/env python
"""Corpus gate — the structural checks every card must pass.

Usage::

    uv run python scripts/gate_cards.py card-id [card-id ...]   # gate named cards
    uv run python scripts/gate_cards.py --all                    # gate every card
    uv run python scripts/gate_cards.py --all --json             # machine-readable
    uv run python scripts/gate_cards.py --all --write-baseline   # re-snapshot known failures

Card ids may be bare file stems (``amsterdam-bourse-1602``), prefixed ids
(``machine:amsterdam-bourse-1602``) or paths (``data/01_raw/cards/x.yaml``);
all three resolve to the same card. NOTE: zsh does not word-split an unquoted
``$VAR``, so pass ids as explicit separate arguments.

Promoted from the session-3.v root-level ``gate_3v.py`` on 2026-08-27. Reworked
by WS-P2 (2026-09-08, ``docs/PLAN_PROVENANCE_AND_GRAPH.md`` §3) so that it can
run corpus-wide in CI and per-card in the pre-commit hook:

* **Family-(2) exemption** (check 3). The empty-window scan now skips the
  inheritance / succession / descent / template family — see
  :data:`INHERITANCE_FAMILY_KINDS` and :func:`is_inheritance_family`, which
  mirror the comment block above ``class Coupling`` in
  ``src/prime_radiant/schema.py``. Before the exemption a corpus-wide run
  reported 126 EMPTY WINDOW hard failures (140 edges once intra-era windows are
  scanned too — see next bullet); after it, zero.
* **Intra-era windows are actually scanned.** The 3.v gate read
  ``coupling.t_from``, an attribute ``Coupling`` does not have, so checks 2–3
  were silently dead for every intra-era edge. They now read
  ``temporal_window[0]`` like the cross-era branch.
* **Baseline / ratchet.** ``scripts/gate_cards_baseline.json`` lists the hard
  failures that pre-date the gate (the 351 legacy cards without a ``DISTINCT
  FROM`` banner, 29 era-boundary intra-era couplings, one malformed Tensions
  block). A failure whose exact message is in the baseline is *waived* —
  reported, not fatal — so CI is green today and turns red on any NEW defect.
  Entries that stop failing are reported as stale; ``--write-baseline``
  re-snapshots. The file must only ever shrink; add to it only by an explicit
  user decision. ``--no-baseline`` shows the raw picture.
* ``--all``, ``--json``, and an importable :func:`run_gate` used by
  ``scripts/precommit_check_cards.py`` and ``tests/test_gate_cards.py``.
* YAML is parsed with the libyaml ``CSafeLoader`` when present: the pure-Python
  loader took ~14 s over 420 cards, the C loader ~1.7 s. That is the whole
  difference between a hook people run and a hook people ``--no-verify``.

Checks per card:
  1. Pydantic round-trip (``Machine(**yaml)``)
  2. §8.1 arrow-of-time BOTH directions (window start >= both endpoints'
     ``t_active_start``)
  3. Empty-window scan, TWO-SIDED: window start must be <= the target's
     ``t_active_end`` AND <= the source card's own ``t_active_end`` (nulls
     open). **Skipped for the inheritance family** — for those kinds the window
     marks the moment of inheriting and may legitimately postdate either end.
  4. §12.1.6 both directions (cross-era target ``parent_machine`` must differ;
     intra-era coupling target ``parent_machine`` must match)
  5. cross-era ``kind`` + ``path_type`` present
  6. §B.3 density: DM >= 1 on-disk cross-era to MM, LM >= 3 on-disk cross-era
  7. motor / regime era rules
  8. Tensions heading grammar (2–4 entries, closed kind enum, all 5 fields)
  9. ``DISTINCT FROM`` banner in ``description``
 10. dangling target ids (soft)
 11. snapshot ``year_range`` end <= ``t_active_end``
 12. empty ``cross_era_couplings`` with arithmetically eligible targets (soft)
Then ``validate_card_collection`` over the whole corpus.

WS-P3 will replace the allowlist in this file with a per-kind Allen-interval
table; until then this file is the only place the family-(2) membership is
executable.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional

import yaml

warnings.filterwarnings("ignore")

from prime_radiant.schema import Machine  # noqa: E402
from prime_radiant.validators import validate_card_collection  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"
DEFAULT_BASELINE = REPO_ROOT / "scripts" / "gate_cards_baseline.json"

# libyaml's C loader is ~8x faster than the pure-Python one on this corpus.
_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

TENSION_KINDS = frozenset(
    {
        "zombie_load_bearing",
        "telos_flow_contradiction",
        "coupling_divergence",
        "legitimacy_debt",
        "heretic_incubation",
    }
)
TENSION_PHASES = frozenset({"latent", "loading", "rupturing", "resolved"})
TENSION_FIELDS = ("counterparty:", "claim:", "rupture_signal:", "phase:")

# --------------------------------------------------------------------------- #
# Family (2): inheritance / succession / descent / template kinds             #
# --------------------------------------------------------------------------- #
# This is the executable form of the comment block above ``class Coupling`` in
# src/prime_radiant/schema.py (family (1) vs family (2), sub-families (2a) and
# (2b)). Do NOT edit schema.py to export it — WS-P1 owns that file — and do NOT
# widen the empty-window check by testing name spelling alone: the 2026-08-27
# sweep did exactly that and deleted three real edges (`modeled_on`,
# `tool_set_evolution_of`, `instance_of`), which is why sub-family (2b) exists.
#
# For every kind here the temporal window marks THE MOMENT the inheriting,
# modelling, or classing happened — not a co-liveness period — so its start may
# legitimately postdate the target's `t_active_end` (a 2011 assembly claiming
# descent from a state that ended 1799) AND the source's own `t_active_end`
# (the edge authored on the dead ancestor, pointing at the heir: Antwerp
# 1500–1568 → Amsterdam Bourse, window 1602). Both sides are therefore exempt.
#
# Membership is deliberately a closed allowlist plus the (2a) name-token rule
# the schema itself states. The corpus also carries rarer name-invisible
# template/lineage kinds (`template_for`, `model_for`, `precursor_of`,
# `draws_template_from`, `early_model_from`, ...); none of them currently
# trips check 3, so they are left for WS-P3's per-kind Allen-interval table
# rather than guessed at here. `precedes` stays in family (1) per the schema —
# HANDOFF_2026-08-27 "Open items" #1 argues it is really (2b); that is a corpus
# convention decision, not a gate decision.
INHERITANCE_FAMILY_KINDS: frozenset[str] = frozenset(
    {
        # (2a) — name carries inherit / descend / succeed / successor
        "adapted_inheritance",
        "hostile_inheritance",
        "template_inheritance",
        "weak_inheritance",
        "descends_from",
        "succeeded_by",
        "successor_to_in_spirit",
        "succeeds_in_practice",
        # (2b) — name-invisible template / membership / lineage kinds
        "modeled_on",
        "modelled_on",  # British spelling of the same relation, present in the corpus
        "tool_set_evolution_of",
        "instance_of",
    }
)
_INHERITANCE_NAME_TOKENS = ("inherit", "descend", "succeed", "successor")


def is_inheritance_family(kind: object) -> bool:
    """True if ``kind`` belongs to family (2) and is exempt from check 3.

    Allowlist first, then the (2a) token rule from the schema block. Pass the
    kind as authored (str or StrEnum); the comparison is on its string value.
    """
    k = str(getattr(kind, "value", kind)).strip()
    if k in INHERITANCE_FAMILY_KINDS:
        return True
    lk = k.lower()
    return any(tok in lk for tok in _INHERITANCE_NAME_TOKENS)


# --------------------------------------------------------------------------- #
# Loading                                                                     #
# --------------------------------------------------------------------------- #


def card_stem(ref: str) -> str:
    """Normalise a card reference to its file stem.

    ``data/01_raw/cards/x.yaml`` → ``x``; ``machine:x`` → ``x``; ``x`` → ``x``.
    """
    s = ref.strip()
    if s.endswith((".yaml", ".yml")):
        s = Path(s).stem
    if ":" in s and "/" not in s:
        s = s.split(":", 1)[1]
    return s


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return yaml.load(fh, Loader=_YAML_LOADER)


@dataclass
class Corpus:
    """Every parseable card in ``cards_dir`` plus the ones that failed to load."""

    index: dict[str, Machine]  # by full id (machine:x, place:x, ...)
    by_stem: dict[str, Machine]  # by file stem
    load_errors: dict[str, str]  # stem -> error text


def load_all(cards_dir: Path = CARDS_DIR) -> Corpus:
    index: dict[str, Machine] = {}
    by_stem: dict[str, Machine] = {}
    errors: dict[str, str] = {}
    # Pydantic emits a MachineCardWarning per soft schema signal (missing
    # relation_direction, Castells convention, ...); thousands over the corpus.
    # The gate reports its own findings; silence those here so the hook and the
    # tests stay readable. (pytest resets the module-level filter per test.)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for p in sorted(Path(cards_dir).glob("*.yaml")):
            try:
                m = Machine(**load_yaml(p))
            except Exception as e:  # noqa: BLE001 — every failure is a gate finding
                errors[p.stem] = f"{type(e).__name__}: {e}"
                continue
            index[m.id] = m
            by_stem[p.stem] = m
    return Corpus(index=index, by_stem=by_stem, load_errors=errors)


# --------------------------------------------------------------------------- #
# Per-card checks                                                             #
# --------------------------------------------------------------------------- #


def _start(m: Machine) -> Optional[int]:
    return m.t_active_start


def _end(m: Machine) -> Optional[int]:
    return m.t_active_end


def check_tensions(cid: str, desc: str) -> list[str]:
    """Check 8 — the ``## Tensions`` heading grammar. Returns hard failures."""
    hard: list[str] = []
    if "## Tensions" not in desc:
        return [f"{cid}: no '## Tensions' heading"]
    body = desc.split("## Tensions", 1)[1]
    entries = re.findall(r"^\s*-\s*kind:\s*(\S+)", body, re.M)
    if not (2 <= len(entries) <= 4):
        hard.append(f"{cid}: Tensions has {len(entries)} entries (want 2-4)")
    for k in entries:
        if k.strip() not in TENSION_KINDS:
            hard.append(f"{cid}: bad tension kind '{k}'")
    for fld in TENSION_FIELDS:
        n = len(re.findall(rf"^\s*{re.escape(fld)}", body, re.M))
        if n < len(entries):
            hard.append(f"{cid}: Tensions missing '{fld}' ({n} of {len(entries)})")
    for ph in re.findall(r"^\s*phase:\s*(\S+)", body, re.M):
        if ph.strip() not in TENSION_PHASES:
            hard.append(f"{cid}: bad tension phase '{ph}'")
    return hard


def _window_checks(
    cid: str, m: Machine, t: Machine, kind: object, t0: int, label: str
) -> list[str]:
    """Checks 2 + 3 for one edge. ``label`` is 'coupling t_from' or 'cross-era window'."""
    hard: list[str] = []
    # Check 2 — §8.1 arrow of time, both endpoints. Applies to every kind: you
    # cannot inherit from, or interact with, a machine before it exists.
    if _start(m) is not None and t0 < _start(m):
        hard.append(f"{cid}: §8.1 {label} {t0} < own start {_start(m)}")
    if _start(t) is not None and t0 < _start(t):
        hard.append(f"{cid}: §8.1 {label} {t0} < target {t.id} start {_start(t)}")
    # Check 3 — empty window, two-sided. Family (2) is exempt on BOTH sides.
    if is_inheritance_family(kind):
        return hard
    short = label.replace(" t_from", "").replace(" window", "")
    if _end(t) is not None and t0 > _end(t):
        hard.append(f"{cid}: EMPTY WINDOW {short} {t0} > target {t.id} end {_end(t)}")
    if _end(m) is not None and t0 > _end(m):
        hard.append(
            f"{cid}: EMPTY WINDOW {short} {t0} > OWN t_active_end {_end(m)} "
            f"(target {t.id} starts {_start(t)})"
        )
    return hard


def _eligible_cross_era_targets(m: Machine, index: dict[str, Machine]) -> list[str]:
    pm = str(m.parent_machine)
    eligible: list[str] = []
    for t in index.values():
        if t.id == m.id or str(t.parent_machine) == pm:
            continue
        lo_candidates = [x for x in (_start(m), _start(t)) if x is not None]
        if not lo_candidates:
            continue
        lo = max(lo_candidates)
        his = [x for x in (_end(m), _end(t)) if x is not None]
        hi = min(his) if his else None
        if hi is None or lo <= hi:
            eligible.append(t.id)
    return eligible


def gate_card(m: Machine, index: dict[str, Machine]) -> tuple[list[str], list[str]]:
    """Run checks 2–12 on one already-round-tripped card. Returns (hard, soft)."""
    hard: list[str] = []
    soft: list[str] = []
    cid = m.id
    pm = str(m.parent_machine)

    # Check 7 — era rules
    if pm == "LM" and m.motor is not None:
        hard.append(f"{cid}: LM card must have motor=null (got {m.motor})")
    if pm == "MM" and m.motor is not None and str(m.motor) != "pull":
        soft.append(f"{cid}: MM motor={m.motor} (usual is pull)")

    # Checks 8 + 9 — tensions grammar and banner
    desc = m.description or ""
    hard.extend(check_tensions(cid, desc))
    if "DISTINCT FROM" not in desc:
        hard.append(f"{cid}: missing DISTINCT FROM banner")

    # Intra-era couplings — checks 2, 3, 4, 10
    for c in m.couplings or []:
        t = index.get(c.target_id)
        if t is None:
            soft.append(f"{cid}: dangling coupling target {c.target_id}")
            continue
        if str(t.parent_machine) != pm:
            hard.append(
                f"{cid}: intra-era coupling to {c.target_id} "
                f"(parent {t.parent_machine} != {pm}) -> must be cross_era"
            )
        tw = c.temporal_window
        if tw and tw[0] is not None:
            hard.extend(_window_checks(cid, m, t, c.kind, tw[0], "coupling t_from"))

    # Cross-era couplings — checks 2, 3, 4, 5, 10, 12 and §12.1.7
    cec = m.cross_era_couplings or []
    if not cec:
        # cross_era_couplings: [] is legal for an MM card, but the Grand Canal
        # card (2026-08-27) justified its empty list by asserting in prose that
        # NO eligible target existed, which was false. The gate cannot read
        # prose; it CAN compute eligibility and demand per-candidate
        # justification instead of a blanket arithmetic claim.
        eligible = _eligible_cross_era_targets(m, index)
        if eligible:
            shown = ", ".join(sorted(eligible)[:6])
            more = f" (+{len(eligible) - 6} more)" if len(eligible) > 6 else ""
            soft.append(
                f"{cid}: cross_era_couplings is EMPTY but {len(eligible)} target(s) are "
                f"arithmetically eligible -- {shown}{more}. Legal for MM, but the card "
                f"must justify the empty list per-candidate in a DECLINED CROSS-ERA "
                f"COUPLINGS paragraph, NOT by claiming no window exists."
            )
    for c in cec:
        if not c.kind:
            hard.append(f"{cid}: cross-era coupling to {c.target_id} missing kind")
        if not c.path_type:
            hard.append(f"{cid}: cross-era coupling to {c.target_id} missing path_type")
        t = index.get(c.target_id)
        if t is None:
            soft.append(f"{cid}: dangling cross-era target {c.target_id}")
            continue
        if str(t.parent_machine) == pm:
            hard.append(f"{cid}: §12.1.6 cross-era coupling to {c.target_id} SAME parent {pm}")
        tw = c.temporal_window
        if tw and tw[0] is not None:
            hard.extend(_window_checks(cid, m, t, c.kind, tw[0], "cross-era window"))
        if c.confidence is not None and c.confidence < 0.5:
            flag = str(c.canon_flag)
            if "EXTRAP" not in flag:
                hard.append(f"{cid}: cross-era conf<0.5 but canon_flag={flag}")

    # Check 6 — §B.3 density
    onmm = sum(
        1
        for c in cec
        if index.get(c.target_id) and str(index[c.target_id].parent_machine) == "MM"
    )
    if pm == "DM" and onmm < 1:
        hard.append(f"{cid}: DM card needs >=1 on-disk cross-era coupling to MM (has {onmm})")
    ondisk = sum(1 for c in cec if index.get(c.target_id))
    if pm == "LM" and ondisk < 3:
        hard.append(f"{cid}: LM card needs >=3 on-disk cross-era couplings (has {ondisk})")

    # Check 11 — snapshots inside the lifespan
    for s in m.phase_snapshots or []:
        yr = s.year_range
        if yr and _end(m) is not None and yr[1] is not None and yr[1] > _end(m):
            hard.append(f"{cid}: snapshot year_range end {yr[1]} > t_active_end {_end(m)}")

    return hard, soft


# --------------------------------------------------------------------------- #
# Baseline (ratchet)                                                          #
# --------------------------------------------------------------------------- #


def load_baseline(path: Optional[Path]) -> set[str]:
    """Return the waived hard-failure messages, or an empty set if no file."""
    if path is None or not Path(path).exists():
        return set()
    with Path(path).open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return set(data.get("hard", []))


def write_baseline(path: Path, hard: Iterable[str], corpus_cards: int) -> None:
    payload = {
        "_comment": (
            "Hard gate failures that pre-date scripts/gate_cards.py running in CI. "
            "Each exact message here is WAIVED (reported, not fatal). This file may "
            "only shrink: regenerate with `--write-baseline` after fixing cards, never "
            "to hide a new defect. See docs/CI.md."
        ),
        "corpus_cards": corpus_cards,
        "hard": sorted(set(hard)),
    }
    with Path(path).open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


# --------------------------------------------------------------------------- #
# Orchestration                                                               #
# --------------------------------------------------------------------------- #


@dataclass
class GateReport:
    corpus_cards: int
    targets: list[str]
    hard: list[str] = field(default_factory=list)  # fatal (not waived)
    waived: list[str] = field(default_factory=list)  # in baseline
    soft: list[str] = field(default_factory=list)
    stale_baseline: list[str] = field(default_factory=list)
    round_trip_ok: list[str] = field(default_factory=list)
    collection_error: Optional[str] = None

    @property
    def collection_ok(self) -> bool:
        return self.collection_error is None

    @property
    def ok(self) -> bool:
        return not self.hard and self.collection_ok

    @property
    def exit_code(self) -> int:
        return 0 if self.ok else 1

    def to_dict(self) -> dict:
        return {
            "corpus_cards": self.corpus_cards,
            "targets": list(self.targets),
            "round_trip_ok": list(self.round_trip_ok),
            "hard": list(self.hard),
            "waived": list(self.waived),
            "soft": list(self.soft),
            "stale_baseline": list(self.stale_baseline),
            "collection": "PASS" if self.collection_ok else f"FAIL: {self.collection_error}",
            "ok": self.ok,
            "exit_code": self.exit_code,
        }


def run_gate(
    targets: Iterable[str],
    *,
    cards_dir: Path = CARDS_DIR,
    all_cards: bool = False,
    baseline: Optional[set[str]] = None,
    corpus: Optional[Corpus] = None,
) -> GateReport:
    """Gate ``targets`` (card refs) or, with ``all_cards``, every card on disk.

    ``baseline`` is the set of waived hard messages; pass ``None`` or an empty
    set for the raw picture. A pre-loaded ``corpus`` can be supplied by callers
    that gate repeatedly (tests, the hook) to avoid re-parsing 420 files.
    """
    corpus = corpus or load_all(cards_dir)
    index = corpus.index
    baseline = set(baseline or ())

    if all_cards:
        stems = sorted(set(corpus.by_stem) | set(corpus.load_errors))
    else:
        stems = [card_stem(t) for t in targets]

    report = GateReport(corpus_cards=len(index), targets=stems)
    raw_hard: list[str] = []
    for stem in stems:
        if stem in corpus.load_errors:
            raw_hard.append(f"{stem}: round-trip FAIL {corpus.load_errors[stem]}")
            continue
        m = corpus.by_stem.get(stem)
        if m is None:
            raw_hard.append(f"{stem}: FILE MISSING")
            continue
        report.round_trip_ok.append(m.id)
        h, s = gate_card(m, index)
        raw_hard.extend(h)
        report.soft.extend(s)

    for msg in raw_hard:
        (report.waived if msg in baseline else report.hard).append(msg)

    # Stale entries: only meaningful when the whole corpus was scanned, since a
    # per-card run cannot know whether an unrelated card still fails.
    if all_cards and baseline:
        seen = set(raw_hard)
        report.stale_baseline = sorted(b for b in baseline if b not in seen)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            validate_card_collection(list(index.values()))
    except Exception as e:  # noqa: BLE001
        report.collection_error = f"{type(e).__name__}: {e}"
    return report


def print_report(report: GateReport, *, verbose_soft: bool = True) -> None:
    print(f"corpus: {report.corpus_cards} cards; gated: {len(report.targets)}")
    for cid in report.round_trip_ok:
        print(f"  OK round-trip {cid}")
    print("\n--- validate_card_collection over whole corpus ---")
    print("PASS" if report.collection_ok else f"FAIL: {report.collection_error}")
    print(f"\nHARD ({len(report.hard)}):")
    for h in report.hard:
        print("  X", h)
    if report.waived:
        print(f"\nWAIVED by baseline ({len(report.waived)}) — pre-existing, see docs/CI.md:")
        for w in report.waived:
            print("  -", w)
    if report.stale_baseline:
        print(
            f"\nSTALE baseline entries ({len(report.stale_baseline)}) — no longer failing; "
            f"run --write-baseline to shrink the file:"
        )
        for s in report.stale_baseline:
            print("  .", s)
    print(f"\nSOFT ({len(report.soft)}):")
    if verbose_soft:
        for s in report.soft:
            print("  ~", s)
    print(f"\nRESULT: {'PASS' if report.ok else 'FAIL'} (exit {report.exit_code})")


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="gate_cards.py",
        description="Structural gate over Machine Cards (see module docstring).",
    )
    p.add_argument("cards", nargs="*", help="card ids, stems, or paths to gate")
    p.add_argument("--all", action="store_true", help="gate every card in the corpus")
    p.add_argument("--json", action="store_true", help="emit a JSON report on stdout")
    p.add_argument(
        "--cards-dir", type=Path, default=CARDS_DIR, help=f"card directory (default {CARDS_DIR})"
    )
    p.add_argument(
        "--baseline",
        type=Path,
        default=DEFAULT_BASELINE,
        help=f"waived-failure file (default {DEFAULT_BASELINE}; missing file = no waivers)",
    )
    p.add_argument("--no-baseline", action="store_true", help="ignore the baseline file")
    p.add_argument(
        "--write-baseline",
        action="store_true",
        help="with --all: snapshot every current hard failure into --baseline and exit 0",
    )
    p.add_argument("--quiet-soft", action="store_true", help="print only the SOFT count")
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if not args.all and not args.cards:
        print("error: pass card ids or --all", file=sys.stderr)
        return 2
    if args.write_baseline and not args.all:
        print("error: --write-baseline requires --all", file=sys.stderr)
        return 2

    baseline_path = None if args.no_baseline else args.baseline
    baseline = load_baseline(baseline_path) if not args.write_baseline else set()
    report = run_gate(
        args.cards, cards_dir=args.cards_dir, all_cards=args.all, baseline=baseline
    )

    if args.write_baseline:
        write_baseline(args.baseline, report.hard, report.corpus_cards)
        print(f"wrote {len(report.hard)} waived failures to {args.baseline}")
        return 0

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print_report(report, verbose_soft=not args.quiet_soft)
    return report.exit_code


if __name__ == "__main__":
    sys.exit(main())
