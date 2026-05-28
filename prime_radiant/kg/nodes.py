"""Node taxonomy extraction.

Spec: docs/CARD_TO_KG.md §3. Eleven node kinds: card, property,
snapshot, place, landmark, lineage, author, tool, commodity, throughput,
adaptation. Each is identified by a URI pattern and emitted exactly
once even if many triples reference it.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any


def extract_nodes(
    triples: list[tuple[str, str, Any]],
) -> list[dict[str, Any]]:
    """Walk the triple set, emit one node dict per distinct URI.

    Each node dict has ``uri``, ``kind`` (per §3 taxonomy), and
    ``payload`` (kind-specific JSON; null for pure-identifier URIs like
    enum-property nodes).
    """
    raise NotImplementedError("docs/CARD_TO_KG.md §3 — implemented in a later pass")


__all__ = ["extract_nodes"]
