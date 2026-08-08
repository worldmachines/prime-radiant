"""The trunk: deterministic, citable model core + the ``ask`` entrypoint.

See ``docs/PLAN_TRUNK_AND_HEADS.md`` §2 (architecture + invariants) and §4
(WS0). Heads live on top of this package and never speak to a model provider
directly — they go through :mod:`prime_radiant.reasoning.adapter`.
"""

from __future__ import annotations

from .api import HeadResult, ToolCallRecord, TrunkError, ask
from .context import (
    ContextAssembler,
    ContextBundle,
    ContextSection,
    DigestContextAssembler,
)
from .heads import HEADS, IMPLEMENTED_HEADS, HeadSpec, get_head, resolve_head

__all__ = [
    "HEADS",
    "IMPLEMENTED_HEADS",
    "ContextAssembler",
    "ContextBundle",
    "ContextSection",
    "DigestContextAssembler",
    "HeadResult",
    "HeadSpec",
    "ToolCallRecord",
    "TrunkError",
    "ask",
    "get_head",
    "resolve_head",
]
