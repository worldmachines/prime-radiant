# Pearl: Structural-Edit Identifiability Under Edge Addition

**Compiled**: 2026-05-25
**Research question**: When does adding edges to an SCM at simulation time preserve vs. invalidate downstream identifiability?

---

## Core identifiability framework

An SCM over nodes V is a pair (G, F) where G is a DAG and F is a set of structural equations. Identifiability asks: can P(Y | do(X)) be uniquely computed from the observational distribution P(V) and the graph G?

Three key mechanisms:

**Back-door criterion** (Pearl 1993, formalized in *Causality* 2009 §3.3): A set Z satisfies the back-door criterion relative to (X → Y) in G if (i) no node in Z is a descendant of X, and (ii) Z blocks every path between X and Y that enters X via an incoming arrow. When satisfied, P(Y | do(X=x)) = Σ_z P(Y | X=x, Z=z) P(Z=z). This is *sufficient* but not necessary for identifiability.

**Front-door criterion**: Requires (i) all directed paths from X to Y pass through mediators M, (ii) no unblocked back-door path from X to M, and (iii) M's effect on Y is blocked by X. All three conditions must hold simultaneously — it is fragile to graph additions.

**D-separation and the ID algorithm**: A causal effect P(Y | do(X)) is identifiable if and only if there exists no "hedge" in the DAG (Shpitser & Pearl 2006, JMLR 2008). A hedge is a pair of C-forests (F, F') rooted at X that witnesses non-identifiability; the ID algorithm either returns an expression for P(Y | do(X)) in terms of observational quantities or outputs FAIL by exhibiting a hedge. Do-calculus is complete: an effect is identifiable iff the ID algorithm succeeds.

**Critical property — fewer edges = more conditional independencies**: A DAG's absent edges encode conditional independence assertions via d-separation. Adding an edge *removes* a conditional independence assertion from the model. This is the fundamental tension for runtime structural edits: existing identifiability proofs are derived under a specific set of d-separation facts; a new edge can destroy one.

---

## Edge addition: when identifiability is preserved

A new directed edge A → B is safe (preserves all existing identifiability proofs) under the following conditions:

1. **The new edge does not open any previously d-separated path.** If A and B were already d-connected in G (i.e., there was already a directed or confounded path between them), the edge adds no new information flow and cannot create a new back-door path for unrelated queries.

2. **The new edge lies entirely downstream of all intervention targets.** If X is the intervention variable and A is a descendant of X, then A → B does not create a new incoming back-door path into X and cannot open a new unblocked confounding route for P(Y | do(X)).

3. **The edge source A is not an ancestor of the treatment variable X.** If A is a non-ancestor of X and B is not involved in any existing adjustment set, the new edge does not affect existing back-door proofs for queries involving X.

4. **The edge does not form a new C-component with existing bidirected edges.** In semi-Markovian models (DAGs with hidden confounders represented as bidirected edges), a directed edge that connects two nodes already linked by a bidirected arc can merge C-components and introduce hedge structures.

In practice, conditions (2) and (3) together define a "safe zone": adding edges entirely within the sub-DAG downstream of all query treatment nodes is identifiability-preserving for existing upstream queries.

---

## Edge addition: when identifiability is invalidated

Adding A → B **invalidates existing identifiability proofs** under these conditions:

1. **Creates a new unblocked back-door path.** If the new edge A → B, combined with existing edges, opens a path of the form X ← ... ← A → B → ... → Y (or any path that enters X from the left and reaches Y), the original adjustment set Z may no longer block all confounding paths. Even if Z blocked every back-door path in the original G, it may fail in G + (A→B) because the new path may bypass Z entirely.

2. **Connects two nodes in different C-components that were previously separated.** In the ID algorithm's framework, a new directed edge can merge previously distinct C-components. This can create a hedge where none existed, making a previously identifiable effect non-identifiable.

3. **Violates a front-door mediator isolation condition.** If an existing identifiability proof used the front-door criterion and depended on "no back-door path from X to mediator M," a new edge that introduces any path X ← ... → M (even through multiple hops) destroys that proof entirely.

4. **Introduces a new ancestor of X from outside the adjustment set.** If A is unmeasured (not in Z) and the new edge A → B → ... → X makes A a new indirect cause of X, the existing adjustment set Z no longer satisfies back-door criterion condition (ii) because there is now an incoming path into X that Z cannot block.

5. **Source node A is a latent confounder of X and Y.** If A affects both X and Y (even indirectly through the new edge) and A is unobserved, this is equivalent to adding a bidirected arc in the semi-Markovian representation. Bidirected arcs directly introduce or extend C-components and are the canonical identifiability-breaking operation.

**Concrete failure case for Prime Radiant**: Suppose printing_press → literacy → fiscal_system is a front-door proof for P(fiscal | do(printing)). A Mesa ABM proposes adding trade_network → literacy (trade routes stimulate literacy). If trade_network is also an ancestor of printing_press (i.e., trade_network → printing_press), the new edge trade_network → literacy opens a back-door path printing_press ← trade_network → literacy, destroying the front-door isolation condition for the mediator literacy.

---

## Implications for ABM-proposed structural edits

The Pearl-rigorous argument for requiring Rung-2/3 review before committing ABM-proposed edges:

**The identifiability problem is non-local.** Whether a new edge A → B breaks an existing identifiability proof for a query P(Y | do(X)) depends on the global path structure of the entire DAG — specifically whether A → B opens any new back-door path into X, anywhere in the graph. An ABM agent emitting `add_coupling(A, B)` based on local narrative plausibility cannot know the global path structure unless it has full read access to the current DAG and runs a path-finding check.

**Proof invalidation is silent.** DoWhy and similar libraries do not automatically re-check identifiability after `add_edge()`. The CausalModel is mutated, and downstream calls to `identify_effect()` will re-run identification on the new graph — but any cached causal estimates or previously derived adjustment sets are now stale. There is no runtime warning system for this in current DoWhy (v0.10.1 documentation reviewed; the refutation module tests graph-data consistency, not cross-modification proof stability).

**The Rung-2 barrier is real.** P(Y | do(X)) lives at Rung 2 of Pearl's Causal Hierarchy. The calculation requires both the graph structure *and* the observational distribution. When the graph changes, the identification formula changes — even if the structural equations F themselves are unchanged. An ABM operating at Rung 1 (observational plausibility) cannot validate that its proposed edge preserves Rung-2 identifiability of the simulator's downstream causal queries.

**Rollback atomicity is necessary but not sufficient.** The existing project design already implements atomic rollback (if cycle check fails, SCM unchanged). This handles the acyclicity constraint but not the identifiability constraint. A cycle-free edge addition can still break identifiability, as shown by cases (1)–(5) above.

---

## Online/dynamic SCM modification — published approaches

**Online Causal Structure Learning (Kalainathan et al. 2019, arXiv:1904.13247)**: Proposes revising correlation structures without reprocessing the entire dataset. Detects structural change via statistical tests on incoming data. Key insight: the system re-runs causal discovery from scratch when evidence of structural change accumulates — it does *not* attempt to preserve existing identifiability proofs across incremental edge additions. The approach is for learning, not simulation-time modification.

**Dynamic SCMs (DSCMs, Cinquini et al. 2024; Wang et al. 2025)**: Extend SCMs to time-varying coefficient structures. The contemporaneous causal graph at each time step is re-identified independently. This is relevant for Prime Radiant's multi-era structure but does not solve the within-era runtime modification problem.

**Constrained Identifiability (Chen & Darwiche 2024, arXiv:2412.02869)**: Shows that constraints on the SCM class can *enable* identifiability where the unconstrained model fails. The converse also holds: if a new edge is added that violates a constraint previously used to establish identifiability, the proof collapses.

**Uncertain Causal Graphs / Adjustment Set Stability (arXiv:2511.01662, 2025)**: Proposes Proposition 3.1 — an adjustment set remains valid after altering a single node's topological position if "the reach set, colliders, forbidden nodes, and descendants of colliders" remain unchanged. This provides a formal condition for when a graph edit is *adjustment-set-safe*. However, the framework assumes a known skeleton and uncertain directions — not arbitrary new edges.

**No published "safe online DAG editor"**: As of mid-2025, no dedicated framework for safely adding edges to a production SCM at simulation time with automatic identifiability re-verification has been found. The closest operational patterns in the literature are: (a) re-run the full ID algorithm after each edit, or (b) restrict edits to a pre-approved "safe zone" (downstream of all intervention targets).

---

## Conclusions

- **Edge addition is not identifiability-neutral.** Adding a directed edge A → B to an SCM can invalidate existing back-door, front-door, and do-calculus-derived identifiability proofs if the new edge opens a previously d-separated path that enters any intervention target X from the left (creates a new back-door path) or violates a front-door mediator isolation condition.

- **The failure mode is global, not local.** Identifiability of P(Y | do(X)) depends on the entire path structure between X and Y. An ABM that proposes A → B based on local narrative plausibility cannot self-certify identifiability safety without full DAG traversal.

- **A safe zone exists and should be enforced.** Edges whose source and target are both strict descendants of all current intervention targets are identifiability-preserving for upstream queries. This should be the default policy for Mesa-emitted `add_coupling` operations.

- **Rung-2 review must run the ID algorithm.** The correct check is not "does this edge create a cycle?" (already implemented) but "does the ID algorithm still succeed for all registered causal queries after this edge is added?" DoWhy's `identify_effect()` re-runs identification but must be called explicitly after each edit.

- **Option B (Mesa emits structural edits freely) is risky without an identifiability gate.** Option A (Mesa proposes, supervisor validates before DAG commit) maps directly onto the correct architectural pattern: the supervisor runs the ID algorithm check in the validation step, implementing exactly the Rung-2 review barrier that Pearl's framework requires.

---

## Sources

- Pearl, J. (2009). *Causality: Models, Reasoning, and Inference* (2nd ed.). Cambridge University Press. Ch. 3 (Causal Diagrams and the Identification of Causal Effects). [Back-door criterion §3.3.1, Front-door §3.3.2]
- Shpitser, I. & Pearl, J. (2008). Complete Identification Methods for the Causal Hierarchy. *Journal of Machine Learning Research*, 9, 1941–1979. [https://www.jmlr.org/papers/volume9/shpitser08a/shpitser08a.pdf](https://www.jmlr.org/papers/volume9/shpitser08a/shpitser08a.pdf) — hedge structure and ID algorithm completeness.
- Chen, Y. & Darwiche, A. (2024). Constrained Identifiability of Causal Effects. arXiv:2412.02869. [https://arxiv.org/abs/2412.02869](https://arxiv.org/abs/2412.02869)
- Patrik96 blog (2021). Pearls of Causality #11: Front- and Back-Door Adjustment. [https://rpatrik96.github.io/posts/2021/12/2021-12-13-poc11-front-back-door-adjustment.html](https://rpatrik96.github.io/posts/2021/12/2021-12-13-poc11-front-back-door-adjustment.html) — conditions for back-door criterion invalidation under edge addition.
- Deng, A. (n.d.). Chapter 5: Causal Graphical Model. *Causal Inference and Its Applications in Online Industry*. [https://alexdeng.github.io/causal/cgm.html](https://alexdeng.github.io/causal/cgm.html) — Theorems 5.5, 5.6, 5.7 on adjustment and front-door conditions.
- Anon. (2025). Selecting valid adjustment sets with uncertain causal graphs. arXiv:2511.01662. [https://arxiv.org/abs/2511.01662](https://arxiv.org/abs/2511.01662) — Proposition 3.1 on adjustment-set-safe graph modifications.
- Wang et al. (2025). Learning General Causal Structures with Hidden Dynamic Patterns. arXiv:2501.12500. — Dynamic/time-varying SCM framework.
- DoWhy documentation (v0.10.1). Specifying a causal graph; Refuting a causal graph. [https://www.pywhy.org/dowhy/v0.10.1/](https://www.pywhy.org/dowhy/v0.10.1/) — No automatic identifiability re-check on graph mutation.
- Donsker Class (n.d.). Causal Graphs. *Causal Econometrics*. [https://donskerclass.github.io/CausalEconometrics/DAGs.html](https://donskerclass.github.io/CausalEconometrics/DAGs.html) — "fewer edges = more conditional independencies" principle.
- Fiveable (n.d.). d-separation and backdoor criterion. [https://fiveable.me/causal-inference/unit-9/d-separation-backdoor-criterion/](https://fiveable.me/causal-inference/unit-9/d-separation-backdoor-criterion/)
