# Pearl SCM Formalism — Structured Notes

**Primary source:** Pearl, J. (2009). "Causal Inference in Statistics: An Overview." *Statistics Surveys*, 3, 96–146. (open access: https://ftp.cs.ucla.edu/pub/stat_ser/r350.pdf)  
**Secondary sources:** Pearl, J. (2009). *Causality: Models, Reasoning, and Inference* (2nd ed.). Cambridge UP. Stanford Encyclopedia of Philosophy, "Causal Models." Pearl & Mackenzie (2018), *The Book of Why*.

---

## 1. Precise SCM Definition — Three Components

A **Structural Causal Model** M is a 4-tuple ⟨V, U, F, P(U)⟩:

**V — Endogenous variables:** The set of observable variables whose values are determined within the model. Examples: X (treatment), Y (outcome), Z₁, Z₂ (measured covariates).

**U — Exogenous variables (noise/disturbances):** Background factors not explained by other variables in the model. Each Uᵢ captures everything excluded from the structural equation for Vᵢ — unmeasured causes, measurement error, inherent stochasticity. In the default (Markovian) case the Uᵢ are assumed mutually independent; correlated Uᵢ are indicated by dashed bi-directed arcs in the DAG.

**F — Structural equations:** A set of functions, one per endogenous variable:

```
Vᵢ = fᵢ(PA(Vᵢ), Uᵢ)
```

where PA(Vᵢ) ⊆ V denotes the endogenous *parents* of Vᵢ in the DAG, and Uᵢ is the local noise term. Critically, each fᵢ is an *autonomous mechanism*: it describes a causal process that remains stable under interventions on other variables. Pearl's minimal example from r350:

```
Z = f_Z(U_Z)          # exogenous cause
X = f_X(Z, U_X)       # X caused by Z plus noise
Y = f_Y(X, U_Y)       # Y caused by X plus noise
```

**P(U) — Noise distribution:** A joint probability distribution over U. Given P(U), the structural equations induce a unique observational distribution P(V) over the endogenous variables. For Markovian models this factorizes as:

```
P(v₁, v₂, ..., vₙ) = ∏ᵢ P(vᵢ | PA(vᵢ))    [Causal Markov Condition]
```

**The DAG** G is implied by F: there is an arrow from Vⱼ to Vᵢ iff Vⱼ appears as an argument of fᵢ. The DAG encodes *qualitative* causal structure; the structural equations encode *quantitative* mechanism; P(U) encodes *uncertainty*.

---

## 2. Do-Operator — Semantics and Graph Mutilation

**The core distinction:** P(Y | X=x) is observational — it conditions on *seeing* X=x, which may reflect confounding. P(Y | do(X=x)) is interventional — it models *forcing* X to value x, overriding whatever normally causes X.

**Graph mutilation (surgical intervention):** do(X=x) is implemented by:
1. Replacing the structural equation for X with the constant `X = x`, severing X from its natural causes.
2. Deleting all incoming arrows to X in G, producing a mutilated graph G_x.
3. Recomputing the distribution using the remaining equations in G_x.

Formally, the post-intervention distribution in the Markovian case is the *truncated product formula* (Pearl r350, Corollary 1):

```
P(v₁,...,vₙ | do(X=x₀)) = ∏_{Vᵢ ∉ X} P(vᵢ | PA(vᵢ)) |_{X=x₀}
```

The factors for intervened variables simply disappear from the product.

**Intuition:** If aspirin intake X is normally influenced by headache severity H (a confounder also affecting recovery Y), observing X=1 tells us something about H. But do(X=1) — a doctor administering aspirin regardless of headache — severs that link: H no longer predicts X, eliminating the spurious back-door path H→X and H→Y.

**Do-calculus:** Pearl derives three inference rules (the do-calculus, 1995) that allow symbolic manipulation of do-expressions relative to the graph. Under suitable graphical conditions these rules are complete: any identifiable causal quantity can be derived from observational data using them.

---

## 3. D-Separation — Definition and Role in Identifiability

**Path terminology:** A *path* is any sequence of nodes connected by edges regardless of arrow direction. A *collider* on path p is a node Z where two arrows both point *into* Z along p: ... → Z ← ...

**D-separation (Definition 1 in Pearl r350):** A set S of nodes *blocks* path p if either:
- (i) p contains at least one *non-collider* (a node that emits at least one arrow along p) that is in S, OR
- (ii) p contains at least one *collider* that is *outside* S and has no descendant in S.

S **d-separates** X from Y in G if S blocks every path between X and Y.

**Why colliders behave differently:** A collider Z blocks the path by default (when Z ∉ S). But conditioning on Z *opens* the path — this is Berkson's paradox. Example: Hospital admission (collider) is caused by both Disease A and Injury B. Among hospitalized patients, A and B become negatively correlated even if independent in the general population.

**Connection to conditional independence:** If S d-separates X and Y in G, then X ⊥⊥ Y | S in every distribution P consistent with G (Markov condition). Faithfulness adds the converse: observed independencies in P arise *only* from d-separation.

**Why it matters for identifiability:** D-separation lets researchers read off conditional independence constraints from the DAG alone, without doing any computation. It underlies the back-door and front-door criteria and the general ID algorithm. If a sufficient adjustment set S can be found graphically, the causal effect P(Y|do(X)) can be estimated from purely observational data.

---

## 4. Three Rungs of the Ladder of Causation

Pearl's causal hierarchy (from *The Book of Why*, Chapter 1, and r60.pdf) partitions causal queries into three levels. Each rung requires strictly stronger assumptions than the one below — no amount of data from a lower rung can answer a higher-rung query without additional causal knowledge.

### Rung 1 — Association ("Seeing")
**Formal query:** P(Y | X=x) — conditional probability given observation.  
**Ability:** Detect statistical patterns, correlations, co-occurrences.  
**Typical tools:** Regression, correlation, classification, most machine learning.  
**Example:** "Patients who take aspirin have better recovery rates" — pure observation, confounding uncontrolled. "Ice cream sales and shark attacks correlate in summer" — spurious association via common cause (heat).  
**Limit:** Cannot distinguish correlation from causation; cannot predict consequences of intervention.

### Rung 2 — Intervention ("Doing")
**Formal query:** P(Y | do(X=x)) — distribution under forced intervention.  
**Ability:** Predict what will happen if we actively change X, controlling for confounders either experimentally or via graphical identification.  
**Typical tools:** RCTs, do-calculus, back-door/front-door adjustment, instrumental variables.  
**Example:** "If we ban cigarette advertising, how will smoking rates change?" or "What is the effect on recovery if a doctor administers aspirin regardless of headache severity?"  
**Limit:** Cannot answer retrospective questions about specific realized events; cannot estimate counterfactuals for individuals. An RCT gives average effects, not "would this patient have recovered?"

### Rung 3 — Counterfactuals ("Imagining")
**Formal query:** P(Y_x = y | X=x', Y=y') — probability that Y would have been y had X been x, given that we actually observed X=x' and Y=y'.  
**Ability:** Retrospective reasoning about individual-level hypotheticals; attribution ("was smoking the cause of this patient's cancer?"); mediation analysis; policy regret.  
**Typical tools:** Structural equations with unit-level noise U fixed; potential outcomes framework.  
**Example:** "Would Kennedy have survived had the motorcade taken a different route?" or "Would this patient have recovered had they not taken aspirin?" — requires knowing both the actual outcome and the counterfactual scenario for the same individual.  
**Limit:** Counterfactual quantities are not directly observable; strong functional-form or parametric assumptions are usually needed for identification (see §6).

---

## 5. Identifiability Conditions

### Back-Door Criterion

**Setup:** We want to identify the causal effect P(Y | do(X)) from observational data in the presence of confounders.

**Definition (Pearl r350, Definition 3):** A set S is *admissible* (satisfies the back-door criterion) relative to (X, Y) if:
1. No element of S is a descendant of X.
2. S blocks every *back-door path* from X to Y — i.e., every path ending with an arrow pointing *into* X.

**Adjustment formula:** When S is admissible:

```
P(Y=y | do(X=x)) = Σ_s P(Y=y | X=x, S=s) · P(S=s)
```

This is estimable entirely from observational data.

**Worked example (from Pearl r350, Figure 4):** Consider a DAG with variables {X, Y, Z₁, Z₂, Z₃, W₁, W₂} where unmeasured U confounds X and Y via Z₁ and Z₂. The admissible sets include {Z₁, Z₂, Z₃}, {Z₁, Z₃}, {W₁, Z₃}, and {W₂, Z₃}. The set {Z₃} alone fails because it does not block the path X ← W₁ ← Z₁ → Z₃ ← Z₂ → W₂ → Y — the collider Z₃ on this path is *opened* by including Z₃ in the conditioning set.

**Key insight:** We must avoid conditioning on descendants of X (which can introduce new biases) and avoid inadvertently opening collider paths.

### Front-Door Criterion

**When it applies:** Back-door adjustment fails when there is an unmeasured confounder U directly connecting X and Y (e.g., genetic predisposition linking both smoking and lung cancer). The front-door criterion offers an alternative when a complete mediator M exists on the X→Y causal path.

**Conditions for front-door identification (Pearl 1995):**
1. All directed paths from X to Y pass through M (M completely mediates the effect).
2. There are no unblocked back-door paths from X to M (X → M has no confounding).
3. All back-door paths from M to Y are blocked by X.

**Identification formula:**

```
P(Y=y | do(X=x)) = Σ_m P(M=m | X=x) · Σ_{x'} P(Y=y | M=m, X=x') · P(X=x')
```

**Canonical example:** Smoking (X) → Tar in lungs (M) → Lung cancer (Y), with unmeasured genetic predisposition U confounding X and Y. Because U does not directly affect M conditional on X, and X blocks back-door paths from M to Y, the front-door formula applies — despite the unmeasured confounder.

**Practical limitation:** Front-door identification requires that M be a *complete* mediator with no direct X→Y path and no separate confounding of M→Y. In the smoking example, if smoking also causes cancer via pathways other than tar (e.g., acrolein), the assumption breaks down and the criterion no longer applies. In practice, finding variables that satisfy all three conditions is rare.

---

## 6. Limits Pearl Acknowledges

Pearl is explicit in r350 and *Causality* about what SCMs cannot do:

**Causal assumptions are empirically unverifiable.** "Causal assumptions cannot be verified even in principle, unless one resorts to experimental control." The graph structure — which encodes which mechanisms exist — must come from domain knowledge, not from the data. Misspecified graphs produce confidently wrong causal conclusions.

**Non-identifiability in nonparametric models.** "In nonlinear systems, the result would also depend on the distribution of {U_X, U_Y} and, for that reason, attributional queries are generally not identifiable in nonparametric models." Rung-3 (counterfactual) quantities such as probability of causation and probability of necessity/sufficiency typically require parametric functional-form assumptions; without them, the quantities are only bounded, not point-identified.

**Acyclicity requirement.** The standard Markovian SCM requires a DAG — no directed cycles. Feedback loops, simultaneous equations, and equilibrium systems require extensions (e.g., cyclic SEMs, ADMG with dormant independencies) that complicate both d-separation and identification.

**Latent common causes.** When unmeasured confounders connect multiple endogenous variables, the model is *semi-Markovian* (depicted with bi-directed dashed arcs). D-separation extends to *m-separation* in these models, but many previously identifiable effects become non-identifiable. Pearl's ID algorithm handles a large class of semi-Markovian cases but cannot identify everything.

**Markov equivalence.** From observational data alone, the best one can do is identify a *Markov equivalence class* — the set of all DAGs that imply exactly the same conditional independencies. Multiple competing causal structures are indistinguishable without interventional data or additional constraints (e.g., linearity + non-Gaussianity exploited by LiNGAM).

**Faithfulness violations.** If structural coefficients cancel across paths (exact parameter cancellations), the observational distribution exhibits independencies not entailed by graph structure. The faithfulness assumption rules this out but does so by assumption, not proof.

**No guarantee against model selection errors.** Pearl notes that the do-calculus provides correct answers *given* a correct model, but does not itself supply procedures for testing whether the assumed DAG is correct. Model criticism requires separate tools (e.g., testing implied conditional independencies, sensitivity analysis).

---

*Notes composed from: Pearl (2009) r350 open-access PDF; Stanford Encyclopedia of Philosophy "Causal Models"; PMC article PMC2836213; Pearl & Mackenzie ladder-of-causation expositions. Date: 2026-05-22.*
