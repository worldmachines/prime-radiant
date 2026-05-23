# Findings — Geoffrey West, Urban Scaling Laws

**Agent**: Wave 2 / 04-physical-substrate / west-scaling-laws  
**Date**: 2026-05-23  
**Status**: DONE  
**Sources composed from**: `notes/plan.md`, `notes/matiswiki-west-notes.md`, `notes/bettencourt-pnas-2007.md`, `notes/temporal-stability-premod.md`, `notes/bettencourt-science-2013.md`

---

## Scaling-Law Formalism with Canonical Exponents

### The formula

**Y = Y₀ · N^β**

where Y = the urban indicator (GDP, road length, patents, etc.), N = city population, Y₀ = normalization constant (city/country-specific; not universal), β = scaling exponent (universal across urban systems).

The exponent β is the load-bearing quantity. Y₀ shifts based on development level and industrial structure but does not change the scaling relationship. Universality lives entirely in β.

**Theoretical derivation** (Bettencourt, *Science* 2013): All exponents derive from a single agglomeration increment δ = 1/6, produced by four principles: (1) mixing population (cities allow citizens to explore the full settlement), (2) incremental network growth (infrastructure connects people as they join), (3) bounded human effort (G ≡ social output per interaction × area per capita, is scale-invariant: dG/dN = 0), (4) socioeconomic output proportional to local social interactions (Y = G·N²/Aₙ). Together these give β_socioeconomic = 1 + δ = 7/6 ≈ 1.167 and β_infrastructure = 1 − δ = 5/6 ≈ 0.833.

### Canonical exponents by indicator

| Indicator | β (canonical) | Source | 95% CI | N cities |
|---|---|---|---|---|
| **Infrastructure (sub-linear cluster)** | | | | |
| Gasoline stations | 0.77 | Bettencourt et al. 2007, Table 1 | [0.74, 0.81] | 318 US MSAs |
| Road surface | 0.83 | Bettencourt et al. 2007, Table 1 | [0.74, 0.92] | 29 German cities |
| Road network volume | **5/6 ≈ 0.833** | Bettencourt 2013 (theoretical) | — | — |
| Electrical cable length | 0.87 | Bettencourt et al. 2007, Table 1 | [0.82, 0.92] | 380 German cities |
| Network volume (empirical) | 0.849 | Bettencourt 2013, Fig. 1A | ±0.038 | 415 US MSAs 2006 |
| Land area | ~0.67–0.93 | Bettencourt 2013 / JRSI 2016 | [0.56, 1.04] | multi-country |
| **Individual needs (linear cluster)** | | | | |
| Total housing | 1.00 | Bettencourt et al. 2007, Table 1 | [0.99, 1.01] | 316 US MSAs |
| Household water consumption | 1.01 | Bettencourt et al. 2007, Table 1 | [0.89, 1.11] | 295 Chinese cities |
| Household electricity | 1.00–1.05 | Bettencourt et al. 2007, Table 1 | varies | Germany/China |
| **Socioeconomic output (super-linear cluster)** | | | | |
| Socioeconomic rates (theoretical) | **7/6 ≈ 1.167** | Bettencourt 2013 (theoretical) | — | — |
| Total wages | 1.12 | Bettencourt et al. 2007, Table 1 | [1.09, 1.13] | 361 US MSAs |
| GDP (Germany) | 1.13 | Bettencourt et al. 2007, Table 1 | [1.03, 1.23] | 37 cities |
| GDP (Europe, pooled) | 1.17 | Bettencourt & Lobo 2016 | [1.11, 1.22] | 102 EU cities |
| Total bank deposits | 1.08 | Bettencourt et al. 2007, Table 1 | [1.03, 1.11] | 267 US MSAs |
| Inventors | 1.25 | Bettencourt et al. 2007, Table 1 | [1.22, 1.27] | 331 US MSAs |
| New patents | 1.27 | Bettencourt et al. 2007, Table 1 | [1.25, 1.29] | 331 US MSAs |
| Private R&D employment | 1.34 | Bettencourt et al. 2007, Table 1 | [1.29, 1.39] | 266 US MSAs |
| New AIDS cases | 1.23 | Bettencourt et al. 2007, Table 1 | [1.18, 1.29] | 93 US cities |
| Gross metropolitan product | 1.126 | Bettencourt 2013, Fig. 1B | ±0.023 | 363 US MSAs 2006 |

**Three canonical clusters for the simulator** (use these as defaults):
- `β_infrastructure ≈ 5/6 ≈ 0.83` (road volume, cables, gas stations)
- `β_individual ≈ 1.0` (housing, household water/electricity)
- `β_socioeconomic ≈ 7/6 ≈ 1.17` (GDP, wages, patents, crime, disease)

Note: β for innovation indicators (patents, R&D) clusters at 1.25–1.34 — significantly above the GDP exponent. For the simulator, distinguish `β_innovation ≈ 1.27` from `β_gdp ≈ 1.15–1.17`.

### `scaling_exponents` schema fragment (plugs into Bryant Place)

New StateVariable block for Place nodes, `wave_source = "wave2_west"`:

```
Place.scaling_state:
  population: int                        # N; required for predicate
  beta_infrastructure: float = 5/6       # canonical West/Bettencourt
  beta_socioeconomic: float = 7/6        # canonical West/Bettencourt
  beta_innovation: float = 1.27          # Bettencourt 2007 (patents, inventors)
  beta_individual: float = 1.0           # canonical (housing, water)
  delta_agglomeration: float = 1/6       # derived from Bettencourt 2013
  y0_reference_city: str | None          # id of reference Place for normalization
  scaling_era: enum {mm | dm | lm}       # which era's β values apply
  canon_flag: str                        # "[CANON]" for β values; "[EXTRAP]" for era-specific βs
```

These fields add to Bryant's Place schema via `state_variables: list[StateVariable]`, consistent with the existing `wave_source` convention. They do **not** replace Smil's per-machine Throughput fields.

---

## Temporal Stability of Exponents

**Result**: Cross-sectional β exponents are stable. Apparent longitudinal shifts are measurement artefacts.

Bettencourt & Lobo (2016, *JRSI*) analyzed 102 European metropolitan areas across 12 countries (Austria, Belgium, Czech Republic, France, Germany, Italy, Netherlands, Poland, Spain, Sweden, Switzerland, UK) in a single cross-sectional snapshot (~2010–2012 data). GDP β = 1.17 [1.11, 1.22]; urbanized area β = 0.93 [0.88, 0.98] — consistent with US results. The paper explicitly assumes β is time-independent.

Bettencourt et al. (2020, *JRSI*) — the temporal companion — showed that longitudinal (city-level time-series) estimates of β diverge when city population growth γ_i → 0: temporal exponent a_i = β̄ + (η/γ_i), where η is the intensive growth rate of the indicator. Stagnating post-industrial cities show wildly divergent apparent exponents (Pittsburgh congestion cost temporal β = −32.6 while cross-sectional β ≈ 1.17). This is a measurement artefact of differential city growth rates, not a structural change in the scaling law.

**For the 1600–2000 MM window**: treat cross-sectional β as a fixed primitive. No evidence of a structural regime change in β values across the MM Day phase. Post-1970 deindustrializing cities' divergent behaviour is a **Machine stress signal** (city γ_i → 0 = MM Dusk symptom), not a law change.

**For scale-shift over longer periods**: Bettencourt et al. 2007 finds temporal stability for patents/inventors 1980–2001 specifically (the only direct test). Europe–US comparison suggests β is geographically universal. This supports treating β as a regime-level constant across the full MM-to-DM transition.

---

## Pre-modern Applicability

**Result**: STRONG applicability. Confidence: HIGH.

Ortman, Cabaniss, Sturm & Bettencourt (2015, *Science Advances*; commonly cited as "2014" from the PLOS ONE predecessor) studied the pre-Hispanic **Basin of Mexico** across four periods spanning 2,670 years (1150 BCE – 1520 CE): Formative, Classic (Teotihuacan era), Toltec, and Aztec, plus 1960 modern Mexico as validation.

| Period | Area exponent α | R² | Monument exponent | House-area exponent |
|---|---|---|---|---|
| Formative | 0.711 [0.673, 0.749] | 0.855 | — | — |
| Classic | 0.632 [0.583, 0.681] | 0.707 | — | — |
| Toltec | 0.718 [0.684, 0.753] | 0.777 | — | — |
| Aztec | 0.764 [0.734, 0.793] | 0.830 | — | — |
| **All periods** | 0.63–0.76 (within 2/3–5/6 range) | 0.71–0.86 | 1.177 [1.028, 1.327] | 1.190 [1.083, 1.298] |

Area exponents all fall within the theoretically predicted range [2/3, 5/6]. Monument construction and house area (socioeconomic proxies) cluster at ~1.18, matching modern GDP/innovation exponents. **No statistically significant parameter change** across any of the four periods.

Authors' conclusion: "The essential processes that lead to increasing returns in contemporary cities may have characterized human settlements throughout history. Increasing returns do not require modern forms of political or economic organization."

**Simulator implication**: Scaling law fields (`beta_infrastructure`, `beta_socioeconomic`) apply to **all city-nodes in the simulator**, including the MM construction phase (1200–1600). Pre-modern cities do not require a separate scaling schema. The fields are regime-invariant primitives.

---

## DM/LM Scaling-Signature Hypotheses

### MM city signature [CANON — indirect; exponent values empirically CANON]

High sub-linear infrastructure exponent (β_infra ≈ 0.83): economies of scale from standardization and legibility — the MM's core optimization creates infrastructure networks whose efficiency gains are captured in the sub-linear exponent. High super-linear socioeconomic exponent (β_socio ≈ 1.15–1.27): network effects from legibility and coordination — legible populations are maximally interactive populations.

The MM may be *defined* by extremizing both exponents simultaneously: maximum economy-of-scale on infrastructure AND maximum increasing-returns on social output. The finite-time singularity dynamic (cities must innovate at ever-faster rates to sustain growth) is the MM's characteristic metabolic pathology — consistent with `mm_byproduct_load` rising toward `critical` and `narrative_coherence` declining under pace acceleration.

### DM city hypothesis [EXTRAP]

DM cities may show: (1) **flatter β_socioeconomic** toward 1.0 (less standardization → less coordination bonus, more variety per node), or (2) **multi-regime scaling** within a single city — different sub-populations operating under different effective β values simultaneously. The DM's pluralism and push character (multiple independent scaling regimes coexisting) may manifest as higher variance in Y₀ across city districts, not a shift in β itself.

Alternative hypothesis: β_infrastructure may drift toward 1.0 (less legibility → less economy-of-scale; each node has idiosyncratic infrastructure requirements). This is testable against post-2000 data on infrastructure efficiency in high-pluralism cities.

### LM city hypothesis [EXTRAP]

Capture-resistant cities may show sub-linear output curves: **β_socioeconomic → 1.0 or below**. The mechanism: if individual agents maximize intrinsic value rather than exchange value (capture-resistance as first-order LM property per Rao), the social reactor dynamic breaks down. G (social output per interaction) declines not from lower interaction frequency but from lower extraction of surplus per interaction. A city that optimizes for liveness, not productivity, structurally departs from the West framework's agglomeration logic.

Bettencourt 2013 notes that G is a conservation law; if LM cities systematically violate it (G declines with N), the 7/6 exponent does not apply. [EXTRAP — requires empirical test against future data]

---

## City Schema Decision: Aggregation vs. Node

| Dimension | Aggregation approach (city = sum of machines) | Separate-node approach (city = its own node) | Recommendation |
|---|---|---|---|
| Bryant alignment | Consistent: Place IS Machine, contains others | Inconsistent: creates a non-Bryant entity class | **Aggregation wins** |
| West compatibility | Requires summing machine throughputs to get N → scaling check | Places carry scaling_state directly alongside machine-level data | Both needed; add scaling_state to Place |
| Smil compatibility | Per-machine Throughputs already on machines | Per-city aggregate is redundant | Compose: predicate reads both |
| Query ergonomics | `GET /snapshot?place_id=P` returns all contained machines | Separate query needed | Aggregation cleaner |
| Practical limitation | Summing heterogeneous machines to get "GDP equivalent" is ill-defined for pre-modern cities | Separate node gets own `population` and `scaling_exponents` fields | Add to Place schema |

**Recommendation**: Cities remain **Places** (Bryant subclass of Machine) with `is_place = True` and `contained_machine_ids`. Add a new `scaling_state` block of StateVariables tagged `wave_source = "wave2_west"` to the Place schema. This gives cities their own scaling state without creating a new entity class.

**How Smil's per-machine throughput composes with West's per-city aggregate**: 
- Smil's throughputs populate individual machine inputs/outputs (bottom-up)
- West's scaling predicate operates on the Place node's aggregate population and claimed outputs (top-down)  
- The predicate checks internal consistency: do the summed machine-level Throughputs produce a city-level Y consistent with Y = Y₀·N^β?
- When Smil and West diverge, the divergence is a Violation that the `is_scaling_plausible` predicate surfaces

---

## `is_scaling_plausible` Predicate (Pseudocode)

### Signature

```
function is_scaling_plausible(
    city: Place,
    year: int,
    indicator: str,                  # e.g. "gdp_proxy", "road_network", "innovation_proxy"
    claimed_value: float,            # Y claimed (from Throughput or StateVariable)
    beta: float,                     # scaling exponent for indicator
    reference_city: Place | None,    # if None, use canonical Y₀ estimates
    tolerance: float = 0.40          # 40% divergence = warning; >100% = hard flag
) → ScalingResult(plausible: bool, expected: float, ratio: float, diagnostics: list[str])
```

### Body

```
function is_scaling_plausible(city, year, indicator, claimed_value, beta,
                               reference_city=None, tolerance=0.40):

    # 1. Get city population at year
    N ← city.get_state_variable("population", year)
    if N is None or N <= 0:
        return ScalingResult(
            plausible = False,
            expected = None,
            ratio = None,
            diagnostics = ["FAIL: population not set on city node"]
        )

    # 2. Compute expected value
    if reference_city is not None:
        # Use reference city to normalize Y₀
        N_ref ← reference_city.get_state_variable("population", year)
        Y_ref ← reference_city.get_indicator(indicator, year)
        if N_ref is None or Y_ref is None:
            return ScalingResult(plausible=None, diagnostics=["SKIP: reference city data missing"])
        Y₀ ← Y_ref / (N_ref ** beta)
    else:
        # Use canonical Y₀ table (Bettencourt 2013 calibration; requires matching units)
        Y₀ ← CANONICAL_Y0[indicator]   # e.g. from empirical median across dataset

    Y_expected ← Y₀ × (N ** beta)

    # 3. Compute divergence ratio
    ratio ← claimed_value / Y_expected

    # 4. Classify
    diagnostics ← []

    if ratio > (1.0 + tolerance):
        diagnostics.append(
            f"OVER-PERFORMS: {city.id} claims {claimed_value:.2f}; "
            f"expected {Y_expected:.2f} (ratio {ratio:.2f}) for β={beta}"
        )
    elif ratio < (1.0 - tolerance):
        diagnostics.append(
            f"UNDER-PERFORMS: {city.id} claims {claimed_value:.2f}; "
            f"expected {Y_expected:.2f} (ratio {ratio:.2f}) for β={beta}"
        )

    # 5. Hard flag: >2× expected or <0.25× expected
    if ratio > 2.0 or ratio < 0.25:
        diagnostics.append(
            f"HARD FLAG: ratio {ratio:.2f} exceeds 2× bound — "
            f"possible data error, monopoly rent, or structural outlier"
        )

    plausible ← len([d for d in diagnostics if "HARD FLAG" in d]) == 0
    return ScalingResult(plausible=plausible, expected=Y_expected,
                         ratio=ratio, diagnostics=diagnostics)
```

### Worked example: Venice 1500 (Smil throughputs → predicate)

**Inputs from Smil findings.md**:
- `city = place:venice-lagoon-1500`
- `year = 1500`
- `N = 100,000` (city proper)
- `energy_per_capita = 30 GJ/yr` (Venice aggregate ~3 PJ / 100k pop)
- `trade_output_spices = 500–1,000 t/yr` (via Venice–Alexandria route)
- `infrastructure_proxy = 3,000` (Arsenale workforce as infra-labor indicator)

**Check 1: Individual needs — energy per capita (β = 1.0)**

Individual-needs indicators scale linearly; per-capita value is scale-invariant. Venice at 30 GJ/yr per capita is within Smil's "wealthy late-medieval European city" range of 25–35 GJ/yr. **Result: PLAUSIBLE, ratio ≈ 1.0.**

**Check 2: Socioeconomic output — spice trade (β ≈ 1.17)**

Reference city: Florence, N_ref = 70,000, trade throughput Y_ref ≈ 150 t/yr spice access (similar era, smaller entrepôt).  
Expected for Venice: Y₀ = 150 / (70,000^1.17) ≈ 1.33 × 10⁻⁴; Y_expected = 1.33×10⁻⁴ × (100,000^1.17) ≈ **211 t/yr**.  
Venice claimed: 500–1,000 t/yr.  
Ratio: 2.4–4.7×.

**Result: HARD FLAG — Venice over-performs on socioeconomic scaling by 2.4–4.7×.**

**Diagnosis**: This is not a data error. Venice's monopoly on the Levantine spice trade gives it a structural Y₀ advantage — it captures rents that West's model would distribute across many cities. The HARD FLAG correctly identifies Venice as a **bright object** (Bryant gravitational type) operating above base scaling due to its Wallerstein `core` position and entrepôt monopoly. The simulator should log: `scaling_outlier = True`, `outlier_mechanism = "monopoly_rent_position"`, `world_system_position = core`.

**Predicate return**:
```
ScalingResult(
  plausible = False,   # hard flag triggered on spice trade indicator
  expected = 211,      # t/yr at β=1.17 from Florence reference
  ratio = 2.4–4.7,
  diagnostics = [
    "HARD FLAG: ratio 2.4–4.7 exceeds 2× bound — monopoly rent / structural outlier",
    "EXTRAP: Florence reference Y₀ is approximate; historical trade figures uncertain"
  ]
)
```

**What this tells the simulator**: Venice 1500 is structurally anomalous by West's base scaling — exactly as expected for a dominant trade entrepôt. The predicate's HARD FLAG is informative, not erroneous. Implementation note: cities with `wallerstein_position = core` and `gravitational_type = bright` should be expected to over-perform; the simulator can apply a `monopoly_premium_multiplier` on their Y₀ for socioeconomic indicators.

---

## Source Index

### Read directly by this agent

- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/superlinear-scaling.md` → `notes/matiswiki-west-notes.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/geoffrey-west.md` → `notes/matiswiki-west-notes.md`
- Bettencourt 2013 *Science* PDF (downloaded via webfetch, extracted via pdftotext) → `notes/bettencourt-science-2013.md`
- Wave 0 `research/00-world-machines-eras/findings.md`
- Wave 1 `research/01-ontology/bryant-onto-cartography/findings.md`
- Wave 1 `research/04-physical-substrate/smil-energy-materials/findings.md`
- `research/04-physical-substrate/west-scaling-laws/brief.md`

### Read by sub-subagents (delegated)

- Bettencourt, Lobo, Helbing, Kühnert, West — "Growth, innovation, scaling, and the pace of life in cities" *PNAS* 104:17 (2007) — full PDF recovered and extracted → `notes/bettencourt-pnas-2007.md`
- Bettencourt & Lobo — "Urban scaling in Europe" *JRSI* 13(116) (2016) — PMC full text → `notes/temporal-stability-premod.md`
- Ortman, Cabaniss, Sturm, Bettencourt — "Settlement scaling and increasing returns in an ancient society" *Science Advances* 1(1) (2015) — PMC full text → `notes/temporal-stability-premod.md`
- Bettencourt, Lobo, et al. (2020) "The interpretation of urban scaling analysis in time" *JRSI* — PMC7061707 — temporal stability interpretation → `notes/temporal-stability-premod.md`
