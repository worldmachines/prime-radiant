"""Ingest pipeline: YAML cards → DuckDB nodes/edges/snapshots/cards.

See ``docs/CARD_TO_KG.md`` §12 for the full DAG.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the ingest_cards pipeline.

    Eight nodes: parse → validate → canonicalize → shred → extract cards /
    snapshots / nodes / edges → write to DuckDB.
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
                outputs=["validated_cards", "ingest_errors"],
                name="validate_cards",
                tags=["ingest", "validate"],
            ),
            node(
                func=nodes.build_alias_maps,
                inputs=[
                    "validated_cards",
                    "aliases_authors",
                    "aliases_tools",
                    "aliases_commodities",
                ],
                outputs="alias_maps",
                name="build_alias_maps",
                tags=["ingest", "canonicalize"],
            ),
            node(
                func=nodes.shred_to_triples,
                inputs=["validated_cards", "alias_maps"],
                outputs="triples",
                name="shred_to_triples",
                tags=["ingest", "rdf"],
            ),
            node(
                func=nodes.extract_card_rows,
                inputs=[
                    "validated_cards",
                    "params:ref_year",
                    "params:currency_index_window_years",
                ],
                outputs="card_rows",
                name="extract_card_rows",
                tags=["ingest", "rows"],
            ),
            node(
                func=nodes.extract_snapshot_rows,
                inputs="validated_cards",
                outputs="snapshot_rows",
                name="extract_snapshot_rows",
                tags=["ingest", "rows"],
            ),
            node(
                func=nodes.extract_nodes,
                inputs=["triples", "validated_cards"],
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
            node(
                func=nodes.write_to_duckdb,
                inputs=[
                    "card_rows",
                    "snapshot_rows",
                    "node_rows",
                    "edge_rows",
                    "params:duckdb_path",
                ],
                outputs="duckdb_path",
                name="write_to_duckdb",
                tags=["ingest", "duckdb"],
            ),
        ]
    )
