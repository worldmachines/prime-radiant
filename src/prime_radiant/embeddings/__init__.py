"""Embedding-channel implementations.

Spec: docs/CARD_TO_KG.md §9. Four channels:

- ``semantic`` — 768d, CF Workers AI embeddinggemma-300m over prose.
- ``state``    — 53d, deterministic (state vars + era/phase one-hot
                 + currency_index + mask block).
- ``triple``   — 128d, TF-IDF over (predicate, object) → TruncatedSVD.
- ``graph``    — 64d × 2 (``graph_emb_now``, ``graph_emb_causal``),
                 temporal node2vec via gensim Word2Vec.
"""
