# Notes — research/03-cyclical-dynamics/braudel-longue-duree/findings.md

## Source

- `research/03-cyclical-dynamics/braudel-longue-duree/findings.md`
- Sub-source notes: `notes/braudel-manifesto-1958.md`, `notes/braudel-mediterranean-intro.md`, `notes/braudel-civ-cap-vol3.md`, `notes/secondary-scholarship.md`
- Wave 1 / Wave 3 Braudel longue durée brief

## Entities the schema must represent

- **Machine** types stratified by tempo: longue durée structures, conjoncture cycles, événement perturbations.
- **Three-tier economy as sub-graph layers** (NOT edge labels):
  - **Material life** (Place / corporeal substrate; subsistence; ubiquitous; invisible)
  - **Market economy** (Path; transparent competitive exchange; many participants)
  - **Anti-market / capitalism** (Machine at a Place — "world city"; monopoly + state capture)
- **World city / hegemonic hub** — a class of Machine that occupies a Place and extracts from all paths in the world-economy. Sequence: Champagne fairs → Venice → Genoese (Piacenza) → Antwerp → Amsterdam → London → NY → distributed/digital.
- **Mentalité** — collective mental frameworks as a longue-durée State Variable substratum (operationalized via serial proxies: literacy, religious practice, family-structure, testament clauses).
- **Landscape event / shock** — événement input; only acts on schema via dissipation or by triggering conjoncture-level `coupling_stress`.

## Relations the schema must encode

- **Tier coupling** (between sub-graph layers):
  - material life → market paths via `Throughput` (e.g., grain surplus → market prices)
  - market paths → anti-market machines via `relation_type=parasitic` semiotic paths (credit instruments, charters, asiento)
  - anti-market machine → state machine via `relation_type=symbiotic` semiotic path (political capture — "capitalism only triumphs when it becomes identified with the state")
- **Hegemonic succession** (anti-market hub → next anti-market hub) — operates at longue durée; signal crisis (financial expansion) is conjoncture; terminal bankruptcy is événement.
- **Explanatory hierarchy** (asymmetric): longue durée → conjoncture → événement. Events dissipate back into deeper layers unless they trigger conjoncture shift; conjonctures bounded by longue durée constraints they cannot overcome alone.
- **Mentalité → narrative_coherence** (substrate that makes coherence possible and limits collapse speed).

## Attributes / state variables

- `pace_layer: enum` — load-bearing field for tempo stratification. Values from Bryant integration: `nature | culture | governance | infrastructure | commerce | fashion`.
- `temporal_scale_factor: float` — per-WM-era rescaling of Braudelian layer boundaries (longue durée may compress as machine lifecycle shortens: MM ~800yr → LM ~300yr).
- `sampling_rate: enum {longue_durée_100yr, conjoncture_25yr, événement_perturbation}` — controls update cadence of state variables.
- `gravitational_type: enum {dark, dim, satellite, bright, black_hole, rogue}` — for anti-market / world-city Machines. `black_hole` = apex hub; `rogue` = DM-mode multiply-centered mobile hub.
- `wallerstein_position: enum {core, semi_periphery, periphery, ambiguous}` — DM-era qualifier needed because cloud/protocol geography does not cleanly map.
- `world_machine_phase: enum {dawn, day, dusk}` — co-attached to hub records.
- `cynefin_regime: enum {clear, complicated, complex, chaotic}` — per tier (material=clear; market=complicated→complex; anti-market=complicated→complex).
- **mentalité_index composite** (longue durée; 100-yr update; exception at machine-transition events):
  - `literacy_mix: float [0,1]` — proxy: `print_titles_per_capita`
  - `dominant_cosmology: enum {theological, scientific, plural_skeptical, emergent}`
  - `governing_temporal_sense: enum {cyclical, linear_progressive, plural_nonstationary, bidirectional}`
  - `property_relation_norm: enum {customary_commons, private_legal, networked_commons, unclear}`
  - `spatial_scale: enum {national, community_of_interest, algorithmic}` (DM/LM qualifier)
- `conjoncture_amplification: bool` — flag for événements that punch into conjoncture via networked propagation (DM acceleration).

## Vocabularies / enums

- **Braudelian tempo layer** (analytic, not necessarily a stored enum but constrains `sampling_rate`):
  - `longue_durée` (~100–500+ yr; quasi-immobile structures, geography, mentalité)
  - `conjoncture` (~25–50 yr; cycles, Kondratiev ~50yr, Kuznets ~17yr)
  - `événement` (<25 yr; political decisions, battles)
- **Three-tier economy**:
  - `material_life` (Bryant: Place; corporeal; `pace_layer=nature/culture`)
  - `market_economy` (Bryant: Path; corporeal+semiotic; `pace_layer=commerce`)
  - `anti_market` (Bryant: Machine at Place; social+incorporeal; `pace_layer=governance`)
- **Sampling-rate bins** (per the explicit table):
  - 100-yr (longue durée): `regime`, `machine_lifespan`, `legibility_coverage`, `cadastral_coverage`, `class_agency_delta`, `capture_resistance_index`, `new_nature_density`, `liveness_temporal_coupling`
  - 25-yr (conjoncture): `fiat_progress_credibility`, `narrative_coherence`, `mm_byproduct_load`, `print_titles_per_capita`, `pluralism_index`, `argument_of_progress_adoption`, `heretic_density`, `zombie_persistence_index`, `plasticity_demand`, `excess_complexity_index`

## Constraints

- **Variable-step temporal regime CONFIRMED**: 100-yr steps pre-1800; 25-yr steps post-1800. Longue durée variables update only every 4–5 ticks (~100–125 yr), not every 25-yr tick.
- **Événements not explicitly modeled**: appear only as perturbation inputs that either dissipate or manifest as conjoncture-level `coupling_stress`.
- **Tiers are SUB-GRAPH LAYERS, not edge labels** — qualitatively different temporal rates / machine types / coupling logics.
- **Anti-market is a Machine class**, NOT a path-type — occupies a Place (world city), extracts from corporeal+semiotic paths via parasitic relations.
- **Mentalité changes**:
  - Smooth updates at 100-yr intervals for `literacy_mix`, `property_relation_norm`.
  - Discrete structural shifts logged at machine-transition events for `dominant_cosmology` and `governing_temporal_sense` (e.g., MM→DM ~1600, DM→LM est. ~2300).
- **[CANON]/[EXTRAP] required** on mentalité subcomponents: MM/DM = [CANON] direction; LM = [EXTRAP] throughout (esp. `governing_temporal_sense=bidirectional`).
- **Eurocentrism caution**: non-European anti-market nodes pre-1600 (Song commercial revolution, Malacca Sultanate) carry [EXTRAP] flags + ≥2× uncertainty multiplier.

## Tensions / deferred decisions

- **Digital DM collapses the événement/conjoncture boundary**: networked virality lets single events produce conjoncture-scale effects in months (Covid ~18 mo; ChatGPT ~quarters). Braudel's strict hierarchy breaks down — schema must carry `conjoncture_amplification: bool` rather than treat as noise.
- **Distributed anti-market problem**: Braudel assumes a single dominant world city. DM/LM anti-markets may be protocol-distributed (TCP/IP, foundation models) — `gravitational_type=rogue` covers this but `wallerstein_position={core, periphery}` does NOT apply cleanly.
- **Pace acceleration / longue durée compression**: a variable that is longue durée in MM may become conjoncture in LM. Resolution proposed: per-era `temporal_scale_factor` — but exact values are deferred.
- **Mentalité spatial scale shift**: DM mentalités form at community-of-interest layers cutting across geography (global fandom, algorithmic filter bubbles). `mentalité_index` requires `spatial_scale` qualifier — values for DM/LM nodes not fully specified.
- **`wallerstein_position` for DM nodes is ambiguous** — left as `ambiguous` for cloud-infrastructure / digital-formation rows.
- **No published PSI/longue-durée joint time series** — pre-1800 trajectories require specialist supplementary datasets.

## Direct quotes worth preserving

- "Mental frameworks are also prisons of the longue durée. Old attitudes of thought and action, resistant frameworks dying hard, at times against all logic." (*Annales* 1958, p. 733)
- "Surface disturbances, crests of foam that the tides of history carry on their strong backs." (*Mediterranean* preface)
- "Events are the ephemera of history; they pass across its stage like fireflies, hardly glimpsed before they settle back into darkness." (*Mediterranean*, Vol. II, p. 901)
- "Capitalism only triumphs when it becomes identified with the state, when it is the state." (*Afterthoughts*, p. 93)
- Anti-market characterized as "the zone of the anti-market, where the great predators roam."
- Three diagnostic features of capitalism vs. market: (1) refusal to specialize, (2) speculative leverage beyond ordinary market returns, (3) monopoly backed by political capture.
- Conjoncture defined as "a generation or less, fifty years at the outside" (*On History*, p. 27 approx.).
- Événement: "the most capricious and deceptive form of time" (*On History*, p. 28).
