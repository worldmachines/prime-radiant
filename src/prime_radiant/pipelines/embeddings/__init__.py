"""embeddings pipeline: four channels per card (semantic + state + triple + 2× graph)."""
from .pipeline import create_pipeline

__all__ = ["create_pipeline"]
