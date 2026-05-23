# Findings — Fernand Braudel: longue durée and three-tiered civilization-and-capitalism

**Agent**: Wave 1 / 03-cyclical-dynamics / braudel-longue-duree  
**Status**: DONE  
**Sources**: `notes/braudel-manifesto-1958.md`, `notes/braudel-mediterranean-intro.md`, `notes/braudel-civ-cap-vol3.md`, `notes/secondary-scholarship.md`

---

## Three-layer temporality with sampling-rate mapping

Braudel distinguishes three simultaneous but radically asynchronous registers of historical time. All three coexist; the explanatory hierarchy runs from slowest to fastest:

**Longue durée** (*la presque immobilité*, "geographical time"): Quasi-immobile structures — geography, climate, demography, mentalité — unfolding across centuries. Braudel's canonical examples: Mediterranean mountain/coast/plain zonation, the two-season climate rhythm, transhumance livestock cycles, and "old attitudes of thought and action, resistant frameworks dying hard, at times against all logic" (*Annales* 1958, p. 733). Change within a human lifetime is imperceptible; only the historian accumulating centuries detects movement. Timescale: 100–500+ years.

**Conjoncture** (*le temps social*, "social time"): Medium-term cycles and oscillations — price series, urbanization waves, war clusters, demographic expansion/contraction — visible within a single lifetime but not reducible to individual choices. Duration: "a generation or less, fifty years at the outside" (*On History*, p. 27 approx.). Kondratiev waves (~50 yr) and Kuznets cycles (~17 yr) both fall inside the conjoncture band.

**Événement** (*le temps court*, "individual time"): Political decisions, battles, crises, careers — "the most capricious and deceptive form of time" (*On History*, p. 28). Canonical metaphor: "Surface disturbances, crests of foam that the tides of history carry on their strong backs" (*Mediterranean* preface). Events are the most visible layer and the least causally fundamental. "Events are the ephemera of history; they pass across its stage like fireflies, hardly glimpsed before they settle back into darkness." (*Mediterranean*, Vol. II, p. 901)

Explanatory hierarchy: longue durée → conjoncture → événement. Events are absorbed back into deeper layers unless they trigger a conjoncture shift; conjonctures unfold within longue durée constraints they cannot independently overcome.

### Sampling-rate mapping table

| Wave 0 state variable | Braudelian layer | Recommended sampling rate | Rationale |
|---|---|---|---|
| `regime` (clear/complicated/complex/chaotic) | Longue durée | 100-yr | Changes only at machine-phase transitions |
| `machine_lifespan` | Longue durée | 100-yr | Set at machine inception; structural |
| `legibility_coverage` | Longue durée | 100-yr | Centuries-scale state-infrastructure build |
| `cadastral_coverage` | Longue durée | 100-yr | Near-permanent once achieved; slow erosion in DM |
| `class_agency_delta` (all 6 relations) | Longue durée | 100-yr | Six-relation movement spans centuries |
| `capture_resistance_index` [CANON LM] | Longue durée | 100-yr | LM structural property; [EXTRAP] threshold values |
| `new_nature_density` [EXTRAP LM] | Longue durée | 100-yr | Technological regulatory permanence is structural |
| `liveness_temporal_coupling` [EXTRAP LM] | Longue durée | 100-yr | Memory/time coupling is structural, not cyclical |
| `fiat_progress_credibility` | Conjoncture | 25-yr | Decadal observable decay; expressed conjuncturally |
| `narrative_coherence` | Conjoncture | 25-yr | Decades of measurable shift (publication proxies) |
| `mm_byproduct_load` | Conjoncture | 25-yr | Threshold crossings at 25-yr resolution |
| `print_titles_per_capita` | Conjoncture | 25-yr | Technology adoption curves; decadal inflections |
| `pluralism_index` (DM) | Conjoncture | 25-yr | Shannon entropy rises on decadal timescale |
| `argument_of_progress_adoption` (DM) | Conjoncture | 25-yr | Decadal generational shift |
| `heretic_density` (DM) | Conjoncture | 25-yr | Generational cohort cycle (~25–35 yr) |
| `zombie_persistence_index` (DM) | Conjoncture | 25-yr | Institutional inertia in decadal budget flows |
| `plasticity_demand` (DM) | Conjoncture | 25-yr | Tracks AI adoption curves; decadal |
| `excess_complexity_index` (MM) | Conjoncture | 25-yr | Social actor proliferation per generation |

**Verdict on PRD variable-step regime**: The PRD specifies 100-yr steps pre-1800 and 25-yr steps post-1800. Braudel's framework **confirms** this design. Pre-1800 data sparsity forces 100-yr stepping — at that resolution only longue durée variables can be tracked (matching Seshat's native sampling). Post-1800 quantitative data density supports 25-yr stepping, resolving conjoncture dynamics. Longue durée variables should NOT update every 25-yr tick; they should be checked for change every 4–5 ticks (~100–125 yr). Événements must not be explicitly modeled — they appear only as perturbation inputs that either dissipate or manifest as conjoncture-level `coupling_stress` on state variables.

---

## Three-tier economy as schema layers

Braudel's trilogy defines three economic tiers with qualitatively different dynamics:

**Material life** (*civilisation matérielle*): Subsistence agriculture, village barter, basic tools — "repeated actions, empirical processes, old methods handed down from time immemorial" (Burke summarizing Vol. I). Opaque through ubiquity rather than secrecy. Pace: longue durée. Power: minimal but foundational — it sets the ceiling on everything above. Visibility: invisible to contemporaries.

**Market economy** (*économie de marché*): Transparent, competitive exchange — local and regional markets, seasonal fairs, artisan workshops. Many participants; moderate returns; genuine competition. This is what economists mean by "the market" — and Braudel insists it is NOT capitalism. Pace: conjoncture. Visibility: high.

**Capitalism / anti-market** (*contre-marché*): Braudel's deliberate provocation — "the zone of the anti-market, where the great predators roam." Three diagnostic features: (1) refusal to specialize (sectors as prey, not profession), (2) speculative leverage beyond ordinary market returns, (3) monopoly backed by political capture. "Capitalism only triumphs when it becomes identified with the state, when it is the state." (*Afterthoughts*, p. 93). Pace: super-conjoncture (hegemonic cycles of 100–200 yr). Power: maximal. Visibility: minimal — opacity is the tool.

### Schema proposal: three sub-graph layers

The three tiers should be encoded as **three sub-graph layers**, not edge labels. The layers have qualitatively different temporal rates, machine types, and coupling logics.

| Tier | Bryant mapping | `machine_type` | `pace_layer` | `gravitational_type` | `cynefin_regime` |
|---|---|---|---|---|---|
| Material life | Place (environmental/agricultural substrate) | `corporeal` | `nature` / `culture` | `dark` (ubiquitous, uncaptured) | `clear` |
| Market economy | Path (commodity + capital flows) | `corporeal` + `semiotic` | `commerce` | `dim` → `bright` (by market centrality) | `complicated` (MM) / `complex` (DM) |
| Anti-market | Machine (social + incorporeal) at a Place (world city) | `social` + `incorporeal` | `governance` | `bright` → `black_hole` at apex | `complicated` → `complex` |

**Key design decision**: The anti-market is a **class of Machine**, not a path-type. It occupies a Place (the world city) and extracts from all corporeal/semiotic paths in the world-economy without being reducible to any path. This resolves the schema question: anti-market = social Machine co-located with a Place (as Bryant frames it: "capitalism only triumphs when it becomes identified with the state"), feeding on the Path-level market layer through `path_type=semiotic`, `relation_type=parasitic` connections (credit instruments, state charters, asiento systems).

Sub-graph coupling: material life → market paths via `Throughput` (grain surplus → market prices); market paths → anti-market machines via parasitic semiotic paths; anti-market machine → state machine via symbiotic semiotic path (political capture, mutual constitution).

---

## Mentalité as state variable

Braudel explicitly places collective mentalities at the longue durée level: "Mental frameworks are also prisons of the longue durée. Old attitudes of thought and action, resistant frameworks dying hard, at times against all logic." (*Annales* 1958, p. 733). Mentalités outlast the material conditions that generated them — they are the deepest stratum of the longue durée, self-reproducing through cultural transmission across centuries.

Mentalité maps onto:
- **Meadows leverage-point 2** (paradigm/shared mental model): the hardest-to-change and most powerful lever for systems change
- **Wave 0 `narrative_coherence`**: the degree to which inherited symbol systems can coordinate cross-class action without value consensus. Mentalité is the substrate that makes narrative coherence possible and limits how fast it can collapse.

The Annales Third Wave (1970s–) operationalized mentalité through serial quantitative proxies: literacy rates, religious practice records, family-structure data, testament clauses. This approach grounds the abstract concept in measurable historical series.

### Proposed `mentalité_index` composite

| Sub-component | Measurable proxy | MM (1200–2025) | DM (1650–2400) | LM (~2000–2400) |
|---|---|---|---|---|
| `literacy_mix` | % functional literacy; `print_titles_per_capita` as proxy | 5% → 95% monotonic rise | 95%+ but algorithmically mediated | [EXTRAP] Near-universal; modality shifts text→multimodal→embodied |
| `dominant_cosmology` | Categorical: `theological / scientific / plural_skeptical / emergent` | theological → scientific (transition ~1600–1800) | scientific → plural/skeptical | [EXTRAP] plural → emergent/post-scientific |
| `governing_temporal_sense` | Categorical: `cyclical / linear_progressive / plural_nonstationary / bidirectional` | cyclical (pre-1600) → linear_progressive (1600–2000) | plural_nonstationary (DM Day ~2015+) | [EXTRAP] bidirectional (maps to Wave 0 `liveness_temporal_coupling`) |
| `property_relation_norm` | Categorical: `customary_commons / private_legal / networked_commons / unclear` | private_legal consolidating | private_legal contested; networked commons emerging | [EXTRAP] networked or post-property |

**Update protocol**: `mentalité_index` components update at 100-yr intervals (longue durée rate). Exception: `dominant_cosmology` and `governing_temporal_sense` may shift at machine-transition events (MM→DM ~1600; DM→LM ~2300 est.) — these are logged as structural shifts, not smooth updates, consistent with Wave 0's transition-mechanism format.

**[CANON]/[EXTRAP] flags**: MM and DM trajectory components are [CANON] for broad direction, grounded in Wave 0 state-variable signatures. LM components are [EXTRAP] throughout. `governing_temporal_sense=bidirectional` for LM is grounded in Wave 0 canon (`liveness_temporal_coupling`) but timing and form of the shift are [EXTRAP].

---

## Anti-market hub inventory 1200–2026

Each hub is the dominant "world city" of its era — the `black_hole` or `bright` node in the world-economy's spatial hierarchy. Hegemon succession operates at longue durée scale; financial expansion within each cycle is conjoncture; the terminal crisis (signal → bankruptcy) is an événement that triggers a conjoncture reordering.

| Hub | Active dates | `machine_type` | `pace_layer` | `gravitational_type` | `world_machine_phase` | `wallerstein_position` | Characterization |
|---|---|---|---|---|---|---|---|
| Champagne fairs network | ~1100–1350 | `social` + `incorporeal` | `commerce` | `bright` | MM `dawn` | `core` (proto) | Italian banking families (Bardi, Peruzzi) ran bill-of-exchange clearing at six rotating fairs, extracting margin from all N-S European commodity trade. First systematic financial anti-market above commodity markets. Ended: Black Death ~1350 + Atlantic route emergence. |
| Venice | ~1350–1500 | `social` (state-monopoly enterprise) | `governance` | `black_hole` at apex | MM `dawn`→`day` | `core` | The Venetian Republic itself as anti-market: state galley auctions, consular information network across Mediterranean, guild enforcement. State-backed monopoly information advantage over eastern trade. Supplanted: Vasco da Gama 1498 + Ottoman pressure. |
| Genoese banker-merchants (Piacenza fairs) | ~1557–1627 | `incorporeal` (financial abstraction) | `governance` | `black_hole` | MM `day` | `core` | Braudel's "Age of the Genoese." Post-1557 Spanish bankruptcy, Genoese asiento consortia monopolized Habsburg credit. Piacenza fairs: entirely private clearing system, separate from commodity markets. Silver: Seville → Genoa → Habsburg armies. Ended: Spanish bankruptcy 1627. |
| Antwerp | ~1500–1585 | `social` (entrepôt + exchange) | `commerce` | `bright` | MM `day` | `core` | First permanent commodity exchange (Beurs, 1531). Redistribution hub: Portuguese pepper + English cloth + Genoese financial instruments entering northern Europe. Corporeal + semiotic paths intersecting. Ended: Spanish sack 1585, Protestant merchant flight. |
| Amsterdam | ~1585–1780s | `social` + `incorporeal` | `governance` + `commerce` | `black_hole` at apex | MM `day` (peak) | `core` | Fullest realization of Braudel's anti-market: VOC state-monopoly charter (1602), Wisselbank stable-settlement currency (1609), world's first liquid secondary securities market, global merchant information network. Signal crisis 1740 (capital flight to London); terminal crisis 1780–83 Anglo-Dutch War. |
| London City | ~1780s–1930s | `social` + `incorporeal` | `governance` | `black_hole` | MM `day`→`dusk` | `core` | Bank of England as global lender of last resort; sterling as settlement currency; asymmetric free-trade treaties (hegemon imposing open markets while controlling settlement); City merchant banks (Barings, Rothschilds) as global information nodes. Signal crisis: WWI destroys creditor position; terminal: 1931 sterling crisis. |
| Wall Street / New York | ~1930s–present | `social` + `incorporeal` | `governance` | `bright`→`dim` (2020s declining) | MM `dusk` | `core` | Dollar seigniorage via Bretton Woods (1944) and petrodollar (post-1971). US Treasury as global risk-free benchmark; IMF/World Bank as institutional arms. `zombie_persistence_index` ~0.80 in 2026 — hub still operative but losing gravitational coherence. |
| Digital / networked formation | ~2000–present, accelerating | `incorporeal` (distributed, no single Place) | `commerce` + `governance` | `rogue` (DM mode: multiply centered, mobile) | DM `dawn`→`day` | Ambiguous — post-Wallerstein spatial logic | [EXTRAP] Platform anti-markets: network monopoly via data/attention rather than credit/state charter. No single hub city. Protocol standards (TCP/IP, LLM foundation models) as emergent world-city substitute. `wallerstein_position` field needs DM-era qualifier; `core/periphery` does not apply cleanly to cloud-infrastructure geography. |

---

## Critique: what Braudel misses about DM

Braudel's framework was formed 1940s–1970s, Mediterranean-centric and pre-digital. Five structural gaps for the DM:

1. **Digital acceleration collapses the événement/conjoncture boundary**: Networked virality allows single events to produce conjoncture-scale economic effects within months. Covid-19 (2020) crossed into conjoncture impact in ~18 months; the ChatGPT launch (2022) restructured an industry in quarters. The DM's information infrastructure breaks Braudel's temporal hierarchy — événements can punch into conjoncture territory via networked amplification. The simulator must not treat this as noise; it should flag events with `conjoncture_amplification=True` when network-propagation conditions are present.

2. **No frame for a distributed anti-market**: Braudel's world-economy always has a single dominant center. The DM anti-market may be protocol-distributed — TCP/IP, HTTPS, foundational AI models — with no single world city as locus. Network monopoly arises from data, attention, and model weights, not credit and silver. Bryant's `gravitational_type=rogue` captures this better than `black_hole`: the DM anti-market is multiply centered, parasitic across all paths simultaneously, and mobile rather than place-bound.

3. **Post-national / sub-national mentalité formations**: Braudel's mentalité is geographically anchored (Mediterranean fatalism, Protestant work ethic). DM mentalités form at community-of-interest layers cutting across geography — global fandom, professional epistemic communities, algorithmic filter bubbles. `governing_temporal_sense` and `dominant_cosmology` are no longer spatially coherent at the nation-state level in DM Day. The `mentalité_index` needs a `spatial_scale` qualifier for DM/LM nodes: `national / community_of_interest / algorithmic`.

4. **Pace acceleration may compress the longue durée**: Wave 0 shows machine lifecycle shortening (MM ~800 yr → LM ~300 yr). If the longue durée is itself compressing, Braudel's century-scale categorization may mismatch LM structural timescales — a variable that is longue durée in MM terms may become conjoncture in LM terms. The simulator should carry a `temporal_scale_factor` per world-machine era to rescale Braudelian layer boundaries.

5. **Mediterranean-centrism and non-Eurocentric machines**: The anti-market hub sequence is entirely European. The Song Dynasty commercial revolution (~960–1270) and the Malacca Sultanate (~1400–1511) were anti-market formations by Braudelian criteria, outside the European world-economy. These nodes should carry `[EXTRAP]` flags consistent with Wave 0's Eurocentrism caution (uncertainty multiplier ≥2× for non-European nodes before ~1600).

---

## Source index

### Read by supervisor agent (this agent)

| Source | Format | Notes file |
|---|---|---|
| matiswiki: `Essays/entities/fernand-braudel.md` | On-disk markdown | Integrated directly |
| Wave 0 findings.md (`00-world-machines-eras/`) | On-disk markdown | Integrated directly |
| Bryant findings.md (`01-ontology/bryant-onto-cartography/`) | On-disk markdown | Integrated directly |
| Lee, "Lessons of the Longue Durée" (*Historia Crítica* 2018) | Web (Scielo) | `notes/secondary-scholarship.md` |
| Wikipedia, "Longue durée" | Web | `notes/secondary-scholarship.md` |
| Bailyn, "Braudel's Geohistory" abstract (JSTOR/Semantic Scholar) | Web (abstract only; full text paywalled) | `notes/secondary-scholarship.md` |

### Read by sub-subagents (delegated)

| Source | Delegation | Notes file |
|---|---|---|
| Braudel, "La longue durée" (*Annales* 1958 / *On History* 1980) | Sub-subagent A | `notes/braudel-manifesto-1958.md` |
| Braudel, *The Mediterranean* (1949/1972) — Preface + Part I | Sub-subagent B | `notes/braudel-mediterranean-intro.md` |
| Braudel, *Civilization and Capitalism* Vol. I + III (1979/1984) | Sub-subagent C | `notes/braudel-civ-cap-vol3.md` |
