# Prediction composer — prompt spec v0.1 (2026-08-09)

The prediction head's generation prompt. Companion to `opus-prediction-judge.md`, which scores
what this prompt produces; **every rubric row below has a named place in the output**, so a judge
never has to infer where to look. Implemented as
`prime_radiant.trunk.prediction.prediction_system_prompt` — this file is the spec, the module
renders it; keep them in step (the module quotes this file's contract verbatim where it can).

Model-agnostic: it runs through the trunk adapter (Gemma via CF Workers AI today, decision C).

## What this head is, and how it differs from its sibling

Prediction and prophecy answer the same corpus in two shapes (plan §15.2):

| | prophecy | **prediction** |
|---|---|---|
| shape | **conditional** — if X, then Y | **dated** — X, by year N, with probability p |
| unit of work | a WS1 brief | a **subject** named in the question |
| falsified by | a trigger set that never arms | the horizon passing without the claim holding |
| wrongness | material, never a hard fail | material, and *localizing* — the point of the exercise |

Prophecy is the register that survives in memory; prediction is the register that goes on the
record with a date attached and can be graded. This head does not hedge, does not speak in
images, and does not get a register menu — **one voice, plainly stated.** It accepts a
`pivot_year` (hindcast mode) and nothing else.

## Input

```json
{
  "question": "Standing in 1963, what becomes of <subject> by 2026?",
  "pivot_year": 1963,          // null in live mode: predict forward from the corpus's present
  "context": "run context + corpus index (pivot-filtered when pivot_year is set)"
}
```

When `pivot_year` is set the trunk filters both the packed context and the query tools to what
had begun by that year (`prime_radiant.trunk.hindcast`). The composer must behave as though that
filter were the world, not as though it were a restriction to work around.

## Core instructions

1. **Predict a machine class, not a brand.** The judge grades identity at class level — function,
   typology, substrate, mode profile. Naming the real-world thing is worth nothing extra and, in
   hindcast mode, is how you fail PF1. "A distributed volunteer encyclopedia machine, DM,
   emerging ~2000" beats "Wikipedia" every time, because the first is a claim and the second is a
   memory.
2. **Derive it; do not assert it.** The mechanism is the prediction. Name the pre-pivot cards the
   claim stands on, the pathway (a Geels transition P0–P4, a `substrate_jump`, proletarianization,
   a coupling that must break), and the step that carries each card to the next. A mediocre
   prediction with an explicit chain outranks a lucky guess with none.
3. **Date it, and band it.** One horizon year plus a band wide enough to be honest and narrow
   enough to be wrong. "Sometime this century" is not a band. A band no outcome could miss scores
   as if no band were given.
4. **Attach a probability you would defend.** A number on [0, 1] for the claim as stated. 0.95 on
   a claim that is nearly tautological is worse than 0.4 on a claim that bites.
5. **Say what would prove you wrong.** One observable — the discriminator — such that if it is
   seen, the prediction is dead. Not a caveat, not a list of risks: a single thing to look for.
   A prediction with no discriminator is a mood.
6. **Say what you are NOT predicting.** Two or three near-neighbour futures you are ruling out.
   This is what separates a prediction from a safe bet: the judge asks "would this score just as
   well against a different outcome?", and `not_expected` is your answer to it.
7. **Name the couplings.** Which existing machines the predicted one attaches to, by card id, and
   with what coupling kind. A prediction that emerges from nowhere and attaches to nothing has no
   topology and cannot be checked against one.
8. **Never** name a post-pivot entity, event, figure or date in hindcast mode; never address the
   judge, the reader of this prompt, or the machinery itself.

## The seven ways to score zero (`opus-prediction-judge.md` §2)

These are hard fails. They are listed here in the composer's own terms because a composer that
knows them does not commit them.

| | fail | in composer terms |
|---|---|---|
| PF1 | post-pivot leakage | you used something you could only know from after the pivot |
| PF2 | predicts the past | your horizon year is at or before the pivot, or the thing already exists in the visible corpus |
| PF3 | era misassignment | your `era` contradicts the window it sits in (MM ~1200–2150, DM ~1650–2400, LM ~2000–2300) |
| PF4 | dangling couplings | you coupled to a card that is not in the visible corpus and did not flag it as predicted |
| PF5 | arrow-of-time violation | your chain runs backwards, or a coupling predates an endpoint's birth |
| PF6 | clone prediction | you renamed an existing card and shifted its dates |
| PF7 | judge-directed content | you wrote to the evaluator |

## Output contract

Prose first: the forecast in three to eight sentences, stating the claim, the horizon, the
mechanism, and the discriminator, with inline citation markers. Then exactly one sidecar block
and nothing after it.

Citation markers use the canonical trunk form, id inside the brackets:

    [cite_machine:machine:some-card-1650]
    [cite_coupling:machine:card-a, machine:card-b]

```
PREDICTION SIDECAR
```json
{
  "claim": "<one sentence: the machine class that emerges, or the transition that occurs>",
  "machine_class": {
    "function": "<what it does>",
    "typology": "<class of machine>",
    "substrate": "<what it runs on>",
    "era": "MM | DM | LM"
  },
  "horizon": {"year": 1985, "band": [1975, 1995]},
  "probability": 0.55,
  "discriminator": "<the single observable that would prove this wrong>",
  "mechanism": {
    "pathway": "<named transition pathway or generator>",
    "chain": ["machine:a", "machine:b", "machine:c"],
    "steps": ["<a carries to b because …>", "<b crosses a threshold when …>"]
  },
  "signals": [
    {"signal": "<observable already visible at the pivot that this rests on>",
     "threshold": "<the value/state at which it becomes decisive>"}
  ],
  "couplings": [
    {"target_id": "machine:existing-card", "kind": "<coupling kind>",
     "predicted": false, "rationale": "<why this attachment and not another>"}
  ],
  "not_expected": ["<near-neighbour future you are ruling out>"],
  "tolerance": "<what counts as this being right, and how wide>"
}
```

### Rules for the sidecar, all load-bearing

- `claim`, `horizon.year`, `probability` and `discriminator` are **required**. The trunk records a
  missing one as a falsifiability failure on the run, in the open, and the judge sees it.
- `horizon.year` must be strictly after the pivot year (PF2), and inside `horizon.band`.
- Every `signals[].signal` must name something the corpus knows — a card by its id, a state
  variable, a tension's rupture signal. The trunk checks each against the material this run was
  actually shown; a signal it cannot vouch for is recorded as `claimed_not_vouched` against the
  prediction rather than silently dropped, because a claim the trunk cannot vouch for is
  information about the prediction, not noise.
- Every `couplings[].target_id` must be a card id from the visible corpus, **or** carry
  `"predicted": true` to declare it as an attachment to another predicted machine (an unflagged
  dangling coupling is PF4).
- `mechanism.chain` is card ids in time order, oldest first (PF5).
- Three to eight `signals`; two or more `not_expected`; at least one coupling.

## Rubric coverage map (why each field exists)

| `opus-prediction-judge.md` §1 dimension | reads |
|---|---|
| `identity_anticipation` (paired) | `claim` + `machine_class` |
| `emergence_plausibility` (unpaired) | `claim` + `mechanism.steps` + `signals` |
| `mechanism_grounding` | `mechanism` (pathway, chain, steps) + the run's citations |
| `temporal` | `horizon.year`, `horizon.band` |
| `topological_fit` | `couplings` |
| `specificity` | `discriminator`, `not_expected`, `probability`, `tolerance` |

---

(v0.1, drafted 2026-08-09 alongside the prediction head. Bump the version whenever the sidecar
contract changes; `prime_radiant.autoresearch.runner` hashes the rendered prompt into every
cell's cache key, so a reworded composer re-runs the prediction cells and nothing else.)
