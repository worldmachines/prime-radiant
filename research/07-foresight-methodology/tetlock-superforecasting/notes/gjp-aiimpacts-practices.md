# Good Judgment Project Practices — Notes

Source: AI Impacts, "Evidence on good forecasting practices from the Good Judgment Project"
URL: https://aiimpacts.org/evidence-on-good-forecasting-practices-from-the-good-judgment-project/
Fetched: 2026-05-22

---

## GJP findings on what improves calibration

Ranked by effect size (approximate):

1. **Comparison classes (reference class forecasting)** — Strongest single technique. Anchor on base rates first; adjust cautiously. Commandment 3: balance inside and outside views, *always in that order* (outside first).
2. **Past performance in same domain** — 70% of superforecasters maintained status year-to-year (r ≈ 0.65 year-on-year correlation). Superforecasting is a stable skill, not luck.
3. **More predictions on same question** — Returns to deliberation time; more information integration improves accuracy.
4. **~1 hour calibration training** — Persistent improvement (~10%) for at least one year. Training components: probabilistic reasoning, base-rate application, cognitive de-biasing.
5. **Team collaboration** — Teams 23% more accurate than individuals. Superteams beat prediction markets by 15–30%.
6. **Granular probabilities** — Precision at 1% granularity (not rounded to nearest 10%) is a hallmark; rounding degrades accuracy.

## Superforecaster traits (GJP empirical portrait)

**Philosophical:**
- Cautious (nothing certain)
- Humble (reality is complex)
- Nondeterministic

**Cognitive:**
- Actively open-minded (AOM) — empirically the most reliably predictive single trait
- High need for cognition
- Numeracy + reflective self-criticism
- Less prone to standard cognitive biases than ordinary forecasters

**Methodological:**
- Pragmatic, eclectic (fox-style)
- "Dragonfly-eyed" — synthesizes multiple competing frameworks
- Thoughtful updater: ~3.5% per update on average (not dramatic swings)
- Growth mindset + grit

Key: "Perpetual beta" (belief updating commitment) is ~3× as predictive of superforecaster status as intelligence.

## Team vs. individual

- Teams (random): +23% over individuals
- Superteams: beat prediction markets by 15–30%
- Individual superforecasters predict 300 days out as accurately as ordinary forecasters predict 100 days out
- Algorithmic aggregation: elitist weighting (higher Brier performers weighted more) beats simple average by >60%

## Fox vs. hedgehog (GJP findings)

Foxes (multi-frame, eclectic, provisional) substantially outperform hedgehogs (one-big-idea) on both calibration and resolution. This holds across decades of EPJ data (Tetlock 2005) and was confirmed in GJP. Fox advantage is largest on multi-year questions and on questions requiring cross-domain synthesis — precisely the regime where the Prime Radiant's backward simulation operates.

## Outside view / base rates

Crucial sequence: (1) identify reference class, (2) find base rate, (3) adjust cautiously for inside-view details. Reversing sequence → inadequate base-rate integration → overconfidence. Common error: substituting an easier question ("How likely is X for historical reasons?") for the harder reference-class question ("Of events like X, what fraction came true?").

## Active open-mindedness (AOM) operationally

AOM means:
- Seek out information that challenges current belief
- Treat beliefs as hypotheses to test, not treasures to protect
- Update based on evidence diagnosticity, not argument fluency or source authority
- Explicit self-monitoring for confirmation bias, anchoring, availability, hindsight

Note: In naturalistic decision-making (Klein), AOM at expert level looks like *anomaly monitoring* within a frame, not keeping-an-open-mind at all times. For LLM prompt design, AOM should be operationalized as "enumerate the three strongest reasons this prediction could be wrong" before issuing confidence.

## Critical limits (for Prime Radiant use)

1. Horizon: Accuracy → chance beyond ~5 years; GJP data is primarily ≤12 months
2. Black swans excluded by design: methodology presupposes reference class; genuine structural breaks not coverable
3. Era-transition applicability: Fox/hedgehog advantage is largest within-regime; at regime boundaries (e.g., Fiat Progress collapses), even foxes lack valid reference classes
4. Calibration training may not transfer to LLMs: training effects work on human metacognition; LLMs require prompt-architectural substitutes
