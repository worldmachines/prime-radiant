# Long-Horizon Forecasting Calibration: Research Notes

**Date**: 2026-05-25  
**Brief**: cross-era-validation-scorecard  
**Scope**: Empirical evidence on calibration decay across 1-year, 10-year, 25-year, and 50-year forecasting horizons; implications for BS ≤ 0.16 threshold at DM→LM hold-out (2030–2035)

---

## 1. The Short-Horizon Baseline: GJP / IARPA ACE (1–2 Year Questions)

The Good Judgment Project (GJP), led by Philip Tetlock and Barbara Mellers at Penn, was the winning team in the IARPA ACE (Aggregative Contingent Estimation) tournament run 2011–2015. The tournament generated over one million forecasts on approximately 500 geopolitical questions, each resolving within roughly 100 days on average (most within one year; the outer tail approached two years). Key numbers:

- **Superforecaster Brier score**: approximately 0.14–0.17 on standardized 1-year questions; GJP's aggregate Brier scores improved 50–60% over unaided intelligence analyst baselines over the course of the project.
- **Baseline human Brier score** (untrained, non-selected crowd): approximately 0.25–0.30 on equivalent questions.
- **Random baseline**: 0.25 for binary questions (always predicting 0.5); the Brier score for a binary question where the true resolution is always 1 but the forecaster always says 0.5 is 0.25.
- GJP won all ACE competition years, outperforming all competing teams by 35–72%.
- Superforecasters at 300 days' lead time matched the accuracy of ordinary forecasters at 100 days; at 400 days' lead, they matched ordinary forecasters at 80 days. This is the best documented calibration horizon extension, but still operates within roughly a 1–2 year window.

**Calibration precision at this horizon**: The average difference between a superforecaster's stated probability and the true empirical frequency was 0.01 — near-perfect calibration within the studied range.

---

## 2. Mellers et al. 2014 (Psychological Science): Core Findings

**Citation**: Mellers, B., Ungar, L., Baron, J., Ramos, J., Gurcay, B., Fincher, K., ... & Tetlock, P. E. (2014). Psychological strategies for winning a geopolitical forecasting tournament. *Psychological Science*, 25(5), 1106–1115.

Key findings relevant to calibration:

- **Superforecasters identified as top 2% by Brier score** after Year 1; these individuals were re-recruited into elite teams in subsequent years.
- Superforecasters proved more accurate even on "cold" first-look predictions (within 24 hours, within 4 minutes of login) than comparison groups on full deliberation — suggesting the advantage is partly trait-based, not only due to information acquisition effort.
- **Training effects**: Forecasters given training in probabilistic reasoning (reference class forecasting, Bayesian updating) achieved meaningfully lower Brier scores than untrained controls. Comparison class tagging alone produced average Brier scores of approximately 0.17 (the next-best method averaged 0.26).
- Team-based forecasting with communication outperformed individual superforecaster aggregations, suggesting that deliberation compounds accuracy within the 1–2 year window.
- The study does **not** address questions beyond the ACE tournament's ~1-year resolution window. All performance claims should be understood as applying to near-term geopolitical events.

---

## 3. Calibration Decay: From 1-Year to 5-Year Horizons

**Tetlock's Expert Political Judgment (2005)** tracked expert forecasts over 20+ years on a wide variety of political and economic outcomes, including 5-year and 10-year horizon questions. Key empirical claims:

- Accuracy of expert predictions declined toward **chance levels by the five-year mark** for most geopolitical and economic event types.
- Tetlock's explicit statement: "There is no evidence that geopolitical or economic forecasters can predict anything ten years out beyond the excruciatingly obvious — 'there will be conflicts' — and the odd lucky hits that are inevitable."
- Hedgehogs (domain specialists with one big explanatory framework) degraded faster than foxes (eclectic, multi-framework thinkers) on long-range questions.
- The best GJP forecasters can do better than chance at 3–5 year predictions, but the distribution of accuracy narrows sharply toward the base rate.

**Empirical calibration data from Metaculus and PredictionBook** (EA Forum analysis, aggregated across platform forecasters):

| Horizon      | Brier Score (PredictionBook) | Brier Score (Metaculus) |
|--------------|------------------------------|-------------------------|
| < 1 year     | 0.162                        | 0.151                   |
| 1–3 years    | 0.162                        | —                       |
| 2–4 years    | —                            | 0.167                   |
| 3–5 years    | 0.149                        | —                       |
| 5–10 years   | —                            | 0.169                   |
| 5+ years     | 0.140                        | —                       |

**Methodological caveat**: The apparent improvement in Brier scores at longer horizons in PredictionBook data is attributed to Simpson's Paradox — longer-horizon questions disproportionately attract experienced forecasters who already have lower Brier scores. The underlying performance-per-forecaster deteriorates with horizon length. The Metaculus data is more balanced and shows 5–10 year scores rising slightly above the < 1-year baseline (0.169 vs 0.151), consistent with mild calibration degradation.

**Overconfidence pattern**: Forecasters assigned 80–90% probability to events that resolved only 50–60% of the time on 5+ year questions. A linear recalibration model for 5+ year predictions: p_adjusted = 0.859 × p_stated − 0.109, implying that high-confidence long-horizon predictions should be deflated by roughly 10–15 percentage points toward base rates.

---

## 4. Tetlock et al. 2023: Slow-Motion Variables (10-Year and 25-Year Horizons)

**Citation**: Tetlock, P., Karvetski, C., Satopää, V., & Chen, K. (2023). Long-Range Subjective-Probability Forecasts of Slow-Motion Variables in World Politics: Exploring Limits on Expert Judgment. SSRN 4377599 (published in *Futures and Foresight Science*, 2024).

This paper is the most directly relevant for the Prime Radiant DM→LM validation problem. Key findings:

- The paper tests whether calibrated forecasting remains possible at 10-year and 25-year horizons by **selecting slow-motion variables** — outcomes with low base rates of change (nuclear proliferation, state border changes from war or secession) rather than volatile geopolitical events.
- **Both experts and educated generalists outperformed chance** at these horizons on slow-motion variables.
- **Experts beat generalists on nuclear proliferation** (a slow-moving institutional/structural variable), and the performance advantage grew as the horizon stretched from 5 to 25 years. This is the key finding for structural vs. event predictions (see Section 7 below).
- On **border changes due to war or secession**, experts did not consistently outperform generalists — consistent with the idea that political volatility events resist long-range prediction regardless of expertise.
- Accuracy at 25-year horizons remains meaningful only when the question targets variables that have strong structural inertia (institutional lock-in, technological path dependence, slow demographic trends).

---

## 5. IARPA HFC (Hybrid Forecasting Competition, 2017–2020)

**Program**: IARPA HFC ran from approximately 2017 to May 2020, testing whether human-machine hybrid systems could outperform human-only forecasting.

Key findings:

- Over 1,085 users forecast 398 real-world problems over 8 months (RCT-B phase: April–November 2019).
- Hybrid systems (human forecasters + machine-generated predictions as reference inputs) achieved approximately **10% accuracy improvement** over human-only baselines.
- HFC Superforecasters demonstrated near-perfect calibration within the tournament's question window; they were **20–21% more accurate** than the closest competitor and control group respectively.
- Crucially: HFC questions had the same temporal structure as ACE — most resolved within weeks to months, with the outer horizon still under two years. **No HFC questions resolved at 10+ year horizons.** The program does not provide empirical Brier scores for long-horizon forecasts.
- The HFC result confirms that human-machine hybrid systems compress calibration error at near-term horizons but provides no evidence base for >5 year calibration.

---

## 6. Calibration at 20–25 Year Horizons: Implied Thresholds

No tournament-scale empirical dataset directly measures calibrated Brier scores at 20–25 year horizons for geopolitical events. What can be synthesized:

- The **Brier score floor** (the best achievable score by any forecaster at a given horizon) rises toward 0.25 (the random baseline for binary questions) as the horizon extends beyond 5 years for volatile event types.
- For **structural/slow-motion variables**, the Tetlock 2023 study suggests forecasters can remain non-trivially above chance at 25 years, implying a Brier score floor somewhere between 0.18 and 0.22 for such questions.
- The Metaculus 5–10 year observed mean of 0.169 (a mix of question types) suggests that platform-level aggregate calibration at ~7-year horizons still achieves below-0.17, but this reflects Simpson's Paradox selection (harder, longer-horizon questions attract skilled forecasters).
- A conservative working estimate for a **"calibrated" threshold at 20–25 year horizons**: p values should be deflated roughly 10–15% relative to stated probabilities, and any system claiming calibration should target BS ≤ 0.20–0.22, not ≤ 0.16.
- The **0.16 threshold** (from comparison class training results in Mellers 2014) is achievable within 1–2 year horizons with trained superforecasters but is likely too optimistic for 20–25 year structural questions.

**At 50-year horizons**: No empirical Brier score data from structured tournaments exists. Extrapolating the calibration degradation curve, and given that geopolitical base rates over 50 years approach climatological uncertainty (i.e., Brier uncertainty component dominates), a reasonable expectation is that BS floors approach 0.22–0.25 even for slow-motion structural variables. Forecasting at 50 years is better modeled as prior-setting than calibration testing.

---

## 7. Structural vs. Event Predictions: The Key Asymmetry

The literature distinguishes two prediction types that behave very differently over long horizons:

**Volatile event predictions** (elections, conflicts, regime collapses within a specific year):
- Accuracy decays rapidly toward chance past 3–5 years.
- Experts often perform no better than base-rate extrapolation at 10+ years.
- High stated probabilities (>0.70) on specific events 10+ years out should be treated as overconfident by construction.

**Structural / slow-motion institutional predictions** (adoption of a technology category, persistence of a governance structure, maintenance of a trade relationship, demographic transition):
- Decay is slower because causal substrate is more stable.
- Experts retain meaningful advantage over generalists up to 25 years (Tetlock 2023).
- These map directly to Prime Radiant's Machine Card world-machine era transitions, which are structural phenomena (regime transitions, pace-layer changes) rather than discrete events.
- **Implication**: DM→LM transition predictions (2030–2035 hold-out) should be framed as structural/institutional questions where the BS ≤ 0.16 threshold is aspirational but not empirically grounded. A realistic target for this horizon class is BS ≤ 0.19–0.21 for well-calibrated structural questions.

---

## 8. Implications for BS ≤ 0.16 at DM→LM Hold-Out (2030–2035)

The 2030–2035 hold-out implies approximately a 4–9 year forecasting horizon from present. Key implications:

- **4-year horizon (2030)**: Within the outer range of what superforecaster teams have demonstrated above-chance calibration for; BS ≤ 0.16 is achievable for structural questions with strong forecasting discipline (update frequency, team aggregation, reference class calibration). This matches the GJP ACE outer limit.
- **9-year horizon (2035)**: At the threshold where empirical data becomes sparse. Metaculus aggregate data at 5–10 years shows BS ~0.169, right at the 0.16–0.17 boundary. BS ≤ 0.16 at this horizon requires structural question selection (low volatility, high inertia variables) and should be validated against a base-rate model, not just a random baseline.
- **Recommended threshold adjustment**: For 2030 hold-out questions, BS ≤ 0.16 is defensible. For 2035 hold-out, relax to BS ≤ 0.18–0.19 with structural question framing, or require the scorecard to beat a base-rate extrapolation model by ≥10% rather than hitting an absolute Brier threshold.
- **Probability deflation**: Any DM→LM structural prediction stated above 0.75 probability at 8+ year horizons should be deflated by ~10 percentage points toward 0.65 before Brier scoring, per the empirical calibration recalibration model (p_adjusted = 0.859 × p_stated − 0.109).

---

## Sources Consulted

- Mellers, B. et al. (2014). Psychological strategies for winning a geopolitical forecasting tournament. *Psychological Science* (via learnmoore.org PDF)
- Mellers, B. et al. (2015). Identifying and Cultivating Superforecasters. *Perspectives on Psychological Science* (via Stanford PDF)
- Tetlock, P. (2005). *Expert Political Judgment*. Princeton University Press.
- Tetlock, P., Karvetski, C., Satopää, V., & Chen, K. (2023/2024). Long-Range Subjective-Probability Forecasts of Slow-Motion Variables. SSRN 4377599 / *Futures and Foresight Science*
- AI Impacts. Evidence on good forecasting practices from the Good Judgment Project. (aiimpacts.org)
- EA Forum post: Data on forecasting accuracy across different time horizons and levels of forecaster experience. (forum.effectivealtruism.org)
- IARPA HFC program overview and Benjamin et al. (2023). Hybrid forecasting of geopolitical events. *AI Magazine*. (onlinelibrary.wiley.com/doi/full/10.1002/aaai.12085)
- Good Judgment Project Wikipedia summary and GJP track record page.
