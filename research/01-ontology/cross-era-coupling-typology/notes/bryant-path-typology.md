# Notes: Bryant Path Typology

Source: `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md`
Word budget: 500 words

## Path typology (the schema I'm extending)

Path types (Bryant p.143/149):
- `corporeal`: roads, ocean currents, hallways — physical traversal paths
- `technological`: radio waves, telecoms, capital flows — mediated signal/data paths
- `semiotic`: passports, legal categories, DSM classifications, racial designations — meaning-carrying paths
- `energetic`: power grids, metabolic flows — energy-transfer paths

## Key insight for cross-era coupling composition

A cross-era coupling operates *through* one of these path types. The coupling kind (zombie_dependency, adapted_inheritance, etc.) is the ERA-PHASE qualifier; the path_type is the MEDIUM through which the coupling flows.

Examples:
- `substrate_provision` coupling from MM to LM via `corporeal` path: physical internet infrastructure (laid by MM machines) providing the substrate LM machines run on
- `zombie_dependency` coupling from LM to MM via `semiotic` path: digital identity protocols depending on legal categories (national ID, contract law) that no longer reproduce their own conditions
- `hostile_inheritance` coupling via `semiotic` path: copyright law (MM machine) actively blocking LM open-source machines

## Machine typology (relevant to substrate_jump)

Bryant's `machine_type: corporeal | incorporeal` is the axis along which `substrate_jump` operates.

- **Corporeal**: physical instantiation (the bank branch, the vinyl record, the printed book)
- **Incorporeal**: exists independently of any single physical instantiation (legal code, cultural practice, protocol)

Substrate jump = when a machine migrates its primary operations from corporeal to incorporeal substrate.

Bryant p.235: incorporeal machines are *iterable* — their existence depends on corporeal media BUT the machine identity persists across media changes.

## Dawn/Day/Dusk gravitational mapping

| Phase | Gravitational type | Plasticity |
|---|---|---|
| Dawn | rogue → bright | plastic |
| Day | bright (peak) | rigid |
| Dusk | bright → satellite → dim | rigid (no exit) |

Dusk machines retain infrastructure (still bright in legacy networks) but lose capacity to attract new satellites. 

## Critical for cross-era coupling discrimination

**Is a coupling cross-era?** The discrimination rule from brief.md:
> If the two machines have DIFFERENT `parent_machine` (MM vs DM vs LM), the coupling is cross-era.

Bryant's graph model: every cross-era coupling is still a Path in his flat ontology. The CrossEraCoupling type is a subtype of Path with additional era-phase metadata.

## DM-brackets-MM mechanism (relevant to hostile_inheritance)

Bryant: "new paths are built that bypass MM choke points, making MM bright objects progressively `dim`." This is the `reroute_path` operation — DM machines don't attack MM machines, they route around them. This is NOT hostile inheritance — it's more like `sublimation_coupling` (obsoleting without conflict). Hostile inheritance = when MM machines actively use their Path infrastructure to block DM/LM machines.

## Coupling observation from Venice path examples

`relation_type: parasitic` on the Venice-Alexandria spice route = Venice extracts margin without producing the spices. This is the same mechanism as `parasitic_extraction` at a cross-era level — the newer machine extracts value from the older without sustaining it.
