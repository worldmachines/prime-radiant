"""Ingest pipeline: YAML cards → DuckDB nodes/edges/snapshots.

See ``docs/CARD_TO_KG.md`` §12 for the full DAG.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the ingest_cards pipeline.

    v0.1: minimal scaffold so Kedro's pipeline discovery picks this up and
    ``kedro viz`` can render the graph. Real node wiring lands once the
    Pydantic schema is pinned (gates on Wave 6 — see MVP_PLAN §−1).
    """
    return pipeline(
        [
            node(
                func=nodes.parse_card_yamls,
                inputs="cards",
                outputs="parsed_cards",
                name="parse_card_yamls",
                tags=["ingest", "raw"],
            ),
            node(
                func=nodes.validate_cards,
                inputs="parsed_cards",
                outputs="validated_cards",
                name="validate_cards",
                tags=["ingest", "validate"],
            ),
            node(
                func=nodes.shred_to_triples,
                inputs=["validated_cards", "params:predicate_vocab"],
                outputs="triples",
                name="shred_to_triples",
                tags=["ingest", "rdf"],
            ),
            node(
                func=nodes.extract_nodes,
                inputs="triples",
                outputs="node_rows",
                name="extract_nodes",
                tags=["ingest", "graph"],
            ),
            node(
                func=nodes.extract_edges,
                inputs="triples",
                outputs="edge_rows",
                name="extract_edges",
                tags=["ingest", "graph"],
            ),
        ]
    )
