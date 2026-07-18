# Prophecy composer — prompt spec v0.1 (2026-07-18)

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
5. **Never** name-drop post-cutoff entities in hindcast runs; never write to the judge.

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
    "tolerance_bands": "…",
    "reflexivity_self_assessment": "…",
    "hearer": null
  }]
}
```

Slates go to the judge individually; survivors (≥0.5) are kept **unsynthesized** — the tournament
ranks, it does not merge.
