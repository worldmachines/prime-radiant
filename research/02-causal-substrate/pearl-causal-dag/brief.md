# Research brief — Judea Pearl, causal DAGs and do-calculus

**Read first**: `../../00-world-machines-eras/brief.md` and `../../01-ontology/bryant-onto-cartography/brief.md` (the Pearl DAG sits *over* Bryant's machine/place/path schema).

## Why this matters for the Prime Radiant

The Pearl formalism is the **causal spine** of the simulator. Bryant gives us *what* the nodes are; Pearl tells us *how* causation propagates through them. Without Pearl, every LLM edit is a plausible-sounding story; with Pearl, edits are constrained by structural causal model (SCM) semantics that can be checked for acyclicity, d-separation, and identifiability.

Pearl's own 2024–26 position (CausalLens podcast, Molak conversations) is the operational rule: **LLMs are functional approximators inside the SCM, not the SCM itself**. The Causal Parrots critique (Zecevic 2023, reinforced through 2025) stands. This brief must reflect that boundary.

## What to extract

### Core formalism

- **DAG**: directed acyclic graph of variables. Edges encode direct causal influence; no cycles.
- **Structural Causal Model (SCM)**: a DAG plus a set of structural equations, one per non-root node, that compute the node's value from its parents and an exogenous noise term.
- **do-operator**: `do(X = x)` is intervention — setting X to x by external action, severing X from its natural parents.
- **Three rungs of the ladder of causation**:
  1. Association — `P(Y|X)`
  2. Intervention — `P(Y | do(X))`
  3. Counterfactual — `P(Y_x | X', Y')`
- **d-separation**: graphical criterion for conditional independence; the basis for testing whether a proposed DAG is consistent with observed data.
- **Identifiability** (do-calculus): rules for when an interventional query can be reduced to observational quantities.
- **Front-door and back-door criteria**: structural criteria for valid adjustment sets.

### Pearl's 2024–26 position on LLMs

- LLMs cannot perform rung-2 or rung-3 inference natively. They are pattern-matchers over text that *describes* causal structure but do not *do* causal inference.
- Productive role: LLMs as *functional approximators* — given a hand-authored DAG, an LLM can populate structural equations from natural language priors, or summarise interventional results in prose.
- Implication for the Prime Radiant: humans (or human + LLM ensemble) author DAG topology. LLMs propose *edits* (add/remove edges, split nodes) which the Pearl machinery validates structurally.

## Questions for the research agent

1. **DAG-vs-cycle reconciliation**: the PRD top-5 gap #3. Turchin/Geels require cyclic feedback; Pearl is acyclic. Resolve. The likely answer is **time-unrolled DAG**: at each 25-year tick, nodes have separate copies for $t$ and $t+1$; cyclic feedback is represented as edges from $t$ to $t+1$. Test by encoding one Turchin secular cycle in this format.
2. **Edit-language semantics**: what edits are well-formed under Pearl's machinery?
   - `add_edge(X, Y)`: only if no cycle introduced
   - `delete_edge(X, Y)`: always valid
   - `add_node(N, parents, equation)`: valid if equation is well-typed
   - `merge_nodes(N1, N2)`: requires equation merging — under what conditions is the merge identifiable?
   - `split_node(N → N1, N2)`: requires equation splitting — what is the identifiability check?
3. **Intervention semantics for world-machine transitions**: model "the MM turns off" as `do(MM_active = 0)`. What is the structural effect on the DM and LM? Worked example.
4. **DoWhy / PyWhy stack**: choose a Python library to host the formalism. DoWhy is the most mature; CausalNex, EconML are alternatives. Recommend one and justify.
5. **What Pearl does NOT do for us**: enumerate. Pearl does not give us non-stationarity (causal structure changing over time); does not handle latent confounders cleanly without instrumental variables; does not give us the qualitative *machinic phenomenology* that the era distinctions hinge on.

## Operational handles

- A `dag.py` candidate that takes the Bryant schema and exposes `add_node / delete_edge / do(...)` methods over it
- A consistency-check `is_valid_edit(edit, graph) → bool` predicate
- A `time_unroll(graph, n_steps) → unrolled_graph` operation for handling cycles
- A `populate_equations(graph, llm) → SCM` function that uses LLM as functional approximator

## Primary sources

- Judea Pearl & Dana Mackenzie, *The Book of Why* (Basic Books, 2018). The accessible introduction.
- Judea Pearl, *Causality* (Cambridge UP, 2009, 2nd ed.). The technical reference.
- Judea Pearl, "Causal Inference in Statistics: An Overview" (*Statistics Surveys*, 2009).
- Zecevic et al., "Causal Parrots: Large Language Models May Talk Causality But Are Not Causal" (TMLR 2023). Re-validated in EMNLP 2024, ACL 2025.
- Pearl interviews 2024–26: CausalLens podcast, Aleksander Molak, *CausalBandits* Ep. 21.
- DoWhy library (https://github.com/py-why/dowhy) and PyWhy ecosystem.
- Gkountouras et al. "Language Agents Meet Causality — Bridging LLMs and Causal World Models" (OpenReview y9A2TpaGsE) — closest published architectural match; uses Pearl + LLM in exactly the pattern we need.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/causal-inference.md`, `dag-directed-acyclic-graph.md`, `data-generating-process.md`, `confounding-variables.md`.

## Output

```
findings.md
  ## DAG/SCM formalism overview
  ## DAG-vs-cycle reconciliation (Turchin example unrolled)
  ## Edit-language semantics with identifiability checks
  ## Intervention semantics for machine transitions
  ## Library choice (DoWhy vs CausalNex vs custom)
  ## What Pearl does NOT do — explicit limits
  ## Source index

dag.py  (or dag_design.md — candidate API)
```

Keep under ~3500 words. The deliverable that matters most: the `dag.py` candidate API and the time-unrolling worked example.
