# Notes — research/04-physical-substrate/hidalgo-economic-complexity/findings.md

## Source

- File: `research/04-physical-substrate/hidalgo-economic-complexity/findings.md`
- Status: DONE (2026-05-23)
- Sources composed from: matiswiki Hidalgo, OEC/Atlas web data, Nature Physics 2018, Atlas of Economic Complexity (MIT 2014, PNAS 2009), *Science* 2007 product space paper, *Why Information Grows* (2015)
- Wave: 3 (depends on Wave 0 era frame, Wave 1 Bryant ontology, Wave 1 Smil throughput, Wave 2 West scaling, Wave 1 Braudel)

## Entities the schema must represent

- **Place / Polity** — the unit ECI applies to; carries `state_variables` block tagged `wave_source = "wave3_hidalgo"`. Polity, not individual Machine, is the ECI-bearing entity.
- **ProductCode** — string identifier (SITC-4 or HS-6); appears inside `product_basket: list[ProductCode]`. Not a first-class entity, but a vocabulary.
- **Capability** — latent productive knowledge (know-how). Inferred from product basket; appears as labeled cluster (`capability_bundle: list[str]`). Per Hidalgo 2015, capabilities are distinct from `know-what`; tied to personbyte/firmbyte ceilings → require networks → concentrated in cities.
- **Product Space** — network of 775 SITC-4 products with proximity edges φ(p,p'); is a global structure, not per-card. Likely a separate `data/product_space.duckdb` table the predicate calls into, not a per-Machine schema field.
- **Adjacency edge in Product Space** — proximity φ between two products; pairwise, weighted, symmetric. Implies an "adjacency" notion at the throughput/commodity level (see Constraints).

## Relations the schema must encode

- **Place → contained Machines** (`contained_machine_ids`): Bryant relation, already in schema. Hidalgo composition rule: `capability_bundle` on Place aggregates commodities produced at RCA ≥ 1 by contained machines. When `add_machine(m)` outputs a new commodity, recompute Place `product_basket`, `capability_bundle`, `eci`.
- **Place ↔ Place lineage / path-dependency**: capability transitions follow Product Space proximity (Korea: wigs/textiles → steel/ships → electronics). Schema should support `predecessor_basket` or lineage on Place to capture period-to-period transitions (cross-era lineage hook).
- **Machine output Throughput → ProductCode mapping**: every machine's `outputs[i].commodity` must map (or fail to map) to a `ProductCode` for ECI roll-up. Required cross-reference between Smil `commodity` enum and Hidalgo product codes.
- **Product Space adjacency (φ) → Throughput-level adjacency** [open question]: see Tensions.

## Attributes / state variables

New Place-level StateVariables (Hidalgo plug-in to Bryant Place; same `state_variables: list[StateVariable]` slot):

| Name | Type | Unit / Range | Canon flag rule |
|---|---|---|---|
| `eci` | `float` | dimensionless, σ-normalized, ~−2.5 to +2.5 | [CANON] 1962+; [EXTRAP] pre-1962 |
| `product_basket` | `list[str]` (SITC-4/HS-6 codes) | variable length = diversity kc,0 | [CANON] 1962+; [EXTRAP] pre-1962 |
| `capability_bundle` | `list[str]` (Leamer cluster labels) | variable | [EXTRAP] (always derived) |
| `product_diversity` | `int` | 0–775 | [CANON] 1962+ |
| `density_frontier` | `float` | [0, 1] | [EXTRAP] |

Composition / predicate-only attributes (probably not stored on every card, but the predicate consumes them):
- `PROXIMITY_TABLE[product][p]` — global table, φ(p,p').
- `PCI_TABLE[product]` — product complexity index per product code (predicate uses `PCI > 1.0` as core-product threshold).
- `RCA(c, p)` — derived for each (polity, product) pair.

Cross-wave composition fields:
- `eci_premium_multiplier` on Y₀ (West scaling composition rule): `ln(Y₀) ≈ α + γ·ECI`, γ ~0.3–0.5. Implies a `y0_eci_premium` derived field or a function the West predicate calls.

## Vocabularies / enums

- **ProductCode vocabulary**: SITC-4 (~775 categories, 1962+) or HS-6 (1995+). Schema should keep this as `str` with a documented external vocabulary table, not an `enum` (too large).
- **Capability cluster labels (Leamer classification, used by `capability_bundle`)** — explicit enum candidate:
  - `petroleum | materials | raw | forest | agriculture | tropical | animal | cereals | labor_intensive | capital_intensive | machinery | chemicals`
  - Plus custom labels for the simulator (open-ended; mark as `str` not strict enum).
- **Era / world-machine phase** appears via `MM core / DM industrializer / resource exporter / deindustrializing` qualitative patterns (informal, not an enum).
- **Pre-1962 ECI proxy types** (informal enum): `maddison_gdp_pc | braudel_anti_market_hub | smil_per_capita_energy | tech_diffusion_marker | trade_route_diversity`.

## Constraints

- **Pre-1962 ECI is always [EXTRAP].** OEC/Atlas dataset only starts 1962 (SITC) / 1995 (HS). For the simulator's 1200–1962 window, ECI must be flagged `[EXTRAP]` and computed from named proxies (Braudel hub presence primary 1200–1650; Maddison + diffusion markers 1650–1962).
- **`eci` must be normalized μ=0, σ=1 over the canonical dataset.** Storage convention: σ-normalized scalar, not raw eigenvector value.
- **`product_basket` membership defined by RCA ≥ 1.** Lower-RCA products are not in basket; schema must not include partial-membership semantics.
- **Density ω is continuous, not binary.** Predicate uses θ = 0.20 working threshold (Hausmann/Hidalgo policy default) — but the threshold is configurable, not a hard schema invariant.
- **Wealth ≠ complexity.** Resource exporters (Nigeria, Saudi Arabia, Russia) demonstrate that high GDP per capita with low ECI is a valid state; schema must allow this combination without flagging inconsistency.
- **Composition with Smil**: Hidalgo fields are Place-level *aggregates* over machine-level Smil Throughputs. They do NOT replace Smil Throughput fields. Both must coexist on the same Place node.
- **Composition with West**: `Y₀` in West's `Y = Y₀ · N^β` is a function of ECI: `Y₀(ECI)` monotonically increasing. The West predicate's HARD FLAG for over-performance should be cross-checked against `eci` top-quartile membership before flagging as data error.

## Tensions / deferred decisions

- **Adjacency at throughput level vs. polity level.** The brief asks: does the schema need adjacency at the throughput level? Hidalgo's adjacency (proximity φ) is defined between *products* (commodities), not between machines or polities. The schema should expose adjacency as a query over the global product-space table indexed by `Throughput.commodity` — i.e. **adjacency lives on the commodity vocabulary, not on Machine/Path/Place directly**. The Machine card need not store `adjacent_commodities` explicitly; the predicate can look it up. **Defer**: whether to materialize an `adjacency_neighbors: list[str]` field on each Throughput for query ergonomics vs. recomputing on demand.
- **Commodity vocabulary cross-walk.** Smil's commodity enum (~30 entries: coal, oil, steel, cement, spice, capital_florin, etc.) is much coarser than SITC-4 (775 products). Schema must define a many-to-many or one-to-many mapping `Smil.commodity ↔ ProductCode`. **Deferred**: do we extend Smil's commodity enum, or maintain a separate `commodity_mapping` table?
- **Capability bundle granularity.** Leamer's 12-cluster labeling is one option; custom simulator labels another. Schema currently allows `list[str]` (open) — but interoperability across cards depends on stabilizing the vocabulary. **Open question**: pin a closed enum or keep open?
- **LM "product space" beyond goods.** Goods-ECI understates DM and especially LM complexity (software, open-source, ecological-restoration services, repair economy are not in SITC). Schema-level question: should `product_basket` permit non-SITC entries flagged `[EXTRAP]`? Hidalgo brief proposes 6+ LM candidates (open-source software ecosystems, decentralized protocols, fermentation outputs, ecological restoration, repair/remanufacture, personalized medicine).
- **Pre-1962 proxies are heterogeneous.** Five different proxy types (Braudel hub, Maddison GDP, Smil energy, diffusion markers, trade diversity) with different confidence levels and coverage. Schema choice: a single `eci` field with provenance metadata, vs. multiple separately-named proxy fields. Brief recommends single `eci` with `[EXTRAP]` + provenance note.
- **Pre-1300 coverage gap.** Most proxies have no coverage pre-1300. For early-MM cards (~1200–1300), `eci` may be unset / null. Schema must permit null `eci`.
- **`density_frontier` definition is non-standard.** "Average density ω(c,p) over top-20 unoccupied candidate products" is a simulator-internal construction, not a published Hidalgo metric. Marked [EXTRAP]. Implementation detail to be re-checked in schema synthesis.

## Direct quotes worth preserving

- "Economic Complexity Index (ECI): A scalar measure of a country's productive capability, derived not from GDP but from the structure of its export basket." (Hidalgo & Hausmann et al., PNAS 2009)
- "Capabilities are know-how (tacit, embodied) distinct from know-what (codifiable). The personbyte (individual ceiling) and firmbyte (firm ceiling) force capabilities into networks; cities concentrate them because co-location is required for tacit transfer." (*Why Information Grows*, 2015 — paraphrase)
- "Countries move preferentially to products adjacent in the Product Space. South Korea canonical: wigs/textiles (1960s) → steel/ships (1980s) → electronics/semiconductors (1990s)." (Atlas 2014)
- "MM-core polities (Germany, Japan, UK, US, France) hold high ECI stably. DM-era industrializers (South Korea, Taiwan, Singapore, China) show dramatic gains via periphery→electronics path-dependency. Resource exporters (Nigeria, Saudi Arabia, Russia) have wealth but low complexity — wealth ≠ capability."
- "Y₀ in West's formula is a function of ECI. High-ECI polities have larger Y₀ because denser capability networks generate more output per interaction. Extended formula: Y = Y₀(ECI) · N^β."
- "When `is_scaling_plausible` returns HARD FLAG for over-performance, check: is polity in top quartile of `eci`? If yes, structurally expected — apply `eci_premium_multiplier` on Y₀, not data error flag." (Hidalgo × West composition rule)
- "The OEC/Atlas dataset begins 1962 (SITC) and 1995 (HS). For the simulator's 1200–1962 window (most of MM construction and operation), the following proxies can approximate ECI-equivalent capability density."
