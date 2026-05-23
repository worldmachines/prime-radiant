# Research brief — Tom Ritchey, General Morphological Analysis (GMA)

**Read first**: `../../00-world-machines-eras/brief.md`, `../../02-causal-substrate/pearl-causal-dag/brief.md`.

## Why this matters for the Prime Radiant

The PRD makes an explicit observation: **our DAG is already a morphological matrix** (nodes as dimensions, states as values). Ritchey's *cross-consistency assessment* methodology gives validation rules for which graph-state combinations are internally consistent before LLM edits commit. This tightens validation without requiring full Pearl apparatus.

GMA is the **cheap pre-commit consistency check** that should run before every edit accepted by the ensemble.

## What to extract

### Core methodology

Originated by Fritz Zwicky (astrophysics, 1947), formalized by Ritchey (1990s–) for policy/scenario analysis.

1. **Identify parameters/dimensions** of the problem (~5–10).
2. **For each parameter, enumerate possible states/conditions** (~2–10 per parameter).
3. **Build the morphological field**: the Cartesian product of all states. (Combinatorially large.)
4. **Cross-consistency assessment (CCA)**: for each pair of states across dimensions, judge their internal consistency: *consistent / incompatible / unsupported*. Removes incompatible combinations from the field.
5. **Output**: the *reduced solution space* — configurations that survive CCA. Usually 1–5% of the raw product.

### Computational implementation

- CCA is done as a binary judgment matrix; software supports it (e.g., MA/Carma).
- The reduced solution space can be explored interactively; users can fix some parameters and see which others remain compatible.

### Ritchey ↔ World Machines

- Each world machine's `(state_variables)` tuple is a morphological field of size ∏ |state_i|.
- The CCA between any two dimensions checks consistency: e.g., is "feudal land tenure" + "print culture saturation" + "industrial production share = 80%" internally consistent? Answer: no — the combination is incompatible.
- This is exactly the check that prevents the LLM from drifting into impossible graph states.

## Questions for the research agent

1. **Dimension selection**: which 5–10 parameters should the simulator's morphological field track? Probably a subset of: world-machine-phase, energy-regime, ECI level, world-system-position, Geels-level, Turchin-cycle-phase, Perez-paradigm-phase, identity-composition.
2. **CCA matrix construction**: for the chosen dimensions, produce a partial CCA matrix. (E.g., world-machine-phase=MM-Day implies energy-regime=fossil-dominant; world-machine-phase=LM-Dawn allows energy-regime=fossil-dominant *or* renewable-shift but not pre-industrial.)
3. **CCA as pre-commit check**: implement `is_consistent(proposed_state) → bool` that runs CCA over the proposed graph state before committing an edit. Specify the failure mode: hard reject? Penalty in ensemble vote?
4. **Cross-impact analysis** (Gordon/Helmer) — adjacent method, *how do dimensions influence each other's likelihoods*, used in Brander's Deep Future. Recommend whether to adopt alongside GMA.
5. **Field size budget**: with 5 dimensions × 5 states each, the field is 3125. With 10 × 10 it's 10^10. Identify the maximum field size before computational cost matters; trade off discrimination vs tractability.

## Operational handles

- `morphological_field`: a CCA-reduced enumeration of allowed state configurations
- `is_consistent(state) → bool` predicate
- A pre-commit check on every LLM edit

## Primary sources

- Tom Ritchey, "General Morphological Analysis: A general method for non-quantified modelling" (Swedish Morphological Society, 1998, revised). https://www.swemorph.com/
- Tom Ritchey, *Wicked Problems – Social Messes: Decision Support Modelling with Morphological Analysis* (Springer, 2011).
- Fritz Zwicky, *Discovery, Invention, Research – Through the Morphological Approach* (Macmillan, 1969). The originator.
- Gordon Brander on cross-impact analysis: https://gordonbrander.com/notes/cross-impact-analysis/.
- For the Pearl-DAG adjacency: any DAG can be reinterpreted as a morphological field with edge constraints; clarify the formal equivalence.

## Output

```
findings.md
  ## GMA formalism
  ## Dimension selection for the simulator
  ## Partial CCA matrix (≥5 dimensions × 5 states)
  ## is_consistent predicate (pseudocode)
  ## Cross-impact analysis recommendation
  ## Field-size budget
  ## Source index
```

Keep under ~2000 words.
