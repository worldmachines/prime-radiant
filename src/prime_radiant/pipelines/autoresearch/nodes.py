"""Nodes for the autoresearch training-data assembly pipeline.

Wraps ``prime_radiant.pipelines.autoresearch.assemble_training_data`` —
see ``docs/CARD_TO_KG.md`` §14.3 for the six-step pipeline.

v0.1: signatures only.
"""

from __future__ import annotations

from typing import Any


def select_holdout(cards: list[dict[str, Any]], pivot_year: int) -> tuple[list[dict], list[dict]]:
    """Cards with t_active_start > pivot_year + DM/LM era become ground truth.

    Returns (pre_pivot_subgraph, holdout_set).
    """
    raise NotImplementedError("CARD_TO_KG §14.3 step 1")


def render_prompt_variants(seed_prompts: list[str], k_variants: int) -> list[str]:
    """Produce N prompt variants from seed prompts via LLM-edit-mutator."""
    raise NotImplementedError("CARD_TO_KG §14.3 step 2")


def run_inference_batch(variants: list[str], pre_pivot: list[dict], k_runs: int) -> list[dict]:
    """For each (variant × k), call Gemma 4 with the tool layer enabled."""
    raise NotImplementedError("CARD_TO_KG §14.3 step 3")


def expand_drafts(predictions: list[dict]) -> list[dict]:
    """Spawn drafter subagent for each request_card_draft call."""
    raise NotImplementedError("CARD_TO_KG §14.3 step 4")


def score_predictions(predictions: list[dict], ground_truth: list[dict], weights: dict) -> list[dict]:
    """Semantic + structural + capability + Opus plausibility, weighted sum."""
    raise NotImplementedError("CARD_TO_KG §14.3 step 5")


def rank_variants(scores: list[dict]) -> dict:
    """Top quartile retained, bottom quartile mutated. Returns best_prompt + manifest."""
    raise NotImplementedError("CARD_TO_KG §14.3 step 6")
