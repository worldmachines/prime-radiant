"""Deterministic per-snapshot state embedding.

Spec: docs/CARD_TO_KG.md §7. 53 dimensions:

  - 23 normalized state-variable values (each min-max normalized to
    [0, 1] using the StateVariable's own ``normalization_range`` when
    present; fallback range is [0, 1])
  - 3 era one-hot (MM, DM, LM)
  - 3 phase one-hot (dawn, day, dusk; non-canonical phases like
    ``gramsci_gap`` / ``periphery_irruption`` produce all-zeros)
  - 1 currency_index
  - 23 mask bits (1 = the value was present, 0 = filled with 0.0)

The exact 23 state vars chosen from the 51-name canonical registry are
frozen as ``CANONICAL_23`` below; the choice is documented as a working
assumption in ``docs/CARD_TO_KG_QUESTIONS.md`` Q7 because the spec text
says "23" but the schema registers 51 vars without nominating which 23.

Card-level vector = the latest snapshot whose ``year_from`` is ≤
``ref_year``. If no snapshot exists for the card, all 53 dims are zero
except the era/phase one-hots derived from the card-level
``parent_machine`` / ``phase_in_parent`` and the currency_index.
"""

from __future__ import annotations

from typing import Any

from prime_radiant.kg.currency import currency_index as _currency_index

STATE_EMB_DIM = 53

# Frozen ordering — DO NOT REORDER. Pinned by storage shape FLOAT[53] in
# init_db.py. Composition: MM-core (7) + DM-core (7) + LM-core (6) +
# 3 cross-cutting (opp_strength, gravitational_weight,
# delanda_territorialization) = 23. See CARD_TO_KG_QUESTIONS Q7.
CANONICAL_23: tuple[str, ...] = (
    # MM core
    "legibility_coverage",
    "cadastral_coverage",
    "print_titles_per_capita",
    "fiat_progress_credibility",
    "mm_byproduct_load",
    "narrative_coherence",
    "excess_complexity_index",
    # DM core
    "pluralism_index",
    "argument_of_progress_adoption",
    "push_fragmentation_count",
    "ontological_doubt_prevalence",
    "zombie_persistence_index",
    "plasticity_demand",
    "heretic_density",
    # LM core
    "capture_resistance_index",
    "generative_ai_soc_proximity",
    "new_nature_density",
    "liveness_temporal_coupling",
    "rewilding_fraction",
    "self_organized_criticality_proximity",
    # Cross-cutting (frequently present across all eras)
    "opp_strength",
    "gravitational_weight",
    "delanda_territorialization",
)
assert len(CANONICAL_23) == 23

_ERA_ORDER: tuple[str, ...] = ("MM", "DM", "LM")
_PHASE_ORDER: tuple[str, ...] = ("dawn", "day", "dusk")


def _normalize(value: float, rng: tuple[float, float] | None) -> float:
    """Min-max normalize ``value`` to [0, 1]; clamp out-of-range values."""
    lo, hi = (rng if rng is not None else (0.0, 1.0))
    if hi == lo:
        return 0.0
    v = (float(value) - float(lo)) / (float(hi) - float(lo))
    if v < 0.0:
        return 0.0
    if v > 1.0:
        return 1.0
    return v


def _coerce_numeric(value: Any) -> float | None:
    """Map a StateVariable value (float / int / bool / str) to a float.

    Booleans become 0/1; strings that don't parse return None.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _sv_by_name(state_variables: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Index ``state_variables`` by their ``name`` field, last write wins."""
    out: dict[str, dict[str, Any]] = {}
    for sv in state_variables or []:
        name = sv.get("name")
        if isinstance(name, str):
            out[name] = sv
    return out


def _one_hot(value: Any, order: tuple[str, ...]) -> list[float]:
    out = [0.0] * len(order)
    if value is None:
        return out
    v = str(value)
    if v in order:
        out[order.index(v)] = 1.0
    return out


def _state_var_block(
    state_variables: list[dict[str, Any]] | None,
) -> tuple[list[float], list[float]]:
    """Return ``(values_23, mask_23)`` from a state_variables list."""
    by_name = _sv_by_name(state_variables or [])
    values: list[float] = []
    masks: list[float] = []
    for name in CANONICAL_23:
        sv = by_name.get(name)
        if sv is None:
            values.append(0.0)
            masks.append(0.0)
            continue
        raw = _coerce_numeric(sv.get("value"))
        if raw is None:
            values.append(0.0)
            masks.append(0.0)
            continue
        rng = sv.get("normalization_range")
        if isinstance(rng, (list, tuple)) and len(rng) == 2:
            rng_t: tuple[float, float] | None = (float(rng[0]), float(rng[1]))
        else:
            rng_t = None
        values.append(_normalize(raw, rng_t))
        masks.append(1.0)
    return values, masks


def compute_state_emb_for_snapshot(
    snapshot: dict[str, Any],
    card: dict[str, Any],
    ref_year: int,
) -> list[float]:
    """Compute the 53-dim deterministic vector for one snapshot.

    The snapshot supplies the state_variables + era/phase; the card
    supplies the inputs to ``currency_index``.
    """
    values, masks = _state_var_block(snapshot.get("state_variables"))
    era_oh = _one_hot(snapshot.get("era"), _ERA_ORDER)
    phase_oh = _one_hot(snapshot.get("phase"), _PHASE_ORDER)
    ci = float(_currency_index(card, ref_year=ref_year))
    vec = values + era_oh + phase_oh + [ci] + masks
    assert len(vec) == STATE_EMB_DIM, f"state_emb has {len(vec)} dims, expected {STATE_EMB_DIM}"
    return vec


def _latest_snapshot(
    snapshots: list[dict[str, Any]] | None, ref_year: int
) -> dict[str, Any] | None:
    """Return the snapshot with the largest ``year_from`` ≤ ``ref_year``."""
    if not snapshots:
        return None
    eligible: list[tuple[int, dict[str, Any]]] = []
    for snap in snapshots:
        yr = snap.get("year_range")
        year_from = None
        if isinstance(yr, (list, tuple)) and len(yr) >= 1 and yr[0] is not None:
            year_from = int(yr[0])
        elif snap.get("year_from") is not None:
            year_from = int(snap["year_from"])
        if year_from is None or year_from > ref_year:
            continue
        eligible.append((year_from, snap))
    if not eligible:
        return None
    eligible.sort(key=lambda p: p[0])
    return eligible[-1][1]


def compute_state_emb_for_card(
    card: dict[str, Any],
    ref_year: int,
) -> list[float]:
    """Card-level vector = latest snapshot ≤ ``ref_year``.

    If the card has no eligible snapshot, build a degenerate 53-dim
    vector from the card-level era/phase + currency_index alone (all
    state-var dims are zero with mask 0).
    """
    snapshots = card.get("phase_snapshots") or []
    snap = _latest_snapshot(snapshots, ref_year)
    if snap is not None:
        return compute_state_emb_for_snapshot(snap, card, ref_year)

    era_oh = _one_hot(card.get("parent_machine"), _ERA_ORDER)
    phase_oh = _one_hot(card.get("phase_in_parent"), _PHASE_ORDER)
    ci = float(_currency_index(card, ref_year=ref_year))
    values = [0.0] * len(CANONICAL_23)
    masks = [0.0] * len(CANONICAL_23)
    vec = values + era_oh + phase_oh + [ci] + masks
    assert len(vec) == STATE_EMB_DIM
    return vec


# --- Legacy / spec-friendly aliases ---------------------------------------- #
# The task brief uses ``state_emb_snapshot`` / ``state_emb_card``; expose
# them as thin aliases over the canonical names above.


def state_emb_snapshot(
    snapshot: dict[str, Any],
    card: dict[str, Any],
    ref_year: int,
) -> list[float]:
    return compute_state_emb_for_snapshot(snapshot, card, ref_year)


def state_emb_card(card: dict[str, Any], ref_year: int) -> list[float]:
    return compute_state_emb_for_card(card, ref_year)


__all__ = [
    "STATE_EMB_DIM",
    "CANONICAL_23",
    "compute_state_emb_for_snapshot",
    "compute_state_emb_for_card",
    "state_emb_snapshot",
    "state_emb_card",
]
