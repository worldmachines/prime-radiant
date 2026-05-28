"""Node-taxonomy extraction from the triple stream.

Spec: docs/CARD_TO_KG.md §3. Eleven node kinds, identified by URI
prefix:

* ``machine:<slug>``            → card (payload = full card dump)
* ``:snap-...``                 → snapshot (payload = snapshot dict)
* ``:place-...``                → place (payload = lat/lon/spatial_extent)
* ``:landmark-{era}-{phase}``   → landmark
* ``:lineage-...``              → lineage
* ``:author-...``               → author
* ``:tool-...``                 → tool
* ``:commodity-...``            → commodity
* ``:statevar-...``             → statevar (payload = name)
* ``_:tp-...``                  → throughput (payload = attrs)
* ``_:adapt-...``               → adaptation (payload = attrs)
* any other ``:...``            → property (payload = {predicate, value})

Card-kind URIs that don't appear in the cards collection (forward
references to as-yet-unwritten machines) get ``kind="card"`` and an
empty payload — the row still exists so downstream queries don't break
on dangling foreign keys.
"""

from __future__ import annotations

from typing import Any

from .shred import Triple, _card_slug, snapshot_uri

# Predicates whose object is a literal value (string, int) or an internal
# coupling-id reference. These objects are NOT URIs and must not be
# visited as nodes.
_NON_ENTITY_OBJECT_PREDICATES: frozenset[str] = frozenset(
    {
        ":hasName",
        ":hasDescription",
        ":tEmerge",
        ":tActiveStart",
        ":tActiveEnd",
        ":couplingStrengthOverride",
    }
)


# ---------------------------------------------------------------------------- #
# URI → kind classification                                                    #
# ---------------------------------------------------------------------------- #

# Prefix → (kind, suffix-aware payload). Order matters — longer prefixes first.
_PREFIX_KINDS: tuple[tuple[str, str], ...] = (
    ("machine:", "card"),
    # A handful of cards in the curated set use the `place:` or `path:`
    # namespace (e.g. `place:amsterdam-1650`) instead of `machine:`.
    # Treat them as card-kind nodes so downstream lookups don't lose them.
    ("place:", "card"),
    ("path:", "card"),
    (":snap-", "snapshot"),
    (":landmark-", "landmark"),
    (":lineage-", "lineage"),
    (":author-", "author"),
    (":tool-", "tool"),
    (":commodity-", "commodity"),
    (":statevar-", "statevar"),
    (":place-", "place"),
    ("_:tp-", "throughput"),
    ("_:adapt-", "adaptation"),
    ("_:inst-", "instance"),
)


def classify_uri(uri: str) -> str:
    """Return the node kind for a URI per §3."""
    for prefix, kind in _PREFIX_KINDS:
        if uri.startswith(prefix):
            return kind
    if uri.startswith(":"):
        return "property"
    if uri.startswith("_:"):
        return "throughput"
    return "unknown"


# ---------------------------------------------------------------------------- #
# Snapshot URI → snapshot dict index                                            #
# ---------------------------------------------------------------------------- #


def _index_snapshots(cards: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Build snapshot URI → snapshot dict using the same URI scheme as
    :func:`prime_radiant.kg.shred.snapshot_uri`."""
    out: dict[str, dict[str, Any]] = {}
    for card in cards:
        card_id = card.get("id")
        if not card_id:
            continue
        for snap in card.get("phase_snapshots") or []:
            era = _enum_value(snap.get("era")) or "na"
            phase = _enum_value(snap.get("phase")) or "na"
            yr = snap.get("year_range")
            year_from = (
                yr[0] if isinstance(yr, (list, tuple)) and len(yr) >= 1 else None
            )
            uri = snapshot_uri(card_id, era, phase, year_from)
            # Attach the parent card id so downstream consumers (the
            # `snapshots` DuckDB row) can fill the foreign key.
            payload = dict(snap)
            payload["_card_id"] = card_id
            out[uri] = payload
    return out


def _enum_value(v: Any) -> str | None:
    if v is None:
        return None
    if hasattr(v, "value"):
        v = v.value
    if isinstance(v, str):
        return v
    return None


# ---------------------------------------------------------------------------- #
# Payload helpers per kind                                                     #
# ---------------------------------------------------------------------------- #


def _property_payload(uri: str, attrs_seen: dict[str, Any]) -> dict[str, Any]:
    """Compose ``{predicate, value}`` for a property URI.

    The triple stream already carries the value in ``attrs['value']`` for
    enum-edges; we extract that. The predicate name is the URI prefix
    (``:motor-pull`` → predicate ``:hasMotor``-style suffix ``motor``).
    """
    # URI shape: ":motor-pull" → suffix "motor", value "pull"
    body = uri.lstrip(":")
    if "-" in body:
        suffix, _, value = body.partition("-")
    else:
        suffix, value = body, ""
    return {
        "predicate_suffix": suffix,
        "value": attrs_seen.get("value", value),
    }


def _place_payload(attrs_seen: dict[str, Any]) -> dict[str, Any]:
    return {
        "lat": attrs_seen.get("lat"),
        "lon": attrs_seen.get("lon"),
        "place_id": attrs_seen.get("place_id"),
        "spatial_extent": attrs_seen.get("spatial_extent"),
    }


def _landmark_payload(uri: str) -> dict[str, Any]:
    body = uri[len(":landmark-"):]
    if "-" in body:
        era, _, phase = body.partition("-")
    else:
        era, phase = body, ""
    return {"era": era, "phase": phase}


def _statevar_payload(uri: str) -> dict[str, Any]:
    return {"name": uri[len(":statevar-"):]}


# ---------------------------------------------------------------------------- #
# Main entry                                                                   #
# ---------------------------------------------------------------------------- #


def extract_nodes(
    triples: list[Triple],
    cards: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Walk the triple stream and emit one row per distinct URI.

    Each row has ``uri``, ``kind``, ``payload``. Payload shape varies by
    kind; see module docstring.
    """
    cards = cards or []
    card_index = {c["id"]: c for c in cards if c.get("id")}
    snapshot_index = _index_snapshots(cards)

    # Accumulator: URI → attrs-seen dict (the *last* edge attrs that
    # referenced this URI as a subject/object, used for property/place
    # payloads).
    seen: dict[str, dict[str, Any]] = {}
    order: list[str] = []

    def _visit(uri: Any, attrs: dict[str, Any]) -> None:
        if not isinstance(uri, str) or not uri:
            return
        if uri not in seen:
            seen[uri] = {}
            order.append(uri)
        # Merge attrs forward so later triples can fill in payload hints.
        for k, v in (attrs or {}).items():
            if v is not None and k not in seen[uri]:
                seen[uri][k] = v

    for s, p, o, attrs in triples:
        _visit(s, attrs)
        if p not in _NON_ENTITY_OBJECT_PREDICATES:
            _visit(o, attrs)

    rows: list[dict[str, Any]] = []
    for uri in order:
        kind = classify_uri(uri)
        payload: dict[str, Any] | None
        attrs = seen[uri]
        if kind == "card":
            payload = card_index.get(uri)
            # If unresolved (forward ref), keep the URI as a stub row.
            if payload is None:
                payload = {"id": uri, "_resolved": False}
        elif kind == "snapshot":
            payload = snapshot_index.get(uri) or {}
        elif kind == "place":
            payload = _place_payload(attrs)
        elif kind == "landmark":
            payload = _landmark_payload(uri)
        elif kind == "statevar":
            payload = _statevar_payload(uri)
        elif kind == "lineage":
            payload = {"slug": uri[len(":lineage-"):]}
        elif kind == "author":
            payload = {"slug": uri[len(":author-"):], "raw_name": attrs.get("raw_name")}
        elif kind == "tool":
            payload = {"slug": uri[len(":tool-"):], "raw_name": attrs.get("raw_name")}
        elif kind == "commodity":
            payload = {"slug": uri[len(":commodity-"):]}
        elif kind == "property":
            payload = _property_payload(uri, attrs)
        elif kind in ("throughput", "adaptation", "instance"):
            payload = dict(attrs)
        else:
            payload = dict(attrs) if attrs else None
        rows.append({"uri": uri, "kind": kind, "payload": payload})
    return rows


__all__ = ["classify_uri", "extract_nodes"]
