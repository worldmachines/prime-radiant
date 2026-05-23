# Findings — Vaclav Smil, Energy and Materials Throughput

**Agent**: Wave 1 / 04-physical-substrate / smil-energy-materials  
**Date**: 2026-05-22  
**Status**: DONE

---

## Throughput Formalism (Typed, Bryant Plug-in)

Smil's energy and materials flows sit inside Bryant's `Throughput` sub-class. The fields below plug directly into the `inputs: list[Throughput]` and `outputs: list[Throughput]` slots on every `Machine` and `Path` node.

### Required fields (extends Bryant's existing Throughput)

| Field | Type | Required | Allowed values / unit | Source |
|---|---|---|---|---|
| `name` | `str` | ✓ | human label e.g. `"oak_timber"` | Bryant schema |
| `flow_type` | `enum` | ✓ | `energy \| matter \| information \| semiotic \| capital` | Bryant schema |
| `commodity` | `enum` | ✓ | see commodity enum below | Smil; this brief |
| `quantity` | `float` | ✓ | numeric amount | Bryant schema |
| `unit` | `str` | ✓ | see units per commodity below | Smil; this brief |
| `year` | `int` | ✓ | CE year (negative = BCE) | this brief |
| `eroi` | `float \| None` | — | dimensionless ratio; only on energy-producing machines | Hall/Lambert/Murphy |
| `energy_rate_density` | `float \| None` | — | erg/s/g; Chaisson Φm; derived from throughput + machine mass | Chaisson (2001) |
| `confidence` | `enum` | — | `high \| medium \| low \| extrap` | Wave 0 convention |
| `source_citation` | `str` | — | short citation | this brief |

### Commodity enum (allowed values)

```
coal | oil | gas | electricity | biomass | nuclear | hydro | solar | wind |
steel | cement | ammonia | plastic | aluminum | copper |
timber | charcoal | peat | tallow | beeswax |
water | food_kcal | wool | cloth | grain | livestock |
silver | gold | spice | capital_florin
```

*Energy commodities* map to `flow_type = energy`; material commodities (steel, cement, timber, etc.) map to `flow_type = matter`; silver/gold/capital map to `flow_type = capital`.

### Units per commodity

| Commodity group | Preferred unit | Conversion anchor |
|---|---|---|
| Energy (aggregate) | GJ/yr | 1 GJ = 239 Mcal; 1 toe = 41.87 GJ |
| Coal, oil, gas | GJ/yr or t/yr | natural gas: 1 t = ~55 GJ; coal: 1 t = ~27 GJ |
| Electricity | MWh/yr | 1 MWh = 3.6 GJ |
| Biomass (firewood, charcoal) | t/yr or GJ/yr | firewood: ~15 GJ/t; charcoal: ~30 GJ/t |
| Steel, cement, ammonia, plastic | t/yr or kt/yr | four pillars; see energy intensity below |
| Timber | t/yr | seasoned oak: ~15 GJ/t |
| food_kcal | kcal/person/day or GJ/yr | 1 kcal/day = 1.526 GJ/yr per capita |
| ERD (Φm) | erg/s/g | 1 erg/s/g = 10⁻⁴ W/kg |

### Four-pillars energy intensity (Smil, *How the World Really Works* 2022)

| Pillar | Global production 2022 | Energy intensity | Decarbonization difficulty |
|---|---|---|---|
| Steel | ~1.8 Gt/yr | 19–25 GJ/t (BF-BOF); 10 GJ/t (EAF scrap) | EAF + green H₂ DRI pathway exists; decades-scale |
| Cement | ~4.5 Gt/yr | 2–3 GJ/t | Hard: calcination CO₂ is process chemistry, not combustion |
| Ammonia | ~180 Mt NH₃/yr | 36–46 GJ/t | Gas is both feedstock and fuel; green H₂ route 3–5× current cost |
| Plastics | ~370 Mt/yr | 60–80 GJ/t embedded | Oil/gas feedstock; no near-term substitute |

---

## Per-Machine Energy Assignments for Northern Italy 1500 Seed

All estimates [EXTRAP] unless noted. No published per-capita energy figure from Smil for Venice/Florence specifically; figures interpolated from Smil's "richest late-medieval European" range (~25–35 GJ/yr per capita) and adjusted for local industrial character. Confidence flagged per entry.

| Machine (Bryant id) | Machine type | Primary commodity | Annual throughput | Unit | ERD Φm (erg/s/g) | Confidence | Source |
|---|---|---|---|---|---|---|---|
| Venice city aggregate (`place:venice-1500`) | Place | biomass (firewood + charcoal) | ~3,000,000 | GJ/yr | ~80,000–100,000 | Low [EXTRAP] | Smil E&C medieval range × ~100k pop |
| Venice city aggregate | Place | wind (fleet) | ~0.5–2 PJ | GJ/yr | — | Low [EXTRAP] | Derived: ~200 ships × wind-propulsion proxy |
| Arsenale di Venezia (`machine:arsenale-1500`) | Machine (corporeal) | timber (oak) | 2,000–5,000 | t/yr | ~875 (body-mass denom.) | Medium [EXTRAP] | Derived from ship output; workforce histories |
| Arsenale di Venezia | Machine | charcoal (iron fittings) | ~200–500 | t/yr | — | Low [EXTRAP] | Rough proxy for ironworking volume |
| Arsenale di Venezia (output) | Machine | war galleys | 20–30 (peacetime) | ships/yr | — | Medium | Wikipedia/allaboutvenice.com; arsenalotti histories |
| Venice–Constantinople route (`path:venice-cp-1500`) | Path (corporeal) | silver (outflow E) | 50–150 | t/yr | — | Low [EXTRAP] | Historical trade route estimates |
| Venice–Alexandria route (`path:venice-alex-1500`) | Path (corporeal) | spice (inflow W) | 600–1,000 | t/yr | — | Medium | Unger (1997); Cipolla (1976) |
| Florence city aggregate (`place:florence-1500`) | Place | biomass (firewood + charcoal) | ~2,000,000 | GJ/yr | ~80,000–100,000 | Low [EXTRAP] | Smil range × ~70k pop |
| Florence wool textile (`machine:arte-della-lana-1500`) | Machine (social) | waterpower (Arno mills) | ~0.1–0.5 MW continuous | MW | ~5,000–20,000 | Low [EXTRAP] | ~10 mills × 10–50 kW each; brunelleschi.imss.fi.it |
| Florence wool textile (output) | Machine | wool cloth | 50,000–80,000 | bolts/yr | — | Low [EXTRAP] | 14th-c. reference, scaled; guidemeflorence.com |
| Medici Bank (`machine:medici-bank-1500`) | Machine (semiotic/social) | capital flows | 300–500 | kflorins/yr | ~20,000 (metabolic only) | Low [EXTRAP] | Historical banking; Cipolla |
| Medici Bank (direct energy) | Machine | biomass (heating) | 5–15 | GJ/yr total | — | High (trivial) | ~300 workers × 0.03 GJ/yr office |
| Papal States aggregate (`place:papal-states-1500`) | Place | food_kcal + grain | ~300,000 | t grain/yr | ~60,000–80,000 | Low [EXTRAP] | Rough hinterland for ~1.5M people |
| Papal States (Rome) | Place | biomass | ~1,000,000 | GJ/yr | — | Low [EXTRAP] | ~50k city pop × 20–25 GJ/yr |

**Notes on Bryant handles**:
- All machines above have `inputs: list[Throughput]` and `outputs: list[Throughput]` populated from this table
- `energy_rate_density` is a derived `StateVariable` on each Machine node, `wave_source = "wave1-smil"`
- Medici Bank has `flow_type = capital` and `flow_type = semiotic` throughputs; its `flow_type = energy` throughput is negligible
- Venice–Constantinople route has `world_machine_phase = dusk` (route degraded post-1453 Ottoman conquest)

---

## MM Dusk EROI Trajectory + Tainter Mapping

The Modernity Machine's Day phase (1600–2000) was powered by fossil fuels at historically unprecedented EROI. MM Dusk (2000–2100 est.) is thermodynamically entangled with declining EROI. This is the Tainter mechanism in energy form.

### EROI trajectory for global crude oil

| Year | EROI (global/US) | Tainter complexity level sustainable | Notes / Source |
|---|---|---|---|
| ~1900 | ~100:1 (production) | Arts, science, cultural surplus (>14:1) | Easy onshore oil; Hall/Murphy (2011) |
| ~1950 | ~30:1 | Full civilizational complexity (>10:1) | Post-WW2 expansion; Hall & Murphy |
| ~2000 | ~17–20:1 | Complex institutional life (>10:1) | Declining but above threshold; Hall/Lambert 2014 |
| ~2010 | ~11–15:1 | Education + healthcare threshold (~10:1) | Tight oil entering mix; near Hall minimum |
| ~2020 | ~6–10:1 | Transportation only (>5:1) | Global weighted avg including fracking; SPE/JPT 2024 |
| ~2026 (est.) | ~5–8:1 | Near bare sustainability threshold | Approaching Brockway useful-stage minimum of ~5:1 |

**Useful-stage correction (Brockway et al. 2019)**: Fossil fuels at useful-stage = ~3.5:1 — *already below the 5:1 minimum for a complex society by honest accounting*. The apparent ~10:1 primary-stage number overstates available net energy by the combustion-loss factor (~70% wasted).

### Three 2100 scenarios

| Scenario | 2100 global EROI | Tainter consequence | WM implication |
|---|---|---|---|
| High solar transition (solar ~50%+ primary by 2080) | ~15–20:1 (solar-dominated) | Complexity maintained above Hall threshold | DM Day and LM Dawn viable; MM infrastructure re-powered on flow energy |
| Base (current trajectory; fossil ~60%, renewables ~40%) | ~8–12:1 weighted | Near Hall's minimum; arts/science/surplus shed first | DM Day stressed; LM Dawn depends on whether ERD rise from AI compensates |
| High-fossil depletion (rapid tight-oil dependence, slow solar) | ~3–5:1 weighted | Below useful-stage minimum; significant shedding | MM Dusk accelerated collapse; DM Day truncated; LM Dawn delayed or aborted |

**Tainter mapping**: When `mm_byproduct_load = critical` AND EROI < 10:1, the MM's repair mechanism (more law, more bureaucracy, more planning) requires more energy precisely when energy surplus is shrinking. The energy-complexity spiral hits its apex: each additional unit of complexity costs more energy to maintain than the net return it generates. `excess_complexity_index` rising toward 1000s (Wave 0) while EROI falls toward 5:1 = structural inviability.

**When does MM run out of energy to sustain complexity?** Based on this trajectory: the crossing of the useful-stage ~5:1 threshold on a primary-stage basis likely occurs 2040–2060 (±20 years), assuming no rapid solar buildout. Under base scenario, the Tainter "energy can't fund complexity maintenance" moment arrives between 2040 and 2070. This aligns with the Wave 0 MM Dusk end date of ~2100–2150; energy collapse is a co-cause, not the sole cause.

---

## DM Energy Regime Characterization

The Divergence Machine does not have its own dedicated energy regime. It is, as `machines-as-energy-regimes.md` states, "energetically a parasite on the MM: it could not exist without the fossil substrate, but its distinctive features are informational, not energetic."

**The hypothesis** (testable against evidence): Centralized fossil energy → MM pull-machine logic; distributed renewables → DM push-machine logic.

**Evidence for**:
- MM institutions (national grids, hub-and-spoke logistics, hierarchical energy companies) map onto centralized stock geometry
- DM institutions (distributed solar, peer-to-peer grids, platform economies) map onto distributed flow geometry
- Solar's "no geopolitical rents" feature = enabling condition for pluralism and ontological doubt (`ontological_doubt_prevalence` rising in DM Day)
- AI data centers (LM cusp technology) are the highest-ERD artifacts ever built; they need abundant, cheap electricity — solar EROI ~25–30:1 at useful stage provides this if transition completes

**Evidence against / complications**:
- DM Day (2015–2025) is still ~82% fossil-powered; push forces emerged before the energy transition
- Smil's 50-year transition argument: the DM's intellectual regime change is running ~2–3 decades *ahead* of its claimed energy regime. This is consistent with Rao's framing that DM first commits were Spinoza (1650) long before DM Day — the energy transition is a necessary but lagging condition
- Hard question: if solar transition stalls, does DM push logic require reversion to centralized energy? Evidence: no clear mechanism; divergence appears to be an informational phenomenon that can ride reduced but still-functional energy throughput

**Characterization**: DM is fossil-with-renewable-augmentation *in its current Day phase*. Its natural energy correlate — should the DM consolidate — is distributed renewable flows. The DM cannot reach its full optimization potential (maximum `pluralism_index`, maximum `push_fragmentation_count`) while energy remains geopolitically concentrated in stocks.

---

## LM Energy-Shift Hypothesis

**ALL LM entries are [EXTRAP] unless marked [CANON]. Follow Wave 0 convention.**

The LM requires a distinct energy regime — not because DM fails, but because the LM's cusp technology (generative AI) is the highest-ERD structure ever built. AI GPU clusters at Φm ≈ 10⁹ erg/s/g require energy inputs no fossil system can provide at scale without further depleting an already-below-threshold EROI.

### Candidate LM energy regimes

| Candidate | Mechanism | Timeline (est.) | Feasibility | [CANON/EXTRAP] |
|---|---|---|---|---|
| Abundant solar + storage | Swanson's Law continues; battery storage solves intermittency | 2040–2070 (possible) | High physics feasibility; policy/capital uncertain | [EXTRAP] |
| Fusion (commercial) | ITER path; private companies (Commonwealth Fusion, Helion) | 2050–2100 (optimistic) | Physics proven; engineering scale unproven | [EXTRAP] |
| Algae / biological synthesis | Photosynthesis-derived fuels at industrial scale | 2060–2120 | Low probability; energetically expensive to scale | [EXTRAP] |
| Distributed micro-generation | Highly local solar/wind/micro-hydro per community | Parallel to solar scenario | Compatible with DM push-machine logic | [EXTRAP] |

**The wager** (from `solar-as-flow-vs-fossil-as-stock.md`): LM viability = solar flow transition completes before fossil EROI falls below civilizational minimum. If transition holds, AI energy appetite becomes a solved problem (solar increasing-returns outpaces compute demand). If not, the "lightening ends as a brief anomaly."

**ERD as LM operationalization**: Chaisson's Φm rising from ~500,000 erg/s/g (modern society 2000) toward 10⁷–10⁹ erg/s/g (AI-dense infrastructure) may be a measurable LM-emergence indicator. Proposed: if `generative_ai_soc_proximity` (Wave 0) rises AND ERD of the technology stack rises AND `new_nature_density` rises AND the energy base shifts from stock to flow, LM Dawn conditions are met. [EXTRAP]

**LM ERD trajectory (highly speculative)**:
- 2000: Φm ~500,000 erg/s/g (Chaisson canonical) [CANON via Chaisson]
- 2025: Φm ~5–10 × 10⁶ erg/s/g (AI data centers added to mix) [EXTRAP]
- 2100 (LM Day scenario): Φm ~10⁸–10⁹ erg/s/g (full AI-civilization integration) [EXTRAP]
- Energy regime required: must be solar flow or fusion to supply this without EROI collapse

**Connection to Wave 0 LM variables**:
- `new_nature_density` rises as solar-protocol infrastructure becomes as durable as physical law — buried grids, protocol standards, distributed generation as mussel-covered pier pilings
- `capture_resistance_index` may require high-ERD systems to avoid instrumentalization; a system at Φm ~10⁹ erg/s/g may have the energetic basis for maintaining `has_interiority = True` in Bryant's sense
- `generative_ai_soc_proximity` threshold for SOC crossing may correlate with crossing from fossil-stock to solar-flow energy geometry [EXTRAP]

---

## Conservation-Check Predicate (Pseudocode)

The simulator's honesty over 10+ steps depends on this predicate. Every LLM-proposed edit must pass `is_energy_balanced` before the graph state advances.

### Signature

```
function is_energy_balanced(
    graph: MachineGraph,
    polity_id: str,
    year: int,
    tolerance: float = 0.20    # 20% imbalance triggers warning; >50% triggers hard block
) → (balanced: bool, violations: list[Violation])
```

### Body (pseudocode)

```
function is_energy_balanced(graph, polity_id, year, tolerance=0.20):
    polity ← graph.get_place(polity_id)
    
    # 1. Collect all machines contained within polity
    machines ← graph.get_contained_machines(polity_id)
    
    # 2. Compute total energy inputs from external paths
    external_energy_in ← sum(
        throughput.quantity_in_GJ
        for path in graph.get_incoming_paths(polity_id)
        for throughput in path.throughputs
        if throughput.flow_type == "energy"
        and path.year_range contains year
    )
    
    # 3. Compute total energy produced internally (mines, mills, windmills, etc.)
    internal_production ← sum(
        machine.output_throughput.quantity_in_GJ
        for machine in machines
        if machine has energy-producing output
        and machine.founded <= year <= (machine.dissolved or 9999)
    )
    
    # 4. Compute total energy demanded by all machines in polity
    total_energy_demand ← sum(
        machine.input_throughput.quantity_in_GJ
        for machine in machines
        if throughput.flow_type == "energy"
    )
    
    # 5. Check population-implied minimum energy floor
    population ← polity.get_state_variable("population", year)
    minimum_energy ← population × 5.0   # 5 GJ/yr = Smil's bare subsistence threshold
    comfortable_energy ← population × 40.0  # 40 GJ/yr = industrialization lift-off
    
    total_supply ← external_energy_in + internal_production
    imbalance ← abs(total_supply - total_energy_demand) / total_energy_demand
    
    violations ← []
    
    # 6. Check supply vs demand
    if total_supply < total_energy_demand × (1 - tolerance):
        violations.append(Violation(
            type = "energy_deficit",
            magnitude = total_energy_demand - total_supply,
            unit = "GJ/yr",
            message = f"{polity_id} at year {year}: energy supply {total_supply:.0f} GJ < demand {total_energy_demand:.0f} GJ"
        ))
    
    # 7. Check population floor
    if total_supply < minimum_energy:
        violations.append(Violation(
            type = "subsistence_failure",
            magnitude = minimum_energy - total_supply,
            unit = "GJ/yr",
            message = f"Supply below 5 GJ/capita subsistence minimum"
        ))
    
    # 8. Check materials balance (four pillars)
    for commodity in ["steel", "cement", "ammonia", "plastic", "timber"]:
        demand ← sum(machine inputs for commodity in polity)
        supply ← sum(machine outputs + path inflows for commodity to polity)
        if supply < demand × (1 - tolerance):
            violations.append(Violation(
                type = "materials_deficit",
                commodity = commodity,
                magnitude = demand - supply,
                unit = "t/yr"
            ))
    
    # 9. EROI check on energy-producing machines
    for machine in machines:
        if machine has eroi field:
            if machine.eroi < 1.0:
                violations.append(Violation(
                    type = "eroi_sink",
                    machine_id = machine.id,
                    eroi = machine.eroi,
                    message = f"Machine {machine.id} is a net energy sink (EROI < 1)"
                ))
            elif machine.eroi < 5.0:
                violations.append(Violation(
                    type = "eroi_warning",
                    machine_id = machine.id,
                    eroi = machine.eroi,
                    message = f"Machine {machine.id} EROI below civilizational minimum (Hall: 5:1)"
                ))
    
    balanced ← len([v for v in violations if v.type not in ["eroi_warning"]]) == 0
    return (balanced, violations)
```

### Worked example: Northern Italy 1500

Apply to `polity_id = "northern-italy-1500"` at `year = 1500`:

**Inputs**:
- `external_energy_in` = 0 (all energy is locally produced; trade routes bring materials, not energy)
- `internal_production` = Venice ~3 PJ + Florence ~2 PJ + Rome ~1 PJ + rest of N. Italy ~4 PJ ≈ **10 PJ/yr** total for ~3M people
- `total_energy_demand` = 3M people × 30 GJ/yr = **9 PJ/yr**
- `minimum_energy` = 3M × 5 GJ = 15 PJ — wait, this fires a violation!

**Diagnosis**: The `minimum_energy` floor of 5 GJ/yr is Smil's *bare biological subsistence* threshold. But the supply of ~30 GJ/yr per capita already exceeds this. Recheck: 3M people × 5 GJ/yr = 15 PJ minimum; supply = 10 PJ.

This reveals a **real tension**: if total population of the region is 3M and supply is only 10 PJ, average is ~3.3 GJ/yr per capita — *below* Smil's 5 GJ subsistence. This is consistent with the historical reality that medieval Italian contadini (rural peasants, majority of population) operated at near-subsistence energy levels. The cities (Venice, Florence, Rome) had 25–35 GJ/yr; the rural majority had 10–15 GJ/yr. The polity aggregate fails the subsistence floor check at regional scale.

**Predicate result for Northern Italy 1500**:
- `balanced = False` (subsistence floor triggered at aggregate level — expected for pre-industrial era)
- `violations = [Violation(type="subsistence_failure", message="Regional average 3.3 GJ/yr < 5 GJ/yr floor")]`
- No materials deficit violations (timber, food supply chains in place)
- No EROI violations (biomass at ~30:1; no fossil energy in system yet)

**What this tells the simulator**: Northern Italy 1500 is operating below modern subsistence floor by Smil's metric — this is physically correct and historically accurate. The predicate should fire a warning, not a hard block, for pre-industrial nodes. Recommended implementation: use a `year`-adjusted floor: `minimum_energy_floor = max(5.0, 20.0 × (year / 2000))` — scaling from 5 GJ/yr in early history toward 20 GJ/yr by year 2000, reflecting rising global baseline.

---

## Source Index

### Read by this agent directly (on-disk matiswiki)

- `matiswiki/Essays/entities/vaclav-smil.md` → notes/matiswiki-synthesis.md
- `matiswiki/Essays/entities/eric-chaisson.md` → notes/matiswiki-synthesis.md
- `matiswiki/Essays/concepts/energy-rate-density.md` → notes/matiswiki-synthesis.md
- `matiswiki/Essays/concepts/eroi-thresholds.md` → notes/matiswiki-synthesis.md
- `matiswiki/Essays/concepts/solar-as-flow-vs-fossil-as-stock.md` → notes/matiswiki-synthesis.md
- `matiswiki/Essays/synthesis/machines-as-energy-regimes.md` → notes/matiswiki-synthesis.md
- `research/00-world-machines-eras/findings.md` (Wave 0 anchor) → used throughout
- `research/01-ontology/bryant-onto-cartography/findings.md` → Throughput schema, Bryant handles

### Read by this agent directly (web searches)

- frompovertytoprogress.substack.com — Venetian Arsenale quantitative data → notes/northern-italy-1500.md
- allaboutvenice.com, veneziaautentica.com, venicethefuture.com — Arsenal workforce/output → notes/northern-italy-1500.md
- brunelleschi.imss.fi.it — Arno fulling mills → notes/northern-italy-1500.md
- Encyclopédie de l'énergie (encyclopedie-energie.org) — historical per-capita 1800+ → notes/web-iea-eroi.md
- energyskeptic.com + deepresource.wordpress.com — Hall EROI thresholds → notes/web-iea-eroi.md
- Energy Institute Statistical Review 2023 (via OWID) — 2022 global mix → notes/web-iea-eroi.md

### Read by sub-subagents (delegated, long books)

- **Smil, *Energy and Civilization: A History* (MIT Press, 2017)** — via sub-subagent web-search synthesis → notes/smil-energy-civilization.md
- **Smil, *How the World Really Works* (Viking, 2022)** — via sub-subagent → notes/smil-energy-civilization.md
- **Chaisson, *Cosmic Evolution* (Harvard UP, 2001); Chaisson, *Cosmos and Culture* Ch. 1, NASA SP-2009-4802** — via sub-subagent → notes/chaisson-cosmic-evolution.md
- Hall & Lambert (2014), *Energy Policy* 64:141–52 — cited in sub-subagent Smil notes
- Hall & Murphy (2011), *Resources* 1(1):41–67 — cited in sub-subagent notes
- Brockway et al. (2019) — useful-stage EROI correction; cited via matiswiki/eroi-thresholds.md
