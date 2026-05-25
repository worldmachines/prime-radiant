# Notes — research/07-foresight-methodology/tetlock-superforecasting/findings.md

## Source

`research/07-foresight-methodology/tetlock-superforecasting/findings.md` (Wave 1) — synthesized from delegated sub-subagent read of Tetlock & Gardner *Superforecasting* (Crown 2015) + Mellers GJP 2014/2015 + Tetlock EPJ 2005, plus direct web reads of Wikipedia Brier score, AI Impacts GJP practices, and matiswiki sources (fox-hedgehog, heuristics, calibrated-explanation, Bayesian-statistics, probability-as-epistemology). **Tetlock is a discipline check on the ensemble, not a substantive prior.** It supplies the *only tool that closes the loop with observable reality* in the four-tool stack (Brander generates → Ritchey filters → Dator classifies → Tetlock scores).

## Entities the schema must represent

- **CalibrationRecord** (per ensemble agent): `{predictions: list[(predicted_p, observed_outcome)], running_brier: float, reliability: float, resolution: float, overconfidence_flag: bool, regime_tag: enum}`.
- **Prediction**: `{predicted_p: float [0,1], observed_outcome: 0 | 1 | null (unresolved), resolution_year: int, regime_at_prediction: Cynefin}`.
- **ScorecardItem**: `{question: str, historical_resolution: bool, affected_state_variables: list[str], per_member_brier: dict[agent_id, float], ensemble_brier: float, passed: bool}`.
- **EnsembleAgent** with type tag: `{type: fox | hedgehog, theory: str | null, priority_area: enum, calibration_record_ref}`.
- **PreMortemRecord**: `{proposed_edit_ref, proposer_id, red_team_id, failure_modes: list[FailureMode], rebuttals: list, accepted_count: int, decision: REJECT | APPROVE_WITH_FLAGS | APPROVE, delta_p: float}`.
- **FailureMode**: `{mechanism: str, affected_var: str, direction: str, origin: inside_proposer_framework | outside_proposer_framework}`.
- **AOM artifact** (active open-mindedness): `{pre_intuition_p: float, post_review_p: float, shift_pp: float, adversarial_list: list[(reason, credibility: HIGH | MEDIUM | LOW)]}`.

## Relations the schema must encode

- **EnsembleAgent → CalibrationRecord** (1:1 per agent).
- **CalibrationRecord → list[Prediction]**: predictions accumulate over ticks; each prediction's resolution becomes observable at next tick.
- **Prediction → Signpost** (cross-reference Brander Stage 6): every signpost emitted carries a `predicted_probability`; at resolution it generates a Prediction record.
- **ScorecardItem → state_variables[]**: each item lists which Wave 0 state variables are affected by its resolution. Diagnostic loops can read this to identify graph-mechanism gaps when items fail.
- **Per-ScorecardItem per_member_brier dict**: every ensemble member scores every item; aggregation uses simple mean.
- **PreMortemRecord → ProposedEdit**: every proposed edit must pass a pre-mortem check before commit.
- **PreMortemRecord → (proposer, red_team)**: red-team is always a *different* agent from proposer; fox-type preferred.
- **CalibrationRecord.regime_tag**: drives whether calibration-based re-weighting is suppressed (in `complex` and `chaotic` regimes).
- **Failure-mode acceptance rate → proposer.adversarial_check_frequency**: high-acceptance proposers get more frequent adversarial checks (secondary calibration signal).

## Attributes / state variables

Per-Prediction (load-bearing for `confidence: float` field on attributes):
- `predicted_p: float ∈ [0,1]` — the calibrated bet.
- `observed_outcome: 0 | 1 | null` — binary; null until resolved.
- `resolution_year: int` — when this prediction becomes scoreable.
- `regime_at_prediction: enum` — Cynefin regime when the prediction was made (drives suppression).
- `calibration_suppressed: bool` — true if regime ∈ {`complex`, `chaotic`} at prediction or resolution.

Per-CalibrationRecord (running aggregates):
- `running_brier: float` — mean BS over resolved predictions.
- `reliability (REL): float` — calibration component (low is good).
- `resolution (RES): float` — discrimination component (high is good).
- `uncertainty (UNC): float` — base-rate component (fixed by domain).
- `overconfidence_flag: bool` — true if p > 0.7 predictions are right < 55% of the time.
- `MIN_CALIBRATION_WINDOW`: 3 (minimum predictions before flag computation).
- `β: float = 2.0` — softmax temperature for ensemble re-weighting (`weight_i = softmax(-BS_i × β)`); tunable by back-testing.

Per-EnsembleAgent:
- `type: fox | hedgehog`.
- `theory: str | null` (required if hedgehog).
- `priority_area: MM-Dusk | DM-Day | LM-Dawn`.
- `language_markers_pattern`: fox = "however", "but", "although", probabilistic ranges; hedgehog = "inevitable", "certainly", narrative certainty.

Per-ProposedEdit:
- `proposer_id`.
- `pre_mortem_required: bool = True`.
- `proposer_p: float` (pre-rebuttal).
- `delta_p: float` (downward revision after pre-mortem).
- `uncertainty_flag: bool` (set when 1 failure mode accepted).
- `failure_mode_acceptance_rate (per proposer)`: tracked over time as secondary calibration signal.

Per-ScorecardItem (PRD spike scorecard, Northern Italy 1500→1600):
- Brier threshold per item: PASS at ≤0.16 (≥60% probability assigned to correct outcome).
- Overall PASS: ≥3 of 5 items at BS ≤ 0.16.
- Overall FAIL: ≤2 items at BS ≤ 0.16 → DAG missing load-bearing mechanism (diagnostic).

## Vocabularies / enums

- **Cynefin-regime enum (4)**: `clear`, `complicated`, `complex`, `chaotic` — drives `calibration_suppressed`.
- **Agent type enum (2)**: `fox`, `hedgehog`.
- **Priority area enum (3)**: `MM-Dusk`, `DM-Day`, `LM-Dawn` — each requires at least one fox + one hedgehog member.
- **Hedgehog specialization** (per priority area):
  - MM-Dusk: Turchin SDT cycles, Tainter complexity-collapse, Scott legibility.
  - DM-Day: Perez techno-economic phases, Geels MLP transitions.
  - LM-Dawn: Rao liveness canon (capture-resistance, SOC threshold).
- **Pre-mortem decision enum (3)**: `REJECT` (≥2 failure modes accepted), `APPROVE_WITH_FLAGS` (1 accepted), `APPROVE` (0 accepted).
- **AOM credibility enum (3)**: `HIGH | MEDIUM | LOW`.
- **AOM pattern enum (3)**: `pre_commitment_adversarial_list`, `reference_class_anchor`, `pre_mortem_imagination`.
- **Brier-score component enum (3)**: `REL` (reliability), `RES` (resolution), `UNC` (uncertainty) — per Murphy 1973 decomposition.
- **Empirical Brier benchmarks** (reference values, not enum):
  - Random (always 0.5): ~0.25.
  - Average GJP volunteer: 0.25–0.30.
  - Superforecasters: 0.10–0.25.
  - Intelligence community analysts: ~0.30.
  - LLMs (o3, 2026): ~0.14.

## Constraints

- **Brier score is the primary calibration metric**: `BS = (1/N) Σ (f_t − o_t)²`. Range 0 (perfect) to 1 (worst). Schema must persist `(predicted_p, observed_outcome)` pairs for every prediction.
- **Strictly proper scoring rule**: Brier penalizes overconfidence quadratically; the schema's `confidence: float` field per attribute is **directly mapped** to a Brier-scoreable prediction whenever the attribute's truth becomes observable.
- **Three-component decomposition mandatory**: `BS = REL − RES + UNC`. Schema must persist all three components per CalibrationRecord, not just `running_brier`. An agent always outputting base rate has REL=0 but zero resolution — calibrated but useless. Penalize both.
- **Re-weighting protocol**: ensemble vote weight = `softmax(-BS_i × β)` with β=2.0. Agents with `overconfidence_flag=True` get weight halved until 5 subsequent calibration events resolve.
- **Calibration suppression at era boundaries**: standard Brier assumes historical continuity and a valid reference class. At MM-Dusk→DM-Day and DM-Day→LM-Dawn, reference class collapses. Schema must flag all calibration scores near these transitions as structurally unreliable; **do not re-weight based on them**. CalibrationRecord carries a `regime` tag; suppress re-weighting in `complex` and `chaotic` regimes.
- **Fox/hedgehog composition rule**: each priority area must have at least one fox + one hedgehog member. LM-Dawn outputs must carry `[EXTRAP]` flag regardless.
- **Pre-mortem before every accepted edit**: red-team is always a different ensemble member from the proposer; fox-type preferred.
- **AOM enforced by prompt architecture, not assumed**: schema must store the AOM artifact (`pre_intuition_p`, `post_review_p`, `shift_pp ≥ 5pp` or rationale).
- **5-item scorecard PASS/FAIL** (Northern Italy 1500→1600 spike): ≥3 of 5 items at BS ≤ 0.16 = PASS; ≤2 = FAIL with diagnostic (which graph mechanism is missing).
- **Probability is a calibrated bet, not an objective fact** (de Finetti 1931, Tetlock convention) — informs how the `confidence: float` field should be interpreted across the schema.

## Tensions / deferred decisions

1. **`confidence: float` field per attribute** (brief flagged as directly relevant): Tetlock supports a per-attribute `confidence ∈ [0,1]` field, but it MUST be interpreted as a calibrated bet (Brier-scoreable when the attribute's truth becomes observable). Open question: per which schema layer does `confidence` live — per *attribute* of a Machine, per *Snapshot* value, per *Coupling*, or all three?
2. **Calibration suppression scope**: when `regime ∈ {complex, chaotic}`, do we suppress all re-weighting, or just for that machine's affected predictions? Findings imply *all*, but unresolved for fine-grained per-machine application.
3. **MIN_CALIBRATION_WINDOW = 3**: tiny; flagged as a hyperparameter requiring back-testing.
4. **β = 2.0**: softmax temperature for re-weighting; tunable. Schema should expose as config, not constant.
5. **`overconfidence_flag` threshold (p > 0.7 with < 55% accuracy)**: 55% threshold is conventional but not anchored in research; flag as hyperparameter.
6. **`failure_mode_acceptance_rate` action**: high-acceptance proposers get more adversarial checks — but exact frequency curve unspecified.
7. **Long-horizon Brier**: superforecasters see 400 days as accurately as average forecasters see 100 days. Prime Radiant operates at 25-year steps. Brier-style calibration over 25-year intervals has no empirical benchmark. Treat all calibration scores at 25-year-step resolution as **provisional**.
8. **Scorecard item generation**: the 5 Northern Italy 1500→1600 items are hand-authored for the spike. Generalizing to other historical reference frames (each 25yr step in the backward simulation) is unspecified — the schema needs a `scorecard_item_generator` mechanism, deferred.
9. **Hedgehog stance vs ensemble noise**: hedgehogs hurt calibration but provide depth on specific mechanisms. The schema must hold hedgehog outputs without letting them dominate; the soft-down-weighting via β-temperature is the proposed mechanism.
10. **AOM verification**: schema needs to verify the ≥5pp shift constraint; otherwise LLMs will game the pattern. Verification unspecified.

## Direct quotes worth preserving

> "Brier is strictly proper — it incentivizes honest reporting. An ensemble member that inflates confidence to 'win' the debate will score *worse* on BS, creating a natural audit mechanism for overconfidence games."

> "Probability is a calibrated bet (de Finetti 1931: the right fiction to operate with), not an objective fact — BS measures whether the bet is well-calibrated."

> "Calibration discipline at era boundaries: Standard Brier calibration assumes historical continuity and a valid reference class. At world-machine era transitions (MM-Dusk → DM-Day, DM-Day → LM-Dawn), the reference class collapses. Flag all calibration scores near these transitions as structurally unreliable; do not re-weight based on them."

> "An agent that always outputs the base rate has REL = 0 but zero resolution — calibrated but useless. The ensemble must track both components."

> "Superforecasters see '400 days out as accurately as regular forecasters see 100 days out' (Tetlock & Gardner 2015)."

> "Foxes beat hedgehogs on both calibration and resolution across 20 years of GJP/EPJ data. Hedgehog value in the ensemble: depth on a specific mechanism that the fox integrates but may underweight."

> "AOM is empirically the most predictive single trait of superforecasters (GJP). For LLM ensemble members, it cannot emerge automatically — it must be enforced by prompt architecture."

> "The failure-mode acceptance rate (accepted_modes / total_modes) is tracked per proposer as a secondary calibration signal. A proposer who accepts many failure modes is systematically overconfident at proposal time; increase their required adversarial pre-check frequency."

> "Overall FAIL: ≤2 items at BS ≤ 0.16 → the priors stack is not operationally honest; the causal graph is missing load-bearing mechanisms."

> "Tetlock is a discipline check on the ensemble, not a substantive prior."
