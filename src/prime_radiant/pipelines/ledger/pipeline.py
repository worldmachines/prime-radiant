"""The ``ledger`` pipeline: KG tables → prime movers, tensions, briefs (WS1).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §6 + §15. Auto-discovered by
``find_pipelines()`` — no registry edit needed.

DAG::

    db_snapshots ─► fit_prime_mover_series ─► prime_mover_fits ─┐
                                                  │             │
                                                  ▼             │
                                     aggregate_prime_mover_rows │
                                                  │             │
                                                  ▼             │
                                        ledger_prime_movers ────┤
                                                  │             │
    db_cards ─┬─► parse_tension_headings ─┐       │             │
              └─► mine_tension_candidates ┴─► merge_tension_rows│
                                                  │             │
                                                  ▼             ▼
                                          ledger_tensions ─► assemble_briefs
                                                                │
                                                                ▼
                                                        ledger_briefs

Each of the three tables gets a parquet twin written from the persisted rows,
so the parquet nodes double as a DuckDB round-trip check.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the ledger pipeline (10 nodes)."""
    return pipeline(
        [
            # --- prime movers -------------------------------------------- #
            node(
                func=nodes.fit_prime_mover_series,
                inputs=["db_snapshots", "params:ledger"],
                outputs=["prime_mover_fits", "prime_mover_skips"],
                name="fit_prime_mover_series",
                tags=["ledger", "prime_movers"],
            ),
            node(
                func=nodes.aggregate_prime_mover_rows,
                inputs="prime_mover_fits",
                outputs="ledger_prime_movers",
                name="aggregate_prime_mover_rows",
                tags=["ledger", "prime_movers", "duckdb"],
            ),
            # --- tensions ------------------------------------------------- #
            node(
                func=nodes.parse_tension_headings,
                inputs="db_cards",
                outputs=["tension_heading_rows", "tension_heading_failures"],
                name="parse_tension_headings",
                tags=["ledger", "tensions"],
            ),
            node(
                func=nodes.mine_tension_candidates,
                inputs=["db_cards", "params:ledger"],
                outputs=["tension_mined_rows", "tension_mined_failures"],
                name="mine_tension_candidates",
                tags=["ledger", "tensions", "miner"],
            ),
            node(
                func=nodes.merge_tension_rows,
                inputs=[
                    "tension_heading_rows",
                    "tension_mined_rows",
                    "tension_heading_failures",
                    "tension_mined_failures",
                ],
                outputs=["ledger_tensions", "tension_parse_failures"],
                name="merge_tension_rows",
                tags=["ledger", "tensions", "duckdb"],
            ),
            # --- briefs --------------------------------------------------- #
            node(
                func=nodes.assemble_briefs,
                inputs=[
                    "ledger_prime_movers",
                    "prime_mover_fits",
                    "ledger_tensions",
                    "params:ledger",
                ],
                outputs="ledger_briefs",
                name="assemble_briefs",
                tags=["ledger", "briefs", "duckdb"],
            ),
            # --- parquet twins -------------------------------------------- #
            node(
                func=nodes.prime_movers_parquet,
                inputs="ledger_prime_movers",
                outputs="ledger_prime_movers_parquet",
                name="prime_movers_parquet",
                tags=["ledger", "parquet"],
            ),
            node(
                func=nodes.tensions_parquet,
                inputs="ledger_tensions",
                outputs="ledger_tensions_parquet",
                name="tensions_parquet",
                tags=["ledger", "parquet"],
            ),
            node(
                func=nodes.briefs_parquet,
                inputs="ledger_briefs",
                outputs="ledger_briefs_parquet",
                name="briefs_parquet",
                tags=["ledger", "parquet"],
            ),
            # --- run manifest --------------------------------------------- #
            node(
                func=nodes.summarize_ledger,
                inputs=[
                    "ledger_prime_movers",
                    "ledger_tensions",
                    "ledger_briefs",
                    "prime_mover_skips",
                    "tension_parse_failures",
                ],
                outputs="ledger_manifest",
                name="summarize_ledger",
                tags=["ledger", "manifest"],
            ),
        ]
    )
