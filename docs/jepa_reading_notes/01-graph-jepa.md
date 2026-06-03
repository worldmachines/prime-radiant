# Graph-JEPA (Skenderi, Li, Tang, Cristani — TMLR Jan 2025, arXiv:2309.16014)

## 1. Core mechanism
A graph is cut into non-overlapping subgraph "patches" via **METIS** (maximizing intra- vs inter-cluster links), then each patch gets a **1-hop neighborhood expansion** to restore connectivity. One random patch is the **context x**; **m** others are **targets Y = {y₁…yₘ}**. Context encoder `Ec` (Transformer blocks, no self-attention) gives `zˣ = Ec(x)`; target encoder `Et` (Hadamard self-attention) gives `Zʸ = Et(Y)`. A small predictor maps `zˣ + Pₗ` (Pₗ = max RWSE positional embedding over patch l) to the target's coordinate. Single context implicitly regularizes long-range dependency learning.

## 2. Hyperbolic prediction target
Targets are predicted **not** as full d-dim vectors but as 2D coordinates on a **unit hyperbola**: `ψˡʸ = [cosh(αˡʸ), sinh(αˡʸ)]`, where the hyperbolic angle `αˡʸ = (1/N)Σ Zˡʸ⁽ⁿ⁾` averages the d-dim target code into one scalar. The predictor outputs `ψ̂ ∈ ℝ²`. Hyperbolic geometry encodes the **implicit hierarchy** in graph-level concepts (tree-like exponential volume growth) while the scalar angle keeps high-dim expressivity — avoiding the dimensionality/performance tradeoff of full Poincaré embeddings.

## 3. Collapse-avoidance recipe
(a) **Stop-gradient + EMA** target encoder (no shared weights/optimizer); linear analysis shows shared weights collapse to the 0-vector. (b) **Deliberately weak predictor** — simpler/less expressive than encoders so it cannot fit trivial solutions when targets resemble each other. (c) **Smooth-L1** loss (β-thresholded), outlier-robust vs L2.

## 4. Transfer to Prime Radiant cross-channel JEPA
Map cleanly: context = concat(semantic_emb + state_emb), target = graph_emb_causal of the **same card** — no METIS needed, channels are the patches. Keep EMA target encoder, stop-grad, weak predictor. The 2D-hyperbola target is attractive: predict a scalar-angle summary of graph_emb_causal rather than all 64 dims, encoding causal-hierarchy depth.

## 5. Caution for 234 samples
Graph-JEPA trains on thousands of graphs; at 234 samples a Transformer-with-EMA pair will overfit/collapse. Shrink encoders drastically, lean on the weak-predictor + hyperbola compression as the main regularizers, and validate against a collapse probe (representation variance).
