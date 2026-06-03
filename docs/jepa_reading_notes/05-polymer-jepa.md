# 05 — Polymer-JEPA (Piccoli, Vogel, Weber; Jun 2025, arXiv:2506.18194)

Most scale-comparable reference: scarce-label, small-graph regime.

## 1. Core mechanism
Context/target split on a single polymer graph. Best config: random-walk subgraphing, context = 60% of graph, single target = 10%. Encoder is a wD-MPNN (weighted directed MPNN), 3 layers, hidden dim 300. Predictor is an MLP taking context summary `s_x` plus a linearly-transformed target positional token (RWSE structural encoding at node + subgraph level). Predictor parameter count NOT stated.

## 2. Scarce-label result
Explicit claim: gains appear "particularly when labeled data is very scarce." R² improvement ranges from **39.8% at 0.4% labeled (192 polymers)** down to **0.4% at 8% labeled (~3,440 polymers)** for EA prediction on conjugated copolymers. Benefit plateaus past ~4% (~1,728 samples). Cross-domain transfer to diblock copolymers: AUPRC +0.02–0.1 across 191–3,824 samples.

## 3. Regularization / collapse-avoidance
NO VICReg, NO EMA/momentum target encoder, NO stop-gradient described — encoder synchronization is unspecified. Collapse is never discussed. Anti-collapse relies only on (a) target not overlapping context substantially, (b) re-sampling subgraphs each epoch, and (c) an auxiliary pseudolabel head (predict molecular weight from target embedding via MLP), trained jointly — motivated by prior empirical results, not framed as collapse prevention.

## 4. Transfers to PR cross-channel JEPA (~234 samples)
- 234 samples sits right in their steepest-gain band (192–384). Pretraining payoff is plausible here.
- Predictor: keep it a small MLP, not a heavyweight net — they got 39.8% R² gains with a lightweight MLP predictor.
- Loss: plain MSE (L2) in latent space is sufficient; the auxiliary pseudolabel head (predict a cheap known scalar per card) is a strong, simple stabilizer worth replicating over VICReg complexity.

## 5. Caution
They report NO explicit collapse safeguard (no EMA/stop-grad/VICReg) and never measure collapse — so their stability may owe to the auxiliary head + 17k-sample pretraining pool. PR has no such large unlabeled pool; do NOT assume MSE-only will avoid latent collapse at 234 samples — add stop-gradient or VICReg variance terms defensively.
