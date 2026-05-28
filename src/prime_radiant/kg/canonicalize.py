"""Object-position canonicalization for the three open vocabularies.

Spec: docs/CARD_TO_KG.md §5. Authors, tools, and commodities are
normalized against versioned alias files in ``conf/base/aliases/``.

Lookup is exact-match after ``lower().strip()`` first. Tools fall back
to ``rapidfuzz`` at threshold ≥0.92; borderline matches (0.85–0.92) are
appended to ``data/manual_review/<kind>.csv`` and treated as unresolved
(``UnknownAliasError``). Empty alias maps activate a graceful
auto-slug mode used during bootstrap.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Iterable

try:
    from rapidfuzz import fuzz as _fuzz
except ImportError:  # pragma: no cover — rapidfuzz is a declared dep
    _fuzz = None  # type: ignore[assignment]

from .shred import slugify

# ---------------------------------------------------------------------------- #
# Error type                                                                   #
# ---------------------------------------------------------------------------- #


class UnknownAliasError(ValueError):
    """Raised when a raw string cannot be resolved to a canonical slug.

    Includes the kind ("authors" | "tools" | "commodities"), the raw
    value, and the best fuzzy candidate (if any) so operators can decide
    whether to add the alias or accept the proposal.
    """

    def __init__(
        self,
        kind: str,
        raw: str,
        best_candidate: str | None = None,
        best_score: float = 0.0,
    ) -> None:
        self.kind = kind
        self.raw = raw
        self.best_candidate = best_candidate
        self.best_score = best_score
        super().__init__(
            f"Unknown {kind} '{raw}' (best candidate: {best_candidate!r} "
            f"@ {best_score:.2f})"
        )


DEFAULT_REVIEW_DIR = Path("data/manual_review")

FUZZY_ACCEPT = 0.92
FUZZY_REVIEW_LOW = 0.85


# ---------------------------------------------------------------------------- #
# Per-value resolver                                                           #
# ---------------------------------------------------------------------------- #


def _invert_alias_map(alias_map: dict[str, list[str]]) -> dict[str, str]:
    """Build a ``normalized_alias → canonical_slug`` reverse index."""
    inv: dict[str, str] = {}
    for canonical, aliases in (alias_map or {}).items():
        # Allow either ``[alias1, alias2]`` or a single string value.
        if isinstance(aliases, str):
            aliases = [aliases]
        for a in aliases or []:
            inv[str(a).lower().strip()] = canonical
        # The canonical slug itself is always a self-alias.
        inv[canonical.lower().strip()] = canonical
    return inv


def _append_review_row(
    kind: str,
    raw: str,
    candidate: str,
    score: float,
    review_dir: Path,
) -> None:
    review_dir.mkdir(parents=True, exist_ok=True)
    path = review_dir / f"{kind}.csv"
    new_file = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["raw", "best_candidate", "score"])
        w.writerow([raw, candidate, f"{score:.4f}"])


def canonicalize_value(
    raw: str,
    alias_map: dict[str, list[str]],
    kind: str,
    *,
    use_fuzzy: bool = True,
    review_dir: Path | None = None,
) -> str:
    """Resolve a single raw string to its canonical slug.

    Behaviour matrix:

    * ``alias_map`` empty → return ``slugify(raw)`` (bootstrap mode).
    * Exact match (after lower+strip) → return canonical slug.
    * Fuzzy match ≥ ``FUZZY_ACCEPT`` (tools only by default) → return canonical slug.
    * Fuzzy match in [``FUZZY_REVIEW_LOW``, ``FUZZY_ACCEPT``) → append review
      row + raise :class:`UnknownAliasError`.
    * Otherwise → raise :class:`UnknownAliasError`.
    """
    if not isinstance(raw, str) or not raw.strip():
        raise UnknownAliasError(kind, str(raw))

    # Empty-map graceful mode.
    if not alias_map:
        return slugify(raw)

    inv = _invert_alias_map(alias_map)
    norm = raw.lower().strip()

    # Exact match — fastest path.
    if norm in inv:
        return inv[norm]

    if not use_fuzzy or _fuzz is None:
        raise UnknownAliasError(kind, raw)

    # Fuzzy fallback.
    best_canonical: str | None = None
    best_score = 0.0
    for alias_norm, canonical in inv.items():
        score = _fuzz.ratio(alias_norm, norm) / 100.0
        if score > best_score:
            best_score = score
            best_canonical = canonical

    if best_canonical is not None and best_score >= FUZZY_ACCEPT:
        return best_canonical

    if best_canonical is not None and best_score >= FUZZY_REVIEW_LOW:
        _append_review_row(
            kind, raw, best_canonical, best_score, review_dir or DEFAULT_REVIEW_DIR
        )

    raise UnknownAliasError(kind, raw, best_canonical, best_score)


# ---------------------------------------------------------------------------- #
# Per-collection helpers (build raw → canonical maps)                          #
# ---------------------------------------------------------------------------- #


def _walk_authors(cards: Iterable[dict[str, Any]]) -> Iterable[str]:
    for card in cards:
        for src in card.get("sources") or []:
            v = src.get("author")
            if v:
                yield str(v)


def _walk_tools(cards: Iterable[dict[str, Any]]) -> Iterable[str]:
    for card in cards:
        for gen in card.get("tool_set_generations") or []:
            for tool in gen.get("tools") or []:
                if tool:
                    yield str(tool)


def _walk_commodities(cards: Iterable[dict[str, Any]]) -> Iterable[str]:
    def _enum_value(v: Any) -> str | None:
        if v is None:
            return None
        if hasattr(v, "value"):
            v = v.value
        if isinstance(v, str):
            return v
        return None

    for card in cards:
        for kind_key in ("inputs", "outputs"):
            for tp in card.get(kind_key) or []:
                c = _enum_value(tp.get("commodity"))
                if c:
                    yield c
        for snap in card.get("phase_snapshots") or []:
            for tp in snap.get("throughputs") or []:
                c = _enum_value(tp.get("commodity"))
                if c:
                    yield c


def _canonicalize_collection(
    raw_strings: Iterable[str],
    alias_map: dict[str, list[str]],
    kind: str,
    *,
    use_fuzzy: bool,
    review_dir: Path | None,
) -> dict[str, str]:
    """Resolve each distinct raw string to its canonical slug.

    Returns ``{raw_string_lower_stripped: canonical_slug}``.
    Failures accumulate into a single :class:`UnknownAliasError` (with
    ``.errors`` list) so the operator gets the full unresolved set in
    one go, not just the first.
    """
    seen: dict[str, str] = {}
    failures: list[UnknownAliasError] = []
    for raw in raw_strings:
        key = raw.lower().strip()
        if key in seen:
            continue
        try:
            seen[key] = canonicalize_value(
                raw, alias_map, kind, use_fuzzy=use_fuzzy, review_dir=review_dir
            )
        except UnknownAliasError as e:
            failures.append(e)
    if failures:
        # Aggregate so the operator can see every unresolved entry at once.
        agg = UnknownAliasError(
            kind,
            raw=f"{len(failures)} unresolved entries — first: {failures[0].raw!r}",
        )
        agg.errors = failures  # type: ignore[attr-defined]
        raise agg
    return seen


def canonicalize_authors(
    cards: list[dict[str, Any]],
    alias_map: dict[str, list[str]],
    *,
    review_dir: Path | None = None,
) -> dict[str, str]:
    """Resolve every author string on every card to its canonical slug.

    Returns a ``raw_string_lower_stripped → canonical_slug`` map. Authors
    use exact match only (no fuzzy) — author names are short and a fuzzy
    threshold of 0.92 would conflate "Lane" with "Lange".
    """
    return _canonicalize_collection(
        _walk_authors(cards),
        alias_map,
        "authors",
        use_fuzzy=False,
        review_dir=review_dir,
    )


def canonicalize_tools(
    cards: list[dict[str, Any]],
    alias_map: dict[str, list[str]],
    *,
    review_dir: Path | None = None,
) -> dict[str, str]:
    """Resolve tool names via exact + rapidfuzz fuzzy match."""
    return _canonicalize_collection(
        _walk_tools(cards),
        alias_map,
        "tools",
        use_fuzzy=True,
        review_dir=review_dir,
    )


def canonicalize_commodities(
    cards: list[dict[str, Any]],
    alias_map: dict[str, list[str]],
    *,
    review_dir: Path | None = None,
) -> dict[str, str]:
    """Resolve throughput-commodity strings to canonical commodity slugs.

    Commodities are a closed Pydantic enum, but still pass through the
    alias layer so the URI namespace stays uniform with authors/tools.
    """
    return _canonicalize_collection(
        _walk_commodities(cards),
        alias_map,
        "commodities",
        use_fuzzy=False,
        review_dir=review_dir,
    )


__all__ = [
    "UnknownAliasError",
    "canonicalize_value",
    "canonicalize_authors",
    "canonicalize_tools",
    "canonicalize_commodities",
    "FUZZY_ACCEPT",
    "FUZZY_REVIEW_LOW",
]
