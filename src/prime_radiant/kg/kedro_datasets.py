"""Custom Kedro dataset for DuckDB tables.

Spec: docs/CARD_TO_KG.md §12 (Kedro catalog entries for cards /
snapshots / edges / nodes tables). Each catalog entry points the
dataset class at the same DuckDB file with a different ``table`` name;
``load`` returns a pandas DataFrame of the full table, and ``save``
replaces it.

This is a skeleton — the live implementation will lean on
``duckdb.from_df`` and ``conn.register`` rather than going through
SQLAlchemy. Implemented in a later pass once node functions land.
"""

# TODO: replace dict[str, Any] with Pydantic MachineCard once schema.py is pinned.

from __future__ import annotations

from typing import Any

try:
    from kedro.io import AbstractDataset
except ImportError:  # pragma: no cover — kedro is a declared dep
    AbstractDataset = object  # type: ignore[assignment,misc]


class DuckDBTableDataset(AbstractDataset):
    """Kedro dataset backed by a single table inside a DuckDB file.

    Parameters
    ----------
    filepath:
        Path to the ``.duckdb`` file. Created on first save.
    table:
        Name of the table to load / save.
    """

    def __init__(self, filepath: str, table: str) -> None:
        self._filepath = filepath
        self._table = table

    def _load(self) -> Any:
        raise NotImplementedError(
            "docs/CARD_TO_KG.md §12 — DuckDBTableDataset.load implemented in a later pass"
        )

    def _save(self, data: Any) -> None:
        raise NotImplementedError(
            "docs/CARD_TO_KG.md §12 — DuckDBTableDataset.save implemented in a later pass"
        )

    def _describe(self) -> dict[str, Any]:
        return {"filepath": self._filepath, "table": self._table}


__all__ = ["DuckDBTableDataset"]
