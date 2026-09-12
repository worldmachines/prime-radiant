"""Edge-taxonomy extraction + strength_samples merge.

Spec: docs/CARD_TO_KG.md §4. Every edge carries
``(predicate, src, dst, weight, t_from, t_to)`` plus a kind-specific
``attrs`` JSON blob. Coupling edges additionally carry a
``strength_samples`` array built from per-snapshot overrides.

Continuous values flow through as edge weights, never bucketed.
"""

from __future__ import annotations

import hashlib
from typing import Any

from .shred import Triple

# ---------------------------------------------------------------------------- #
# Predicate → edge-kind mapping                                                #
# ---------------------------------------------------------------------------- #

# Predicates that produce graph edges. Anything not listed here is dropped
# (e.g. ``:hasName`` / ``:hasDescription`` are literals, not edges).
_LITERAL_PREDICATES: frozenset[str] = frozenset(
    {
        ":hasName",
        ":hasDescription",
        ":tEmerge",
        ":tActiveStart",
        ":tActiveEnd",
    }
)

# Internal predicate used by the shredder to carry snapshot-level
# coupling-strength overrides; consumed here, not emitted as an edge.
_OVERRIDE_PREDICATE = ":couplingStrengthOverride"

# Closed-set enum predicates → ``:holds-*`` property edges (§4).
# The key is the predicate emitted by the shredder; the value is the
# ``kind`` slug carried on the resulting edge row.
_ENUM_PREDICATE_TO_KIND: dict[str, str] = {
    ":hasMachineType": "machine_type",
    ":hasSubstrate": "substrate",
    ":hasPlasticity": "plasticity",
    ":hasParentMachine": "parent_machine",
    ":hasPhase": "phase_in_parent",
    ":hasPaceLayer": "pace_layer",
    ":hasMotor": "motor",
    ":hasWallersteinGeo": "wallerstein_geo",
    ":hasWallersteinFunc": "wallerstein_func",
    ":hasTepParadigm": "tep_paradigm",
    ":hasSecularCyclePhase": "secular_cycle_phase",
    ":hasGeelsLevel": "geels_level",
}


# ---------------------------------------------------------------------------- #
# Edge id minting                                                              #
# ---------------------------------------------------------------------------- #


def _edge_id(predicate: str, src: str, dst: Any, attrs: dict[str, Any]) -> str:
    """Deterministic edge id — stable across re-ingest of the same cards."""
    coupling_id = (attrs or {}).get("coupling_id") or ""
    payload = f"{predicate}|{src}|{dst}|{coupling_id}".encode()
    digest = hashlib.sha1(payload).hexdigest()[:16]
    return f"e-{digest}"


# ---------------------------------------------------------------------------- #
# Strength-sample merge                                                        #
# ---------------------------------------------------------------------------- #


def merge_strength_samples(
    base_strength: float | None,
    per_snapshot_strengths: list[tuple[int, float]],
) -> list[tuple[int, float]]:
    """Merge card-level coupling strength with per-snapshot overrides.

    Returns a sorted ``[(year, strength), ...]`` list ready for
    piecewise-linear interpolation. The card-level strength is *not*
    auto-inserted as a sample — it lives on the edge's ``weight`` field
    so out-of-window queries clamp to it cleanly (§4 last paragraph).
    Duplicate years are deduplicated by keeping the last sample seen.
    """
    seen: dict[int, float] = {}
    for year, strength in per_snapshot_strengths or []:
        if year is None or strength is None:
            continue
        try:
            seen[int(year)] = float(strength)
        except (TypeError, ValueError):
            continue
    return sorted(seen.items())


# ---------------------------------------------------------------------------- #
# Main entry                                                                   #
# ---------------------------------------------------------------------------- #


def extract_edges(
    triples: list[Triple],
) -> list[dict[str, Any]]:
    """Convert the triple stream into typed edge rows.

    The triple stream contains both "real" edges (e.g. ``:coupledTo``,
    ``:hasStateVar``) and the internal ``:couplingStrengthOverride``
    triples emitted by the shredder; the latter are consumed here to
    build ``strength_samples`` on the corresponding coupling edges.
    """
    # First pass: collect snapshot-level coupling-strength overrides keyed
    # by coupling_id.
    overrides: dict[str, list[tuple[int, float]]] = {}
    for _s, p, _o, attrs in triples:
        if p != _OVERRIDE_PREDICATE:
            continue
        cid = (attrs or {}).get("coupling_id")
        if not cid:
            continue
        year = (attrs or {}).get("year_from")
        strength = (attrs or {}).get("strength")
        if year is None or strength is None:
            continue
        overrides.setdefault(cid, []).append((int(year), float(strength)))

    # Second pass: emit edges.
    edges: list[dict[str, Any]] = []
    for s, p, o, attrs in triples:
        if p in _LITERAL_PREDICATES or p == _OVERRIDE_PREDICATE:
            continue

        attrs = attrs or {}
        edge = _build_edge(s, p, o, attrs, overrides)
        if edge is not None:
            edges.append(edge)

    return edges


def _build_edge(
    src: str,
    predicate: str,
    dst: Any,
    attrs: dict[str, Any],
    overrides: dict[str, list[tuple[int, float]]],
) -> dict[str, Any] | None:
    """Translate one triple into one edge row, dispatching on predicate."""
    if predicate == ":coupledTo":
        return _coupling_edge(src, predicate, dst, attrs, overrides, kind_attr="kind")
    if predicate == ":crossEraCoupledTo":
        return _coupling_edge(
            src, predicate, dst, attrs, overrides, kind_attr="kind"
        )
    if predicate == ":hasStateVar":
        return _build_row(
            src,
            predicate,
            dst,
            kind=None,
            weight=attrs.get("weight"),
            t_from=attrs.get("t_from"),
            t_to=attrs.get("t_to"),
            attrs=_keep(attrs, ("raw_value", "normalization_range")),
        )
    if predicate in _ENUM_PREDICATE_TO_KIND:
        return _build_row(
            src,
            f":holds-{_ENUM_PREDICATE_TO_KIND[predicate]}",
            dst,
            kind=_ENUM_PREDICATE_TO_KIND[predicate],
            weight=1.0,
            t_from=None,
            t_to=None,
            attrs={"value": attrs.get("value")},
        )
    if predicate == ":hasTool":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0,
            t_from=attrs.get("t_from"), t_to=attrs.get("t_to"),
            attrs=_keep(attrs, ("raw_name", "generation_id", "era")),
        )
    if predicate == ":hasSource":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0,
            t_from=None, t_to=None,
            attrs=_keep(attrs, ("raw_name",)),
        )
    if predicate == ":hasCommodity":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0,
            t_from=None, t_to=None,
            attrs=_keep(attrs, ("quantity", "unit", "year")),
        )
    if predicate in (":hasInput", ":hasOutput"):
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0, t_from=None, t_to=None,
            attrs=_keep(attrs, ("name", "flow_type", "delanda_flow", "is_flow",
                                "throughput_role")),
        )
    if predicate == ":hasSnapshot":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0,
            t_from=attrs.get("year_from"), t_to=attrs.get("year_to"),
            attrs=_keep(attrs, ("era", "phase", "regime")),
        )
    if predicate == ":precedes":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0, t_from=None, t_to=None, attrs={},
        )
    if predicate == ":inLandmark":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0, t_from=None, t_to=None, attrs={},
        )
    if predicate in (":succeeds", ":succeededBy"):
        return _build_row(
            src, predicate, dst,
            kind=attrs.get("succession_type"),
            weight=1.0, t_from=None, t_to=None,
            attrs=_keep(attrs, ("succession_type",)),
        )
    if predicate == ":hasLineage":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0, t_from=None, t_to=None, attrs={},
        )
    if predicate == ":hasInstance":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0,
            t_from=attrs.get("t_active_start"), t_to=attrs.get("t_active_end"),
            attrs=_keep(attrs, ("name", "index")),
        )
    if predicate == ":hasPlace":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0, t_from=None, t_to=None,
            attrs=_keep(attrs, ("lat", "lon", "place_id", "spatial_extent")),
        )
    if predicate == ":hasAdaptation":
        return _build_row(
            src, predicate, dst,
            kind=None, weight=1.0,
            t_from=attrs.get("year"), t_to=attrs.get("year"),
            attrs=_keep(attrs, ("year", "kind", "notes", "index")),
        )
    # Fallback — emit as a generic edge so nothing silently disappears.
    return _build_row(
        src, predicate, dst,
        kind=None, weight=None, t_from=None, t_to=None, attrs=dict(attrs),
    )


def _coupling_edge(
    src: str,
    predicate: str,
    dst: Any,
    attrs: dict[str, Any],
    overrides: dict[str, list[tuple[int, float]]],
    *,
    kind_attr: str,
) -> dict[str, Any]:
    cid = attrs.get("coupling_id")
    samples = merge_strength_samples(attrs.get("strength"), overrides.get(cid or "", []))
    return _build_row(
        src,
        predicate,
        dst,
        kind=attrs.get(kind_attr),
        weight=attrs.get("strength"),
        t_from=attrs.get("t_from"),
        t_to=attrs.get("t_to"),
        attrs={
            "coupling_id": cid,
            "causal_kind": attrs.get("causal_kind"),
            "path_type": attrs.get("path_type"),
            "observable_signal": attrs.get("observable_signal"),
            "confidence": attrs.get("confidence"),
            # v0.2 — which endpoint is the active party (schema
            # `RelationDirection`). `kg/shred.py` has emitted this on the triple
            # since WS-G (2026-09-08), but this allowlist dropped it, so the KG
            # never saw it. Added with the D4 backfill that first gives it
            # values (docs/PLAN_PROVENANCE_AND_GRAPH.md §6).
            "relation_direction": attrs.get("relation_direction"),
        },
        strength_samples=samples,
    )


def _keep(d: dict[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
    """Pick a subset of keys from ``d`` (None values included intentionally)."""
    return {k: d.get(k) for k in keys}


def _build_row(
    src: str,
    predicate: str,
    dst: Any,
    *,
    kind: str | None,
    weight: float | None,
    t_from: int | None,
    t_to: int | None,
    attrs: dict[str, Any],
    strength_samples: list[tuple[int, float]] | None = None,
) -> dict[str, Any]:
    return {
        "edge_id": _edge_id(predicate, src, dst, attrs),
        "src": src,
        "dst": dst if isinstance(dst, str) else str(dst),
        "predicate": predicate,
        "kind": kind,
        "weight": weight,
        "t_from": _to_int(t_from),
        "t_to": _to_int(t_to),
        "strength_samples": strength_samples or None,
        "attrs": attrs,
    }


def _to_int(v: Any) -> int | None:
    if v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


__all__ = ["extract_edges", "merge_strength_samples"]
