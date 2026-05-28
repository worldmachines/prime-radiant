"""TF-IDF + TruncatedSVD embedding over (predicate, object) bags.

Spec: docs/CARD_TO_KG.md §9 (``triple_emb``). 128d dense vector;
training is fit-once on the full card collection with no parameters
beyond the SVD rank.

Triples are consumed in the shape produced by Tier 1's
``kg/shred.py`` — namely a flat list of dicts with at least the keys
``subject`` (a card URI), ``predicate``, and ``object`` (a URI or
literal). Per-card "documents" are built by concatenating each card's
``"<predicate>:<object_slug>"`` tokens into a single space-separated
string, then handed to ``sklearn.feature_extraction.text.TfidfVectorizer``
followed by ``TruncatedSVD(n_components=128, random_state=42)``.
"""

from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any

from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline

TRIPLE_EMB_DIM = 128
DEFAULT_SVD_MODEL_PATH = "data/06_models/triple_svd.pkl"


def _object_slug(obj: Any) -> str:
    """Convert a triple object (URI / literal / number / bool) to a
    deterministic, whitespace-free token suitable for TF-IDF.
    """
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, (int, float)):
        return f"{obj:.4f}"
    s = str(obj).strip()
    # Collapse internal whitespace and replace with underscores so each
    # (predicate, object) pair stays a single token.
    return "_".join(s.split())


def _normalize_triple(t: Any) -> tuple[str, str, Any] | None:
    """Coerce a triple into ``(subject, predicate, object)``.

    Accepts either a dict (with ``subject`` / ``predicate`` / ``object``
    keys) or a 3+-tuple.
    """
    if isinstance(t, dict):
        s = t.get("subject")
        p = t.get("predicate")
        o = t.get("object")
        if s is None or p is None:
            return None
        return (str(s), str(p), o)
    if isinstance(t, (list, tuple)) and len(t) >= 3:
        return (str(t[0]), str(t[1]), t[2])
    return None


def _triples_to_documents(
    triples: list[Any],
) -> tuple[list[str], list[str]]:
    """Group triples by subject; emit (card_ids, documents) parallel lists.

    Card ordering is sorted by URI for determinism.
    """
    bags: dict[str, list[str]] = {}
    for raw in triples or []:
        t = _normalize_triple(raw)
        if t is None:
            continue
        subj, pred, obj = t
        token = f"{pred}={_object_slug(obj)}"
        bags.setdefault(subj, []).append(token)

    card_ids = sorted(bags.keys())
    documents = [" ".join(bags[cid]) for cid in card_ids]
    return card_ids, documents


def fit_triple_emb(
    triples: list[Any],
    dim: int = TRIPLE_EMB_DIM,
    random_state: int = 42,
) -> tuple[list[tuple[str, list[float]]], Pipeline | None]:
    """Fit TF-IDF + TruncatedSVD across all cards' triple bags.

    Returns ``([(card_id, dim_vector), ...], fitted_pipeline)``. The
    pipeline is returned so it can be persisted alongside the embedding
    manifest for reproducibility. When the corpus is empty or too small
    to fit SVD, returns ``([], None)``.
    """
    card_ids, documents = _triples_to_documents(triples)
    if not documents:
        return [], None

    vectorizer = TfidfVectorizer(
        lowercase=False,
        token_pattern=r"(?u)\S+",  # treat whitespace-split tokens verbatim
    )
    tfidf_matrix = vectorizer.fit_transform(documents)
    n_features = tfidf_matrix.shape[1]
    # TruncatedSVD requires n_components <= n_features and < n_samples.
    effective_dim = min(dim, n_features, max(1, len(documents) - 1))
    if effective_dim < 1:
        # Degenerate: pad zeros to ``dim`` so downstream shape is stable.
        return [(cid, [0.0] * dim) for cid in card_ids], None

    svd = TruncatedSVD(n_components=effective_dim, random_state=random_state)
    dense = svd.fit_transform(tfidf_matrix)

    pipeline = Pipeline([("tfidf", vectorizer), ("svd", svd)])

    out: list[tuple[str, list[float]]] = []
    for i, cid in enumerate(card_ids):
        vec = list(map(float, dense[i].tolist()))
        if len(vec) < dim:
            vec = vec + [0.0] * (dim - len(vec))
        elif len(vec) > dim:
            vec = vec[:dim]
        out.append((cid, vec))

    return out, pipeline


def save_triple_pipeline(pipeline: Pipeline | None, path: str | Path) -> None:
    """Pickle the fitted TF-IDF + SVD pipeline.

    Intended target: ``data/06_models/triple_svd.pkl``.
    """
    if pipeline is None:
        return
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("wb") as fh:
        pickle.dump(pipeline, fh)


def compute_triple_emb(
    triples: list[Any],
    dim: int = TRIPLE_EMB_DIM,
    persist_to: str | Path | None = None,
) -> list[tuple[str, list[float]]]:
    """Convenience wrapper: fit + optionally persist the SVD pipeline."""
    vectors, pipeline = fit_triple_emb(triples, dim=dim)
    if persist_to is not None:
        save_triple_pipeline(pipeline, persist_to)
    return vectors


__all__ = [
    "TRIPLE_EMB_DIM",
    "DEFAULT_SVD_MODEL_PATH",
    "fit_triple_emb",
    "compute_triple_emb",
    "save_triple_pipeline",
]
