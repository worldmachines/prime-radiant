"""Corpus digest — what the trunk knows, compressed enough to travel in-context.

Plan §4 (`docs/PLAN_TRUNK_AND_HEADS.md`): *per-card 1–2 KB digest (id,
era/phase, one-line function, key couplings, active window, top tensions once
WS-C lands). New Kedro node appended to the embeddings pipeline; artifact
``data/08_reporting/corpus_digest.md`` + JSONL. The digest travels in-context;
``fetch_card_payload`` remains the deep-dive tool.*

Two renderings, because they have different budgets:

- :func:`render_markdown` — the full per-card artifact a human reads and the
  JSONL twin (:func:`render_jsonl`) machines read. ~0.5–2 KB per card.
- :func:`render_context_index` — one line per card, character-budgeted. This
  is what :func:`prime_radiant.trunk.api.ask` puts in the system prompt: at
  500 cards the full digest would be ~190k tokens, so the model gets a
  navigable index and reaches for ``fetch_card_payload`` / ``query_*`` when
  it needs depth.

Everything here is deterministic and offline — no Cloudflare calls, no
embeddings, no network. Inputs are parsed cards: either raw YAML dicts (as
``ingest_cards.parse_card_yamls`` produces) or DuckDB ``cards`` rows (which
carry the whole card under ``payload``); :func:`card_digest` accepts both.

**Tensions** (decision B, plan §5) are parsed leniently from a ``## Tensions``
heading in ``description``. Most cards don't have one yet — absence is normal
and yields an empty list, never an error. The parser also tolerates the
whitespace-folded form YAML's ``>-`` scalars produce, where the block's
newlines have collapsed into spaces.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Iterable, Mapping, Sequence

from pydantic import BaseModel, Field

#: Fields of one ``## Tensions`` item, per the plan §5 format spec.
TENSION_FIELDS = ("kind", "counterparty", "claim", "rupture_signal", "phase")

DEFAULT_MAX_COUPLINGS = 5
DEFAULT_FUNCTION_CHARS = 400
DEFAULT_INDEX_FUNCTION_CHARS = 160
DEFAULT_CONTEXT_CHAR_BUDGET = 60_000

_ERA_ORDER = ("MM", "DM", "LM")

_TENSIONS_HEADING_RE = re.compile(r"#{1,6}\s*tensions\s*:?", re.IGNORECASE)
_NEXT_HEADING_RE = re.compile(r"#{1,6}\s+\w")
_TENSION_ITEM_RE = re.compile(r"(?:^|\s)-\s+(?=kind\s*:)", re.IGNORECASE)
_TENSION_FIELD_RE = re.compile(
    r"\b(" + "|".join(TENSION_FIELDS) + r")\s*:\s*", re.IGNORECASE
)
_SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+")


# --------------------------------------------------------------------------- #
# Models                                                                       #
# --------------------------------------------------------------------------- #


class Tension(BaseModel):
    """One parsed ``## Tensions`` item. Every field is optional by design —
    the miner (WS1) reviews partial entries rather than dropping them."""

    kind: str | None = None
    counterparty: str | None = None
    claim: str | None = None
    rupture_signal: str | None = None
    phase: str | None = None


class DigestCoupling(BaseModel):
    """A coupling as it appears in the digest (target, kind, strength)."""

    target_id: str
    kind: str | None = None
    strength: float | None = None
    cross_era: bool = False


class CardDigest(BaseModel):
    """The 1–2 KB summary of one Machine Card."""

    id: str
    name: str | None = None
    era: str | None = None
    phase: str | None = None
    function: str | None = None
    active_from: int | None = None
    active_to: int | None = None
    currency_index: float | None = None
    couplings: list[DigestCoupling] = Field(default_factory=list)
    tensions: list[Tension] = Field(default_factory=list)

    @property
    def window(self) -> str:
        """Human-readable active window, e.g. ``1602–1795`` / ``1913–present``."""
        start = str(self.active_from) if self.active_from is not None else "?"
        end = str(self.active_to) if self.active_to is not None else "present"
        return f"{start}–{end}"


# --------------------------------------------------------------------------- #
# Parsing helpers                                                              #
# --------------------------------------------------------------------------- #


def _card_body(card: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize a raw YAML card or a DuckDB ``cards`` row into one dict.

    DuckDB rows carry the full card under ``payload`` plus derived columns
    (``currency_index``, ``is_currently_active``); those columns win, since
    they are the post-ingest truth.
    """
    body: dict[str, Any] = {}
    payload = card.get("payload")
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            payload = None
    if isinstance(payload, Mapping):
        body.update(payload)
    for key, value in card.items():
        if key == "payload" or value is None:
            continue
        body[key] = value
    return body


def _enum_value(value: Any) -> Any:
    """Unwrap StrEnum-ish values the way the ingest nodes do."""
    if value is None:
        return None
    return value.value if hasattr(value, "value") else value


def _to_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _split_tensions_section(description: str | None) -> tuple[str, str | None]:
    """Split ``description`` into ``(prose_before, tensions_block)``.

    ``tensions_block`` is ``None`` when the card carries no ``## Tensions``
    heading — the common case at 255/500 cards.
    """
    if not description:
        return "", None
    match = _TENSIONS_HEADING_RE.search(description)
    if match is None:
        return description, None
    prose = description[: match.start()]
    rest = description[match.end() :]
    # The block ends at the next markdown heading, if any.
    next_heading = _NEXT_HEADING_RE.search(rest)
    if next_heading is not None:
        return prose, rest[: next_heading.start()]
    return prose, rest


def parse_tensions(description: str | None) -> list[Tension]:
    """Parse the ``## Tensions`` section out of a card description.

    Lenient by contract (plan §5: "the WS1 miner parses it leniently"):

    - missing heading → ``[]``
    - items may be newline-separated (YAML ``|`` literal blocks) or space-
      folded onto one line (YAML ``>-`` folded blocks, which is what most
      current cards use for ``description``)
    - unknown or missing fields are ignored / left ``None``
    """
    _, block = _split_tensions_section(description)
    if not block or not block.strip():
        return []

    chunks = [c for c in _TENSION_ITEM_RE.split(block) if c and c.strip()]
    if not chunks:
        return []

    tensions: list[Tension] = []
    for chunk in chunks:
        fields = _parse_tension_fields(chunk)
        if fields:
            tensions.append(Tension(**fields))
    return tensions


def _parse_tension_fields(chunk: str) -> dict[str, str]:
    """Extract ``key: value`` pairs from one tension item.

    Values run until the next recognized key (or the end of the chunk), which
    is what makes the folded single-line form parseable.
    """
    matches = list(_TENSION_FIELD_RE.finditer(chunk))
    if not matches:
        return {}
    fields: dict[str, str] = {}
    for i, match in enumerate(matches):
        key = match.group(1).lower()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(chunk)
        value = _collapse_ws(chunk[match.end() : end]).rstrip("-").strip()
        if value:
            fields[key] = value
    return fields


def one_line_function(card: Mapping[str, Any], max_chars: int = DEFAULT_FUNCTION_CHARS) -> str | None:
    """The card's function in one line.

    Prefers the card's own ``target`` field (which is written as a one-line
    statement of what the machine does); falls back to the first sentence of
    ``description`` with any Tensions block stripped.
    """
    target = card.get("target")
    if isinstance(target, str) and target.strip():
        return _truncate(_collapse_ws(target), max_chars)

    prose, _ = _split_tensions_section(card.get("description"))
    prose = _collapse_ws(prose)
    if not prose:
        return None
    first = _SENTENCE_END_RE.split(prose, maxsplit=1)[0]
    return _truncate(first, max_chars)


def _truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "…"


def _couplings(card: Mapping[str, Any], limit: int) -> list[DigestCoupling]:
    """Top ``limit`` couplings by strength, intra-era first then cross-era.

    Ties break on ``target_id`` so the digest is byte-stable across runs.
    """
    out: list[DigestCoupling] = []
    for key, cross_era in (("couplings", False), ("cross_era_couplings", True)):
        for entry in card.get(key) or []:
            if not isinstance(entry, Mapping):
                continue
            target = entry.get("target_id")
            if not target:
                continue
            out.append(
                DigestCoupling(
                    target_id=str(target),
                    kind=_enum_value(entry.get("kind")),
                    strength=_to_float(entry.get("strength")),
                    cross_era=cross_era,
                )
            )
    out.sort(key=lambda c: (c.cross_era, -(c.strength if c.strength is not None else 0.0), c.target_id))
    return out[:limit]


# --------------------------------------------------------------------------- #
# Digest construction                                                          #
# --------------------------------------------------------------------------- #


def card_digest(
    card: Mapping[str, Any],
    *,
    max_couplings: int = DEFAULT_MAX_COUPLINGS,
    max_function_chars: int = DEFAULT_FUNCTION_CHARS,
) -> CardDigest | None:
    """Digest one card. Returns ``None`` for a card with no ``id``."""
    body = _card_body(card)
    card_id = body.get("id")
    if not card_id:
        return None
    return CardDigest(
        id=str(card_id),
        name=body.get("name"),
        era=_enum_value(body.get("parent_machine")),
        phase=_enum_value(body.get("phase_in_parent")),
        function=one_line_function(body, max_chars=max_function_chars),
        active_from=_to_int(body.get("t_active_start")),
        active_to=_to_int(body.get("t_active_end")),
        currency_index=_to_float(body.get("currency_index")),
        couplings=_couplings(body, max_couplings),
        tensions=parse_tensions(body.get("description")),
    )


def build_corpus_digest(
    cards: Iterable[Mapping[str, Any]],
    *,
    max_couplings: int = DEFAULT_MAX_COUPLINGS,
) -> list[CardDigest]:
    """Digest every card, sorted by id (deterministic ordering)."""
    digests = [
        d
        for d in (card_digest(c, max_couplings=max_couplings) for c in cards or [])
        if d is not None
    ]
    digests.sort(key=lambda d: d.id)
    return digests


def corpus_manifest_hash(digests: Sequence[CardDigest]) -> str:
    """SHA-256 over the canonical digest JSON — the corpus version stamp.

    Plan §2 invariant 3: *DB + digest artifacts carry the corpus manifest
    hash; ledger entries pin it.* Identical corpora hash identically (no
    timestamps anywhere in the artifacts), so a digest rebuild is a no-op in
    git when nothing changed.
    """
    canonical = json.dumps(
        [d.model_dump(mode="json") for d in digests],
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- #
# Renderers                                                                    #
# --------------------------------------------------------------------------- #


def _era_group(digest: CardDigest) -> str:
    era = (digest.era or "").upper()
    return era if era in _ERA_ORDER else "OTHER"


def render_markdown(digests: Sequence[CardDigest], manifest_hash: str | None = None) -> str:
    """Full per-card digest, grouped by era — ``corpus_digest.md``."""
    manifest_hash = manifest_hash or corpus_manifest_hash(digests)
    lines: list[str] = [
        "# Prime Radiant — corpus digest",
        "",
        "Deterministic summary of every Machine Card in the trunk: era/phase, "
        "one-line function, active window, key couplings, tensions. Generated by "
        "the `build_corpus_digest` node of the `embeddings` pipeline "
        "(`prime_radiant.trunk.digest`). Use `fetch_card_payload` for the full card.",
        "",
        f"- cards: {len(digests)}",
        f"- corpus manifest: `sha256:{manifest_hash}`",
        f"- cards carrying a `## Tensions` heading: "
        f"{sum(1 for d in digests if d.tensions)}",
        "",
    ]

    by_era: dict[str, list[CardDigest]] = {}
    for digest in digests:
        by_era.setdefault(_era_group(digest), []).append(digest)

    for era in (*_ERA_ORDER, "OTHER"):
        group = by_era.get(era)
        if not group:
            continue
        lines.append(f"## {era} ({len(group)} cards)")
        lines.append("")
        for digest in group:
            lines.extend(_render_card_block(digest))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _render_card_block(digest: CardDigest) -> list[str]:
    header = f"### {digest.id}"
    if digest.name:
        header += f" — {digest.name}"
    lines = [header, ""]
    era_phase = "/".join(p for p in (digest.era, digest.phase) if p) or "unknown"
    lines.append(f"- era/phase: {era_phase}")
    lines.append(f"- active: {digest.window}")
    if digest.currency_index is not None:
        lines.append(f"- currency_index: {digest.currency_index:.2f}")
    if digest.function:
        lines.append(f"- function: {digest.function}")
    if digest.couplings:
        rendered = "; ".join(_render_coupling(c) for c in digest.couplings)
        lines.append(f"- couplings: {rendered}")
    if digest.tensions:
        lines.append("- tensions:")
        for tension in digest.tensions:
            lines.append(f"  - {_render_tension(tension)}")
    else:
        lines.append("- tensions: none recorded")
    lines.append("")
    return lines


def _render_coupling(coupling: DigestCoupling) -> str:
    bits = [coupling.target_id]
    detail = []
    if coupling.kind:
        detail.append(str(coupling.kind))
    if coupling.strength is not None:
        detail.append(f"{coupling.strength:.2f}")
    if coupling.cross_era:
        detail.append("cross-era")
    if detail:
        bits.append(f"({', '.join(detail)})")
    return " ".join(bits)


def _render_tension(tension: Tension) -> str:
    parts = []
    if tension.kind:
        parts.append(str(tension.kind))
    if tension.phase:
        parts.append(f"[{tension.phase}]")
    if tension.counterparty:
        parts.append(f"vs {tension.counterparty}")
    if tension.claim:
        parts.append(f"— {tension.claim}")
    if tension.rupture_signal:
        parts.append(f"(rupture signal: {tension.rupture_signal})")
    return " ".join(parts) if parts else "(unparsed)"


def render_jsonl(digests: Sequence[CardDigest], manifest_hash: str | None = None) -> str:
    """JSONL twin of the digest — a manifest record then one record per card."""
    manifest_hash = manifest_hash or corpus_manifest_hash(digests)
    lines = [
        json.dumps(
            {
                "type": "manifest",
                "corpus_manifest_hash": manifest_hash,
                "card_count": len(digests),
                "schema": "card_digest/v1",
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    ]
    for digest in digests:
        record = {"type": "card", **digest.model_dump(mode="json")}
        lines.append(json.dumps(record, ensure_ascii=False, sort_keys=True))
    return "\n".join(lines) + "\n"


def load_jsonl(text: str) -> tuple[str | None, list[CardDigest]]:
    """Inverse of :func:`render_jsonl` — ``(manifest_hash, digests)``."""
    manifest_hash: str | None = None
    digests: list[CardDigest] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(record, dict):
            continue
        if record.get("type") == "manifest":
            manifest_hash = record.get("corpus_manifest_hash")
            continue
        record.pop("type", None)
        try:
            digests.append(CardDigest.model_validate(record))
        except Exception:  # noqa: BLE001 — a malformed line must not sink a run
            continue
    return manifest_hash, digests


def render_context_index(
    digests: Sequence[CardDigest],
    *,
    max_chars: int = DEFAULT_CONTEXT_CHAR_BUDGET,
    function_chars: int = DEFAULT_INDEX_FUNCTION_CHARS,
) -> str:
    """One line per card, budgeted — the digest as it travels in-context.

    Cards are emitted in id order and dropped from the tail once ``max_chars``
    is reached; the header states how many were omitted so the model knows the
    index is partial and can fall back to ``query_*`` tools.
    """
    body_lines: list[str] = []
    used = 0
    omitted = 0
    for digest in digests:
        line = _render_index_line(digest, function_chars)
        if used + len(line) + 1 > max_chars:
            omitted += 1
            continue
        body_lines.append(line)
        used += len(line) + 1

    header = [
        f"CORPUS INDEX — {len(digests)} Machine Cards"
        + (f" ({omitted} omitted for length; use query_* tools to reach them)" if omitted else ""),
        "format: id | era/phase | active window | function | tensions",
    ]
    return "\n".join(header + body_lines)


def _render_index_line(digest: CardDigest, function_chars: int) -> str:
    era_phase = "/".join(p for p in (digest.era, digest.phase) if p) or "?"
    function = _truncate(digest.function, function_chars) if digest.function else ""
    line = f"{digest.id} | {era_phase} | {digest.window} | {function}"
    if digest.tensions:
        kinds = ",".join(t.kind or "?" for t in digest.tensions)
        line += f" | tensions: {kinds}"
    return line


__all__ = [
    "CardDigest",
    "DEFAULT_CONTEXT_CHAR_BUDGET",
    "DigestCoupling",
    "TENSION_FIELDS",
    "Tension",
    "build_corpus_digest",
    "card_digest",
    "corpus_manifest_hash",
    "load_jsonl",
    "one_line_function",
    "parse_tensions",
    "render_context_index",
    "render_jsonl",
    "render_markdown",
]
