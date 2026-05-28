"""Autoresearch pipeline: holdout → predict → score → rank → best prompt.

See ``docs/CARD_TO_KG.md`` §14.3.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the autoresearch pipeline.

    Runs after ingest_cards + embeddings (needs populated KG + embeddings
    for semantic/structural similarity scoring).
    """
    return pipeline(
        [
            node(
                func=nodes.select_holdout,
                inputs=["db_cards", "params:autoresearch.pivot_year"],
                outputs=["pre_pivot_subgraph", "holdout_set"],
                name="select_holdout",
                tags=["autoresearch", "data"],
            ),
            node(
                func=nodes.render_prompt_variants,
                inputs=["params:autoresearch.seed_prompts", "params:autoresearch.k_variants"],
                outputs="prompt_variants",
                name="render_prompt_variants",
                tags=["autoresearch", "mutate"],
            ),
            node(
                func=nodes.run_inference_batch,
                inputs=["prompt_variants", "pre_pivot_subgraph", "params:autoresearch.k_runs"],
                outputs="raw_predictions",
                name="run_inference_batch",
                tags=["autoresearch", "inference", "cloudflare"],
            ),
            node(
                func=nodes.expand_drafts,
                inputs="raw_predictions",
                outputs="expanded_drafts",
                name="expand_drafts",
                tags=["autoresearch", "drafter"],
            ),
            node(
                func=nodes.score_predictions,
                inputs=["expanded_drafts", "holdout_set", "params:autoresearch.score_weights"],
                outputs="prediction_scores",
                name="score_predictions",
                tags=["autoresearch", "judge"],
            ),
            node(
                func=nodes.rank_variants,
                inputs="prediction_scores",
                outputs="autoresearch_manifest",
                name="rank_variants",
                tags=["autoresearch", "rank"],
            ),
        ]
    )
