# Notes — RESEARCH_AUDIT_BRIEF.md (live spec)

Most schema-relevant of all the Step 1 context files. The brief was written to audit research coverage, so it states *what the schema must support* in fairly load-bearing language. I am explicitly told (Step 3 forbidden list) that this brief is **not** an Appendix-A-style prescription — but the §§2–4, 6 are flagged as load-bearing by the synthesis brief, so I treat them as **schema-requirement statements**, not as a finished schema spec.

The brief itself says: "every entity, field, enum, and constraint in Machine Card v0.1 must be derived from the research you read in Step 2." Step 1 sources establish *requirements*; Step 2 sources provide the *vocabulary*. I'll mine RESEARCH_AUDIT for requirements only.

## What the schema is for (§0–§1)

- **Cross-era prediction** — the primary capability. MM cards → predict DM emergences; DM → predict LM.
- **Phase-overlap modeling** — MM-Dusk persists into LM-Dawn; cards encode cross-era interactions.
- **Phase-indexed snapshot trajectories** within a Machine + **cross-Machine lineage links** when typology shifts.
- **Multi-view embeddings** — semantic + state-fingerprint + graph-topological.

| Aspect | Requirement |
|---|---|
| Primary validation | cross-era prediction across MM→DM, DM→LM |
| Card representation | phase-indexed snapshot trajectories within a Machine + lineage links across typology shifts |
| Embedding | multi-view: semantic + state-fingerprint + graph-topological |
| Train/test split | era × phase × time-window, with explicit overlap |
| Reasoning primitives | 6 original + new `<\|trace\|>` for cross-phase / cross-era transition traces |
| Validation scorecard | within-era backward sim + cross-era prediction + cross-phase trace-correctness |

## §2 — cross-era reality (schema must encode this)

- **Every LM card must have couplings to still-active MM (and DM) machines.** DM also couples back to MM.
- **Coupling type must encode era/phase relation**, not just functional kind. Proposed 5-element enum (the brief explicitly says I should still derive this from Step 2 research):
  - `zombie_dependency` — newer Machine relies on older that no longer reproduces its conditions (Arrighi pattern)
  - `adapted_inheritance` — older Machine modified to serve newer era
  - `hostile_inheritance` — older Machine actively opposes newer era's logic
  - `parasitic_extraction` — newer Machine extracts without sustaining
  - `substrate_provision` — older provides infrastructure the newer takes for granted
- Calendar year in 2026 contains machines in different phases simultaneously.

The 5-element enum is presented as proposed; my schema must derive coupling kinds from research (Bryant Path types, Castells Flows, Latour translations, plus 01-ontology/cross-era-coupling-typology and 09-atlas which presumably enumerates them).

## §3 — snapshot vs lineage discrimination

- **§3.1 Quantitative evolution** within stable typology → **multiple phase-snapshots within one Machine card**: `phase_snapshots: dict[(era, phase, year_range), MachineState]` with per-phase state variables, throughputs, coupling-strength, regime, gravitational_type.

- **§3.2 Structural evolution** when typology breaks → **new Machine card with `identity_lineage_id` pointing back** and `succession_type ∈ {evolution | substitution | adaptation | hostile_takeover}` on the lineage edge.

- **§3.3 Discrimination rule**: same Machine across snapshots **iff** typed schema fields (input/output categories, substrate set, machine_type, coupling typology) remain identifiable through human reading. Once structural typing breaks, spawn new card with lineage link.

- **§3.4 JSC example**: three cards (Mercantile / Industrial / Platform) linked by lineage, each with own snapshot trajectory.

## §4 — multi-view embeddings (informs which fields must exist)

- `semantic_emb` (768d, gemma3 over `description`)
- `state_emb` (~50d, normalized + concatenated 23 Wave 0 state variables + phase one-hot + (opt) substrate one-hot)
- `graph_emb` (~64d, node2vec over coupling graph)

The `state_emb` is the load-bearing novel piece. → schema must guarantee:
- All 23 Wave 0 state variables are present and **typed** (with normalization rule per variable).
- Phase as enum is normalizable to one-hot.
- Substrate as enum is normalizable to one-hot.

## §6 — clarification axes (the "working spec")

### §6.1 Card granularity — classes-first

- Cards are **classes by default** ("joint-stock company", "central bank").
- Named instances attach via `notable_instances: list[InstanceRef]`.
- Singularly load-bearing instances (Wikipedia) get their own card.
- 200–500 cards, not committed to 360.

### §6.2 Card adaptation — snapshots within stable typology + lineage across breaks

(Same as §3.) Both cross-phase-within-card and cross-card-across-lineage are training-signal modes.

### §6.3 Cross-WM coupling — cards declare structure; simulator handles dynamics

- Cards declare cross-era couplings explicitly with the 5-element typology + `temporal_window: (year_from, year_to)`.
- Cards are **NOT era-local**.

### §6.4 What "predict" means — four task modes

| Task | Mode | Purpose |
|---|---|---|
| (a) Generate stubs | Primary | Given MM cards, emit `<\|new_machine\|>` stubs for likely DM emergences |
| (b) Score plausibility | Primary eval | Given a candidate card, score 0–1 |
| (c) Classify era/phase | Sub-eval | Given an unlabeled card with state vars, predict era/phase |
| (d) Predict transition timing | Sub-eval | Given an MM-Day machine, predict when it enters Dusk and what DM successor |

→ Schema must support stubs at *partial* specification, so (a) can emit valid-but-incomplete cards.

### §6.5 Other axes

- **Confidence and provenance** — every field needs `confidence: float ∈ [0,1]` and `source: list[str]`; `[EXTRAP]` fields must have a traceable extrapolation chain.
- **Counterfactual / adversarial cards** — open design question for adversarial negatives in task (b).
- **Stub-validity gradient** — minimum required fields for a valid stub: `id, name, parent_machine, phase_in_parent, ≥1 coupling to existing card, ≥1 state_variable`. Everything else optional + `[STUB]` flag + lifecycle (proposed → reviewed → integrated).
- **Place under classes-first** — Massey's `local_time_rate` suggests Place still matters operationally; need place-machine containment story.

## §7 — research gaps (8 hypotheses the audit was supposed to answer; relevant to me as the schema synthesizer because they identify where the schema design will face under-specified research)

1. Cross-era coupling typology under-specified
2. Machine-substitution lineage mechanism thin
3. Cross-era prediction examples missing
4. Phase overlap formal treatment missing
5. State-variable orthogonality / embedding-readiness
6. DM atlas coverage thin
7. Identity-preserving vs identity-breaking transitions
8. "Substrate jump" as cross-era pathway type

→ When I encounter these in Step 2 research, I should mark them as "design-time decision points" rather than expecting research to dictate.

## Glossary cribbed from Appendix B

- **MM / DM / LM** — Modernity / Divergence / Liveness Machine
- **Phase** — dawn / day / dusk
- **Snapshot** — state at single (era, phase, year-range) tuple
- **Lineage** — directed link between distinct Machines sharing legal/conceptual identity across typology break
- **Typology** — the typed-schema-category-set (input/output/substrate/machine_type/coupling typology); discrimination axis for snapshot-vs-lineage
- **Trace** — sequence of phase-snapshots (within a Machine) or lineage-linked Machines (across structural shifts), forming path through state-emb space
- **state_emb** — vector embedding from typed state variables at a phase-snapshot

## Net schema requirements extracted from this brief

| Requirement | Section |
|---|---|
| Machine entity with class/instance distinction | §6.1 |
| Phase-snapshot trajectory within a Machine | §3.1, §6.2 |
| Lineage edge with `succession_type` enum | §3.2, §6.2 |
| 5-element cross-era coupling typology (or research-derived equivalent) | §2, §6.3 |
| 23 state variables typed for vector use | §4 |
| Field-level `confidence` + `source` provenance | §6.5 |
| Stub-validity gradient with minimum required field set | §6.5 |
| Lifecycle status enum on cards | §6.5 |
| Place entity with `local_time_rate` and machine-containment | §6.5 |
