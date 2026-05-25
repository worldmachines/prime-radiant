# Notes: Prior Findings Synthesis (Wave 0–6)

Composed from direct reading of prior findings files.

## Wave 0 — Key State Variables for Mechanism Table

### MM state variables (relevant to interaction mechanics):
- `zombie_persistence_index`: float [0,1]; fraction of institutional energy maintaining MM forms in DM Day. ~0.99 at 2000 CE, declining. Rao: "Late Modernity = energetic zombie — massive energy, little evolutionary intelligence."
- `fiat_progress_credibility`: float [0,1]; ~0.05 by 2025 CE. When low, creates affordance for Argument of Progress.
- `mm_byproduct_load`: enum {low, moderate, high, critical}; at `critical`, internal repair impossible.
- `narrative_coherence`: float [0,1]; MM peak ~0.75 (1700–1850); Dusk 0.75→0.15 by 2025.
- `excess_complexity_index`: int; ~1000s by 2000 CE; saturation precedes MM→DM transition.
- `legibility_coverage`: float [0,1]; ~0.95 by 1900.
- `cadastral_coverage`: declining relevance as control mechanism.

### DM state variables (relevant to interaction mechanics):
- `plasticity_demand`: float; ~3.0 at 2026 CE; rising. Distinguishes plasticity (actively giving form) from flexibility (adapting within fixed form).
- `argument_of_progress_adoption`: float [0,1]; ~0.65 at 2025 CE; rising.
- `push_fragmentation_count`: int; DM Day 200–2000 independent innovation centers.
- `heretic_density`: float; ~0.10 at 2000 CE, rising. Fraction of high-status actors oriented toward LM.
- `ontological_doubt_prevalence`: float; DM Day ~0.10→0.45.
- `pluralism_index`: Shannon entropy in bits; explosive rise post-2000.
- `real_virtuality_saturation_index (RVSI)`: ~0.51 at 2025; DM Day fires when >0.40.

### LM state variables (all [CANON] or [EXTRAP]):
- `capture_resistance_index` [CANON]: float [0,1]; ~0.10–0.15 by 2025; LM Day ~0.50+.
- `rewilding_fraction` [CANON]: ~0.30+ by LM Day.
- `generative_ai_soc_proximity` [CANON—framing; EXTRAP—values]: ~0.25 by 2025.
- `new_nature_density` [CANON—concept]: rising.
- `liveness_temporal_coupling` [CANON—def; EXTRAP—measurement]: LM speculated 0.70–0.90.

## Wave 0 — Transition Mechanisms (9 total)

### MM→DM (5 mechanisms):
1. Legibility-cost exceeds legibility-yield (Excess Load Threshold): fires when `mm_byproduct_load = critical` AND `narrative_coherence < 0.35`
2. Heretic threshold — DM shelters inside MM: fires when `heretic_density > 0.05` AND `divergence_index > 0.20`
3. Narrative exhaustion: fires when `narrative_coherence < 0.25` sustained >50yr
4. Fiat Progress narrative fails: fires when `fiat_progress_credibility < 0.30`
5. Class-agency saturation: fires when all six relations ≥ 0.0 parity

### DM→LM (4 mechanisms, all [EXTRAP]):
1. Fiat Progress inoperability + Argument of Progress saturation: fires when `pluralism_index > 3.5 bits` AND inter-group mutual intelligibility < 0.30
2. Plasticity demand exceeds identity-formation capacity: fires when `plasticity_demand > 3.5` sustained >25yr
3. GenAI crosses SOC threshold: fires when `generative_ai_soc_proximity > 0.70` AND `capture_resistance_index` rising
4. Rewilding becomes structural — Gramsci Gap activates: fires when `narrative_coherence < 0.15` AND `fiat_progress_credibility < 0.15` AND `capture_resistance_index > 0.15`

## Wave 6 Cross-Era Coupling Typology

### CrossEraCouplingKind enum (schema-pinned):
1. `zombie_dependency`: newer depends on failing older (exit-cost lock-in)
2. `adapted_inheritance`: older modifies itself to serve new era
3. `hostile_inheritance`: older actively opposes newer
4. `parasitic_extraction`: newer extracts from older, accelerating decline
5. `substrate_provision`: older provides taken-for-granted substrate
6. `sublimation_coupling`: newer renders older obsolete without conflict
(Additional in schema: `black_hole_dependency`, `withholds_from`, `tool_set_evolution_of`, `mutualistic_coupling`)

### `substrate_jump` as pathway (not coupling kind):
TransitionPathway enum = {transformation, reconfiguration, technological_substitution, de_alignment_re_alignment, substrate_jump}. Substrate_jump = corporeal→incorporeal primary substrate shift; typically cross-era.

### CrossEraCoupling schema fields:
target_card_id, coupling_kind, temporal_window, strength, observable_signal, confidence, path_type, canon_flag

## Wave 6 Framework-Native Generators

### Three generators:
1. **Heretic-finder**: finds sub-machines of Day Machine operating under Dawn-Machine logic. Fires when `heretic_density > 0.001` on host. 7 structural criteria.
2. **Bug→feature inverter**: DM bugs → LM features. 5 inversion mechanisms: load_becomes_feature, byproduct_becomes_substrate, failure_becomes_affordance, enforcement_becomes_protocol, coding_overload_becomes_decode.
3. **Machine-space adjacency (Hidalgo Lift)**: ranks LM candidates by coupling-feature overlap density ω. Cold-start problem: cross-era requires heretic/bug→feature seeding first.

### Key inversion mechanisms:
- (a) `load_becomes_feature`: MM excess_complexity_index → DM pluralism_index
- (b) `byproduct_becomes_substrate`: MM excess information → DM RVSI / data substrate
- (c) `failure_becomes_affordance`: fiat_progress_credibility fail → argument_of_progress_adoption
- (d) `enforcement_becomes_protocol`: capture mechanisms → explicit contestable protocols
- (e) `coding_overload_becomes_decode`: DeLanda C decay → decode → LM capture_resistance_index

## Wave 6 Machine-Substitution Lineage

### Snapshot mode vs lineage mode:
- Snapshot mode: same card, quantitative changes within stable typing
- Lineage mode: `coding` collapse (DeLanda line_of_flight) → new card with `identity_lineage_id`

**Phase-overlap mechanics are snapshot-mode by default**. A mechanism that FIRES implies a `<|signal|>` event on an existing card. A mechanism that implies structural break triggers `succession_type` event → lineage mode.

### Key lineage chains:
- JSC: Mercantile → Industrial → Platform
- University: Medieval → Humboldtian → Platform (Bayh-Dole)
- CentralBank: Merchant → Gold → Fiat → Digital[EXTRAP]
- InfoSubstrate: Scribal → Print → Newspaper/Broadcast → SocialPlatform → GenAI[EXTRAP]
- Military: Mercantile → Standing → Conscript → DroneAndCyber

## Wave 4 Geels MLP

### Three levels:
- Niche (micro): protected incubation; different selection criteria; LM-Dawn candidate machines
- Regime (meso): semi-coherent rule set; DM-Day machines
- Landscape (macro): deep structural trends; MM-Dusk legacy as "slower than regimes"

### Map to WM eras:
LM-Dawn ≈ niche | DM-Day ≈ regime | MM-Dusk ≈ landscape (at WM scale)

### Landscape pressure → mechanism:
Landscape (MM-Dusk entropy/collapse) creates "windows of opportunity" for niche (LM-Dawn) → regime (DM-Day) transitions. **This is the cross-era interaction envelope**: MM-Dusk = landscape pressure on DM-Day regime; LM-Dawn = niche forming within DM-Day regime.

### Gramsci Gap = de_alignment/re_alignment pathway:
MM-Dusk zombie + DM-Dawn niche coexisting = Geels de_alignment/re_alignment at civilizational scale.

## Wave 3 Perez TEP

### Current situation (2026):
TEP 5 Turning Point (2001+) or TEP 6 frenzy [EXTRAP]. AI hyperscaler capex $250B+ = frenzy signal. Triple alignment: Turchin PSI peak + Perez TEP5 TP + Fiat Progress collapse.

### TEP-phase → WM-transition probability:
At `tep_phase = turning_point` AND `mm_byproduct_load = critical` → boost confidence × 1.25 (triple_alignment_flag).

## Wave 2 DeLanda T/C

### MM/DM/LM quadrant positions:
- MM Day: (~0.80, ~0.85) = strata (rigid, high-T, high-C)
- MM Dusk: (~0.80, ~0.45) = high-T, low-C = "energetic zombie: territory without code"
- DM Day: (~0.30, ~0.28) = classic assemblage (deterritorialized, decoded)
- LM Dawn [EXTRAP]: (~0.45, ~0.15) = decoded but mid-T (capture resistance = new T-formation)

### Byproduct-feature inversion (DeLanda):
When MM `coding > 0.75` → strata peak → decode(-ΔC) → decoded byproduct IS the Dawn Machine substrate. This is mechanism (e) `coding_overload_becomes_decode`.

## Wave 2 Castells RVSI

### RVSI as DM Day turn-on marker:
RVSI > 0.40 = DM Day operational. Global RVSI crossed ~2015–2018. DM Day fires when the space of flows is structurally thick enough to organize experience at scale.

### LM informational signature [EXTRAP]:
"Real Autonomy" — flows that resist capture by symbol systems. `programmer_machine_id = null` (self-organized). Precursor: generative AI outputs exceeding programmer's intentional engineering.

### DM-Day shelter for LM heretics:
RVSI infrastructure (platforms, cloud) = DM-Day Castells "Layer 1" substrate that shelters LM-Dawn niche actors. They exist within the space of flows but route around its dominant logic.

## Atlas Key IDs for Worked Examples

### MM machines:
- MM-05 `bismarckian-welfare-apparatus` (energetic_zombie) — welfare state
- MM-09 `standard-oil` (historical) → successor fossil fuel infrastructure
- MM-10 `ford-motor-system` (energetic_zombie) — Fordism
- MM-12 `bell-system-att` (intelligent_ghost) — telecoms / Bell Labs
- MM-14 `us-new-deal-admin-state` (energetic_zombie) — regulatory state
- MM-17 `federal-reserve-system-1913` — fiat central bank
- MM-22 `container-shipping-sealand` (live) — logistics
- MM-23 `us-interstate-highway-system` (energetic_zombie) — highway infra
- MM-27 `national-electrical-grid-insull` (energetic_zombie) — power grid
- MM-31 `post-humboldtian-research-university` (energetic_zombie) — university
- MM-34 `industrial-era-patent-system` (energetic_zombie) — IP regime
- MM-35 `encyclopaedia-britannica` (intelligent_ghost) — authoritative reference
- MM-32 `broadcast-media-bbc-rca` (energetic_zombie)

### DM machines:
- DM-11 `aws-cloud-infrastructure`
- DM-12 `microsoft-azure-cloud`
- DM-24 `wikipedia-knowledge-commons`
- DM-25 `github-code-collaboration`
- DM-27 `arxiv-preprint-infrastructure`
- DM-30 `linux-open-source-ecosystem`
- DM-09 `uber-rideshare-gig-platform`
- DM-36 `openai-foundation-model-lab`
- DM-04 `meta-social-media-platform`
- DM-19 `swift-interbank-messaging-network`
- DM-33 `eu-gdpr-regulatory-apparatus`

### LM stubs (from Wave 6 cross-era-coupling-typology):
- `machine:open-source-ecosystem-class` (LM Dawn)
- `machine:decentralized-identity-protocol-class` (LM Dawn)
- `machine:llm-inference-platform-class` (LM Dawn)
- `machine:rewilding-project-network-class` (LM Dawn)
- `machine:mutual-aid-network-scale-class` (LM Dawn)

## Cross-era coupling counts from atlas:
- DM financial cluster: 13 MM→DM couplings; every machine depends on Federal Reserve or Bretton Woods
- DM cloud: 7 MM→DM couplings; AWS depends on MM electrical grid
- DM platform: 10 MM→DM couplings; Amazon inherits Sears mail-order topology
- DM knowledge/governance: 10 MM→DM couplings; Wikipedia succeeds Britannica; IPCC depends on Humboldtian university
