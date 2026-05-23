# Research brief — Geoffrey West, urban scaling laws (Santa Fe Institute)

**Read first**: `../../00-world-machines-eras/brief.md`, `../smil-energy-materials/brief.md` (West and Smil pair at the city scale).

## Why this matters for the Prime Radiant

West gives us **quantitative urban scaling laws** that the simulator can use to constrain what cities can plausibly do at a given size. The PRD flags this as "add if cities become first-class graph objects (likely yes for Future Invisible Cities)" — for the world-machines MVP, the answer is *yes* because city-formations are the most visible per-era artifacts.

West also supplies cross-machine scaling-exponent signatures: a Modernity-Machine city will scale differently than a Liveness-Machine city. The exponent itself may be a state variable.

## What to extract

### Core scaling relationships

For a city of population $N$, urban indicators scale as $Y = Y_0 \cdot N^\beta$:

- **Infrastructure indicators** (road length, electrical cables, gas stations): sub-linear, $\beta \approx 0.85$. Doubling population requires only ~85% more infrastructure (economies of scale).
- **Socioeconomic outputs** (patents, wages, GDP, crime, AIDS cases): super-linear, $\beta \approx 1.15$. Doubling population produces ~115% more output (increasing returns from network effects).
- **Individual needs** (housing, household water): linear, $\beta \approx 1.0$.

These exponents are remarkably stable across cities within a country and even cross-nationally, but they vary by sector and over time.

### Implication: the metabolic city

A city is a **metabolic system**. Smil gives the throughput numbers; West gives the scaling exponents that bind throughputs to population. Together they constrain what each city in the simulator can produce per unit population.

### West ↔ World Machines

- **MM city signature**: high sub-linear infrastructure exponent (economies of scale from standardization); high super-linear socioeconomic exponent (network effects from legibility). The MM may be *defined* by extremising both.
- **DM city signature**: hypothesis to test — DM cities may show flatter exponents (less standardization, more variety per node) or different exponents per sub-population (multiple coexisting scaling regimes in one place).
- **LM city signature**: speculative — possibly cities with sub-linear *output* curves (capture-resistant cities optimize for liveness, not productivity).

## Questions for the research agent

1. **Historical scaling exponents**: are West's exponents constant over time, or do they shift across the MM operation phase (1600–2000)? Find historical fits to test stability. If they shift, the shift itself may signal era transitions.
2. **Pre-modern city scaling**: do scaling laws apply to medieval cities? Pre-Columbian cities? Find scholars who have tried this (Bettencourt has applied to pre-industrial; Ortman & Lobo on Mesoamerica). Important for the MM construction phase (1200–1600).
3. **Sub-linear "good", super-linear "bad"**: West shows crime and disease scale super-linearly along with patents and wages. Cities can't have one without the other. Translate this into a constraint: a Liveness Machine city aiming for high liveness without high "bads" must depart from standard scaling — *how*?
4. **City as `Machine`-of-machines**: in the simulator schema, a city is composed of many machines. Should city-level metrics be the *aggregation* of machine-level metrics, or a *separate* node-type with its own state variables? Propose.
5. **MVP scaling-check predicate**: implement `is_scaling_plausible(city, year) → bool` that flags cities whose population × scaling-exponent estimate diverges sharply from claimed throughputs.

## Operational handles

- `scaling_exponents: Dict[indicator → β]` per city per era
- A `predict_indicator(city, indicator) → float` function using West's $Y_0 \cdot N^\beta$
- `is_scaling_plausible` predicate per tick
- A city-as-aggregation vs city-as-node decision (default: city is a `Place` containing `Machine`s, but carries its own scaling state)

## Primary sources

- Geoffrey West, *Scale: The Universal Laws of Growth, Innovation, Sustainability, and the Pace of Life in Organisms, Cities, Economies, and Companies* (Penguin, 2017). The canonical book-length treatment.
- Luís Bettencourt et al., "Growth, innovation, scaling, and the pace of life in cities" (*PNAS*, 2007). The foundational urban paper.
- Luís Bettencourt, "The origins of scaling in cities" (*Science*, 2013).
- Bettencourt & Lobo, "Urban scaling in Europe" (*Journal of the Royal Society Interface*, 2016).
- Scott Ortman et al., "Settlement scaling and increasing returns in an ancient society" (*Science Advances*, 2014) — pre-Columbian application.
- Santa Fe Institute working papers on cities and complexity.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/superlinear-scaling.md`, `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/geoffrey-west.md`.

## Output

```
findings.md
  ## Scaling-law formalism with canonical exponents
  ## Temporal stability of exponents (test result)
  ## Pre-modern applicability (with citations)
  ## DM/LM scaling-signature hypotheses
  ## City schema decision (aggregation vs node)
  ## is_scaling_plausible predicate (pseudocode)
  ## Source index
```

Keep under ~2500 words.
