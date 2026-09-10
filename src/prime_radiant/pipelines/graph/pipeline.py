"""The ``graph`` pipeline: the ingest shred → LadybugDB → Cypher constraints →
Python-vs-Cypher comparison (WS-G, docs/PLAN_PROVENANCE_AND_GRAPH.md §3).

Auto-discovered by ``find_pipelines()``. Runs AFTER ``ingest_cards`` — its
only corpus input is the ``triples`` dataset that pipeline persists
(``conf/base/catalog_graph.yml``), so both stores are built from one shred.

DAG::

    triples ─► build_graph ─► graph_load_manifest
                                     │
                                     ▼
                              run_constraints ─► graph_constraint_report
                                                        │
                                                        ▼
                                              compare_with_python ─► graph_comparison_report

The comparison node runs the real ``scripts/gate_cards.py`` and
``prime_radiant.validators`` over ``data/01_raw/cards`` as the Python side.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the graph pipeline (3 nodes)."""
    return pipeline(
        [
            node(
                func=nodes.build_graph,
                inputs=["triples", "params:graph"],
                outputs="graph_load_manifest",
                name="build_graph",
                tags=["graph", "load"],
            ),
            node(
                func=nodes.run_constraints,
                inputs=["graph_load_manifest", "params:graph"],
                outputs="graph_constraint_report",
                name="run_constraints",
                tags=["graph", "constraints"],
            ),
            node(
                func=nodes.compare_with_python,
                inputs=["graph_constraint_report", "params:graph"],
                outputs="graph_comparison_report",
                name="compare_with_python",
                tags=["graph", "compare"],
            ),
        ]
    )
