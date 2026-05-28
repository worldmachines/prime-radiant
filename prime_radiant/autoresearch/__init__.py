"""Autoresearch — turn the proposal infrastructure into training data.

See `assemble_training_data.py` for the orchestrator and
docs/CARD_TO_KG.md §14.3 for the pipeline contract.
"""

from .assemble_training_data import assemble_training_data

__all__ = ["assemble_training_data"]
