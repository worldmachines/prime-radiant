"""Kedro pipelines for Prime Radiant.

Each subpackage exports ``create_pipeline()`` from its ``pipeline.py``.
The registry in ``../pipeline_registry.py`` discovers them automatically.

Currently registered:
- ``ingest_cards`` — YAML cards → triples → DuckDB nodes/edges/snapshots
- ``embeddings`` — semantic + state + triple + graph_now + graph_causal
- ``autoresearch`` — holdout-set training-data assembly + scoring
"""
