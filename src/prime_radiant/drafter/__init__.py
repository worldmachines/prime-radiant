"""Drafter subagent spawning + registry.

Owns the machine-proposal lifecycle from `drafting` → `drafted`. The
`request_card_draft` construction tool (see `prime_radiant/tools/construction.py`)
calls `spawn_drafter` here, which launches a `claude` subagent inside a new
supacode tab and records the dispatch in `proposals/draft_registry.jsonl`.

See docs/CARD_TO_KG.md §14 for the lifecycle contract.
"""

from .registry import read_draft, register_draft, update_draft_status
from .spawn import spawn_drafter

__all__ = [
    "read_draft",
    "register_draft",
    "register_draft",
    "spawn_drafter",
    "update_draft_status",
]
