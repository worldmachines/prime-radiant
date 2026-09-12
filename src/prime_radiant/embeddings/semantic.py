"""Semantic embedding channel — CF Workers AI embeddinggemma-300m.

Spec: docs/CARD_TO_KG.md §9 (``semantic_emb``). 768d MRL-truncatable
vector built from the card's prose: description + concatenated coupling
``observable_signal`` + organizational_history notes + tool_set notes.

Cloudflare-only; no local fallback in v0.1. Batching is delegated to
``cf_workers.embed_batch`` (batch size 16, exponential backoff via
``tenacity``). On CF failure the wrapper logs and skips the failed
batch — never fails the whole pipeline (§9 acceptance criterion).
"""

from __future__ import annotations

import logging
from typing import Any

from prime_radiant.cf_workers import embed_batch

log = logging.getLogger(__name__)

SEMANTIC_EMB_DIM = 768


def build_semantic_input(card: dict[str, Any]) -> str:
    """Concatenate the card's prose-bearing fields into one embedding input.

    Per §9: ``description`` + each ``cross_era_couplings[].observable_signal``
    + each ``organizational_history[].notes`` + each
    ``tool_set_generations[].notes``. Whitespace-joined; nones skipped.
    """
    parts: list[str] = []

    desc = card.get("description")
    if isinstance(desc, str) and desc.strip():
        parts.append(desc.strip())

    # cross_era_couplings carry observable_signal in the schema; some
    # cards may also use a flat couplings list with the same key.
    for key in ("cross_era_couplings", "couplings"):
        for c in card.get(key) or []:
            sig = (c or {}).get("observable_signal")
            if isinstance(sig, str) and sig.strip():
                parts.append(sig.strip())

    for form in card.get("organizational_history") or []:
        note = (form or {}).get("notes")
        if isinstance(note, str) and note.strip():
            parts.append(note.strip())

    for gen in card.get("tool_set_generations") or []:
        note = (gen or {}).get("notes")
        if isinstance(note, str) and note.strip():
            parts.append(note.strip())

    return "\n".join(parts)


def compute_semantic_emb(
    cards: list[dict[str, Any]],
    batch_size: int = 16,
    model: str | None = None,
) -> list[tuple[str, list[float]]]:
    """Return ``[(card_id, 768d_vector), ...]`` for every card.

    Cards whose prose input is empty get a zero vector (recorded so the
    downstream HNSW index doesn't see a null but the magnitude flags
    them as "no signal"). CF failures are logged; the offending batch
    is skipped (cards in that batch get zero vectors) rather than
    aborting the entire pipeline.
    """
    if not cards:
        return []

    ids: list[str] = []
    inputs: list[str] = []
    blank_indices: set[int] = set()
    for _idx, card in enumerate(cards):
        cid = card.get("id")
        if not cid:
            continue
        ids.append(cid)
        text = build_semantic_input(card)
        if not text:
            blank_indices.add(len(ids) - 1)
            inputs.append("(no description)")  # CF rejects empty strings
        else:
            inputs.append(text)

    out: list[tuple[str, list[float]]] = []
    zero = [0.0] * SEMANTIC_EMB_DIM

    for start in range(0, len(inputs), batch_size):
        end = min(start + batch_size, len(inputs))
        batch_inputs = inputs[start:end]
        try:
            if model is not None:
                vectors = embed_batch(batch_inputs, model=model, batch_size=len(batch_inputs))
            else:
                vectors = embed_batch(batch_inputs, batch_size=len(batch_inputs))
        except Exception as e:  # noqa: BLE001 — graceful degradation per spec
            log.warning(
                "CF embed_batch failed for cards %s..%s (%s); using zero vectors",
                ids[start],
                ids[end - 1],
                e,
            )
            vectors = [zero[:] for _ in batch_inputs]
        for offset, vec in enumerate(vectors):
            global_i = start + offset
            if global_i in blank_indices:
                out.append((ids[global_i], zero[:]))
            else:
                out.append((ids[global_i], list(vec)))

    return out


__all__ = ["SEMANTIC_EMB_DIM", "build_semantic_input", "compute_semantic_emb"]
