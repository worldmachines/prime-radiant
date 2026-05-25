# Notes — research/04-physical-substrate/west-scaling-laws/findings.md

## Source

- File: `research/04-physical-substrate/west-scaling-laws/findings.md`
- Status: DONE (2026-05-23)
- Sources: matiswiki superlinear-scaling + Geoffrey-West entity; Bettencourt et al. *PNAS* 104:17 (2007); Bettencourt *Science* 340:1438 (2013); Bettencourt & Lobo *JRSI* 13(116) (2016); Ortman et al. *Science Advances* 1(1) (2015) — pre-Hispanic Basin of Mexico; Bettencourt et al. (2020) *JRSI* temporal interpretation
- Wave: 2 (depends on Wave 0 era frame, Wave 1 Bryant, Wave 1 Smil throughputs)

## Entities the schema must represent

- **Place (City)** — Bryant subclass of Machine with `is_place = True` and `contained_machine_ids`. Cities are NOT a separate node class; they remain Places (decision confirmed in brief). City-specific scaling state lives in a `scaling_state` block tagged `wave_source = "wave2_west"`.
- **scaling_state block** — set of StateVariables on Place node carrying N, β values, Y₀ reference, δ, scaling_era.
- **reference_city** — optional pointer (id) to another Place used as Y₀-normalization anchor by the `is_scaling_plausible` predicate.
- **ScalingResult** — predicate return object (plausible: bool, expected: float, ratio: float, diagnostics: list[str]). Probably not a card-schema entity per se, but a predicate output type.

## Relations the schema must encode

- **Place.population (N)** — required field; predicate fails if null/zero. Already a StateVariable on Place via Bryant.
- **Place.scaling_state → contained Machine throughputs** — predicate checks internal consistency: summed machine-level Throughputs (bottom-up, Smil) must be consistent with city-level Y predicted by `Y = Y₀ · N^β` (top-down, West). Divergence becomes a Violation.
- **Place → reference_city → Y₀** — cross-Place reference relation for normalization. Reference city must have `population` and the same `indicator` set at the same `year`.
- **Place → era classification** — `scaling_era: enum {mm | dm | lm}` field selects which era's β values apply. Schema-level cross-reference to Wave 0's world_machine_phase.
- **Place over time → temporal exponent (a_i) vs cross-sectional β** — Bettencourt 2020: temporal a_i = β̄ + (η/γ_i). Schema must NOT confuse them; β stays cross-sectional / regime-invariant. Stagnating-city anomalies (γ_i → 0) are flagged as Machine stress signals, not law changes.
- **Hidalgo composition**: Place.Y₀ depends on Place.eci (`Y₀(ECI)` monotonically increasing). Cross-wave coupling.

## Attributes / state variables

### Place-level `scaling_state` block (new StateVariables; wave_source = `wave2_west`)

```
Place.scaling_state:
  population: int                          # N; required for predicate
  beta_infrastructure: float = 5/6         # canonical West/Bettencourt
  beta_socioeconomic: float = 7/6          # canonical West/Bettencourt
  beta_innovation: float = 1.27            # Bettencourt 2007 patents/inventors
  beta_individual: float = 1.0             # canonical (housing, water)
  delta_agglomeration: float = 1/6         # derived from Bettencourt 2013
  y0_reference_city: str | None            # id of reference Place for normalization
  scaling_era: enum {mm | dm | lm}         # which era's β values apply
  canon_flag: str                          # "[CANON]" for β values; "[EXTRAP]" for era-specific βs
```

### Canonical β values (full table from findings)

| Indicator class | β | Notes |
|---|---|---|
| **Infrastructure (sub-linear)** | — | — |
| Gasoline stations | 0.77 | Bettencourt 2007 |
| Road surface | 0.83 | Bettencourt 2007 |
| Road network volume | 5/6 ≈ 0.833 | theoretical, Bettencourt 2013 |
| Electrical cable length | 0.87 | Bettencourt 2007 |
| Network volume (empirical) | 0.849 | Bettencourt 2013 |
| Land area | ~0.67–0.93 | varies |
| **Individual needs (linear)** | — | — |
| Total housing | 1.00 | — |
| Household water | 1.01 | — |
| Household electricity | 1.00–1.05 | — |
| **Socioeconomic output (super-linear)** | — | — |
| Socioeconomic rates (theory) | 7/6 ≈ 1.167 | Bettencourt 2013 |
| Total wages | 1.12 | — |
| GDP (Germany) | 1.13 | — |
| GDP (Europe pooled) | 1.17 | — |
| Bank deposits | 1.08 | — |
| Inventors | 1.25 | — |
| New patents | 1.27 | — |
| Private R&D employment | 1.34 | — |
| AIDS cases | 1.23 | — |
| Gross metropolitan product | 1.126 | — |

**Three canonical clusters for simulator defaults**:
- `β_infrastructure ≈ 5/6 ≈ 0.83`
- `β_individual ≈ 1.0`
- `β_socioeconomic ≈ 7/6 ≈ 1.17`
- Plus distinguished `β_innovation ≈ 1.27`

### Pre-modern β confirmation (Basin of Mexico, 1150 BCE – 1520 CE)

| Period | Area exponent α | Monument β | House-area β |
|---|---|---|---|
| Formative | 0.711 | — | — |
| Classic | 0.632 | — | — |
| Toltec | 0.718 | — | — |
| Aztec | 0.764 | — | — |
| **All periods** | 0.63–0.76 (within 2/3–5/6) | 1.177 | 1.190 |

All within theoretically predicted range. No statistically significant parameter change across 2,670 years.

## Vocabularies / enums

- **scaling_era** enum: `mm | dm | lm` (selects which β set applies if era-specific deviations are claimed)
- **scaling indicator** (informal label, not a strict enum — refers to the Y being checked): `gdp_proxy | road_network | innovation_proxy | housing | water_consumption | electricity | wages | patents | inventors | bank_deposits | gross_metropolitan_product | infrastructure_volume | land_area | crime | aids_cases`
- **scaling cluster** (3 buckets): `infrastructure | individual | socioeconomic` (+ optional `innovation` as super-socio sub-cluster)
- **scaling_outlier_mechanism**: `monopoly_rent_position | eci_premium | wallerstein_core_position | gravitational_bright_object | other` (for HARD FLAG diagnostics)
- **Bettencourt 2013 first principles** (4 named, not really an enum but documented vocabulary): `mixing_population | incremental_network_growth | bounded_human_effort | output_proportional_to_interactions`

## Constraints

- **β is regime-invariant.** Cross-sectional β values apply across the full MM (1200–2150) span. Pre-modern β confirmed by Ortman 2015 (Basin of Mexico, 1150 BCE – 1520 CE). Schema field `scaling_era` exists for forward-looking [EXTRAP] DM/LM hypothesis testing, not for backward-looking MM revision.
- **β must NOT be inferred from city time-series.** Bettencourt 2020 proves temporal a_i = β̄ + (η/γ_i) — temporal exponents diverge under low population growth. Schema must store cross-sectional β only; temporal divergence is a Machine stress signal (the city is stagnating; γ_i → 0 = MM Dusk symptom).
- **Y₀ is NOT universal.** Y₀ varies by city/country development level, productive structure, and ECI. Schema must store reference_city pointer OR canonical Y₀ table, but not a single global Y₀.
- **Y₀ depends on ECI** (cross-wave): `ln(Y₀) ≈ α + γ·ECI`, γ ~0.3–0.5. The `is_scaling_plausible` HARD FLAG must cross-check `eci` top-quartile membership before flagging as data error.
- **Cities = Places, not new node class.** Decision per brief: cities remain Bryant Places with `is_place = True` and `contained_machine_ids`. No new entity class.
- **Smil + West composition rule**: Smil populates per-machine Throughputs (bottom-up); West predicate operates on Place's aggregate N and claimed Y (top-down). Schema must support both views on same Place; predicate `is_scaling_plausible` reads both.
- **HARD FLAG bounds**: ratio > 2× OR ratio < 0.25× → HARD FLAG (possible data error, monopoly rent, or structural outlier). Within ±40%: tolerance / warning. Outside ±40% but within 0.25×–2×: warning. Predicate semantics in the brief.
- **Monopoly-rent / structural-outlier exception**: cities with `wallerstein_position = core` and `gravitational_type = bright` (Bryant) are EXPECTED to over-perform; predicate should apply `monopoly_premium_multiplier` on Y₀ rather than blocking.
- **β_innovation distinct from β_gdp/β_socio.** Schema stores them separately (1.27 vs 1.15–1.17).

## Tensions / deferred decisions

- **Schema needs `scaling_exponent` field — singular or plural?** The brief asks: does the schema need a `scaling_exponent` field, or a scaling regime (sub/super/linear)? **Answer from findings**: needs MULTIPLE β fields (one per indicator cluster), not a single `scaling_exponent`. The findings explicitly define a `scaling_state` block with `beta_infrastructure`, `beta_socioeconomic`, `beta_innovation`, `beta_individual` as separate fields. **And** the regime classification (sub/linear/super) is implicit in the value (β < 1, β = 1, β > 1).
- **DM/LM β values are speculative.** DM hypothesis: β_socio may flatten toward 1.0; alternative: multi-regime scaling within a single city (higher Y₀ variance across districts). LM hypothesis: β_socio → 1.0 or below as agents maximize intrinsic vs. exchange value. Both [EXTRAP]. **Open**: should DM/LM Places store separate `beta_*_dm`, `beta_*_lm` fields, or single set with `scaling_era` selecting which is canon?
- **Bettencourt 2013 G (social output per interaction) as conservation law.** If LM cities systematically violate it (G declines with N), 7/6 exponent doesn't apply. **Open**: how does the schema represent the "G conservation" violation as a coupling/transition signal, or simply as `scaling_era = lm` + free β?
- **Aggregation vs node decision** — confirmed: aggregation wins (Place = Bryant subclass). But "summing heterogeneous machines to get GDP equivalent is ill-defined for pre-modern cities" is acknowledged. **Open**: what GDP-equivalent indicator does the predicate use for pre-1500 cities? Findings example uses "infrastructure_proxy = Arsenale workforce" and "trade_output_spices" — but these are ad-hoc. Schema needs a normalized indicator vocabulary for pre-modern scaling checks.
- **Canonical Y₀ table.** When no `reference_city` given, predicate falls back to `CANONICAL_Y0[indicator]`. **Open**: does the schema ship a default canonical Y₀ table, and which indicators does it cover?
- **β temporal stability for innovation indicators.** Bettencourt 2007 directly verified temporal stability for patents/inventors 1980–2001. Other indicators only cross-sectional. **Open**: is this gap material for the simulator's cross-era predictions?
- **Pre-modern indicators differ from modern.** Ortman 2015 uses monument-construction and house-area (proxies for socioeconomic output) — not directly comparable to modern GDP/patents. **Open**: cross-walk between pre-modern and modern indicators for the predicate.
- **Bettencourt 2013 vs 2020 split.** Cross-sectional β values [CANON] and "stable" status is from 2013/2016 work; 2020 paper qualifies this for temporal estimates. Schema should not conflate.

## Direct quotes worth preserving

- "Y = Y₀ · N^β"
- "The exponent β is the load-bearing quantity. Y₀ shifts based on development level and industrial structure but does not change the scaling relationship. Universality lives entirely in β."
- "All exponents derive from a single agglomeration increment δ = 1/6, produced by four principles: (1) mixing population, (2) incremental network growth, (3) bounded human effort, (4) socioeconomic output proportional to local social interactions."
- "β_socioeconomic = 1 + δ = 7/6 ≈ 1.167 and β_infrastructure = 1 − δ = 5/6 ≈ 0.833."
- "Cross-sectional β exponents are stable. Apparent longitudinal shifts are measurement artefacts."
- "temporal exponent a_i = β̄ + (η/γ_i), where η is the intensive growth rate of the indicator. Stagnating post-industrial cities show wildly divergent apparent exponents (Pittsburgh congestion cost temporal β = −32.6 while cross-sectional β ≈ 1.17). This is a measurement artefact of differential city growth rates, not a structural change in the scaling law."
- "Post-1970 deindustrializing cities' divergent behaviour is a **Machine stress signal** (city γ_i → 0 = MM Dusk symptom), not a law change."
- "Area exponents all fall within the theoretically predicted range [2/3, 5/6]. Monument construction and house area (socioeconomic proxies) cluster at ~1.18, matching modern GDP/innovation exponents. No statistically significant parameter change across any of the four periods." (Ortman 2015)
- "The essential processes that lead to increasing returns in contemporary cities may have characterized human settlements throughout history. Increasing returns do not require modern forms of political or economic organization." (Ortman et al. quote)
- "DM city hypothesis [EXTRAP]: DM cities may show: (1) flatter β_socioeconomic toward 1.0 (less standardization → less coordination bonus, more variety per node), or (2) multi-regime scaling within a single city."
- "LM city hypothesis [EXTRAP]: Capture-resistant cities may show sub-linear output curves: β_socioeconomic → 1.0 or below. The mechanism: if individual agents maximize intrinsic value rather than exchange value, the social reactor dynamic breaks down."
- "Cities remain **Places** (Bryant subclass of Machine) with `is_place = True` and `contained_machine_ids`. Add a new `scaling_state` block of StateVariables tagged `wave_source = 'wave2_west'` to the Place schema."
- "Venice's monopoly on the Levantine spice trade gives it a structural Y₀ advantage — it captures rents that West's model would distribute across many cities. The HARD FLAG correctly identifies Venice as a **bright object** (Bryant gravitational type) operating above base scaling due to its Wallerstein `core` position and entrepôt monopoly."
