"""Autoresearch pipeline — the WS5 per-head tournament / eval harness.

Six nodes: ``select_holdout → render_prompt_variants → run_inference_batch →
expand_drafts → score_predictions → rank_variants``. The names are the
original prediction-only skeleton's; decision E (plan §10) generalised what
they do. See ``nodes.py`` for the name → role mapping and
:mod:`prime_radiant.autoresearch` for the harness itself.
"""

from .pipeline import create_pipeline

__all__ = ["create_pipeline"]
