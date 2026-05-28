"""Gemma 4 tool-call layer for the Prime Radiant KG.

The dispatcher in :mod:`prime_radiant.tools.dispatcher` is the single entry
point used by :func:`prime_radiant.cf_workers.chat_with_tools` as its
``on_tool_call`` callback. Schemas live in :mod:`prime_radiant.tools.schemas`
and are forwarded to CF Workers AI on every turn.

See ``docs/CARD_TO_KG.md`` §13 for the protocol.
"""

from .dispatcher import ToolContext, dispatch
from .schemas import TOOL_NAMES, TOOL_SCHEMAS

__all__ = ["TOOL_NAMES", "TOOL_SCHEMAS", "ToolContext", "dispatch"]
