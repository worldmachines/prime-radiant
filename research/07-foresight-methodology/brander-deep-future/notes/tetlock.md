# Notes — Tetlock Superforecasting findings (calibration discipline)

Source: `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/tetlock-superforecasting/findings.md`

## Role in the Brander pipeline

Tetlock's Brier scorecard runs alongside Brander's signpost monitoring system as the **calibration discipline**. Brander generates signposts (observable indicators per scenario branch); Tetlock provides the scoring mechanism to track whether those signposts actually fired as predicted.

Pipeline position:
1. Brander Stage 6 (Signpost Monitoring): emit 3–5 signposts per scenario branch with predicted probability
2. At T+1 tick: check which signposts fired (outcome = 1) or didn't (outcome = 0)
3. Tetlock Brier score: `BS = (predicted_p - observed)²` per signpost
4. Running BS per ensemble member → calibration re-weighting

## Key Brier score properties

- Range [0, 1]: 0 = perfect, 0.25 = random (always 50%)
- Superforecasters: 0.10–0.25; LLMs ~0.14 (2026)
- Murphy decomposition: BS = Reliability − Resolution + Uncertainty
- Must track BOTH REL (calibration) and RES (discrimination)

## Calibration discipline at era transitions

Critical caveat: at world-machine era transitions (MM-Dusk → DM-Day, DM-Day → LM-Dawn), the reference class collapses. Calibration scores near these transitions are structurally unreliable.

Rule: **suppress calibration-based re-weighting in `regime = complex` or `chaotic` nodes**. The `regime` field (from Bryant schema, set by Cynefin mapping) determines when calibration is trustworthy.

## Brier scorecard for the 5-item Northern Italy 1500→1600 spike

5 items (all resolving YES historically):
1. Venice commercial decline ≥20%
2. Printing press cities ≥200 by 1600 CE
3. Ottoman territorial expansion ≥30%
4. Antwerp → dominant financial center by 1560 CE
5. Genoese banking assumes Spanish silver management by 1580 CE

Pass threshold: ≥3 of 5 items with ensemble Brier ≤ 0.16 per item (ensemble ≥60% probability on correct outcome).

## Fox/hedgehog composition rule

For each priority WM area, maintain at least one fox analyst (eclectic, multi-frame) and one hedgehog analyst (single-framework depth) in the ensemble:
- MM-Dusk hedgehog: Turchin SDT / Tainter / Scott legibility
- DM-Day hedgehog: Perez techno-economic / Geels MLP
- LM-Dawn hedgehog: Rao liveness canon

Both types are required because:
- Fox integrates across mechanisms → better calibration
- Hedgehog goes deep on one mechanism → catches what fox misses
- Brander's quadrant scenarios are fox-style outputs; signpost monitoring is hedgehog-compatible

## Integration with signpost monitoring

Each Brander signpost = one Tetlock forecasting item:
- Predicted probability at T (when signpost is emitted) = `f_t`
- Observed outcome at T+1 (did the signpost fire?) = `o_t`
- BS = `(f_t - o_t)²`

Accumulate across all signposts per ensemble member → running calibration record → re-weight ensemble votes.
