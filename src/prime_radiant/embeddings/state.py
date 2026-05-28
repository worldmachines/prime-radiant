"""Deterministic per-snapshot state embedding.

Spec: docs/CARD_TO_KG.md §7 (``state_emb``). 53 dimensions:

  - 23 normalized state-variable values (missing → 0.0, with a mask bit
    in the trailing 23 dims so consumers can ignore unpopulated vars)
  - 3 era one-hot
  - 3 phase one-hot
  - 1 currency_index
  - 23 mask bits

Card-level vector = latest snapshot's vector (largest ``year_from`` ≤
``ref_year``). Snapshot-level vectors are stored alongside in the
``snapshots`` table.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


STATE_EMB_DIM = 53


def state_emb_snapshot(
    snapshot: dict[str, Any],
    card: dict[str, Any],
    canonical_state_vars: list[str],
    ref_year: int,
) -> list[float]:
    """Compute the 53-dim deterministic vector for one snapshot.

    ``canonical_state_vars`` must be a stable ordering of the 23 names
    so the dimensionality is reproducible across ingest runs.
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §7 — implemented in a later pass")


def state_emb_card(
    card: dict[str, Any],
    canonical_state_vars: list[str],
    ref_year: int,
) -> list[float]:
    """Card-level ``state_emb`` = latest snapshot ≤ ``ref_year``."""
    raise NotImplementedError("docs/CARD_TO_KG.md §7 — implemented in a later pass")


__all__ = ["STATE_EMB_DIM", "state_emb_snapshot", "state_emb_card"]
