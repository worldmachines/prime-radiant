# Notes — Dator Four Archetypes findings

Source: `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/dator-four-archetypes/findings.md`

## Four archetypes → quadrant scenario mapping

| Dator archetype | Brander Arc card | Quadrant position | Wave 0 signal pattern |
|---|---|---|---|
| **Continuation** | Grow | Q1 (+x, +y) or dominant | `fpc > 0.50`, `nc > 0.40`, `byproduct ≤ moderate` |
| **Collapse** | Collapse | Q3 (−x, −y) or dominant | `nc < 0.20`, `byproduct = critical`, `fpc < 0.15` |
| **Disciplined Society** | Discipline | Q2 or Q4 (one axis +) | `zpi > 0.60`, `cad_trend = falling`, `nc recovering 0.30–0.55` |
| **Transformation** | Transform | Q4 or Q2 (opposite) | `pi > 2.5 bits`, `hd > 0.05`, `aopa > 0.40` |

## LLM prompt template (from Dator findings)

Already specified in Dator findings.md:
```
You are a civilizational scenario classifier for the Prime Radiant simulator.
Given a snapshot of Wave 0 state variables, return a probability distribution
over Dator's Four Archetypes.
[... full template in dator findings.md ...]
```

## Key insight for Brander integration

The Dator `classify_trajectory` function runs BEFORE the quadrant scenario generator:
1. First: `classify_trajectory()` → gets prior probability distribution ∈ ∆³
2. Then: CIA selects top-2 pivotal uncertainties → 2×2 quadrant axes
3. Then: Each quadrant is labeled with its dominant Dator archetype
4. Then: Ritchey `is_consistent()` filters impossible quadrant-state combinations

The quadrant scenario LLM prompt (to be specified in findings.md) must include the Dator archetype label per quadrant as a constraint on scenario generation.

## Dator's 4 archetypes are the ONLY valid scenario names

Per Dator's methodology: "all images of the future can be grouped into one of four generic piles." Every simulator-generated scenario must be labeled with one of the four archetypes. Mixed states = probability distribution across archetypes (e.g., 0.40 Disciplined + 0.30 Transformation).

## Era × archetype prior distribution

| WM era | Expected dominant archetype | Secondary |
|---|---|---|
| MM-Dawn | Continuation (building) | Transformation |
| MM-Day | Continuation (operating) | — |
| MM-Dusk | Disciplined / Collapse | Continuation (zombie) |
| DM-Dawn | Transformation | Disciplined |
| DM-Day | Transformation | Disciplined |
| LM-Dawn | Transformation | Collapse |
