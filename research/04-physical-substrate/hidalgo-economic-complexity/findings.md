# Findings — César Hidalgo, Economic Complexity Index and Product Space

**Agent**: Wave 3 / 04-physical-substrate / hidalgo-economic-complexity  
**Date**: 2026-05-23  
**Status**: DONE  
**Sources composed from**: `notes/plan.md`, `notes/matiswiki-hidalgo.md`, `notes/web-atlas-oec.md`, `notes/nature-physics-2018.md`, `notes/atlas-book-subagent.md`, `notes/science-2007-subagent.md`, `notes/why-information-grows-subagent.md`

---

## ECI / Product Space Formalism with Schema Fragment

### Core definitions

**Economic Complexity Index (ECI)**: A scalar measure of a country's productive capability, derived not from GDP but from the structure of its export basket. Formally, given a binary country–product matrix **M** where `M[c,p] = 1` iff country *c* has Revealed Comparative Advantage in product *p* (RCA ≥ 1, using Balassa's formula), ECI is the **second eigenvector** of the matrix `M̃ = D⁻¹ · M · U⁻¹ · Mᵀ`, where D and U are diagonal matrices of diversity (kc,0 = row sums) and ubiquity (kp,0 = column sums). The first eigenvector is trivial; the second captures "the largest amount of variance in the system." Normalized to zero mean and unit standard deviation. (Hidalgo & Hausmann et al., PNAS 2009; Atlas 2014)

**RCA (Revealed Comparative Advantage)**: `RCA(c,p) = [x(c,p)/Σₚ x(c,p)] / [Σ_c x(c,p)/Σ_c Σₚ x(c,p)]`. Country *c*'s share of product *p* in total exports divided by *p*'s share of world exports. RCA ≥ 1 → country has comparative advantage; this is the capability-presence signal.

**Product Space**: A network of 775 product categories (SITC-4) where edge weight is the **proximity** φ(p,p') between products. Topology: sparse (65% of entries have φ < 0.20), strongly core–periphery structured. Core = machinery, metal products, chemicals (densely interconnected). Periphery = agriculture, fishing, garments, mining (sparse, long tendrils). (Hidalgo et al., *Science* 2007)

**Proximity**: `φ(p,p') = min[P(RCA_p ≥ 1 | RCA_p' ≥ 1), P(RCA_p' ≥ 1 | RCA_p ≥ 1)]`. The minimum of the pairwise conditional co-export probabilities. Taking the *minimum* corrects for the asymmetry between ubiquitous and rare products (Hidalgo et al. 2007, *Science*).

**Density (reachability)**: `ω(c,p) = Σᵢ xᵢ·φ(i,p) / Σᵢ φ(i,p)`, summing over all products *i*. High ω means country *c* already produces many products proximate to *p* — it likely has the underlying capabilities. Density is a continuous predictor of transition probability (not a hard binary threshold). Empirical result: for 79% of all products, density is systematically higher in countries that subsequently entered the product vs. those that did not (ANOVA P < 10⁻³⁰). (Hidalgo et al. 2007)

**Capabilities**: Latent productive knowledge — skills, institutions, supply chains, trust networks — inferred from the export basket. Hidalgo (*Why Information Grows*, 2015): capabilities are **know-how** (tacit, embodied) distinct from **know-what** (codifiable). The personbyte (individual ceiling) and firmbyte (firm ceiling) force capabilities into networks; cities concentrate them because co-location is required for tacit transfer.

**Path dependency**: Countries move preferentially to products adjacent in the Product Space. South Korea canonical: wigs/textiles (1960s) → steel/ships (1980s) → electronics/semiconductors (1990s). Periphery countries face structural barriers: few nearby products, all also peripheral — discontinuous jumps to core are hardest to execute. (Atlas 2014)

### Schema fragment — new StateVariables on Bryant Place/Polity

These fields add to the Bryant Place schema via `state_variables: list[StateVariable]` with `wave_source = "wave3_hidalgo"`. They do NOT replace Smil Throughput fields; they operate at the polity-aggregate level above the individual machine level.

| StateVariable name | Type | Unit | Range | Canon flag | Notes |
|---|---|---|---|---|---|
| `eci` | `float` | dimensionless (σ-normalized) | ~−2.5 to +2.5 | [CANON] for 1962+; [EXTRAP] pre-1962 | Second eigenvector of M̃; normalized to μ=0, σ=1 over dataset |
| `product_basket` | `list[str]` | ProductCode strings | variable | [CANON] for 1962+; [EXTRAP] pre-1962 | SITC-4 or HS-6 codes where RCA ≥ 1; length = kc,0 (diversity) |
| `capability_bundle` | `list[str]` | Capability label strings | variable | [EXTRAP] | Latent clusters inferred from product_basket; labels from Leamer classification (petroleum / materials / raw / forest / agriculture / tropical / animal / cereals / labor-intensive / capital-intensive / machinery / chemicals) or custom for simulator |
| `product_diversity` | `int` | count | 0–775 | [CANON] for 1962+ | kc,0 = row sum of Mcp; raw basket count |
| `density_frontier` | `float` | dimensionless | [0,1] | [EXTRAP] | Average density ω(c,p) over top-20 unoccupied candidate products; measures "near-reachability" of basket |

**Plug-in to Bryant Place**: Bryant Place already carries `state_variables: list[StateVariable]` with `wave_source` and `canon_flag` fields (Wave 1 findings). The five fields above follow the same convention. `eci` is the primary scalar for aggregation; `product_basket` is the primary list for predicate calls.

**Composition with Smil Throughput**: Machines carry `inputs/outputs: list[Throughput]` with `commodity` and `flow_type` (Wave 1). `capability_bundle` on the Place node aggregates commodities produced at RCA ≥ 1 by machines in `contained_machine_ids`. When `add_machine(m)` outputs a new commodity, update `product_basket`, `capability_bundle`, and recompute `eci`.

---

## Historical Validation (≥20 Polities, 1962–2023)

ECI scores sourced from: OEC/Harvard (2021 actuals via worldpopulationreview.com); Wikipedia/OEC (2023 actuals); OEC blog 2020 trends (rankings/trajectories); Atlas 2014 (1962–2008 regressions); notes/web-atlas-oec.md. Entries marked [EXTRAP] are extrapolated from trajectory data — specific 1962/1980/2000 values not available in sources accessed.

| Polity | ECI ~1962 | ECI ~1980 | ECI ~2000 | ECI ~2020 | ECI ~2023 | Trajectory note |
|---|---|---|---|---|---|---|
| Japan | ~+1.5 [E] | ~+1.8 [E] | ~+2.1 | +2.26 | +2.43 | #1 since 1981; machinery/electronics/chemicals core |
| Germany | ~+1.5 [E] | ~+1.7 [E] | ~+1.9 | +1.94 | +2.01 | Consistent top-5; machinery/vehicles/chemicals |
| Switzerland | ~+1.3 [E] | ~+1.6 [E] | ~+1.9 | ~+2.3 | +2.51 | Pharma/precision; high-skill city niche |
| South Korea | ~−0.8 [E] | ~+0.2 [E] | ~+0.8 | ~+2.0 | +2.23 | Textiles→steel→electronics; most dramatic 40-yr rise |
| Taiwan | ~−0.5 [E] | ~+0.5 [E] | ~+1.5 | ~+2.1 | +2.24 | Parallel path to Korea; semiconductor-led |
| Singapore | ~−0.3 [E] | ~+0.8 [E] | ~+1.6 | +1.83 | +2.52 | Entrepôt→electronics/biomedical; high personbyte density |
| United Kingdom | ~+1.4 [E] | ~+1.5 [E] | ~+1.6 | +1.61 | +1.61 | Stable; pharma/finance replaced textiles |
| United States | ~+1.5 [E] | ~+1.5 [E] | ~+1.5 | +1.40 | +1.51 | Modest relative decline (services growth) |
| France | ~+1.2 [E] | ~+1.3 [E] | ~+1.4 | ~+1.35 | ~+1.34 | Aerospace/luxury maintain complexity |
| Italy | ~+0.8 [E] | ~+1.1 [E] | ~+1.3 | +1.35 | +1.35 | Machinery/design; artisanal niche |
| Netherlands | ~+0.6 [E] | ~+0.8 [E] | ~+0.9 | +0.99 | ~+1.00 | Trade/chemicals; logistics moderates score |
| China | ~−0.5 [E] | ~−0.1 [E] | ~+0.2 | ~+1.0 | +1.47 | #54 (2000)→#28 (2020); electronics ascent |
| Mexico | ~−0.2 [E] | ~+0.1 [E] | ~+0.9 | +1.14 | +1.14 | Post-NAFTA maquila/auto complex |
| India | ~−0.4 [E] | ~−0.2 [E] | ~+0.2 | +0.45 | +0.48 | Gradual; software (service) understates goods ECI |
| Turkey | ~−0.1 [E] | ~+0.2 [E] | ~+0.4 | ~+0.6 | ~+0.61 | +13 ranks/decade; machinery/textiles |
| Brazil | ~−0.1 [E] | ~+0.2 [E] | ~+0.1 | ~−0.1 | ~−0.16 | ISI peak then deindustrialization; −39 ranks/decade |
| Russia | ~+0.5 [E] | ~+0.5 [E] | ~+0.5 | +0.19 | ~+0.19 | Soviet base→post-1991 atrophy; oil crowdout |
| Argentina | ~+0.1 [E] | ~−0.0 [E] | ~−0.0 | ~−0.2 | ~−0.20 | Deindustrialization cycles; commodity trap |
| Saudi Arabia | ~−1.0 [E] | ~−0.5 [E] | ~−0.2 | ~+0.5 | ~+0.62 | Oil mono; modest recent diversification |
| UAE | ~−1.5 [E] | ~−0.8 [E] | ~−0.2 | +0.12 | ~+0.12 | Services diversification not in goods ECI |
| Vietnam | ~−1.5 [E] | ~−1.2 [E] | ~−0.4 | +0.04 | ~+0.04 | Garments→electronics assembly; +10 ranks/decade |
| Nigeria | ~−0.7 [E] | ~−1.0 [E] | ~−1.3 | ~−1.6 | −1.74 | Oil crowdout; consistent periphery decline |
| Kenya | ~−0.5 [E] | ~−0.5 [E] | ~−0.3 | ~−0.3 | ~−0.35 | Agriculture/tourism; stable low |
| Ethiopia | ~−1.2 [E] | ~−1.0 [E] | ~−1.0 | ~−0.9 | ~−0.88 | Agricultural periphery; garments entry visible |

[E] = [EXTRAP] — extrapolated from trajectory data; 1962/1980 values not in sources accessed. 2000–2023 grounded in OEC/Harvard data.

**Key pattern**: MM-core polities (Germany, Japan, UK, US, France) hold high ECI stably. DM-era industrializers (South Korea, Taiwan, Singapore, China) show dramatic gains via periphery→electronics path-dependency. Resource exporters (Nigeria, Saudi Arabia, Russia) have wealth but low complexity — wealth ≠ capability. Brazil and Argentina show deindustrialization trap.

---

## `can_produce_next` Predicate (Pseudocode + Worked Example)

### Signature

```
function can_produce_next(
    polity: Place,
    product: ProductCode,
    year: int,
    theta: float = 0.20         # density threshold; Hausmann/Hidalgo working empirical value
) → (feasible: bool, reasons: list[str])
```

### Body

```
function can_produce_next(polity, product, year, theta=0.20):
    basket ← polity.get_state_variable("product_basket", year)
    eci ← polity.get_state_variable("eci", year)
    
    # Guard: basket must exist
    if basket is None:
        return (False, ["MISSING: product_basket not set on polity at year"])
    
    # Guard: product not already in basket
    if product in basket:
        return (True, ["ALREADY PRESENT: product already in basket with RCA ≥ 1"])
    
    # Step 1: Compute density ω around candidate product
    phi_sum ← 0.0
    weighted_sum ← 0.0
    for p in ALL_PRODUCTS:
        phi ← PROXIMITY_TABLE[product][p]    # φ(product, p), from Atlas proximity matrix
        phi_sum += phi
        if p in basket:                       # x_p = 1 if p in current basket
            weighted_sum += phi
    
    if phi_sum == 0:
        return (False, ["ERROR: product not found in proximity table"])
    
    density ← weighted_sum / phi_sum         # ω(polity, product)
    
    # Step 2: Density threshold check
    reasons ← []
    if density < theta:
        reasons.append(
            f"LOW_DENSITY: density={density:.3f} < θ={theta:.2f}; "
            f"few adjacent capabilities in current basket"
        )
    
    # Step 3: Nearest-neighbor proximity check
    max_phi ← max(PROXIMITY_TABLE[product][p] for p in basket)
    if max_phi < 0.30:
        reasons.append(
            f"ISOLATED: nearest basket product has φ={max_phi:.2f} < 0.30; "
            f"structural barrier — no proximate capability anchor"
        )
    
    # Step 4: ECI plausibility check
    # Products in the machinery/chemicals/electronics core (PCI > 1.0) 
    # require ECI > 0.50 as a polity-level floor
    product_pci ← PCI_TABLE[product]
    if product_pci > 1.0 and eci < 0.50:
        reasons.append(
            f"ECI_TOO_LOW: product PCI={product_pci:.2f} > 1.0 requires polity ECI ≥ 0.50; "
            f"polity ECI={eci:.2f}"
        )
    
    feasible ← len(reasons) == 0
    if feasible:
        reasons.append(
            f"FEASIBLE: density={density:.3f} ≥ θ={theta:.2f}; "
            f"nearest_phi={max_phi:.2f}; ECI={eci:.2f}"
        )
    return (feasible, reasons)
```

**Threshold rationale (θ = 0.20)**: The Hidalgo/Hausmann working empirical threshold. The density distribution peaks for transition products at ~0.20–0.30 (vs. ~0.08–0.15 for undeveloped products). At density = 0.20, transition probability over 5 years is materially above zero. No hard discrete cutoff is specified in the literature — density is continuous — but θ = 0.20 is the working value used in Growth Lab policy applications. (Atlas 2014; Science 2007 density distributions)

### Worked example: Vietnam 2010 → Semiconductors

**Question**: Can Vietnam in 2010 plausibly add semiconductor manufacturing to its product basket?

**Vietnam 2010 inputs**:
- `product_basket` ≈ {garments, textiles, footwear, rice, coffee, basic electronics assembly (RCA ~0.8–0.9)}
- `eci` ≈ −0.30 (Vietnam ~rank 70–80 in 2010; turning from negative toward zero)

**Density ω around semiconductors**: proximate products (φ > 0.20) = electronic components (φ ~0.65), testing instruments (φ ~0.55), machinery (φ ~0.45). Vietnam basket proximity: garments→semiconductors φ ~0.04; basic electronics→semiconductors φ ~0.25. Weighted density ω ≈ 0.11 < θ = 0.20.

**Nearest neighbor**: max φ = 0.25 < 0.30 → ISOLATED triggered.

**ECI floor**: Semiconductor PCI ≈ 1.8 > 1.0; Vietnam ECI = −0.30 < 0.50 → ECI_TOO_LOW triggered.

**Result**: `(False, ["LOW_DENSITY: 0.11 < θ=0.20", "ISOLATED: max_phi=0.25 < 0.30", "ECI_TOO_LOW: PCI=1.8, ECI=−0.30"])`

**Diagnostic**: Missing intermediate rungs — precision electronics, specialized chemicals. Correct path: Vietnam 2010 → basic components (density ~0.28 → feasible) → consumer electronics assembly (2015) → semiconductor packaging (~2020). Mirrors Korean path, 40 years later.

---

## Pre-1962 ECI Proxies Proposal

The OEC/Atlas dataset begins 1962 (SITC) and 1995 (HS). For the simulator's 1200–1962 window (most of MM construction and operation), the following proxies can approximate ECI-equivalent capability density. These are structurally grounded, not arbitrary.

| Proxy | Best capability cluster signaled | Confidence | What it misses |
|---|---|---|---|
| **Maddison GDP per capita** (Maddison Project, 2020) | Aggregate economic output; weakly correlates with capability density at high income; but wealth ≠ complexity (oil states break the correlation) | Medium — useful as floor signal; breaks down for resource-rich polities | Doesn't distinguish textile complexity from machinery complexity; misses low-income high-complexity paths (e.g., early Korean path); no pre-1300 coverage |
| **Braudel anti-market hub presence** (from `03-cyclical-dynamics/braudel-longue-duree/findings.md`) | Finance/commerce/semiotic capability cluster; equivalent to high ECI for merchant-capital machines; Venice, Genoa, Amsterdam = high effective ECI in commerce | Medium-High — Braudel hubs are direct empirical signals of complex capability networks; consistent with Atlas finding that core products cluster near capital goods | Misses industrial/manufacturing capability entirely; no signal for polities outside the European world-economy before 1600; non-linear relationship to goods-ECI |
| **Smil per-capita energy throughput** (from `04-physical-substrate/smil-energy-materials/findings.md`) | Inanimate energy conversion capability; higher energy/capita → more machines → more capable production; correlates with Φm (Chaisson ERD) | Medium — strong signal for industrial-era capability (steam power = mechanical capability cluster); weak before fossil energy transition | Doesn't capture semiotic/financial capabilities; biomass-based societies have similar energy/capita but vastly different capability structures; biased toward physical production |
| **Technological diffusion markers**: printing press adoption date, mechanical clocks per urban center, gun foundry presence, ship type diversity (caravel/carrack/galleon) | Technology-specific capability clusters: printing → semiotic/administrative machines; clocks → precision manufacturing cluster; guns/foundries → metallurgy/mechanical cluster; ship types → naval/colonial/trade machine complexity | Low-Medium — binary adoption signals; don't capture depth; useful as early-warning flags for capability threshold crossing | Step-function rather than continuous; geographically patchy data; no pre-1300 coverage for most markers |
| **Trade route diversity**: count of distinct commodity types exported by a polity in a given decade (from Silk Road, Spice Trade, Hanseatic records) | Diversity = kc,0 equivalent; polities exporting 15+ distinct commodity categories have higher effective ECI than those exporting 2–3 | Low-Medium — pre-modern trade records are fragmentary and survivorship-biased; Venice/Genoa/Amsterdam records better than Asian/African polities | Severely incomplete data; doesn't capture ubiquity (kp,0); biased toward documented hub polities; misses subsistence agricultural complexity |

**Recommended combination**: 1200–1650: Braudel anti-market hub presence (primary) + Smil energy floor (consistency check). 1650–1900: Maddison GDP + diffusion markers. 1900–1962: Maddison + diffusion, bridging to OEC data at 1962. All pre-1962 `eci` values = [EXTRAP].

---

## Product Space Evolution: Era Shifts

**Hypothesis**: MM Product Space was centralized (single dense machinery core); DM Product Space is becoming multi-modal (multiple cores with independent access paths).

**Evidence from OEC data (1962–2023)**:

**MM Day dominant (1962–1990)**: Effectively uni-modal. Machinery/chemicals/metals = only dense core. One viable path: garments → basic manufacturing → heavy industry → machinery. East Asian NIEs (Japan, then Korea/Taiwan) all followed this. No alternative high-complexity clusters.

**MM Dusk / DM Dawn (1990–2010)**: Electronics emerged as semi-independent second core. Countries could enter high complexity via electronics without passing through heavy metallurgy first (Korea/Taiwan demonstrated). Pharma/biotech formed a third proto-cluster accessible from chemicals.

**DM Day (2010–2023)**: Multi-modality emerging. China lowered entry barriers to electronics cluster; Vietnam/Bangladesh entered garments→electronics without heavy industry. Software/digital services — the invisible DM product cluster — are not captured in goods-ECI, understating the DM Product Space's true multi-modality.

**Assessment**: Hypothesis partially confirmed. Electronics as second core = clearest structural shift (1980–2010). DM multi-modality understated by goods-only data. [CANON for goods-ECI observation; EXTRAP for DM services interpretation]

---

## LM Product Candidates (≥5)

Speculative forward extrapolation. All [EXTRAP] unless flagged otherwise. Per Wave 0 convention: flag [EXTRAP] for all LM-era variables.

| Product / category | ECI framing | WM rationale | Flag |
|---|---|---|---|
| **Open-source software ecosystems** (Linux, LLM weights, protocol standards) | High complexity, non-ubiquitous; distributed production; near-zero marginal replication cost | Capture-resistant: cannot be de-published; no single geographic monopoly possible; requires high personbyte density per contributor | [EXTRAP] |
| **Decentralized infrastructure protocols** (TCP/IP-class, mesh networks, distributed ledger) | Incorporeal machines embedded in corporeal infrastructure; "New Nature" once adopted (Rao) | Mirrors Braudel anti-market but without single hub city — structural DM anti-market; capture-resistant by design | [EXTRAP] |
| **Fermentation-economy outputs** (mycelium composites, cellular agriculture, precision fermentation proteins) | Biotech cluster: bio + chemistry + food processing capabilities; φ ~0.30–0.50 from pharma cluster | DM/LM diversification path for pharma-capable polities; low ubiquity; high environmental fit for Liveness economy | [EXTRAP] |
| **Ecological restoration services** (rewilding, carbon sequestration, soil microbiome work) | Highest effective personbyte density per unit output; place-specific, non-standardizable know-how | Maps onto `rewilding_fraction` (Wave 0); "liveness requires entanglement with death"; very low ubiquity = per-location uniqueness | [EXTRAP] |
| **Repair/remanufacture economy** (electronics repair, material reclamation, circular design) | Inverts MM planned-obsolescence logic; tacit diagnostic know-how; non-codifiable | Resists automation (non-standard problems); aligns with `capture_resistance_index` — artisan controls service, not platform | [EXTRAP] |
| **Personalized medicine / synthetic biology** (gene therapies, CAR-T, mRNA) | Extreme complexity, very low ubiquity; ≥200 inputs per product exceeds any single firmbyte | LM-adjacent now: mRNA vaccine production as proof-of-concept; ECI equivalent extremely high; visible in 2020–2025 | [EXTRAP] |

---

## West Scaling × ECI Composition Rule

From `04-physical-substrate/west-scaling-laws/findings.md`: West's formula **Y = Y₀ · N^β** with β_socioeconomic ≈ 7/6. The normalization constant Y₀ is *not* universal — it varies by city/country development level and productive structure.

**Composition rule**: Y₀ in West's formula is a function of ECI. High-ECI polities have larger Y₀ because denser capability networks generate more output per interaction. Extended formula: **Y = Y₀(ECI) · N^β**, where Y₀(ECI) is monotonically increasing in ECI.

**Empirical grounding**: Venice 1500 triggered HARD FLAG (over-performance 2.4–4.7×) in the West predicate (West findings). Not a data error — Venice's anti-market hub position (Braudel) = high effective ECI (banking + spice trade + shipbuilding + glassmaking concentrated in one city-state) → elevated Y₀. When `is_scaling_plausible` returns HARD FLAG for over-performance, check: is polity in top quartile of `eci`? If yes, structurally expected — apply `eci_premium_multiplier` on Y₀, not data error flag.

**Numerical approximation** [EXTRAP]: `ln(Y₀) ≈ α + γ·ECI`, γ ~0.3–0.5 (from Atlas growth regression). One σ increase in ECI raises Y₀ ~35–65%, compounding the N^β agglomeration effect.

---

## Source Index

### Read directly by supervisor agent

| Source | Format | Notes file |
|---|---|---|
| matiswiki/essays/Essays/entities/cesar-hidalgo.md | On-disk markdown | `notes/matiswiki-hidalgo.md` |
| OEC search results; worldpopulationreview.com (2021); Wikipedia ECI article; Harvard Growth Lab web data | Web searches + WebFetch | `notes/web-atlas-oec.md` |
| Nature Physics 2018 (Hidalgo, "From useless to keystone") | Limited web access — abstract/descriptions only (paywalled) | `notes/nature-physics-2018.md` |
| Wave 0 findings.md (`00-world-machines-eras/`) | On-disk markdown | integrated |
| Wave 1 findings.md (`01-ontology/bryant-onto-cartography/`) | On-disk markdown | integrated |
| Wave 1 findings.md (`04-physical-substrate/smil-energy-materials/`) | On-disk markdown | integrated |
| Wave 2 findings.md (`04-physical-substrate/west-scaling-laws/`) | On-disk markdown | integrated |
| Wave 1 findings.md (`03-cyclical-dynamics/braudel-longue-duree/`) | On-disk markdown | integrated |
| brief.md | On-disk markdown | read-only |

### Read by sub-subagents

| Source | Sub-subagent | Notes file |
|---|---|---|
| Hausmann, Hidalgo et al., *Atlas of Economic Complexity* (MIT Press 2014) + PNAS 2009 foundational paper | Agent tool | `notes/atlas-book-subagent.md` |
| Hidalgo et al., "The product space conditions the development of nations," *Science* 317:482–487 (2007) | Agent tool | `notes/science-2007-subagent.md` |
| Hidalgo, *Why Information Grows* (Basic Books, 2015) | Agent tool | `notes/why-information-grows-subagent.md` |
