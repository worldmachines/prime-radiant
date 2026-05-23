# Findings — Gordon Brander, *Deep Future* (foresight methodology)

**Agent**: Wave 3 / 07-foresight-methodology / brander-deep-future  
**Composed**: 2026-05-23  
**Sources**: See §Source Index. Composed by reading notes/ files — NOT from context memory.

---

## 7-Stage Per-Step Pipeline (LOAD-BEARING — pseudocode template)

The canonical Brander/Wack/Schwartz pipeline, operationalized for a 25-year forward step. Each stage specifies: what the simulator does, which schema fields it reads, which fields it writes, and the artifact it emits.

```
STAGE 1 — FRAMING
  action:   Define focal question, timeframe (25yr), and graph scope
  reads:    current_step_year, scope_config {machine_ids, place_ids}
  writes:   focal_question: str
            horizon_years: int = 25
            scope: list[machine_id]
  artifact: FocalQuestion {question, scope, horizon}

STAGE 2 — STEEPED SCANNING (Environmental)
  action:   Scan Bryant graph for operative forces in all 7 STEEPED categories.
            For each category, read the graph-signal sources (see §STEEPED).
  reads:    Machine.pace_layer, Machine.substrate, Machine.temporal_rate,
            Machine.world_machine_phase, Path.throughputs,
            all Wave 0 state_variables at T
  writes:   steeped_catalog: list[Force {
              category: S|T|E|E|P|E|D,
              signal_source: machine_id | state_variable_name,
              direction: rising | falling | stable,
              intensity: float [0,1]
            }]
  artifact: STEEPED force catalog (7 categories × N forces each)

STAGE 3 — STRUCTURAL ANALYSIS
  action:   Sort forces by pace layer (slow vs fast).
            Build N×N cross-impact matrix (CIA).
            Rank forces by composite impact × uncertainty score.
            Identify pivot points (fast-layer machines pushing against slow-layer
            constraint machines — potential mismatch-stress nodes).
  reads:    steeped_catalog, Machine.pace_layer,
            Path.gravitational_weight, Bryant graph topology
  writes:   ranked_forces: list[Force, rank: int, impact: float, uncertainty: float]
            pivot_points: list[PivotPoint {fast_machine_id, slow_machine_id, stress: float}]
            cia_matrix: NxN[float]  # conditional probability influences
  artifact: CIA heatmap + ranked pivot-force list

STAGE 4 — SCENARIO IDENTIFICATION
  action:   Select top-2 pivotal forces (highest rank from Stage 3).
            Generate 4 quadrant scenarios on a 2×2 axis matrix.
  reads:    ranked_forces (top 2), Dator archetype_prior (classify_trajectory()),
            Machine.regime
  writes:   quadrant_axes: {x_force, y_force}
            quadrant_scenarios: list[Scenario {
              quadrant: (x_hi|x_lo, y_hi|y_lo),
              archetype_hint: Dator archetype,
              state_sketch: dict[wave0_var, direction]
            }]
  artifact: 4 quadrant scenario stubs (axes labeled, archetypes hinted)

STAGE 5 — SCENARIO DEVELOPMENT
  action:   For each quadrant scenario:
            - LLM edit agent proposes Bryant graph edits
            - Ritchey is_consistent() filters impossible state combinations
            - Dator classify_trajectory() assigns archetype label
            - Narrative layer describes the 25yr arc
  reads:    quadrant_scenarios, Bryant full graph,
            CCA_MATRIX (Ritchey), Dator score_*() functions
  writes:   developed_scenarios: list[DevelopedScenario {
              quadrant, archetype (Dator label), graph_diff: list[EditOp],
              narrative_summary: str, state_variable_trajectory: dict
            }]
  artifact: 4 developed scenario branches (graph diff + narrative)

STAGE 6 — SIGNPOST MONITORING
  action:   For each scenario branch: emit 3–5 observable signposts.
            Score previous-step signposts via Tetlock Brier.
  reads:    developed_scenarios, previous_tick_signposts (for Brier scoring)
  writes:   signposts: list[Signpost {
              scenario_id, indicator_machine_id | wave0_var,
              threshold: str, direction: rising | falling,
              predicted_probability: float [0,1]
            }]
            brier_update: calibration_record per ensemble_member
  artifact: Per-scenario signpost list (3–5 per branch) + T-1 calibration update

STAGE 7 — STRATEGIC DEVELOPMENT
  action:   Identify robust strategies across all 4 scenarios (wind-tunneling).
            Strategies that work across ≥3 of 4 quadrants = robust.
            Strategies that only work in 1 quadrant = contingency plan.
  reads:    developed_scenarios, signposts
  writes:   robust_strategies: list[Strategy {description, works_in: list[quadrant]}]
            contingency_plans: list[Plan {description, trigger_signpost_id}]
  artifact: Strategic options document (UI layer input; also seeds next TAIDA cycle)
```

**Cyclic structure**: Stage 7 feeds back to Stage 1 via TAIDA's Act→Track transition. Signposts emitted at Stage 6 become additional scan targets in Stage 2 of the next tick.

---

## STEEPED Checklist with Graph-Signal Mappings

For each of the 7 STEEPED categories, the simulator scans specific graph signals drawn from Wave 0 state variables, Bryant machine types, Smil throughputs, and Castells flows.

| Category | Graph-signal sources | Key Wave 0 variables | Bryant types to scan | Smil / Castells signals |
|---|---|---|---|---|
| **S — Social** | Social machine nodes; class-relation edges | `narrative_coherence`, `class_agency_delta`, `excess_complexity_index`, `pluralism_index` | `substrate=social`, `machine_type=incorporeal` (norms, narratives) | Labor throughputs (workers); Castells space-of-flows tension |
| **T — Technological** | Infrastructure + Fashion layer machines with high `temporal_rate`; Dawn machines entering graph | `print_titles_per_capita`, `generative_ai_soc_proximity`, `self_organized_criticality_proximity` | `pace_layer=infrastructure`, `world_machine_phase=dawn`; rogue + dark gravitational types | Energy throughputs (Smil energy flows); Castells network-node density |
| **E — Economic** | Commerce layer machines; capital flow throughputs | `mm_byproduct_load`, `zombie_persistence_index`, `push_fragmentation_count`, `argument_of_progress_adoption` | `pace_layer=commerce`, `flow_type=capital` (Path throughputs) | Smil material throughputs; Castells capital flows |
| **E — Environmental** | Nature layer machines; `substrate=animate/inanimate` nodes | `new_nature_density`, `rewilding_fraction` | `pace_layer=nature`, `substrate=inanimate` (ecosystems, biomes, waterways) | Smil energy-rate density; matter throughputs (resource extraction rates) |
| **P — Political** | Governance layer machines; semiotic paths (legal codes, decrees) | `fiat_progress_credibility`, `heretic_density`, `zombie_persistence_index`, `class_agency_delta` | `pace_layer=governance`, `machine_type=incorporeal`, `substrate=semiotic` | Castells network power flows; Smil institutional energy |
| **E — Ethical** | Semiotic machines (moral codes, canonical texts); DM-heretic density | `ontological_doubt_prevalence`, `capture_resistance_index` | `machine_type=incorporeal`, `substrate=semiotic` (normative machines) | Castells semiotic flows; liveness machine signals [EXTRAP] |
| **D — Demographic** | Animate machines (populations, labor pools); migration paths | `plasticity_demand`, `class_agency_delta[workers]` | `machine_type=corporeal`, `substrate=animate`; Path labor throughputs | Smil population-normalized throughputs; labor flow rates |

**Scanning rule**: at each tick, for each category, select the top-3 signals by highest absolute change since T-1. These become the forces in Stage 2's steeped_catalog.

---

## Pace-Layer Assignment Rules

Stewart Brand's six-layer framework. The `pace_layer` field is already required on every Bryant `Machine` (from Wave 0 spec). Brand's canonical aphorisms: "Fast learns, slow remembers. Fast proposes, slow disposes. Slow and big controls small and fast by constraint and constancy."

### Six Layers (slowest to fastest)

| Layer | Timescale | Rate of change | Constraint rule |
|---|---|---|---|
| **Nature** | Geological (1M+ yr) | Effectively imperceptible; catastrophic jumps | Sets hard physical conservation limits on all layers above |
| **Culture** | Millennial (100–1000 yr) | Core vocabulary survives millennia | Sets legitimacy and meaning envelope for Governance |
| **Governance** | Centennial (25–200 yr) | Constitutional revision: decades; policy: years | Regulates Commerce; if absent, Commerce becomes extraction |
| **Infrastructure** | Decadal (10–100 yr) | Capital stock cycles; multi-generational investment | Enables Commerce; cannot justify itself on commercial logic alone |
| **Commerce** | Annual (1–10 yr) | Markets: weeks; business models: years | Sends fast-layer innovation signals; innovation source |
| **Fashion / Art** | Sub-annual (0.1–2 yr) | Clothing: seasonal; memes: days | Experiments cheaply; occasionally percolates durable ideas down |

**Mismatch stress rule**: when a fast-layer machine's `temporal_rate` significantly exceeds what its slow-layer constraint machines can regulate, flag `pace_layer_mismatch_stress = True`. Brand's canonical failure modes: Commerce unchecked by Governance → extraction/crime; Commerce pushing Nature at commercial pace → ecosystem collapse; sudden Governance change (faster than Culture can absorb) → revolution.

### 15 Worked Assignment Rules

| Machine type | `pace_layer` | Timescale anchor | Rationale |
|---|---|---|---|
| Adriatic Sea ecosystem | `nature` | 10,000+ yr | Geological/ecological; fisheries regenerate on century timescales |
| Latin Christendom (as canon) | `culture` | 1000 yr | Shared religious canon; 1000+ yr lifespan; anchors narrative legitimacy |
| Venetian Republican constitution | `governance` | 300+ yr | Doge system; centuries-stable political structure |
| Ottoman Caliphate | `governance` | 250 yr | Political-religious regime; multi-century duration |
| Magna Carta | `governance` | 800 yr | Constitutional document; rare multi-century governance instrument |
| Arsenale di Venezia | `infrastructure` | 100+ yr | State shipyard; capital-intensive; multi-generational |
| Roman road network | `infrastructure` | 50–300 yr | Road construction lifespan; cannot justify on commercial logic alone |
| TCP/IP protocol | `infrastructure` | 30+ yr | "Mussel-covered pier piling" (Rao's New Nature analogy); internet backbone |
| Venice–Constantinople galley route | `commerce` | 50–400 yr | Trade route; commercial pace; disrupted by political change |
| Silk Road (main trunk) | `commerce` | 500 yr | Slowest Commerce example; near the Governance boundary; primarily commercial |
| Florentine banking (asiento/bill of exchange) | `commerce` | 10–50 yr | Credit instrument; commercial; decades-long but transactional |
| Indulgences trade (pre-Reformation) | `commerce` | 50 yr | Rapidly obsoleted financial instrument; commercial pace |
| Gutenberg press (1450–1600 ramp) | `infrastructure` → `commerce` | Enters as Infrastructure; spins off Commerce outputs | Capital-intensive; enables Commerce layer outputs; not itself Commerce |
| Don Quixote (as canonical text, post-1700) | `culture` | After cultural canonization (~100 yr lag from publication) | Fast-layer publication → slow-layer cultural sediment after adoption |
| Generative AI (2022–2026 period) | `fashion` → `commerce` | Currently in Fashion layer; Infrastructure candidacy contingent on durability | Too new for Infrastructure; still Fashion-layer experimental in 2026 |

### Schema Patch

`pace_layer` is already a required field on Bryant `Machine` (Bryant findings, §Schema). Two additions proposed:

```
Machine:
  pace_layer: PaceLayer  # existing required field — no change
  pace_layer_mismatch_stress: bool = False  # ADD: True when temporal_rate
  #   significantly exceeds pace_layer's expected rate, signaling Brand's
  #   mismatch failure modes (Commerce pushing Nature, etc.)
```

The `pace_layer_mismatch_stress` flag triggers a STEEPED pivot-point alert in Stage 3 (Structural Analysis). It is not a hard constraint; it is a signal that feeds into the CIA matrix as a high-uncertainty factor.

---

## Cynefin Regime Per WM Era

Each sub-era maps to a Cynefin regime. The `regime` field (already required on every Bryant `Machine`) encodes this. The mapping also sets the **LLM reasoning mode** for the edit agent at each step.

| WM era | Cynefin regime | Wave 0 threshold conditions | LLM reasoning mode |
|---|---|---|---|
| **MM-Dawn** (~1200–1600 CE) | `complicated` (emerging) | `fpc < 0.40`, `nc < 0.50`, `mm_byproduct_load = low`; institutions under construction | Sense → Analyze → Respond; expert subgraph traversal; good practice templates; some experimentation at edges |
| **MM-Day** (~1600–2000 CE) | `complicated` | `fpc > 0.50`, `nc > 0.50`, `mm_byproduct_load ≤ high`; full machine operation | Sense → Analyze → Respond; optimize within known constraints; best/good practice; expert consensus retrievable |
| **MM-Dusk** (~2000–2150 CE) | `complex` → `chaotic` | `fpc < 0.30`, `nc < 0.25`, `mm_byproduct_load = critical`; `zombie_persistence_index > 0.60` | Probe → Sense → Respond (Complex); or Act → Sense → Respond (Chaotic cliff edge fired); no expert consensus on whole-system behavior |
| **DM-Dawn** (~1650–2000 CE) | `complex` | `pluralism_index > 0.5 bits`, `heretic_density 0.001–0.05`, `zombie_persistence_index > 0.60` | Probe → Sense → Respond; parallel small safe-to-fail experiments; DM heretics are the probes |
| **DM-Day** (~2000–2400 CE est.) | `complex` | `pluralism_index > 2.5 bits`, `aopa > 0.40`, `fpc < 0.30`; `heretic_density > 0.05` | Probe → Sense → Respond; emergent coordination; no single telos; scenario planning is the native operating mode |
| **LM-Dawn** (~2000–2300 CE, speculative) | `chaotic` | `capture_resistance_index > 0.15`, `generative_ai_soc_proximity > 0.50` [EXTRAP], `self_organized_criticality_proximity > 0.50` [EXTRAP] | Act → Sense → Respond; novel practice required; stabilization through imposed order fails; robustness across many futures is the only viable posture |

**Cliff edge**: the transition from MM-Day (`complicated`) to MM-Dusk (`complex`) is gradual. But MM-Dusk → crisis (chaotic) is a cliff edge: machines that have accumulated high `fpc` credibility can collapse catastrophically when `mm_byproduct_load` hits `critical` AND a trigger event fires. The simulator should accumulate a `regime_fragility_counter` on MM-Dusk nodes; when it crosses a threshold, transition directly to `chaotic` rather than gradual `complex`.

**Concurrent era problem**: at any moment, MM, DM, and LM machines coexist. A single Bryant graph at 2026 CE contains:
- MM-Dusk machines: `regime = complex` or `chaotic`
- DM-Day machines: `regime = complex`
- LM-Dawn machines: `regime = chaotic` [EXTRAP]

The per-step pipeline runs the LLM in the regime appropriate to each machine, not a single global regime.

---

## Quadrant Scenario Generator LLM Prompt Template

Verbatim template, ≤300 words. Inputs are injected at `{…}` placeholders.

```
You are the scenario-generation engine for the Prime Radiant simulator.

STEP: {step_year} CE → {step_year + 25} CE
ERA: {world_machine_phase} | REGIME: {cynefin_regime}
FOCAL QUESTION: {focal_question}

PIVOTAL UNCERTAINTIES (from cross-impact analysis ranking):
  AXIS-X: {uncertainty_1_name}
    X-High: {uncertainty_1_high_description}
    X-Low:  {uncertainty_1_low_description}
  AXIS-Y: {uncertainty_2_name}
    Y-High: {uncertainty_2_high_description}
    Y-Low:  {uncertainty_2_low_description}

CURRENT WAVE 0 STATE (abbreviated):
  fiat_progress_credibility: {fpc} | narrative_coherence: {nc}
  mm_byproduct_load: {byproduct} | pluralism_index: {pi} bits
  heretic_density: {hd} | zombie_persistence_index: {zpi}
  regime: {regime_field}

DATOR ARCHETYPE PRIOR: {archetype_distribution}
  (e.g., {Continuation: 0.22, Disciplined: 0.35, Transformation: 0.26, Collapse: 0.17})

Generate exactly 4 quadrant scenarios. For EACH:
  name:       A memorable 2–4 word label
  quadrant:   X-High+Y-High | X-High+Y-Low | X-Low+Y-High | X-Low+Y-Low
  key_vars:   3–5 Wave 0 variables that most distinguish this quadrant,
              each with direction (↑ or ↓)
  archetype:  Continuation | Collapse | Disciplined | Transformation
              + one sentence explaining the fit
  signposts:  3 observable indicators that would confirm this scenario
              is materializing by {step_year+25} CE.
              Each signpost must name a specific Bryant machine type
              or Wave 0 state variable and a threshold.
  graph_edit: 1–2 sentences on what changes in the Bryant machine graph

Constraints: (1) All 4 archetypes must appear across the 4 quadrants unless
  the current regime makes one archetype structurally impossible — if so, justify.
  (2) Signposts must be machine-graph-observable, not narrative assertions.
  (3) Output JSON only. No extra text.
```

---

## TAIDA Mapping + "Thing from the Future" UI + What Brander Does NOT Solve

### TAIDA Mapping to the Simulator Loop

TAIDA (Track → Analyze → Image → Decide → Act) originated in Swedish futures studies and is the per-cycle scaffold Brander uses. Each TAIDA phase maps to a simulator stage:

| TAIDA | Brander stage | Simulator operation |
|---|---|---|
| **Track** | Stage 2: STEEPED Scanning | Scan Bryant graph for operative forces in all 7 categories at T |
| **Analyze** | Stage 3: Structural Analysis | Pace-layer sort + N×N CIA matrix + pivot-point identification |
| **Image** | Stage 4–5: Scenario ID + Development | 2×2 quadrant generation + LLM scenario development |
| **Decide** | Stage 7: Strategic Development | Robust strategy wind-tunneling across all 4 quadrants |
| **Act** | Stage 6: Signpost Monitoring | Emit signposts; score T-1 signposts via Tetlock Brier; results feed next Track |

TAIDA is explicitly cyclic: Stage 6's signposts become additional scan targets in the next tick's Stage 2. This cyclic structure prevents scenario drift by grounding each new step in empirically observed (or not observed) predictions from the prior step.

### "Thing from the Future" Card-Shuffle UI Affordance

The Calvino story-prompt mode uses Situation Lab's card game structure (Arc + Terrain + Object + Mood), adapted to the Prime Radiant graph state. Cards are not randomly drawn from a static deck — they are *derived* from the current simulation state:

| Card type | Source in Prime Radiant | Examples |
|---|---|---|
| **Arc** | Weighted by current Dator archetype distribution. If Disciplined=0.35, the Arc deck is weighted 35% Discipline. Player may override. | Grow / Collapse / Discipline / Transform |
| **Terrain** | Drawn from the currently selected Bryant Place or Machine node in the constellation-graph view | Venice (1500); Antwerp (1560); Geneva (reform); Istanbul (Ottoman) |
| **Object** | Randomly drawn from Bryant machine_type × substrate combinations active in the current graph | A war galley (corporeal/inanimate); an indulgence (incorporeal/semiotic); a labor contract (social/semiotic) |
| **Mood** | Derived from `narrative_coherence` + `mm_byproduct_load` composite: high coherence + low load → Excitement; low coherence + critical load → Dread; mixed → Ambivalence | Excitement, Dread, Ambivalence, Nostalgia, Hope |

**Generated story prompt**: "In a {timeframe} {Arc} future for {Terrain/place-name}, there is a {Object/machine-type} that carries the mood of {Mood}. Tell the story of one day in its life, grounded in the following graph facts: {3-5 machine facts from current scenario branch}."

This forces the Calvino layer to be (1) grounded in current graph state, (2) constrained to one of the four scenario branches, and (3) emotionally calibrated to current era state variables.

### What Brander Does NOT Solve

1. **Long-horizon coherence across 10+ steps**: Brander's methodology is a per-cycle procedure with no built-in mechanism for ensuring narrative or graph consistency over many steps. The Prime Radiant requires explicit state-tracking, cross-step contradiction detection, and drift suppression (rigid schema + structured summarization). This is currently the field's central unsolved problem (Springer 2025 review; PRD §Research-Frontier Risks).

2. **Urban ontology**: Brander's framework operates at the level of abstract forces and scenarios. It does not specify how specific cities and machines within a city evolve relative to one another. Bryant fills this gap with his topological space theory; Brander does not.

3. **No open source**: Deep Future is closed-beta software (Subconscious / squishy.computer, funded by Future of Life Foundation). The published methodology is the only available resource. Implementation choices (CIA computation, signpost scoring, LLM prompt structure) are adapted from published descriptions, not from inspectable code.

4. **Non-stationarity at WM era transitions**: Brander's methodology assumes a roughly stable uncertainty landscape within the planning horizon. The Prime Radiant's stepping crosses MM→DM and DM→LM transitions where the reference class for probability assignment collapses (Tetlock: calibration suppression in `complex` and `chaotic` regimes). Brander has no prescribed solution for this structural non-stationarity.

5. **Pre-modern applicability**: Brander's STEEPED scanning assumes dense observable signals (news, market data, social indicators). Before ~1700 CE (before mass statistics, before print saturation), the signal density drops dramatically. STEEPED categories must be applied with qualitative ordinal proxies and high uncertainty flags for pre-modern steps.

---

## Reconciliation with Ritchey CCA

**Pipeline interplay**: Brander generates → Ritchey filters → Dator classifies → Tetlock scores.

These four tools form a nested validation structure operating at four distinct epistemic levels. They are sequential, not parallel:

**Step 1 — Brander (Stage 3–4, CIA)**: Cross-impact analysis builds the N×N influence matrix over the STEEPED force catalog. Forces are ranked by impact × uncertainty. The top-2 pivotal forces become the X and Y axes of the 2×2 quadrant generator. Brander's CIA asks: *what influences what?* It is a probability-modulation tool (Rung 1 of Pearl's causal ladder — association).

**Step 2 — Ritchey (pre-commit filter)**: After the 4 quadrant scenarios are generated, each scenario's proposed state values are run through the CCA `is_consistent()` predicate. X-rated pairs (e.g., `MM-Day` + `regime=chaotic`) hard-reject the scenario — it is reformulated or dropped. K-rated pairs apply a soft penalty weight. Ritchey's CCA asks: *can these values coexist?* It is a feasibility filter (pre-Rung 1 — structural constraint).

**Step 3 — Dator (archetype classification)**: Each surviving scenario receives a `classify_trajectory()` label from Dator's four archetypes (Continuation, Collapse, Disciplined, Transformation). The label sets the narrative attractor for scenario development and maps to the "Thing from the Future" Arc card. Dator asks: *which narrative attractor does this state converge toward?* It is a semiotic/cultural classifier.

**Step 4 — Tetlock (calibration)**: After scenario development, each scenario emits 3–5 signposts with predicted probabilities. At the next tick, observed outcomes generate Brier scores per signpost per ensemble member. Calibration weights are updated. Tetlock asks: *how well-calibrated are the predictions?* It is an empirical accuracy discipline — the only tool that closes the loop with observable reality.

The four tools cannot substitute for one another. CIA selects the scenario space; CCA constrains it to feasible states; Dator gives cultural orientation; Tetlock measures empirical accuracy. Removing any one creates a gap: without CCA, impossible scenarios enter the ensemble; without Dator, scenarios lack narrative coherence; without Tetlock, there is no feedback from reality; without CIA, pivotal forces are chosen by heuristic rather than systematic ranking.

---

## Source Index

### Sources read directly by this agent (web)
- Gordon Brander, "Deep Future" newsletter (squishy.computer, Oct 2025) → `notes/brander_deep_future_newsletter.md`
- Gordon Brander, "Strategy in Four Worlds" (squishy.computer) → `notes/brander_strategy_four_worlds.md`
- gordonbrander.com/notes/scenario-planning/ → `notes/brander_scenario_planning.md`
- gordonbrander.com/notes/cross-impact-analysis/ → `notes/brander_cross_impact.md`
- gordonbrander.com/notes/taida/ → `notes/brander_taida.md`
- gordonbrander.com/notes/thing-from-the-future/ → `notes/brander_thing_from_future.md`

### Sources read by sub-subagents (long content, delegated)
- Stewart Brand, *The Clock of the Long Now* (Basic Books, 1999) — pace layers original; sub-subagent fetched Long Now Foundation web publication → `notes/brand_clock_long_now.md`
- Snowden & Boone, "A Leader's Framework for Decision Making" (*HBR*, 2007) — Cynefin framework; sub-subagent fetched 9 web sources → `notes/snowden_cynefin.md`
- Peter Schwartz, *The Art of the Long View* (Doubleday, 1991) — scenario planning canonical; sub-subagent research → `notes/schwartz_long_view.md`

### Dependency files read directly (local)
- `research/00-world-machines-eras/findings.md` → `notes/wave0.md`
- `research/01-ontology/bryant-onto-cartography/findings.md` → `notes/bryant.md`
- `research/07-foresight-methodology/dator-four-archetypes/findings.md` → `notes/dator.md`
- `research/07-foresight-methodology/ritchey-morphological-analysis/findings.md` → `notes/ritchey.md`
- `research/07-foresight-methodology/tetlock-superforecasting/findings.md` → `notes/tetlock.md`
- `Prime Radiant.md`, `2026-04-27.md`, `research/README.md`, `brief.md`
