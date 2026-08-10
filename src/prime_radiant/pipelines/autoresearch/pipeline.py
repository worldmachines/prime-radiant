"""Autoresearch pipeline: holdout → slate → run → expand → judge → rank.

The WS5 tournament harness (plan §10, decision E). Node names are unchanged
from the original prediction-only skeleton — see ``nodes.py`` for the
name → tournament-role mapping — so the DAG keeps its identity while what it
evaluates has generalised from "predicted machine stubs" to "any head of the
trunk, in any register, under any ontological path grammar".

Every node takes the whole ``params:autoresearch`` block rather than
individual keys: the harness reads its own sub-blocks (``holdout``, ``slate``,
``run``, ``judge``, ``calibration``), and threading a dozen ``params:`` inputs
through six nodes would encode the parameter layout twice.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the autoresearch (tournament) pipeline.

    Runs after ``ingest_cards`` (needs the ``cards`` table) and, for the
    ``topography`` grammar and the ``retrieve_similar`` tool, after
    ``embeddings``. Neither is enforced here: a cell that needs an unbuilt
    capability is skipped with a reason rather than failing the run.
    """
    return pipeline(
        [
            node(
                func=nodes.select_holdout,
                inputs=["db_cards", "params:autoresearch"],
                outputs=["pre_pivot_subgraph", "holdout_set"],
                name="select_holdout",
                tags=["autoresearch", "tournament", "data"],
            ),
            node(
                func=nodes.render_prompt_variants,
                inputs=["pre_pivot_subgraph", "holdout_set", "params:autoresearch"],
                outputs="prompt_variants",
                name="render_prompt_variants",
                tags=["autoresearch", "tournament", "slate"],
            ),
            node(
                func=nodes.run_inference_batch,
                inputs=["prompt_variants", "params:autoresearch"],
                outputs="raw_predictions",
                name="run_inference_batch",
                tags=["autoresearch", "tournament", "inference", "cloudflare"],
            ),
            node(
                func=nodes.expand_drafts,
                inputs=["raw_predictions", "holdout_set", "params:autoresearch"],
                outputs="expanded_drafts",
                name="expand_drafts",
                tags=["autoresearch", "tournament", "calibration"],
            ),
            node(
                func=nodes.score_predictions,
                inputs=["expanded_drafts", "params:autoresearch"],
                outputs="prediction_scores",
                name="score_predictions",
                tags=["autoresearch", "tournament", "judge", "anthropic"],
            ),
            node(
                func=nodes.rank_variants,
                inputs=[
                    "prediction_scores",
                    "prompt_variants",
                    "raw_predictions",
                    "expanded_drafts",
                    "params:autoresearch",
                ],
                outputs=[
                    "tournament_league_table",
                    "autoresearch_manifest",
                    "autoresearch_report",
                ],
                name="rank_variants",
                tags=["autoresearch", "tournament", "rank"],
            ),
        ]
    )
