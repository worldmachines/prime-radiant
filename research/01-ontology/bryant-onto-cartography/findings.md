# Findings — Levi Bryant, *Onto-Cartography* (schema substrate)

**Agent**: Wave 1 / 01-ontology / bryant-onto-cartography  
**Source**: *Onto-Cartography: An Ontology of Machines and Media* (Edinburgh UP, 2014), Ch. 1, 6, 8; Larval Subjects blog; matiswiki notes.

---

## Schema (typed, with required fields and allowed values)

See `schema.py` for the authoritative Pydantic v2 implementation. Summary below.

### Machine (base class)

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | `str` | ✓ | namespaced: `"machine:arsenale-1500"` |
| `name` | `str` | ✓ | human label |
| `description` | `str` | — | |
| `machine_type` | `MachineType` | — | `corporeal \| incorporeal` |
| `substrate` | `SubstrateType` | — | `inanimate \| animate \| cognitive \| social \| semiotic` |
| `plasticity` | `PlasticityType` | — | `rigid \| plastic` |
| `gravitational_type` | `GravitationalType` | — | `bright \| dim \| dark \| rogue \| satellite \| black_hole` (relational/cached) |
| `has_interiority` | `bool` | — | `True` = "for-itself" machine; monitors own states |
| `founded` | `int` | — | year CE (negative = BCE) |
| `dissolved` | `int` | — | |
| `temporal_rate` | `float` | — | Bryant Ch. 6: inputs processed per year |
| `world_machine_phase` | `WorldMachinePhase` | — | `dawn \| day \| dusk` |
| `pace_layer` | `PaceLayer` | — | `nature \| culture \| governance \| infrastructure \| commerce \| fashion` |
| `cynefin_regime` | `CynefinRegime` | — | `clear \| complicated \| complex \| chaotic` |
| `wallerstein_position` | `WorldSystemPosition` | — | `core \| semi_periphery \| periphery` |
| `secular_cycle_phase` | `str` | — | Wave 2 stub: Turchin `integrative \| disintegrative` |
| `tep_phase` | `str` | — | Wave 3 stub: Perez `installation \| deployment` |
| `geels_level` | `str` | — | Wave 4 stub: `niche \| regime \| landscape` |
| `inputs` | `list[Throughput]` | — | |
| `outputs` | `list[Throughput]` | — | |
| `state_variables` | `list[StateVariable]` | — | populated per Wave |
| `place_id` | `str` | — | containment pointer |

### Place(Machine)

Adds: `is_place=True`, `lat`, `lon`, `spatial_extent`, `contained_machine_ids`.

**Design decision**: Place IS a Machine (flat ontology; Bryant p.233: "there are only worlds composed entirely of machines and couplings between machines which are themselves machines"). Separate subclass for query ergonomics only. The ontological distinction is functional: a Place's internal relations are severable without destroying the ecology; a tight Machine's internal relations, if severed, destroy the machine itself.

### Path(Machine)

Adds: `is_path=True`, `source_id` (required), `target_id` (required), `path_type`, `relation_type`, `bidirectional`, `gravitational_weight`, `throughputs`.

**Design decision**: Path IS a Machine (hyperedge). Bryant p.143: "Paths are not something other than machines that flow along them, but rather are themselves densities and fluid vectors produced by other machines." Encoding as a Machine subclass with `source_id`/`target_id` preserves this without requiring a separate edge table. Path types: `corporeal` (roads, sea routes, ocean currents), `technological` (radio, cables), `semiotic` (passports, legal categories, diplomatic rights), `energetic` (power grids, metabolic flows). See Bryant p.149.

**Gravity/power encoding**: `gravitational_weight: float` on Path (path strength); `gravitational_type` enum on Machine (relational network position). The `gravitational_type` is never set independently by an editor — it is a derived/cached annotation recomputed from topology after any structural edit.

**Symbiotic vs. parasitic**: `RelationType` enum on Path (`symbiotic | parasitic | competitive | neutral`).

### Throughput

Fields: `name`, `flow_type` (`energy | matter | information | semiotic | capital`), `quantity`, `unit`, `description`.

### StateVariable

Fields: `name`, `value`, `unit`, `wave_source`.

`wave_source` tracks which research wave originated the variable (e.g., `"wave0"` for Rao/world-machines state variables). Downstream agents must not overwrite variables from earlier waves without explicit supersede logic.

---

## Worked Example: Venice 1500

All four objects are instantiated in `VENICE_1500_EXAMPLE` in `schema.py` and serialized cleanly by the `__main__` block.

**Venice** (`Place`): Adriatic hub c.1500. `bright` gravity (dominant commercial node), `plastic` plasticity (adaptable trade network), `day` WM phase (pre-Modernity commercial machine at peak), `governance` pace layer (Doge-council structure), `complex` Cynefin, `core` Wallerstein. State variables: `legibility_coverage=0.72`, `class_agency_ratio=2.1`, `wallerstein_centrality=0.88`.

**Arsenale di Venezia** (`Machine`): State shipyard, Europe's largest industrial complex. `rigid` plasticity (fixed production process), `satellite` gravity (orbits the Venetian state machine), `infrastructure` pace layer. Inputs: timber, skilled labor, iron fittings. Outputs: war galleys, naval capacity. `temporal_rate=365.0` (daily production decisions).

**Venice–Constantinople route** (`Path`, corporeal): Bidirectional, symbiotic. `dusk` WM phase (route degraded post-1453 Ottoman conquest but not severed). `gravitational_weight=0.85`. Silver east; silks west. `secular_cycle_phase=disintegrative`.

**Venice–Alexandria route** (`Path`, corporeal): Unidirectional, parasitic. Venice extracts spice re-export margin without producing spices. `rigid` (Ottoman Levant control = path constraint). `gravitational_weight=0.90`.

---

## Machine Typology ↔ Dawn / Day / Dusk Mapping

The gravitational typology (bright / dim / dark / rogue / satellite / black_hole) and the plasticity typology (rigid / plastic) map onto the world-machine lifecycle as follows.

### Dawn machine → rogue + plastic

A Dawn machine erupts into existing assemblages from outside the current order, transforming relations without having been invited. Bryant defines rogue objects as those that "pass in and out of assemblages, breaking with relations, as well as modifying relations in the assemblages into which they enter." This is precisely the Dawn machine's mode: Spinoza inside late Scholasticism, Gutenberg inside manuscript culture, generative AI inside late Modernity. `plasticity=plastic` reflects the Dawn machine's unfinished structure — it is still reorganizing around its own outputs, not yet consolidated.

### Day machine → bright + rigid (increasingly)

A Day machine is the gravitational hub of its era. Bright objects "exercise gravity that influences and defines the paths of most other objects in their vicinity." Rigidity increases as the machine consolidates: processes become legible, roles fixed, institutions calcified. The Modernity Machine at Day peak (1700–1900): `bright`, `rigid`, `complicated` Cynefin (optimization possible within known constraints).

### Dusk machine → bright→dim + rigid + no plasticity

A Dusk machine retains its infrastructure (still bright in legacy networks) but loses the capacity to attract new satellites. Its rigidity, once a feature (standardization), becomes a liability: it cannot reorganize in response to the Dawn machine's path-rerouting. The "energetic zombie" (Rao) = machine still running its operations but no longer generating the outputs that justified its existence. `gravitational_type` degrades: bright → satellite → dim as the network topology shifts around it.

### Bracketing as path-rerouting

The Divergence Machine "brackets" the Modernity Machine rather than subverting it. In Bryant's topological framework, bracketing is not deconstruction but de-centering: the DM creates new paths that bypass MM's choke points (its bright objects), making them progressively dim. The MM's legibility apparatus (state bureaucracies, credentialing systems, standardized media) becomes dim not because it is destroyed but because new paths route around it. The simulator operationalizes this as: `reroute_path` operations that shift `target_id` from MM-controlled Places to DM-controlled Places, gradually reducing MM nodes' `gravitational_weight` connections and triggering a `gravitational_type` recomputation from `bright` to `satellite`.

---

## Pre-1800 Applicability — Per-Machine Assessment

Bryant develops onto-cartography through contemporary examples (fiber optic cables, DSM categories, company scrip) but the ontology is explicitly presented as universal — "there are only machines and couplings between machines." Assessment per machine type:

**Corporeal inanimate machines (roads, aqueducts, sea routes, walls)**: Fully applicable to all historical periods. The Roman road network, the Grand Canal, the Silk Road are corporeal paths in Bryant's sense. No theoretical adjustment needed.

**Corporeal animate machines (armies, agrarian populations, ecosystems)**: Fully applicable. A 13th-century Mongol cavalry unit is a machine with specific throughputs (horses, fodder, information flows) and temporal rates (rate of advance per season).

**Incorporeal semiotic machines (legal codes, canonical texts, currencies)**: Fully applicable and historically pervasive. The Magna Carta (1215), the Quran (7th c.), Justinian's *Corpus Juris Civilis* (6th c.) are incorporeal machines in Bryant's sense: iterable, retaining identity across material instantiations, exercising gravity on assemblages without being reducible to any particular copy. The condition for applicability is script — once writing exists, incorporeal machines exist.

**Social machines (empires, guilds, city-states)**: Fully applicable. The Ottoman Porte, the Hanseatic League, Song Dynasty bureaucracy are social machines. The challenge is measurement: the `state_variables` (e.g., `legibility_coverage`) are harder to pin for pre-statistical periods. Recommended practice: use qualitative ordinal values with wide uncertainty bounds for pre-1600 nodes, flagged as `[EXTRAP]` following Wave 0 convention.

**Cognitive machines (universities, epistemological systems, philosophical schools)**: Applicable with care. The medieval university (Bologna 1088, Paris 1150) is a cognitive machine — a system of operations for producing trained knowers. Aristotelian scholasticism is an incorporeal cognitive machine that exercises gravity on the European intellectual network from ~1200–1600. Pre-Columbian Cahokia poses a harder case: the absence of writing limits incorporeal machine density, but corporeal machines (mound complexes, maize agriculture, river-path networks) operate as fully as anywhere. The machine/place/path triad applies; the data coverage does not.

**Position**: The triad is ontologically universal. The limit is epistemological: we can only populate `state_variables` for periods that left legible records. Simulator should carry a `legibility_overhead` penalty for pre-1600 nodes (following Wave 0 recommendation: uncertainty multiplier ≥2× for non-European nodes before ~1600).

---

## Map Types Operationalized — UI Layers vs. Queries

Bryant Ch. 8, pp. 257–267, defines four practices within geophilosophical cartography. Below each is pinned as a concrete simulator component.

### 1. Topographical map (Bryant p.259)

> "A sort of snapshot of worlds or assemblages at a particular point in time."

Four sub-elements the topographer must track: (a) bright objects and their satellites; (b) machine linkages and flows between them; (c) energy sources each machine draws on; (d) material outputs produced.

**Operationalization**: **UI layer** — current-state graph view. Query: `GET /snapshot?time=T&place_id=P` returns all Machines, Places, Paths at time T within scope P, rendered as a node-link diagram with `gravitational_weight` as edge thickness and `gravitational_type` as node color. This is the default view of the Prime Radiant display.

### 2. Genetic map (Bryant p.263)

> "Genetic maps chart the genesis or history of how particular worlds came to be."

Two functions: (a) epoché — defamiliarizes the present by showing assemblages that no longer seem natural or necessary; (b) reveals contingency — "things have been otherwise, and therefore they are not a product of 'nature' in the pre-Darwinian sense." Exemplars: Marx (*Capital* as historical analysis), Braudel, DeLanda.

**Operationalization**: **Query mode** — backward temporal lineage traversal. Query: `GET /lineage/{machine_id}?depth=N` returns a temporal DAG of predecessor machines/paths that produced the current assemblage. The Prime Radiant's "how did we get here" query. Edges in the DAG are `Path` objects with `path_type=semiotic` or `corporeal` depending on what mediated the historical coupling.

### 3. Vector map (Bryant p.264–265)

> "Vector maps are mappings of the future based on gravitational tendencies operating in the present. They are maps — always fallible — that allow us to anticipate the future."

Exemplars: James Hansen (climate trajectories), Marx (*Capital* as trajectory projection), Philip K. Dick (surveillance futures). Bryant explicitly marks these as fallible anticipations, not predictions.

**Operationalization**: **UI layer** — directional flow tensor overlay on the topographical view. Query: `POST /simulate?mode=vector&steps=N` extrapolates current machine interactions N steps forward under the assumption of no external interventions. Returns a probability-weighted trajectory graph. This is the Prime Radiant's "where is this going" function — "a model, not a prediction" (per the Asimov frame).

### 4. Modal map (Bryant p.266)

> "Modal maps chart how we might actively produce a particular future were we to add or subtract certain machines populating an ecology. They are a sort of synthesis of topographical maps and vector maps."

Domain: activists, militants, generals. The question is "how would we have to change the existing assemblage to produce this world?"

**Operationalization**: **LLM constraint query** — the Prime Radiant's core intervention function. Query: `POST /modal-query` with a set of proposed `EditOp`s (machine additions/deletions, path reroutings). Returns: (a) the resulting vector map under the proposed intervention, (b) which `gravitational_type` assignments change, (c) which world-machine phase transitions become more or less probable. This is the "revisable plan" function that makes the Prime Radiant a living document rather than a prediction.

---

## Edit-Language for LLM Proposal Agent

The `EditOp` enum in `schema.py` defines well-formed edits. Constraints and predicates:

| Operation | Precondition | Notes |
|---|---|---|
| `add_machine(m: Machine)` | None | New machine enters as `dark` (no relations); `gravitational_type` recomputed after first path added |
| `delete_machine(id)` | No dependent Path with this machine as source/target | If dependent paths exist, must `delete_path` or `reroute_path` first |
| `add_path(p: Path)` | `source_id` and `target_id` exist | Triggers `gravitational_type` recomputation for connected nodes |
| `delete_path(id)` | Path exists | Bryant's deconstruction: severs structural coupling |
| `change_throughput(machine_id, throughput)` | Machine exists | Approximate energy balance check on outputs |
| `split_machine(id, parts: list[Machine])` | Parts must collectively inherit all external paths | Conservation: all external `source_id`/`target_id` references must be updated |
| `merge_machines(ids, result: Machine)` | All ids exist | Result inherits union of all external paths; internal paths deleted |
| `reroute_path(path_id, new_target_id)` | Both path and new target exist | Core DM-bracketing-MM operation |
| `update_state_variable(machine_id, sv)` | Machine exists | `wave_source` field must be set; earlier waves' variables not overwritten |

**Consistency predicates** (flag, not hard block):
- Deleting a `bright` object without rerouting its satellites → orphan warning.
- `gravitational_type` is never set by `add_machine` directly — always derived.
- `temporal_rate` must be `> 0`.
- A `Place` must not appear as `source_id` or `target_id` in a `Path` unless it is the Place the Path exits from/arrives at.
- `dissolve_year` must be greater than `founded` if both set.

**Well-formedness under Bryant's ontology**: An edit violates topological constraints if it assumes action at a distance — i.e., if it creates an effect between two machines without an explicit mediating Path. The LLM agent should be prompted: "no machine can affect another without a path between them."

---

## Open Theoretical Questions

**1. Gravitational type recomputation trigger.** `gravitational_type` is relational and cached. The schema stores it as an annotation on Machine, but the simulator must define: when is it recomputed? After every `add_path` / `delete_path`? On a time-step schedule? The recomputation algorithm (PageRank-style on the path graph weighted by `gravitational_weight`) is not specified in this schema — left for the graph engine to implement.

**2. Temporal heterogeneity is underspecified.** `temporal_rate` is a single float — a crude approximation of Bryant's genuine temporal pluralism (Ch. 6: "time is the rate at which a machine can receive inputs and carry out operations"). Bryant's argument is that machines with radically different temporal rates (the Amish and the stock market) inhabit effectively different worlds even when spatially proximate. A production simulator would need heterogeneous clocks — different machines advancing at different rates within each tick. The `temporal_rate` field creates the hook; the simulation engine must honor it.

**3. Incorporeal machines lack instantiation tracking.** The schema has `machine_type=incorporeal` but does not track which corporeal machines are currently instantiating the incorporeal one. Bryant p.235: incorporeal machines are *iterable* — their existence depends on corporeal media. A many-to-many `instantiated_by: list[str]` relation is architecturally needed. Left for Wave 5 (network/information layer) if the schema proves insufficient.

**4. Place/Machine boundary fluidity.** The schema resolves Place as a Machine subclass. In practice, real assemblages resist stable classification: Venice is a Machine (with tight internal relations that, if severed, destroy it) AND a Place (a container for the Arsenale, the Rialto, etc.). The current design treats this as a modeler's choice — flag the node as `is_place=True` when the containment function is primary. Edge cases (an empire as a Place that is also a Machine) will require the LLM agent to pick the dominant function and note the tension in `description`.

**5. Liveness and for-itself machines.** Bryant's distinction between "for-itself" machines (those that monitor and regulate their own states, paying themselves first) and other machines anticipates Rao's Liveness Machine. The `has_interiority` boolean captures this. But the LM's proposed core optimization — capture-resistance, self-organized criticality, "a process condition in which time tells memory how to grow" — is not representable as a state variable. The `memory_time_coupling_score` variable from Wave 0 is a proxy. This is the hardest open question for the simulator: the LM may require a qualitatively different formalism, not just additional state variables.

**6. Deconstruction as a practice is underrepresented.** Bryant's geophilosophy has three practices: cartography, deconstruction, terraformation. The edit-language covers cartography (add/remove nodes) and terraformation (build new assemblages) but deconstruction — specifically severing energetic dependencies to open freedom of movement for captured satellites — lacks a dedicated operation with political intentionality. `delete_path` is the mechanical correlate but misses Bryant's normative dimension: deconstruction targets specific relations to liberate specific machines. A `deconstruct_path(path_id, freed_machine_id)` operation could be added without schema changes, as a named composition of `delete_path` + `update_state_variable` on the freed machine.
