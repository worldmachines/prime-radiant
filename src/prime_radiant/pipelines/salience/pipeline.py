"""The ``salience`` pipeline: cards → term sets → harvest → series (WS2).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §7. Auto-discovered by
``find_pipelines()`` — no registry edit needed.

DAG::

    db_cards ─► derive_terms ─► salience_term_sets ─┬─► write_term_rows ─► salience_terms
                                                    │
    saliencebench_expectations ─┐                   │
    db_cards ───────────────────┴───────────────────┴─► harvest_salience
                                                            │
                                          salience_harvest_results, salience_harvest_log
                                                            │
                                                            ▼
                                                    normalize_salience
                                                            │
                                            salience_rows, salience_series_stats
                                                            │
                                              ┌─────────────┴─────────────┐
                                              ▼                           ▼
                                        write_series ──► salience_series  │
                                              │                           │
                        ┌─────────────────────┼───────────────┐           │
                        ▼                     ▼               ▼           ▼
              salience_series_parquet   salience_atlas   run_saliencebench │
                                                              │           │
                                                              └──► salience_report

The three artefacts hanging off ``salience_series`` (parquet twin, Atlas-shaped
JSON, bench) all read the table **back out of DuckDB** rather than the in-memory
rows, so each run doubles as a round-trip check on the store — the same trick
the ledger pipeline plays with its parquet twins.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the salience pipeline (8 nodes)."""
    return pipeline(
        [
            # --- terms ---------------------------------------------------- #
            node(
                func=nodes.derive_terms,
                inputs=["db_cards", "params:salience"],
                outputs="salience_term_sets",
                name="derive_terms",
                tags=["salience", "terms"],
            ),
            node(
                func=nodes.write_term_rows,
                inputs="salience_term_sets",
                outputs="salience_terms",
                name="write_term_rows",
                tags=["salience", "terms", "duckdb"],
            ),
            # --- harvest -------------------------------------------------- #
            node(
                func=nodes.harvest_salience,
                inputs=[
                    "salience_term_sets",
                    "db_cards",
                    "saliencebench_expectations",
                    "params:salience",
                ],
                outputs=["salience_harvest_results", "salience_harvest_log"],
                name="harvest_salience",
                tags=["salience", "harvest", "network"],
            ),
            # --- normalize ------------------------------------------------ #
            node(
                func=nodes.normalize_salience,
                inputs=["salience_harvest_results", "params:salience"],
                outputs=["salience_rows", "salience_series_stats"],
                name="normalize_salience",
                tags=["salience", "normalize"],
            ),
            # --- write ---------------------------------------------------- #
            node(
                func=nodes.write_series,
                inputs="salience_rows",
                outputs="salience_series",
                name="write_series",
                tags=["salience", "duckdb"],
            ),
            node(
                func=nodes.series_parquet,
                inputs="salience_series",
                outputs="salience_series_parquet",
                name="series_parquet",
                tags=["salience", "parquet"],
            ),
            node(
                func=nodes.atlas_series,
                inputs="salience_series",
                outputs="salience_atlas_series",
                name="atlas_series",
                tags=["salience", "atlas"],
            ),
            # --- bench + report ------------------------------------------- #
            node(
                func=nodes.run_saliencebench,
                inputs=["salience_series", "saliencebench_expectations"],
                outputs="saliencebench_results",
                name="run_saliencebench",
                tags=["salience", "bench"],
            ),
            node(
                func=nodes.salience_report,
                inputs=[
                    "salience_term_sets",
                    "salience_harvest_results",
                    "salience_rows",
                    "salience_harvest_log",
                    "salience_series_stats",
                    "saliencebench_results",
                    "params:salience",
                ],
                outputs=["salience_report_md", "salience_manifest"],
                name="salience_report",
                tags=["salience", "report"],
            ),
        ]
    )
