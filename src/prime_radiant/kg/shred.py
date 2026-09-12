"""RDF-style shredding of YAML Machine Cards into (s, p, o, attrs) triples.

Spec: docs/CARD_TO_KG.md §2. Each YAML key maps to a fixed predicate URI;
the mapping is one-to-one and frozen for v0.1.

The output is a flat list of 4-tuples ``(subject, predicate, object, attrs)``.
``attrs`` carries predicate-specific edge attributes (kind, strength,
t_from/t_to, weight, causal_kind, observable_signal, ...) that
``extract_edges`` consumes downstream.

The Pydantic schema in ``prime_radiant.schema`` spells the spec's
``succeeded_by`` (forward link) as ``preceded_by`` and the spec's
``succeeds`` (backward link) as ``successor_of`` — see ``kg/currency.py``.
Both spellings are honoured.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

# Subject identity is the card id verbatim (already URI-shaped: ``machine:<slug>``).

# §2 predicate vocabulary.  Closed map; v0.1.
PREDICATE_VOCAB: dict[str, str] = {
    "name": ":hasName",
    "description": ":hasDescription",
    "machine_type": ":hasMachineType",
    "substrate": ":hasSubstrate",
    "plasticity": ":hasPlasticity",
    "parent_machine": ":hasParentMachine",
    "phase_in_parent": ":hasPhase",
    "pace_layer": ":hasPaceLayer",
    "motor": ":hasMotor",
    "wallerstein_position_geographic": ":hasWallersteinGeo",
    "wallerstein_position_functional": ":hasWallersteinFunc",
    "tep_paradigm_primary": ":hasTepParadigm",
    "secular_cycle_phase": ":hasSecularCyclePhase",
    "geels_level": ":hasGeelsLevel",
    "t_emerge": ":tEmerge",
    "t_active_start": ":tActiveStart",
    "t_active_end": ":tActiveEnd",
    "state_variables": ":hasStateVar",
    "inputs": ":hasInput",
    "outputs": ":hasOutput",
    "tool_set_generations": ":hasTool",
    "sources": ":hasSource",
    "notable_instances": ":hasInstance",
    "couplings": ":coupledTo",
    "cross_era_couplings": ":crossEraCoupledTo",
    "successor_of": ":succeeds",
    "preceded_by": ":succeededBy",
    "identity_lineage_id": ":hasLineage",
    "phase_snapshots": ":hasSnapshot",
    "adaptation_events": ":hasAdaptation",
    "place_id": ":hasPlace",
}


Triple = tuple[str, str, Any, dict[str, Any]]


_SLUG_RE = re.compile(r"[^a-z0-9]+")

# Latin letters that carry no combining mark, so NFKD leaves them alone. Without
# these, "Gøsta" and "Gosta" slug differently and become two authors.
_TRANSLITERATE = {
    "ß": "ss",
    "ø": "o",
    "æ": "ae",
    "œ": "oe",
    "đ": "d",
    "ð": "d",
    "þ": "th",
    "ł": "l",
    "ı": "i",
    "ħ": "h",
    "ŋ": "n",
    "ŧ": "t",
}


def slugify(value: str) -> str:
    """Lower-case kebab slug used for URI suffixes.

    Accented Latin letters are folded to their ASCII base rather than dropped:
    "Coedès" gives ``coedes``, not ``coed-s``. This matters because the slug is
    the identity of an author, tool or commodity in the graph. Dropping the
    letter both mangles the slug and silently decides identity — "Müller" and
    "Möller" both became ``m-ller``, one node for two people, while "Gøsta" and
    "Gosta" became two nodes for one person.

    Folding is NFKD decomposition with the combining marks discarded, plus
    ``_TRANSLITERATE`` for the Latin letters that do not decompose. Non-Latin
    scripts still reduce to hyphens, since romanising them would invent a
    spelling nobody wrote; in this corpus they only ever appear as parentheticals
    beside a Latin name.
    """
    s = (value or "").lower().strip()
    s = "".join(_TRANSLITERATE.get(ch, ch) for ch in s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = _SLUG_RE.sub("-", s)
    return s.strip("-")


def _card_slug(card_id: str) -> str:
    """Strip a leading namespace prefix (``machine:``, ``place:``, ``path:``)
    from a card id, leaving the human-readable slug used in URI tails."""
    for prefix in ("machine:", "place:", "path:"):
        if card_id.startswith(prefix):
            return card_id[len(prefix):]
    return card_id


def snapshot_uri(card_id: str, era: str, phase: str, year_from: int | None) -> str:
    """Build the snapshot URI per §3."""
    yr = "na" if year_from is None else str(year_from)
    return f":snap-{_card_slug(card_id)}-{era}-{phase}-{yr}"


def author_uri(slug: str) -> str:
    return f":author-{slug}"


def tool_uri(slug: str) -> str:
    return f":tool-{slug}"


def commodity_uri(slug: str) -> str:
    return f":commodity-{slug}"


def place_uri(slug_or_synth: str) -> str:
    return f":place-{slug_or_synth}"


def lineage_uri(lineage_id: str) -> str:
    """``identity_lineage_id`` may already be raw text or a slug."""
    return f":lineage-{slugify(lineage_id)}"


def state_var_uri(name: str) -> str:
    return f":statevar-{slugify(name)}"


def property_uri(predicate_suffix: str, value: str) -> str:
    return f":{predicate_suffix}-{slugify(str(value))}"


def landmark_uri(era: str, phase: str) -> str:
    return f":landmark-{era}-{phase}"


# Closed-set enum predicates that produce :holds-* property edges.
# The suffix is the slug used inside the property URI.
_ENUM_PREDICATES: dict[str, str] = {
    "machine_type": "mt",
    "plasticity": "plasticity",
    "parent_machine": "era",
    "phase_in_parent": "phase",
    "pace_layer": "pacelayer",
    "motor": "motor",
    "wallerstein_position_geographic": "wallerstein-geo",
    "wallerstein_position_functional": "wallerstein-func",
    "tep_paradigm_primary": "tep",
    "secular_cycle_phase": "secularcycle",
    "geels_level": "geels",
}


def _enum_value(v: Any) -> str | None:
    """Coerce a Pydantic StrEnum (or string) to its raw value."""
    if v is None:
        return None
    if hasattr(v, "value"):
        v = v.value
    if isinstance(v, str):
        return v
    return None


def _resolve_author(raw: str, author_map: dict[str, str]) -> str:
    """Return the canonical author URI for a raw author string.

    Falls back to slugged identity when ``author_map`` is empty (graceful
    bootstrap mode); otherwise ``author_map`` must contain the lookup or
    the canonicalize pass would have raised.
    """
    if not raw:
        return author_uri("unknown")
    key = raw.lower().strip()
    slug = author_map.get(key) or slugify(raw)
    return author_uri(slug)


def _resolve_tool(raw: str, tool_map: dict[str, str]) -> str:
    if not raw:
        return tool_uri("unknown")
    key = raw.lower().strip()
    slug = tool_map.get(key) or slugify(raw)
    return tool_uri(slug)


def _resolve_commodity(raw: str, commodity_map: dict[str, str]) -> str:
    if not raw:
        return commodity_uri("unknown")
    key = raw.lower().strip()
    slug = commodity_map.get(key) or slugify(raw)
    return commodity_uri(slug)


def _place_uri_for_card(card: dict[str, Any]) -> str | None:
    """Card → place URI per §3 / §8.5.

    Prefers ``place_id`` (slugged); falls back to coarse-grid lat/lon.
    """
    pid = card.get("place_id")
    if pid:
        return place_uri(slugify(str(pid)))
    lat = card.get("lat")
    lon = card.get("lon")
    if lat is not None and lon is not None:
        return place_uri(f"{round(float(lat), 1)}-{round(float(lon), 1)}")
    return None


def shred_cards_to_triples(
    cards: list[dict[str, Any]],
    predicate_vocab: dict[str, str] | None = None,
    alias_maps: dict[str, dict[str, str]] | None = None,
) -> list[Triple]:
    """Convert each card into a flat triple list.

    Parameters
    ----------
    cards:
        List of raw card dicts (post-validation, pre-canonicalization).
    predicate_vocab:
        YAML-key → predicate URI map (§2). Defaults to ``PREDICATE_VOCAB``.
    alias_maps:
        Optional ``{"authors": raw→slug, "tools": raw→slug,
        "commodities": raw→slug}``. Missing kinds and missing keys fall
        back to ``slugify(raw)`` — empty-map graceful mode per §5.

    Returns
    -------
    list[Triple]
        Flat ``(subject, predicate, object, attrs)`` 4-tuples.
    """
    vocab = predicate_vocab or PREDICATE_VOCAB
    maps = alias_maps or {}
    author_map = maps.get("authors") or {}
    tool_map = maps.get("tools") or {}
    commodity_map = maps.get("commodities") or {}

    triples: list[Triple] = []

    for card in cards:
        card_id = card.get("id")
        if not card_id:
            continue
        _shred_one(
            card,
            card_id,
            vocab,
            author_map=author_map,
            tool_map=tool_map,
            commodity_map=commodity_map,
            triples=triples,
        )

    return triples


def _shred_one(
    card: dict[str, Any],
    card_id: str,
    vocab: dict[str, str],
    *,
    author_map: dict[str, str],
    tool_map: dict[str, str],
    commodity_map: dict[str, str],
    triples: list[Triple],
) -> None:
    """Emit triples for one card. Mutates ``triples`` in place."""
    bnode_counter = 0

    def _next_bnode(prefix: str) -> str:
        nonlocal bnode_counter
        bnode_counter += 1
        return f"_:{prefix}-{_card_slug(card_id)}-{bnode_counter}"

    # --- literal-style predicates ----------------------------------------- #
    for key in ("name", "description", "t_emerge", "t_active_start", "t_active_end"):
        v = card.get(key)
        if v is None:
            continue
        triples.append((card_id, vocab.get(key, f":{key}"), v, {}))

    # --- enum / property edges (:holds-*) --------------------------------- #
    for key, suffix in _ENUM_PREDICATES.items():
        v = _enum_value(card.get(key))
        if v is None:
            continue
        triples.append((
            card_id,
            vocab.get(key, f":has-{suffix}"),
            property_uri(suffix, v),
            {"value": v},
        ))

    # substrate is a list of enum values
    for s in card.get("substrate") or []:
        sv = _enum_value(s)
        if sv is None:
            continue
        triples.append((
            card_id,
            vocab["substrate"],
            property_uri("substrate", sv),
            {"value": sv},
        ))

    # --- place ------------------------------------------------------------- #
    p_uri = _place_uri_for_card(card)
    if p_uri is not None:
        triples.append((card_id, vocab["place_id"], p_uri, {
            "lat": card.get("lat"),
            "lon": card.get("lon"),
            "place_id": card.get("place_id"),
            "spatial_extent": _enum_value(card.get("spatial_extent")),
        }))

    # --- state variables (card-level) ------------------------------------- #
    for sv in card.get("state_variables") or []:
        name = sv.get("name")
        if not name:
            continue
        value = sv.get("value")
        weight = _normalize_state_value(value, sv.get("normalization_range"))
        triples.append((
            card_id,
            vocab["state_variables"],
            state_var_uri(name),
            {
                "weight": weight,
                "raw_value": value,
                "normalization_range": sv.get("normalization_range"),
                "t_from": card.get("t_active_start"),
                "t_to": card.get("t_active_end"),
            },
        ))

    # --- inputs / outputs as throughput blank nodes ----------------------- #
    for kind_key, predicate_key in (("inputs", "inputs"), ("outputs", "outputs")):
        for tp in card.get(kind_key) or []:
            bnode = _next_bnode("tp")
            triples.append((
                card_id,
                vocab[predicate_key],
                bnode,
                {
                    "name": tp.get("name"),
                    "flow_type": _enum_value(tp.get("flow_type")),
                    "delanda_flow": _enum_value(tp.get("delanda_flow")),
                    "is_flow": tp.get("is_flow"),
                    "throughput_role": kind_key,
                },
            ))
            commodity = _enum_value(tp.get("commodity"))
            if commodity:
                triples.append((
                    bnode,
                    ":hasCommodity",
                    _resolve_commodity(commodity, commodity_map),
                    {
                        "quantity": tp.get("quantity"),
                        "unit": tp.get("unit"),
                        "year": tp.get("year"),
                    },
                ))

    # --- tool generations -------------------------------------------------- #
    for gen in card.get("tool_set_generations") or []:
        yr = gen.get("year_range")
        t_from = yr[0] if isinstance(yr, (list, tuple)) and len(yr) >= 1 else None
        t_to = yr[1] if isinstance(yr, (list, tuple)) and len(yr) >= 2 else None
        for tool_name in gen.get("tools") or []:
            triples.append((
                card_id,
                vocab["tool_set_generations"],
                _resolve_tool(tool_name, tool_map),
                {
                    "raw_name": tool_name,
                    "t_from": t_from,
                    "t_to": t_to,
                    "generation_id": gen.get("generation_id"),
                    "era": _enum_value(gen.get("era")),
                },
            ))

    # --- sources / authors ------------------------------------------------- #
    seen_authors: set[str] = set()
    for src in card.get("sources") or []:
        author = src.get("author")
        if not author:
            continue
        a_uri = _resolve_author(author, author_map)
        # Deduplicate per-card so we don't emit the same :hasSource edge twice
        # when the same author authored multiple works.
        if a_uri in seen_authors:
            continue
        seen_authors.add(a_uri)
        triples.append((
            card_id,
            vocab["sources"],
            a_uri,
            {"raw_name": author},
        ))

    # --- notable instances ------------------------------------------------- #
    for i, inst in enumerate(card.get("notable_instances") or []):
        inst_id = inst.get("instance_id")
        inst_uri = (
            f"machine:{inst_id}" if inst_id else _next_bnode("inst")
        )
        triples.append((
            card_id,
            vocab["notable_instances"],
            inst_uri,
            {
                "name": inst.get("name"),
                "t_active_start": inst.get("t_active_start"),
                "t_active_end": inst.get("t_active_end"),
                "index": i,
            },
        ))

    # --- intra-era couplings ---------------------------------------------- #
    for coupling in card.get("couplings") or []:
        target = coupling.get("target_id")
        if not target:
            continue
        tw = coupling.get("temporal_window")
        t_from = tw[0] if isinstance(tw, (list, tuple)) and len(tw) >= 1 else None
        t_to = tw[1] if isinstance(tw, (list, tuple)) and len(tw) >= 2 else None
        triples.append((
            card_id,
            vocab["couplings"],
            target,
            {
                "coupling_id": coupling.get("id"),
                "kind": coupling.get("kind"),
                "strength": coupling.get("strength"),
                "t_from": t_from,
                "t_to": t_to,
                "causal_kind": _enum_value(coupling.get("causal_kind")),
                "confidence": coupling.get("confidence"),
                # v0.2 — which endpoint is the active party (schema
                # `RelationDirection`). Plumbed 2026-09-08 (WS-G); before
                # this the attribute enumeration silently dropped it.
                "relation_direction": _enum_value(coupling.get("relation_direction")),
            },
        ))

    # --- cross-era couplings ---------------------------------------------- #
    for coupling in card.get("cross_era_couplings") or []:
        target = coupling.get("target_id")
        if not target:
            continue
        tw = coupling.get("temporal_window")
        t_from = tw[0] if isinstance(tw, (list, tuple)) and len(tw) >= 1 else None
        t_to = tw[1] if isinstance(tw, (list, tuple)) and len(tw) >= 2 else None
        triples.append((
            card_id,
            vocab["cross_era_couplings"],
            target,
            {
                "coupling_id": coupling.get("id"),
                "kind": _enum_value(coupling.get("kind")),
                "path_type": _enum_value(coupling.get("path_type")),
                "strength": coupling.get("strength"),
                "t_from": t_from,
                "t_to": t_to,
                "observable_signal": coupling.get("observable_signal"),
                "causal_kind": _enum_value(coupling.get("causal_kind")),
                "confidence": coupling.get("confidence"),
                "relation_direction": _enum_value(coupling.get("relation_direction")),
            },
        ))

    # --- lineage links ----------------------------------------------------- #
    for pred_id in card.get("successor_of") or []:
        if pred_id:
            triples.append((
                card_id,
                vocab["successor_of"],
                pred_id if pred_id.startswith("machine:") else f"machine:{pred_id}",
                {"succession_type": _enum_value(card.get("succession_type"))},
            ))
    for succ_id in card.get("preceded_by") or []:
        if succ_id:
            triples.append((
                card_id,
                vocab["preceded_by"],
                succ_id if succ_id.startswith("machine:") else f"machine:{succ_id}",
                {"succession_type": _enum_value(card.get("succession_type"))},
            ))

    lin = card.get("identity_lineage_id")
    if lin:
        triples.append((card_id, vocab["identity_lineage_id"], lineage_uri(lin), {}))

    # --- phase snapshots --------------------------------------------------- #
    for snap in card.get("phase_snapshots") or []:
        era = _enum_value(snap.get("era")) or "na"
        phase = _enum_value(snap.get("phase")) or "na"
        yr = snap.get("year_range")
        year_from = yr[0] if isinstance(yr, (list, tuple)) and len(yr) >= 1 else None
        year_to = yr[1] if isinstance(yr, (list, tuple)) and len(yr) >= 2 else None
        snap_uri = snapshot_uri(card_id, era, phase, year_from)

        triples.append((
            card_id,
            vocab["phase_snapshots"],
            snap_uri,
            {
                "era": era,
                "phase": phase,
                "year_from": year_from,
                "year_to": year_to,
                "regime": _enum_value(snap.get("regime")),
            },
        ))
        # snapshot → era-phase landmark
        triples.append((
            snap_uri,
            ":inLandmark",
            landmark_uri(era, phase),
            {},
        ))
        # snapshot-level state variables -> :hasStateVar edges from the snapshot
        for ssv in snap.get("state_variables") or []:
            name = ssv.get("name")
            if not name:
                continue
            value = ssv.get("value")
            weight = _normalize_state_value(value, ssv.get("normalization_range"))
            triples.append((
                snap_uri,
                ":hasStateVar",
                state_var_uri(name),
                {
                    "weight": weight,
                    "raw_value": value,
                    "normalization_range": ssv.get("normalization_range"),
                    "t_from": year_from,
                    "t_to": year_to,
                },
            ))
        # per-snapshot coupling_strengths overrides (consumed by extract_edges)
        for cid, strength in (snap.get("coupling_strengths") or {}).items():
            triples.append((
                snap_uri,
                ":couplingStrengthOverride",
                cid,
                {
                    "coupling_id": cid,
                    "strength": strength,
                    "year_from": year_from,
                },
            ))

    # within-card snapshot ordering (:precedes)
    snaps = card.get("phase_snapshots") or []
    if len(snaps) >= 2:
        # sort by year_from for the precedes chain
        ordered = sorted(
            (s for s in snaps if isinstance(s.get("year_range"), (list, tuple))
             and len(s["year_range"]) >= 1),
            key=lambda s: (s["year_range"][0] or 0),
        )
        for prev, curr in zip(ordered, ordered[1:]):
            prev_uri = snapshot_uri(
                card_id,
                _enum_value(prev.get("era")) or "na",
                _enum_value(prev.get("phase")) or "na",
                prev["year_range"][0],
            )
            curr_uri = snapshot_uri(
                card_id,
                _enum_value(curr.get("era")) or "na",
                _enum_value(curr.get("phase")) or "na",
                curr["year_range"][0],
            )
            triples.append((prev_uri, ":precedes", curr_uri, {}))

    # --- adaptation events ------------------------------------------------- #
    for j, adapt in enumerate(card.get("adaptation_events") or []):
        bnode = _next_bnode("adapt")
        triples.append((
            card_id,
            vocab["adaptation_events"],
            bnode,
            {
                "year": adapt.get("year"),
                "kind": adapt.get("kind"),
                "notes": adapt.get("notes"),
                "index": j,
            },
        ))


def _normalize_state_value(
    value: Any, normalization_range: Any
) -> float | None:
    """Project a state-var value into [0, 1] using its normalization range.

    Returns ``None`` for non-numeric values (bool / str / dict state vars).
    Per §7, bools and categoricals are carried as raw on the edge payload
    but receive no normalized weight.
    """
    if value is None or isinstance(value, bool):
        return None
    if not isinstance(value, (int, float)):
        return None
    if not isinstance(normalization_range, (list, tuple)) or len(normalization_range) < 2:
        # Default range — assume [0, 1] for the many *_index / *_score fields.
        return max(0.0, min(1.0, float(value)))
    lo, hi = normalization_range[0], normalization_range[1]
    if lo is None or hi is None or hi == lo:
        return max(0.0, min(1.0, float(value)))
    norm = (float(value) - float(lo)) / (float(hi) - float(lo))
    return max(0.0, min(1.0, norm))


__all__ = [
    "PREDICATE_VOCAB",
    "Triple",
    "slugify",
    "snapshot_uri",
    "author_uri",
    "tool_uri",
    "commodity_uri",
    "place_uri",
    "lineage_uri",
    "state_var_uri",
    "property_uri",
    "landmark_uri",
    "shred_cards_to_triples",
]
