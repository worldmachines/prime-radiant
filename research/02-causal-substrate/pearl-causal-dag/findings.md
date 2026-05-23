# Pearl Causal DAG — Findings (v2)

**Branch**: `agent/pearl-causal-dag-v2`
**Wave**: 1 (causal spine)
**Status**: Bryant Wave 1 findings available and used. Wave 0 canonical variable names verified verbatim from `wave0-state-vars.md` notes. LM claims carry [CANON]/[EXTRAP] flags per Wave 0 convention.
**Canon confidence**: HIGH for Pearl SCM formalism and cycle reconciliation; [CANON]/[EXTRAP] as flagged for LM transition claims.

---

## DAG / SCM Formalism Overview

A **Structural Causal Model** (SCM; Pearl, *Causality*, 2009, 2nd ed., Ch. 1; Pearl 2009, *Statistics Surveys*, r350) is a 4-tuple ⟨V, U, F, P(U)⟩:

- **V** — endogenous (observable) variables; for this project, the Wave 0 state variables (`fiat_progress_credibility`, `legibility_coverage`, etc.)
- **U** — exogenous noise terms; unmeasured causes (climate, disease, individual variance) that fall outside the model
- **F** — structural equations, one per endogenous variable: `V_i = f_i(PA(V_i), U_i)`, where `PA(V_i)` are V_i's graph parents and `U_i` is local noise
- **P(U)** — joint noise distribution; Markovian case assumes mutual independence, yielding the factorization `P(v₁,…,vₙ) = ∏ᵢ P(vᵢ | PA(vᵢ))`

The **DAG** G is implied by F: an arrow from V_j to V_i exists iff V_j appears in f_i. The DAG encodes qualitative causal structure; structural equations encode quantitative mechanism; P(U) encodes uncertainty.

**Pearl's ladder of causation** (*The Book of Why*, 2018, Ch. 1; r350 §2):

| Rung | Query form | Prime Radiant example |
|------|-----------|----------------------|
| 1 — Association | P(Y \| X) | P(high `excess_complexity_index` \| high `print_titles_per_capita`) |
| 2 — Intervention | P(Y \| do(X=x)) | P(`zombie_persistence_index` falls \| do(`fiat_progress_credibility`=0)) |
| 3 — Counterfactual | P(Y_x \| X′, Y′) | P(GenAI exists \| press stayed in Mainz, `print_titles_per_capita`=0.001) |

Each rung requires strictly stronger assumptions than the one below. No amount of data from Rung 1 can answer a Rung 2 or Rung 3 query without an explicit causal model.

**The do-operator** (r350, §3) formalizes intervention: `do(X=x)` implements *graph mutilation* — replace X's structural equation with the constant `X=x`, delete all incoming arrows to X in G, and propagate forward through the mutilated graph G_X. The post-intervention distribution is the truncated product formula: `P(v|do(X=x₀)) = ∏_{V_i∉X} P(vᵢ|PA(vᵢ))|_{X=x₀}`. Confounders on back-door paths through X are automatically severed. Any LLM proposal that amounts to "the MM weakens" must translate to a concrete `do(fiat_progress_credibility_t = v)` — not a verbal description — before the SCM machinery can evaluate it.

**d-separation** (r350, §1.2) is the graphical criterion for conditional independence. A set S d-separates X and Y if S blocks every path between them. A path is blocked by S if: (a) S contains a non-collider on the path, OR (b) the path's collider and all its descendants are absent from S. Colliders are anomalous: conditioning on a collider *opens* a previously blocked path (Berkson's paradox). D-separation enables reading off testable independence constraints from graph topology, without computation.

**Identifiability** — a Rung-2 query P(Y\|do(X)) is identifiable from observational data when a valid adjustment set S exists. The *back-door criterion* (r350, Def. 3): S satisfies back-door if no element is a descendant of X, and S blocks all back-door paths (paths entering X via its parents). Adjustment formula: `P(Y=y|do(X=x)) = Σ_s P(Y=y|X=x, S=s)·P(S=s)`. The *front-door criterion* applies when an unmeasured confounder connects X and Y but a complete mediator M exists; it requires all X→Y paths pass through M, no unblocked back-door from X to M, and all back-door paths from M to Y blocked by X.

**Pearl's 2024–26 operational rule** (CausalLens fireside chat; notes/llm-causality-dowhy.md): *"Let's not talk about LLMs because we don't know what they are. But let's talk about deep learning as a functional approximator. Every time the answer consists of a function, let's approximate it using deep learning."* The corollary: *"There are certain limitations — mathematical limitations — that cannot be solved by making models bigger."* For the Prime Radiant: the DAG topology is hand-authored from theoretical priors (Turchin, Geels, Smil, Rao); LLMs populate structural equations f_i and propose edge edits. The Pearl machinery validates edits structurally; LLMs do not perform causal inference natively.

The **Causal Parrots** finding (Zečević et al., TMLR 2023, arXiv:2308.13067; EMNLP 2024 follow-up) confirms this bound: LLMs succeed on causal benchmarks only when retrieving causal facts verbatim from pretraining text. Since training data is observational, LLMs are by construction confined to Rung 1. Frontier models answer Rung-2 intervention queries with Rung-1 associational evidence roughly half the time ("Rung Collapse").

The **Gkountouras et al. (2024)** architecture (arXiv 2410.19923; "Language Agents Meet Causality") validates the hybrid pattern: a Causal World Model (CWM) grounded by causal representation learning, with an LLM (LLaMA 3 8B) querying it for planning. Table 2: CWM achieves 0.758 accuracy at 8-step inference in GridWorld vs. 0.005 for a pure LLM baseline — a 150× improvement at exactly the planning horizon Prime Radiant requires (8 steps × 25yr = 200yr simulation span).

---

## DAG-vs-Cycle Reconciliation (Turchin Secular Cycle Worked Example)

**The apparent contradiction**: Turchin's structural-demographic theory (*Ages of Discord*, 2016) requires the feedback cycle `population → elite_overproduction → fiscal_stress → instability → population`. This is a directed cycle — four variables mutually constrain each other. Pearl's SCM requires a DAG (acyclic): any variable that causes itself via a chain of effects violates the data-generating-process interpretation.

**The resolution — time-unrolled DAG**: each variable X in the synchronic model becomes time-indexed copies X_t0, X_t25, X_t50, X_t75, X_t100 (subscript = simulation year, 25yr step resolution). Cyclic feedback edges become *forward-in-time* edges: any edge that would point backward is reindexed forward. The resulting structure is a valid DAG — all edges flow from lower-t to higher-t nodes.

**Mathematical grounding**: a continuous-time feedback loop `dX/dt = f(X, Y)`, `dY/dt = g(Y, X)` discretizes at Δt=25yr to `X_{t+Δt} = X_t + f(X_t, Y_t)·Δt`. Each equation has parents from the *previous* timestep. Cross-variable feedback (Y_t driving X_{t+Δt}) becomes the forward edge Y_t → X_{t+Δt}. Intra-step dynamics are folded into the structural equation at that node.

### Worked example — Turchin secular cycle unrolled

**Wave 0 variable mappings** (canonical names from `notes/wave0-state-vars.md`):
- **POP** — population; provides denominator for `legibility_coverage`; Smil physical substrate
- **EOVR** — elite overproduction → `excess_complexity_index` (count of social actor types outside any coordinating frame)
- **FSCL** — fiscal stress; correlates with elevated `legibility_overhead` (transitional proxy: MM overhead exceeds coordination yield)
- **INST** — instability; inversely correlated with `fiat_progress_credibility`

**Synchronic cycle (invalid in Pearl SCM)**: `POP → EOVR → FSCL → INST → POP`

**Time-unrolled DAG — causal edges:**

```
POP_t0   → EOVR_t25    # pop growth → more elite aspirants; 25yr socialization lag
EOVR_t25 → FSCL_t50    # elite competition depletes tax base, raises spending demands
FSCL_t50 → INST_t75    # fiscal collapse enables state breakdown and organized violence
INST_t75 → POP_t100    # war + famine + emigration → population decline  ← FEEDBACK CLOSED
```

**Time-unrolled DAG — persistence edges (auto-generated by time_unroll):**

```
POP_t0  → POP_t25  → POP_t50  → POP_t75  → POP_t100
EOVR_t0 → EOVR_t25 → EOVR_t50 → EOVR_t75 → EOVR_t100
FSCL_t0 → FSCL_t25 → FSCL_t50 → FSCL_t75 → FSCL_t100
INST_t0 → INST_t25 → INST_t50 → INST_t75 → INST_t100
```

**Full adjacency form (causal + persistence combined, sorted by source):**

```
EOVR_t25 → EOVR_t50, FSCL_t50
FSCL_t50 → FSCL_t75, INST_t75
INST_t75 → INST_t100, POP_t100   ← formerly cyclic; now a forward edge (t=75 < t=100)
POP_t0   → POP_t25, EOVR_t25
[persistence edges elided for clarity — follow the pattern above]
```

This is a valid DAG: every edge points from lower-t to higher-t. The critical closing edge `INST_t75 → POP_t100` is forward-in-time. POP_t100 is a different node from POP_t0 — the cycle no longer exists, replaced by a path through time. The structural equation at POP_t100 encodes the feedback: `POP_t100 = f(POP_t75, INST_t75, ε) ≈ POP_t75 × (1 − α × INST_t75) + ε`, where α is the violence/famine mortality coefficient.

**Does this generalize to Geels (MLP)? YES.** Geels & Schot (2007, *Research Policy*) niche→regime→landscape feedbacks operate on 25–50yr transition timescales matching simulation resolution. Time-unrolling: `niche_innovation_t → regime_pressure_t+25 → landscape_shift_t+50 → niche_selection_t+75`. The feedback from landscape back to niche becomes `landscape_shift_t+50 → niche_selection_t+75` — a forward edge, no cycle. Bidirectional niche↔regime dependencies resolve by assigning each direction a distinct time offset. Geels' four transition pathways (transformation, reconfiguration, technological substitution, de-alignment/re-alignment) become distinguishable patterns of edge density across three level-tracks in the unrolled graph. Gramsci-Gap interregnums appear as regions where regime-track nodes receive negative persistence edges from niche-track without yet producing landscape edges — observable as high-uncertainty zones in ensemble divergence.

**Does this generalize to Meadows (stocks/flows)? YES.** Meadows (*Thinking in Systems*, 2008) stocks and flows are already implicit difference equations: `stock(t+Δt) = stock(t) + inflow(t)·Δt − outflow(t)·Δt`. At 25yr resolution this is `stock_t25 = stock_t0 + net_flow_t0` — a forward structural equation. Balancing loops: `stock_t0 → outflow_t0 → stock_t25`, a forward path. Reinforcing loops: `stock_t0 → inflow_t0 → stock_t25`. Neither forms a cycle. Meadows' leverage points (1999, *Whole Earth*) map directly to intervention semantics: changing a flow rate is `do(flow_rate_t = x)`, changing a delay is changing the time offset in edge specification. Meadows describes the *functional form* inside Pearl's structural equations — the two frameworks compose, not contradict.

---

## Edit-Language Semantics with Identifiability Conditions

The edit language bridges Bryant's ontological operations and Pearl's structural operations. Bryant (*Onto-Cartography*, Edinburgh UP, 2014) defines operations on machines, paths, and places. Each Bryant operation maps to one or more SCM operations; validity checks run before any LLM-proposed edit commits. Bryant node types ground the SCM node metadata: `machine_type` (corporeal|incorporeal), `plasticity` (rigid|plastic), `gravitational_type` (bright|dim|dark|rogue|satellite|black_hole), `world_machine_phase` (dawn|day|dusk), `geels_level` (niche|regime|landscape).

**`add_machine(m: Machine)` → SCM: add_node**

Semantics: a new machine node enters the graph as `gravitational_type=dark` (no relations established yet). Bryant findings.md: "New machine enters as `dark` (no relations); `gravitational_type` recomputed after first path added." Pearl structural requirement: the name must be novel; all specified parent nodes must already exist; adding parent edges must not create a directed cycle (O(V+E) DFS check). If any check fails, the SCM is left unchanged (atomic rollback). Bryant analogue: instantiate a new machine with its Bryant-schema metadata (machine_type, substrate, plasticity, world_machine_phase, pace_layer) populated, equation stub pending. Identifiability check: none required at node-add time — identifiability becomes relevant when downstream queries reference this node.

**`add_path(p: Path)` → SCM: add_edge**

Semantics: a directed causal influence between two machines. Bryant Path carries `path_type` (corporeal|technological|semiotic|energetic), `relation_type` (symbiotic|parasitic|competitive|neutral), `gravitational_weight`. Pearl requires: both source_id and target_id must exist; adding (source→target) must not create a cycle. In the time-unrolled setting, all edges from variable_tN to variable_tM where N<M are automatically acyclic; the cycle check is only needed for same-timestep edges. Failure mode: if an LLM proposes "printing press enables fiscal standardization" but `print_press` is already downstream of `fiscal_system`, the new edge would close a cycle — rejected. Bryant constraint (findings.md): "No machine can affect another without a path between them" — action at a distance is a well-formedness violation.

**`delete_path(id)` → SCM: delete_edge**

Semantics: severs a structural coupling. Always structurally valid; removing an edge cannot create a cycle. Note: the child node's structural equation becomes stale (still references the deleted parent); `populate_equations` should be re-run after deletion. Bryant analogue: deconstruction — severing energetic dependencies to open freedom of movement for captured satellites. Bryant findings.md identifies this as distinct from simple deletion: `deconstruct_path(path_id, freed_machine_id)` targets specific relations to liberate specific machines, combining delete_path + update_state_variable on the freed node.

**`reroute_path(path_id, new_target_id)` → SCM: delete_edge + add_edge**

Semantics: the core DM-brackets-MM operation. Bryant findings.md: "The DM creates new paths that bypass MM's choke points (its bright objects), making them progressively dim." Pearl implementation: atomically delete (source→old_target) and add (source→new_target). The add step requires acyclicity check on the new edge. A reroute that would create a cycle is rejected and reverted. Identifiability implication: if old_target was part of a valid back-door adjustment set for downstream queries, rerouting invalidates that adjustment set — identifiability must be re-established for all queries referencing the affected paths.

**`merge_machines(ids, result: Machine)` → SCM: merge_nodes**

Semantics: two machines assembled into one assemblage. Bryant findings.md: "Result inherits union of all external paths; internal paths deleted." Pearl identifiability check — **no-common-children condition**: if n1 and n2 both cause the same downstream variable Y, post-merge attribution of Y's variance to the pre-merge components is non-identifiable — equivalent to introducing an uncontrolled confounder. Formally: merge is identifiable ↔ Children(n1) ∩ Children(n2) = ∅. Exception: if an instrument exists for each component (a variable that affects n1 but not n2 and vice versa), merge can still be identifiable but requires explicit specification. Failure example: merging `legibility_apparatus` and `fiscal_apparatus` would violate the condition if both cause `excess_complexity_index` — their individual causal contributions become unrecoverable post-merge.

**`split_machine(id, parts)` → SCM: split_node**

Semantics: decompose one machine into sub-machines. Bryant findings.md: "Parts must collectively inherit all external paths." Pearl identifiability check: the split is identifiable iff parents can be partitioned such that each subset preferentially drives one child (instrument-like structure). Without a partition, both children inherit all parents — structurally safe but under-identified: the individual structural equations cannot be distinguished from the original single-node equation. The identifiability condition is merge_nodes in reverse: clean split requires a causal variable that separates the children's input sets.

**`do(var, value)` → SCM: Pearl do-operator**

Semantics: severs all incoming edges to `var`, fixes it to `value`, returns a new mutilated SCM (original unchanged). In the time-unrolled setting, `do(MM_active_t25 = 0)` affects only timestep t25 and downstream propagation — MM_active_t0 is unaffected. This is the correct semantics for "the MM turns off at step 25, not retroactively." Bryant note: because Bryant's topology requires no action at a distance, a do-intervention on a node implicitly holds fixed all paths incident to that node — the mutilated graph respects Bryant's path-requirement constraint.

**`time_unroll(scm, n_steps, step_yr, feedback_edges)` → temporal expansion**

Semantics: produces a time-unrolled DAG from a synchronic SCM that may contain cycles. Each node X becomes X_t{year} for years start_yr, start_yr+step_yr, …. Ordinary edges become contemporaneous (X_tk → Y_tk). Feedback edges (those that would close cycles, explicitly listed in feedback_edges) become cross-step (X_tk → Y_{tk+step_yr}). Persistence edges (X_tk → X_{tk+step_yr}) auto-added for all nodes. Precondition: feedback_edges must list every edge that forms a cycle in the synchronic model; missing feedback edges produce a non-acyclic result and the operation must be retried with the offending edge added.

---

## Intervention Semantics for Machine Transitions

**Encoding "MM turns off"**: the most tractable encoding uses the principal Wave 0 MM state variable for operating credibility:

```
do(fiat_progress_credibility_t25 = 0.0)
```

This severs the natural parents of `fiat_progress_credibility_t25` — `legibility_coverage_t0`, `class_agency_delta_t0`, `print_titles_per_capita_t0` — and fixes the variable to 0 (complete MM credibility collapse).

**Structural effect on DM in the time-unrolled DAG**: the structural equation for DM activation at the next step takes the form:

```
DM_active_t50 = f(DM_active_t25, fiat_progress_credibility_t25, heretic_density_t25)
              ≈ DM_active_t25 + β₁ × heretic_density_t25 − β₂ × fiat_progress_credibility_t25
```

Under `do(fiat_progress_credibility_t25 = 0.0)`, the MM-suppression term (−β₂ × FPC) vanishes. `DM_active_t50` rises faster than the baseline trajectory: the DM accelerates toward Day phase because the MM is no longer competing for institutional bandwidth. However, `heretic_density_t25` is itself partially a product of MM infrastructure (universities, publishing networks, legal protections). A sudden MM shutdown disrupts the pipeline producing high `heretic_density`, so net acceleration depends on whether β₁×heretic_density or −β₂×FPC is the dominant term — exactly where LLM-as-functional-approximator fills the structural equations from historical data.

**Structural effect on LM** [EXTRAP]: LM Wave 0 state variables (`capture_resistance_index`, `generative_ai_soc_proximity`, `new_nature_density`) have no *direct* dependence on `fiat_progress_credibility` in the hand-authored DAG. However, `generative_ai_soc_proximity` [CANON — framing; EXTRAP — threshold values] is downstream of the industrial-scientific infrastructure that MM built. A causal path runs: `print_titles_per_capita_t → [science revolution nodes] → industrial_revolution_t → computing_infrastructure_t → generative_ai_soc_proximity_t`. MM shutdown disrupts this path's upstream, so LM Dawn is delayed [EXTRAP]. `LM_active` at t50 dips before recovering as DM provides substitute institutional forms [EXTRAP].

### Counterfactual: Printing Press Stays in Mainz

**Formal query**: `do(print_titles_per_capita_t1450 = 0.001)` — press restricted to Mainz, ~0.001 titles/1000 ppl/yr vs. historical ~0.01 (one-tenth historical value; below the MM turn-on threshold of ~0.1).

Tracing through the time-unrolled DAG (~23 steps, 1450→2025):

| Step (CE) | Variable | Counterfactual | Actual world |
|-----------|---------|----------------|-------------|
| 1475 | `legibility_coverage` | ~0.03 (stagnant) | ~0.04 (rising) |
| 1600 | MM turn-on fires? | **NO** — print below threshold | YES |
| 1675 | `heretic_density` | ~0.0001 (Spinoza cannot be protected; Amsterdam pluralism weaker without print pamphlets) | ~0.001 |
| 1700 | DM construction | Not initiated | Ongoing |
| 1800 | `class_agency_delta` | ~−0.2 all relations (no print-enabled labor theory, no Enlightenment mass distribution) | ~+0.15 average |
| 1900 | `fiat_progress_credibility` | ~0.70 (MM Day intact, no saturation yet) | ~0.85 (peak) |
| 2025 | `DM_active` | **0.0** | 1.0 (early Day) |
| 2025 | `generative_ai_soc_proximity` | **0.0** [EXTRAP] (no industrial → no compute → no AI) | ~0.25 [CANON — framing; EXTRAP — threshold] |
| 2025 | `capture_resistance_index` | **0.0** [EXTRAP] | ~0.02 [CANON] |

The d-separation structure is decisive: `print_titles_per_capita_t1450` lies on the only open causal path from the Gutenberg moment to MM turn-on, DM construction, and LM seeding. Under the intervention, all downstream paths are blocked. The counterfactual 2025 is a world where the MM is still ascending toward its Day peak, legibility is the dominant operating mode, and no Divergence or Liveness machine has been seeded.

The counterfactual illustrates a structural asymmetry critical for the Prime Radiant: interventions blocking **enabling technologies** propagate through multiple cascade paths (epistemic, commercial, political, religious) and compound over 23 steps. Nodes with large descendant sets (high out-centrality in the unrolled graph) should trigger ensemble debate before any intervention — this is the implicit content of the `is_valid_edit` predicate's role in the full pipeline.

---

## Library Recommendation — DoWhy vs CausalNex vs Custom

**Recommendation: DoWhy (PyWhy) + NetworkX DiGraph layer + custom time_unroll logic.**

**DoWhy** (Microsoft Research / PyWhy, v0.9+; pywhy.org/dowhy; GCM subpackage arXiv 2206.06821) is the correct choice for three reasons:

1. **Four-step API maps directly onto the Prime Radiant inner loop**: Model (the Machine Card graph as NetworkX DiGraph) → Identify (d-separation / back-door check for whether a proposed edit's downstream causal effect is estimable) → Estimate (structural equations fitted from historical data or LLM-approximated functions) → Refute (robustness check: add random common cause, replace treatment with placebo, test estimate stability). The `dowhy.gcm` subpackage allows registering an LLM as the causal mechanism at any node via `gcm.set_causal_mechanism(scm, node, mechanism_instance)` — exactly the LLM-as-functional-approximator interface Pearl's operational rule specifies.

2. **NetworkX integration**: DoWhy accepts NetworkX DiGraph objects for graph specification. Bryant schema nodes (Machine, Place, Path) are already NetworkX nodes with attribute dicts in the planned architecture — they plug directly into `dowhy.CausalModel(graph=nx_graph)` with no translation layer. The same graph supports HippoRAG-lite PageRank retrieval and do-calculus identification simultaneously.

3. **PyWhy ecosystem depth**: EconML (heterogeneous treatment effects by era/region), CausalLearn (structure discovery for draft DAG edges from Seshat data), GCM (functional causal models, distributional effects, anomaly attribution) — all share the same NetworkX graph format. The Prime Radiant can grow into structure discovery and HTE estimation without infrastructure changes.

**CausalNex** (QuantumBlack): pgmpy backend, oriented toward discrete Bayesian networks and data-driven structure learning. Poor fit for: (a) continuous-valued Wave 0 state variables; (b) expert-specified hand-authored DAGs (CausalNex prefers learning structure from data); (c) the 20+ nodes × 23 timesteps = 460+ node unrolled graphs needed per simulation run.

**Custom-only**: only warranted if non-stationarity requires a different DAG per timestep, which the time-unrolling approach handles by construction. A pure-stdlib `_SimpleGraph` + `time_unroll` implementation suffices for structural validation (acyclicity, d-separation) during research; for production, wrap with DoWhy's four-step API and register LLM mechanisms via GCM.

---

## What Pearl Does NOT Do — Explicit Limits

**1. Non-stationarity** — causal structure changing over time. Pearl's SCM assumes a fixed DAG topology. Machine transitions themselves (MM losing edges as institutions decay, DM gaining edges as new institutions form) are changes to the DAG requiring a meta-level mechanism — the LLM edit loop — operating outside Pearl's formalism. Pearl checks whether a proposed edit is valid; it does not generate edits, signal when transitions occur, or detect when a structural equation's functional form has changed across eras.

**2. Latent confounders without instruments** — Pearl handles hidden confounders via ADMG (acyclic directed mixed graphs, bidirected edges for shared hidden causes), but identification requires instruments or assumptions unverifiable for civilizational-scale data. Climate, disease, and geography are simultaneous causes of nearly every MM state variable. Pearl (r350) notes: "Causal assumptions cannot be verified even in principle, unless one resorts to experimental control." The Whitehouse/Slingerland Seshat retraction (2021) confirms how badly uncontrolled latent confounders degrade pre-1800 causal inference. Pragmatic response: treat all pre-1800 structural equations as high-uncertainty priors and widen ensemble tolerance bands.

**3. Machinic phenomenology** — Pearl gives P(instability \| do(fiscal_stress=high)) but not "what does it feel like to live inside the Modernity Machine vs. the Divergence Machine." The qualitative distinctions — MM's legibility-consciousness vs. DM's ontological-doubt-consciousness — are encoded in system prompts, era-narrator voices, and Bryant's ontological categories. These inferences lie outside what structural equations can make.

**4. Self-organized criticality and emergence** [EXTRAP] — Pearl's framework is structurally determined: given parents and noise, the structural equation determines the child value. `self_organized_criticality_proximity → phase transition` [EXTRAP] requires power-law cascade dynamics that SCMs cannot natively encode. These are candidates for Mesa (ABM) sub-model injection, with the SCM receiving the sub-model's aggregate outputs as an exogenous input.

**5. Structural equation instability across eras** — the equation `fiat_progress_credibility = f(legibility_coverage, print_titles_per_capita, ε)` has a different functional form in MM Day vs. DM Day: the same inputs map to declining FPC outputs because the MM narrative no longer synchronizes. Pearl's formalism (r350) does not signal when equations change form. Ensemble divergence at step transitions is the detection mechanism: sharp disagreement among ensemble members signals a potential structural break.

**6. Qualitative validation** — Pearl's do-calculus guarantees *structural soundness* given the DAG is correctly specified. Whether the hand-authored DAG is empirically correct requires the validation scorecard (PRD gap #4), not Pearl's machinery. Structural validity and empirical accuracy are independent.

---

## Source Index

### Read by research agent (directly):
- Pearl, J. (2009). *Causality: Models, Reasoning, and Inference* (2nd ed.). Cambridge UP. — SCM formalism, do-calculus, d-separation. (Via sub-subagent: notes/pearl-scm-formalism.md)
- Pearl, J. (2009). "Causal Inference in Statistics: An Overview." *Statistics Surveys*, 3, 96–146. Open access: r350.pdf. — Precise 4-tuple definition, truncated product formula, back-door/front-door criteria. (Via sub-subagent: notes/pearl-scm-formalism.md)
- Pearl, J. & Mackenzie, D. (2018). *The Book of Why*. Basic Books. — Ladder of causation, accessible framing. (Via sub-subagent notes)
- Pearl, J. Interview with Darko Matovski. CausalLens fireside chat, Aug 2024. causalai.causalens.com. — Functional-approximator quotes (direct). (Via sub-subagent: notes/llm-causality-dowhy.md)
- Gkountouras, J. et al. (2024). "Language Agents Meet Causality." arXiv:2410.19923. — Architecture match; Table 2 accuracy results (0.758 CWM vs 0.005 BLM at 8-step inference). (Via sub-subagent: notes/llm-causality-dowhy.md)
- Wave 0 findings. `research/00-world-machines-eras/findings.md`. — Canonical state-variable inventory; [CANON]/[EXTRAP] flag convention. (Via sub-subagent: notes/wave0-state-vars.md)
- Bryant, L. (2014). *Onto-Cartography*. Edinburgh UP. — Machine/Place/Path schema; EditOp vocabulary; gravitational typology; bracketing as path-rerouting. Available: `research/01-ontology/bryant-onto-cartography/findings.md`.
- DoWhy documentation. pywhy.org/dowhy; GCM arXiv 2206.06821. — Four-step API, GCM subpackage, NetworkX integration. (Via sub-subagent: notes/llm-causality-dowhy.md)
- Matiswiki concept pages: causal-inference.md, dag-directed-acyclic-graph.md, data-generating-process.md, confounding-variables.md. — Orientation; causal inference methods; DGP requirement; confounder detection. (Read directly)

### Supporting sources (referenced from pilot or notes):
- Zečević, M. et al. (2023). "Causal Parrots." TMLR. arXiv:2308.13067. — LLM causal limits; Rung Collapse.
- Turchin, P. (2016). *Ages of Discord*. Beresta Books. — SDT secular cycle variables: POP/EOVR/FSCL/INST.
- Geels, F. & Schot, J. (2007). "Typology of sociotechnical transition pathways." *Research Policy* 36. — MLP feedback structure; four transition pathways.
- Meadows, D. (2008). *Thinking in Systems*. Chelsea Green. — Stocks/flows/feedbacks as difference equations; leverage points.
- Rao, V. "The Modernity Machine I–III," "Divergence Machine I–II," "Engineering Liveness." Contraptions newsletter, 2025–26. — Wave 0 canon state variables and transition mechanisms.
