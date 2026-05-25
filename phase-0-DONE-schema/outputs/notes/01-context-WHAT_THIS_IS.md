# Notes — WHAT_THIS_IS.md (project vision)

**Scope-establishing for the schema, not shape-prescribing.** Excerpts that constrain what the schema is *for*:

## What the schema must support

- **Machines** in a strict sense: "inputs, outputs, constraints, signals, stable couplings to other machines, characteristic failure modes, and phase lifecycles."
- The active count: ~200–500 distinct civilizational machines at any moment.
- Most are inherited from earlier eras (so the schema must model lineage and persistence across eras).

## The three world-machine eras (Rao framing)

- **Modernity Machine (MM)** ~1200–2150 — legibility, fiat progress, bureaucratic states, mass institutions. In Dusk.
- **Divergence Machine (DM)** ~1650–2400 — pluralism, push, distributed info, network-effect capture. In Day.
- **Liveness Machine (LM)** ~2000–2300 [EXTRAP] — self-organized criticality, embodied AI cohabitation, post-capture forms. In early Dawn.

**Crucial: eras overlap.** In 2026 you simultaneously see MM-Dusk + DM-Day + LM-Dawn machines coexisting. The schema cannot treat eras as sequential; it must support cross-era couplings.

## The prediction task (= the schema's reason to exist)

The system must "predict which new machines will emerge from the current substrate." Concretely:

1. Train on MM machines → predict the DM machines that historically emerged from MM substrate.
2. Apply forward: given DM machines now in Day, predict LM machines in Dawn; given MM machines in Dusk, predict their successors.
3. Diagnostic mode: classify a current machine's era/phase, whether zombie, whether about to transition.

→ The schema must encode **state variables, phase trajectories, couplings, and lineage** in a form that supports prediction across eras.

## Falsifiability commitments

- Predictions are checkable retrospectively: "did the predicted class emerge?"
- Predictions are falsifiable prospectively: "predicted machine should appear within tolerance window with characteristic couplings."
- Unit of prediction is institutional (a class of machine), not event-level.

## Real failure modes (force schema choices)

- **Card granularity wrong** — classes-first may obscure; instance-first explodes. The schema must hold both (class card + named instances).
- **Model learns shallow features** — era detectable from year ranges rather than typed state vars. → State variables must be typologically rich enough to *identify era without dates*.
- **MM→DM training may not generalize to DM→LM** — schema must not bake in MM-specific abstractions.

## Schema implications (extracted)

| Inferred requirement | Source |
|---|---|
| Entity: Machine (with phase lifecycle) | §"core idea" |
| Entity: phase-trajectory representation | §"core idea" + §"prediction" |
| Relation: cross-era coupling (esp. inheritance) | §"three eras", §"the future grows out of the past" |
| Relation: lineage / succession (MM→DM emergence) | §"training move" |
| Attribute: era ∈ {MM, DM, LM} | §"three eras" |
| Attribute: phase ∈ {Dawn, Day, Dusk} | §"three eras" |
| Attribute: zombie flag (still running but not reproducing conditions) | §"diagnostic instrument" |
| Distinction: class card vs notable instances | §"card granularity may turn out wrong" |
| Distinction: canon vs extrapolation (LM is largely [EXTRAP]) | §"three eras" + the "honest part" |
