# Notes — Gordon Brander, Cross-Impact Analysis (gordonbrander.com/notes/cross-impact-analysis/)

Source: https://gordonbrander.com/notes/cross-impact-analysis/

## Definition

Cross-Impact Analysis (CIA): "a foresight methodology to map interrelationships between a set of scenarios/trends/factors to assess their potential combined impact."

Developed by Theodore Gordon and Olaf Helmer (RAND Corp, 1966). Same origin as Ritchey's GMA — different question.

## Core Methodology

**Grid method**: construct a table with factors [A, B, C, D...] on BOTH X and Y axes → N×N pairwise interaction matrix.

Each cell captures: "if A occurs, how does that change the probability of B?" Color-coded by interaction strength → "heatmap of interaction strength."

Captures: "expert judgments on conditional probabilities, helping to identify how the occurrence of one factor might influence the probability of another."

## Role in Scenario Planning

CIA is "used in the analysis and deciding phase of scenario planning" (Stage 3: Structural Analysis + Stage 4: Scenario Identification in Brander's 7-stage pipeline).

Function in scenario planning:
1. **Identify pivotal uncertainties**: high-impact + high-uncertainty cells in the CIA matrix reveal which forces are most "decision-relevant"
2. **Surface feedback loops**: circular CIA chains (A→B→C→A) reveal positive/negative feedback dynamics
3. **Generate scenario quadrants**: the two highest-ranked pivotal forces become the X and Y axes of the 2×2 quadrant matrix

## CIA vs. GMA/CCA (Ritchey)

| Dimension | CIA (Gordon/Helmer/Brander) | GMA/CCA (Ritchey) |
|---|---|---|
| Core question | If A occurs, how does P(B) change? | Can A and B coexist? |
| Output | Probability modulation matrix | Feasibility space (valid configs) |
| Scale | Directional strength (continuous) | Symbolic (—, K, X) |
| Role in pipeline | Stage 3–4: identify pivotal forces | Pre-commit: filter impossible states |

These are complementary, not competing. CIA runs BEFORE scenario generation (to select axes). CCA runs AFTER scenario generation (to filter impossible scenario states).

## Operational handles for Prime Radiant

- At each 25-year step: build N×N CIA matrix over the top-K forces identified in STEEPED scan
- Rank forces by max(row_sum + col_sum) in CIA matrix = impact × uncertainty composite
- Top-2 forces → X and Y axes of quadrant scenario generator
- CIA matrix also reveals feedback loop chains → Bryant graph paths to add/strengthen
- **Implementation order**: CIA (pivot selection) → quadrant generation → CCA (feasibility filter)
