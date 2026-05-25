# Notes — research/08-agent-based/mesa-abm/findings.md

## Source
- File: `research/08-agent-based/mesa-abm/findings.md`
- Title: "Mesa ABM as Bounded Sub-Component"
- Status: Concepts only, no runnable code. Canon confidence HIGH for Mesa abstractions / ABM methodology; [EXTRAP] for LM-era sub-model integration.
- Wave 5 / 08-agent-based; depends on Wave 0 (canonical state variables), Wave 1 Bryant (Machine/Place/Path + EditOp vocabulary), Wave 2 Pearl (emergence as out-of-scope for SCM), Wave 4 Geels (`geels_level`, `landscape_pressure`).

## Entities the schema must represent

- **Agent (as ABM micro-entity, NOT a top-level schema node)**: agents are run inside Mesa sub-models, not stored as Machine Cards. Their state is ephemeral within a simulation step; only aggregate emergent outputs persist as state-variable updates on existing Machine/Place/Path nodes.
- **Agent class discriminator**: needed implicitly via `Machine.geels_level ∈ {niche, regime, landscape}` and `Machine.wallerstein_position ∈ {core, semi-periphery, periphery}` and `Machine.world_machine_phase ∈ {dawn, day, dusk}`. These drive how a Machine, when "instantiated" as agents in a sub-model, behaves.
- **Place**: city-machine; carries `contained_machine_ids` (agent roster for that node), `state_variables` dict with named scalars, `wallerstein_position`.
- **Path**: edge between Places; carries `gravitational_weight` (used as Mesa NetworkGrid edge weight and as `connectivity_weight` per agent).
- **StateVariable**: named scalar/enum with `value`, `wave_source` provenance tag (e.g., `"wave5_mesa_abm"`).
- **EditOp**: vocabulary of graph mutations — only `update_state_variable` is permitted as ABM output. Forbidden for ABM: `add_machine`, `delete_machine`, `add_path`, `delete_path`, `change_throughput`, `split_machine`, `merge_machines`, `reroute_path`.
- **ABMSubModel** (typed boundary object, not a card): owns init signature `(graph_state) → Mesa.Model`, run signature `step() × N`, collect signature `DataCollector → list[update_state_variable ops]`.
- **landscape_pressure** (typed sub-class on Machine from Wave 4): with `intensity: float [0,1]` — read by ABM as global adoption-pressure parameter.

## Relations the schema must encode

- `Place.contained_machine_ids → [Machine.id]` — roster of machines that become agents inside a Place's sub-model run.
- `Path.gravitational_weight → CityAgent.connectivity` — Path attribute becomes per-agent edge weight.
- `Machine.geels_level → AgentType discriminator` — determines whether the Machine, when agentified, runs niche vs. regime rules.
- `Machine.world_machine_phase → AgentPhaseFlag` — dawn/day/dusk affects which adoption-rule branch applies.
- `landscape_pressure (Machine field) → ABMSubModel.global_pressure_param` — couples Wave 4 typed sub-class into Mesa init.
- `ABMSubModel.output → update_state_variable(machine_id, sv_name, value, wave_source)` — only legal write-back path.
- **Crossing-typology**: ABM outputs are Rung-1 observational; structural edits remain reserved to LLM edit agent with do-calculus review.
- **Cross-era**: same ABM contract reused for MM (trade-net, print-diffusion) and LM (Geels-niche cascade); the Machine's `world_machine_phase` selects which set of rules and base rates apply.

## Attributes / state variables

Wave 0 canonical state variables referenced (must exist on the schema):

- `legibility_coverage` (float, init for `agent.legibility_score`)
- `print_titles_per_capita` (float, ABM write-back target)
- `push_fragmentation_count` (int, DM)
- `heretic_density` (float [0,1], DM/LM; ABM write-back target; threshold >0.05 DM, >0.20 LM)
- `excess_complexity_index` (float, Place — proxy for Gini)

Bryant/Wave 1 fields the schema must carry on nodes:

- Machine: `id`, `geels_level: enum {niche, regime, landscape}`, `world_machine_phase: enum {dawn, day, dusk}`, `wallerstein_position: enum {core, semi-periphery, periphery}`, `landscape_pressure: {intensity: float [0,1], ...}` (optional typed sub-class).
- Place: `id`, `state_variables: dict[str, StateVariable]`, `contained_machine_ids: list[str]`.
- Path: `id`, `gravitational_weight: float`, endpoints.
- StateVariable: `name: str`, `value: float|int`, `wave_source: str` (e.g., `"wave5_mesa_abm"`).

Implicit ABM agent state (NOT in card schema, but ABMSubModel.init must accept inputs to set them):

- `has_press: bool`, `connectivity: float`, `legibility_score: float`, plus per-sub-dynamic.

DataCollector reporters that map to state-variable updates:

- `cities_with_press` (int) → `print_titles_per_capita`
- `mean_trade_volume` (float) → Path throughput
- `niche_adoption_fraction` (float [0,1]) → `heretic_density`
- `gini_coefficient` (float [0,1]) → `excess_complexity_index`

## Vocabularies / enums

- `geels_level`: `{niche, regime, landscape}`
- `world_machine_phase`: `{dawn, day, dusk}`
- `wallerstein_position`: `{core, semi-periphery, periphery}`
- `EditOp`: full Bryant set; ABM may emit ONLY `update_state_variable`. Forbidden list (must be enumerable for assertion check): `{add_machine, delete_machine, add_path, delete_path, change_throughput, split_machine, merge_machines, reroute_path}`.
- `wave_source` tag values (string convention): `"wave5_mesa_abm"`, and analogous `"wave0_*"`, `"wave4_geels"` etc., used for provenance on every state-variable write.
- ABM-eligible sub-dynamics (enumerable typology): `{trade_network_formation, idea_diffusion, geels_niche_emergence}` — only these three earn ABM treatment per Wave 5.

## Constraints

- **Boundary discipline (hard constraint)**: ABM outputs must satisfy all three conditions to be valid: (1) `sv_name ∈ CANONICAL_STATE_VARIABLE_NAMES`, (2) `machine_id ∈ graph_state.node_ids` (existing node only), (3) topology unchanged (no new nodes/edges, no rerouting, no deletions). Violation → `ABMBoundaryViolation` exception; ABM result quarantined; simulation reverts to pre-ABM state; Wave 0 variable keeps its DAG-computed value.
- **CANONICAL_STATE_VARIABLE_NAMES must be a closed, enumerable set** — schema needs a registry of named state variables (the Wave 0 canonical list of 23 variables + sanctioned Wave 5+ extensions).
- **Every StateVariable update must carry `wave_source`** for provenance — schema must require this field non-optional on writes.
- **Time granularity**: ABM tick = 1 year (suggested); 1 simulator step = 25 ticks = 25 years. Schema's phase-snapshot granularity should be compatible with 25-year aggregation windows.
- **Validation hooks**: schema-level expectation that aggregate metrics emitted by ABM can be checked against ground-truth datasets (Buringh & van Zanden 1500-cities snapshot; Eisenstein qualitative ranking). Implies cards / state variables should carry optional `validation_targets` or equivalent fields, though Wave 5 does not name the field directly.
- **Type signature of ABM output ops**: `(machine_id: str, sv_name: str, value: int|float, wave_source: str)` — schema's update-state-variable EditOp must match exactly.
- **Pearl Rung gating**: ABM outputs are Rung 1 (observational). Promoting them to causal interventions requires explicit do-calculus review by LLM edit agent — schema needs a provenance/rung tag on edits.

## Tensions / deferred decisions

- **Agent as schema entity vs. sub-aspect of Machine**: Wave 5 strongly implies agents are NOT a top-level schema entity. They live inside ABMSubModel runs and are constructed at init time from existing Machine/Place state. No `Machine.agents: list[AgentClass]` field is proposed; instead, agent attributes are derived from existing fields (`geels_level`, `gravitational_weight`, `wallerstein_position`, `world_machine_phase`). **Decision posture**: keep schema classes-first (Machine/Place/Path); do not introduce an Agent class. Agents are ephemeral views, not persisted entities.
- **AgentSociety's Stream Memory**: maps to `<|signal|>` / `<|stress|>` primitive grammar tokens. Open: does the schema need a typed `perception_event` log per Machine, or is this kept purely at runtime in the reasoning layer? Wave 5 verdict: architectural inspiration only, **MVP-adoptable** but not schema-mandatory.
- **LLM-driven agents (Project Sid / PIANO)**: marked **v2-watch**; do not influence MVP schema.
- **AgentScen / scenario planning**: **v2-watch**; not MVP.
- **landscape_pressure**: defined as a typed sub-class on Machine per Wave 4. Wave 5 reads it but does not redefine — open whether sub-classes like this need formal Pydantic discriminated-union support in v1 schema or can be flat dicts.
- **CANONICAL_STATE_VARIABLE_NAMES registry**: Wave 5 assumes it exists as a closed set. Schema must decide: enum, registry table, or string with runtime validation? Wave 5 implies the first or second.
- **Cross-era reuse of the same ABM contract**: trade-network and print-diffusion sit in MM; Geels-niche cascade is era-agnostic but currently illustrated for LM. Schema must support phase-tagged state variables (same `name` may live on MM and LM machines simultaneously).
- **Validation-target fields**: Wave 5 references external datasets (Buringh & van Zanden 236 cities by 1500; Eisenstein qualitative). Open whether the schema carries `validation_targets` slots per state variable.

## Direct quotes worth preserving

- "ABM earns a place only where micro-rule → macro-pattern emergence is the explanatory target."
- "ABM sub-models can only `update_state_variable`. They cannot propose structural graph edits."
- "structural graph edits change the DAG topology and invalidate existing d-separation conditions, invalidating identifiability proofs for all downstream causal queries. ABM output is observational emergence — Rung 1 on Pearl's ladder — and may not be elevated to causal intervention without explicit do-calculus review by the LLM edit agent."
- "`DataCollector` outputs are typed scalars `(machine_id: str, sv_name: str, value: float)`. They flow exclusively through `update_state_variable` in Bryant's EditOp vocabulary. No other EditOp is permitted."
- "the ABM generates the stochastic timing distribution; the DAG fires the transition when the Wave 0 threshold is crossed."
- "A value satisfying all three conditions: (1) a named scalar or enum from the Wave 0 canonical list (or a Wave 5+ extension), (2) updates a field on an *existing* Machine/Place/Path node, (3) does not change graph topology."
- Forbidden ABM EditOps: "`add_machine`, `delete_machine`, `add_path`, `delete_path`, `change_throughput` (as structural edit), `split_machine`, `merge_machines`, `reroute_path`."
- "Mind-behavior split. LLMs handle agent cognition … ABM engine handles structural mechanics … Psychological scaffolding (Maslow + Theory of Planned Behavior) constrains LLM outputs."
- "The Stream Memory pattern … maps directly to Prime Radiant's `<|signal|>` and `<|stress|>` primitive grammar tokens."
