"""ingest_cards pipeline: YAML cards → DuckDB nodes/edges/snapshots."""
from .pipeline import create_pipeline

__all__ = ["create_pipeline"]
