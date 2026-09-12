"""Arrow-of-time invariants for Machine Card ingestion.

Spec: docs/CARD_TO_KG.md §8.1. Three invariants:

  (a) A ``Coupling.t_from`` cannot precede either the source or the
      destination card's ``t_active_start``.
  (b) A ``succeeds`` / ``succeeded_by`` link must point from a card with
      a *later* ``t_active_start`` to one with an earlier one
      (concretely: ``B.t_active_start`` must NOT be greater than
      ``A.t_active_start`` if A succeeds B).
  (c) A ``phase_snapshot``'s ``year_range[1]`` must not exceed the
      card's ``t_active_end`` (when ``t_active_end`` is non-null).

This module is pure: it takes a list of card dicts and returns a list of
typed ``ValidationError`` instances. The caller decides what to do with
them (write to ``data/ingest_errors.json``, fail the pipeline, etc.).
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.
# The current `prime_radiant.schema.Machine` exists but the ingest layer is
# intentionally type-loose to admit pre-validation dicts, partial stubs, and
# round-trips through YAML.

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ValidationError:
    """A single arrow-of-time violation on a card.

    ``field_path`` is a dotted/indexed JSON-pointer-style path into the
    offending card (e.g. ``couplings[2].temporal_window``).
    """

    card_id: str
    field_path: str
    rule_violated: str
    value: Any


# --- helpers ---------------------------------------------------------------- #


def _index_cards(cards: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Build an id → card lookup, ignoring cards with no ``id`` field."""
    by_id: dict[str, dict[str, Any]] = {}
    for c in cards:
        cid = c.get("id")
        if cid is not None:
            by_id[cid] = c
    return by_id


def _coupling_t_from(coupling: dict[str, Any]) -> int | None:
    """Extract ``t_from`` from a Coupling dict.

    The schema stores the active window as ``temporal_window: (t_from, t_to)``.
    Some authoring conventions use a top-level ``t_from`` instead; tolerate
    both. Returns ``None`` if neither is set or parseable.
    """
    if "t_from" in coupling and coupling["t_from"] is not None:
        return int(coupling["t_from"])
    window = coupling.get("temporal_window")
    if isinstance(window, (list, tuple)) and len(window) >= 1:
        if window[0] is not None:
            return int(window[0])
    return None


def _snapshot_year_upper(snapshot: dict[str, Any]) -> int | None:
    """Extract the upper year of a phase_snapshot's year_range."""
    yr = snapshot.get("year_range")
    if isinstance(yr, (list, tuple)) and len(yr) >= 2 and yr[1] is not None:
        return int(yr[1])
    return None


# --- main entry point ------------------------------------------------------- #


def validate_cards(cards: list[dict[str, Any]]) -> list[ValidationError]:
    """Run §8.1 arrow-of-time checks on a collection of card dicts.

    The function never raises; it accumulates every violation it finds
    and returns them. An empty list means the collection is clean.
    """
    errors: list[ValidationError] = []
    by_id = _index_cards(cards)

    for card in cards:
        cid = card.get("id") or "<unknown>"
        t_start: int | None = card.get("t_active_start")
        t_end: int | None = card.get("t_active_end")

        # --- (a) couplings: t_from >= src.t_active_start AND >= dst.t_active_start
        for _kind, attr in (("coupling", "couplings"), ("cross_era_coupling", "cross_era_couplings")):
            for i, coupling in enumerate(card.get(attr) or []):
                t_from = _coupling_t_from(coupling)
                if t_from is None or t_start is None:
                    continue
                if t_from < t_start:
                    errors.append(
                        ValidationError(
                            card_id=cid,
                            field_path=f"{attr}[{i}].t_from",
                            rule_violated="§8.1(a) coupling.t_from < src.t_active_start",
                            value=t_from,
                        )
                    )
                dst_id = coupling.get("target_id")
                dst = by_id.get(dst_id) if dst_id else None
                if dst is not None:
                    dst_start = dst.get("t_active_start")
                    if dst_start is not None and t_from < dst_start:
                        errors.append(
                            ValidationError(
                                card_id=cid,
                                field_path=f"{attr}[{i}].t_from",
                                rule_violated="§8.1(a) coupling.t_from < dst.t_active_start",
                                value=t_from,
                            )
                        )

        # --- (b) succession ordering ---------------------------------------- #
        # Spec wording: a `succeeds`/`succeeded_by` link from A to B where
        # B.t_active_start > A.t_active_start is invalid. In other words: the
        # successor must start AT OR AFTER the predecessor. The Pydantic
        # schema names the predecessor list `successor_of` and the successor
        # list `preceded_by`; both are represented here.
        for pred_id in card.get("successor_of") or []:
            pred = by_id.get(pred_id)
            if pred is None or t_start is None:
                continue
            pred_start = pred.get("t_active_start")
            if pred_start is not None and pred_start > t_start:
                errors.append(
                    ValidationError(
                        card_id=cid,
                        field_path=f"successor_of[{pred_id}]",
                        rule_violated="§8.1(b) successor starts before predecessor",
                        value=(pred_start, t_start),
                    )
                )

        for succ_id in card.get("preceded_by") or []:
            succ = by_id.get(succ_id)
            if succ is None or t_start is None:
                continue
            succ_start = succ.get("t_active_start")
            if succ_start is not None and succ_start < t_start:
                errors.append(
                    ValidationError(
                        card_id=cid,
                        field_path=f"preceded_by[{succ_id}]",
                        rule_violated="§8.1(b) declared successor starts before this card",
                        value=(succ_start, t_start),
                    )
                )

        # --- (c) snapshot.year_range[1] <= t_active_end -------------------- #
        if t_end is not None:
            for i, snap in enumerate(card.get("phase_snapshots") or []):
                snap_upper = _snapshot_year_upper(snap)
                if snap_upper is not None and snap_upper > t_end:
                    errors.append(
                        ValidationError(
                            card_id=cid,
                            field_path=f"phase_snapshots[{i}].year_range[1]",
                            rule_violated="§8.1(c) snapshot.year_range[1] > t_active_end",
                            value=snap_upper,
                        )
                    )

    return errors


__all__ = ["ValidationError", "validate_cards"]
