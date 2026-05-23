# Findings — Mesa ABM as Bounded Sub-Component

**Agent**: Wave 5 / 08-agent-based / mesa-abm  
**Branch**: `agent/mesa-abm`  
**Status**: Concepts only — no runnable code. All deliverables present.  
**Canon confidence**: HIGH for Mesa abstractions and ABM methodology; [EXTRAP] for sub-model integration with LM-era dynamics.

---

## ABM where it earns its place (3 sub-dynamics)

The Prime Radiant is top-down: Bryant graph + Pearl DAG + LLM-proposed edits. Pearl's own findings (Wave 2, §"What Pearl Does NOT Do," item 4) explicitly flag that self-organized criticality and genuine emergence cannot be encoded by structural causal models — these are candidates for Mesa sub-model injection. ABM earns a place only where micro-rule → macro-pattern emergence is the explanatory target. Three specific sub-dynamics qualify.

### 1. Trade-network formation

**What top-down misses**: A DAG can encode `print_titles_per_capita → legibility_coverage` as a causal edge, but it cannot reproduce the *topology* of which cities trade with which. The Champagne → Atlantic shift in the MM's commercial spine was path-dependent: early Champagne-fair connectivity weighted later Atlantic-route adoption. A mean-field equation assigns trade flows by population or distance but loses the preferential-attachment dynamic (nodes with more trade partners attract more trade partners) that produces the hub-and-spoke clustering coefficient observed in historical Mediterranean-to-Atlantic commercial networks.

**Why bottom-up wins**: Agents = polities or merchant networks; rules = connect to nearest high-`gravitational_weight` partner with probability proportional to existing connections (Epstein & Axtell precedent: MRS-barter rule grows decentralized price formation without central market, pp. 103–115). Emergent output: network clustering coefficients and core-periphery structure that can be validated against Wallerstein-position assignments on Bryant Place nodes. Output is a set of `gravitational_weight` updates on existing Path nodes — no structural edits.

### 2. Idea diffusion (Reformation / vernacular print culture)

**What top-down misses**: `print_titles_per_capita` rises in the Wave 0 DAG as a smooth aggregate trend. But the historical mechanism was threshold-contagion across a heterogeneous city network: cities with universities, merchant networks, and geographic proximity to Mainz adopted printing earlier, then acted as secondary diffusion hubs. The aggregate curve looks smooth, but the city-by-city timing is network-topology-dependent — Venice adopted before many closer German cities because of its commercial connectivity advantage (notes/printing-press-diffusion.md). The DAG cannot encode which specific cities cross the adoption threshold in which sequence.

**Why bottom-up wins**: Agents = European city-machines with heterogeneous `connectivity_weight` drawn from Bryant Path `gravitational_weight` data. Adoption rule: local threshold. Output: per-city adoption year, aggregate `print_titles_per_capita` trajectory, and `heretic_density` rise rate. Ground-truth validation benchmark: Buringh & van Zanden (2009) give 236 cities with presses by 1500 (50 yr run); diffusion doubling time drops from 104 → 43 years post-Gutenberg. Both are checkable aggregate outputs from the model.

### 3. Geels-niche emergence (niche → regime breakthrough timing)

**What top-down misses**: The Geels findings (Wave 4) give four transition pathways and their detection criteria using Wave 0 state variables. But *when* a niche crosses the critical-mass threshold into regime displacement is inherently stochastic and depends on adoption cascade dynamics among heterogeneous early adopters. Setting `niche_readiness = HIGH` in the DAG triggers "technological substitution" (Wave 4 pathway typology), but does not generate the timing distribution — whether breakthrough happens in 10 years or 40 years of the window, and how sensitive that timing is to a few key adopters.

**Why bottom-up wins**: Agents = firms or households with heterogeneous adoption thresholds (following Granovetter 1978 threshold model). Landscape pressure intensity (the `landscape_pressure.intensity` field from Wave 4 Geels findings) modulates global adoption pressure. Emergent output: distribution of breakthrough timing under stochastic micro-variation. This directly populates the `transition_pathway` confidence interval that Pearl's ensemble validation needs — the timing uncertainty that motivates running multiple simulation trajectories.

---

## Mesa-to-graph data contract

Three-phase interface. Bryant field names are canonical; Wave 0 state variable names are exact.

### Phase 1 — Init: `graph_state → Mesa.Model.__init__`

| graph_state source | Bryant/Wave 0 field | Mesa.Model attribute |
|---|---|---|
| `place:X.state_variables["legibility_coverage"]` | `StateVariable.value` | `agent.legibility_score` (initial) |
| `path:X.gravitational_weight` | `Path.gravitational_weight` | Edge weight in `mesa.NetworkGrid(G)` |
| `place:X.contained_machine_ids` | `Place.contained_machine_ids` | Agent roster for city node |
| `machine:X.geels_level` | `Machine.geels_level` (Wave 4 stub) | Agent type discriminator (`niche` vs `regime`) |
| `machine:X.world_machine_phase` | `Machine.world_machine_phase` | Agent phase flag (`dawn/day/dusk`) |
| `place:X.wallerstein_position` | `Machine.wallerstein_position` | Agent connectivity tier (core > semi-periphery > periphery) |
| `state_variables["push_fragmentation_count"]` | Wave 0 DM variable (int) | `model.n_active_niches` parameter |
| `state_variables["heretic_density"]` | Wave 0 DM variable (float [0,1]) | `model.adoption_base_rate` parameter |

### Phase 2 — Run: `Mesa.Model.step() × N`

N ticks per simulator step (suggested: 1 tick = 1 year; 1 simulator step = 25 years = 25 Mesa ticks). Internal dynamics only. No graph edits. Agents interact, adopt, migrate, or trade via local rules. `DataCollector.collect(model)` called each tick.

### Phase 3 — Collect: `Mesa.Model.DataCollector → graph_state update`

| DataCollector reporter | Derived metric | graph_state write-back |
|---|---|---|
| `cities_with_press` (int) | Adoption count | `update_state_variable(machine_id, {name: "print_titles_per_capita", value: computed, wave_source: "wave5_mesa_abm"})` |
| `mean_trade_volume` (float) | Aggregate trade flow | `update_state_variable` on relevant Path machine: throughput quantity |
| `niche_adoption_fraction` (float [0,1]) | Fraction of agents at niche level that have crossed adoption threshold | `update_state_variable(machine_id, {name: "heretic_density", ...})` |
| `gini_coefficient` (float [0,1]) | Inequality of resource distribution | `update_state_variable` on Place machine: `excess_complexity_index` proxy |

**Critical constraint**: `DataCollector` outputs are typed scalars `(machine_id: str, sv_name: str, value: float)`. They flow exclusively through `update_state_variable` in Bryant's EditOp vocabulary. No other EditOp is permitted.

---

## Boundary discipline rule

**Core rule**: ABM sub-models can only `update_state_variable`. They cannot propose structural graph edits.

### (a) What counts as an aggregate state variable

A value satisfying all three conditions: (1) a named scalar or enum from the Wave 0 canonical list (or a Wave 5+ extension), (2) updates a field on an *existing* Machine/Place/Path node, (3) does not change graph topology — no new nodes, no new edges, no edge rerouting, no node deletions.

### (b) Forbidden operations (full list)

All Bryant EditOps except `update_state_variable` are forbidden for ABM output:
`add_machine`, `delete_machine`, `add_path`, `delete_path`, `change_throughput` (as structural edit), `split_machine`, `merge_machines`, `reroute_path`.

Rationale (Pearl Wave 2): structural graph edits change the DAG topology and invalidate existing d-separation conditions, invalidating identifiability proofs for all downstream causal queries. ABM output is observational emergence — Rung 1 on Pearl's ladder — and may not be elevated to causal intervention without explicit do-calculus review by the LLM edit agent.

### (c) Detection at integration time

At the Mesa → graph integration point, assert:

```
for output in abm_outputs:
    assert output.op == "update_state_variable"
    assert output.machine_id in graph_state.node_ids
    assert output.sv_name in CANONICAL_STATE_VARIABLE_NAMES
    assert isinstance(output.value, (int, float))
```

Any output failing these assertions raises `ABMBoundaryViolation`.

### (d) Failure mode

On `ABMBoundaryViolation`: ABM run result is quarantined. Simulation step reverts to pre-ABM graph state. The offending ABM output is logged with the requested EditOp for human review. Simulation continues without the ABM update for that step. The Wave 0 variable retains its DAG-computed value. This preserves the top-down architecture's integrity: ABM enriches aggregate state but cannot restructure the causal spine.

---

## Worked example: printing-press diffusion 1450–1550 (pseudocode, ≤30 lines)

Mesa-API-shape pseudocode only — not runnable. Shows integration with main graph state at start and end of run.

```
# INIT: inject graph_state → Mesa model

class CityAgent(mesa.Agent):
    def __init__(self, model, city_id, has_press, connectivity_weight):
        super().__init__(model)
        self.city_id = city_id
        self.has_press = has_press            # bool: press adopted?
        self.connectivity = connectivity_weight   # from Path.gravitational_weight

    def step(self):
        if self.has_press:
            return
        neighbors = self.model.grid.get_neighbors(self.city_id)
        press_count = sum(1 for n in neighbors if n.agent.has_press)
        prob = press_count * self.connectivity * self.model.base_rate
        if self.model.random.random() < prob:
            self.has_press = True

class PrintDiffusionModel(mesa.Model):
    def __init__(self, place_nodes, nx_graph, base_rate=0.12, seed=None):
        super().__init__(seed=seed)
        self.grid = mesa.NetworkGrid(nx_graph)      # Bryant Place nodes as NetworkX nodes
        self.base_rate = base_rate
        for city in place_nodes:
            CityAgent(self, city.id, city.id == "place:mainz-1450",
                      city.state["gravitational_weight"])
        self.datacollector = mesa.DataCollector(
            model_reporters={"cities_with_press": lambda m: sum(a.has_press for a in m.agents)})

    def step(self):
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)

# RUN: 100 annual ticks = 1450–1550
model = PrintDiffusionModel(place_nodes, nx_graph, base_rate=0.12, seed=42)
model.run_for(100)

# COLLECT: write back to graph state via update_state_variable ONLY
results = model.datacollector.get_model_vars_dataframe()
final_cities = results["cities_with_press"].iloc[-1]
graph_state.update_state_variable("place:europe-west", "print_titles_per_capita",
    value=compute_per_capita(final_cities), wave_source="wave5_mesa_abm")
```

**Ground-truth validation**: Buringh & van Zanden (2009, *JEH* 69(2): 409-445) — 236 European cities had presses by 1500 (tick 50), book production doubling time dropping from 104 → 43 years post-1450. A calibrated run should show ~20 cities at tick 20, ~230 at tick 50. Eisenstein (1979, *The Printing Press as an Agent of Change*) establishes that commercially-connected cities (Venice, Paris) adopted before geographically-nearer but less-connected ones — validating `connectivity_weight` as the adoption-rate mechanism.

---

## LLM+ABM frontier review

### AgentSociety (arXiv 2502.08691, 2025)

**Pattern**: Mind-behavior split. LLMs handle agent cognition (reasoning, dialogue, attitude updates via Stream Memory perception log); ABM engine handles structural mechanics (gravity-model mobility, market clearing, environmental feedback). Psychological scaffolding (Maslow + Theory of Planned Behavior) constrains LLM outputs. Scale: 10,000+ agents, ~5M interactions/run. Validated against four real-world social experiments (polarization, UBI, hurricane response, inflammatory spread) with outcome alignment.

**Maturity**: Evaluated research prototype. Infrastructure (Ray + MQTT) is production-capable; economic sub-models simplified (no unemployment, investment, or firm competition).

**What it lets us do**: The Stream Memory pattern — structured perception log feeding LLM calls — maps directly to Prime Radiant's `<|signal|>` and `<|stress|>` primitive grammar tokens. Each ABM micro-step could emit typed perception events that feed the Gemma 3 reasoning layer without full LLM invocation every tick. The mind-behavior split also validates keeping retrieval in equation-based sub-models (PageRank), not LLM-driven graph traversal.

**MVP/v2 verdict**: Stream Memory as architectural inspiration = **MVP-adoptable**. Full LLM-driven agents = **v2-watch**.

### Project Sid (arXiv 2411.00114, 2024)

**Pattern**: PIANO (Parallel Information Aggregation via Neural Orchestration) — LLM agents in a shared Minecraft environment. Multiple cognitive modules (memory, action-awareness, goal-generation, social-awareness) run concurrently. A bottlenecked Cognitive Controller prevents action-versus-speech incoherence. Scale: 10–1000+ agents. Demonstrated: autonomous role specialization, constitutional rule formation and amendment, cultural/religious transmission across 500-agent populations.

**Maturity**: Early-stage prototype; no historical calibration. Agents recombine pretraining knowledge — no *de novo* innovations, no innate drives, no structured causal graph.

**What it demonstrates**: Population-density threshold for cultural transmission (memes spread in towns, not rural) directly validates the `connectivity_weight` mechanism above. Role specialization without explicit assignment validates Geels-niche formation as an ABM sub-dynamic.

**What it cannot do**: No historical calibration, no Bryant graph integration, no Pearl DAG coupling.

**MVP/v2 verdict**: **v2-watch**. Emergence demonstrated in principle; Prime Radiant needs historical grounding not present in Project Sid.

### AgentScen 2025 (2nd Workshop on Agent AI for Scenario Planning, IJCAI-25)

**Pattern**: LLM+NLP for automated scenario generation. LLMs parse textual datasets, identify emerging patterns, and generate alternative future narratives under uncertainty (VUCA paradigm). Application domains: business, healthcare, policy. Shared task (PBIG) for structured evaluation.

**Maturity**: Active research area. Business-domain focus, not historically-grounded simulation.

**What it signals**: LLM+scenario-planning integration is maturing. Future Prime Radiant versions could use LLM-steered agents to stress-test transition pathway hypotheses against Bryant's Modal Map.

**MVP/v2 verdict**: **v2-watch**. Not ready for MVP integration.

---

## Geels niche × ABM handoff

The highest-leverage ABM sub-dynamic is Geels-niche emergence, confirmed by direct dependency: Wave 4 Geels findings introduce `geels_level: enum {niche, regime, landscape}` as a Machine field and the `landscape_pressure` typed sub-class with an `intensity: float [0,1]` field. The ABM sub-model translates `landscape_pressure.intensity` into a global adoption-pressure parameter that modulates per-agent adoption probability. Early-adopter agents at `geels_level = niche` cross adoption thresholds under heterogeneous local conditions; the emergent fraction-adopted output flows back as `update_state_variable` on the niche machine's `heretic_density` field. When `heretic_density` crosses the Wave 0 DM threshold (>0.05 for DM shelter, >0.20 for LM lock-in per Geels Wave 4 LM landscape sensor), the transition-pathway detection logic in the DAG fires. This is a clean division of labor: the ABM generates the stochastic timing distribution; the DAG fires the transition when the Wave 0 threshold is crossed. A Geels-typed `landscape_pressure` node with `intensity > 0.65` (e.g., `fiat_progress_collapse` or `generative_ai_cognitive_automation` from the Wave 4 present-day inventory) acts as the initialization parameter that tips the ABM from slow niche growth into rapid cascade — exactly the technological-substitution pathway Geels & Schot (2007) associate with strong landscape pressure plus a mature niche.

---

## Source index

### Read by sub-subagents (delegated long content)

- Mesa docs site (mesa.readthedocs.io) — abstractions, API shape, Mesa 3.x changes → `notes/mesa-docs.md`
- Epstein & Axtell, *Growing Artificial Societies* (Brookings, 1996) — Sugarscape; generative thesis; emergence criteria → `notes/epstein-axtell-sugarscape.md`
- AgentSociety (arXiv 2502.08691) — LLM+ABM coupling, mind-behavior split, Stream Memory → `notes/agentsociety-2502.md`

### Read directly by this agent (short web content + search)

- Project Sid (arXiv 2411.00114) — PIANO architecture, 500-agent civilizational simulation → `notes/project-sid-2411.md`
- Masad & Kazil, SciPy 2015, DOI 10.25080/Majora-7b98e3ed-009 — original Mesa framework → `notes/masad-kazil-mesa-2015.md`
- ter Hoeven et al., JOSS 2025, DOI 10.21105/joss.07668 — Mesa 3 stable API → `notes/mesa-joss-2025.md`
- AgentScen 2025, IJCAI-25 workshop (sites.google.com/view/agentscen) — LLM+scenario planning → `notes/agentscen-2025.md`
- Buringh & van Zanden (2009), *JEH* 69(2): 409-445; Eisenstein (1979) via secondary; printing press diffusion data → `notes/printing-press-diffusion.md`

### Required reading from prior waves (read directly)

- Wave 0 findings.md — canonical state variables (23 vars); era timelines; `[CANON]/[EXTRAP]` convention
- Wave 1 Bryant findings.md — Machine/Place/Path schema; EditOp vocabulary; `gravitational_weight`; `geels_level` stub
- Wave 2 Pearl findings.md — SCM formalism; emergence as Pearl limit (§"What Pearl Does NOT Do", item 4)
- Wave 4 Geels findings.md — `landscape_pressure` schema; niche/regime/landscape typology; LM landscape sensor
