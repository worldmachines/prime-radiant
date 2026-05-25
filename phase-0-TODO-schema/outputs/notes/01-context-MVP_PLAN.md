# Notes — MVP_PLAN.md (TL;DR, §1, §3, §4, §5)

Skipped §2 (MVP Phase 0) per brief — that contains the prescribed schema sketch I must not see.

## TL;DR points relevant to schema

1. Prime Radiant is a **cross-era prediction simulator**; Venice 1500→1600 is demoted to a worked example, not the validation target.
2. **"Thinking with Machine Primitives"** — the Machine Card (a *class* of civilizational machine, with phase-snapshot trajectories) is the minimal unit of thought. The LLM cites and composes cards inline.
3. New `<\|trace\|>` primitive carries cross-phase / cross-era transition reasoning.
4. Multi-view embeddings: semantic + state + graph. State_emb is deterministic from 23 Wave 0 state vars + phase one-hot.
5. **200–500 Machine Cards**, classes-first (JSC as class; VOC/BlackRock as `notable_instances`), with phase-indexed snapshot trajectories within cards and lineage links (`identity_lineage_id` + `succession_type`) when typology breaks.

## §1 — primitive grammar (the schema must materialize the *targets* of these tokens)

| Token | What it cites — schema must support this lookup |
|---|---|
| `<\|machine\|>CARD-ID` | a Machine card; `id` field must exist |
| `<\|coupling\|>SRC→DST:KIND` | a Coupling relation; `kind` enum must exist |
| `<\|signal\|>METRIC@CARD-ID:VALUE` | a Signal field on a card; signals must be named + measurable |
| `<\|stress\|>KIND@CARD-ID` | a Stress kind; enum needed |
| `<\|transition\|>SRC→DST@YEAR` | a regime change between machines |
| `<\|trace\|>CARD-ID:phase1@year1→phase2@year2→...` | phase trajectory; predicts next snapshot or next-in-lineage successor |
| `<\|new_machine\|>{...JSON...}` | a stub card; must match `MachineCard` stub-validity subset |

→ Schema design implication: each of these primitives must correspond to a recoverable structural element in the schema. In particular:
- `<\|signal\|>` requires Signal as an entity (or first-class field) with metric name + value
- `<\|stress\|>` requires Stress as an entity (or first-class field) on a card
- `<\|transition\|>` requires Transition as a relation (or a phase-trajectory event)

## §3 — tech stack (informs schema only insofar as)

- Pydantic v2 as the schema implementation language (eventual; my deliverable is markdown)
- DuckDB + VSS storage, three HNSW indices (one per embedding view)
- Schema must export to JSON-schema (for card-gen prompt)

## §4 — what's deferred (helps me scope the schema's job)

- ROLAND-style snapshot GNN — deferred to Phase 4.5 (the snapshot trajectory data feeds this eventually)
- Full SFT/RL/RFT on primitive grammar — needs cold-start traces
- Backward simulation (1500→1600 Italy) — demoted to worked example
- Real primitive tokens added to Gemma's tokenizer — deferred

→ Schema does NOT need to:
- Support trained dynamics; only typed state for downstream embedding
- Encode tokenizer details
- Pre-bake validation scorecard mechanics

## §5 — concrete risks

1. **Schema instability** — Phase 0 ends with *three* hand-validated worked cards, not one.
2. **Card-gen LLM hallucinating couplings** — two-pass generation; cross-era couplings audited specifically (every LM card ≥3 to MM/DM).
3. **Embedding-space disagreement** — state_emb must pass era purity in clustering. If not, state-variable normalization needs rework.
4. **Reasoning model drift from primitive grammar** — fallback to 3 core tags (`<\|machine\|>`, `<\|trace\|>`, `<\|new_machine\|>`).
5. **Classes-vs-instances granularity wrong** — start with ~60 classes + ~20 instances.
6. **Phase-snapshot generation expensive** — snapshots sparse (phase boundaries + 1 mid-phase point); 2–4 snapshots per card by default.
7. **Cross-era coupling graph too dense** — per-card upper bound `≤8` cross_era couplings + edge-pruning.
8. **Multi-embedding overhead / overfit** — start blended uniform; tune later.
9. **Cost overrun** — Sonnet rates; switch to Haiku if balloons.

→ Schema implications from §5:
- Snapshot count per card: typically 2–4
- Cross-era couplings: upper bound ~8 per card; LM cards ≥3 to MM/DM (mandatory)
- State variable normalization rule must produce era-pure clusters → state vars need explicit normalization ranges/methods

## Net additional schema requirements from MVP_PLAN

| Requirement | Source |
|---|---|
| Stub-validity subset (`<\|new_machine\|>` payload spec) | §1 |
| Signal as first-class structural element | §1 primitive table |
| Stress as first-class structural element | §1 primitive table |
| Transition between snapshots (within card) and between cards (lineage) | §1 + §3 |
| 2–4 phase-snapshots per card typical | §5.6 |
| LM cards must have ≥3 couplings to MM/DM | §5.2 |
| Cross-era coupling cap ≤8 per card | §5.7 |
| Three worked-example cards as the Phase 0 close gate | §5.1 |
