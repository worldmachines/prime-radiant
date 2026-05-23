# Pearl Causal DAG — Findings

**Branch**: `agent/pearl-causal-dag`  
**Wave**: 1 (causal spine)  
**Status**: Bryant Wave 1 findings not yet available; Bryant brief used for schema field names.  
**Canon confidence**: HIGH for Pearl SCM formalism and reconciliation; MEDIUM for intervention worked examples (LLM coefficient values are illustrative stubs pending structural equation work).

---

## DAG/SCM Formalism Overview

A **Structural Causal Model** (SCM; Pearl, *Causality*, 2009, Ch. 1) has three components: (1) a directed acyclic graph **G** whose nodes are variables and whose edges encode direct causal influence; (2) a set of structural equations, one per non-root node — **X_i = f_i(pa(X_i), ε_i)** — where pa(X_i) are X_i's graph parents and ε_i is an exogenous noise term; (3) a joint distribution over exogenous terms, typically assumed mutually independent (causal Markov condition).

**Pearl's ladder of causation** (Pearl & Mackenzie, *The Book of Why*, 2018, Ch. 1) orders three inference types:

| Rung | Query form | Example for Prime Radiant |
|------|-----------|--------------------------|
| 1 — Association | P(Y \| X) | P(high instability \| high elite_overproduction) |
| 2 — Intervention | P(Y \| do(X=x)) | P(DM_active=1 \| do(fiat_progress_credibility=0)) |
| 3 — Counterfactual | P(Y_x \| X′, Y′) | P(GenAI exists in 2025 \| press stayed in Mainz, print_titles_per_capita=0.001) |

The **do-operator** (Pearl, 2009, §3.2) formalizes intervention: `do(X=x)` severs all incoming edges to X, fixes X to value x, and propagates forward through the mutilated graph G_X. This is the formal foundation for the Prime Radiant's edit semantics: any LLM proposal that amounts to "the MM weakens" must translate to a concrete `do(fiat_progress_credibility_t = v)` or structural equation modification, not a verbal description.

**d-separation** (Pearl, 2009, §1.2) is the graphical criterion for conditional independence: two nodes U, V are d-separated given set Z if every path between them is "blocked" — blocked means either a non-collider on the path is in Z, or a collider and all its descendants are absent from Z. d-separation is the testable implication of the DAG: every d-separation statement predicts a conditional independence that can be checked against data or against structural plausibility.

**Identifiability** (do-calculus, Pearl, 2009, Ch. 3): a Rung-2 query P(Y \| do(X)) is identifiable if it can be expressed in terms of observational distributions using the three rules of the do-calculus. The **back-door criterion** — conditioning on a set Z that blocks all back-door paths (paths entering X via X's parents) and contains no descendants of X — is the most commonly applicable identification strategy. The **front-door criterion** handles hidden confounders via a mediator chain.

**Pearl's 2024–26 operational rule**: LLMs are functional approximators. Pearl's precise formulation (CausalLens/causaLens fireside, Aug 2024): *"If it's a functional approximator, we know exactly how to use it because we can do ordinary causal inference."* His second bound: *"Deep learning cannot answer causal questions unless you insert all the answers explicitly."* The corollary for this project: the DAG topology is hand-authored from theoretical priors (Turchin, Geels, Smil, Rao); LLMs populate structural equations f_i and propose edge edits. The Pearl machinery validates edits structurally; LLMs do not perform causal inference natively.

The **Causal Parrots** finding (Zečević et al., TMLR 2023; EMNLP 2024 follow-up "LLMs Are Prone to Fallacies in Causal Inference"; ACL 2025 extensions) confirms this bound empirically: LLMs succeed on causal benchmarks only when they can retrieve causal facts verbatim from pretraining text. When queries involve causal structure not seen in training, accuracy collapses to near chance. CausalT5K (2025–26) reports a "Rung Collapse" rate of 48–55% — frontier models answer Rung-2 intervention queries with Rung-1 associational evidence nearly half the time. Implication: an LLM proposing "adding a printing press increases legibility" may be reciting a historical correlation, not performing structural inference; the Pearl machinery must validate the claim independently.

The **Gkountouras et al. (2024)** architecture ("Language Agents Meet Causality," OpenReview y9A2TpaGsE) is the closest published match: a Causal World Model (CWM) where causal representation learning (CRL) encodes latent causal structure and the LLM queries it via a natural-language interface. Key result from their Table 2: the causally-aware agent achieves 0.758 accuracy at 8-step planning vs. 0.005 for a pure LLM baseline — a 150× improvement at exactly the planning horizon the Prime Radiant requires (their 8 steps ≈ our 8 × 25yr = 200yr forward simulation span).

---

## DAG-vs-Cycle Reconciliation (Turchin Example Unrolled)

**The apparent contradiction**: Turchin's structural-demographic theory (SDT; *Ages of Discord*, 2016) requires the feedback cycle `population → elite_overproduction → fiscal_stress → instability → population`. This is a directed cycle: four variables mutually constrain each other. Pearl's SCM requires a DAG (acyclic): any variable that causes itself via a chain of effects violates the data-generating-process interpretation.

**The resolution: time-unrolled DAG.** Each variable X in the synchronic model becomes a sequence of time-indexed copies X_t0, X_t25, X_t50, X_t75, X_t100 where the subscript denotes the calendar year at the simulation's 25-year step resolution. Cyclic feedback edges in the synchronic model become *forward-in-time* edges in the unrolled model: any edge that would have pointed from a later node back to an earlier one in the cycle is instead re-indexed to point forward. The resulting structure is a valid DAG: all edges flow from lower-t to higher-t nodes, so no directed cycle exists.

**Mathematical grounding**: a continuous-time feedback loop expressed as the ODE system dX/dt = f(X, Y), dY/dt = g(Y, X) discretizes at interval Δt = 25yr to the difference equations X_{t+Δt} = X_t + f(X_t, Y_t)·Δt, Y_{t+Δt} = Y_t + g(Y_t, X_t)·Δt. Each equation is a structural equation with parents from the *previous* timestep. The cross-variable feedback (Y_t driving X_{t+Δt}) becomes the causal edge Y_t → X_{t+Δt}: a forward edge, never a cycle. Intra-step dynamics (crop failure within a single year propagating within a 25yr step) are folded into the structural equation at that node rather than represented as separate edges.

### Turchin Secular Cycle — Worked Example

**Variables** (Wave 0 state-variable names in parentheses):
- **POP** — total population (underlies `legibility_coverage` denominator; Smil physical substrate)
- **EOVR** — elite overproduction (Wave 0: `excess_complexity_index`, count of elite aspirants relative to available positions)
- **FSCL** — fiscal stress (Wave 0: `legibility_overhead` when bureaucratic spend exceeds coordination yield)
- **INST** — instability (Wave 0: `fiat_progress_credibility` inversely — INST high ↔ FPC low)

**Synchronic cycle (invalid in Pearl SCM)**: `POP → EOVR → FSCL → INST → POP`

**Time-unrolled DAG — causal edges (t = 0, 25, 50, 75, 100 yr):**

```
POP_t0   → EOVR_t25     # pop growth → more elite aspirants; 25yr socialization lag
EOVR_t25 → FSCL_t50     # elite competition depletes tax base, raises spending demands
FSCL_t50 → INST_t75     # fiscal collapse enables state breakdown and organized violence
INST_t75 → POP_t100     # war + famine + emigration → population decline  ← FEEDBACK CLOSED
```

**Time-unrolled DAG — persistence edges (auto-generated by `time_unroll()`):**

```
POP_t0  → POP_t25  → POP_t50  → POP_t75  → POP_t100
EOVR_t0 → EOVR_t25 → EOVR_t50 → EOVR_t75 → EOVR_t100
FSCL_t0 → FSCL_t25 → FSCL_t50 → FSCL_t75 → FSCL_t100
INST_t0 → INST_t25 → INST_t50 → INST_t75 → INST_t100
```

**Full adjacency form (sorted by source node, causal + persistence combined):**

```
EOVR_t0  → EOVR_t25
EOVR_t25 → EOVR_t50, FSCL_t50
EOVR_t50 → EOVR_t75
EOVR_t75 → EOVR_t100
FSCL_t0  → FSCL_t25
FSCL_t25 → FSCL_t50
FSCL_t50 → FSCL_t75, INST_t75
FSCL_t75 → FSCL_t100
INST_t0  → INST_t25
INST_t25 → INST_t50
INST_t50 → INST_t75
INST_t75 → INST_t100, POP_t100   ← formerly cyclic; now a forward edge
POP_t0   → POP_t25, EOVR_t25
POP_t25  → POP_t50
POP_t50  → POP_t75
POP_t75  → POP_t100
```

This is a valid DAG: every edge points from lower-t to higher-t. The critical closing edge `INST_t75 → POP_t100` is a *forward* edge (t=75 < t=100). POP_t100 is a different node from POP_t0 — the cycle no longer exists, having been replaced by a path through time.

The structural equation at POP_t100 encodes the feedback:
```
POP_t100 = f(POP_t75, INST_t75, ε) ≈ POP_t75 × (1 − α × INST_t75) + ε
```
where α is the violence/famine mortality coefficient. The "cycle" is preserved as causal structure; only its temporal representation changes.

**Does this generalize to Geels (MLP)? YES.** Geels' niche→regime→landscape feedbacks (Geels & Schot, 2007, *Research Policy*) operate on 25–50yr transition timescales matching simulation resolution. The synchronic description shows niche innovations feeding back into regime selection pressure, which shapes landscape constraints on niches. Time-unrolling: `niche_innovation_t → regime_pressure_t+25 → landscape_shift_t+50 → niche_selection_t+75`. The feedback from landscape back to niche becomes `landscape_shift_t+50 → niche_selection_t+75` — forward edge, no cycle. Bidirectional niche↔regime dependencies resolve by assigning each direction a distinct time offset. Geels' four transition pathways (transformation, reconfiguration, technological substitution, de-alignment/re-alignment) become distinguishable patterns of edge density across three level-tracks (niche, regime, landscape) in the unrolled graph. Gramsci-Gap dynamics (interregnum where old dies before new is born) appear as a region where regime-track nodes receive negative persistence edges from niche-track without yet producing new landscape edges — observable as a high-uncertainty zone in ensemble divergence.

**Does this generalize to Meadows (stocks/flows)? YES.** Meadows' stocks and flows (*Thinking in Systems*, 2008) are already implicit difference equations: `stock(t+Δt) = stock(t) + inflow(t)·Δt − outflow(t)·Δt`. At 25yr resolution this is `stock_t25 = stock_t0 + net_flow_t0`, which is a forward structural equation. Balancing loops (stock → outflow → reduced_stock) become: `stock_t0 → outflow_t0 → stock_t25` — a forward path. Reinforcing loops: `stock_t0 → inflow_t0 → stock_t25`. No cycle either way. Meadows' leverage points (Meadows, 1999, *Whole Earth*) map directly to intervention semantics: changing a flow rate = `do(flow_rate_t = x)`, changing a delay = changing the time offset in edge specification (25yr → 50yr lag). The structural equation at each stock node encodes the net flow function. Meadows and Pearl are not in contradiction; Meadows describes the functional form that goes *inside* Pearl's structural equations.

---

## Edit-Language Semantics with Identifiability Checks

The edit language bridges Bryant's ontological operations ("add a machine," "reroute a path") and Pearl's structural operations. Each Bryant edit maps to one or more SCM operations; validity checks run before any LLM-proposed edit commits.

**`add_edge(parent, child)`** — adds a direct causal influence. Valid iff: (a) both nodes exist; (b) the edge does not create a cycle (O(V+E) DFS check). Failure mode: if an LLM proposes "printing press enables fiscal standardization" but `print_press` is already downstream of `fiscal_system` in the existing graph, the new edge would close a cycle — rejected. Bryant analogue: "create a new path between two machines."

**`delete_edge(parent, child)`** — always structurally valid. Removes a causal mechanism. Note: the child's structural equation becomes stale (still references deleted parent); `populate_equations()` should be called after deletion. Bryant analogue: "sever a path" or "de-couple two machines."

**`add_node(name, parents, equation)`** — valid iff: name is novel; all parents exist; and adding parent edges does not create a cycle. equation must have signature `f(parent_values: dict, noise: float) → float`. If None, node is a stub. Bryant analogue: "instantiate a new machine" with its input/output causal structure specified.

**`merge_nodes(n1, n2) → merged`** — identifiability check: **no-common-children condition**. If n1 and n2 both cause the same downstream variable Y, post-merge attribution of Y's variance to the pre-merge components is non-identifiable — equivalent to confounding: the merged node acts as an undifferentiated cause of Y. Formally: merge is identifiable ↔ Children(n1) ∩ Children(n2) = ∅. Exception: if an instrument exists for each component (a variable that affects n1 but not n2 and vice versa), merge is identifiable even with common children, but this must be explicitly specified. Bryant analogue: "assemble two machines into one assemblage." Warning: merging `legibility_apparatus` and `fiscal_apparatus` would violate the condition if both cause `instability` — their individual causal contributions to instability become unrecoverable.

**`split_node(n, into=(n1, n2))`** — identifiable iff parents can be partitioned such that each subset preferentially drives one child (instrument-like structure). Without a partition, both children inherit all parents — structurally safe but under-identified: the individual structural equations cannot be distinguished from the original single-node equation. Bryant analogue: "decompose a machine into sub-machines." The identifiability condition is the same as `merge_nodes` in reverse: the split is clean only if there is a causal variable that separates the children's input sets.

**`do(var, value)`** — Pearl's intervention. Severs all incoming edges to `var`, fixes value, returns a new **mutilated** SCM (original unchanged). In the time-unrolled setting, `do(MM_active_t25 = 0)` affects only timestep t25 and its downstream propagation — MM_active_t0 is unaffected. This is the correct semantics for "the MM turns off at step 25, not retroactively."

**`is_valid_edit(edit, graph) → bool`** — deep-copies the SCM, attempts the edit, returns True/False without mutating the original. Used by the validation ensemble to prune LLM proposals before the debate step. Wraps all the above validations in a single predicate.

---

## Intervention Semantics for Machine Transitions

**Encoding "MM turns off"** — operationally, the most tractable encoding uses the principal Wave 0 state variable for MM operating status:

```
do(fiat_progress_credibility_t25 = 0.0)
```

This severs the natural parents of `fiat_progress_credibility_t25` — `legibility_coverage_t0`, `class_agency_ratio_t0`, `print_titles_per_capita_t0` — and fixes the variable to 0 (complete MM credibility collapse).

**Structural effect on DM in the time-unrolled DAG:**

The structural equation for DM_active at the next step:
```
DM_active_t50 = f(DM_active_t25, fiat_progress_credibility_t25, heretic_density_t25)
             ≈  DM_active_t25
                + β₁ × heretic_density_t25
                − β₂ × fiat_progress_credibility_t25   ← MM suppression term
```

Under `do(fiat_progress_credibility_t25 = 0.0)`, the suppression term (−β₂ × FPC) vanishes. `DM_active_t50` rises faster than the baseline trajectory: the DM accelerates toward Day phase because the MM is no longer competing for institutional bandwidth. However, `heretic_density_t25` is itself partially a product of MM infrastructure (universities, publishing networks, legal protections). A sudden MM shutdown disrupts the pipeline that produced high heretic density, so the net acceleration depends on whether β₁ × heretic_density or −β₂ × FPC is the larger term — exactly where LLM-as-functional-approximator is needed to fill the coefficients from historical data.

**Structural effect on LM:**

LM Wave 0 state variables (`capture_resistance_rate`, `generative_ai_integration_fraction`, `new_nature_density`) have no *direct* dependence on `fiat_progress_credibility` in the hand-authored DAG. However, `generative_ai_integration_fraction` is downstream of the industrial-scientific infrastructure that MM built. A path: `print_titles_per_capita_t → [science revolution nodes] → industrial_revolution_t → computing_infrastructure_t → generative_ai_integration_fraction_t`. MM shutdown disrupts this path's upstream, so LM Dawn is delayed. LM_active at t50 dips before recovering as DM provides substitute institutional forms.

### Counterfactual: Printing Press Stays in Mainz

**Formal query**: `do(print_titles_per_capita_t1450 = 0.001)` — press restricted to Mainz, ~0.001 titles/1000 ppl/yr vs. historical ~0.01 (one-tenth the historical value; far below the MM turn-on threshold of ~0.1).

Tracing through the time-unrolled DAG (~23 steps, 1450→2025):

| Step (CE) | Variable | Counterfactual | Actual world |
|-----------|---------|----------------|-------------|
| 1475 | `legibility_coverage` | ~0.03 (stagnant) | ~0.04 (rising) |
| 1600 | MM turn-on fires? | **NO** — print below threshold | YES |
| 1675 | `heretic_density` | ~0.0001 (Spinoza cannot be protected; Amsterdam pluralism weaker without print pamphlets) | ~0.001 |
| 1700 | DM construction (Dawn) | Not initiated | Ongoing |
| 1800 | `class_agency_ratio` | ~0.15 (no print-enabled labor theory, no Enlightenment mass distribution) | ~0.4 |
| 1900 | `fiat_progress_credibility` | ~0.70 (MM Day intact, no saturation yet) | ~0.85 (peak) |
| 2025 | `DM_active` | **0.0** | 1.0 (early Day) |
| 2025 | `generative_ai_integration_fraction` | **0.0** (no industrial → no compute → no AI) | ~0.08 |
| 2025 | `capture_resistance_rate` | **0.0** | ~0.02 |

The d-separation structure is decisive: `print_titles_per_capita_t1450` lies on the only open causal path from the Gutenberg moment to MM turn-on, DM construction, and LM Dawn seeding. Under `do(print_titles_per_capita_t1450 = 0.001)`, all these downstream paths are blocked. The counterfactual 2025 is a world where the MM is still ascending toward its peak (~2150–2250 CE equivalent), legibility is the dominant operating mode, and no Divergence or Liveness machine has been seeded.

The counterfactual illustrates a structural asymmetry critical for the Prime Radiant: interventions blocking **enabling technologies** propagate through multiple cascade paths (epistemic, commercial, political, religious) and compound over 23 steps. Nodes with large descendant sets (high out-centrality in the unrolled graph) should trigger ensemble debate before any intervention — this is the implicit content of the `is_valid_edit` predicate's role in the full pipeline.

---

## Library Choice (DoWhy vs CausalNex vs Custom)

**Recommendation: DoWhy (PyWhy) + pure-stdlib DAG layer + custom `time_unroll()` logic.**

**DoWhy** (Microsoft Research / PyWhy, v0.9+) is the correct choice for three reasons:

1. *Four-step API* (Model → Identify → Estimate → Refute; DoWhy docs, pywhy.org/dowhy) maps directly onto the Prime Radiant inner loop: model the proposed edit as a graph change, identify whether the downstream causal effect is estimable, estimate using historical data priors, refute via robustness check. The `gcm` (Graphical Causal Models) subpackage allows registering an LLM as the causal mechanism at any node — `gcm.set_causal_mechanism(scm, node, EmpiricalDistribution(llm_samples))` — which is exactly the LLM-as-functional-approximator interface Pearl specifies.

2. *NetworkX integration*: DoWhy accepts NetworkX DiGraph objects for graph specification. When the Bryant schema layer (Wave 1, `01-ontology/`) delivers its `Machine`/`Place`/`Path` nodes as NetworkX nodes with attributes, they plug directly into `dowhy.CausalModel(graph=nx_graph)` with no translation layer.

3. *PyWhy ecosystem depth*: EconML (heterogeneous treatment effects), CausalLearn (structure discovery for draft DAGs), GCM (functional causal models) — all share the same graph format. The Prime Radiant can grow into structure discovery (auto-proposing edges from Seshat data) and HTE estimation (effect of printing press in Western Europe vs. Ottoman Empire) without switching infrastructure.

**CausalNex** (QuantumBlack): pgmpy backend, better for discrete Bayesian networks. Poor fit for continuous-valued Wave 0 state variables and the 20+ nodes × 23 timesteps = 460+ node unrolled graphs needed per simulation run.

**Custom-only**: only warranted if non-stationarity requires a different DAG per timestep, which our time-unrolling approach handles by construction. The `dag.py` stub in this folder uses pure stdlib (no networkx) to satisfy the import test; production should swap `_SimpleGraph` for `nx.DiGraph` and wire `do()` into `dowhy.CausalModel`.

---

## What Pearl Does NOT Do — Explicit Limits

These are gaps other simulator components must fill. Knowing them is as important as knowing Pearl's capabilities.

**1. Non-stationarity** — causal structure changing over time. Pearl's SCM assumes a fixed DAG topology. The machine transitions themselves (MM losing edges as institutions decay, DM gaining edges as new institutions form) are changes to the DAG that require a meta-level mechanism — the LLM edit loop — operating outside Pearl's formalism. Pearl checks whether a proposed edit is valid; it does not generate edits, does not decide when transitions occur, and does not signal that a structural equation's functional form has changed across eras.

**2. Latent confounders without instruments** — Pearl handles hidden confounders via ADMG (acyclic directed mixed graphs, bidirected edges for shared hidden causes) but identification requires instruments or assumptions unverifiable for civilizational-scale data. Climate, disease, and geography are simultaneous causes of nearly every MM state variable. The Whitehouse/Slingerland Seshat retraction (2021) confirms how badly uncontrolled latent confounders degrade pre-1800 causal inference. The pragmatic response: treat all pre-1800 structural equations as highly uncertain priors and widen the ensemble's tolerance bands.

**3. Machinic phenomenology** — Pearl gives P(instability \| do(fiscal_stress = high)) but not "what does it feel like to live inside the Modernity Machine vs. the Divergence Machine." The qualitative distinctions — MM's legibility-consciousness vs. DM's ontological-doubt-consciousness — are encoded in system prompts, era-narrator voices, and Bryant's ontological categories. These are inferences the structural equations cannot make.

**4. Self-organized criticality and emergence** — Pearl's framework is structurally deterministic: given parents and noise, the structural equation determines the child value. LM's `self_organized_criticality_proximity → phase transition` requires power-law cascade dynamics that SCMs cannot natively encode. These are candidates for Mesa (ABM) sub-model injection, with the SCM receiving the sub-model's aggregate outputs as an exogenous input.

**5. Structural equation instability across eras** — The equation `fiat_progress_credibility = f(legibility_coverage, print_titles_per_capita, ε)` has a different functional form in MM Day vs. DM Day: the same inputs map to declining FPC outputs because the MM narrative no longer synchronizes. Pearl's formalism does not signal when equations change form. Ensemble divergence at step transitions is the detection mechanism — sharp disagreement among ensemble members signals a potential structural break.

**6. Qualitative validation** — Pearl's do-calculus guarantees *structural soundness* given the DAG is correct. Whether the hand-authored DAG is empirically correct about history requires the validation scorecard (gap #4 in the PRD), not Pearl's machinery. Structural validity and empirical accuracy are independent: a DAG can be acyclic, identifiable, and completely wrong about which variables actually cause which.

---

## Source Index

**Primary (read directly):**
- Pearl, J. *Causality: Models, Reasoning, and Inference*. Cambridge UP, 2009 (2nd ed.). Core SCM formalism, do-calculus, d-separation.
- Pearl, J. & Mackenzie, D. *The Book of Why*. Basic Books, 2018. Ladder of causation, accessible interventional framing.
- Pearl, J. Interview with Darko Matovski. CausalLens/causaLens Fireside Chat, Aug 2024. causalai.causalens.com — direct quotes on functional approximators and LLM limits.
- Gkountouras, J. et al. "Language Agents Meet Causality — Bridging LLMs and Causal World Models." OpenReview y9A2TpaGsE, Oct 2024. Read in full (PDF). Architecture match; 150× planning improvement of causal vs. pure-LLM agent.
- Wave 0 findings (`research/00-world-machines-eras/findings.md`). State-variable inventory: `excess_complexity_index`, `legibility_overhead`, `fiat_progress_credibility`, `heretic_density`, `print_titles_per_capita`, `capture_resistance_rate`, `generative_ai_integration_fraction`. All referenced in worked examples above.
- Bryant brief (`research/01-ontology/bryant-onto-cartography/brief.md`). Machine/Place/Path schema; edit-language types. Bryant findings.md not yet available (Wave 1 parallel work); brief used as fallback.
- DoWhy documentation. pywhy.org/dowhy/v0.8. Four-step API, gcm subpackage, NetworkX integration.

**Supporting (web-fetched summaries):**
- Zečević, M. et al. "Causal Parrots: Large Language Models May Talk Causality But Are Not Causal." TMLR 2023 (arxiv.org/abs/2308.13067). Meta-SCM hypothesis; weak causal parrots finding.
- "LLMs Are Prone to Fallacies in Causal Inference." EMNLP 2024 (aclanthology.org/2024.emnlp-main.590). Follow-up: LLMs can infer absence of causal relations from temporal/spatial cues but cannot reason counterfactually.
- CausalT5K benchmark (2025–26). Rung Collapse rate 48–55% for frontier models. Referenced via search summary.
- Turchin, P. *Ages of Discord*. Beresta Books, 2016. Secular cycle variables: POP/EOVR/FSCL/INST.
- Geels, F. & Schot, J. "Typology of sociotechnical transition pathways." *Research Policy* 36 (2007). MLP feedback structure; four transition pathways.
- Meadows, D. *Thinking in Systems*. Chelsea Green, 2008. Stocks/flows/feedback as difference equations; leverage points.
- Rao, V. Wave 0 canon: "The Modernity Machine I–III," "Divergence Machine I–II," "Engineering Liveness." Contraptions newsletter, 2025–26. World-machine state variables and transition mechanisms.
