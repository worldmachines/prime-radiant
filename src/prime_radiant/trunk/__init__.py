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
from .hindcast import HindcastPolicy, HindcastRedactor
from .panel import LENSES, Lens, PanelError, lens_names, resolve_lens
from .prophecy import (
    PROPHECY_REGISTERS,
    ProphecyContextAssembler,
    seal_prophecy,
)

__all__ = [
    "HEADS",
    "IMPLEMENTED_HEADS",
    "LENSES",
    "PROPHECY_REGISTERS",
    "ContextAssembler",
    "ContextBundle",
    "ContextSection",
    "DigestContextAssembler",
    "HeadResult",
    "HeadSpec",
    "HindcastPolicy",
    "HindcastRedactor",
    "Lens",
    "PanelError",
    "ProphecyContextAssembler",
    "ToolCallRecord",
    "TrunkError",
    "ask",
    "get_head",
    "lens_names",
    "resolve_head",
    "resolve_lens",
    "seal_prophecy",
]
