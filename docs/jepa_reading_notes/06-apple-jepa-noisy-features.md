# 06 — How JEPA Avoids Noisy Features (Apple, arXiv 2407.03475)

Source: https://machinelearning.apple.com/research/implicit-bias · https://arxiv.org/abs/2407.03475

## 1. Core finding — the implicit bias of self-distillation
JEPA (online encoder predicting an EMA-target encoder's output in latent space)
is biased toward **high-influence features**: features with large *regression
coefficients* (ρ) for predicting the target, **not** features with large variance
(λ). MAE/PCA-style objectives instead chase high-variance (λ) directions. JEPA can
*invert* the variance-ordered learning curve, steering away from the top-variance
subspace toward the semantically predictive subspace. This bias only emerges when
the encoder is **deep**; shallow encoders behave like variance-maximizers.

## 2. "Slow features" bias — and the static-signal trap
The popular "JEPA learns slow/stable features" story is *refined* here: the real
selector is influence (predictability across paired inputs), and static signals are
maximally predictable. **Caution for us:** any target component that is constant
within a card (era/phase one-hots in `graph_emb_causal`) has ρ→trivially-high and
λ→0. JEPA will happily lock onto it, since predicting a constant is free. Detect:
if predicted embeddings converge to a per-batch constant, that "slow feature" is
degenerate, not semantic.

## 3. Collapse mechanism + what counteracts it
Without asymmetry the online and target encoders both shrink to a constant (rank-0)
solution — predicting a constant gives zero loss. Counteracted by: **EMA momentum**
(target lags, can't co-collapse instantly), **stop-gradient** on the target branch,
a **predictor/projection head** (absorbs the asymmetry), and explicit **variance
regularization** (VICReg-style) forcing non-degenerate spread.

## 4. Implications for our 234-sample cross-channel JEPA
Context = semantic+state, target = `graph_emb_causal`. With n=234 the EMA target is
near-static early, so collapse is the default failure: the predictor outputs one
vector for all cards (loss→0, dims dead). **Detect from epoch 1:** log per-dimension
variance / mean pairwise distance of *predicted* embeddings each epoch; collapse =
variance decaying toward 0 or rank dropping. Watch especially for it latching onto
static era one-hots inside the target (high-influence but uninformative).

## 5. Caution / instrumentation
Instrument predicted-embedding **variance and effective rank from epoch 1**, plus an
off-diagonal covariance check; abort/regularize if variance falls below a floor.
Strip or down-weight invariant one-hots in the target before training.
