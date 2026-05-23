# Brier Score — Notes from Wikipedia + Web Search

Source: https://en.wikipedia.org/wiki/Brier_score (fetched 2026-05-22)
Secondary: AI Impacts GJP summary (https://aiimpacts.org/evidence-on-good-forecasting-practices-from-the-good-judgment-project/)

---

## Formula

**Modern (binary) form:**
BS = (1/N) Σ (f_t − o_t)²

where:
- f_t = forecast probability (0 to 1)
- o_t = actual outcome (0 = no, 1 = yes)
- N = number of predictions

Range: 0 (perfect) to 1 (practical worst). A forecaster always predicting 0.5 scores exactly 0.25.

**Original Brier 1950 (multi-category):**
BS = (1/N) Σ Σ (f_ti − o_ti)²
(sums over R outcome classes; for binary events this gives 2× the modern value)

---

## Worked numerical example

| Forecast | Outcome | BS contribution |
|---|---|---|
| 100% (f=1.0) | Happens (o=1) | (1.0−1)² = 0.00 (perfect) |
| 100% (f=1.0) | Doesn't happen (o=0) | (1.0−0)² = 1.00 (worst) |
| 70% (f=0.7) | Happens (o=1) | (0.7−1)² = 0.09 |
| 70% (f=0.7) | Doesn't happen (o=0) | (0.7−0)² = 0.49 |
| 50% (f=0.5) | Either outcome | (0.5−1)² or (0.5−0)² = 0.25 |

Key property: confident wrong predictions are penalized quadratically more than cautious wrong ones.

---

## Murphy (1973) three-component decomposition

BS = REL − RES + UNC

| Component | Definition | Direction |
|---|---|---|
| Reliability (REL) | Avg deviation of forecast probabilities from observed frequencies — "says 70%, happens 70%?" | Lower = better (0 = perfect calibration) |
| Resolution (RES) | How much forecasts vary around base rate — can forecaster distinguish high from low probability events? | Higher = better (0 = no skill) |
| Uncertainty (UNC) | Inherent outcome variability (fixed by domain) | Fixed; peaks at 0.25 for 50/50 events |

A forecaster with perfect calibration but zero resolution just issues the base rate every time — valid but useless. Useful forecasting requires both REL ≈ 0 and RES > 0.

**Practical implication for Prime Radiant**: The calibration check for ensemble agents must track BOTH components. An agent that always outputs 50% has REL = 0 but zero resolution and provides no signal.

---

## Brier Skill Score (BSS)

BSS = 1 − (BS / BS_ref)

BSS = 1: perfect. BSS = 0: at baseline. BSS < 0: worse than baseline.

Baseline typically uses climatological proportions (base rate). BSS is not strictly proper (Murphy 1973 shows asymptotic propriety only for large N). Use raw BS for agent scoring; BSS for summary comparison across agents.

---

## Proper scoring rules

Brier score is a "strictly proper scoring rule" — it incentivizes honest probability reporting. An agent that knows the true probability p maximizes expected score by reporting exactly p, not by hedging or exaggerating. This property is essential for ensemble calibration tracking: agents reporting inflated confidence (to "win" the ensemble debate) should be penalized.

---

## Limitations

- Inadequate for rare events (p << 0.1) or near-certain events (p >> 0.9): changes in forecast quality near 0 or 1 produce negligible BS changes. For rare events in the PRD spike (e.g., probability a specific city collapses), use logarithmic scoring rule as complement.
- Rare events need N > 1000 for statistical power (Wilks 2010).

---

## GJP empirical benchmarks

- Random (always 0.5): ~0.25
- Average GJP volunteer: ~0.25–0.30
- Superforecasters: ~0.10–0.25 (top performers ~0.10)
- Intel community analysts: ~0.30 (outperformed by GJP by ~30%)
- LLMs (o3, 2025–2026): ~0.14 on comparable question sets (vs. superforecaster ~0.02)

Source: tetlock-superforecasting-book.md; AI Impacts GJP summary
