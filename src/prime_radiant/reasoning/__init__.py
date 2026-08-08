"""Model-agnostic reasoning seam for the trunk API.

See :mod:`prime_radiant.reasoning.adapter`. Nothing in ``trunk/`` or in any
head may import a provider client directly — plan §2 invariant 4.
"""

from __future__ import annotations

from .adapter import (
    AssistantTurn,
    CFWorkersAdapter,
    FakeAdapter,
    ReasoningAdapter,
    ToolCall,
    build_adapter,
    final_turn,
    tool_turn,
)

__all__ = [
    "AssistantTurn",
    "CFWorkersAdapter",
    "FakeAdapter",
    "ReasoningAdapter",
    "ToolCall",
    "build_adapter",
    "final_turn",
    "tool_turn",
]
