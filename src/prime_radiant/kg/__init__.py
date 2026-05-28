"""Knowledge-graph ingest layer for Prime Radiant Machine Cards.

Implements the YAML → triples → DuckDB pipeline specified in
`docs/CARD_TO_KG.md`. Modules in this package mirror the §1 / §2 / §3 /
§4 / §5 / §8 / §11 section headings of that document.
"""

from .currency import currency_index, is_currently_active
from .init_db import init_database
from .validate import ValidationError, validate_cards

__all__ = [
    "init_database",
    "validate_cards",
    "ValidationError",
    "currency_index",
    "is_currently_active",
]
