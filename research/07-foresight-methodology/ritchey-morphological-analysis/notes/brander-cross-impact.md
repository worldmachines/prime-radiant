# Notes — Brander, "Cross-Impact Analysis" (gordonbrander.com)
Source: https://gordonbrander.com/notes/cross-impact-analysis/
Date: 2026-05-23

---

## Definition

Cross-impact analysis (CIA) is a foresight methodology for mapping interrelationships between a set of scenarios, trends, or factors to assess their potential combined impact. It asks: if factor A occurs, how does that change the probability of factor B occurring?

**Origin**: Developed by Theodore Gordon and Olaf Helmer (RAND Corporation, mid-1960s). Gordon coined the term for a scenario game developed for the Kaiser Aluminum "Futuristics" project (1966).

---

## Core procedure

1. Define a set of N factors/events (scenarios, trends, policies).
2. Construct an N×N matrix. Diagonal = null (a factor can't impact itself).
3. For each off-diagonal cell (i→j): estimate how much the occurrence of factor i would change the probability of factor j.
4. Scoring: typically a scale from strongly negative (−) to strongly positive (+), often −3 to +3 or similar.
5. Identify feedback loops: if i↑ → j↑ → i↑, that's a reinforcing loop.
6. Identify leverage points: rows with high total outgoing influence.

**Color-coded heatmap variant** (Brander's implementation): each cell colored by direction and strength of influence. Visual clustering reveals emergent patterns.

---

## Relationship to morphological analysis (GMA)

CIA and GMA are complementary but distinct:

| Dimension | GMA / CCA | Cross-Impact Analysis |
|---|---|---|
| What it answers | "Are these state values co-possible?" | "Does factor A raise or lower the probability of factor B?" |
| Output | Reduced set of consistent state configurations | Matrix of probabilistic influences |
| Consistency judgment | Logical/empirical (binary or ternary) | Directional probability shift (continuous) |
| Computational cost | O(pairs) for judgment; O(field) for enumeration | O(N²) pairs; simulation for full propagation |
| Use case | Pre-commit filter (valid vs. invalid states) | Probability updating; leverage analysis |

**Key difference**: GMA removes logically impossible combinations; CIA quantifies how likely combinations are given prior probabilities. They operate at different epistemic levels: GMA is a *feasibility filter*, CIA is a *probability modulator*.

---

## CIA in the Prime Radiant context

CIA would add: given that `world_machine_phase=MM-Dusk` has already fired, by how much does that raise the probability of `secular_cycle_phase=disintegrative`? This is Rung 1 (association / probability) in Pearl's ladder — not causal intervention.

**Adoption recommendation** (pre-synthesis, to be finalized in findings.md):
- CIA is valuable for the ensemble's *uncertainty quantification* layer — it can guide which state transitions are more or less likely, supplementing the hard-reject logic of CCA.
- However, the Prime Radiant's primary need at this stage is CCA (feasibility filtering), not probability updating. CIA adds complexity without adding the core safety property (preventing impossible states).
- **Provisional recommendation**: implement CCA (GMA) first; add CIA as an optional enrichment for the ensemble debate phase if resources allow. Do not block on CIA.

---

## Related concepts (from Brander's "Related" section)

- OODA loops (observe-orient-decide-act) — similar pairwise influence logic
- Scenario planning (the parent methodology)
- Pace layers — slow layers constrain fast layers; consistent with CCA logic
- Systems thinking / feedback loops

---

## Source quality

Brander's page is a concise note (~300 words visible), not a full methodology paper. It covers definition, origins, basic grid method, and related context. For full CIA mechanics (probability revision algorithms, cross-impact matrices), the primary source is Gordon's original 1969 paper "Cross-Impact Matrices: An Illustration of Their Use for Policy Analysis" — not fetched in this research run.
