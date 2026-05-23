# Notes — Matiswiki West/Superlinear Scaling Synthesis

**Sources**: 
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/superlinear-scaling.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/geoffrey-west.md`

**Read directly by agent on 2026-05-23.**

---

## Geoffrey West — biographical / institutional context

- British-American theoretical physicist, b. 1940
- Santa Fe Institute (SFI); president 2005–2009
- Career: high-energy particle physics (Stanford, Los Alamos) → late 1990s turn to biological scaling
- Key collaborators: James Brown, Brian Enquist (biology); Luís Bettencourt, José Lobo (cities)
- Trade synthesis: *Scale* (Penguin, 2017)

---

## Core biology derivation (Kleiber's law)

- 1997 *Science* paper: derived the 3/4 metabolic scaling exponent from first principles
- Mechanism: space-filling fractal distribution networks (vasculature, tracheae) minimize transport costs → force the 3/4 exponent
- Full family of quarter-power exponents: lifespan, heart rate, etc.
- Status: contested in detail (2/3 vs. 3/4 debate) but established scaling as quantitative physics-of-life programme

---

## Urban scaling laws — canonical exponents

Source: Bettencourt, Lobo, Helbing, Kühnert, West, *PNAS* 104:17 (2007)

| Category | β exponent | Example indicators | Mechanism |
|---|---|---|---|
| Infrastructure | ~0.85 (sub-linear) | road surface, electrical cable length, gas stations, water mains | Economy of scale from network geometry |
| Socio-economic outputs | ~1.15 (super-linear) | wages, patents, GDP, R&D employment, AIDS cases, violent crime | Social interaction density → combinatorial increase |
| Individual needs | ~1.0 (linear) | housing, household water/electricity consumption | Per-capita consumption constant |

**Exact formula**: Y = Y₀ · N^β where Y = indicator, N = population, Y₀ = normalization constant per indicator/country

**Key implication**: 2^1.15 ≈ 2.22 (doubling population yields 122% more social output); 2^0.85 ≈ 1.80 (doubling population yields only 80% more infrastructure demand).

**Efficiency dividend**: Larger cities produce more output per unit infrastructure — structural subsidy for individual agency at larger scales. Not a planning outcome; emergent from social network density.

---

## Theoretical mechanism — social reactor model

- Cities function as **social reactors**: energy/information processed at increasing rates as population grows
- Dense social proximity → more encounters, more idea exchange, more combinatorial possibilities
- Social metabolic rate (pace of idea circulation/recombination) accelerates with city size
- This is **emergent** from aggregate network properties, not designed

---

## Superlinear scaling and "bads"

Critical constraint for the simulator: **the 1.15 exponent applies to ALL social interaction products**, including undesirable ones:
- Patents ↑ 1.15× AND crime ↑ 1.15×
- Wages ↑ 1.15× AND AIDS cases ↑ 1.15×
- A city cannot selectively access the innovation surplus without also accepting scaling "bads"

This is not a policy failure — it is the structural property of the social reactor. A Liveness Machine city that wants high liveness without high "bads" must structurally depart from standard scaling, which is a non-trivial architectural claim requiring [EXTRAP] flagging.

---

## Finite-time singularity dynamics

West shows that cities must innovate at **ever-faster rates** to sustain growth:
- Each successive innovation cycle must arrive sooner than the last
- Creates a **finite-time singularity** dynamic
- Without continual acceleration of innovation, the system collapses
- This maps onto MM pace-acceleration dynamics in the Rao framework

**Simulator implication**: City nodes in the graph must carry a pace-acceleration state variable or the scaling predicate will not capture trajectory instability.

---

## Connections established in matiswiki

- [[energy-rate-density]]: Superlinear scaling = urban manifestation of Chaisson's Φm principle; cities process energy at rates faster than their mass → higher ERD as they grow
- [[emergent-complexity]]: Scaling exponents are emergent, not designed
- [[machines-as-energy-regimes]]: Scaling laws describe how a given energy regime distributes surplus across population
- [[the-cost-of-intent-across-machines]]: amplification mechanism — West's exponents quantify the per-capita cost decrease of productive action at larger scales

---

## For the Prime Radiant (assessed here)

From the brief + matiswiki:
- **MM city signature**: high sub-linear infra exponent (economies of scale from standardization and legibility); high super-linear socio-economic exponent (network effects from legibility and coordination). MM may be defined by extremizing both.
- **DM city hypothesis**: flatter exponents (less standardization, more variety per node) OR multiple coexisting scaling regimes in one place (different β per sub-population). [EXTRAP]
- **LM city hypothesis**: possibly sub-linear *output* curves (capture-resistant cities optimize for liveness, not productivity — departure from standard scaling). [EXTRAP]

---

## Gaps to fill from sub-subagents

- Exact per-indicator β values from PNAS 2007 (not just the three canonical clusters)
- Confidence intervals on β
- Whether exponents are stable over time (JRSI 2016)
- Pre-modern applicability — Ortman et al. 2014 Mesoamerica data
- Bettencourt 2013 Science theoretical derivation
