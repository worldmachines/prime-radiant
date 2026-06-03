# JEPA for Prime Radiant — exploratory approach note

**Status**: EXPLORATORY. Nothing in this doc is committed to the build plan. No code has been written. This note exists so a future agent can pick up the JEPA thread without having to redo the literature survey. Read this end-to-end before implementing anything in it.

**Date**: 2026-05-28
**Author**: synthesis from a conversation pass + a research subagent's May 2026 literature sweep.
**Supersedes**: nothing yet. **Related**: `MVP_PLAN.md` §4 (deferred ROLAND-style snapshot GNN — JEPA is the proposed alternative); `docs/CARD_TO_KG.md` §9 (the five embedding channels JEPA would operate over); `docs/CARD_TO_KG.md` §13 (the tool layer JEPA outputs would extend).

---

## TL;DR

1. **Prime Radiant has the encoder half of a JEPA already.** Five frozen embedding channels per card — `semantic` (768d), `state` (53d), `triple` (128d), `graph_now` (64d), `graph_causal` (64d) — are produced by the embeddings pipeline today. JEPA's value is the *predictor* on top: given context embeddings, predict a target embedding.
2. **No published paper combines temporal heterogeneous KGs with a JEPA-style objective** (as of May 2026). The closest references are Graph-JEPA (static, graph-level), Polymer-JEPA (scarce-label small-graph regime), and TD-JEPA (multi-task latent prediction in RL). You would be charting open ground, not implementing a known recipe.
3. **The recommended build order is simple-first**: kNN baseline → cross-channel JEPA (lowest risk, highest tool-layer value) → trajectory JEPA → lineage JEPA. Don't build H-JEPA until single-level JEPAs validate.
4. **Sample size is the binding constraint.** 234 cards / ~610 snapshots / ~100 lineage chains is below anything in the JEPA literature. Two implications: (a) frozen encoders + small predictors only, never end-to-end training, (b) Tier 0 (kNN baseline) is mandatory before any JEPA — if kNN matches the JEPA's residual, you don't need the JEPA.
5. **The killer use case is the tool layer**, not standalone prediction. A `check_stub_consistency` tool that runs cross-channel JEPA gives the reasoning LLM cheap local hallucination feedback that doesn't burn Opus tokens. That alone justifies building Tier 1.

---

## Why JEPA fits Prime Radiant

JEPA (Joint Embedding Predictive Architecture) is LeCun's framing for self-supervised learning that predicts in *embedding space* rather than input space. A predictor network learns to map context embeddings to target embeddings; the target embeddings come from an EMA-updated copy of the encoder. The point is to avoid reconstructing fine details — only the predictable structure has to be modeled.

This fits Prime Radiant because:

- **Encoders already exist.** Five channels are computed deterministically or via Cloudflare Workers AI. JEPA adds the predictor layer with no new encoder training.
- **Latent-space prediction matches the project's reasoning grain.** The LLM tool layer already reasons about cards by their embeddings (VSS queries via `query_neighbors`, `retrieve_similar`). A predictor that returns *where a successor card should sit* slots naturally into the same VSS-backed retrieval flow.
- **Self-supervised by construction.** Phase-snapshot trajectories and lineage chains (`succeeded_by` / `identity_lineage_id`) give context/target pairs without manual labeling. The only "labels" are temporal ordering and lineage links the schema already encodes.
- **Replaces the deferred Phase 4.5 ROLAND GNN** with something architecturally lighter (small MLP/transformer predictor on top of frozen embeddings vs. a new heterogeneous graph network from scratch).

---

## The structural finding (May 2026)

A research sweep (24 web searches + targeted abstract fetches, 2026-05-28) confirmed:

- **Graph-JEPA exists** (Skenderi et al., TMLR Jan 2025) but is static and graph-level — predicts patch embeddings within one graph.
- **JEPA for time series exists** (Joint Embeddings Go Temporal, Sept 2025; MTS-JEPA; TS-JEPA) but doesn't handle graph structure.
- **JEPA for heterogeneous typed-edge KGs** does not exist in published literature.
- **JEPA for cross-regime / cross-era prediction** does not exist in published literature.

You are not behind the field. You are in front of it. This has two consequences: (a) no recipe to copy, (b) no benchmark to compare against. Both raise the value of Tier 0 (dumb-baseline comparison) — without a published reference point, the kNN baseline is your only honest yardstick for whether JEPA works at all.

---

## Recommended approach — tiered, simple-first

### Tier 0 — kNN baseline (mandatory; do this before anything else)

No model. For each held-out snapshot, predict its embedding by averaging the k=5 nearest training-snapshot embeddings in (era, phase, machine_type) space. Measure per-channel residual.

**Why mandatory**: the TGB benchmark result (EdgeBank, a non-learned heuristic, beats most temporal GNNs on several tasks) is the cautionary tale here. If kNN matches JEPA residual, JEPA is dead weight. Cost is ~50 LOC and one afternoon.

### Tier 1 — Cross-channel JEPA (highest expected value, lowest risk)

- **Context**: `semantic_emb` + `state_emb` of a card.
- **Target**: `graph_emb_causal` of the same card.
- **Predictor**: small transformer, ~100k–500k params (Polymer-JEPA scale).
- **Loss**: smooth L1 in hyperbolic space (Graph-JEPA's hyperbolic target — natural fit for Machine→Path→Place→Era hierarchy) + VICReg variance/covariance terms to prevent collapse.
- **Target encoder**: EMA-momentum copy of the encoder pipeline that produces `graph_emb_causal`.
- **Training data**: all 234 cards — no temporal split needed (context and target are same-card, different-channel).

**Why this one first**: only JEPA variant where (a) you have ≥234 training samples, (b) the encoders are already trained, (c) the output is immediately useful as a `check_stub_consistency` tool, (d) tests whether the channels carry overlapping mutual information at all. If this fails, the harder variants will too.

**Surfaces as tool**: `check_stub_consistency(stub_payload) → { residual, per_channel_breakdown, verdict }`. Catches stubs whose authored couplings put them in a topological position inconsistent with their narrative + state. See `docs/CARD_TO_KG.md` §13.3 for the proposal lifecycle this would slot into.

### Tier 2 — Trajectory JEPA (V-JEPA 2 / Joint-Embeddings-Go-Temporal pattern)

- **Context**: `state_emb` of [MM-Dawn, MM-Day] snapshots of a card.
- **Target**: `state_emb` of MM-Dusk snapshot.
- **Action conditioning** (V-JEPA 2-AC idea): pass `succession_type` and inter-phase year-delta as a learned action token to the predictor.
- **Training data**: ~500 trajectory triples from the 610 snapshots. Augment with framework-native generator-produced synthetic transitions (Wave 6 brief: `research/02-causal-substrate/framework-native-generators/`).
- **Replaces** the deferred Phase 4.5 ROLAND-style snapshot GNN — same intent, fewer moving parts, leans on the existing frozen `state_emb` encoder.

**Surfaces as tool**: `predict_next_snapshot(card_id, target_phase) → { predicted_state_emb_summary, nearest_existing_snapshots }`.

### Tier 3 — Lineage JEPA (cross-era prediction core, most ambitious)

- **Context**: full 5-channel embedding of predecessor card + `succession_type` action token.
- **Target**: 5-channel embedding of successor.
- **Multi-step**: TD-JEPA-style policy-conditioned prediction so the same predictor handles 1-step, 2-step, k-step succession (relevant for predicting LM-Dawn machines 2+ steps from MM-Day source).
- **Data**: ~100 known lineage chains is too few alone — has to lean on synthetic transitions from framework-native generators and the autoresearch loop's accepted proposals.

**Surfaces as tool**: `predict_successor(card_id, target_era, target_phase, succession_type) → { nearest_existing_cards, max_neighbor_distance, gap_indicator }`. When `gap_indicator` is high, the LLM knows it should `propose_machine_stub` rather than cite an existing card.

### Tier 4 — H-JEPA (defer until single-level works)

Hierarchical multi-scale predictor (snapshot < card < lineage < era-phase). The hierarchy is natural in the schema but no published H-JEPA-on-graphs result exists. Don't build until Tiers 1–3 validate. Reference implementation if needed: [jonwiggins/H-JEPA](https://github.com/jonwiggins/H-JEPA).

---

## How JEPA outputs slot into the tool layer

The tool layer (see `docs/CARD_TO_KG.md` §13) currently exposes 17 tools across citation / query / construction families. JEPA adds three:

| New tool | Family | Tier | Purpose |
|---|---|---|---|
| `check_stub_consistency(payload)` | construction | 1 | Cross-channel JEPA residual on a proposed stub; returns verbal verdict + per-channel breakdown. Cheap local hallucination check, no Opus call. |
| `predict_next_snapshot(card_id, target_phase)` | query | 2 | Trajectory JEPA forward → VSS lookup near predicted point → return nearest existing snapshots. Used for `<|trace|>` cite completion when phases are sparse. |
| `predict_successor(card_id, target_era, target_phase, succession_type)` | query | 3 | Lineage JEPA forward → VSS lookup → return nearest existing cards + gap indicator. When gap is large, the LLM knows to call `propose_machine_stub`. |

**Key design pattern: predict-then-ground.** JEPA outputs raw embeddings, which are not useful to feed to an LLM directly. Every JEPA tool must bridge embeddings to symbolic anchors (named card IDs, scalar scores, verbal verdicts) before returning. The dispatcher contract is: tool inputs are JSON-schema'd, tool outputs are JSON-schema'd, embeddings stay inside the tool implementation.

**Integration with autoresearch (Tier 4 of `docs/IMPLEMENTATION_TIERS.md`)**: JEPA gives the autoresearch loop a cheap, fast plausibility signal complementary to the Opus judge. The predictor's residual on a held-out card becomes a learning signal independent of the user-owned judge rubric.

---

## Risks (read carefully before committing to implementation)

1. **Sample size below any published JEPA.** Polymer-JEPA is the closest scale-comparable reference and even it had more samples than 500 transitions. Real possibility: predictor never beats Tier 0 kNN. The cross-channel variant (Tier 1) is the only tier where data scale is comfortably enough (234 cards). Don't start with Tier 2 or 3.
2. **Collapse is overwhelmingly likely without regularization.** VICReg variance/covariance terms + EMA target encoder + asymmetric augmentation are non-negotiable at this scale. Instrument predicted-embedding variance from epoch 1. Mandatory pre-reading: [Apple ML "How JEPA Avoids Noisy Features"](https://machinelearning.apple.com/research/implicit-bias).
3. **"Slow features" bias.** JEPA preferentially predicts things that don't change. At your scale, the predictor will happily learn to output era/phase one-hots (which are static within a snapshot) and call it a day. Mitigation: strip era/phase signal from the target encoder's input on the trajectory variant.
4. **No published evidence cross-channel prediction works on graphs.** Tier 1 is novel and may simply not have enough mutual information between channels to learn anything useful. This is the cheapest experiment, which is why it's first.
5. **TGB sobering datapoint.** EdgeBank (a non-learned heuristic) still beats most temporal GNNs on several TGB tasks. Tier 0 baseline is mandatory; if kNN matches JEPA residual, the JEPA work is wasted.
6. **Synthetic-transition contamination.** Tier 2 and Tier 3 lean on framework-native-generator-produced synthetic transitions to pad the training set. If the generators have a systematic bias, the JEPA inherits it. Mitigation: hold out real lineage chains from training; train on (real + synthetic), validate on (real held-out only).

---

## Reading list — read in this order before implementing

Ordered by load-bearing-ness for the proposed approach. Total reading time ~4–5 hours.

1. **Graph-JEPA** — Skenderi, Li, Tang, Cristani; TMLR Jan 2025. [arXiv:2309.16014](https://arxiv.org/abs/2309.16014) · [code](https://github.com/geriskenderi/graph-jepa). The only first-principles graph-JEPA reference. Hyperbolic prediction target is directly applicable to Machine→Path→Place→Era hierarchy. Read first.
2. **TD-JEPA** — Bagatella, Pirotta, Touati, Lazaric, Tirinzoni (Meta FAIR), Oct 2025. [arXiv:2510.00739](https://arxiv.org/abs/2510.00739). Closest published paradigm to cross-era prediction: zero-shot multi-task latent prediction with collapse-avoidance proof. The action-conditioning recipe transfers to lineage JEPA.
3. **Joint Embeddings Go Temporal** — Sept 2025. [arXiv:2509.25449](https://arxiv.org/abs/2509.25449). Explicit JEPA-for-time-series extension. Directly relevant to Tier 2 trajectory JEPA.
4. **V-JEPA 2 and V-JEPA 2-AC** — Assran, Bardes, Ballas et al. (Meta), Jun 2025. [arXiv:2506.09985](https://arxiv.org/abs/2506.09985) · [Meta blog](https://ai.meta.com/blog/v-jepa-2-world-model-benchmarks/). Action-conditioning recipe + the small-data post-training trick (<62 h video → zero-shot robot deployment). Your sample-size benchmark.
5. **Polymer-JEPA** — Piccoli, Vogel, Weber, Jun 2025. [arXiv:2506.18194](https://arxiv.org/pdf/2506.18194). The only published JEPA reference at scarce-label scale comparable to yours. Explicit claim: gains "particularly when labeled data is very scarce."
6. **Apple ML — How JEPA Avoids Noisy Features**. [machinelearning.apple.com/research/implicit-bias](https://machinelearning.apple.com/research/implicit-bias). Mandatory for understanding collapse and the slow-features bias. Read before writing any predictor code.
7. **Graph Foundation Models — A Comprehensive Survey** — May 2025. [arXiv:2505.15116](https://arxiv.org/abs/2505.15116). Taxonomy + the three-heterogeneity framing (feature / structure / task). Useful to position the Prime Radiant stack in the field.
8. **DINO-WM** — Zhou et al. (NYU), Nov 2024. [arXiv:2411.04983](https://arxiv.org/abs/2411.04983) · [dino-wm.github.io](https://dino-wm.github.io/). The frozen-encoder + small-predictor argument with planning results. Pattern reference for keeping the five Prime Radiant encoders frozen.
9. **Next-Latent Prediction Transformers** — Nov 2025. [arXiv:2511.05963](https://arxiv.org/html/2511.05963v1). Confirms latent-space prediction "better avoids shortcut learning and yields more generalizable solutions" — relevant load-bearing claim for the small-data regime.
10. **JPEB-GSSL (Predict, Cluster, Refine)** — Srinivasan & Omkumar CU, Feb 2025. [arXiv:2502.01684](https://arxiv.org/abs/2502.01684) · [code](https://github.com/Deceptrax123/JPEB-GSSL). Subgraph-masking JEPA variant with GMM pseudo-label term; useful if you want to extend Tier 1 to mask subgraphs of the KG.

Optional / domain-tangential:

- **Generalist Forecasting with Frozen Video Models via Latent Diffusion** — Jul 2025. [arXiv:2507.13942](https://arxiv.org/abs/2507.13942). Frozen-encoder forecasting confirms the architectural pattern.
- **3H-TH hyperbolic KGE** — [arXiv:2305.13015](https://arxiv.org/pdf/2305.13015). Hyperbolic KGE that captures multiple relational properties simultaneously; relevant if cross-channel JEPA's hyperbolic target needs richer geometry.
- **H-JEPA reference implementation** — [github.com/jonwiggins/H-JEPA](https://github.com/jonwiggins/H-JEPA). Code only, no paper. For Tier 4 if/when it gets unblocked.

---

## Where this slots into the existing plan

| Existing plan element | JEPA disposition |
|---|---|
| `MVP_PLAN.md` §4 deferred ROLAND-style snapshot GNN | Tier 2 (trajectory JEPA) is the proposed replacement — same intent, smaller surface, leans on existing frozen `state_emb`. |
| `docs/IMPLEMENTATION_TIERS.md` Tier 3 (tools/query.py) | Tier 1 (cross-channel JEPA) + the three new tools above can ship alongside Tier 3 if scoped early; otherwise as a Tier 3.5 follow-up. |
| `docs/IMPLEMENTATION_TIERS.md` Tier 4 (autoresearch) | JEPA residual on held-out cards becomes a cheap plausibility signal complementary to the Opus judge. Reduces Opus call volume. |
| `docs/CARD_TO_KG.md` §9 (embedding channels) | No changes needed. JEPA consumes the existing five channels; only the predictor is new. |
| `docs/CARD_TO_KG.md` §13 (tool families) | Three new tools (`check_stub_consistency`, `predict_next_snapshot`, `predict_successor`). Schemas to be drafted if/when Tier 1 implementation proceeds. |

---

## Open questions

1. **Hyperbolic target geometry — which model?** Graph-JEPA uses unit-hyperbola Lorentz model. 3H-TH uses 3D rotation+translation in hyperbolic space. The right choice depends on whether you want to encode just hierarchy (Lorentz) or hierarchy + relational properties (3H-TH). Decide before Tier 1 implementation.
2. **Which channel(s) for the EMA target encoder?** All five channels are produced by different pipelines (Cloudflare embeddinggemma, deterministic, TF-IDF→SVD, temporal node2vec). EMA-momentum updates on the deterministic / SVD / node2vec channels are conceptually awkward. Probably restrict EMA to a learned projection head on top of the frozen channel, not the channel itself.
3. **Synthetic transition validation.** Framework-native generators produce candidate transitions but their accuracy is itself unvalidated. Need a Wave-7-scorecard-style validation pass on the generators before trusting their synthetic transitions in JEPA training. Tracked in `docs/CARD_TO_KG_QUESTIONS.md` as a downstream concern.
4. **LLM-as-predictor.** Truly speculative: replace the small JEPA predictor with the Gemma 4 tool-call loop itself. The LLM emits a `propose_machine_stub` whose embedding is then scored against the JEPA-predicted target. This collapses Tier 3 and the autoresearch loop into one structure. No published precedent; would be a Phase 5+ research direction if any of Tiers 1–3 land first.

---

## Decision criteria for picking up this thread

Before any agent starts implementation work from this note:

- [ ] Tier 3 of `docs/IMPLEMENTATION_TIERS.md` is complete (the multi-turn reasoning loop works end-to-end with the existing 17 tools). JEPA tools only matter if there's a reasoning loop to call them.
- [ ] Tier 0 kNN baseline has been measured. Per-channel residuals are recorded. If kNN residual on held-out snapshots is below ~0.3 (cosine), the JEPA gain is likely too small to be worth building.
- [ ] User has read this note and approved proceeding. JEPA is exploratory; do not implement without explicit approval.
- [ ] At least papers 1, 2, 5, and 6 in the reading list above have been read.

If all four boxes are checked, Tier 1 cross-channel JEPA is the place to start. Estimate: ~1500 LOC for predictor + tool wrapper + training script + held-out evaluation harness. ~2–3 days of focused work for a competent agent.
