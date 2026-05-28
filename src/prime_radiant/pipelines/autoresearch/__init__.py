"""Autoresearch pipeline — holdout → predict → score → rank.

See `assemble_training_data.py` for the legacy orchestrator and
docs/CARD_TO_KG.md §14.3 for the pipeline contract.
"""

from .assemble_training_data import assemble_training_data
from .pipeline import create_pipeline

__all__ = ["assemble_training_data", "create_pipeline"]
