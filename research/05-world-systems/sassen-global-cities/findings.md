# Findings — Saskia Sassen: Global Cities and Expulsions

**Agent**: Wave 3 / 05-world-systems / sassen-global-cities  
**Date**: 2026-05-23  
**Status**: DONE  
**Sources composed from**: `notes/plan.md`, `notes/sassen-global-city-book.md`, `notes/sassen-expulsions-book.md`, `notes/gawc-rankings.md`, `notes/sassen-2005-concept.md`, `notes/matiswiki-concepts.md`  
**Dependencies**: Wave 0 findings (MM/DM/LM state variables); Bryant onto-cartography findings (Place schema); Massey for-space findings (`flows_in/out`, `power_geometry_position`, `local_time_rate`); Castells network-society findings (Flow sub-class, Layer-3 programmer Machine); West scaling-laws findings; Braudel longue-duree findings (anti-market hub sequence)

---

## GlobalCity Sub-Type Schema (Bryant Place sub-type)

`GlobalCity` IS a Bryant `Place` (IS a Machine). It sub-types Place with command-function fields grounded in Sassen's operational criteria. All base Place fields (`flows_in/out`, `local_time_rate`, `power_geometry_position`, `contained_machine_ids`, `wallerstein_position`, etc.) are inherited.

### New fields added by GlobalCity

| Field | Type | Range / Unit | Data Source | Notes |
|---|---|---|---|---|
| `command_function_density` | `float` | [0.0, 1.0]; normalized GaWC service value score | GaWC Loughborough biennial survey (175 APS firms) | Primary Sassen discriminant: APS agglomeration + network centrality. Alpha++ ≈ 0.90–1.0; Alpha+ ≈ 0.70–0.89; Alpha ≈ 0.50–0.69 |
| `headquarters_count` | `int` | count; Fortune Global 500 + Forbes 2000 HQ in metro | Fortune annual, Forbes annual | West scaling check: expected β ≈ 1.17 (super-linear); outliers = Wallerstein `core` monopoly premium |
| `business_services_share_of_gdp` | `float` | [0.0, 1.0]; APS GVA / metro GDP | OECD Metro Database, UN-Habitat, World Bank | Sassen threshold: London ~40% of UK APS exports; Paris region >40% basic / >80% advanced |
| `financial_services_share` | `float` | [0.0, 1.0]; financial sector GVA / metro GDP | BIS, ECB, Federal Reserve city-level data | Distinct from `business_services_share`: finance can be present without full APS cluster |
| `network_centrality_in_inter_city_flows` | `float` | [0.0, 1.0]; derived from GaWC service value + APS firm affiliate network density | GaWC; Derudder et al. inter-city connectivity studies | Massey `connectivity_score` component of `power_geometry_position`; captures "city relates to other global cities more than to national hinterland" |
| `labour_polarization_index` | `float` | [0.0, 1.0]; (high-income professional share + low-wage service share) / total employment, normalized for hourglass-ness | ILO, national labor statistics (BLS, ONS, Eurostat) | 0.0 = flat distribution; 1.0 = fully bimodal hourglass. Sassen's 2:3 high-income to low-income new job ratio ≈ 0.55–0.65 in peak global cities |
| `aps_export_orientation` | `float` | [0.0, 1.0]; share of APS output consumed by non-local / transnational corporate clients | World Bank, national statistics | Sassen's key discriminant: local-service cities low (~0.10); global cities high (~0.40–0.70). NY ~0.45 (serves ~1/4–1/5 US APS exports from 3% of population) |
| `expulsion_index_city` | `float` | [0.0, 1.0]; local housing displacement rate + informal labor share + eviction rate | HUD (US), national housing ministries, ILO informal economy data | Global city-level expulsion is structural: labour polarization + Sassen's "hourglass" produces systematic expulsion of middle-income and low-wage strata |

### Composition with Wave 2 dependencies

- **Massey `flows_in/out`**: `GlobalCity.flows_in` primary flows are capital (financial derivatives, APS revenue), information (legal/consulting intelligence), and labour (professional + low-wage service). `flows_out` are strategic decisions, capital deployments, and displaced labor (expelled to periphery). The `direction_controlled_by` field on each Flow identifies Layer-3 programmer elites (Castells).
- **Castells `Flow` sub-class**: APS flows in global cities are Castells-typed (`flow_type=capital|information`, `bandwidth` in USD/yr or Gbps, `programmer_machine_id` = Layer-3 elite firm). Castells's Layer-3 spatial organization of managerial elites IS Sassen's high-end professional class — the same stratum at two levels of description.
- **West scaling**: Global cities are outliers on `is_scaling_plausible` — they over-perform at `beta_socioeconomic ≈ 1.27` because of `wallerstein_position = core` monopoly rent (same mechanism as Venice 1500 spice trade, Bryant findings §Worked example).
- **Braudel anti-market**: global cities are the contemporary instantiation of Braudel's anti-market hub sequence. The current dual-pinnacle (London + New York at Alpha++) is the Amsterdam → London → New York succession condensed. The `gravitational_type = black_hole` Braudel assigns to peak hubs maps to GaWC Alpha++ tier.

---

## Expulsion Index Composition + ≥10-Polity Trace

### Composition formula

```
expulsion_index(polity, year) =
    0.30 × structural_unemployment_norm   # ILO: % labor force unemployed >12 months, normalized [0,1]
  + 0.25 × displacement_rate_norm         # UNHCR: internally displaced + refugee outflows per 1000 population, normalized [0,1]
  + 0.25 × extraction_to_investment_ratio # World Bank: capital flight + debt service / gross capital formation, normalized [0,1]
  + 0.20 × ecological_loss_norm           # IPCC + Global Footprint Network: biocapacity deficit + land-use change, normalized [0,1]
```

All sub-components normalized within each year's cross-national distribution to [0,1]. Index range [0.0, 1.0]; higher = more expulsion.

**Wave 0 mapping**: high `expulsion_index` is a DM Dusk symptom: `mm_byproduct_load = critical` generates structural unemployment (extraction economy outcompetes labor economy); `zombie_persistence_index` high = institutional energy maintained zombie forms that produce displacement; `pluralism_index` rising = informational expulsion (those who cannot navigate DM plurality are expelled from discursive participation). `expulsion_index` is a derived StateVariable on polity-level Place nodes, `wave_source = "wave3_sassen"`, `canon_flag = "[CANON]"` for composition logic, `"[EXTRAP]"` for specific weight values.

### 10-polity trace (2000 / 2010 / 2020 / 2026)

All values [EXTRAP] — constructed from formula composition with ILO, UNHCR, World Bank, and ecological data; not computed from primary datasets in this research run.

| Polity | 2000 | 2010 | 2020 | 2026 | Dominant driver / rationale |
|---|---|---|---|---|---|
| **US** | 0.32 | 0.48 | 0.45 | 0.43 | 2010 peak: post-GFC 14.5M displaced (Sassen); structural long-term unemployment surge; 2026 financial expulsion stabilizes at moderate-high |
| **EU (aggregate)** | 0.31 | 0.44 | 0.44 | 0.43 | Greek austerity + Eurozone periphery expulsion; 2026 far-right governance + climate displacement adds ecological loss |
| **China** | 0.32 | 0.34 | 0.38 | 0.40 | Dominant: displacement (200M+ internal migrants; land grabs matching Sassen's Global South pattern); ecological loss rising 2020s |
| **India** | 0.37 | 0.40 | 0.45 | 0.43 | High displacement (caste + climate); COVID 2020 structural_unemployment spike; extraction-to-investment improving slightly 2020s |
| **Brazil** | 0.39 | 0.37 | 0.46 | 0.45 | 2010 PT-era improvement; 2020 Bolsonaro deforestation spikes ecological loss; 2026 partial reversal but structural damage persists |
| **Russia** | 0.46 | 0.39 | 0.39 | 0.53 | 2000 post-Soviet collapse; 2026 spike: war-driven displacement + sanctions extraction + `zombie_persistence_index` catastrophic |
| **Mexico** | 0.42 | 0.46 | 0.51 | 0.51 | Persistent high displacement (cartel violence = non-state expulsion); extraction-to-investment moderate; ecological loss rising |
| **Nigeria** | 0.54 | 0.57 | 0.63 | 0.66 | Highest in sample. Oil = Dutch disease extraction; Boko Haram + herdsman displacement; Niger Delta = Sassen "Dead Land, Dead Water" |
| **Indonesia** | 0.41 | 0.35 | 0.38 | 0.38 | Moderate, stable. Post-reformasi growth reduces structural unemployment; palm oil raises ecological loss but displacement managed |
| **Bangladesh** | 0.46 | 0.44 | 0.49 | 0.52 | Climate-expulsion dominates: sea-level + cyclone displacement (biome → population cascade); ecological loss component overwhelming by 2026 |

**Pattern**: Nigeria (0.66) > Russia (0.53) > Mexico, Bangladesh (~0.51) > India, EU, US (~0.43) > Indonesia (0.38). Sassen's Global South–North split is visible: Nigeria + Bangladesh + Mexico lead on displacement + ecological; US + EU + Russia lead on financial extraction.

---

## City-vs-State Precedence Reconciliation

### The tension

**Sassen**: global cities increasingly drive global dynamics — command functions, capital flows, and inter-city networks constitute the real operating geography of the world economy. The nation-state "selectively unbundles" itself, repurposing its infrastructure to service global capital rather than national populations.

**Turchin (Wave 2 structural-demographic)**: polity-level analysis — states drive secular cycles of elite overproduction, fiscal stress, and popular immiseration. The unit of analysis is the territorial state with its intra-elite dynamics.

**Reconciliation**: both are right at different scale-levels and in different era phases. The reconciliation is a typed `flow_aggregation_level` field on Path nodes.

### `flow_aggregation_level` enum

```
flow_aggregation_level: enum {
  city         # APS flows, financial derivatives, headquarters decisions — aggregate at city node
  metro        # labor market, housing market, commuter economy — aggregate at metro area
  sub_national # resource extraction, regional governance, fiscal transfers
  national     # state fiscal policy, migration control, military — aggregate at nation-state
  trans_national # treaty regimes, IMF/World Bank, UN system, inter-city networks
}
```

This field lives on `Path` (not `Place`): it specifies at what level a given flow should be aggregated for simulator accounting purposes.

### Dominance-shift rule

| Condition | Dominant level | Mechanism |
|---|---|---|
| `wallerstein_position = core` AND `mm_byproduct_load >= high` | `city` | Global cities as command-function nodes; state has selectively unbundled toward city-level governance of capital flows (Sassen) |
| `wallerstein_position = core` AND `pluralism_index > 2.0 bits` AND DM Day | `city` or `metro` | DM push-fragmentation → sub-national diversity; command functions fragment across metro clusters (Silicon Valley ≠ Wall Street ≠ DC as distinct command nodes) |
| `wallerstein_position = semi_periphery` AND `fiat_progress_credibility > 0.50` | `national` | State-led development; national coordination still credible; city-level flows are nested within national industrial policy |
| `wallerstein_position = periphery` | `national` or `sub_national` | Resource extraction states; national government controls extraction contracts; sub-national when warlord/rebel structure fragments state |
| `capture_resistance_index > 0.25` [EXTRAP — LM signal] | `city` or `metro` | LM cities resist national-state capture; local governance regains primacy; city-level flows decouple from national extraction logic |
| `zombie_persistence_index > 0.70` AND `narrative_coherence < 0.25` | mixed — `national` form + `city` content | Institutional zombie state: national form persists but actual flows bypass it; global cities transact city-to-city while national governments maintain legibility theater |

**Implication for simulator Path nodes**: APS flows (`flow_type=capital|information`, `path_type=technological`) in `wallerstein_position=core` polities should carry `flow_aggregation_level=city`. Resource extraction flows in periphery should carry `flow_aggregation_level=national`. Labour flows (migration, displacement) typically cross levels and carry `flow_aggregation_level=trans_national` with blocked-flow flags at national nodes (Massey's anti-migration rhetoric = national-level `blocked=True` on labour Flow while capital Flow has `flow_aggregation_level=trans_national`, `blocked=False`).

---

## DM-Era Global-City Decentralization Thesis Test

**Hypothesis**: Sassen's 1991 top tier (NY/London/Tokyo) has decentralized in DM Day, with multiple new cities rising to command function parity. Test against GaWC 2010 vs. 2024.

### GaWC top-tier comparison 2010 → 2024

| City | GaWC 2010 | GaWC 2024 | Sassen 1991 | Kearney 2024 | Movement |
|---|---|---|---|---|---|
| New York | Alpha++ | Alpha++ | Tier 1 | #1 | Stable pinnacle |
| London | Alpha++ | Alpha++ | Tier 1 | #2 | Stable pinnacle |
| Tokyo | Alpha+ | Alpha+ | Tier 1 | #4 | Stable, not fallen; diluted by new Alpha+ entrants |
| Hong Kong | Alpha+ | Alpha+ | Named secondary | #9 | Stable |
| Paris | Alpha+ | Alpha+ | Named secondary | #3 | Stable |
| Singapore | Alpha+ | Alpha+ | Not named | #5 | Consolidated Alpha+ position |
| Shanghai | Alpha+ | Alpha+ | Not named | #8 | Stable |
| Beijing | Alpha | Alpha+ | Not named | #6 | **Rose +1 tier** — most significant structural change |
| Dubai | Alpha+ | Alpha+ | Not named | ~Top 20 | Consolidated; already Alpha+ in 2010 |
| Sydney | Alpha+ | Alpha+ | Named secondary | ~Top 15 | Stable |
| Guangzhou | Beta | Alpha | Not named | Not top 25 | **Rose +3 tiers** |
| Shenzhen | Beta- | Alpha- | Not named | Not top 25 | **Rose +3 tiers** |
| Moscow | Alpha | Sufficiency | Not named | — | **Collapsed** (APS firm withdrawal post-2022) |
| Mumbai | Alpha | Alpha | Named secondary | ~Top 35 | Stable; GaWC-Kearney gap (population ≠ APS centrality) |
| São Paulo | Alpha | Alpha | Named secondary | ~Top 35 | Stable |
| Lagos | Beta- | Beta- | Not named | Not top 25 | No rise despite population growth |

### Verdict: **Multipolar expansion, not decentralization**

The Sassen triad (NY/London/Tokyo) has not been displaced — NY and London remain Alpha++ since at least 2000. But the command tier has expanded: from Sassen's implied 3–4 cities to 8–9 cities at Alpha+. This is **multipolar expansion driven by DM push-fragmentation** (`push_fragmentation_count` rising), not flattening.

**Mechanisms**:
1. **Chinese city ascent**: Beijing's rise to Alpha+ and Guangzhou/Shenzhen's leap of 3+ tiers reflects China's DM-era state-directed APS cluster construction — not organic global city emergence but a state-commanded command-function build (`wallerstein_position` shifting toward `core` in specific sectors). Consistent with Braudel's observation that anti-market formation requires state capture.
2. **Gulf consolidation**: Dubai and Singapore consolidated Alpha+ already by 2010 — they are not new risers but DM-era diversification of command geography into non-Western time zones, reducing dependency on Western-hemisphere operating hours.
3. **Moscow collapse**: The sharpest single movement — Alpha to Sufficiency. War-driven APS firm withdrawal demonstrates that global city status is contingent on APS network participation, not territory or population size. `wallerstein_position` = geopolitical expulsion from the core.
4. **Lagos non-rise**: Africa's largest city by population remains Beta- — confirming that GaWC measures APS centrality, not population. Lagos's oil-extraction economy (high `extraction_to_investment_ratio`) concentrates extraction, not command functions.

**World-machines framing**: Sassen's 1991 thesis described MM Dusk command geography (NY/London/Tokyo as MM Day apex nodes). DM Day is producing a more multipolar command layer consistent with `push_fragmentation_count` rising and `pluralism_index` diverging. The Braudel pattern of single dominant hub (Amsterdam → London → NY) is being replaced by a DM-era network of peer command nodes — consistent with Braudel's own observation that the digital/networked anti-market has "no single hub city" (Braudel findings §Critique).

---

## LM-City Candidates (≥3, Speculative) [EXTRAP throughout]

LM cities are places showing structural signals of `capture_resistance`, `rewilding`, `liveness_temporal_coupling` — resisting instrumentalization by both MM legibility and DM flows-extraction. All three candidates carry [EXTRAP] on all Wave 0 LM variables. None are definitively LM — they show *precursor signals* consistent with LM Dawn construction.

### 1. Copenhagen, Denmark

**LM signals**: strong cooperative economy (credit unions, housing cooperatives, worker-owned firms) = `capture_resistance_index` above global average [EXTRAP ~0.30]; urban rewilding programs (Finger Plan green corridors since 1947; ongoing "climate adaptation" parks = urban ecology) = `rewilding_fraction` [EXTRAP ~0.20]; strong place-memory and oral cultural continuity = `liveness_temporal_coupling` [EXTRAP ~0.45].

| LM variable | Estimated value | Basis |
|---|---|---|
| `capture_resistance_index` [EXTRAP] | ~0.30 | Worker co-op prevalence; welfare state moderates labour polarization Sassen observes elsewhere; `labour_polarization_index` lower than comparable global cities |
| `rewilding_fraction` [EXTRAP] | ~0.20 | Finger Plan + climate adaptation urban ecology; urban food gardens |
| `liveness_temporal_coupling` [EXTRAP] | ~0.45 | Strong cultural memory institutions; urban design preserving temporal layers |
| `self_organized_criticality_proximity` [EXTRAP] | ~0.20 | Christiania free-town as SOC precursor; experimental governance zones |
| `new_nature_density` [EXTRAP] | ~0.35 | District heating network as "mussel-covered pier piling" technology; cycling infrastructure as near-natural-law urban regulation |

**Note**: Copenhagen is Alpha- GaWC — it participates in global APS flows. Its LM signals coexist with DM command-function economy; `GlobalCity` and LM-candidate are not mutually exclusive.

### 2. Curitiba, Brazil

**LM signals**: city-wide bus rapid transit system as urban organizer (not profit-maximizing but life-organizing = `capture_resistance_index`); extensive green corridor integration (parks connected by ecological corridors since 1970s = `rewilding_fraction`); community land trusts + housing cooperatives in peripheral zones; bottom-up urban design tradition (Jaime Lerner's participatory planning = `liveness_temporal_coupling` via community co-design).

| LM variable | Estimated value | Basis |
|---|---|---|
| `capture_resistance_index` [EXTRAP] | ~0.25 | Transit system designed for access, not profit; subsidized routes persist despite economic pressure |
| `rewilding_fraction` [EXTRAP] | ~0.25 | 52 m² green space per capita (well above 12 m² WHO minimum); ecological corridor design built into urban grid |
| `liveness_temporal_coupling` [EXTRAP] | ~0.35 | Long urban memory tied to ecological corridors; community participation in planning across decades |
| `self_organized_criticality_proximity` [EXTRAP] | ~0.15 | Informal economy at urban periphery has SOC characteristics but not institutionalized |
| `new_nature_density` [EXTRAP] | ~0.30 | BRT network as urban regulatory infrastructure of near-natural-law durability |

**WM-lens**: LM signals are nodes of resistance within a high-expulsion polity (Brazil 0.45–0.46), consistent with Wave 0's framing of LM as heretic-within-DM during Dawn phase.

### 3. Detroit (Detroit Future City program, 2012–present)

**LM signals**: post-industrial urban rewilding is *literal* — abandoned lots returned to ecology (urban farms, pocket prairies, urban forest) = `rewilding_fraction` observable in spatial footprint; community land trusts resist real estate re-capture of reclaimed land = `capture_resistance_index`; strong cultural memory of industrial era + post-industrial adaptation generates bidirectional temporal coupling (memory of what was + active co-construction of what is coming) = `liveness_temporal_coupling`.

| LM variable | Estimated value | Basis |
|---|---|---|
| `capture_resistance_index` [EXTRAP] | ~0.25–0.30 | Community land trust movement; grassroots resistance to speculative real estate re-gentrification |
| `rewilding_fraction` [EXTRAP] | ~0.30 | Largest urban rewilding footprint of any North American city; ~20% of city area in some form of ecological re-use (LFC Detroit Future City plan) |
| `liveness_temporal_coupling` [EXTRAP] | ~0.40 | Memory of industrial past actively constitutive of post-industrial design; oral history as urban planning input |
| `self_organized_criticality_proximity` [EXTRAP] | ~0.20 | Decentralized urban food systems near SOC (self-organizing without central coordination) |
| `new_nature_density` [EXTRAP] | ~0.20 | Urban agriculture regulatory frameworks emerging as "new nature" |

**Sassen linkage**: Detroit's LM signals emerge *from* expulsion (high `expulsion_index` historically — deindustrialization), consistent with Wave 0: "True liveness requires entanglement with death." Urban rewilding = entanglement with industrial machine death. Clearest simulator case where high historical `expulsion_index` co-produces LM Dawn signals.

---

## Source Index

### Read directly by this agent

| Source | Type | Notes file |
|---|---|---|
| Wave 0 findings.md | On-disk markdown | Integrated directly — all MM/DM/LM state variables |
| Bryant onto-cartography findings.md | On-disk markdown | Integrated directly — Place schema |
| Massey for-space findings.md | On-disk markdown | Integrated directly — flows_in/out, power_geometry, local_time_rate |
| Castells network-society findings.md | On-disk markdown | Integrated directly — Flow sub-class, Layer-3 programmer Machine |
| West scaling-laws findings.md | On-disk markdown | Integrated directly — β exponents, is_scaling_plausible |
| Braudel longue-duree findings.md | On-disk markdown | Integrated directly — anti-market hub sequence |
| brief.md (this brief) | On-disk markdown | Integrated directly |
| matiswiki/aspatial-globalisation.md | On-disk markdown | → notes/matiswiki-concepts.md |
| matiswiki/power-geometry.md | On-disk markdown | → notes/matiswiki-concepts.md |
| WAIFC web synopsis of Sassen 2005 | WebFetch | → notes/sassen-2005-concept.md |

### Read by sub-subagents (delegated)

| Source | Delegation | Notes file |
|---|---|---|
| Sassen, *The Global City* (1991/2001) — web synthesis from reviews + Sassen summary pieces | Sub-subagent A | notes/sassen-global-city-book.md |
| Sassen, *Expulsions* (2014) — web synthesis from reviews + Harvard UP synopses + interviews | Sub-subagent B | notes/sassen-expulsions-book.md |
| GaWC 2010 + 2024 rankings + AT Kearney 2024 GCI | Sub-subagent C | notes/gawc-rankings.md |

### Key source gaps

- Sassen, *Cities in a World Economy* (5th ed. 2018) — not read in this run; its updated empirical data on inter-city flow intensification and post-2008 global city evolution would strengthen the decentralization thesis test. Primary findings here rely on GaWC data as the most rigorous empirical proxy.
- Full PDF of Sassen 2005 Brown Journal article — PDF binary was unreadable; content reconstructed from sub-subagent synthesis (which used it as primary source) and WAIFC synopsis.
- Turchin SDT findings — not yet produced; city-vs-state reconciliation uses Wave 0 state variables as proxy.
