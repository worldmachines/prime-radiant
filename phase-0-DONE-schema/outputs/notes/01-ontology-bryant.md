# Notes — research/01-ontology/bryant-onto-cartography/findings.md

## Source

Levi Bryant, *Onto-Cartography* (Edinburgh UP, 2014), Ch. 1, 6, 7, 8 — schema substrate for the flat-ontology Machine/Path/Place primitives, gravitational typology, and edit-language. This is the load-bearing ontology brief for the entire schema: it defines the base Machine class, the discriminators for Place and Path subclasses, the derived gravitational typology, and the canonical EditOp grammar used by the LLM proposal agent.

## Entities the schema must represent

- **Machine** (base): the universal flat-ontology primitive — anything that takes inputs, produces outputs, and operates with a temporal rate. Required typed fields: `machine_type` (corporeal | incorporeal), `substrate` (inanimate | animate | cognitive | social | semiotic), `plasticity` (rigid | plastic), `has_interiority` (bool — "for-itself" monitoring of own states; Bryant pp. 57–65). Plus Wave-0-required fields: `world_machine_phase`, `pace_layer`, `regime`, `machine_lifespan`.
- **Place** (extends Machine): a stable topological field produced by machine-couplings at a location, itself a machine-assemblage. Discriminator `is_place=True`. Functional distinction from a tight Machine: a Place's internal relations are *severable* without destroying the ecology; a tight Machine's are not. Bryant p. 114: "A world is an ecology of loosely coupled machines linked by machines without any of these machines totalizing world."
- **Path** (extends Machine, hyperedge): paths are "densities and fluid vectors produced by other machines" — simultaneously edges between machines AND machines that transform what flows through them. Discriminator `is_path=True` + required `source_id`/`target_id`. Bryant p. 143: "Space is conceived of as a network of paths between machines or nodes produced by machines."
- **Throughput**: a typed flow unit attached to Machine inputs/outputs or Path; fields `name`, `flow_type`, `quantity`, `unit`, `description`.
- **StateVariable**: typed numeric/enum state attached to a Machine; fields `name`, `value`, `unit`, `wave_source`, `canon_flag` ("[CANON]" | "[EXTRAP]" | null).
- **EditOp**: the operation language for the LLM proposal agent — labeled actions over the graph (add/delete machine, add/delete path, change throughput, split/merge machine, reroute path, update state variable).

## Relations the schema must encode

- **Containment** (`place_id` on Machine; `contained_machine_ids` on Place): a Machine sits inside a Place. Containment is structural, not relational-power.
- **Path coupling** (Path's `source_id` + `target_id`, both pointing to Machine or Place ids): bidirectional flag plus relational typology (`relation_type ∈ {symbiotic, parasitic, competitive, neutral}`).
- **Path typology** (`path_type ∈ {corporeal, technological, semiotic, energetic}`): the medium of coupling (Bryant pp. 143, 149).
- **Bryant's no-action-at-distance axiom (p. 119)**: no machine can affect another without an explicit mediating Path. This is a hard schema invariant for the consistency checker.
- **Derived gravitational topology**: every coupling structurally influences each connected node's `gravitational_type`, which must be recomputed (PageRank-style over `gravitational_weight`) after any structural edit.

## Attributes / state variables

- Per-machine intrinsic attributes: `machine_type`, `substrate`, `plasticity`, `has_interiority`, `temporal_rate` (float, significant inputs processed per year, 0.001–100,000), `founded`, `dissolved`, `machine_lifespan` (int, expected total lifespan in years, 100–100,000), `pace_layer`, `regime`, `world_machine_phase`.
- Per-machine derived attribute: `gravitational_type` — relational and cached; **never set directly by editor**; recomputed from network topology after structural edits (Bryant p. 198: "one and the same machine can be one type of object in one assemblage and another type in another").
- Optional wave-stub fields: `wallerstein_position`, `secular_cycle_phase` (Wave 2 Turchin), `tep_phase` (Wave 3 Perez), `geels_level` (Wave 4 MLP).
- State variable repertoire (Wave 0 canonical 23 names, all required to use exact names):
  - MM (8): `legibility_coverage`, `cadastral_coverage`, `print_titles_per_capita`, `fiat_progress_credibility`, `class_agency_delta` (float[6]), `mm_byproduct_load` (enum: low|moderate|high|critical), `narrative_coherence`, `excess_complexity_index`.
  - DM (8): `pluralism_index`, `argument_of_progress_adoption`, `push_fragmentation_count`, `ontological_doubt_prevalence`, `zombie_persistence_index`, `plasticity_demand`, `heretic_density`, `regime` (as state variable at assemblage level).
  - LM (7, all `canon_flag`-tagged): `capture_resistance_index` [CANON], `generative_ai_soc_proximity` [CANON-framing/EXTRAP-values], `new_nature_density` [CANON-concept/EXTRAP-metric], `liveness_temporal_coupling` [CANON-def/EXTRAP-measurement], `rewilding_fraction` [CANON-def/EXTRAP-metric], `self_organized_criticality_proximity` [EXTRAP], `machine_lifespan` [CANON-trend/EXTRAP-LM].

## Vocabularies / enums

- `MachineType`: `corporeal | incorporeal` — Bryant pp. 6, 26–28. Corporeal = physical embodiment; incorporeal = iterable semiotic/cognitive entity (laws, currencies, canonical texts) whose existence depends on corporeal media (p. 235).
- `SubstrateType`: `inanimate | animate | cognitive | social | semiotic` — Bryant p. 38 + matiswiki. The "kind of stuff" the machine operates on.
- `PlasticityType`: `rigid | plastic` — Bryant pp. 50–53. Plastic = capable of reorganizing around new inputs/outputs; rigid = consolidated, fixed roles.
- `GravitationalType`: `bright | dim | dark | rogue | satellite | black_hole` — Bryant Ch. 7 pp. 197–211. **Derived/cached, never set directly.**
- `WorldMachinePhase`: `dawn | day | dusk` — Wave 0 spec.
- `PaceLayer`: `nature | culture | governance | infrastructure | commerce | fashion` — Stewart Brand layers.
- `Regime`: `clear | complicated | complex | chaotic` — Cynefin; mapped MM=complicated, DM=complex, LM=chaotic per Wave 0.
- `WorldSystemPosition`: `core | semi_periphery | periphery` — Wallerstein.
- `PathType`: `corporeal | technological | semiotic | energetic` — Bryant p. 143/149. Corporeal = roads, sea routes; technological = radio, capital; semiotic = passports, legal categories, DSM, racial designations; energetic = power grids, metabolic flows.
- `RelationType` (on Path): `symbiotic | parasitic | competitive | neutral` — Bryant's relational typology; encoded as Path attribute rather than separate Relation table.
- `FlowType` (on Throughput): `energy | matter | information | semiotic | capital` — Bryant.
- `MapType`: `topographical | genetic | vector | modal` — Bryant Ch. 8 pp. 257–267. Maps to simulator UI/query layers (snapshot, lineage traversal, forward simulation, intervention query) rather than schema fields.
- `EditOp`: `add_machine | delete_machine | add_path | delete_path | change_throughput | split_machine | merge_machines | reroute_path | update_state_variable` — the LLM proposal agent's grammar.

## Constraints

- **Required Bryant primitives** on every Machine: `machine_type`, `substrate`, `plasticity`, `has_interiority`.
- **Required Wave 0 fields**: `world_machine_phase`, `pace_layer`, `regime`, `machine_lifespan`.
- **Place/Path discriminators**: `is_place=True` and `is_path=True` are exclusive subclass markers; a Path additionally requires `source_id`, `target_id`, `path_type`, `relation_type`, `bidirectional`, `gravitational_weight` ∈ [0.0, 1.0].
- **`gravitational_type` is derived, not stored**: never set by `add_machine` directly; recomputed after every structural edit (PageRank-style on path graph weighted by `gravitational_weight`).
- **`temporal_rate > 0`** if set.
- **`dissolved > founded`** if both set.
- **No-action-at-distance** (Bryant p. 119): no machine can affect another without an explicit mediating Path. Consistency-checker invariant.
- **Cardinality**: a Path has exactly one `source_id` and one `target_id` (Machine or Place ids). A Machine may have zero or more `inputs`, `outputs`, `state_variables`.
- **`heavy/light` NOT a schema field**: Bryant does not use these as technical terms; the distinction is inferential from `gravitational_weight` distribution and satellite count — implemented as a query, not stored.
- **EditOp consistency predicates** (flags, not hard blocks): deleting a `bright` object without rerouting its satellites → orphan warning; deleting a machine with dependent paths must be preceded by path reroute or deletion.
- **Phase-typology mapping**: Dawn → `rogue → bright`, `plastic`. Day → `bright`, `rigid` (increasingly). Dusk → `bright → satellite → dim` (degrading), `rigid` (no exit).

## Tensions / deferred decisions

- **Gravitational recomputation algorithm** unspecified at schema level; PageRank-style on weighted path graph is the working assumption but left to graph engine.
- **Temporal heterogeneity underspecified**: `temporal_rate` is a single float — crude approximation of Bryant's pluralistic time (p. 158: "time is the rate at which a machine can engage in operations"). Production simulator needs heterogeneous clocks; the field is the hook. (Massey resolves this at Place level via `local_time_rate`.)
- **Incorporeal machines lack instantiation tracking**: `machine_type=incorporeal` but no `instantiated_by: list[str]` relation. Bryant p. 235: incorporeal machines are *iterable* — existence depends on corporeal media. Many-to-many relation needed; deferred to Wave 5.
- **Place/Machine boundary fluidity**: Venice is simultaneously a tight Machine AND a Place (container for Arsenale etc.). Modeler picks dominant function via `is_place=True`; edge cases noted in `description`.
- **Liveness and for-itself machines**: `has_interiority=True` captures Bryant's minimal operational self-reference; LM-era capture-resistance and self-organized criticality may require qualitatively different formalism. Current proxies: `liveness_temporal_coupling`, `capture_resistance_index`.
- **Deconstruction lacks a dedicated EditOp**: Bryant distinguishes *deconstruction* (severing oppressive energetic dependencies with political intentionality) from mere `delete_path`. Could be added as `deconstruct_path(path_id, freed_machine_id)` as a named composition of `delete_path` + `update_state_variable` without schema changes.

## Direct quotes worth preserving

- p. 114: "A world is an ecology of loosely coupled machines linked by machines without any of these machines totalizing world." [Justifies Place IS Machine.]
- p. 143: "Space is conceived of as a network of paths between machines or nodes produced by machines." [Justifies Path IS Machine, hyperedge.]
- p. 158: "time is the rate at which a machine can engage in operations." [Defines `temporal_rate`.]
- p. 198: "one and the same machine can be one type of object in one assemblage and another type in another." [Justifies `gravitational_type` as derived/cached, not intrinsic.]
- p. 119: no-action-at-distance — no machine can affect another without an explicit mediating Path. [Consistency invariant.]
- p. 235 (paraphrased): incorporeal machines are iterable; their existence depends on corporeal media. [Open instantiation question.]
- Ch. 8 p. 259 (warning): "The central actors of assemblages will often be surprising" — avoid topographies that over-represent human/semiotic machines at the expense of technological/material ones (fiber optic cables, container ships, clock systems).
