# Research brief — Philip Tetlock, calibration and superforecasting

**Read first**: `../../00-world-machines-eras/brief.md`. This is a *discipline check*, not a substantive prior.

## Why this matters for the Prime Radiant

Tetlock supplies the **calibration discipline** for the ensemble debate evaluation. Without this, the simulator's ensemble divergence and signpost outputs are just *opinions of LLM agents*. With Tetlock, we have rules for when those outputs are trustworthy and when they aren't.

The PRD notes: "not a substantive prior but a discipline check on the ensemble agents. Worth consulting when designing the multi-agent debate evaluation."

## What to extract

### Core findings (Good Judgment Project)

- **Forecasting performance is measurable** via Brier scores against resolved events.
- **Superforecasters exist**: a ~2% population of top-performing forecasters who consistently beat baselines.
- **Superforecaster traits**: foxes (multi-frame) not hedgehogs (one-frame); active update-ers; calibrated humility; collaborative/argumentative dispositions.
- **Calibration**: when someone says "70% likely," the event happens 70% of the time. Most people are *overconfident* (say "80%" but it happens 60% of the time).
- **Active open-mindedness**: willing to consider alternative views and update based on evidence.

### Bias to forecasting (Kahneman/Tversky lineage)

- Anchoring, availability, representativeness, confirmation, hindsight.
- The remedies: outside view (reference class forecasting), pre-mortem, red team.

### Forecasting tournaments

- IARPA ACE program, Good Judgment Open, Metaculus, Manifold, GJP at gjopen.com.
- Methodology: question banks with binary or multi-class resolution; community Brier scoring.

### Tetlock ↔ World Machines

- The simulator is not making point predictions, so Brier-style scoring doesn't apply to its primary output.
- However: the ensemble debate evaluation can adopt Tetlock-style calibration training. Each agent's confidence over a proposed edit can be tracked and scored against later validation passes.
- Backward simulation (1800→2025) *does* produce point-like predictions (per-step state variables); these can be Brier-scored against actuals.

## Questions for the research agent

1. **Ensemble calibration**: define a calibration check for ensemble members. Each member declares a confidence over its proposed edit; track confidence-vs-correctness over many edits; identify under- or over-confident members and re-weight.
2. **Brier-scoring backward simulation**: for each scorecard item from the PRD's spike (Venice declines; printing press diffuses; etc.), assign a probability rather than a point estimate. Score with Brier.
3. **Fox-vs-hedgehog ensemble composition**: hypothesis — the ensemble debate works better with one fox-style member and one hedgehog-style member per priority area, rather than all foxes or all hedgehogs. Test via prompt design.
4. **Active open-mindedness in the LLM**: how do we elicit Tetlock-style active open-mindedness from an LLM-based ensemble member? Specify prompt patterns.
5. **Pre-mortem and red-team protocols**: define a pre-step red-team that explicitly tries to break the proposed edit before it's accepted.

## Operational handles

- `calibration_score` per ensemble member, tracked over time
- Brier scoring for backward simulation scorecard
- Ensemble composition rule: ≥1 fox member, ≥1 hedgehog member per priority area
- Pre-mortem / red-team prompt template

## Primary sources

- Philip Tetlock, *Expert Political Judgment: How Good Is It? How Can We Know?* (Princeton UP, 2005).
- Philip Tetlock & Dan Gardner, *Superforecasting: The Art and Science of Prediction* (Crown, 2015). The popular synthesis.
- Good Judgment Open: https://www.gjopen.com/
- Metaculus: https://www.metaculus.com/
- IARPA ACE program documentation
- Kahneman, *Thinking, Fast and Slow* (FSG, 2011)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/heuristics-and-biases.md`, `fox-hedgehog-distinction.md`, `bayesian-statistics.md`, `calibrated-explanation.md`, `frequentist-statistics.md`, `probability-as-epistemology.md`.

## Output

```
findings.md
  ## Calibration formalism
  ## Ensemble calibration tracker design
  ## Brier scoring for backward simulation scorecard
  ## Fox/hedgehog ensemble composition rule
  ## Active open-mindedness prompt patterns
  ## Pre-mortem / red-team protocol
  ## Source index
```

Keep under ~2000 words. Tetlock is supporting discipline, not foundation.
