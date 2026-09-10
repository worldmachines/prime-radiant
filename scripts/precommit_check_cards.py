#!/usr/bin/env python
"""Fast, offline pre-commit entrypoint for the card corpus.

Invoked by ``.pre-commit-config.yaml`` (see ``docs/CI.md``). Three modes, all
offline — no DuckDB, no network, no Kedro:

``precommit_check_cards.py CARD.yaml [CARD.yaml ...]``
    Gate the staged cards: Pydantic round-trip + every per-card check in
    ``scripts/gate_cards.py``, then ``validate_card_collection`` over the whole
    corpus (cross-card lineage / cross-era-target rules). Uses the same
    baseline file as the gate, so a *legacy* failure on a card you touched
    mechanically is waived, but any NEW hard failure blocks the commit.

``precommit_check_cards.py --yaml-syntax FILE [FILE ...]``
    Parse each file with the YAML C loader and report syntax errors. Used on
    ``conf/**`` and the cards. (Cheaper than the upstream ``check-yaml`` hook
    and needs no hook-repo install, so it works with no network at all.)

``precommit_check_cards.py --check-aliases``
    Alias-bootstrap drift check: recompute what
    ``scripts/bootstrap_aliases.py`` would write for ``conf/base/aliases/*.yaml``
    and fail if it differs from what is on disk. ``canonicalize`` fails closed
    on an unknown author / tool, so a card commit without a bootstrap breaks
    ingest for everyone; this catches it before the push.

Exit codes: 0 clean, 1 findings, 2 usage. Run it by hand with
``uvx pre-commit run --all-files`` or directly with
``uv run python scripts/precommit_check_cards.py <paths>``.

Measured 2026-09-08 on a 420-card corpus (Apple silicon): card gate ~2.0 s,
yaml-syntax over all cards + conf ~1.9 s, alias drift ~2.2 s. The whole hook
set on a one-card commit is ~7 s, against a 15 s budget.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from typing import Iterable, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
SRC_DIR = REPO_ROOT / "src"
for _p in (str(SRC_DIR), str(SCRIPTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gate_cards as gate  # noqa: E402  (scripts/gate_cards.py)

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


# --------------------------------------------------------------------------- #
# Mode 1 — gate staged cards                                                  #
# --------------------------------------------------------------------------- #


def check_cards(
    paths: Iterable[str],
    *,
    cards_dir: Path = gate.CARDS_DIR,
    baseline_path: Optional[Path] = gate.DEFAULT_BASELINE,
) -> int:
    paths = [Path(p) for p in paths]
    if not paths:
        print("precommit: no card files passed — nothing to gate")
        return 0
    # A file staged from outside the cards dir is not a card; pre-commit's
    # `files:` filter should prevent this, but be explicit rather than gate a
    # stem that happens to collide.
    outside = [p for p in paths if p.resolve().parent != Path(cards_dir).resolve()]
    if outside:
        print("precommit: refusing files outside the cards dir:", file=sys.stderr)
        for p in outside:
            print(f"  {p}", file=sys.stderr)
        return 2

    baseline = gate.load_baseline(baseline_path)
    report = gate.run_gate([str(p) for p in paths], cards_dir=cards_dir, baseline=baseline)

    print(f"precommit: gated {len(report.targets)} card(s) against a {report.corpus_cards}-card corpus")
    for cid in report.round_trip_ok:
        print(f"  OK round-trip {cid}")
    if report.waived:
        print(f"  waived (pre-existing, in baseline): {len(report.waived)}")
    if report.soft:
        print(f"  SOFT ({len(report.soft)}):")
        for s in report.soft:
            print(f"    ~ {s}")
    if not report.collection_ok:
        print(f"  X validate_card_collection: {report.collection_error}")
    if report.hard:
        print(f"  HARD ({len(report.hard)}) — commit blocked:")
        for h in report.hard:
            print(f"    X {h}")
    if report.ok:
        print("precommit: PASS")
        return 0
    print(
        "precommit: FAIL — fix the card(s) above. If a failure is a KNOWN legacy defect that "
        "you did not introduce, see docs/CI.md §baseline before reaching for --no-verify.",
        file=sys.stderr,
    )
    return 1


# --------------------------------------------------------------------------- #
# Mode 2 — YAML syntax                                                        #
# --------------------------------------------------------------------------- #


def check_yaml_syntax(paths: Iterable[str]) -> int:
    bad = 0
    n = 0
    for p in paths:
        n += 1
        try:
            with open(p, "r", encoding="utf-8") as fh:
                yaml.load(fh, Loader=_YAML_LOADER)
        except yaml.YAMLError as e:
            bad += 1
            print(f"  X {p}: {e}")
        except OSError as e:
            bad += 1
            print(f"  X {p}: {e}")
    print(f"precommit: yaml-syntax {n - bad}/{n} ok")
    return 1 if bad else 0


# --------------------------------------------------------------------------- #
# Mode 3 — alias bootstrap drift                                              #
# --------------------------------------------------------------------------- #


def _load_bootstrap_module():
    """Import scripts/bootstrap_aliases.py without running its main()."""
    spec = importlib.util.spec_from_file_location(
        "bootstrap_aliases", SCRIPTS_DIR / "bootstrap_aliases.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_raw_cards(cards_dir: Path) -> list[dict]:
    out: list[dict] = []
    for p in sorted(Path(cards_dir).glob("*.yaml")):
        with p.open("r", encoding="utf-8") as fh:
            doc = yaml.load(fh, Loader=_YAML_LOADER)
        if isinstance(doc, dict):
            out.append(doc)
    return out


def check_aliases(
    *, cards_dir: Path = gate.CARDS_DIR, aliases_dir: Optional[Path] = None
) -> int:
    bs = _load_bootstrap_module()
    aliases_dir = Path(aliases_dir or bs.ALIASES_DIR)
    cards = _load_raw_cards(cards_dir)
    drift = 0
    for name, extractor in (
        ("authors", bs._extract_authors),
        ("tools", bs._extract_tools),
        ("commodities", bs._extract_commodities),
    ):
        path = aliases_dir / f"{name}.yaml"
        existing = bs._load_yaml(path)
        merged = bs._merge(existing, extractor(cards))
        if merged != existing:
            drift += 1
            new_keys = sorted(set(merged) - set(existing))
            changed = sorted(
                k for k in set(merged) & set(existing) if merged[k] != existing[k]
            )
            print(f"  X {path.relative_to(REPO_ROOT) if path.is_relative_to(REPO_ROOT) else path}: "
                  f"{len(new_keys)} new slug(s), {len(changed)} changed list(s)")
            for k in new_keys[:10]:
                print(f"      + {k}: {merged[k]}")
            if len(new_keys) > 10:
                print(f"      ... +{len(new_keys) - 10} more")
        else:
            print(f"  ok {name}: {len(existing)} canonical slugs, no drift")
    if drift:
        print(
            "precommit: alias files are stale — run `uv run python scripts/bootstrap_aliases.py` "
            "and stage conf/base/aliases/*.yaml (canonicalize fails closed on unknown aliases).",
            file=sys.stderr,
        )
        return 1
    print("precommit: aliases PASS")
    return 0


# --------------------------------------------------------------------------- #
# CLI                                                                         #
# --------------------------------------------------------------------------- #


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="precommit_check_cards.py", description=__doc__.split("\n\n")[0])
    p.add_argument("files", nargs="*", help="staged files (from pre-commit)")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--yaml-syntax", action="store_true", help="only parse the files as YAML")
    mode.add_argument("--check-aliases", action="store_true", help="alias bootstrap drift check")
    p.add_argument("--cards-dir", type=Path, default=gate.CARDS_DIR)
    p.add_argument("--aliases-dir", type=Path, default=None)
    p.add_argument("--baseline", type=Path, default=gate.DEFAULT_BASELINE)
    p.add_argument("--no-baseline", action="store_true")
    args = p.parse_args(argv)

    if args.yaml_syntax:
        return check_yaml_syntax(args.files)
    if args.check_aliases:
        return check_aliases(cards_dir=args.cards_dir, aliases_dir=args.aliases_dir)
    return check_cards(
        args.files,
        cards_dir=args.cards_dir,
        baseline_path=None if args.no_baseline else args.baseline,
    )


if __name__ == "__main__":
    sys.exit(main())
