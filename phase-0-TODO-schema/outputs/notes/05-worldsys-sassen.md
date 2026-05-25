# Notes — research/05-world-systems/sassen-global-cities/findings.md

## Source

- Wave 3 brief: `05-world-systems/sassen-global-cities`
- Status: DONE (2026-05-23)
- Composed from sub-subagent notes: `sassen-global-city-book.md`, `sassen-expulsions-book.md`, `gawc-rankings.md`, `sassen-2005-concept.md`, `matiswiki-concepts.md`
- Primary works: Sassen *The Global City* (1991/2001), *Expulsions* (2014), *Cities in a World Economy* (5th ed. 2018 — gap), Sassen 2005 Brown Journal piece
- Empirical anchor: GaWC Loughborough biennial rankings (2010 + 2024), AT Kearney 2024 GCI
- Dependencies: Wave 0 (MM/DM/LM state vars); Bryant onto-cartography (Place schema); Massey for-space (`flows_in/out`, `power_geometry_position`, `local_time_rate`); Castells (Flow sub-class, Layer-3 programmer); West (β scaling exponents); Braudel (anti-market hub sequence)

## Entities the schema must represent

- **GlobalCity** — sub-type of Bryant `Place` (which IS a Machine). Inherits all Place fields (`flows_in/out`, `local_time_rate`, `power_geometry_position`, `contained_machine_ids`, `wallerstein_position`).
- **APS firm cluster** (Advanced Producer Services — finance, law, consulting, accounting, advertising) — the agglomeration that defines a GlobalCity.
- **GaWC tier classification** as an attribute (Alpha++, Alpha+, Alpha, Alpha-, Beta+, Beta, Beta-, Gamma, Sufficiency).
- **Expulsion event / expulsion process** — Sassen's framing of displaced labour, evicted populations, dispossessed extracted resources. Generates the `expulsion_index_city` and polity-level `expulsion_index`.
- **Place type Place-vs-GlobalCity distinction** — a Place can be a regular Place OR a GlobalCity OR a polity-territory. GlobalCity ≠ city geography; GlobalCity = command-function node, defined by APS network centrality, not population size (Lagos is large but Beta-; Singapore is small but Alpha+).
- **LM-city candidate** — speculative Place sub-type carrying capture_resistance + rewilding + liveness_temporal_coupling signals. Three exemplars: Copenhagen, Curitiba, Detroit.
- **DM command network** — the multipolar 8–9-city Alpha+ tier; replaces single-hub Braudel succession (Amsterdam → London → NY).
- **Path** (Bryant) — carries new field `flow_aggregation_level` (city / metro / sub_national / national / trans_national).

## Relations the schema must encode

- **GlobalCity sub-types Place** (ISA relation; inherits all Place fields).
- **`Place.contained_machine_ids`** — Machines reside in / are anchored by Places (Sassen's "Place attaches to Machine"). A `Hegemon` Machine anchors at a primary `GlobalCity`. APS firm Machines anchor at GlobalCity nodes.
- **Inter-city flows** — Path connections between GlobalCity nodes with `network_centrality_in_inter_city_flows` weighting. GaWC connectivity defines link strength.
- **GlobalCity ↔ hinterland decoupling** — Sassen's signature claim: global cities relate more strongly to other global cities than to their national hinterland. Schema must permit a Place with stronger trans-national edges than national edges.
- **Layer-3 programmer ↔ Flow.direction_controlled_by** — Castells's programmer-elite class IS Sassen's high-end professional class (same stratum, two descriptions). Each Flow's `direction_controlled_by` field references the programmer Machine (an APS firm or executive layer).
- **Expulsion as flow type** — `flows_out` from polity Place includes displaced labour, evicted populations, extracted resources. Massey's anti-migration rhetoric = national-level `blocked=True` on labour Flow while capital Flow has `flow_aggregation_level=trans_national, blocked=False` (asymmetric flow rights).
- **Braudel hub ↔ GlobalCity Alpha++ binding** — current dual-pinnacle (London + NY at Alpha++) is the contemporary anti-market hub. `gravitational_type=black_hole` maps to Alpha++.
- **`wallerstein_position` and GlobalCity tier scaling outlier** — global cities are West-scaling outliers (`is_scaling_plausible=False`); their `wallerstein_position=core` produces monopoly rent (β_socioeconomic ≈ 1.27, super-linear).
- **DM-Day decentralisation = multipolar expansion** — not flattening; command tier grew from 3–4 cities (Sassen 1991) to 8–9 (GaWC 2024). Beijing/Guangzhou/Shenzhen ascent encoded as `wallerstein_position` sectoral shift toward core.

## Attributes / state variables

### GlobalCity-specific fields (extend Place)

- `command_function_density: float [0.0, 1.0]` — normalised GaWC service value score. Alpha++ ≈ 0.90–1.0; Alpha+ ≈ 0.70–0.89; Alpha ≈ 0.50–0.69.
- `headquarters_count: int` — Fortune Global 500 + Forbes 2000 HQ in metro
- `business_services_share_of_gdp: float [0.0, 1.0]` — APS GVA / metro GDP
- `financial_services_share: float [0.0, 1.0]` — finance GVA / metro GDP (distinct from APS — finance can be present without full APS cluster)
- `network_centrality_in_inter_city_flows: float [0.0, 1.0]` — Massey `connectivity_score` component
- `labour_polarization_index: float [0.0, 1.0]` — bimodal hourglass index; Sassen's 2:3 high-to-low new job ratio ≈ 0.55–0.65 in peak global cities
- `aps_export_orientation: float [0.0, 1.0]` — share of APS output serving non-local clients. NY ~0.45 (serves ~1/4–1/5 US APS exports from 3% of population). Local-service cities ~0.10; global cities 0.40–0.70.
- `expulsion_index_city: float [0.0, 1.0]` — local housing displacement + informal labour share + eviction rate
- `gawc_tier: enum {Alpha++, Alpha+, Alpha, Alpha-, Beta+, Beta, Beta-, Gamma, Sufficiency}`

### Polity-level (Place) field

- `expulsion_index: float [0.0, 1.0]` — composition formula:
  - 0.30 × structural_unemployment_norm (ILO)
  - 0.25 × displacement_rate_norm (UNHCR)
  - 0.25 × extraction_to_investment_ratio (World Bank)
  - 0.20 × ecological_loss_norm (IPCC + Global Footprint Network)
- Empirical 2026 values traced for 10 polities: Nigeria 0.66 (peak), Russia 0.53, Mexico/Bangladesh ~0.51, India/EU/US ~0.43, Indonesia 0.38.

### Path-level field

- `flow_aggregation_level: enum {city, metro, sub_national, national, trans_national}` — lives on Path, specifies aggregation scale for accounting.

### LM-candidate Place fields (extending Wave 0 LM vars)

- `capture_resistance_index: float [0,1]` (Wave 0 LM)
- `rewilding_fraction: float [0,1]`
- `liveness_temporal_coupling: float [0,1]`
- `self_organized_criticality_proximity: float [0,1]`
- `new_nature_density: float [0,1]`

## Vocabularies / enums

- `flow_aggregation_level`: `city | metro | sub_national | national | trans_national`
- `gawc_tier`: `Alpha++ | Alpha+ | Alpha | Alpha- | Beta+ | Beta | Beta- | Gamma | Sufficiency`
- `gravitational_type` (from Braudel): `black_hole | bright | dim | rogue` — Alpha++ ≈ `black_hole`, digital/post-hegemonic anti-market ≈ `rogue`
- Place sub-types (proposed): `Place_general | GlobalCity | Polity_territory | LMCity_candidate`
- Expulsion flow type: extend `flow_type` enum with `displaced_labour`, `evicted_population`, `extracted_resource`
- `wave_source` tag for derived state variables: `"wave3_sassen"`
- `canon_flag`: `[CANON]` for composition logic, `[EXTRAP]` for specific weights/values

## Constraints

- **Place attaches to Machine, not Machine to Place generically** — GlobalCity is a Place that hosts (`contained_machine_ids`) the APS Machines, financial Machines, headquarters Machines. The City IS a Machine (Bryant flat ontology) but the *primary* command function lives in the contained APS Machines.
- **GlobalCity function ≠ city geography**: Lagos (largest African city) = Beta-; Singapore (tiny territory) = Alpha+. `command_function_density` must NOT correlate with population/area. Schema must permit small territory + high command function.
- **`wallerstein_position` is geopolitically contingent** — Moscow's Alpha→Sufficiency collapse 2022 (war + APS firm withdrawal) demonstrates GlobalCity status depends on APS network participation, not territory.
- **`flow_aggregation_level` dominance shift is context-conditional**: depends on `wallerstein_position`, `mm_byproduct_load`, `pluralism_index`, `capture_resistance_index`, `zombie_persistence_index`. Schema needs the conditional rule table (Sassen findings).
- **DM-Day decentralisation = multipolar expansion, NOT flattening**: NY + London remain Alpha++ since at least 2000. Schema must allow simultaneous (i) persistent dual pinnacle AND (ii) growth in Alpha+ peer count.
- **GlobalCity and LM-candidate are NOT mutually exclusive**: Copenhagen is Alpha- AND shows LM Dawn signals. A Place can carry both `gawc_tier` and `capture_resistance_index > 0.25`.
- **Expulsion is structural, not anomalous**: high `expulsion_index` is a DM Dusk symptom. Detroit's high historical expulsion CO-PRODUCES LM Dawn signals ("True liveness requires entanglement with death" — Wave 0).
- **Composition formula values are `[EXTRAP]`**, composition logic is `[CANON]` — schema must tag both levels.

## Tensions / deferred decisions

- **City vs. state precedence (Sassen vs. Turchin)**: both right at different scales; resolved by `flow_aggregation_level` field on Path. But conditional-rule table is non-trivial — risk of brittle dispatch. Defer: should `flow_aggregation_level` be a single enum or a probability distribution over the 5 levels?
- **DM-Day decentralisation thesis test = MULTIPOLAR EXPANSION, not flattening**: Sassen's original 1991 thesis (NY/London/Tokyo as command triad) is a MM-Dusk description. DM Day produces a peer-network command layer (Braudel "no single hub" pattern). Schema must distinguish era-of-applicability of Sassen's claim.
- **Sassen's claim that nation-state "selectively unbundles" toward city-level** vs. Castells's space-of-flows (cross-references): risk of over-attributing to Sassen what Castells already covers. Reconciliation: Sassen = Place-side (the receiver), Castells = Flow-side (the carrier).
- **`expulsion_index` composition weights are `[EXTRAP]`** (0.30/0.25/0.25/0.20) — no empirical calibration in this research. Schema should store both the formula AND the confidence level.
- **GlobalCity and Bryant Place ontology conflict**: Bryant insists Place has severable internal relations. GlobalCity by definition has non-severable relations to other GlobalCities. Schema must permit a Place sub-type that violates Bryant's `is_place=True` purity. Possibly: GlobalCity is NOT a pure Bryant Place but a HYBRID Place+Path node.
- **LM-city candidates are all `[EXTRAP]`** — Copenhagen/Curitiba/Detroit are speculative; values for `capture_resistance_index`, `rewilding_fraction`, etc., not empirically calibrated.
- **Gap: Sassen *Cities in a World Economy* 5th ed. not read** — post-2008 inter-city flow intensification data would strengthen the decentralisation verdict.

## Direct quotes worth preserving

> "Global cities relate more strongly to other global cities than to their national hinterlands." — Sassen, paraphrased in *The Global City*. Schema implication: GlobalCity Path edges cross-border > intra-border.

> NY "serves ~1/4–1/5 US APS exports from 3% of population." — quantitative anchor for `aps_export_orientation`.

> Sassen's 2:3 high-income to low-income new job ratio ≈ 0.55–0.65 — the empirical bound for `labour_polarization_index` in peak global cities.

> "True liveness requires entanglement with death." — Wave 0 (cross-referenced from Sassen findings); Detroit's LM signals emerge FROM its historical expulsion. Schema implication: high historical `expulsion_index` is permissive (not blocking) for LM Dawn.

> Multipolar expansion verdict: "from Sassen's implied 3–4 cities to 8–9 cities at Alpha+" — DM-Day signature of `push_fragmentation_count` rising.

> Lagos = "oil-extraction economy ... concentrates extraction, not command functions" — confirms `command_function_density` is independent of population.

> Beijing's rise to Alpha+ and Guangzhou/Shenzhen's leap of 3+ tiers reflects "state-directed APS cluster construction — not organic global city emergence". Schema implication: GlobalCity status can be state-commanded (`wallerstein_position` shifting via state policy).
