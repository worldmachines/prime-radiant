# LLM-Causality Integration & DoWhy

Source session: 2026-05-22. Concepts only — no implementation code.

---

## §Gkountouras — Language Agents Meet Causality (arXiv 2410.19923, Oct 2024)

**Authors:** John Gkountouras, Matthias Lindemann, Phillip Lippe, Efstratios Gavves, Ivan Titov (U. Amsterdam / U. Edinburgh / QUVA Lab)

### Architecture

The paper proposes a Causal World Model (CWM) framework that integrates Causal Representation Learning (CRL) with LLMs. The core claim: LLMs carry incomplete/incorrect/inapplicable causal knowledge from pretraining; a learned CWM acts as a grounded simulator the LLM can query during planning.

Three-component pipeline:
1. **Causal Encoder** — built on BISCUIT (Lippe et al. 2023), a CRL framework. Encodes image observations X^t into disentangled latent representations z^t via autoencoder + normalizing flow. The NF enforces identifiability: each latent dimension z_i corresponds to a true causal variable C_i up to permutation.
2. **Language-Based Action Encoder** — replaces coordinate-based action vectors with text embeddings via a frozen Sentence Transformer (all-MiniLM-L6-v2 for GridWorld, SigLIP for iTHOR) plus a trainable 2-layer MLP head. Three modalities tested: Coordinate-based (CB), Text-based (TB), Hybrid (HB).
3. **Causal Transition Model + Decoder** — transition model p_ω(z^{t+1} | z^t, L_e(L^t)) predicts next latent state; a Causal Mapper m_θ extracts estimated causal variables C from z; a State Descriptor s maps C to natural language descriptions ℓ^{t+1}. Full decoder G = s ∘ m_θ.

During inference the model autoregressess in latent space, bypassing the autoencoder after the first step — enabling multi-step planning without decoding back to pixel space each step.

**Baseline:** RAP (Reasoning via Planning) methodology using LLaMA 3 (8B, 6-bit quantized) as the world model — a pure language-model world model with in-context examples.

**Environments tested:** (1) Dynamic 8×8 GridWorld with vehicles, traffic lights, obstacles; (2) Static 3D iTHOR kitchen with movable objects, appliances, receptacles.

### Key Results

**Table 1 — R² for action representations (GridWorld):**
TB (text-based) and HB (hybrid) are Pareto-optimal over CB in low-data regimes. At 1.5% of training data: CB 0.548, TB 0.603, HB 0.539. TB matches CB at full data (0.990 vs 0.987). Text encoding is more sample-efficient.

**Table 2 — N-step causal inference accuracy (CWM vs Baseline LM):**

| Steps | iTHOR-1 | iTHOR-2 | iTHOR-4 | GW-1 | GW-2 | GW-4 | GW-6 | GW-8 |
|-------|---------|---------|---------|------|------|------|------|------|
| CWM   | 0.824   | 0.680   | 0.630   | 0.954| 0.922| 0.829| 0.797| 0.758|
| BLM   | 0.482   | 0.285   | 0.110   | 0.391| 0.220| 0.085| 0.045| 0.005|

CWM maintains 75.8% accuracy at 8-step inference in GridWorld; the pure LM baseline collapses to 0.5%. iTHOR performance is lower overall, attributed to 3D coordinate representation as independent variables (a modeling choice, not a fundamental limit).

**Table 3 (per-action category, iTHOR):** CWM excels at ToggleObject (0.957) and OpenObject (0.926); struggles with PutObject (0.506) and PickupObject (0.431) due to 3D coordinate representation mismatch.

**Table 4 — Planning success rates:** CWM achieves 0.58 success rate on 2-step iTHOR vs 0.25 for BLM; 0.42 vs 0.06 on 8-step GridWorld. Efficiency gain: CWM takes fewer steps on average when it succeeds.

### Prime Radiant relevance

The CWM pattern — a learned structural model providing grounded intervention semantics that an LLM queries — is directly analogous to the Machine Card + PageRank subgraph acting as a grounded world model for the Gemma 3 reasoner. Text-based action encoding's data efficiency advantage is notable: natural language descriptions of Machine couplings/signals should suffice as action representations without requiring coordinate supervision.

---

## §Pearl-LLM-Position — Judea Pearl on LLMs and Causal Reasoning (2024–2025)

Sources: CausalLens fireside chat (causalai.causalens.com), Acalytica summary, search synthesis.

### The functional-approximator reframe

Pearl's core move: sidestep the unanswerable question of "what are LLMs?" by treating them as functional approximators — a class of object whose limitations are precisely known from causal theory.

Direct quotes (from CausalLens blog / Acalytica):
- "Let's not talk about LLMs because we don't know what they are. But let's talk about deep learning as a functional approximator."
- "Every time the answer consists of a function, let's approximate it using deep learning."
- "For instance, take the Back-Door formula — it's just an adjustment for certain variables, a probability distribution. Go ahead and approximate that using deep learning."
- "There are certain limitations — mathematical limitations — that cannot be solved by making models bigger."
- "Deep learning essentially gives you a functional approximation." "Deep learning can give you answers to a very limited class of questions."

### Operational rule

**If the causal query's answer is a function (a mapping from inputs to outputs), use deep learning / LLMs to approximate it. If the query requires intervention or counterfactual reasoning (rungs 2–3 of the causal ladder), no amount of scale can substitute for an explicit causal model.**

This implies a division of labor: LLMs are legitimate sub-components for estimating nuisance functions (e.g., propensity scores, outcome regressions, the adjustment distributions in the backdoor formula) but cannot themselves perform do-calculus or counterfactual imagination without an external SCM.

### Causal Parrots framing

The "causal parrots" label originates with Zecevic et al. (2023, arXiv:2308.13067) — Pearl endorsed rather than coined it. The claim: LLMs can "talk causality" (reproduce surface-level causal language from training data) without performing genuine causal inference. Since LLMs are trained exclusively on observational text, they are by construction confined to Rung 1 (association) of the causal hierarchy.

### On AGI

"Causal reasoning is important, but it is not sufficient. It has to be coupled with natural language understanding, with vision — with many other things."

### Prime Radiant relevance

Pearl's division of labor maps cleanly onto the MVP stack: the Machine Card graph + do-calculus / d-separation reasoning handles Rung 2–3 queries (what would happen if we intervene on this coupling?); Gemma 3 / LLM handles Rung 1 function approximation (what description best fits this subgraph?). This is the theoretical justification for the hybrid architecture.

---

## §DoWhy — Python Library for Causal Inference (py-why/dowhy)

Source: pywhy.org/dowhy, DoWhy-GCM arXiv 2206.06821, GitHub py-why/dowhy.

### Four-Step API

DoWhy's core API enforces an explicit four-step workflow:

1. **Model** — Encodes prior causal knowledge as a formal DAG. The user specifies a causal graph; DoWhy makes assumptions explicit as first-class citizens rather than implicit in estimation code. Primary input: a NetworkX DiGraph or GML string.

2. **Identify** — Graph-based identifiability analysis. Given the DAG and a causal query (treatment → outcome), DoWhy automatically determines whether the effect is non-parametrically identifiable using: backdoor criterion, frontdoor criterion, instrumental variables, or the general ID algorithm. Returns an "estimand" — a statistical expression derivable from observational data.

3. **Estimate** — Applies statistical estimators consistent with the identified estimand. Methods available: propensity score matching/stratification/weighting, outcome regression (linear, GLM), doubly-robust estimators, instrumental variable (Wald, regression discontinuity), frontdoor/mediation (two-stage regression).

4. **Refute** — Tests robustness of the estimate via automated falsification: add a random common cause, replace treatment with a placebo, remove a random subset of data, simulate unobserved confounders. Each refutation test should leave the estimate approximately unchanged if it is valid.

Key design principle: strict separation between identification (graph / structural question) and estimation (statistical question). This means swapping estimators does not change the identification logic, and vice versa.

### GCM Subpackage

DoWhy-GCM (merged into core as `dowhy.gcm`) is a complementary extension for questions beyond average treatment effects — distributional effects, anomaly attribution, counterfactual generation, causal feature importance.

Core objects:
- `gcm.StructuralCausalModel(nx.DiGraph([("X","Y"),("Y","Z")]))` — wraps a NetworkX DAG with causal mechanism slots for each node.
- **Root nodes** get marginal distributions (e.g., `gcm.EmpiricalDistribution()`).
- **Non-root nodes** get functional causal models of the form X_i = f(PA_{X_i}, N_i) where N_i is independent noise. Examples: `gcm.AdditiveNoiseModel(prediction_model=...)`, `gcm.ClassificationModel(...)`.
- **Automatic assignment:** `gcm.auto.assign_causal_mechanisms(causal_model, data)` selects appropriate mechanism types based on data type and fits them.
- **Manual assignment:** `causal_model.set_causal_mechanism("node_name", mechanism_instance)` — allows injecting custom mechanisms, including arbitrary sklearn-compatible models or learned neural components.
- **Fit:** `gcm.fit(causal_model, data)` — fits all mechanisms to a Pandas DataFrame.

After fitting, the GCM supports: counterfactual queries, intervention sampling via `gcm.interventional_samples()`, anomaly attribution via Shapley-value-based `gcm.attribute_anomalies()`, and distributional change attribution.

### NetworkX integration

Causal graphs are specified as `networkx.DiGraph` objects — nodes are variable names (strings), directed edges encode direct causes. DoWhy also accepts GML format strings (preferred for persistence) and DOT format. The NetworkX representation means standard graph algorithms (ancestors, d-separation, Markov blanket) are directly available. This makes DoWhy's graph layer composable with any NetworkX-based analysis, including the prime-radiant networkx graph planned for HippoRAG-lite PageRank retrieval.

### CausalNex — brief comparison

CausalNex (QuantumBlack/Kedro ecosystem) uses Bayesian Networks as its primary representation — discretized variables, CPT-based learning, bnlearn-style structure learning. It focuses on structure learning from data and BN-based inference. DoWhy is agnostic to the estimation method and explicitly separates identification from estimation; it does not learn graph structure by default but accepts any user-supplied DAG. For structured domain knowledge situations (like Machine Cards where causal structure is hand-specified from research), DoWhy's explicit-graph-input approach is a better fit than CausalNex's data-driven structure learning. DoWhy also has broader coverage of estimation methods beyond BN inference.

### Prime Radiant relevance

The four-step API maps directly onto the planned prime_radiant DAG layer: (1) the Machine Card graph is the Model; (2) d-separation / backdoor identification determines which card fields can be estimated from the observable signal; (3) estimation can use the gemma3-embedding vectors as nuisance function approximators (Pearl's functional-approximator rule applied); (4) refutation tests provide a principled way to test whether a proposed `<|coupling|>` token is consistent with the retrieved subgraph. The GCM subpackage's ability to register custom causal mechanisms (arbitrary sklearn or neural models) means the gemma3-embedding MLP could be slotted in as a non-root node mechanism without framework changes.
