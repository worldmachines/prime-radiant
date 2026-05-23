# Notes from Pilot Findings — Bryant Onto-Cartography v1

Source: `research/01-ontology/bryant-onto-cartography/findings.md` (2743 words) + `schema.py` (pilot code)

## What the pilot got right (carry forward)

### Architectural decisions (all confirmed correct)

1. **Place IS Machine** — "there are only worlds composed entirely of machines and couplings between machines which are themselves machines" (Bryant p.233). Separate subclass for query ergonomics only. Functional distinction: a Place's internal relations are *severable* without destroying the ecology; a tight Machine's internal relations, if severed, destroy the machine.

2. **Path IS Machine (hyperedge)** — Bryant p.143: "Paths are not something other than machines that flow along them, but rather are themselves densities and fluid vectors produced by other machines." Encoding as Machine subclass with `source_id`/`target_id` preserves ontological status as machine.

3. **`gravitational_type` is relational/cached, never set directly** — it is derived from network topology after any structural edit. Never a causal primitive.

4. **`symbiotic/parasitic` as RelationType enum on Path** — not a separate Relation object.

5. **`gravitational_weight: float` on Path** (path strength); `gravitational_type` enum on Machine (network position).

### Field list from pilot (Machine base)

22 fields confirmed: id, name, description, machine_type, substrate, plasticity, gravitational_type, has_interiority, founded, dissolved, temporal_rate, world_machine_phase, pace_layer, cynefin_regime, wallerstein_position, secular_cycle_phase, tep_phase, geels_level, inputs, outputs, state_variables, place_id

### Place additional fields

is_place=True, lat, lon, spatial_extent, contained_machine_ids

### Path additional fields

is_path=True, source_id (required), target_id (required), path_type, relation_type, bidirectional, gravitational_weight, throughputs

### Throughput fields: name, flow_type, quantity, unit, description
### StateVariable fields: name, value, unit, wave_source

### Enums confirmed

- MachineType: corporeal | incorporeal
- SubstrateType: inanimate | animate | cognitive | social | semiotic
- PlasticityType: rigid | plastic
- GravitationalType: bright | dim | dark | rogue | satellite | black_hole
- WorldMachinePhase: dawn | day | dusk
- PaceLayer: nature | culture | governance | infrastructure | commerce | fashion
- CynefinRegime: clear | complicated | complex | chaotic
- WorldSystemPosition: core | semi_periphery | periphery
- PathType: corporeal | technological | semiotic | energetic
- RelationType: symbiotic | parasitic | competitive | neutral
- FlowType: energy | matter | information | semiotic | capital
- MapType: topographical | genetic | vector | modal
- EditOp: add_machine | delete_machine | add_path | delete_path | change_throughput | split_machine | merge_machines | reroute_path | update_state_variable

## What the pilot did WRONG or THIN (must fix in v2)

1. **Venice 1500 in prose paragraphs** — findings.md describes Venice in narrative paragraphs, not tables. v2 must have every field as a markdown table row with concrete value.

2. **`schema.py` is the "authoritative form"** — findings.md explicitly defers: "See `schema.py` for the authoritative Pydantic v2 implementation." This violates the no-code rule and makes findings.md non-standalone. v2 must make markdown tables the authority; schema.py deleted.

3. **Wave 0 state variables not fully integrated** — findings.md mentions `legibility_coverage` and `class_agency_ratio` in Venice example but doesn't document the full set of 8 MM + 8 DM + 7 LM variables. v2 must enumerate all 23 in schema tables.

4. **`regime` field naming** — pilot uses `cynefin_regime` but Wave 0 spec requires `regime`. Need to reconcile (keep both? alias?). Decision: keep `regime` as the canonical field name per Wave 0; note that `cynefin_regime` in pilot code maps to same concept.

5. **`machine_lifespan` not on Machine schema** — Wave 0 marks this as required. Must add to Machine base.

6. **`class_agency_ratio` in Venice example is wrong field name** — Wave 0 defines `class_agency_delta` (float[6] for 6 bilateral relations). Pilot uses `class_agency_ratio` which doesn't match. v2 must fix.

7. **Source citations thin** — findings.md cites some Bryant page refs but not consistently. v2 needs page refs throughout schema tables.

## Venice 1500 concrete values from pilot schema.py (extract for tables)

### Venice (Place)
- id: "place:venice-lagoon-1500"
- machine_type: corporeal
- substrate: social
- plasticity: plastic
- gravitational_type: bright
- has_interiority: True
- founded: 421 CE
- temporal_rate: 50.0 (significant policy decisions/yr)
- world_machine_phase: day
- pace_layer: governance
- cynefin_regime/regime: complex
- wallerstein_position: core
- secular_cycle_phase: integrative
- tep_phase: null
- geels_level: regime
- lat: 45.44, lon: 12.33
- spatial_extent: "city-state"
- contained_machine_ids: [arsenale-1500, rialto-market-1500, doge-palace-1500]
- state_variables: legibility_coverage=0.72, class_agency_delta[avg]=2.1 (pilot: class_agency_ratio), wallerstein_centrality=0.88

### Arsenale di Venezia (Machine)
- id: "machine:arsenale-1500"
- machine_type: corporeal
- substrate: inanimate (production facility)
- plasticity: rigid
- gravitational_type: satellite
- has_interiority: False
- founded: 1104 CE
- temporal_rate: 365.0 (daily production decisions)
- world_machine_phase: day
- pace_layer: infrastructure
- regime: complicated
- wallerstein_position: core
- secular_cycle_phase: integrative
- geels_level: regime
- place_id: "place:venice-lagoon-1500"
- inputs: timber(10000 tonnes/yr), skilled_labor(3000 workers), iron_fittings(500 tonnes/yr)
- outputs: war_galleys(100 ships/yr), naval_capacity(descriptive)
- state_variables: production_throughput=1.0 galleys/day, legibility_coverage=0.85

### Venice–Constantinople route (Path)
- id: "path:venice-constantinople-1500"
- machine_type: corporeal
- substrate: inanimate
- plasticity: plastic
- gravitational_type: bright
- has_interiority: False
- founded: 1082 CE
- temporal_rate: 12.0 (voyages/yr)
- world_machine_phase: dusk
- pace_layer: commerce
- regime: complicated
- wallerstein_position: core
- secular_cycle_phase: disintegrative
- source_id: "place:venice-lagoon-1500"
- target_id: "place:constantinople-1500"
- path_type: corporeal
- relation_type: symbiotic
- bidirectional: True
- gravitational_weight: 0.85
- throughputs: silver_bullion(50000 ducats/yr), eastern_silks(200 tonnes/yr)

### Venice–Alexandria route (Path)
- id: "path:venice-alexandria-1500"
- machine_type: corporeal
- substrate: inanimate
- plasticity: rigid
- gravitational_type: satellite
- has_interiority: False
- founded: ~1000 CE
- temporal_rate: 4.0 (voyages/yr)
- world_machine_phase: dusk
- pace_layer: commerce
- regime: complicated
- wallerstein_position: core
- secular_cycle_phase: disintegrative
- source_id: "place:venice-lagoon-1500"
- target_id: "place:alexandria-1500"
- path_type: corporeal
- relation_type: parasitic
- bidirectional: False
- gravitational_weight: 0.90
- throughputs: spices(500 tonnes/yr), silver(30000 ducats/yr)

## Open questions from pilot (carry forward)

1. gravitational_type recomputation trigger
2. temporal heterogeneity underspecified (temporal_rate is crude)
3. incorporeal machines lack instantiated_by tracking
4. Place/Machine boundary fluidity
5. Liveness and for-itself machines
6. Deconstruction as a practice is underrepresented
