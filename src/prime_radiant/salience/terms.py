"""Card → query terms, deterministically (WS2, plan §7).

Every salience number is attributed to a **term set**: the ordered list of
surface forms this project will look for when it asks the public record how
loud a machine was. The derivation is a pure function of the corpus row plus
the rule constants below — no model call, no network, no clock. That is what
makes ``term_set_id`` a usable join key: two runs over the same corpus produce
the same id, and a changed id is a real signal that the question changed.

The plan (§7) also floats "a model-expansion pass (synonyms, historical
spellings)". It is deliberately not implemented here. A model pass would make
term sets irreproducible, and the whole ledger keys on them; when it is wanted
it belongs behind the WS0 reasoning adapter as a *proposal* over these terms,
reviewed like any other proposal, not as a silent step in this function.

Rule set ``v1`` (bump :data:`TERM_RULES_VERSION` on any behaviour change — the
id folds it in, so a bump invalidates every cached series by construction):

==== ============================================================================
N1   **parentheticals** — delete every ``(...)`` span. Card names carry the
     founding year and a disambiguator there ("ChatGPT (OpenAI Conversational AI
     Product, 2022)"); the public record does not.
N2   **dash tail** — cut what remains at the first spaced em/en/hyphen dash. The
     tail of a card name is an editorial gloss ("… — World's First Formal Stock
     Exchange"), never a surface form anyone writes.

     *Order matters, and it is this way round because of a real miss.* Cutting
     the dash first strands an unbalanced paren whenever the dash lives inside
     a parenthetical — "Moonshot Kimi (Beijing — 2023)" became the query term
     ``Moonshot Kimi (Beijing``, which cost a request and could never hit.
     Removing parentheticals first makes the dash rule see only the prose it
     was written for. N7 also cuts any dangling unmatched bracket, as a belt.
N3   **segments** — split the result on ``" / "``. Slash names are two machines
     sharing a card ("ByteDance / TikTok Algorithm"), and the joined form is
     never a real surface form.
N4a  **generic-tail trim** — repeatedly drop a trailing word that is in
     ``generic_tail_words`` while ≥2 words remain. Card names end in an
     analyst's noun ("System", "Platform", "Lab"); the public record uses the
     proper noun. Both forms are kept — the trim is an *additional* candidate,
     never a replacement.
N4b  **head word** — the first word of any form of ≥3 words. Card names are
     compounds built by an analyst ("OpenAI Foundation Model Lab", "Twitter
     Public Discourse Platform"); the public record keeps the head and drops
     the qualifiers. Ranked *below* both fuller forms, so it is only ever
     reached when they have already missed. The ≥3-word floor is what stops it
     eating two-word proper names ("Bretton Woods" must not become "Bretton").
N5   **key instances** — ``notable_instances[i].name`` for the first
     ``max_instance_terms``, put through N1+N2. These are the events and
     sub-artifacts a card names as its own evidence.
N6   **id form** — the slug, minus the ``machine:`` prefix, a trailing year and
     a trailing ``-instance``/``-class``, hyphens to spaces, title-cased. Last
     in rank: title-casing every word is usually the wrong surface form, so
     this exists only so that a card with an unusable ``name`` still has one
     candidate.
N7   **normalize** — NFKC, drop any dangling unmatched bracket and everything
     after it, collapse whitespace, strip edge punctuation.
N8   **filter** — drop empty, shorter than ``min_term_chars``, purely numeric,
     listed in ``drop_terms``, or a case-insensitive duplicate (first wins).
N9   **order** — for each form in ``[base] + segments``, emit the form, its
     N4a trim and its N4b head word; then instance terms; then the id form.
     Truncated to ``max_terms``. Fuller forms always precede their own
     reductions, so budget is spent most-specific-first.
N10  **title candidates** — the subset of the ordered terms that could plausibly
     be an encyclopedia article title (no slash, no comma), truncated to
     ``max_title_attempts``. This is what bounds the request budget: a
     page-oriented source only ever tries these, in this order.
==== ============================================================================
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Sequence

TERM_RULES_VERSION = "v1"

# Defaults; every one of these is overridable from ``params:salience.terms``.
DEFAULT_GENERIC_TAIL_WORDS: tuple[str, ...] = (
    "algorithm",
    "apparatus",
    "class",
    "company",
    "complex",
    "corporation",
    "ecosystem",
    "engine",
    "framework",
    "gig",
    "industry",
    "infrastructure",
    "initiative",
    "instance",
    "lab",
    "laboratory",
    "machine",
    "network",
    "pipeline",
    "platform",
    "product",
    "program",
    "programme",
    "project",
    "protocol",
    "rideshare",
    "service",
    "services",
    "stack",
    "standard",
    "system",
)
DEFAULT_DROP_TERMS: tuple[str, ...] = ()
DEFAULT_MAX_TERMS = 8
DEFAULT_MAX_INSTANCE_TERMS = 3
DEFAULT_MAX_TITLE_ATTEMPTS = 3
DEFAULT_MIN_TERM_CHARS = 3
#: N4b floor. Two-word proper names ("Bretton Woods") must not lose their tail.
DEFAULT_HEAD_WORD_MIN_WORDS = 3

# N1: a dash that separates a name from its gloss is *spaced*. An unspaced
# hyphen is inside a compound ("Anglo-Dutch") and must survive.
_DASH_TAIL_RE = re.compile(r"\s+[—–-]\s+")
# N2: non-nested parenthetical spans, round and square.
_PARENS_RE = re.compile(r"\s*[(\[][^()\[\]]*[)\]]")
_WS_RE = re.compile(r"\s+")
_EDGE_PUNCT = " \t\n\r\"'“”‘’.,;:!?/\\|-–—_*"
_SEGMENT_RE = re.compile(r"\s+/\s+")
_TRAILING_YEAR_RE = re.compile(r"-(?:1[0-9]{3}|20[0-9]{2})$")
_TRAILING_KIND_RE = re.compile(r"-(?:instance|class|card)$")


@dataclass(frozen=True)
class TermSet:
    """The ordered surface forms attributed to one card.

    ``terms`` is the full ranked list (every source may use all of it);
    ``title_candidates`` is the bounded prefix a page-oriented source is
    allowed to spend requests on. ``term_set_id`` is content-addressed over
    the rule version, the card id and the terms, so it changes exactly when
    the question changes.
    """

    card_id: str
    terms: tuple[str, ...]
    title_candidates: tuple[str, ...]
    rules_version: str = TERM_RULES_VERSION
    provenance: Mapping[str, Any] = field(default_factory=dict)

    @property
    def term_set_id(self) -> str:
        payload = json.dumps(
            {
                "rules": self.rules_version,
                "card": self.card_id,
                "terms": list(self.terms),
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    @property
    def primary(self) -> str | None:
        return self.terms[0] if self.terms else None

    def as_dict(self) -> dict[str, Any]:
        return {
            "card_id": self.card_id,
            "term_set_id": self.term_set_id,
            "rules_version": self.rules_version,
            "terms": list(self.terms),
            "title_candidates": list(self.title_candidates),
            "provenance": dict(self.provenance),
        }

    @classmethod
    def from_dict(cls, d: Mapping[str, Any]) -> "TermSet":
        return cls(
            card_id=str(d["card_id"]),
            terms=tuple(d.get("terms") or ()),
            title_candidates=tuple(d.get("title_candidates") or ()),
            rules_version=str(d.get("rules_version") or TERM_RULES_VERSION),
            provenance=dict(d.get("provenance") or {}),
        )


# --------------------------------------------------------------------------- #
# String rules                                                                 #
# --------------------------------------------------------------------------- #


def _normalize(s: str) -> str:
    """N7 — NFKC, cut a dangling bracket, collapse whitespace, strip edges."""
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFKC", s)
    for opener in "([":
        if opener in s and s.count(opener) > s.count(")" if opener == "(" else "]"):
            s = s.split(opener, 1)[0]
    s = _WS_RE.sub(" ", s).strip()
    return s.strip(_EDGE_PUNCT).strip()


def strip_dash_tail(name: str) -> str:
    """N2 — keep the head of a spaced-dash name."""
    return _DASH_TAIL_RE.split(name, maxsplit=1)[0] if name else ""


def strip_parentheticals(name: str) -> str:
    """N1 — delete every ``(...)`` / ``[...]`` span."""
    return _PARENS_RE.sub("", name or "")


def base_form(name: str) -> str:
    """N1 then N2 then N7 — the card name reduced to a bare surface form.

    Parentheticals go first: a dash *inside* a parenthetical would otherwise
    strand an unbalanced bracket in the query term (see the module docstring).
    """
    return _normalize(strip_dash_tail(strip_parentheticals(name)))


def split_segments(base: str) -> list[str]:
    """N3 — split a slash name into its segments, in order."""
    return [seg for seg in (_normalize(s) for s in _SEGMENT_RE.split(base or "")) if seg]


def trim_generic_tail(term: str, generic: Iterable[str]) -> str:
    """N4a — drop trailing analyst nouns while at least two words remain."""
    generic_set = {g.lower() for g in generic}
    words = (term or "").split()
    while len(words) >= 2 and words[-1].strip(_EDGE_PUNCT).lower() in generic_set:
        words = words[:-1]
    return " ".join(words)


def head_word(term: str, *, min_words: int = 3) -> str:
    """N4b — the first word of a compound of ``min_words`` or more, else ``""``."""
    words = (term or "").split()
    return words[0] if len(words) >= min_words else ""


def _id_form(card_id: str) -> str:
    """N6 — the slug as a last-resort surface form."""
    slug = (card_id or "").split(":", 1)[-1]
    slug = _TRAILING_YEAR_RE.sub("", slug)
    slug = _TRAILING_KIND_RE.sub("", slug)
    slug = _TRAILING_YEAR_RE.sub("", slug)
    words = [w for w in slug.replace("_", "-").split("-") if w]
    return " ".join(w[:1].upper() + w[1:] for w in words)


def _is_plausible_title(term: str) -> bool:
    """N10 — could this be an encyclopedia article title?

    Slashes and commas mark a name this project composed (two machines on one
    card, or a card's own disambiguator), never a title the public record
    uses. Spending a request on one is a guaranteed 404.
    """
    return "/" not in term and "," not in term


# --------------------------------------------------------------------------- #
# Derivation                                                                   #
# --------------------------------------------------------------------------- #


def _card_payload(card: Mapping[str, Any]) -> dict[str, Any]:
    """Cards arrive either as a KG row (payload column) or as the card itself."""
    payload = card.get("payload")
    if isinstance(payload, str) and payload:
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            payload = None
    return payload if isinstance(payload, dict) else dict(card)


def derive_term_set(
    card: Mapping[str, Any],
    *,
    generic_tail_words: Sequence[str] | None = None,
    drop_terms: Sequence[str] | None = None,
    max_terms: int = DEFAULT_MAX_TERMS,
    max_instance_terms: int = DEFAULT_MAX_INSTANCE_TERMS,
    max_title_attempts: int = DEFAULT_MAX_TITLE_ATTEMPTS,
    min_term_chars: int = DEFAULT_MIN_TERM_CHARS,
    head_word_min_words: int = DEFAULT_HEAD_WORD_MIN_WORDS,
) -> TermSet:
    """Apply rules N1–N10 to one card row. See the module docstring."""
    generic = tuple(generic_tail_words if generic_tail_words is not None
                    else DEFAULT_GENERIC_TAIL_WORDS)
    dropped = {d.lower() for d in (drop_terms if drop_terms is not None
                                   else DEFAULT_DROP_TERMS)}

    payload = _card_payload(card)
    card_id = str(card.get("id") or payload.get("id") or "")
    raw_name = str(card.get("name") or payload.get("name") or "")

    base = base_form(raw_name)
    segments = split_segments(base)

    # N9 — rank. `ordered` may contain duplicates and rejects; N8 cleans up.
    ordered: list[str] = []
    for form in ([base] if base else []) + segments:
        ordered.append(form)
        ordered.append(trim_generic_tail(form, generic))
        ordered.append(head_word(form, min_words=head_word_min_words))

    instances = payload.get("notable_instances") or []
    instance_terms: list[str] = []
    if isinstance(instances, list):
        for inst in instances[: max(0, int(max_instance_terms))]:
            if not isinstance(inst, Mapping):
                continue
            term = base_form(str(inst.get("name") or ""))
            if term:
                instance_terms.append(term)
    ordered.extend(instance_terms)

    id_form = _id_form(card_id)
    if id_form:
        ordered.append(id_form)

    # N8 — filter + dedupe (case-insensitive, first occurrence wins).
    seen: set[str] = set()
    terms: list[str] = []
    for candidate in ordered:
        term = _normalize(candidate)
        if not term or len(term) < min_term_chars:
            continue
        if term.replace(" ", "").isdigit():
            continue
        key = term.casefold()
        if key in dropped or key in seen:
            continue
        seen.add(key)
        terms.append(term)
        if len(terms) >= max_terms:
            break

    title_candidates = tuple(
        t for t in terms if _is_plausible_title(t)
    )[: max(0, int(max_title_attempts))]

    return TermSet(
        card_id=card_id,
        terms=tuple(terms),
        title_candidates=title_candidates,
        provenance={
            "name": raw_name,
            "base": base,
            "segments": segments,
            "instance_terms": instance_terms,
            "id_form": id_form,
        },
    )


def derive_term_sets(
    cards: Iterable[Mapping[str, Any]],
    *,
    params: Mapping[str, Any] | None = None,
) -> list[TermSet]:
    """Derive a term set per card, sorted by ``card_id`` for run-to-run stability."""
    p = dict(params or {})
    out = [
        derive_term_set(
            card,
            generic_tail_words=p.get("generic_tail_words"),
            drop_terms=p.get("drop_terms"),
            max_terms=int(p.get("max_terms", DEFAULT_MAX_TERMS)),
            max_instance_terms=int(
                p.get("max_instance_terms", DEFAULT_MAX_INSTANCE_TERMS)
            ),
            max_title_attempts=int(
                p.get("max_title_attempts", DEFAULT_MAX_TITLE_ATTEMPTS)
            ),
            min_term_chars=int(p.get("min_term_chars", DEFAULT_MIN_TERM_CHARS)),
            head_word_min_words=int(
                p.get("head_word_min_words", DEFAULT_HEAD_WORD_MIN_WORDS)
            ),
        )
        for card in cards or []
    ]
    out = [ts for ts in out if ts.card_id]
    out.sort(key=lambda ts: ts.card_id)
    return out


__all__ = [
    "DEFAULT_DROP_TERMS",
    "DEFAULT_GENERIC_TAIL_WORDS",
    "DEFAULT_HEAD_WORD_MIN_WORDS",
    "DEFAULT_MAX_INSTANCE_TERMS",
    "DEFAULT_MAX_TERMS",
    "DEFAULT_MAX_TITLE_ATTEMPTS",
    "DEFAULT_MIN_TERM_CHARS",
    "TERM_RULES_VERSION",
    "TermSet",
    "base_form",
    "derive_term_set",
    "derive_term_sets",
    "head_word",
    "split_segments",
    "strip_dash_tail",
    "strip_parentheticals",
    "trim_generic_tail",
]
