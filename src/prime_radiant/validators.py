"""Cross-card validators for a Machine card collection.

Rules that can't be enforced from within a single Machine in isolation:
- §12.1.6 — CrossEraCoupling target's `parent_machine` must differ from source's.
- §12.1.13 — DAG acyclicity for lineage edges across cards.
- §12.2.1 — DM card with 0 cross-era couplings to MM (precise check).
- §12.2.2 — LM card with <3 cross-era couplings to MM/DM (precise check).
- §12.2.7 — `tool_set_evolution_of` couplings: target must share
            `identity_lineage_id` with source.

Run after loading a collection of Machine objects:

    from prime_radiant.validators import validate_card_collection
    validate_card_collection(all_cards)
"""

from __future__ import annotations

import warnings
from collections import defaultdict
from typing import Iterable

from .schema import (
    CrossEraCouplingKind,
    Era,
    Machine,
    MachineCardWarning,
)


class CrossCardValidationError(ValueError):
    """Raised when a cross-card invariant is violated."""


def _build_index(cards: Iterable[Machine]) -> dict[str, Machine]:
    """Index cards by id; raise on duplicate ids."""
    index: dict[str, Machine] = {}
    for c in cards:
        if c.id in index:
            raise CrossCardValidationError(f"Duplicate Machine id: {c.id}")
        index[c.id] = c
    return index


def _validate_cross_era_targets(index: dict[str, Machine]) -> None:
    """§12.1.6 — every CrossEraCoupling.target_id must (a) resolve in the
    collection AND (b) have a different `parent_machine` from the source.

    Missing targets emit a soft warning (not all targets live in the same
    batch); same-era targets are a hard error.
    """
    for source in index.values():
        for cec in source.cross_era_couplings:
            target = index.get(cec.target_id)
            if target is None:
                warnings.warn(
                    f"CrossEraCoupling '{cec.id}' on '{source.id}' references "
                    f"target_id='{cec.target_id}' which is not in the collection "
                    f"(may be a [STUB-target] reference).",
                    MachineCardWarning,
                    stacklevel=2,
                )
                continue
            if target.parent_machine == source.parent_machine:
                raise CrossCardValidationError(
                    f"CrossEraCoupling '{cec.id}' on '{source.id}' "
                    f"(parent_machine={source.parent_machine.value}) targets "
                    f"'{target.id}' (parent_machine={target.parent_machine.value}); "
                    f"§12.1.6 requires DIFFERENT parent_machine."
                )


def _validate_lineage_dag(index: dict[str, Machine]) -> None:
    """§12.1.13 — lineage edges (successor_of) must form a DAG."""
    # Build successor_of edges: predecessor → successor
    # (`c.successor_of` lists predecessor ids; the edge is predecessor → c.id)
    edges: dict[str, set[str]] = defaultdict(set)
    nodes: set[str] = set(index.keys())
    for c in index.values():
        if c.successor_of:
            for pred in c.successor_of:
                edges[pred].add(c.id)
                nodes.add(pred)

    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {n: WHITE for n in nodes}

    def visit(node: str, stack: list[str]) -> None:
        color[node] = GRAY
        stack.append(node)
        for nxt in edges.get(node, ()):
            if color.get(nxt, WHITE) == GRAY:
                cycle = stack[stack.index(nxt):] + [nxt]
                raise CrossCardValidationError(
                    f"Lineage DAG cycle detected (§12.1.13): "
                    f"{' → '.join(cycle)}"
                )
            if color.get(nxt, WHITE) == WHITE:
                visit(nxt, stack)
        stack.pop()
        color[node] = BLACK

    for n in list(nodes):
        if color[n] == WHITE:
            visit(n, [])


def _validate_lineage_temporal_order(index: dict[str, Machine]) -> None:
    """§12.1.13 (extension) — lineage edges go from earlier to later
    `t_active_start`. Predecessor must start before successor.
    """
    for c in index.values():
        if not c.successor_of:
            continue
        for pred_id in c.successor_of:
            pred = index.get(pred_id)
            if pred is None:
                continue  # missing predecessor — already warned upstream
            if pred.t_active_start > c.t_active_start:
                raise CrossCardValidationError(
                    f"Lineage edge violates temporal order (§12.1.13): "
                    f"predecessor '{pred.id}' (t_active_start={pred.t_active_start}) "
                    f"is later than successor '{c.id}' "
                    f"(t_active_start={c.t_active_start})."
                )


def _validate_dm_cross_era_to_mm(index: dict[str, Machine]) -> None:
    """§12.2.1 (precise) — DM card with 0 cross-era couplings TO MM cards (warn)."""
    for c in index.values():
        if c.parent_machine != Era.DM:
            continue
        mm_links = [
            cec for cec in c.cross_era_couplings
            if (t := index.get(cec.target_id)) is not None
            and t.parent_machine == Era.MM
        ]
        if not mm_links:
            warnings.warn(
                f"DM Machine '{c.id}' has 0 cross_era_couplings to MM cards "
                f"in the collection (§12.2.1).",
                MachineCardWarning,
                stacklevel=2,
            )


def _validate_lm_cross_era_to_mm_dm(index: dict[str, Machine]) -> None:
    """§12.2.2 (precise) — LM card with <3 cross-era couplings to MM/DM."""
    for c in index.values():
        if c.parent_machine != Era.LM:
            continue
        bridge_links = [
            cec for cec in c.cross_era_couplings
            if (t := index.get(cec.target_id)) is not None
            and t.parent_machine in (Era.MM, Era.DM)
        ]
        if len(bridge_links) < 3:
            warnings.warn(
                f"LM Machine '{c.id}' has only {len(bridge_links)} "
                f"cross_era_couplings to MM/DM cards in the collection "
                f"(§12.2.2 — recommended ≥3).",
                MachineCardWarning,
                stacklevel=2,
            )


def _validate_tool_set_evolution_targets(index: dict[str, Machine]) -> None:
    """§12.2.7 — `Coupling.kind=tool_set_evolution_of` must target a card that
    shares `identity_lineage_id` with the source.

    Also enforced cross-era variant — same rule applies if the kind appears
    on a CrossEraCoupling.
    """
    for source in index.values():
        for c in source.couplings:
            if c.kind == "tool_set_evolution_of":
                target = index.get(c.target_id)
                if target is None:
                    continue  # missing target — soft signal only
                if (
                    not source.identity_lineage_id
                    or source.identity_lineage_id != target.identity_lineage_id
                ):
                    warnings.warn(
                        f"Coupling '{c.id}' on '{source.id}' is "
                        f"tool_set_evolution_of but target '{target.id}' does "
                        f"not share identity_lineage_id "
                        f"(source: {source.identity_lineage_id!r}, "
                        f"target: {target.identity_lineage_id!r}) "
                        f"(§12.2.7).",
                        MachineCardWarning,
                        stacklevel=2,
                    )
        for cec in source.cross_era_couplings:
            if cec.kind == CrossEraCouplingKind.tool_set_evolution_of:
                target = index.get(cec.target_id)
                if target is None:
                    continue
                if (
                    not source.identity_lineage_id
                    or source.identity_lineage_id != target.identity_lineage_id
                ):
                    warnings.warn(
                        f"CrossEraCoupling '{cec.id}' on '{source.id}' is "
                        f"tool_set_evolution_of but target '{target.id}' does "
                        f"not share identity_lineage_id (§12.2.7).",
                        MachineCardWarning,
                        stacklevel=2,
                    )


def validate_card_collection(cards: Iterable[Machine]) -> None:
    """Run all cross-card validators over a collection.

    Hard violations raise CrossCardValidationError; soft violations emit
    MachineCardWarning (filterable via `warnings.filterwarnings`).
    """
    index = _build_index(cards)
    _validate_cross_era_targets(index)
    _validate_lineage_dag(index)
    _validate_lineage_temporal_order(index)
    _validate_dm_cross_era_to_mm(index)
    _validate_lm_cross_era_to_mm_dm(index)
    _validate_tool_set_evolution_targets(index)


__all__ = [
    "CrossCardValidationError",
    "validate_card_collection",
]
