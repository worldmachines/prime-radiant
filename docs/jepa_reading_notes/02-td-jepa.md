# TD-JEPA reading note

Bagatella, Pirotta, Touati, Lazaric, Tirinzoni (Meta FAIR), Oct 2025 — arXiv:2510.00739.

## 1. Core mechanism
Not one-step JEPA: a **policy-conditioned multi-step latent predictor** `T_φ` is trained by a **TD bootstrap in latent space** (Eq. 7):
`L = E‖ T_φ(φ(s),a,z) − sg[ φ(s′) + γ·T_φ(φ(s′),a′,z) ]‖²`.
The prediction target is the next **task-encoded** state `φ(s′)` plus the discounted prediction of itself (sg = stop-gradient). Prop. 1: this makes `T_φ` approximate **successor features** `F^π_z` — expected discounted future latent occupancy under policy family `{π_z}` — recovering a low-rank factorization of the successor measure `M^π_z ≈ φ·T_z·ψᵀ`. Reward-free, offline/off-policy.

## 2. Action / task conditioning
Predictor signature `T_φ: ℝ^{d_φ} × A × Z → ℝ^{d_ψ}`. State encoder `φ(s)`, **action `a` passed explicitly**, and **task vector `z ∈ Z`** (the task-encoder `ψ`'s latent space) parameterizes the policy `π_z`. A symmetric reverse predictor `T_ψ` maintains mutual predictiveness. Test time: pick `z` for any reward → zero-shot policy, no encoder retraining.

## 3. Collapse avoidance
Doubly-latent bootstrapping can collapse to zero. Their argument (Thm 2): with **orthonormal init `φᵀφ = I`** plus **orthonormality regularization** (Alg. 1), the covariances `φᵀφ`, `ψᵀψ` stay **constant over (idealized continuous-time) training**, so representations cannot shrink to a degenerate point. Load-bearing pieces: stop-gradient targets, **separate forward/reverse networks**, orthonormal regularizer. Thm 3: TD-JEPA gradients match non-latent forward-TD on successor measures.

## 4. Transfers to Prime Radiant
Map **action `a` → `succession_type`** (the lineage edge label); `z` → era/regime task vector. Train `T_φ` purely on **frozen card embeddings** (`φ` = our semantic/state channels, kept fixed) as the cross-channel predictor over lineage chains — a successor-feature predictor of "where a machine-lineage flows." The FB-style trilinear `φ·T_z·ψᵀ` fits our multi-channel factorization.

## 5. Caution for ~234 cards / ~100 chains
TD bootstrapping needs many off-policy transitions; ~234 nodes / ~100 short chains is orders below their data regime. The orthonormality regularizer that prevents collapse needs enough samples to estimate `φᵀφ` — at this scale collapse is the likely failure. Prefer one-step/contrastive latent prediction, or skip the TD bootstrap until the corpus is far larger.
