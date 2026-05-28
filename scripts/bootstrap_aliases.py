"""One-shot: scan every card YAML and seed the alias files.

Walks ``data/01_raw/cards/`` and extracts every distinct
``sources[].author``, ``tool_set_generations[].tools[]``, and throughput
``commodity`` value. Slugs each one and writes
``{canonical_slug: [original_string]}`` maps to
``conf/base/aliases/{authors,tools,commodities}.yaml``.

Idempotent. Existing alias entries are preserved; new originals merge in
under the same slug. Operators can edit the YAMLs by hand to add real
aliases (e.g. ``braudel-fernand: [Braudel, Fernand Braudel, F. Braudel]``).

Usage::

    uv run python scripts/bootstrap_aliases.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant.kg.shred import slugify  # noqa: E402


CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"
ALIASES_DIR = REPO_ROOT / "conf" / "base" / "aliases"


def _load_cards() -> list[dict]:
    cards: list[dict] = []
    for path in sorted(CARDS_DIR.glob("*.yaml")):
        with path.open("r", encoding="utf-8") as fh:
            try:
                cards.append(yaml.safe_load(fh))
            except yaml.YAMLError as e:
                print(f"WARN: skipping {path.name} — YAML parse error: {e}",
                      file=sys.stderr)
    return cards


def _extract_authors(cards: list[dict]) -> set[str]:
    out: set[str] = set()
    for c in cards:
        for src in c.get("sources") or []:
            v = src.get("author")
            if isinstance(v, str) and v.strip():
                out.add(v.strip())
    return out


def _extract_tools(cards: list[dict]) -> set[str]:
    out: set[str] = set()
    for c in cards:
        for gen in c.get("tool_set_generations") or []:
            for t in gen.get("tools") or []:
                if isinstance(t, str) and t.strip():
                    out.add(t.strip())
    return out


def _extract_commodities(cards: list[dict]) -> set[str]:
    out: set[str] = set()
    for c in cards:
        for kind in ("inputs", "outputs"):
            for tp in c.get(kind) or []:
                v = tp.get("commodity")
                if isinstance(v, str) and v.strip():
                    out.add(v.strip())
        for snap in c.get("phase_snapshots") or []:
            for tp in snap.get("throughputs") or []:
                v = tp.get("commodity")
                if isinstance(v, str) and v.strip():
                    out.add(v.strip())
    return out


def _merge(existing: dict, originals: set[str]) -> dict:
    """Merge new originals into ``existing`` keyed by ``slugify(original)``.

    Existing canonical → aliases lists are preserved; new originals are
    appended (deduplicated, sorted) so re-running the bootstrap is safe.
    """
    if not isinstance(existing, dict):
        existing = {}
    out = {k: list(v) if isinstance(v, list) else [v] for k, v in existing.items()}

    # Reverse index: any-alias-normalized → canonical
    inv: dict[str, str] = {}
    for canonical, aliases in out.items():
        for a in aliases:
            inv[str(a).lower().strip()] = canonical
        inv[canonical.lower().strip()] = canonical

    for original in originals:
        key = original.lower().strip()
        if key in inv:
            canonical = inv[key]
        else:
            canonical = slugify(original) or "unknown"
            out.setdefault(canonical, [])
            inv[key] = canonical
            inv[canonical.lower().strip()] = canonical
        if original not in out[canonical]:
            out[canonical].append(original)

    # Sort each list for stable diffs.
    for k in out:
        out[k] = sorted(set(out[k]))
    return dict(sorted(out.items()))


def _load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        v = yaml.safe_load(fh) or {}
    return v if isinstance(v, dict) else {}


def _write_yaml(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, sort_keys=True, allow_unicode=True)


def main() -> int:
    if not CARDS_DIR.exists():
        print(f"error: cards dir {CARDS_DIR} does not exist", file=sys.stderr)
        return 1

    cards = _load_cards()
    print(f"loaded {len(cards)} cards from {CARDS_DIR}")

    pairs = (
        ("authors", _extract_authors),
        ("tools", _extract_tools),
        ("commodities", _extract_commodities),
    )

    for name, extractor in pairs:
        originals = extractor(cards)
        path = ALIASES_DIR / f"{name}.yaml"
        existing = _load_yaml(path)
        merged = _merge(existing, originals)
        _write_yaml(path, merged)
        print(f"  {name}: {len(originals)} originals → {len(merged)} canonical "
              f"slugs in {path.relative_to(REPO_ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
