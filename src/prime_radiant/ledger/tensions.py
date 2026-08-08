"""Tensions — lenient parser for the ``## Tensions`` card heading (WS1).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §5 (format) + §6 (table).

The authored format is::

    ## Tensions
    - kind: zombie_load_bearing | telos_flow_contradiction | coupling_divergence |
            legitimacy_debt | heretic_incubation
      counterparty: <card_id, or free text if the counterparty has no card yet>
      claim: <one sentence stating the contradiction>
      rupture_signal: <observable that would indicate the tension loading or resolving>
      phase: latent | loading | rupturing | resolved

The parser is deliberately **lenient** — the section is free prose inside a
YAML description written by a model, so it tolerates field-order variation,
missing optional fields, stray whitespace, wrapped values, bullet-marker
variants (``-``/``*``/``+``), heading-level variants, and ``rupture signal:``
spelled with a space. What it does *not* do is guess: anything it cannot resolve
is recorded in a parse-failure record carrying the card id and a reason, because
that record is the evidence for the open question of whether the heading should
be promoted to a typed schema field (plan §14.4).

Two severities:

* ``error``   — the entry is dropped (no usable ``kind`` or ``claim``).
* ``warning`` — the entry is kept with the offending field set to ``None``
  (e.g. an unrecognized ``phase``). Nothing is silently defaulted; an absent
  field stays absent rather than becoming a fabricated ``latent``.

**Today zero cards carry the heading** — the batch augmentation
(``scripts/augment_tensions.py``, WS-C) runs post-merge. An empty corpus is a
normal, non-error outcome: the parser returns ``([], [])`` and the pipeline
proceeds.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from typing import Any, Callable, Protocol, runtime_checkable

TENSION_KINDS: tuple[str, ...] = (
    "zombie_load_bearing",
    "telos_flow_contradiction",
    "coupling_divergence",
    "legitimacy_debt",
    "heretic_incubation",
)

TENSION_PHASES: tuple[str, ...] = ("latent", "loading", "rupturing", "resolved")

PROVENANCE_HEADING = "card_heading"
PROVENANCE_MINED = "mined"

# Recognized field keys, normalized. A line whose key is not in this set is
# treated as a continuation of the previous value — that is what keeps a claim
# containing a colon from being mis-read as a new field.
_FIELD_KEYS = {"kind", "counterparty", "claim", "rupture_signal", "phase"}

_KEY_ALIASES = {
    "rupture": "rupture_signal",
    "signal": "rupture_signal",
    "rupturesignal": "rupture_signal",
    "counter_party": "counterparty",
    "tension_kind": "kind",
    "type": "kind",
    "state": "phase",
    "statement": "claim",
}

_HEADING_RE = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]*tensions[ \t]*:?[ \t]*$",
                         re.IGNORECASE)
_ANY_HEADING_RE = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+\S")
_BULLET_RE = re.compile(r"^[ \t]*[-*+][ \t]+(.*)$")
_FIELD_RE = re.compile(r"^[ \t]*([A-Za-z][A-Za-z0-9 _-]*?)[ \t]*:[ \t]*(.*)$")


@dataclass(frozen=True)
class ParseFailure:
    """One unparseable (or partially parseable) tension entry."""

    source_card: str
    reason: str
    severity: str  # "error" | "warning"
    excerpt: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


# --------------------------------------------------------------------------- #
# 1. Section + entry parsing                                                   #
# --------------------------------------------------------------------------- #


def extract_tensions_section(description: str | None) -> str | None:
    """Return the raw text under the ``## Tensions`` heading, or ``None``.

    The section runs to the next markdown heading of any level, or to the end
    of the description.
    """
    if not description:
        return None
    lines = description.splitlines()
    start: int | None = None
    for i, line in enumerate(lines):
        if _HEADING_RE.match(line):
            start = i + 1
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start, len(lines)):
        if _ANY_HEADING_RE.match(lines[j]):
            end = j
            break
    return "\n".join(lines[start:end])


def _split_entries(section: str) -> list[list[str]]:
    """Split a section into per-bullet line groups.

    Lines before the first bullet are ignored (they are prose lead-ins).
    """
    entries: list[list[str]] = []
    current: list[str] | None = None
    for line in section.splitlines():
        m = _BULLET_RE.match(line)
        if m:
            current = [m.group(1)]
            entries.append(current)
        elif current is not None:
            if line.strip():
                current.append(line)
    return entries


def _clean_value(value: str) -> str:
    """Strip whitespace, trailing list commas and matched quotes, until stable.

    The passes are interleaved deliberately: a value written as
    ``"A quoted claim."  ,`` needs the comma gone before the quotes are
    adjacent to the ends, and a value written as ``"A claim",`` needs the same
    in the other order.
    """
    v = value.strip()
    for _ in range(4):  # bounded; two passes suffice for every observed form
        before = v
        v = v.strip().rstrip(",").strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in {'"', "'"}:
            v = v[1:-1].strip()
        if v == before:
            break
    return v


def _normalize_key(key: str) -> str:
    k = re.sub(r"[ \-]+", "_", key.strip().lower())
    k = re.sub(r"_+", "_", k).strip("_")
    return _KEY_ALIASES.get(k, k)


def _parse_entry_fields(lines: list[str]) -> dict[str, str]:
    """Parse one bullet's lines into ``{field: value}``.

    Unrecognized ``key:`` lines and bare lines both continue the previous
    field's value, joined with a space.
    """
    fields: dict[str, str] = {}
    last: str | None = None
    for line in lines:
        m = _FIELD_RE.match(line)
        if m:
            key = _normalize_key(m.group(1))
            if key in _FIELD_KEYS:
                fields[key] = _clean_value(m.group(2))
                last = key
                continue
        if last is not None:
            extra = line.strip()
            if extra:
                fields[last] = f"{fields[last]} {extra}".strip()
    return fields


def _normalize_enum(value: str) -> str:
    return re.sub(r"[ \-]+", "_", value.strip().lower()).strip("_")


def _resolve_kind(raw: str | None) -> tuple[str | None, str | None]:
    """Return ``(kind, failure_reason)``."""
    if not raw:
        return None, "missing required field 'kind'"
    if "|" in raw:
        return None, (
            "field 'kind' still holds the unresolved enum menu "
            "(contains '|') — the author copied the format spec"
        )
    norm = _normalize_enum(raw)
    if norm not in TENSION_KINDS:
        return None, f"unrecognized kind {raw!r} (expected one of {', '.join(TENSION_KINDS)})"
    return norm, None


def _resolve_phase(raw: str | None) -> tuple[str | None, str | None]:
    """Return ``(phase, warning_reason)``. Phase is optional."""
    if not raw:
        return None, "optional field 'phase' absent"
    if "|" in raw:
        return None, "field 'phase' still holds the unresolved enum menu (contains '|')"
    norm = _normalize_enum(raw)
    if norm not in TENSION_PHASES:
        return None, (
            f"unrecognized phase {raw!r} "
            f"(expected one of {', '.join(TENSION_PHASES)})"
        )
    return norm, None


def _tension_id(source_card: str, kind: str, claim: str, seen: set[str]) -> str:
    """Content-addressed id — stable when a card's entries are reordered."""
    digest = hashlib.sha1(f"{kind}|{claim}".encode("utf-8")).hexdigest()[:8]
    base = f"tn:{source_card}:{digest}"
    if base not in seen:
        return base
    n = 2
    while f"{base}-{n}" in seen:
        n += 1
    return f"{base}-{n}"


def parse_card_tensions(
    card: dict[str, Any],
    *,
    known_card_ids: set[str] | None = None,
) -> tuple[list[dict[str, Any]], list[ParseFailure]]:
    """Parse one card's ``## Tensions`` section into rows + failures."""
    card_id = card.get("id") or ""
    section = extract_tensions_section(card.get("description"))
    if section is None:
        return [], []

    entries = _split_entries(section)
    if not entries:
        return [], [
            ParseFailure(
                source_card=card_id,
                reason="'## Tensions' heading present but no bulleted entries found",
                severity="error",
                excerpt=section.strip()[:200] or None,
            )
        ]

    rows: list[dict[str, Any]] = []
    failures: list[ParseFailure] = []
    seen_ids: set[str] = set()

    for entry_lines in entries:
        excerpt = " ".join(line.strip() for line in entry_lines)[:200]
        fields = _parse_entry_fields(entry_lines)
        if not fields:
            failures.append(
                ParseFailure(
                    source_card=card_id,
                    reason="entry has no recognized 'key: value' fields",
                    severity="error",
                    excerpt=excerpt or None,
                )
            )
            continue

        kind, kind_err = _resolve_kind(fields.get("kind"))
        if kind is None:
            failures.append(
                ParseFailure(
                    source_card=card_id, reason=kind_err or "bad kind",
                    severity="error", excerpt=excerpt or None,
                )
            )
            continue

        claim = fields.get("claim") or ""
        if not claim.strip():
            failures.append(
                ParseFailure(
                    source_card=card_id,
                    reason="missing required field 'claim'",
                    severity="error",
                    excerpt=excerpt or None,
                )
            )
            continue

        phase, phase_warn = _resolve_phase(fields.get("phase"))
        if phase is None and fields.get("phase"):
            failures.append(
                ParseFailure(
                    source_card=card_id, reason=phase_warn or "bad phase",
                    severity="warning", excerpt=excerpt or None,
                )
            )

        rupture_signal = fields.get("rupture_signal") or None
        if rupture_signal is None:
            failures.append(
                ParseFailure(
                    source_card=card_id,
                    reason="optional field 'rupture_signal' absent — "
                           "this tension cannot arm a window (§15.1)",
                    severity="warning",
                    excerpt=excerpt or None,
                )
            )

        counterparty = fields.get("counterparty") or None
        machines = [card_id] if card_id else []
        if counterparty and counterparty not in machines:
            # Keep the counterparty either way: a card id when it names one,
            # otherwise the free text (§5 explicitly allows counterparties with
            # no card yet). ``known_card_ids`` records which is which.
            machines.append(counterparty)
            if known_card_ids is not None and counterparty not in known_card_ids:
                failures.append(
                    ParseFailure(
                        source_card=card_id,
                        reason=f"counterparty {counterparty!r} does not resolve to a "
                               "card id — kept as free text",
                        severity="warning",
                        excerpt=excerpt or None,
                    )
                )

        tid = _tension_id(card_id, kind, claim, seen_ids)
        seen_ids.add(tid)
        rows.append(
            {
                "id": tid,
                "machines": machines,
                "kind": kind,
                "claim": claim,
                "rupture_signal": rupture_signal,
                "phase": phase,
                "source_card": card_id,
                "provenance": PROVENANCE_HEADING,
            }
        )

    return rows, failures


def build_tensions(
    cards: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[ParseFailure]]:
    """Parse every card. Returns ``(rows, failures)``, both deterministically ordered.

    An empty result is normal before the WS-C augmentation lands.
    """
    known = {c.get("id") for c in cards or [] if c.get("id")}
    rows: list[dict[str, Any]] = []
    failures: list[ParseFailure] = []
    for card in sorted(cards or [], key=lambda c: str(c.get("id") or "")):
        r, f = parse_card_tensions(card, known_card_ids=known)
        rows.extend(r)
        failures.extend(f)
    return rows, failures


# --------------------------------------------------------------------------- #
# 2. Model-pass miner over coupled, headingless card pairs (default OFF)       #
# --------------------------------------------------------------------------- #


@runtime_checkable
class TensionMiner(Protocol):
    """The injectable seam for the plan's model pass over coupled card pairs.

    Implementations return zero or more raw field dicts (same keys as the
    authored format) for a pair of cards. The dicts go through the *same*
    validation path as authored entries, so a mined tension can never enter the
    table in a shape an authored one could not.
    """

    def propose(
        self, card_a: dict[str, Any], card_b: dict[str, Any]
    ) -> list[dict[str, Any]]:
        ...


class CompletionTensionMiner:
    """A miner driven by any text-completion callable.

    Provider-agnostic by construction (trunk invariant 4): it holds a
    ``complete(prompt) -> str`` callable and never names a model. Tests inject a
    stub; production injects the WS0 reasoning adapter.
    """

    def __init__(
        self,
        complete: Callable[[str], str],
        *,
        prompt_template: str | None = None,
    ) -> None:
        self._complete = complete
        self._prompt_template = prompt_template or _DEFAULT_MINER_PROMPT

    def propose(
        self, card_a: dict[str, Any], card_b: dict[str, Any]
    ) -> list[dict[str, Any]]:
        prompt = self._prompt_template.format(
            card_a_id=card_a.get("id", ""),
            card_a_name=card_a.get("name", ""),
            card_a_description=(card_a.get("description") or "")[:4000],
            card_b_id=card_b.get("id", ""),
            card_b_name=card_b.get("name", ""),
            card_b_description=(card_b.get("description") or "")[:4000],
            kinds=", ".join(TENSION_KINDS),
            phases=", ".join(TENSION_PHASES),
        )
        text = self._complete(prompt) or ""
        # The model is asked to answer in the authored heading format, so the
        # authored parser is reused verbatim.
        pseudo_card = {"id": card_a.get("id", ""), "description": f"## Tensions\n{text}"}
        rows, _ = parse_card_tensions(pseudo_card)
        return [
            {
                "kind": r["kind"],
                "claim": r["claim"],
                "rupture_signal": r["rupture_signal"],
                "phase": r["phase"],
                "counterparty": card_b.get("id"),
            }
            for r in rows
        ]


_DEFAULT_MINER_PROMPT = """\
You are mining latent tensions between two coupled civilizational machines.

Machine A ({card_a_id} — {card_a_name}):
{card_a_description}

Machine B ({card_b_id} — {card_b_name}):
{card_b_description}

Emit zero or more tensions between A and B, in exactly this markdown format and
nothing else. Emit nothing at all if no genuine contradiction exists.

- kind: <one of: {kinds}>
  counterparty: {card_b_id}
  claim: <one sentence stating the contradiction>
  rupture_signal: <observable indicating the tension loading or resolving>
  phase: <one of: {phases}>
"""


def candidate_pairs(
    cards: list[dict[str, Any]],
    *,
    skip_card_ids: set[str] | None = None,
    max_pairs: int | None = None,
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Coupled card pairs where **neither** side already carries a heading.

    Couplings come from the card payload (``couplings`` /
    ``cross_era_couplings`` → ``target_id``). Ordering is deterministic
    (sorted by the id pair) so ``max_pairs`` truncates reproducibly.
    """
    skip = skip_card_ids or set()
    by_id = {c.get("id"): c for c in cards or [] if c.get("id")}
    pairs: dict[tuple[str, str], tuple[dict, dict]] = {}
    for card in cards or []:
        cid = card.get("id")
        if not cid or cid in skip:
            continue
        payload = card.get("payload") if isinstance(card.get("payload"), dict) else card
        for key in ("couplings", "cross_era_couplings"):
            for coupling in payload.get(key) or []:
                if not isinstance(coupling, dict):
                    continue
                target = coupling.get("target_id")
                if not target or target in skip or target not in by_id or target == cid:
                    continue
                a, b = sorted((cid, target))
                pairs.setdefault((a, b), (by_id[a], by_id[b]))
    ordered = [pairs[k] for k in sorted(pairs)]
    return ordered[:max_pairs] if max_pairs is not None else ordered


def mine_tensions(
    cards: list[dict[str, Any]],
    *,
    miner: TensionMiner | None,
    max_pairs: int | None = None,
) -> tuple[list[dict[str, Any]], list[ParseFailure]]:
    """Run the model pass. With ``miner=None`` this is a no-op returning ``([], [])``.

    Mined rows carry ``provenance="mined"`` and are reviewed like proposals
    (plan §6) — they are never merged into authored rows silently.
    """
    if miner is None:
        return [], []
    with_headings = {
        c.get("id")
        for c in cards or []
        if extract_tensions_section(c.get("description")) is not None
    }
    rows: list[dict[str, Any]] = []
    failures: list[ParseFailure] = []
    seen_ids: set[str] = set()
    for card_a, card_b in candidate_pairs(
        cards, skip_card_ids=with_headings, max_pairs=max_pairs
    ):
        a_id = card_a.get("id") or ""
        try:
            proposals = miner.propose(card_a, card_b) or []
        except Exception as exc:  # pragma: no cover — provider failures
            failures.append(
                ParseFailure(
                    source_card=a_id,
                    reason=f"miner raised {type(exc).__name__}: {exc}",
                    severity="error",
                )
            )
            continue
        for raw in proposals:
            kind, kind_err = _resolve_kind(raw.get("kind"))
            claim = (raw.get("claim") or "").strip()
            if kind is None or not claim:
                failures.append(
                    ParseFailure(
                        source_card=a_id,
                        reason=f"mined proposal rejected: {kind_err or 'missing claim'}",
                        severity="error",
                    )
                )
                continue
            phase, _ = _resolve_phase(raw.get("phase"))
            machines = [a_id]
            counterparty = raw.get("counterparty") or card_b.get("id")
            if counterparty and counterparty not in machines:
                machines.append(counterparty)
            tid = _tension_id(a_id, kind, claim, seen_ids)
            seen_ids.add(tid)
            rows.append(
                {
                    "id": tid,
                    "machines": machines,
                    "kind": kind,
                    "claim": claim,
                    "rupture_signal": raw.get("rupture_signal") or None,
                    "phase": phase,
                    "source_card": a_id,
                    "provenance": PROVENANCE_MINED,
                }
            )
    return rows, failures


def build_miner(params: dict[str, Any] | None) -> TensionMiner | None:
    """Construct the configured miner, or ``None`` when disabled.

    Default is **disabled** — the ledger pipeline is deterministic out of the
    box (trunk invariant 1) and the miner is the one flag-gated exception.
    Enabling it requires the WS0 reasoning adapter to be present; this module
    never names a provider itself (trunk invariant 4).
    """
    cfg = (params or {}).get("miner") or {}
    if not cfg.get("enabled", False):
        return None
    try:
        from prime_radiant.reasoning.adapter import get_completer  # type: ignore
    except ImportError as exc:  # pragma: no cover — depends on WS0 landing
        raise NotImplementedError(
            "The tension miner is enabled but no reasoning adapter is available. "
            "Wire prime_radiant.reasoning.adapter (WS0), or inject a miner "
            "directly via prime_radiant.ledger.tensions.CompletionTensionMiner."
        ) from exc
    return CompletionTensionMiner(get_completer(cfg))


__all__ = [
    "PROVENANCE_HEADING",
    "PROVENANCE_MINED",
    "TENSION_KINDS",
    "TENSION_PHASES",
    "CompletionTensionMiner",
    "ParseFailure",
    "TensionMiner",
    "build_miner",
    "build_tensions",
    "candidate_pairs",
    "extract_tensions_section",
    "mine_tensions",
    "parse_card_tensions",
]
