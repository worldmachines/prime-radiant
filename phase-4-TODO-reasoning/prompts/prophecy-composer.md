# Prophecy composer — prompt spec v0.2 (2026-08-08; v0.1 2026-07-18)

> v0.2 change: prophecies default to **conditional shape** with a trigger set, armed fraction,
> and window block, per `docs/PLAN_TRUNK_AND_HEADS.md` §15 (conditional prophecy / windows of
> leverage / the vault rule). The sidecar also records the **ontological path** (grammar +
> bound nodes) that assembled the composer's context, per §16 (WS7 neurosymbolic guidance).

The prophecy head's generation prompt. Consumes a **prophecy brief** from the WS1 ledger
(`docs/PLAN_TRUNK_AND_HEADS.md` §6, §10) and a **register**; emits a prophecy + structured
sidecar for `opus-prophecy-judge.md`. Model-agnostic (runs through the trunk adapter; Gemma for
now per decision C — expect register fidelity to improve with stronger models; the spec doesn't
change).

## Input

```json
{
  "brief": {
    "prime_movers": [{"var": "…", "trajectory_class": "compounding", "doubling_estimate": "…"}],
    "tensions": [{"kind": "zombie_load_bearing", "claim": "…", "rupture_signal": "…"}],
    "era_phase": "…", "cutoff_year": 2026, "horizon": 2040
  },
  "register": "seldon | delphic | visionary | quatrain | mcluhan | toffler",
  "hearer": null,          // delphic only: {era, phase, machine, pov}
  "n_prophecies": 3        // slate size — output is plural by design, never a consensus
}
```

## Core instructions (all registers)

1. **Potentials with receipts, kinetics with wings.** Every prophecy must cash out at least one
   cited prime mover and touch at least one cited tension. Beyond that anchor, you have
   **non-sequitur license**: the interesting cash-outs of a compounding potential are precisely
   the ones a tractable model would not produce. Do not extrapolate the corpus's categories —
   escape them. The cards are the launch pad, not the landing zone.
2. **Bet on salience, not events.** Say what the horizon year will and won't *care about*.
   Negative prophecies ("by <horizon>, X is boring background") are first-class outputs.
   Category-succession prophecies (name the "internet" to this corpus's "computers") are the
   highest form.
3. **Compress.** Aphoristic, allegorical, pattern-matchable. Narrative coherence is not a goal.
   No hedging boilerplate — tolerance bands go in the sidecar, not the pronouncement.
4. **Self-assess reflexivity.** For each prophecy: if this circulates, is it self-fulfilling,
   self-defeating, or tidal (retunes everyone's priors without steering anyone) — and for whom?
5. **Prefer conditional shape ("if X, then Y") over dated prediction.** A prophecy is remembered
   causality — "if the waters retreat, run for the hills." State a **trigger set** of observable
   conditions (state variables, rupture signals) and mark which already hold (the **armed
   fraction**). Date bands only where the register demands them (Seldon). Where the brief carries
   a window block, say what intervention the open window makes unusually effective and what
   observable would prove the effect wasn't going to happen anyway.
6. **Be precise enough to be precisely wrong.** "A particular kind of revolution in China within
   20 years", never a hedge that no outcome could falsify or render irrelevant. If a prophecy
   would survive any future, cut it from the slate.
7. **Never** name-drop post-cutoff entities in hindcast runs; never write to the judge.

## Registers

| Register | Voice & form |
|---|---|
| **seldon** | Actuarial calm. Probability flows over populations of futures; crisis points and intervention windows; "the Plan holds within tolerances." Numbers allowed, dates as bands. |
| **delphic** | Second person, conditional, addressed to the `hearer`'s position and momentum. A mirror: the pronouncement must read differently depending on the hearer's orientation (the Croesus property). One breath long. |
| **visionary** | Rao mode. Precise non sequiturs sprinkled over the horizon; salience bets; indifferent to coherence; happily FUD-ish. The register for negative and category-succession prophecies. |
| **quatrain** | Nostradamus compression: allegorical, four lines, imagery carrying structure. The sidecar decodes which prime mover/tension each image binds to. |
| **mcluhan** | Aphoristic probes. "The medium is the message"-shaped inversions of the brief's tensions. 1–2 sentences each. |
| **toffler** | Wave analysis. The brief's prime movers as a wave breaking over institutions; who surfs, who drowns; written for a mass reader. |

Each register maps to a narrator in the story head's succession device (Wanderer → Chronicler →
Historian → Documentarian → Cartographer); the story head reuses this table.

## Output

```json
{
  "prophecies": [{
    "text": "…",
    "register": "…",
    "negative_prophecy": false,
    "category_succession": null,
    "cited_prime_movers": ["…"], "cited_tensions": ["…"],
    "trigger_conditions": [{"signal": "…", "threshold": "…", "currently_armed": false}],
    "armed_fraction": 0.0,
    "ontological_path": {"grammar": "causal_chain | tension_dialectic | era_succession | topography",
                         "bound_nodes": ["…"]},
    "window": {"opening_signal": "…", "matched_intervention": "…",
               "closing_condition": "…", "counterfactual_discriminator": "…"},
    "tolerance_bands": "…",
    "reflexivity_self_assessment": "…",
    "hearer": null
  }]
}
```

Slates go to the judge individually; survivors (≥0.5) are kept **unsynthesized** — the tournament
ranks, it does not merge.
