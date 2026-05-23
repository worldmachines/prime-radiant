# Findings — Levi Bryant, *Onto-Cartography* (schema substrate)

**Agent**: Wave 1 v2 / 01-ontology / bryant-onto-cartography  
**Sources**: *Onto-Cartography* (Edinburgh UP, 2014) full PDF (Ch.1,6,7,8); Larval Subjects blog (6 posts); NDPR review (Bannon 2015); matiswiki concept notes (7 files); Wave 0 findings.md.

---

## Schema (typed, with required fields and allowed values)

### Enums (exhaustive)

| Enum | Members |
|---|---|
| `MachineType` | `corporeal \| incorporeal` |
| `SubstrateType` | `inanimate \| animate \| cognitive \| social \| semiotic` |
| `PlasticityType` | `rigid \| plastic` |
| `GravitationalType` | `bright \| dim \| dark \| rogue \| satellite \| black_hole` |
| `WorldMachinePhase` | `dawn \| day \| dusk` |
| `PaceLayer` | `nature \| culture \| governance \| infrastructure \| commerce \| fashion` |
| `Regime` | `clear \| complicated \| complex \| chaotic` |
| `WorldSystemPosition` | `core \| semi_periphery \| periphery` |
| `PathType` | `corporeal \| technological \| semiotic \| energetic` |
| `RelationType` | `symbiotic \| parasitic \| competitive \| neutral` |
| `FlowType` | `energy \| matter \| information \| semiotic \| capital` |
| `MapType` | `topographical \| genetic \| vector \| modal` |
| `EditOp` | `add_machine \| delete_machine \| add_path \| delete_path \| change_throughput \| split_machine \| merge_machines \| reroute_path \| update_state_variable` |

---

### Machine (base)

| Field | Type | Required | Allowed values / range / unit | Source |
|---|---|---|---|---|
| `id` | `str` | ✓ | namespaced: `"machine:arsenale-1500"` | schema convention |
| `name` | `str` | ✓ | human label | — |
| `description` | `str` | — | free text | — |
| `machine_type` | `MachineType` | ✓ | `corporeal \| incorporeal` | Bryant p.6; p.26-28 |
| `substrate` | `SubstrateType` | ✓ | `inanimate \| animate \| cognitive \| social \| semiotic` | Bryant p.38; matiswiki |
| `plasticity` | `PlasticityType` | ✓ | `rigid \| plastic` | Bryant p.50-53 |
| `gravitational_type` | `GravitationalType` | — | `bright \| dim \| dark \| rogue \| satellite \| black_hole`; **derived/cached — never set directly** | Bryant Ch.7 pp.197-211 |
| `has_interiority` | `bool` | ✓ | `True` = "for-itself" machine; monitors own states | Bryant pp.57-65 |
| `founded` | `int` | — | year CE (negative = BCE) | — |
| `dissolved` | `int` | — | year CE | — |
| `temporal_rate` | `float` | — | significant inputs processed per year; range 0.001–100,000 | Bryant p.158 |
| `machine_lifespan` | `int` | ✓ | expected total lifespan in years; range 100–100,000 | Wave 0 findings |
| `world_machine_phase` | `WorldMachinePhase` | ✓ | `dawn \| day \| dusk` | Wave 0 findings |
| `pace_layer` | `PaceLayer` | ✓ | `nature \| culture \| governance \| infrastructure \| commerce \| fashion` | Stewart Brand layers |
| `regime` | `Regime` | ✓ | `clear \| complicated \| complex \| chaotic`; MM=complicated, DM=complex, LM=chaotic | Wave 0 findings; Cynefin |
| `wallerstein_position` | `WorldSystemPosition` | — | `core \| semi_periphery \| periphery` | Wallerstein |
| `secular_cycle_phase` | `str` | — | Wave 2 stub: Turchin `integrative \| disintegrative` | Wave 2 |
| `tep_phase` | `str` | — | Wave 3 stub: Perez `installation \| deployment` | Wave 3 |
| `geels_level` | `str` | — | Wave 4 stub: `niche \| regime \| landscape` | Wave 4 |
| `inputs` | `list[Throughput]` | — | — | — |
| `outputs` | `list[Throughput]` | — | — | — |
| `state_variables` | `list[StateVariable]` | — | Wave 0 canonical names; see repertoire below | Wave 0 findings |
| `place_id` | `str` | — | containment pointer → Place.id | — |

**Required fields rationale**: `machine_type`, `substrate`, `plasticity`, `has_interiority` are Bryant's own ontological primitives. `world_machine_phase`, `pace_layer`, `regime`, `machine_lifespan` are required by Wave 0 specification.

---

### Place (extends Machine)

A Place IS a Machine. Bryant (p.114): "A world is an ecology of loosely coupled machines linked by machines without any of these machines totalizing world." Place = a stable topological field produced by machine-couplings at a location, itself a machine-assemblage. Separate subclass for containment-query ergonomics only.

**Functional distinction from tight Machine**: A Place's internal relations are *severable* without destroying the ecology. A tight Machine's internal relations, if severed, destroy the machine itself.

| Additional field | Type | Required | Allowed values |
|---|---|---|---|
| `is_place` | `bool` | ✓ | `True` (discriminator) |
| `lat` | `float` | — | −90.0 to +90.0 degrees |
| `lon` | `float` | — | −180.0 to +180.0 degrees |
| `spatial_extent` | `str` | — | `city \| city-state \| region \| empire \| continent` |
| `contained_machine_ids` | `list[str]` | — | references to Machine.id or Path.id |

---

### Path (extends Machine)

A Path IS a Machine. Bryant (p.143): "Space is conceived of as a network of paths between machines or nodes produced by machines." Paths are "densities and fluid vectors produced by other machines" — they are simultaneously edges (connecting machines) AND nodes (machines in their own right that transform what flows through them). Implementation: Machine subclass with `source_id`/`target_id` = hyperedge.

Path types (Bryant p.143/149): corporeal (roads, ocean currents, hallways), technological (radio waves, telecoms, capital flows), semiotic (passports, legal categories, DSM classifications, racial designations), energetic (power grids, metabolic flows).

| Additional field | Type | Required | Allowed values |
|---|---|---|---|
| `is_path` | `bool` | ✓ | `True` (discriminator) |
| `source_id` | `str` | ✓ | references Machine.id or Place.id |
| `target_id` | `str` | ✓ | references Machine.id or Place.id |
| `path_type` | `PathType` | ✓ | `corporeal \| technological \| semiotic \| energetic` |
| `relation_type` | `RelationType` | ✓ | `symbiotic \| parasitic \| competitive \| neutral` |
| `bidirectional` | `bool` | ✓ | `True \| False` |
| `gravitational_weight` | `float` | ✓ | [0.0, 1.0]; path strength |
| `throughputs` | `list[Throughput]` | — | flows along this path |

---

### Throughput

| Field | Type | Required | Notes |
|---|---|---|---|
| `name` | `str` | ✓ | e.g., `"timber"`, `"silver_bullion"` |
| `flow_type` | `FlowType` | ✓ | `energy \| matter \| information \| semiotic \| capital` |
| `quantity` | `float` | — | numeric magnitude |
| `unit` | `str` | — | e.g., `"tonnes/yr"`, `"ducats/yr"`, `"workers"` |
| `description` | `str` | — | qualitative gloss |

---

### StateVariable

| Field | Type | Required | Notes |
|---|---|---|---|
| `name` | `str` | ✓ | snake_case; use Wave 0 canonical names below |
| `value` | `float` | ✓ | numeric |
| `unit` | `str` | — | e.g., `"fraction"`, `"bits"`, `"count"` |
| `wave_source` | `str` | ✓ | `"wave0"`, `"wave2_turchin"`, etc. |
| `canon_flag` | `str` | — | `"[CANON]"`, `"[EXTRAP]"`, or null |

**Wave 0 canonical state variable repertoire (all 23 — must use these exact names)**

*MM variables (8):*
`legibility_coverage` (float [0,1]), `cadastral_coverage` (float [0,1]), `print_titles_per_capita` (float, titles/1000ppl/yr), `fiat_progress_credibility` (float [0,1]), `class_agency_delta` (float[6] [-1,+1]), `mm_byproduct_load` (enum: low|moderate|high|critical), `narrative_coherence` (float [0,1]), `excess_complexity_index` (int, count)

*DM variables (8):*
`pluralism_index` (float, Shannon entropy in bits), `argument_of_progress_adoption` (float [0,1]), `push_fragmentation_count` (int, count), `ontological_doubt_prevalence` (float [0,1]), `zombie_persistence_index` (float [0,1]), `plasticity_demand` (float, normalized rate), `heretic_density` (float, fraction), `regime` (enum — note: also a Machine field; when used as StateVariable, tracks assemblage-level Cynefin regime)

*LM variables (7, all carry canon_flag):*
`capture_resistance_index` ([CANON], float [0,1]), `generative_ai_soc_proximity` ([CANON-framing/EXTRAP-values], float [0,1]), `new_nature_density` ([CANON-concept/EXTRAP-metric], float), `liveness_temporal_coupling` ([CANON-def/EXTRAP-measurement], float [0,1]), `rewilding_fraction` ([CANON-def/EXTRAP-metric], float [0,1]), `self_organized_criticality_proximity` ([EXTRAP], float [0,1]), `machine_lifespan` ([CANON-trend/EXTRAP-LM], int years)

---

### Architectural decisions (pinned)

| Decision | Justification |
|---|---|
| **Place IS Machine** | Bryant's flat ontology (p.114): only machines and couplings between machines. Subclass for query ergonomics; functional distinction is severable (Place) vs. tight (Machine) internal relations. |
| **Path IS Machine (hyperedge)** | Bryant p.143: paths are "produced by machines" and are themselves machines; they transform what flows through them. Implemented as Machine subclass with source_id/target_id. |
| **`gravitational_type` is derived/cached** | Relational and transitory, not intrinsic (p.198): "one and the same machine can be one type of object in one assemblage and another type in another." Recomputed from network topology after any structural edit; never set independently by editor. |
| **`symbiotic/parasitic` as RelationType on Path** | Simplest encoding of Bryant's relational typology; avoids separate Relation object table. |
| **`heavy/light` not a schema field** | Bryant does not use "heavy"/"light" as explicit technical terms. The distinction is inferential from the gravitational typology (heaviness ≈ high gravitational_weight + many satellite dependencies). Implemented as query over gravitational_weight distribution, not a stored field. |
| **`regime` = canonical Wave 0 name** | Wave 0 spec mandates `regime`. Pilot used `cynefin_regime` — same concept; reconciled to `regime` in v2. |

---

## Worked example: Venice 1500

Four Bryant-ontological objects fully instantiated. Every field populated.

### Venice (Place)

| Field | Value |
|---|---|
| `id` | `"place:venice-lagoon-1500"` |
| `name` | `"Venice"` |
| `description` | `"Lagoon city-state at peak commercial and naval power c.1500. Adriatic hub; dominant spice re-exporter to northern Europe. Bright object in proto-MM commercial network."` |
| `machine_type` | `corporeal` |
| `substrate` | `social` |
| `plasticity` | `plastic` |
| `gravitational_type` | `bright` (derived) |
| `has_interiority` | `True` (Doge-council monitors and adjusts own operations) |
| `founded` | `421` (CE, traditional founding) |
| `dissolved` | `null` (still operating 1500) |
| `temporal_rate` | `50.0` (significant governance decisions/yr) |
| `machine_lifespan` | `1400` (est. ~421–1797 CE = ~1376 yr total arc) |
| `world_machine_phase` | `day` |
| `pace_layer` | `governance` |
| `regime` | `complex` |
| `wallerstein_position` | `core` |
| `secular_cycle_phase` | `"integrative"` |
| `tep_phase` | `null` |
| `geels_level` | `"regime"` |
| `is_place` | `True` |
| `lat` | `45.44` |
| `lon` | `12.33` |
| `spatial_extent` | `"city-state"` |
| `contained_machine_ids` | `["machine:arsenale-1500", "machine:rialto-market-1500", "machine:doge-palace-1500"]` |
| `place_id` | `null` (top-level Place) |

**State variables (Venice):**

| name | value | unit | wave_source | canon_flag |
|---|---|---|---|---|
| `legibility_coverage` | 0.72 | fraction | wave0 | null |
| `class_agency_delta` | [−0.3, −0.4, −0.5, −0.1, −0.2, −0.2] | [-1,+1] per relation | wave0 | null |
| `fiat_progress_credibility` | 0.65 | fraction | wave0 | null |
| `narrative_coherence` | 0.70 | fraction | wave0 | null |

---

### Arsenale di Venezia (Machine)

| Field | Value |
|---|---|
| `id` | `"machine:arsenale-1500"` |
| `name` | `"Arsenale di Venezia"` |
| `description` | `"State shipyard — Europe's largest industrial complex c.1500. Peak output ~one galley per day. Satellite to the Venetian state (doge-palace-1500)."` |
| `machine_type` | `corporeal` |
| `substrate` | `inanimate` |
| `plasticity` | `rigid` |
| `gravitational_type` | `satellite` (derived; orbits Venice state) |
| `has_interiority` | `False` |
| `founded` | `1104` |
| `dissolved` | `null` |
| `temporal_rate` | `365.0` (daily production decisions) |
| `machine_lifespan` | `800` (est. operating lifespan) |
| `world_machine_phase` | `day` |
| `pace_layer` | `infrastructure` |
| `regime` | `complicated` |
| `wallerstein_position` | `core` |
| `secular_cycle_phase` | `"integrative"` |
| `geels_level` | `"regime"` |
| `place_id` | `"place:venice-lagoon-1500"` |

**Inputs:**

| name | flow_type | quantity | unit |
|---|---|---|---|
| `timber` | matter | 10,000 | tonnes/yr |
| `skilled_labor` | energy | 3,000 | workers |
| `iron_fittings` | matter | 500 | tonnes/yr |

**Outputs:**

| name | flow_type | quantity | unit |
|---|---|---|---|
| `war_galleys` | matter | 100 | ships/yr |
| `naval_capacity` | information | null | Mediterranean power-projection radius (qualitative) |

**State variables (Arsenale):**

| name | value | unit | wave_source |
|---|---|---|---|
| `legibility_coverage` | 0.85 | fraction | wave0 |
| `mm_byproduct_load` | — | enum | wave0 |

*(mm_byproduct_load = low at Arsenale level; the state-level byproduct load is Venice's.)*

---

### Venice–Constantinople galley route (Path)

| Field | Value |
|---|---|
| `id` | `"path:venice-constantinople-1500"` |
| `name` | `"Venice–Constantinople galley route"` |
| `description` | `"Corporeal sea route + semiotic treaty path (Venetian trading-quarter rights granted 1082). Silver east; silks and spices west. Dusk-phase by 1500 — Ottoman conquest 1453 disrupts but does not sever."` |
| `machine_type` | `corporeal` |
| `substrate` | `inanimate` |
| `plasticity` | `plastic` |
| `gravitational_type` | `bright` (derived; organizes eastern Mediterranean trade) |
| `has_interiority` | `False` |
| `founded` | `1082` |
| `dissolved` | `null` |
| `temporal_rate` | `12.0` (voyages/yr) |
| `machine_lifespan` | `500` |
| `world_machine_phase` | `dusk` |
| `pace_layer` | `commerce` |
| `regime` | `complicated` |
| `wallerstein_position` | `core` |
| `secular_cycle_phase` | `"disintegrative"` |
| `geels_level` | `"regime"` |
| `is_path` | `True` |
| `source_id` | `"place:venice-lagoon-1500"` |
| `target_id` | `"place:constantinople-1500"` |
| `path_type` | `corporeal` |
| `relation_type` | `symbiotic` |
| `bidirectional` | `True` |
| `gravitational_weight` | `0.85` |
| `place_id` | `"place:venice-lagoon-1500"` |

**Throughputs (Constantinople path):**

| name | flow_type | quantity | unit |
|---|---|---|---|
| `silver_bullion` | capital | 50,000 | ducats/yr (eastbound) |
| `eastern_silks` | matter | 200 | tonnes/yr (westbound) |
| `spices` | matter | 150 | tonnes/yr (westbound via re-export) |

---

### Venice–Alexandria spice route (Path)

| Field | Value |
|---|---|
| `id` | `"path:venice-alexandria-1500"` |
| `name` | `"Venice–Alexandria spice route"` |
| `description` | `"Adriatic-Levantine sea route. Venice monopoly on spice re-export to northern Europe. Parasitic: Venice extracts margin without producing the spices. Rigid = Ottoman control of Levant choke point."` |
| `machine_type` | `corporeal` |
| `substrate` | `inanimate` |
| `plasticity` | `rigid` |
| `gravitational_type` | `satellite` (derived; orbits Ottoman-controlled Levant network) |
| `has_interiority` | `False` |
| `founded` | `1000` (est.) |
| `dissolved` | `null` |
| `temporal_rate` | `4.0` (voyages/yr) |
| `machine_lifespan` | `600` |
| `world_machine_phase` | `dusk` |
| `pace_layer` | `commerce` |
| `regime` | `complicated` |
| `wallerstein_position` | `core` |
| `secular_cycle_phase` | `"disintegrative"` |
| `geels_level` | `"regime"` |
| `is_path` | `True` |
| `source_id` | `"place:venice-lagoon-1500"` |
| `target_id` | `"place:alexandria-1500"` |
| `path_type` | `corporeal` |
| `relation_type` | `parasitic` |
| `bidirectional` | `False` |
| `gravitational_weight` | `0.90` |
| `place_id` | `"place:venice-lagoon-1500"` |

**Throughputs (Alexandria path):**

| name | flow_type | quantity | unit |
|---|---|---|---|
| `spices` | matter | 500 | tonnes/yr (pepper, cinnamon, cloves) |
| `silver` | capital | 30,000 | ducats/yr |

---

## Machine typology ↔ Dawn/Day/Dusk mapping

| World-machine phase | Gravitational type | Plasticity | Bryant rationale |
|---|---|---|---|
| **Dawn** | `rogue` initially → `bright` (if successful) | `plastic` | Rogue objects "erupt out of nowhere and change everything" (Larval Subjects 2012). A Dawn machine enters existing assemblages from outside the current order. Plastic = still reorganizing around own outputs, not consolidated. |
| **Day** | `bright` (peak) | `rigid` (increasingly) | Bright objects gravitationally overcode movements of other machines (p.202-205). Rigidity increases as machine consolidates: processes legible, roles fixed, institutions calcified. Complicated Cynefin = optimization within known constraints. |
| **Dusk** | `bright → satellite → dim` (degrading) | `rigid` (no exit) | A Dusk machine retains its infrastructure (still bright in legacy networks) but loses capacity to attract new satellites. The "energetic zombie" = machine still running operations but not generating outputs that justified its existence. `gravitational_type` degrades as new paths route around it. |

**Bracketing as path-rerouting**: The Divergence Machine "brackets" the Modernity Machine (per Rao) not by subverting it but by de-centering it. In Bryant's terms: new paths are built that bypass MM choke points, making MM bright objects progressively `dim`. Operationalized as: `reroute_path` operations shifting `target_id` from MM-controlled Places to DM-controlled Places, reducing MM nodes' `gravitational_weight`, triggering recomputation from `bright` to `satellite`.

---

## Pre-1800 applicability — per-substrate assessment

Bryant presents onto-cartography as universal ("there are only machines and couplings between machines"). Assessment:

| Substrate type | Pre-1800 applicability | Notes |
|---|---|---|
| Corporeal inanimate (roads, aqueducts, sea routes, walls) | **Full** | Roman road network, Grand Canal, Silk Road = corporeal paths. No adjustment needed. |
| Corporeal animate (armies, agrarian populations, ecosystems) | **Full** | Mongol cavalry = machine with specific throughputs and temporal rates. |
| Incorporeal semiotic (legal codes, canonical texts, currencies) | **Full** | Magna Carta, the Quran, Justinian's Corpus Juris = incorporeal machines. Condition: requires script. Applies wherever writing exists. |
| Social (empires, guilds, city-states) | **Full** | Ottoman Porte, Hanseatic League, Song Dynasty bureaucracy = social machines. Challenge: state_variables harder to pin pre-statistics. Use qualitative ordinal values with uncertainty; flag [EXTRAP]. |
| Cognitive (universities, epistemological systems) | **Applicable with care** | Medieval university (Bologna 1088) = cognitive machine. Pre-Columbian Cahokia: limited incorporeal machine density; corporeal machines (mound complexes, maize agriculture, river-paths) fully applicable. |

**Position**: The triad is ontologically universal. The limit is epistemological: state_variables only populable for periods with legible records. Simulator should carry `legibility_coverage` uncertainty multiplier ≥ 2× for non-European nodes before ~1600 CE, following Wave 0 recommendation.

---

## Map types operationalized — UI layers vs queries

Bryant Ch.8, pp.257-267 defines four cartographic practices (within geophilosophy's three practices: cartography, deconstruction, terraformation). Each pinned as a simulator component.

| Map type | Bryant definition (page) | Simulator operationalization |
|---|---|---|
| **Topographical** (p.257-263) | "A sort of snapshot of worlds or assemblages at a particular point in time." Four elements: bright objects + satellites; machine linkages + flows; energy sources; material outputs. | **UI layer — current-state graph view.** `GET /snapshot?time=T&place_id=P` returns all Machines/Places/Paths at time T. Rendered as node-link diagram: `gravitational_weight` = edge thickness; `gravitational_type` = node color. Default Prime Radiant display. |
| **Genetic** (p.263-264) | "Genetic maps chart the genesis or history of how particular worlds came to be." Functions: epoché (defamiliarization) + reveals contingency. | **Query mode — temporal lineage traversal.** `GET /lineage/{machine_id}?depth=N` returns temporal DAG of predecessor machines/paths. The "how did we get here" query. |
| **Vector** (p.264-265) | "Maps of the future based on gravitational tendencies operating in the present. Always fallible." Exemplars: Hansen's climate projections, Marx in *Capital*. | **UI layer — directional flow tensor overlay on topographical view.** `POST /simulate?mode=vector&steps=N` extrapolates N steps forward under no-intervention assumption. Returns probability-weighted trajectory. The "where is this going" function. |
| **Modal** (p.266-267) | "Charts how we might actively produce a particular future were we to add or subtract certain machines. A synthesis of topographical + vector maps." Domain: activists, militants, engineers. | **LLM constraint query.** `POST /modal-query` with proposed EditOps. Returns: (a) resulting vector map under intervention; (b) changed `gravitational_type` assignments; (c) affected world-machine phase transition probabilities. The "revisable plan" function. |

Warning (Bryant p.259): "The central actors of assemblages will often be surprising" — avoid topographies that over-represent human/semiotic machines at the expense of technological/material ones (fiber optic cables, container ships, clock systems). The cartographic limits from Ch.8 pp.285-286 apply to all four types.

---

## Edit-language for LLM proposal agent

| Operation | Precondition | Notes |
|---|---|---|
| `add_machine(m: Machine)` | None | Enters as `dark`; `gravitational_type` recomputed after first path added. |
| `delete_machine(id)` | No dependent Path with this machine as source/target | Delete or reroute dependent paths first. |
| `add_path(p: Path)` | `source_id` and `target_id` both exist | Triggers `gravitational_type` recomputation for connected nodes. |
| `delete_path(id)` | Path exists | Bryant's deconstruction: severs structural coupling. |
| `change_throughput(machine_id, throughput)` | Machine exists | Energy balance check on outputs (approximate). |
| `split_machine(id, parts: list[Machine])` | Parts collectively inherit all external paths | All external `source_id`/`target_id` references must update. |
| `merge_machines(ids, result: Machine)` | All ids exist | Result inherits union of external paths; internal paths deleted. |
| `reroute_path(path_id, new_target_id)` | Path and new target both exist | Core DM-bracketing-MM operation. |
| `update_state_variable(machine_id, sv)` | Machine exists; `wave_source` set | Earlier waves' variables not overwritten without explicit supersede. |

**Consistency predicates** (flag, not hard block):
- Deleting a `bright` object without rerouting its satellites → orphan warning.
- `gravitational_type` never set by `add_machine` directly — always derived.
- `temporal_rate` must be > 0.
- `dissolved` must be > `founded` if both set.
- No machine can affect another without an explicit mediating Path (Bryant's no-action-at-distance axiom, p.119).

---

## Open theoretical questions

1. **Gravitational recomputation trigger**: `gravitational_type` is relational and cached. Recomputation algorithm (PageRank-style on path graph weighted by `gravitational_weight`) not specified here — left for graph engine.

2. **Temporal heterogeneity underspecified**: `temporal_rate` is a single float — crude approximation of Bryant's pluralistic time (p.158: "time is the rate at which a machine can engage in operations"). Production simulator needs heterogeneous clocks. The field is the hook.

3. **Incorporeal machines lack instantiation tracking**: `machine_type=incorporeal` but no `instantiated_by: list[str]` relation. Bryant (pp.235): incorporeal machines are *iterable* — their existence depends on corporeal media. Many-to-many relation architecturally needed; deferred to Wave 5.

4. **Place/Machine boundary fluidity**: Venice is simultaneously a Machine (tight internal relations) AND a Place (container for Arsenale etc.). Modeler's choice: flag `is_place=True` when containment function is primary. Edge cases require LLM agent to pick dominant function and note tension in `description`.

5. **Liveness and for-itself machines**: `has_interiority=True` captures Bryant's minimal operational self-reference. But the LM's capture-resistance and self-organized criticality may require qualitatively different formalism. `liveness_temporal_coupling` and `capture_resistance_index` (from Wave 0) are the current proxies.

6. **Deconstruction lacks a dedicated edit-op**: Bryant's geophilosophy distinguishes *deconstruction* (severing oppressive energetic dependencies with political intentionality) from mere `delete_path`. A `deconstruct_path(path_id, freed_machine_id)` operation could be added as a named composition of `delete_path` + `update_state_variable` on the freed machine, without schema changes.

---

## Source index

### Read directly by this agent

- Bryant, *Onto-Cartography* (Edinburgh UP, 2014) full PDF — via sub-subagent (book found locally at `/Users/aneeshsathe/Code/matiswiki/essays/raw_sources/onto-cartography.pdf`); all page refs verified
- Wave 0 findings.md (`/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md`) — 4325 words, read directly
- `brief.md` — read directly
- `Prime Radiant.md` — read directly
- matiswiki concept files (7): `onto-cartography.md`, `bryant-machine-concept.md`, `bryant-object-typology.md`, `bryant-gravity-as-power.md`, `bryant-topology-of-worlds.md`, `bryant-pluralism-of-worlds.md`, `limits-of-mapping-bryant.md` — read directly
- Pilot `findings.md`, `STATUS.md`, `schema.py` — read directly

### Read by sub-subagents

- Bryant, *Onto-Cartography* Ch.1, 6, 7, 8 (full PDF extraction) → notes: `bryant-onto-cartography-book.md`
- Larval Subjects blog (6 posts fetched) + NDPR review (Bannon 2015) → notes: `larval-subjects-notes.md`

### Key gaps

- Bryant's *Democracy of Objects* (Open Humanities Press, 2011) — not read in this run; its substrate ontology (virtual/local distinction, powers vs. qualities) is referenced via matiswiki secondaries
- "Heavy/light" as explicit technical terms confirmed absent from Bryant's text; distinction reconstructed inferentially from Ch.7 gravitational typology
