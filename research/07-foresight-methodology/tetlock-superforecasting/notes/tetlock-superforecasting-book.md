# Tetlock Superforecasting + GJP — Notes

---

## Brier score definition and worked example

The Brier Score (BS) measures probabilistic prediction accuracy as the mean squared error between forecast probabilities and binary outcomes:

**BS = (1/N) Σ(f_t − o_t)²**

where f_t is the forecasted probability (0–1), o_t is the actual outcome (0 = did not happen, 1 = happened), and N is the total number of predictions. Range: 0 (perfect) to 1 (practical worst; theoretical maximum is 2 if predictions are inverted). A forecaster who always says 0.5 on binary questions scores ~0.25.

**Worked example:**
- Forecast 70% rain; it rains → BS contribution = (0.70 − 1)² = 0.09
- Forecast 70% rain; it does not rain → BS contribution = (0.70 − 0)² = 0.49
- The score penalizes confident wrong predictions much more than cautious ones.

**Empirical benchmarks from GJP:**
- Random guessing (always 0.5): ~0.25
- Average GJP volunteer: ~0.25–0.30
- Superforecasters: ~0.20–0.25 (some top performers ~0.10–0.15)
- Intel community analysts (with classified access): ~0.30 (outperformed by superforecasters by ~30%)
- OpenAI o3 in 2025–2026 LLM benchmarks: 0.1352 vs. superforecaster baseline of ~0.0225 on comparable question sets — a large gap remains

---

## Calibration vs. resolution decomposition

Murphy (1973, "A new vector partition of the probability score," *Journal of Applied Meteorology*) decomposed the Brier Score into three additive components:

**BS = Reliability (REL) − Resolution (RES) + Uncertainty (UNC)**

| Component | What it measures | Good value |
|---|---|---|
| **Reliability (calibration)** | How closely forecast probabilities match observed frequencies — e.g., of all forecasts of 70%, do 70% of events actually occur? | Low (near 0) |
| **Resolution** | How much forecast probabilities vary around the base rate — can the forecaster distinguish high-probability from low-probability events? | High |
| **Uncertainty** | Inherent difficulty of the events (peaks at 0.25 for 50/50 binary outcomes) | Fixed by domain |

A forecaster can have perfect calibration (REL = 0) but zero resolution (always issues the climatological base rate). Useful forecasting requires both. Superforecasters beat hedgehogs on *both* calibration and resolution.

Practical implication for Prime Radiant: calibration measures "does the model know what it doesn't know?"; resolution measures "does the model actually have predictive signal above the base rate?"

---

## Superforecaster traits (fox/hedgehog and others)

### Fox vs. hedgehog (from Tetlock's *Expert Political Judgment*, 2005, and *Superforecasting*, 2015)

The distinction draws on Isaiah Berlin's reading of Archilochus: "The fox knows many things, but the hedgehog knows one big thing."

| Dimension | Hedgehog | Fox |
|---|---|---|
| Cognitive style | One organizing Big Idea; sees world through single lens | Eclectic; draws on multiple frameworks |
| Language | Declares certainties; uses "impossible" / "certain" | Uses "however," "but," "although"; discusses probabilities |
| Error handling | Doubles down; resists revision | Updates readily; admits error |
| Forecasting outcome | Poor; worse than simple algorithms on average | Significantly better calibration and resolution |

Foxes beat hedgehogs across both calibration and resolution in EPJ data over 20+ years.

### Trait profile of modal superforecaster (from GJP)

**Philosophical outlook:**
- Cautious (treats nothing as certain)
- Humble (reality is complex)
- Nondeterministic (rejects fatalistic framing)

**Cognitive abilities:**
- Actively open-minded (AOM — empirically the most reliably predictive trait)
- High "need for cognition" — enjoys analytical puzzles
- Numerate: comfortable with percentages, base rates, rough Bayesian updating
- Reflective and self-critical

**Forecasting methods:**
- Pragmatic — uses whatever framework works
- "Dragonfly-eyed" — synthesizes multiple viewpoints
- Probabilistic — gives granular probabilities (to nearest 1%, not nearest 10%)
- Thoughtful updater ("perpetual beta"): averages 3.5% per update, not dramatic swings

**Work ethic:**
- Growth mindset (Carol Dweck)
- Grit

**Key empirical finding:** "Perpetual beta" — the commitment to belief updating — is "roughly three times as powerful a predictor" of superforecaster status as its closest rival, intelligence.

### The Ten Commandments for Aspiring Superforecasters (Tetlock & Gardner, 2015)

1. **Triage** — Focus on the Goldilocks zone of difficulty where effort pays off; skip clock-like (trivial) and cloud-like (intractable) questions.
2. **Break it down** — Fermi-style decomposition into knowable vs. unknowable components.
3. **Balance inside and outside views** — Seek comparison classes (base rates) even for seemingly unique events.
4. **Update your beliefs** — Continuous Bayesian updating proportional to evidence diagnosticity.
5. **Look for clashing causal forces** — Acknowledge counterarguments; use "however," "but," "although."
6. **Quantify uncertainty** — Translate vague-verbiage hunches into specific numeric probabilities; distinguish 55/45 from 60/40.
7. **Balance prudence and decisiveness** — Manage the trade-off between rushing to judgment and lingering at "maybe."
8. **Learn from failure and success** — Rigorous postmortems; resist hindsight bias; keep a decision journal.
9. **Master team management** — Perspective-taking, precision questioning, constructive confrontation.
10. **Master the error-balancing bicycle** — Learning requires doing with feedback; no substitute for deliberate practice.
+ **Commandment 11:** Don't treat commandments as commandments.

---

## GJP empirical findings on calibration

- Superforecasters were approximately **30% more accurate** than intelligence community analysts who had access to classified information (GJP vs. IC analysts, IARPA-ACE tournament, reported in *Superforecasting* Ch. 2).
- GJP outperformed all other research teams in IARPA-ACE by **35–72%** in accuracy.
- GJP won both years of the IARPA-ACE tournament; by Summer 2013, became the sole funded team.
- Teams (random assignment) were on average **23% more accurate** than individuals working alone (Mellers et al. 2014).
- Superteams (teams of identified superforecasters) beat prediction markets by **15–30%**.
- ~1 hour of calibration training improved individual accuracy by approximately **10%**, with effects persisting at least one year (Mellers et al. 2014). Training reduced overconfidence and improved both calibration and resolution. Training + teaming effects were **superadditive**.
- Training covered: probabilistic reasoning, base-rate application (outside view), and cognitive de-biasing heuristics.
- Team AOM (active open-mindedness) is an emergent group property — a function of communication patterns, not just summed individual traits.

---

## Ensemble aggregation methods (extremizing, trimmed mean)

### Aggregation algorithm structure (GJP)

1. **Collect** individual probability estimates from all forecasters on the same question.
2. **Weight** by forecaster quality (past Brier score performance, cognitive style metrics, etc.) — elitist rather than simple average.
3. **Extremize** — push the weighted aggregate toward 0 or 1 by a factor that depends on the size, diversity, and sophistication of the forecaster pool. The intuition: if N conditionally independent forecasters each have imperfect signal, the aggregate signal is more confident than any individual estimate; extremizing corrects for the regression-to-center caused by averaging.

**Extremizing formula (conceptual):** Given aggregate p, the extremized estimate p* = p^α / (p^α + (1−p)^α), where α > 1. The value of α is calibrated empirically.

**Result:** The best GJP predictions — extremized aggregates from small superforecaster teams — beat the aggregate of all GJP volunteers by ~10% additional accuracy.

**Controversy:** One expert noted that "recent data suggests successes of the extremizing algorithm were a fluke" — the approach has not been universally replicated across domains. The degree of extremizing that is optimal appears domain- and pool-specific.

### Trimmed mean
For robustness against outlier extremists, GJP also used trimmed means (dropping top/bottom X% of estimates before averaging) as a simpler baseline aggregation method.

---

## Explicit limits of Tetlock methodology

Tetlock acknowledges several hard boundaries; these are the most relevant:

1. **Temporal horizon:** Accuracy degrades toward chance at ~5 years out. Superforecasters see "400 days out as accurately as regular forecasters see 80 days out" — but beyond ~2 years, even superforecasters cannot consistently beat simple algorithms. GJP questions were generally ≤12 months.

2. **Black swans and structural breaks:** The methodology assumes historical continuity and requires at least a thin reference class. It cannot handle genuinely novel events with no precedent — Tetlock calls this "the strongest challenge to superforecasting" (conceding Taleb's point). Events at p ≤ 0.000001 cannot be meaningfully calibration-tested.

3. **Non-resolvable questions:** The methodology requires precise question wording, explicit time horizons, and unambiguous resolution criteria. Vague questions (e.g., "Will climate change be serious?") are methodologically excluded.

4. **Explanation-prediction trade-off:** Tetlock's experiments show optimizing for causal explanations *degrades* predictive accuracy, and vice versa. The methodology is designed for accuracy, not for understanding causal mechanisms.

5. **Nonlinear/cascading systems:** Compounding factors (iced sensors + fatigue + weather → Air France disaster) create unpredictability floors that careful methodology cannot overcome. Butterfly dynamics set hard limits.

6. **Organizational replications:** Translating superteam dynamics into existing institutions is unknown territory; singling out "super" performers may be divisive and may alter the conditions that produced their performance.

7. **Domain specificity:** Performance in GJP was predominantly geopolitical and 1–12 month questions. Generalizability to economic forecasting, technology S-curves, and multi-decade civilizational transitions is unproven and likely worse.

---

## Relevant critique for LLM-based forecasting

Recent empirical comparisons (2025–2026, arxiv 2507.04562) show:

- **Performance gap:** o3 achieves Brier score ~0.1352 vs. human crowd ~0.149 vs. superforecaster baseline ~0.0225 on comparable question sets. LLMs have surpassed the crowd but remain far short of superforecasters.
- **Calibration failure mode:** LLMs show systematic overconfidence particularly above ~70% confidence threshold. Where a model assigns 70% it may only be right 50–55% of the time. Superforecasters' ECE (expected calibration error) ≈ 0.03–0.05; current LLMs ≈ 0.10–0.20.
- **Update failure:** Superforecasters strategically update; LLMs "update more when they read opposing articles" — they are influenced by recency and framing rather than evidence diagnosticity. The Bayesian discipline (perpetual beta) does not emerge automatically.
- **Granularity deficit:** Superforecasters issue probabilities at 1% granularity; LLMs cluster at round numbers (50%, 60%, 70%) and lack the discriminative precision to distinguish 55/45 from 45/55.
- **Domain sensitivity:** LLMs perform substantially worse on economic than political questions — likely a signal vs. noise problem. This matters for Prime Radiant's economic and institutional questions.
- **Structural critique (Nassim Taleb):** Superforecasting optimizes for the incremental/continuous regime. Black-swan events — the very events most consequential for civilizational transitions — are excluded from the methodology by design, not merely by accident. For Prime Radiant's era-transition modeling, this is a first-order concern.
- **Reference class problem for novel configurations:** LLM + Tetlock methodology requires a reference class. World-machine era transitions (Modernity → Divergence, Divergence → Liveness) may be structurally novel enough that no valid reference class exists. The methodology may be most useful within eras (incremental drift) and least useful at the boundaries (phase transitions).

---

## Source index

- Tetlock, P.E. & Gardner, D. (2015). *Superforecasting: The Art and Science of Prediction.* Crown. — Notes drawn from book summaries at: https://rufuspollock.com/2017/12/10/tetlock-gardner-2015-superforecasting-the-art-and-science-of-prediction/ and https://andrewclark.co.uk/all-media/superforecasting
- Mellers, B. et al. (2014). "Psychological strategies for winning a geopolitical forecasting tournament." *Psychological Science*, 25(5), 1106–1115. — Summarized via https://www.researchgate.net/publication/261034938_Psychological_Strategies_for_Winning_a_Geopolitical_Forecasting_Tournament and https://pubmed.ncbi.nlm.nih.gov/24659192/
- Mellers, B. et al. (2015). "Identifying and cultivating superforecasters." *Perspectives on Psychological Science*, 10(3), 267–281. — Summarized via AI Impacts review: https://aiimpacts.org/evidence-on-good-forecasting-practices-from-the-good-judgment-project/
- Tetlock, P.E. (2005). *Expert Political Judgment.* Princeton UP. — Fox/hedgehog framework: https://jepstar.substack.com/p/foxes-vs-hedgehogs-what-25-years
- Murphy, A.H. (1973). "A new vector partition of the probability score." *Journal of Applied Meteorology*, 12(4), 595–600. — Decomposition formula via: https://en.wikipedia.org/wiki/Brier_score and https://insightful-data-lab.com/2025/08/21/murphys-decomposition/
- IARPA ACE Program. — https://en.wikipedia.org/wiki/Aggregative_Contingent_Estimation_Program
- Good Judgment Project. — https://en.wikipedia.org/wiki/The_Good_Judgment_Project
- Ten Commandments verbatim. — https://fs.blog/ten-commandments-for-superforecasters/
- Tetlock Edge Master Class 2015, Class III (limits of superforecasting). — https://www.edge.org/conversation/philip_tetlock-edge-master-class-2015-a-short-course-in-superforecasting-class-iii
- LLM vs. superforecaster benchmarks (2025–2026). — https://arxiv.org/html/2507.04562v1 and https://arxiv.org/html/2507.04562v3
