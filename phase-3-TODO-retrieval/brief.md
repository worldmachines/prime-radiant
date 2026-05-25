# Phase 3 — HippoRAG-lite retrieval (multi-view)

**MVP phase**: 3 (per `MVP_PLAN.md` §2 "Phase 3 — HippoRAG-lite retrieval (multi-view)")
**Position in plan**: BLOCKED on Phase 2 (embeddings must be populated).
**Status**: TODO (skeleton; rename to `phase-3-DONE-retrieval/` when complete)
**Created**: 2026-05-24

---

## 1. Authoritative spec

`MVP_PLAN.md` §2 "Phase 3" is authoritative. Reference paper: `research/papers/jiang_2024_hipporag.pdf`.

## 2. Pattern

Vector seed (over chosen embedding space) → load coupling graph into NetworkX → PageRank with seed personalization → return top-k card payloads.

## 3. Multi-view modes

Three embedding spaces × choice of mode = retrieval-mode space:

- **Blended**: weighted-sum distance across spaces (uniform weights as starting point).
- **Staged**: seed via one space (e.g., `graph_emb` for topological neighbors) → expand via another (e.g., `semantic_emb` for narrative similarity).

Task-mode mapping (per `RESEARCH_AUDIT_BRIEF.md` §6.4):
- Task (a) generate-stubs → graph_emb seed → semantic_emb expand
- Task (c) classify era/phase → state_emb-only
- Task (d) predict transition timing → state_emb trajectory match

## 4. Deliverables

- `prime_radiant/retrieve.py` — `retrieve(query, k_seed, k_expand, mode)` function
- Round-trip test: query → seeds → PageRank → card payloads (no hallucinations)
- Mode-comparison report on a small held-out query set

## 5. Prompts

Not LLM-driven primarily; some prompts may help generate query→embedding-space mappings for query mode in Phase 4.

## 6. Boundaries

- Per `MVP_PLAN.md` §7.
- Mode tuning is a Phase 4 autoresearch optimization target — don't over-tune in Phase 3.
