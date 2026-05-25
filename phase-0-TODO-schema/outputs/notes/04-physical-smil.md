# Notes — research/04-physical-substrate/smil-energy-materials/findings.md

## Source

- File: `research/04-physical-substrate/smil-energy-materials/findings.md`
- Status: DONE (2026-05-22)
- Sources: matiswiki Smil + Chaisson + energy-rate-density + eroi-thresholds + solar-as-flow-vs-fossil-as-stock + machines-as-energy-regimes; Smil *Energy and Civilization* (2017) and *How the World Really Works* (2022) via sub-subagents; Chaisson *Cosmic Evolution* (2001); Hall & Lambert (2014); Hall & Murphy (2011); Brockway et al. (2019); historical web sources for Northern Italy 1500
- Wave: 1 (foundational for Throughput sub-schema)

## Entities the schema must represent

- **Throughput** — sub-class on Bryant's Machine and Path nodes; populates `inputs: list[Throughput]` and `outputs: list[Throughput]`. Carries the typed flow record.
- **Machine** — both corporeal (Arsenale, Arno mills) and social/semiotic (Medici Bank). All machines have inputs/outputs, but `flow_type` distribution varies.
- **Path** — corporeal trade routes (Venice–Constantinople, Venice–Alexandria); carries throughputs with `year_range` and direction (inflow/outflow).
- **Place** — polity aggregate (Venice, Florence, Papal States); carries aggregate `population`-derived `minimum_energy` / `comfortable_energy` floors, plus the `contained_machine_ids` from Bryant.
- **Energy regime** (implicit entity) — a system-level classification (`fossil-stock | renewable-flow | biomass | distributed-renewable | fusion | algae`) that maps onto MM/DM/LM eras. Not directly on a card but referenced by `world_machine_phase` + per-machine energy_carriers.

## Relations the schema must encode

- **Machine has inputs[] of Throughput, outputs[] of Throughput** — Bryant relation; Smil populates `commodity`, `quantity`, `unit`, `year`, optionally `eroi` and `energy_rate_density`.
- **Path has throughputs[]** with directional inflow/outflow and `year_range` (path lifecycle, e.g. Venice–Constantinople degrades post-1453 Ottoman conquest).
- **Place contains machines** (`contained_machine_ids`); aggregate Throughputs roll up to Place. Energy balance predicate runs at Place level.
- **Throughput.commodity → energy_carrier mapping** — `flow_type = energy` partitions commodities into energy carriers (coal, oil, gas, electricity, biomass, nuclear, hydro, solar, wind). Material carriers map to `flow_type = matter`. Capital carriers (silver, gold, capital_florin) map to `flow_type = capital`.
- **Machine → energy_rate_density (Φm) derivation** — `energy_rate_density` is a derived StateVariable computed from throughput + machine mass; `wave_source = "wave1-smil"`.
- **EROI on energy-producing machines** — `eroi` field present only on machines that produce energy (oil wells, biomass converters, solar PV, etc.). Predicate flags `eroi < 1.0` as net energy sink, `eroi < 5.0` as below civilizational minimum (Hall).
- **DM "parasite" relation** — DM machines depend on MM fossil substrate; the schema must permit a DM machine's `flow_type = energy` inputs to point at MM-era energy carriers (cross-era coupling).

## Attributes / state variables

### Throughput fields (extend Bryant Throughput)

| Field | Type | Required | Range / Unit | Canon flag default |
|---|---|---|---|---|
| `name` | `str` | yes | human label | [CANON] when historical |
| `flow_type` | `enum` | yes | `energy \| matter \| information \| semiotic \| capital` | inherited |
| `commodity` | `enum` | yes | see commodity enum below | per source |
| `quantity` | `float` | yes | numeric amount | per source |
| `unit` | `str` | yes | preferred unit per commodity (see units table) | per source |
| `year` | `int` | yes | CE (negative = BCE) | — |
| `eroi` | `float \| None` | no | dimensionless ratio | [CANON] post-1900 global; [EXTRAP] pre-modern |
| `energy_rate_density` (Φm) | `float \| None` | no | erg/s/g (Chaisson) | [EXTRAP] beyond modern era |
| `confidence` | `enum` | no | `high \| medium \| low \| extrap` | Wave 0 convention |
| `source_citation` | `str` | no | short citation | — |

### Machine-level derived StateVariables

- `energy_rate_density` (Φm) per Machine — wave_source `"wave1-smil"`. Range:
  - 2000 modern society: ~500,000 erg/s/g [CANON via Chaisson]
  - 2025 mixed (AI added): ~5–10 × 10⁶ erg/s/g [EXTRAP]
  - 2100 LM scenario: ~10⁸–10⁹ erg/s/g [EXTRAP]
- `eroi` per energy-producing Machine — see EROI ranges below.

### Place-level derived

- `minimum_energy = population × 5.0 GJ/yr` (Smil bare subsistence)
- `comfortable_energy = population × 40.0 GJ/yr` (industrialization lift-off)
- Year-adjusted floor recommendation: `minimum_energy_floor = max(5.0, 20.0 × (year / 2000))` — scaling from 5 GJ/yr early history toward 20 GJ/yr by 2000.

## Vocabularies / enums

### Commodity enum (allowed values; closed enum)

```
# energy carriers (flow_type = energy)
coal | oil | gas | electricity | biomass | nuclear | hydro | solar | wind

# materials (flow_type = matter)
steel | cement | ammonia | plastic | aluminum | copper
timber | charcoal | peat | tallow | beeswax
water | food_kcal | wool | cloth | grain | livestock

# capital (flow_type = capital)
silver | gold | spice | capital_florin
```

**Note**: `spice` is listed under capital — historically it functioned as monetized capital flow, not a pure material commodity. Cross-check with Hidalgo product codes during synthesis.

### flow_type enum (5 values; inherited from Bryant + Smil)

`energy | matter | information | semiotic | capital`

### Units per commodity group (preferred)

| Commodity group | Preferred unit | Conversion |
|---|---|---|
| Energy (aggregate) | GJ/yr | 1 GJ = 239 Mcal; 1 toe = 41.87 GJ |
| Coal/oil/gas | GJ/yr or t/yr | gas: 1 t = ~55 GJ; coal: 1 t = ~27 GJ |
| Electricity | MWh/yr | 1 MWh = 3.6 GJ |
| Biomass | t/yr or GJ/yr | firewood: ~15 GJ/t; charcoal: ~30 GJ/t |
| Steel/cement/ammonia/plastic | t/yr or kt/yr | four pillars |
| Timber | t/yr | seasoned oak: ~15 GJ/t |
| food_kcal | kcal/person/day or GJ/yr | 1 kcal/day = 1.526 GJ/yr per capita |
| ERD (Φm) | erg/s/g | 1 erg/s/g = 10⁻⁴ W/kg |

### Confidence enum

`high | medium | low | extrap` (Wave 0 convention)

### Implicit "energy regime" enum (for `world_machine_phase` cross-reference)

- MM: `fossil-stock` (coal/oil/gas; centralized; geopolitically captured)
- DM: `fossil-with-renewable-augmentation` → trending toward `distributed-renewable-flow`
- LM candidates: `abundant-solar-storage | fusion | algae-bio | distributed-micro-generation`

### Tainter / EROI thresholds (informal)

- `>14:1` → arts, science, surplus
- `>10:1` → full civilizational complexity
- `>5:1` → bare sustainability (Hall minimum)
- `<5:1` → shedding required (useful-stage Brockway correction puts modern fossils at ~3.5:1, already below)

## Constraints

- **Every machine must declare inputs and outputs in typed Throughputs.** Untyped throughputs are not permitted.
- **`flow_type` must match `commodity` mapping.** Energy commodities (coal, oil, gas, electricity, biomass, nuclear, hydro, solar, wind) → `flow_type = energy`. Materials → `matter`. Silver/gold/spice/capital_florin → `capital`.
- **`eroi` only on energy-producing machines.** Schema validation: if no output has `flow_type = energy`, `eroi` should be null. Predicate flags violations.
- **Path lifecycle**: Path Throughputs must carry `year_range` (or the path itself must have founded/dissolved dates). Venice–Constantinople degraded post-1453 — the schema must encode path activity windows for cross-era trajectories.
- **Energy balance must hold at Place level over time.** `is_energy_balanced` predicate runs at Place + year, summing external_energy_in (incoming Path throughputs with `flow_type = energy`) + internal_production (from contained machines) and comparing to total_energy_demand. Tolerance: 20% warning, >50% hard block.
- **Subsistence floor is year-adjusted.** Bare 5 GJ/yr/capita applies pre-industrial; scales toward 20 GJ/yr by 2000. Pre-industrial polities may fire subsistence-floor warnings (not hard blocks) because rural majorities historically lived at near-subsistence energy.
- **Four-pillar materials balance** must also hold: steel, cement, ammonia, plastic, timber inflows/outflows checked against demand at Place level.
- **DM machines may legally point at MM energy carriers** — DM is a "parasite" on MM fossil substrate; cross-era coupling between DM machines and MM energy throughputs is a *valid* schema state, not a violation.
- **LM machines require high-ERD energy carriers** — generative AI GPU clusters at Φm ~10⁹ erg/s/g cannot be powered by fossil-stock at current depleted EROI; schema must capture this as a *feasibility constraint*, not a hard block.
- **Pre-1962 Smil throughputs are mostly [EXTRAP] or [Low] confidence**, especially for non-European polities. Northern Italy 1500 figures interpolated from Smil's "richest late-medieval European" range (~25–35 GJ/yr/capita).
- **Capital throughputs may have negligible energy throughputs but high semiotic/capital throughputs** (Medici Bank pattern). Schema must permit this asymmetry.

## Tensions / deferred decisions

- **Throughput types — is the closed enum sufficient for ~360 cards across three eras?** The current ~30-commodity enum is MM-focused. DM/LM cards may need new commodities (open-source-software, mRNA-vaccine, data-bytes, attention-units, carbon-sequestration-tons). **Deferred**: extend enum or add LM-specific commodities with [EXTRAP] flag?
- **`energy_intensity` attribute** — not currently a first-class field. Four-pillar energy intensity is given as a table (steel 19–25 GJ/t BF-BOF, cement 2–3 GJ/t, ammonia 36–46 GJ/t, plastic 60–80 GJ/t embedded). **Open**: should `energy_intensity` (GJ per unit output) be added as a derived StateVariable on each Machine, or computed on demand from inputs/outputs?
- **`eroi` granularity** — currently optional, per-Throughput. But EROI is typically a Machine-level property (the entire well/mine/PV array, not a single throughput). **Open**: move `eroi` to Machine-level StateVariable rather than Throughput field?
- **Tainter coupling** — `mm_byproduct_load = critical` AND `EROI < 10:1` is a documented stress signal but lives across Smil + Wave 0. **Open**: codify as a coupling rule between Smil EROI field and Wave 0 `mm_byproduct_load` field, or leave to the predicate?
- **`energy_rate_density` (Φm)** — Chaisson canonical for modern society (~500,000 erg/s/g) but extrapolating to AI-dense LM (10⁹) is speculative. Schema must permit but flag heavily. **Open**: make Φm required on all machines or only on flagged "complexity-relevant" subset (cities + AI infrastructure + organisms)?
- **Useful-stage vs. primary-stage EROI** — Brockway correction (×0.35) makes modern fossils ~3.5:1, already below subsistence. Schema currently stores a single `eroi` field; **open**: encode `eroi_primary` and `eroi_useful` separately? At minimum, document which stage `eroi` refers to.
- **Energy regime as enum on Machine** — DM is characterized as "parasite on MM"; LM candidates are speculative. **Open**: explicit `energy_regime: enum` field on each Machine, or inferred from `world_machine_phase` + dominant input commodity?
- **Composition with West (cross-wave)**: West's per-city aggregate is computed *from* Smil throughputs (bottom-up roll-up). The schema must support this cleanly; currently spec'd as a predicate (`is_scaling_plausible` reads both per-machine and per-Place data).
- **Composition with Hidalgo (cross-wave)**: Smil's commodity enum is much coarser than SITC-4. Need a mapping table.

## Direct quotes worth preserving

- "Smil's energy and materials flows sit inside Bryant's `Throughput` sub-class. The fields below plug directly into the `inputs: list[Throughput]` and `outputs: list[Throughput]` slots on every `Machine` and `Path` node."
- "*Energy commodities* map to `flow_type = energy`; material commodities (steel, cement, timber, etc.) map to `flow_type = matter`; silver/gold/capital map to `flow_type = capital`."
- "Useful-stage correction (Brockway et al. 2019): Fossil fuels at useful-stage = ~3.5:1 — already below the 5:1 minimum for a complex society by honest accounting. The apparent ~10:1 primary-stage number overstates available net energy by the combustion-loss factor (~70% wasted)."
- "When `mm_byproduct_load = critical` AND EROI < 10:1, the MM's repair mechanism (more law, more bureaucracy, more planning) requires more energy precisely when energy surplus is shrinking. The energy-complexity spiral hits its apex."
- "[DM] is, as machines-as-energy-regimes.md states, 'energetically a parasite on the MM: it could not exist without the fossil substrate, but its distinctive features are informational, not energetic.'"
- "The LM requires a distinct energy regime — not because DM fails, but because the LM's cusp technology (generative AI) is the highest-ERD structure ever built. AI GPU clusters at Φm ≈ 10⁹ erg/s/g require energy inputs no fossil system can provide at scale."
- "Northern Italy 1500 is operating below modern subsistence floor by Smil's metric — this is physically correct and historically accurate. The predicate should fire a warning, not a hard block, for pre-industrial nodes."
- "The simulator's honesty over 10+ steps depends on this predicate. Every LLM-proposed edit must pass `is_energy_balanced` before the graph state advances."
