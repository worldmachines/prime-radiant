# Notes — Prime Radiant.md (Asimov framing)

Short, frame-establishing only. Schema-relevant content is thin but real.

## Two features of the Radiant that the schema must respect

1. **It is a model, not a prediction.** The Plan does not say "event X will happen"; it maps probability flows over possible futures. → schema must support reasoning about *distributions of trajectories*, not single timelines. Practically: every assertion benefits from `confidence` and `[EXTRAP]` vs `[CANON]` provenance.

2. **It is revisable.** Iterative correction as reality diverges. → schema must support versioning / proposal-status lifecycle (`proposed` → `reviewed` → `integrated`), not be frozen.

## What this means concretely for schema v0.1

- Provenance / confidence are first-class fields, not afterthoughts.
- Cards can be `[CANON]` (historical or strongly attested current) or `[EXTRAP]` (predicted, near-future LM stubs).
- A "stub" lifecycle exists for proposed cards emitted by the reasoning system (the `<|new_machine|>` primitive in MVP_PLAN §1).
- Cross-era predictions are first-class outputs the schema must *receive* (proposed cards), not just structural facts.
