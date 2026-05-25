# Notes — research/07-foresight-methodology/brander-deep-future/findings.md

## Source

`research/07-foresight-methodology/brander-deep-future/findings.md` — composed 2026-05-23 from Brander newsletter + Strategy in Four Worlds + scenario-planning / cross-impact / TAIDA / thing-from-the-future notes, plus delegated reads of Stewart Brand *Clock of the Long Now*, Snowden/Boone Cynefin (HBR 2007), and Schwartz *Art of the Long View*. Operationalizes the canonical Brander/Wack/Schwartz 7-stage pipeline as a per-25yr-step procedure that reads and writes the Bryant + Wave 0 schema.

## Entities the schema must represent

- **FocalQuestion**: per-step framing artifact (question, scope, horizon=25yr).
- **Force** (STEEPED): `{category: S|T|E|E|P|E|D, signal_source: machine_id | state_variable_name, direction: rising|falling|stable, intensity: float [0,1]}` — output of Stage 2 scanning.
- **PivotPoint**: `{fast_machine_id, slow_machine_id, stress: float}` — pace-layer mismatch nodes from Stage 3.
- **CIA matrix**: NxN[float] conditional-probability influence matrix over the force catalog.
- **Scenario** (quadrant stub): `{quadrant: (x_hi|x_lo, y_hi|y_lo), archetype_hint: Dator-archetype, state_sketch: dict[wave0_var, direction]}`.
- **DevelopedScenario**: `{quadrant, archetype, graph_diff: list[EditOp], narrative_summary: str, state_variable_trajectory: dict}`.
- **EditOp**: graph diff operation (proposed by LLM edit agent).
- **Signpost**: `{scenario_id, indicator_machine_id | wave0_var, threshold: str, direction: rising|falling, predicted_probability: float [0,1]}`.
- **Strategy** and **ContingencyPlan**: `{description, works_in: list[quadrant]}` and `{description, trigger_signpost_id}`.
- **CalibrationRecord**: Brier update per ensemble member at each tick (cross-references Tetlock).
- **TAIDA cycle artifact**: implicit; each TAIDA phase maps to one Brander stage.

## Relations the schema must encode

- **Per-tick pipeline edges**: 7 stages chained Stage1→…→Stage7→Stage1' (cyclic). The schema's per-snapshot artifacts must persist long enough to be re-read on next tick — Stage 6 signposts become Stage 2 scan targets at T+1.
- **Force → graph signal**: each Force points at either a `machine_id` or a Wave 0 `state_variable_name`. Forces are not first-class graph nodes but are *derived* per-tick from current graph state.
- **PivotPoint → (fast_machine, slow_machine)**: relation across pace-layer boundary; carries a `stress` scalar.
- **Scenario → graph_diff (list[EditOp])**: a scenario is a proposed *branch* of the graph; not committed until Stage 5 + Ritchey filter + ensemble debate.
- **Signpost → (Scenario, indicator)**: ties a probabilistic prediction to a specific scenario branch and an observable graph quantity.
- **Strategy → list[quadrant]**: many-to-many between strategies and scenario branches; robust strategy = ≥3 quadrant coverage.
- **TAIDA → Brander stage**: Track→Stage2, Analyze→Stage3, Image→Stage4-5, Decide→Stage7, Act→Stage6.

## Attributes / state variables

Per-machine fields read at every Stage 2 STEEPED scan:
- `pace_layer` (existing required Bryant field) — six-layer enum.
- `substrate` (animate / inanimate / semiotic / social — Bryant).
- `temporal_rate` (existing) — characteristic rate of change for this machine.
- `world_machine_phase` (existing Wave 0 — MM-Dawn/Day/Dusk, DM-Dawn/Day, LM-Dawn).
- `regime` (existing Wave 0 — clear/complicated/complex/chaotic).
- **Proposed new field**: `pace_layer_mismatch_stress: bool = False` (True when `temporal_rate` significantly exceeds the layer's expected rate; triggers Stage 3 pivot-point alert).
- **Proposed counter**: `regime_fragility_counter` on MM-Dusk nodes — accumulates until cliff-edge threshold, then transitions directly to `chaotic` (skipping gradual `complex`).

Per-Snapshot state variables that STEEPED reads (Wave 0 canonical):
- `narrative_coherence`, `class_agency_delta`, `excess_complexity_index`, `pluralism_index`.
- `print_titles_per_capita`, `generative_ai_soc_proximity`, `self_organized_criticality_proximity` (last two [EXTRAP]).
- `mm_byproduct_load`, `zombie_persistence_index`, `push_fragmentation_count`, `argument_of_progress_adoption`.
- `new_nature_density`, `rewilding_fraction`.
- `fiat_progress_credibility`, `heretic_density`.
- `ontological_doubt_prevalence`, `capture_resistance_index`.
- `plasticity_demand`.

Per-Tick artifacts that must be storable on the Snapshot (so Stage 6 of T-1 can be scored at T):
- `steeped_catalog`, `ranked_forces`, `cia_matrix`, `quadrant_axes`, `quadrant_scenarios`, `developed_scenarios`, `signposts`, `brier_update`, `robust_strategies`, `contingency_plans`.

## Vocabularies / enums

- **STEEPED categories**: `S` (Social), `T` (Technological), `E` (Economic), `E` (Environmental), `P` (Political), `E` (Ethical), `D` (Demographic) — 7-category enum; note the three E's are distinct categories.
- **Pace layers** (6, slowest→fastest): `nature`, `culture`, `governance`, `infrastructure`, `commerce`, `fashion`.
- **Cynefin regimes** (4): `clear`, `complicated`, `complex`, `chaotic` — already required on every Bryant Machine.
- **WM-era → Cynefin mapping** (canonical, used to set LLM reasoning mode per node):
  - MM-Dawn → `complicated` (emerging).
  - MM-Day → `complicated`.
  - MM-Dusk → `complex` → `chaotic` (cliff edge).
  - DM-Dawn → `complex`.
  - DM-Day → `complex`.
  - LM-Dawn → `chaotic` [EXTRAP].
- **Force direction**: `rising | falling | stable`.
- **LLM reasoning mode** per regime: `Sense-Analyze-Respond` (complicated), `Probe-Sense-Respond` (complex), `Act-Sense-Respond` (chaotic).
- **TAIDA phase**: `Track | Analyze | Image | Decide | Act`.
- **"Thing from the Future" card types**: `Arc | Terrain | Object | Mood`.
- **Arc deck**: `Grow | Collapse | Discipline | Transform` (= Dator archetypes).
- **Mood enum**: `Excitement | Dread | Ambivalence | Nostalgia | Hope` (derived from `narrative_coherence` + `mm_byproduct_load` composite).

## Constraints

- **Each Bryant Machine must carry `pace_layer`** (already required) — non-negotiable to compute pivot points.
- **Each machine must carry `regime`** (already required) — drives per-node LLM reasoning mode; the simulator runs different reasoning per machine, not one global regime.
- **Concurrent-era constraint**: at any tick, MM, DM, and LM machines coexist; the graph must support per-node regime/era values, not a single global era.
- **STEEPED scan rule**: at each tick, for each of 7 categories, select top-3 signals by highest absolute change since T-1 — implies snapshot diff machinery between consecutive snapshots.
- **Cyclic continuity**: Stage 6 signposts of tick T must be persistent and scorable at tick T+1 (closes the loop with reality via Tetlock Brier). Implies signposts have lifetime ≥ 25 years and must be addressable across snapshots.
- **Cliff-edge transition rule**: MM-Dusk machines accumulate `regime_fragility_counter`; over threshold + trigger event → transition directly to `chaotic`, not gradual `complex`.
- **Pre-modern STEEPED applicability**: before ~1700 CE, signal density drops; STEEPED categories must be applied with qualitative ordinal proxies and high uncertainty flags. Schema should distinguish quantitative vs ordinal-proxy provenance per snapshot variable.
- **Pipeline interplay**: Brander generates → Ritchey filters (`is_consistent`) → Dator classifies → Tetlock scores. The schema must expose all four hooks; order is sequential not parallel.

## Tensions / deferred decisions

1. **STEEPED categories vs schema fields**: are forces first-class records (entity) or just per-tick views derived from machines + state variables? Findings lean *derived per-tick* (not persisted as graph nodes), but `steeped_catalog` is written to artifact — must Snapshot persist it for retrospective inspection?
2. **CIA matrix dimensionality**: N×N over which N? The full Bryant machine set is too large; findings imply N = size of STEEPED top-ranked force catalog (~21 forces — 7 categories × 3 each). Confirm in schema sizing.
3. **`pace_layer_mismatch_stress` boolean vs scalar**: findings propose boolean, but the CIA matrix wants stress as a continuous factor. Resolve: keep boolean flag + a `stress` float for continuous use.
4. **Non-stationarity at era transitions**: Brander has no prescribed solution; calibration is structurally unreliable across MM→DM and DM→LM. Tetlock notes flag suppression of calibration-based re-weighting in `complex` and `chaotic` regimes — schema must support a `calibration_suppressed: bool` per CalibrationRecord at era-boundary snapshots.
5. **Mood enum**: 5 moods listed (Excitement / Dread / Ambivalence / Nostalgia / Hope), but the composite mapping rule covers only 3 (high coherence + low load → Excitement; low coherence + critical load → Dread; mixed → Ambivalence). Nostalgia / Hope mapping deferred.
6. **"Thing from the Future" card UI vs core schema**: Cards are *derived* from current Bryant Place/Machine state plus Dator archetype distribution. Should the Snapshot persist the active card-shuffle state for narrative reproducibility? Unresolved.
7. **`regime_fragility_counter`**: not in current Wave 0 spec; proposed here. Wave 0 may need to absorb it before schema-pinning.
8. **Long-horizon coherence (10+ steps)**: Brander has no built-in mechanism for cross-step contradiction detection; flagged as "field's central unsolved problem." Schema implication: requires rigid schema + structured summarization + cross-tick contradiction-detection table — none specified yet.
9. **Urban ontology gap**: Brander does not specify how machines within a city evolve relative to one another (Bryant fills this). Implication for schema: Bryant's Place must be the anchor for STEEPED scanning at sub-machine geographic resolution.

## Direct quotes worth preserving

> "Stage 6's signposts become additional scan targets in the next tick's Stage 2. This cyclic structure prevents scenario drift by grounding each new step in empirically observed (or not observed) predictions from the prior step."

> "Fast learns, slow remembers. Fast proposes, slow disposes. Slow and big controls small and fast by constraint and constancy." — Brand canonical aphorism, used to justify `pace_layer` as a required field.

> "the transition from MM-Day (`complicated`) to MM-Dusk (`complex`) is gradual. But MM-Dusk → crisis (chaotic) is a cliff edge … accumulate a `regime_fragility_counter` on MM-Dusk nodes; when it crosses a threshold, transition directly to `chaotic` rather than gradual `complex`."

> "The per-step pipeline runs the LLM in the regime appropriate to each machine, not a single global regime."

> "Brander generates → Ritchey filters → Dator classifies → Tetlock scores. … These four tools form a nested validation structure operating at four distinct epistemic levels. They are sequential, not parallel."

> "All 4 archetypes must appear across the 4 quadrants unless the current regime makes one archetype structurally impossible — if so, justify."

> "Signposts must be machine-graph-observable, not narrative assertions."

> "Brander's methodology assumes a roughly stable uncertainty landscape within the planning horizon. The Prime Radiant's stepping crosses MM→DM and DM→LM transitions where the reference class for probability assignment collapses … Brander has no prescribed solution for this structural non-stationarity."
