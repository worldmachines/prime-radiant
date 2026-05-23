# Matiswiki Sources — Notes

Sources read directly (all short, on-disk):
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/fox-hedgehog-distinction.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/heuristics-and-biases.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/calibrated-explanation.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/bayesian-statistics.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/probability-as-epistemology.md`

---

## fox-hedgehog-distinction.md

- Origin: Isaiah Berlin (1953), drawing on Archilochus fragment
- Hedgehog: one big idea; organizes everything around central vision; risk = tunnel vision
- Fox: many things; lateral moves; opportunistic; risk = shallowness
- Tetlock's empirical extension (*Superforecasting*): foxes consistently beat hedgehogs on forecasting accuracy — one of the few empirical confirmations of the typology
- Aneesh Sathe alignment: fox = hacky mindset; opportunistic lateral moves
- Relevant tension: sustained engagement at high philosophical levels (Level IV/V) may require hedgehog commitment — creating productive fox/hedgehog tension

**Prime Radiant use**: ensemble composition must include ≥1 fox per priority area to prevent ensemble tunnel vision. Hedgehog member provides depth on specific mechanism (e.g., one agent specialized in Turchin cycles, another in Perez phases). Fox integrates.

---

## heuristics-and-biases.md

- H&B program (Kahneman/Tversky): catalogues systematic departures from rationality — anchoring, availability, representativeness, confirmation bias
- NDM critique (Gary Klein): same processes produce excellent performance when deployed by domain experts on naturalistic tasks. "Bias" or "tool" depends on expertise context.
- Confirmation bias dispute: H&B frames as weakness; NDM shows expert "confirmation" is rational frame-guided information seeking + anomaly monitoring
- 2021 Weiss/Shanteau "Futility": decades of bias-correction produced negligible real-world improvement
- Kahneman himself: doesn't believe biases reliably correctable through training

**Prime Radiant use**: pre-mortem/red-team protocol must encode bias checks as structured *prompts*, not generic "be unbiased" instructions. Specific biases to target in simulator context: anchoring on most recent step's state, availability (overweighting vivid historical events), hindsight bias (retroactively inflating predicted probability of what actually happened).

---

## calibrated-explanation.md

- Calibrated explanation principle (Aneesh Sathe): AI explanations pitched at the *intermediate feature level* — the causes in the expert's vocabulary, not architecture-level internals or bare verdict
- Betty Crocker principle: leave a meaningful cognitive action for the user
- Different user populations have different calibration points

**Prime Radiant use**: ensemble debate outputs should be at the intermediate-feature level: "the Arsenale's shipbuilding throughput declined because X" rather than "state variable N changed by Δ." This makes ensemble outputs auditable by a human historian and reduces drift.

---

## bayesian-statistics.md

- Bayesian framework: probability = degree of belief; updated continuously as evidence arrives
- Prior + likelihood → posterior
- Data Generating Process (DGP): must be specified explicitly; transparent to critique
- No minimum sample size: small N produces wider posteriors, not invalid inference
- McElreath: "There is no method for making causal models other than science."

**Prime Radiant use**: calibration updates for ensemble agents are Bayesian. Prior = past Brier score. New evidence = resolved scorecard item. Posterior = updated agent weight. This is formally identical to Bayesian updating on agent reliability. The prior should not be uniform — seed it from the agent's stated fox/hedgehog type.

---

## probability-as-epistemology.md

- Spiegelhalter (Nature): probability is a construction from judgment and assumption, not an objective feature
- Exceptions: statistical mechanics, Mendelian genetics
- de Finetti (1931) exchangeability theorem: if you judge events as exchangeable, you can act *as if* they're governed by an objective chance — the right fiction to operate with
- Hume parallel: causation is not directly observed, yet acting as if it's real is indispensable

**Prime Radiant use**: Ensemble agents should not claim to be computing "true" probabilities. All probability outputs are calibrated bets — useful fictions (de Finetti). This framing matters for the STATUS.md: the calibration framework measures whether the model's *betting behavior* is well-calibrated, not whether it has accessed objective probability. Distinguishing "a probability" from "the probability" is essential for communicating ensemble uncertainty in the UI.
