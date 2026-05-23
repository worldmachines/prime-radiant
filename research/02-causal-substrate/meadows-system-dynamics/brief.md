# Research brief — Donella Meadows, system dynamics

**Read first**: `../../00-world-machines-eras/brief.md` and `../pearl-causal-dag/brief.md` (Meadows and Pearl compose at the sub-tick level — see brief 02/pearl on time-unrolling).

## Why this matters for the Prime Radiant

The PRD's top-5 gap #3 is that Pearl-DAG and Meadows-feedback contradict each other. Meadows' *system dynamics* is the **direct intellectual ancestor** of the Prime Radiant — *Limits to Growth* (1972) literally ran a 200-year stepping simulation of stocks, flows, and feedback loops. World3 is the model the Prime Radiant is most directly extending.

Meadows is also where we get **leverage points** — the typology of *where* in a system to intervene for maximum effect. This is foundational for any UI that lets a user explore interventions on the world-machine graph.

## What to extract

### Core formalism

- **Stocks**: accumulations (population, capital, infrastructure, atmospheric carbon).
- **Flows**: rates of change to stocks (births, deaths, investment, depreciation, emission, sequestration).
- **Feedback loops**: closed chains of cause-effect. *Reinforcing* (positive: amplifies change) vs *balancing* (negative: counteracts change, seeks equilibrium).
- **Delays**: time gaps between cause and effect; major source of system instability.
- **Non-linearity**: stock-flow systems are almost always non-linear; small parameter changes can flip system regimes.

### *Limits to Growth* / World3 (1972, updated 1992, 2004)

- Five interacting sectors: population, food production, industrial production, pollution, non-renewable resources.
- 200-year simulation window, scenarios with different parameter assumptions.
- Behavioral patterns: overshoot, oscillation, collapse — all emerge from feedback structure, not from external shocks.
- Updated runs (Turner 2008, Herrington 2021) suggest the standard run is approximately tracking.

### Leverage points (Meadows' 12-rung ladder, ascending power)

12. Constants, parameters, numbers (low power)
11. Sizes of buffers and other stabilizing stocks
10. Structure of material stocks and flows
9. Length of delays
8. Strength of negative feedback loops
7. Gain around driving positive feedback loops
6. Structure of information flows
5. Rules of the system (incentives, punishments, constraints)
4. Power to add, change, or self-organize system structure
3. Goals of the system
2. Mindset/paradigm out of which the system arises
1. Power to transcend paradigms (highest power)

This is **directly UI-relevant**: a Prime Radiant intervention layer should be organized by leverage-point class.

### Meadows ↔ World Machines

- Each world machine **is** Meadows' rung 2 (paradigm). The MM paradigm is legibility; the DM paradigm is variety; the LM paradigm is liveness.
- Transitions between machines correspond to Meadows' rung 1 — *transcending paradigms*.
- Inside a Day machine, all rung 3–12 leverage is operative; intervention into rung 1–2 is what the Dawn machine pioneers and the Dusk machine resists.

## Questions for the research agent

1. **Stock-flow ↔ Pearl-DAG reconciliation**: confirm the time-unrolled DAG design (see `../pearl-causal-dag/brief.md`). For one Turchin secular cycle and one Meadows-style reinforcing loop, show both encodings side by side.
2. **World3-to-WM mapping**: World3's five sectors (population, food, industry, pollution, resources) — how do they map onto the Bryant/DeLanda schema? Are they five flows? Five sub-graphs? A single graph with five edge-labels?
3. **Leverage-points UI**: propose how the simulator surfaces interventions by leverage-point class. E.g., a "rung 5" intervention (change a rule) looks different from a "rung 11" intervention (resize a buffer).
4. **Era ↔ paradigm mapping**: rigorously test the claim above (each WM is rung 2). Find at least one MM/DM/LM phenomenon that resists this framing and propose how to handle it.
5. **Behavioral archetypes**: Meadows catalogued canonical system behaviours (overshoot, oscillation, S-curve, exponential, escalation). Which archetype best fits the MM lifecycle? The DM? Use this to inform the simulator's expected trajectories.

## Operational handles

- `Stock` and `Flow` as first-class nodes in the schema (alongside Bryant's `Machine` / `Place` / `Path`)
- A `leverage_point_class: 1..12` attribute on every proposable intervention
- An `archetype_signature: {overshoot, oscillation, S-curve, ...}` tag on machines, derived from their trajectory
- A `simulation_step.py` candidate that does (a) Pearl propagation between ticks, (b) sub-tick Meadows ODE integration

## Primary sources

- Donella Meadows, *Thinking in Systems: A Primer* (Chelsea Green, 2008). The accessible introduction.
- Donella Meadows, "Leverage Points: Places to Intervene in a System" (1999, Sustainability Institute). The canonical paper.
- Meadows et al., *The Limits to Growth* (1972) and *Limits to Growth: 30-Year Update* (2004).
- Graham Turner, "A Comparison of *The Limits to Growth* with Thirty Years of Reality" (CSIRO, 2008).
- Gaya Herrington, "Update to *Limits to Growth*: Comparing the World3 model with empirical data" (*Journal of Industrial Ecology*, 2021).
- John Sterman, *Business Dynamics: Systems Thinking and Modeling for a Complex World* (McGraw-Hill, 2000) — operational reference.
- Stella, Vensim, simantics — system dynamics modelling platforms (consider as references; the simulator likely won't embed one but should be able to import/export).

## Output

```
findings.md
  ## Stocks/flows/feedback formalism
  ## Time-unrolled DAG reconciliation (worked example)
  ## World3-to-WM mapping proposal
  ## Leverage-points UI design notes
  ## Era ↔ paradigm test (one resisting phenomenon)
  ## Behavioral archetype assignments per machine
  ## Source index
```

Keep under ~3500 words. The deliverable that matters most: the Pearl ↔ Meadows reconciliation worked example, since this closes the PRD's top-5 gap #3.
