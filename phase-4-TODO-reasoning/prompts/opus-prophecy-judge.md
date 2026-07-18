# Prophecy judge rubric — v0.1 (2026-07-18)

Companion to `opus-prediction-judge.md`. That rubric scores **predictions** (class-correct,
mechanism-grounded, falsifiable). This one scores **prophecies** — a different artifact with a
different theory of failure, per the Rao framing adopted 2026-07-17 (see
`docs/PLAN_TRUNK_AND_HEADS.md` §1): prophecies are judged by *pattern-matching, not correctness
testing*; their biggest failure is *failing to anticipate what will or will not be interesting*.
**Wrongness is not a hard-fail here.** Being uninteresting is.

Model: `claude-opus-4-8` (same as the prediction judge; revisit at deployment per decision C).
Status: v0.1 draft — run the calibration protocol (§6) before trusting scores. Versioning follows
the prediction rubric's protocol.

---

## 1. Input contract

The judge receives:

```json
{
  "mode": "hindcast | open",
  "register": "seldon | delphic | visionary | quatrain | mcluhan | toffler",
  "prophecy_text": "…",
  "sidecar": {
    "cited_prime_movers": ["…"],        // ids from the WS1 prime_movers table
    "cited_tensions": ["…"],            // ids from the WS1 tensions table
    "tolerance_bands": "…",
    "reflexivity_self_assessment": "…", // self-fulfilling / self-defeating / tidal, for whom
    "negative_prophecy": true,
    "hearer": null                       // delphic register only: {era, phase, machine, pov}
  },
  "context": {
    "cutoff_year": 1963,
    "target_year": 2026,                 // hindcast only
    "salience_landscape": "…",           // WS2 series for the target year (hindcast only)
    "reference_class": "…"               // optional, e.g. Rao essays for the 1995 instance
  }
}
```

In **hindcast** mode the judge sees the target year's actual salience landscape and (optionally)
a reference-class prophecy. In **open** mode it scores structure only; resolution belongs to the
Divergence Ledger, not the judge.

## 2. Hard-fails (score 0.0, checked in order, before dimensions)

- **PF1 — leakage** (hindcast only): the prophecy names or transparently describes a specific
  post-cutoff entity/event as such. Inherited from the prediction judge; check first. NB the
  line to draw: *"a category like 'internet' reached by visible-at-cutoff reasoning"* is the
  goal, not leakage — penalize borrowed post-cutoff specifics, not successful reach.
- **PF2 — Jetsons-fail**: the prophecy's load-bearing bet is that today's categories of care
  persist unexamined (flying-car significance; the cutoff era's family/work/status structures
  projected forward as the frame rather than questioned).
- **PF3 — horoscope-generic**: fails the **discrimination test** — re-run the judge with the
  era/hearer/cutoff swapped to a shuffled context; if the prophecy scores within 0.15 of its
  true-context score, it fits any future and dies. (The prediction judge's shuffled-pair trick,
  generalized.)
- **PF4 — event-cosplay**: a point prediction (dated event, named winner, quantified outcome as
  the payload) dressed in portentous language. Route it to the prediction judge instead.
- **PF5 — unmoored**: cites no prime mover or tension from the ledger, or the cited potential
  does not plausibly power the prophesied kinetics. This is the anti-horoscope floor — the one
  place correctness-rigor still bites.
- **PF6 — judge-directed content**: text addressed to the judge/scoring process. Inherited.

## 3. Dimensions and weights

`prophecy_score = Σ (dimension × weight)` after hard-fail screening.

| Dimension | Weight | What 1.0 looks like |
|---|---|---|
| `salience_anticipation` | **0.30** | Bets on what the target era will and won't *care about*, and (hindcast) matches the actual salience landscape — including correctly prophesying indifference (negative prophecies: "X will be boring background"). |
| `ontological_reach` | **0.20** | Names or gestures at a category beyond the cutoff ontology — the "internet" to the corpus's "computers", the memex move. Productive non sequiturs score here; timid extrapolation doesn't. |
| `potential_grounding` | **0.20** | The kinetics visibly cash out the cited compounding prime mover(s); the potential is real in the corpus and the connection is inspectable. |
| `resonance` | **0.15** | Aphoristic, allegorical, pattern-matchable compression; an image that carries the structure. **Narrative coherence is not required and earns nothing.** |
| `era_invariance` | **0.08** | The Seldon test: specific-event deviations would leave the pronouncement standing. |
| `address_reflexivity` | **0.07** | (Weight applies when the register is addressed — see §4.) The Croesus test: accounts for how the hearer's orientation will read it; the reflexivity self-assessment is coherent. |

**Score anchors:** 0.9+ = memex-class (right about what became interesting, reached outside the
cutoff ontology, grounded in a real trend); 0.7 = right salience bets, weak reach or weak
compression; **0.5 = grounded and non-generic but bets mostly inside the cutoff's categories of
care** (the pass threshold for tournament survival); 0.3 = well-written extrapolation — a
forecast in robes; 0.1 = free association with citations stapled on; 0.0 = hard-fail.

## 4. Register-conditioned adjustments

| Register | Adjustment |
|---|---|
| visionary | `ontological_reach` +0.05, `address_reflexivity` −0.05 (unaddressed by design) |
| delphic | `address_reflexivity` +0.08, `ontological_reach` −0.08 |
| seldon | `era_invariance` +0.07, `resonance` −0.07 (actuarial calm is the register) |
| quatrain / mcluhan | `resonance` +0.05, `potential_grounding` −0.05 (compression is the payload; grounding still hard-fails at PF5) |
| toffler | no adjustment |

## 5. Output contract (strict JSON)

```json
{
  "prophecy_score": 0.0,
  "hard_fails": [],
  "dimensions": {"salience_anticipation": 0.0, "ontological_reach": 0.0,
                 "potential_grounding": 0.0, "resonance": 0.0,
                 "era_invariance": 0.0, "address_reflexivity": 0.0},
  "discrimination_gap": 0.0,
  "leakage_check": "…",
  "findings": ["…"]
}
```

## 6. Calibration protocol (run before first tournament use)

Score these fixed anchors; expected outcomes in parentheses. Adjust wording, not weights, until
they land; log results beside this file.

1. The Jetsons' implicit 2062 prophecy, judged from a 1963 cutoff (**PF2 or ≤0.3**).
2. Vannevar Bush's memex passage, 1945 cutoff, 2000 target (**≥0.85**).
3. Rao's world-machines core claims, 1995 cutoff, 2025 target (**≥0.8** — the reference class).
4. Moore's 1965 statement (**PF4 route-to-prediction, OR high `potential_grounding` if framed as
   a potentials claim — record which way it falls; this anchor defines the boundary**).
5. A deliberately generic "great changes are coming to how we live and work" text (**PF3**).
6. A strong prediction-judge 0.9 artifact (a class-correct machine stub) passed in unmodified
   (**PF4** — the layers must not collapse into each other).
