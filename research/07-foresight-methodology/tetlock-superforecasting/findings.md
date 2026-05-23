# Tetlock Superforecasting — Calibration Discipline

*Wave 1 findings. Tetlock is a discipline check on the ensemble, not a substantive prior.*
*Synthesized from: notes/tetlock-superforecasting-book.md, notes/brier-score-wikipedia.md, notes/gjp-aiimpacts-practices.md, notes/matiswiki-sources.md*

---

## Calibration formalism

**Brier score** (BS) is the mean squared error between forecast probabilities and binary outcomes:

**BS = (1/N) Σ (f_t − o_t)²**

where f_t ∈ [0,1] is the forecast probability, o_t ∈ {0,1} is the binary outcome (1 = happened), N = number of forecasts. Range: 0 (perfect) to 1 (practical worst). An agent always predicting 0.5 scores 0.25.

*Worked example:* Forecast 70% probability; event happens → BS = (0.7−1)² = 0.09. Same forecast, event doesn't happen → (0.7−0)² = 0.49. Confident wrong predictions are penalized quadratically — the incentive structure for honest probability reporting.

**Murphy (1973) three-component decomposition**:

**BS = REL − RES + UNC**

| Component | Meaning | Good value |
|---|---|---|
| Reliability (REL) | When forecast = 70%, event happens 70% of time | Low (0 = perfect calibration) |
| Resolution (RES) | Forecast variance relative to base rate — can agent distinguish high- from low-probability events? | High |
| Uncertainty (UNC) | Inherent domain difficulty (peaks at 0.25 for 50/50 events) | Fixed |

An agent that always outputs the base rate has REL = 0 but zero resolution — calibrated but useless. The ensemble must track both components. Overconfident agents (inflated confidence, low accuracy) will have high REL; underresolved agents (too close to base rate) will have low RES. The Prime Radiant needs to penalize both.

**Why proper scoring rules matter**: Brier is strictly proper — it incentivizes honest reporting. An ensemble member that inflates confidence to "win" the debate will score *worse* on BS, creating a natural audit mechanism for overconfidence games. Probability is a calibrated bet (de Finetti 1931: the right fiction to operate with), not an objective fact — BS measures whether the bet is well-calibrated.

**Empirical benchmarks (GJP)**:

| Forecaster type | Brier score |
|---|---|
| Random (always 0.5) | ~0.25 |
| Average GJP volunteer | 0.25–0.30 |
| Superforecasters | 0.10–0.25 |
| Intelligence community analysts | ~0.30 |
| LLMs, o3 (2026) | ~0.14 |

Superforecasters outperformed IC analysts (with classified access) by ~30%. Superforecasters see "400 days out as accurately as regular forecasters see 100 days out" (Tetlock & Gardner 2015).

---

## Ensemble calibration tracker design

Each ensemble member maintains a running calibration record:

```
calibration_record[agent_id] = {
  predictions: [(predicted_p, observed_outcome), ...],
  running_brier: float,       # mean BS over all resolved predictions
  reliability: float,         # REL component
  resolution: float,          # RES component
  overconfidence_flag: bool   # true if p>0.7 predictions are right <55% of the time
}

procedure update_calibration(agent_id, predicted_p, observed_outcome):
  record = calibration_record[agent_id]
  record.predictions.append((predicted_p, observed_outcome))
  record.running_brier = mean([(f-o)**2 for (f,o) in record.predictions])
  record.reliability   = compute_REL(record.predictions)
  record.resolution    = compute_RES(record.predictions)
  if len(record.predictions) >= MIN_CALIBRATION_WINDOW:  # MIN = 3
    record.overconfidence_flag = detect_overconfidence(record.predictions)
  return record
```

**Re-weighting protocol**: Ensemble vote weight for agent i = softmax(−BS_i × β), where β = 2.0 (tunable by back-testing against resolved items). Agents with overconfidence_flag=True get weight halved until 5 subsequent calibration events resolve. This prevents a single confident-but-wrong agent from dominating the debate.

**Calibration discipline at era boundaries**: Standard Brier calibration assumes historical continuity and a valid reference class. At world-machine era transitions (MM-Dusk → DM-Day, DM-Day → LM-Dawn), the reference class collapses. Flag all calibration scores near these transitions as structurally unreliable; do not re-weight based on them. The tracker should carry a `regime` tag (clear / complicated / complex / chaotic, per Wave 0 schema) and suppress calibration-based re-weighting in the `complex` and `chaotic` regimes.

---

## Brier scoring for backward simulation scorecard

The PRD spike runs Northern Italy 1500→1600 CE. Each ensemble member assigns a probability to each item before the step runs; historical resolution provides ground truth. All 5 items resolve YES historically; the calibration test is whether the ensemble assigned sufficiently high probability to outcomes that actually occurred.

### 5-item scorecard

**1. Venice commercial decline**
*Question*: "With what probability will Venice's normalized share of Mediterranean trade volume decline by ≥20% between 1500 and 1600 CE?"
*Historical resolution*: YES (o=1). Vasco da Gama sea route + Ottoman conquest of Mamluk Egypt diverted Eastern trade flows; Venice's commercial pre-eminence ended during this century.
*Affected state variables*: `legibility_coverage` (Venetian node), `class_agency_delta` (Merchant↔Oligarchy), `fiat_progress_credibility` (Venetian narrative)

**2. Printing press diffusion**
*Question*: "With what probability will the number of European cities hosting active printing operations reach ≥200 by 1600 CE, up from ~50 cities circa 1500 CE?"
*Historical resolution*: YES (o=1). By 1600, ~270 European cities had active presses.
*Affected state variables*: `print_titles_per_capita`, `narrative_coherence`, `legibility_coverage` (information layer)

**3. Ottoman territorial expansion**
*Question*: "With what probability will the Ottoman Empire's effective territorial control expand by ≥30% (land area basis) between 1500 and 1600 CE?"
*Historical resolution*: YES (o=1). Suleiman the Magnificent (r. 1520–1566) added Hungary, Mesopotamia, much of North Africa.
*Affected state variables*: `class_agency_delta` (cross-polity), `regime` field for affected nodes

**4. Antwerp rise as financial center**
*Question*: "With what probability will Antwerp become the dominant north-western European financial center by 1560 CE, displacing Italian cities from that primary function?"
*Historical resolution*: YES (o=1). Antwerp Bourse founded 1531; dominant until the sacking of 1576.
*Affected state variables*: `legibility_coverage` (financial infrastructure), `push_fragmentation_count` (DM precursor nodes)

**5. Spanish silver shift via Genoa**
*Question*: "With what probability will Genoese banking networks assume primary management of New World silver flows to the Spanish crown — partially displacing Antwerp routes — by 1580 CE?"
*Historical resolution*: YES (o=1). After the Antwerp sacking 1576, Genoese asientos became the dominant instrument for Spanish crown finance.
*Affected state variables*: `legibility_coverage`, `class_agency_delta` (Merchant↔Monarch)

### Aggregation and pass/fail threshold

Ensemble Brier score = simple mean of per-member Brier scores per item.

**Per-item PASS**: ensemble assigns ≥60% probability to the correct historical outcome → BS ≤ 0.16 per item.

**Overall PASS**: ≥3 of 5 items at BS ≤ 0.16 (ensemble was "roughly right" per PRD spike criterion).

**Overall FAIL**: ≤2 items at BS ≤ 0.16 → the priors stack is not operationally honest; the causal graph is missing load-bearing mechanisms. Diagnostic: if Venice item fails (ensemble < 40%), the DAG is missing the trade-route disruption mechanism; if Ottoman item fails, the graph is missing eastward polity-pressure causal edges.

---

## Fox/hedgehog ensemble composition rule

**Definitions** (Tetlock EPJ 2005; matiswiki fox-hedgehog-distinction.md):

| Type | Cognitive style | Language markers | Forecasting outcome |
|---|---|---|---|
| Fox | Eclectic; multi-frame; provisional | "however," "but," "although"; probabilistic ranges | Calibrated; beats baselines; strong calibration and resolution |
| Hedgehog | One Big Idea; organizes world around single lens | "inevitable," "certainly"; narrative certainty | Confident; poor calibration; degrades at time horizons > 1 year |

Foxes beat hedgehogs on both calibration and resolution across 20 years of GJP/EPJ data. Hedgehog value in the ensemble: depth on a specific mechanism that the fox integrates but may underweight.

**Composition minimum** (per priority area):

| Priority area | Hedgehog specialization | Fox role |
|---|---|---|
| MM-Dusk | Turchin SDT cycles, Tainter complexity-collapse, Scott legibility | Integrates across MM mechanisms and DM precursors |
| DM-Day | Perez techno-economic phases, Geels MLP transitions | Integrates DM pluralism signals with MM zombie dynamics |
| LM-Dawn | Rao liveness canon (capture-resistance, SOC threshold) | Integrates LM signals with caution; marks outputs [EXTRAP] |

The LM-Dawn area must carry extra uncertainty; treat both fox and hedgehog outputs as provisional in `regime = chaotic-leaning` nodes.

**Fox-style prompt template**:
```
You are a Fox analyst integrating multiple historical frameworks.
For the proposed graph edit at step [YEAR CE]:

1. Draw on ≥3 distinct frameworks (e.g., trade economics, 
   demographic pressure, technology diffusion, political 
   fragmentation). Name each.
2. State the strongest argument AGAINST your initial assessment.
3. Assign probability: "I estimate [X]% chance that [OUTCOME], 
   integrating [framework A] and [framework B], tempered by 
   [framework C's counterargument]."
4. State uncertainty range: "[X-10]%–[X+10]%." Identify what 
   evidence would shift you toward each bound.

Your value is synthesis across frames, not depth in one.
```

**Hedgehog-style prompt template**:
```
You are a Hedgehog analyst applying [THEORY] to this proposed edit.
Your single organizing framework is: [INSERT THEORY AND ITS 
CORE MECHANISM].

1. Apply your framework mechanistically: given state variables 
   [LIST], what does [THEORY] predict for [OUTCOME]?
2. Assign probability from the theory's logic alone: "[X]% by 
   [THEORY], because [MECHANISM CHAIN]."
3. Flag ONE empirical fact that most challenges your theory's 
   prediction here. Do not resolve this tension — surface it 
   for the ensemble.

Your value is depth on your single mechanism; the fox will integrate.
```

---

## Active open-mindedness prompt patterns

AOM is empirically the most predictive single trait of superforecasters (GJP). For LLM ensemble members, it cannot emerge automatically — it must be enforced by prompt architecture. Three patterns:

**Pattern 1 — Pre-commitment adversarial list**:
```
Before assigning your probability for [OUTCOME]:
List the three strongest reasons this outcome might NOT happen,
even if you believe it will. Rate each: HIGH / MEDIUM / LOW 
credibility. After reviewing this list, state your updated 
probability. Required: your probability must shift by ≥5 
percentage points from your pre-list intuition, or explain why.
```

**Pattern 2 — Reference class anchor**:
```
Identify the reference class for [OUTCOME]: of all historical 
cases resembling the current setup (similar state variables, 
same era regime), what fraction resolved in this direction?
State the base rate FIRST. Then state inside-view adjustment 
as a second step. The base rate must appear in your final answer.
```

**Pattern 3 — Pre-mortem imagination**:
```
Imagine it is [YEAR+25 CE] and [OUTCOME] did NOT happen. What 
is the single most likely reason? Does this possible reason 
change your current probability? If so, adjust now and state 
the magnitude of the adjustment and why.
```

---

## Pre-mortem / red-team protocol

Red-team fires *before* any proposed edit is accepted into the graph. The red-team is always a different ensemble member from the proposer; fox-type preferred.

```
procedure pre_mortem_check(proposed_edit, proposer):

  # Step 1: Red team generates failure modes
  red_team_prompt = """
    PROPOSED EDIT: {proposed_edit}
    PROPOSER FRAMEWORK: {proposer.type} / {proposer.theory}
    CURRENT STATE VARIABLES: {state_var_snapshot}

    Enumerate ≥3 specific mechanisms by which this edit is wrong.
    Requirements:
    - Each mode must cite a specific state variable and its 
      miscalibration direction.
    - ≥1 mode must come from outside the proposer's framework.
    - Format: MODE_N: [mechanism] → [affected_var: direction]
    This is quality assurance, not debate.
  """
  failure_modes = red_team_agent.generate(red_team_prompt)

  # Step 2: Proposer rebuts each failure mode
  rebuttal_prompt = """
    Red team raised: {failure_modes}
    For each mode:
    (a) Provide evidence/argument against the failure mode, OR
    (b) Acknowledge it and state Δp reduction to your confidence.
  """
  rebuttals = proposer.generate(rebuttal_prompt)

  # Step 3: Decision
  accepted = count(rebuttals where (b) chosen)
  if accepted >= 2:
    REJECT edit; return to proposer for revision
  elif accepted == 1:
    APPROVE with uncertainty_flag on affected state variables;
    apply proposer's stated Δp reduction
  else:
    APPROVE edit

  # Step 4: Calibration update
  update_calibration(proposer.id,
                     proposed_p - delta_p,  # post-rebuttal confidence
                     resolved_outcome)       # recorded at next scorecard check
```

The failure-mode acceptance rate (accepted_modes / total_modes) is tracked per proposer as a secondary calibration signal. A proposer who accepts many failure modes is systematically overconfident at proposal time; increase their required adversarial pre-check frequency.

---

## Source index

**Sub-subagent reads (long content):**
- Tetlock & Gardner, *Superforecasting* (Crown 2015) + Mellers et al. 2014, 2015 GJP papers + Tetlock EPJ 2005 fox/hedgehog data → `notes/tetlock-superforecasting-book.md`

**Direct web fetches (short content):**
- Wikipedia, "Brier score" — formula, Murphy decomposition, worked examples → `notes/brier-score-wikipedia.md`
- AI Impacts, "Evidence on good forecasting practices from the GJP" — trait profile, team effects, AOM → `notes/gjp-aiimpacts-practices.md`

**Direct on-disk reads (short, matiswiki):**
- fox-hedgehog-distinction.md, heuristics-and-biases.md, calibrated-explanation.md, bayesian-statistics.md, probability-as-epistemology.md → `notes/matiswiki-sources.md`

**Direct on-disk reads (prime-radiant):**
- Wave 0 findings.md (state variable definitions, era phase table, transition mechanisms)
- 2026-04-27.md (Gap Analysis §4, spike scorecard)
- research/README.md, brief.md, Prime Radiant.md
