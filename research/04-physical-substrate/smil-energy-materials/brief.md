# Research brief — Vaclav Smil, energy and materials throughput

**Read first**: `../../00-world-machines-eras/brief.md` and `../../01-ontology/bryant-onto-cartography/brief.md` (Smil throughputs sit on the Bryant schema).

## Why this matters for the Prime Radiant

Smil is the **conservation-law check** that keeps the simulator honest over 10+ steps. Every machine (in the Bryant sense) has measurable energy and material throughputs. Without Smil, the LLM edit loop will silently violate physics — cities in 2276 with no plausible energy source, polities with materials demand no supply chain can meet.

Smil is also Rao's named anchor on the energy/civilization layer of the world-machines framework (see `liveness-and-energy-rate-density.md`). Energy-rate-density (Chaisson's metric) is a candidate **operationalization of liveness itself**.

## What to extract

### Core variables (the throughput layer)

- **Primary energy mix** per polity per year: fossil (coal/oil/gas), nuclear, hydro, biomass, wind/solar.
- **Energy per capita** per polity per year: total joules and useful work delivered.
- **Energy-rate density** (Chaisson): energy flow per unit mass, a scaling law that ranks from galaxies (low) to human bodies (mid) to industrial cities (high) to integrated circuits (highest).
- **Bulk materials flows**: steel, cement, ammonia, plastics, glass, aluminum, copper. The "four pillars" (steel, cement, ammonia, plastics) of Smil's framing in *How the World Really Works*.
- **EROI** (energy return on energy invested): ratio of energy output to input across a technology. Threshold for civilizational complexity is roughly 5–10:1.

### Smil ↔ World Machines

- The MM operation phase coincides with the fossil-energy era. MM legibility was *funded* by 10× energy throughput increase over the medieval substrate. MM Dusk-phase EROI collapse (as cheap oil depletes) is structurally entangled with MM Dusk-phase political collapse — the Tainter mechanism in energy form.
- The DM ascent is overlaid on a continued fossil regime with a partial transition to electrified renewables. The DM does not yet have its own dedicated energy regime.
- The LM cusp technology (generative AI) is *more* energy-intensive per unit cognitive labour than the human substrate it displaces. A naïve LM scenario fails the conservation check unless coupled with a major energy regime shift (fusion? abundant solar? something genuinely new).
- **Energy-rate-density as liveness metric** (`liveness-and-energy-rate-density.md`): if liveness correlates with high-and-structured energy throughput, then ERD becomes a measurable LM-emergence indicator.

## Questions for the research agent

1. **Per-machine throughput requirements**: for the seed graph (Northern Italy 1500, the PRD spike target), compute the energy throughput of each of the ~20 seed machines. Identify which Smil source supplies each datum.
2. **MM Dusk EROI signature**: identify the EROI trajectory of crude oil 1900–2026 and project to 2100 under three scenarios. Map onto the Tainter marginal-benefit-of-complexity curve (see `../../03-cyclical-dynamics/tainter-collapse/brief.md`). When does the MM run out of energy to sustain its complexity?
3. **DM energy regime**: characterize the implicit energy regime of the DM. Is it still fossil-with-renewable-augmentation, or is the DM compatible with a *different* energy logic (e.g., distributed renewables map onto DM push-machine logic; centralized fossil maps onto MM pull-machine logic)?
4. **LM-as-energy-shift hypothesis**: if the LM requires a distinct energy regime, what regime? Solar abundance? Fusion? Algae? Each implies a different timeline.
5. **Conservation-check predicate**: implement `is_energy_balanced(graph, year) → bool` that checks per-polity energy in vs out vs storage. Without this, the LLM edit loop will hallucinate.

## Operational handles

- `Throughput` schema sub-class with fields: `{commodity, quantity, units, year, source}` where `commodity ∈ {coal, oil, gas, electricity, steel, cement, ammonia, plastic, water, food_kcal, biomass}`
- `energy_rate_density: float` per machine, computed
- `EROI: float` per energy-producing machine, with threshold flags
- A `conservation_check` predicate that runs per-tick

## Primary sources

- Vaclav Smil, *Energy and Civilization: A History* (MIT Press, 2017). The canonical historical text.
- Vaclav Smil, *How the World Really Works* (Viking, 2022). The accessible operational summary.
- Vaclav Smil, *Energy in World History* (Westview, 1994).
- Vaclav Smil, *Growth: From Microorganisms to Megacities* (MIT Press, 2019).
- Vaclav Smil, *Making the Modern World: Materials and Dematerialization* (Wiley, 2014). The materials volume.
- Eric Chaisson, *Cosmic Evolution: The Rise of Complexity in Nature* (Harvard UP, 2001) and *Epic of Evolution* (Columbia UP, 2006) — energy-rate-density.
- Data sources: IEA World Energy Statistics, BP Statistical Review of World Energy (annual), US EIA, FAOSTAT for biomass/food, USGS for mineral commodities.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/vaclav-smil.md`, `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/eric-chaisson.md`.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/energy-rate-density.md`, `eroi-thresholds.md`, `solar-as-flow-vs-fossil-as-stock.md`, `machines-as-energy-regimes.md`.

## Output

```
findings.md
  ## Throughput formalism with required fields
  ## Per-machine energy assignments for Northern Italy 1500 seed
  ## MM Dusk EROI trajectory + Tainter mapping
  ## DM energy regime characterization
  ## LM energy-shift hypothesis (which regime?)
  ## Conservation-check predicate (pseudocode)
  ## Source index

throughput_data/  (optional: a few CSVs of historical throughputs)
```

Keep under ~3500 words. The deliverable that matters most: the `conservation_check` predicate and the Northern Italy 1500 throughput table.
