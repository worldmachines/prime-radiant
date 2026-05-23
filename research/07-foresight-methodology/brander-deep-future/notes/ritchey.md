# Notes — Ritchey GMA/CCA findings (morphological analysis)

Source: `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/ritchey-morphological-analysis/findings.md`

## Key for Brander integration: the `is_consistent` predicate

Ritchey's CCA provides the **pre-commit feasibility filter** that runs after Brander's quadrant scenario generator produces 4 scenario candidates.

Pipeline position:
1. Brander CIA selects top-2 pivotal uncertainties → 4 quadrant candidates
2. Each quadrant is labeled with Dator archetype + state variable values
3. **Ritchey `is_consistent(proposed_state)` runs on each quadrant**
4. X-rated pairs → quadrant rejected or reformulated
5. K-rated pairs → quadrant accepted with soft penalty flag
6. Surviving quadrants → enter ensemble debate

## What CCA filters for the quadrant scenarios

The 5 core dimensions (from Ritchey findings):
- `world_machine_phase`: MM-Dawn/Day/Dusk, DM-Dawn/Day, LM-Dawn
- `regime`: clear, complicated, complex, chaotic
- `energy_regime`: pre-industrial, fossil-transition, fossil-dominant, renewable-shift, post-carbon
- `wallerstein_position`: core, semi_periphery, periphery
- `secular_cycle_phase`: integrative, disintegrative, gramsci-gap, null

Key hard incompatibilities (X-rated) relevant to quadrant scenarios:
- `MM-Day` + `regime=chaotic` → REJECT
- `LM-Dawn` + `energy_regime=pre-industrial` → REJECT
- `MM-Day` + `energy_regime=pre-industrial` → REJECT
- `MM-Dusk` + `regime=clear` → REJECT

## How Brander and Ritchey compose (pipeline interplay)

**Brander generates; Ritchey filters**

Brander's scenario generator is a creative process — it produces 4 quadrant scenarios without any feasibility constraint. Some quadrant combinations may be logically impossible (e.g., a Collapse scenario in MM-Day with `regime=clear`). Ritchey's CCA is the "red team" that removes impossible scenarios before they enter the ensemble.

The composition is sequential, not parallel:
```
brander_generate(top_2_uncertainties) → [Q1, Q2, Q3, Q4]
ritchey_filter([Q1, Q2, Q3, Q4]) → [valid_Q1, valid_Q3, ...]  # may drop Qs
dator_classify(valid_Qs) → each Q gets archetype label
tetlock_score(valid_Qs) → ensemble calibration weight
```

## CCA vs CIA (clarification)

CIA (Gordon/Helmer) = cross-impact analysis = Stage 3 of Brander's pipeline = identifies pivotal uncertainties
CCA (Ritchey) = cross-consistency assessment = post-generation filter = removes impossible scenarios

They are NOT the same tool despite similar names. CIA asks "what influences what?" CCA asks "what can coexist?"

## Schema patch implication

The `pace_layer` field should be added to the CCA matrix as Dimension 6:
- `pace_layer=fashion` + `world_machine_phase=MM-Dawn` → X (fashion as pace layer is a DM/late-MM concept)
- `pace_layer=nature` + `temporal_rate > 1000/yr` → X (nature-layer machines have effectively zero temporal rate in human simulation)
