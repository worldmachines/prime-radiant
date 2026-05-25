# Findings — Phase-Overlap Mechanics (Cross-Era Phase Interaction)

**Wave**: 7 (post-reframe, post-Phase-0). **Category**: 03-cyclical-dynamics.
**Composed from notes**: notes/plan.md, notes/project-framing.md, notes/prior-findings-synthesis.md, notes/rao-three-machine-overlap.md, notes/zombie-institutions.md, notes/geels-multi-regime.md, notes/delanda-cross-scale.md, notes/web-sources.md

---

## 1. Phase-Overlap Framing

Wave 0 establishes that MM-Dusk, DM-Day, and LM-Dawn coexist in calendar time 2026 — three-machine overlap is the canonical Rao framing. As worldmachines.org/theory states verbatim: "much of what we call political, cultural, and economic conflict is better understood as friction between them." The simulator's prediction task (train on MM cards, predict DM emergences; train on DM cards, predict LM emergences) requires per-tick mechanics for HOW this friction propagates across era boundaries — what happens when a `zombie_persistence_index = 0.80` institution and a `plasticity_demand = 3.0` machine share the same calendar year.

This brief produces the operational mechanism table for three phase-pair regimes: MM-Dusk × DM-Day (~1950–present), MM-Dusk × LM-Dawn (~2000–present), and DM-Day × LM-Dawn (~2020–present). Each mechanism is the cross-era envelope within which Wave 0's 9 transition mechanisms fire or fail to fire. Wave 6's 6-kind `CrossEraCouplingKind` enum provides the typed handle for each cross-era influence; Wave 6's three generators (heretic-finder, bug→feature inverter, machine-space adjacency) specify which computational pathway would surface the mechanism in the simulator.

The interaction mechanics here are **snapshot-mode** by default (per machine-substitution-lineage findings): a mechanism firing produces `<|signal|>` or `<|stress|>` on existing cards without spawning new lineage. When a mechanism implies a structural coding collapse (DeLanda `line_of_flight`), it may trigger `succession_type` → lineage mode; those cases are flagged per mechanism.

---

## 2. MM-Dusk × DM-Day Mechanisms

### Mechanism M01 — Zombie-Plasticity Drain

- **Pair regime**: MM-Dusk × DM-Day
- **Signature**:
  ```
  mm.zombie_persistence_index ↑ → absorbs institutional bandwidth
    → dm.plasticity_demand demand-ceiling ↓
    rate: r ≈ 0.15 per unit of zombie_persistence_index above 0.60
  ```
- **Operational definition**: High `zombie_persistence_index` on MM machines means the bulk of civilizational energy flows through MM-logic channels even as their evolutionary intelligence collapses (Rao, DM I: "bulk of the *energy* of the world will continue to flow through late-modern pathways...even if very little of the *evolutionary intelligence* flows through those pathways"). This energy occupation caps the bandwidth available for DM-Day machines to exercise `plasticity_demand`: workers, capital, and attention routed through zombie institutions cannot be simultaneously routed through DM-Day plasticity channels. Observable as institutional bypass pressure: the rate at which DM actors route *around* zombie MM institutions is the complement of the drain.
- **Observable signal**: `zombie_persistence_index > 0.60` on target MM machine AND rising bypass rate on adjacent DM machine (e.g., Congressional gridlock → executive order frequency; university credentialing `zombie_persistence_index` rising → bootcamp/micro-credential enrollment rate rising). Secondary proxy: reform cycles / structural changes ratio inverted — IMF ran 4+ review cycles 2015–2025 with zero quota reform; university has run "reimagining higher ed" without changing credential machinery (notes/zombie-institutions.md).
- **Coupling kind**: `zombie_dependency` (DM-Day machine depends on MM-Dusk infrastructure; MM-Dusk machine unable to reproduce its own conditions; coupling maintained by exit-cost lock-in)
- **Worked example**: MM-14 (`us-new-deal-admin-state`, energetic_zombie) × DM-09 (`uber-rideshare-gig-platform`). MM-14's `zombie_persistence_index` ~0.75 (agencies persist; functions hollowed). Uber's labor classification fight (2009–2020) demonstrates the drain: legal/regulatory compliance costs to navigate MM-14's labor law machinery consumed ~$2B in lobbying and litigation. Simultaneously, the zombie's inability to update gig-worker rules (gridlock) kept DM-09's `plasticity_demand` ceiling suppressed — workers could not form new legal identity forms within MM-era employment law. Yet the zombie's dysfunction created the niche DM-09 occupied.
- **Confidence**: 0.85 [CANON] — Wave 0 explicitly names this as the DM Day turn-on's precondition; zombie institutions empirically documented (notes/zombie-institutions.md).
- **Failure mode**: Misclassification when zombie institution actively reforms (crypto-continuation). If MM-14 undertook genuine structural reform (not just new agency creation), `coding` would rise and the institution would escape zombie status. Test: does the reform change primary output category or merely operational scale? (machine-substitution-lineage §1.2 disambiguation rule).
- **Generator tag**: bug→feature inverter — mechanism (c) `failure_becomes_affordance`: MM zombie failure IS the affordance that DM routing-around exploits.
- **Sources**: (Rao, DM I, 2026, §"Energetic Zombie"); (notes/zombie-institutions.md — Congress, Fed, IMF, university data); (Wave 0 findings, §"State Variables — DM")

---

### Mechanism M02 — Credentialist-Legibility Trap

- **Pair regime**: MM-Dusk × DM-Day
- **Signature**:
  ```
  mm.legibility_coverage HIGH + mm.excess_complexity_index > 500
    → dm_machine.output must legibility-wrap to access mm_capital_channels
    → dm.argument_of_progress_adoption rate suppressed in formal-sector DM machines
  ```
- **Operational definition**: MM-Dusk legibility infrastructure (credentialing, certification, audit requirements, standardized disclosure) remains structurally dominant even as `fiat_progress_credibility` collapses. DM-Day machines that need access to MM-era capital channels (bank loans, government contracts, licensed professions, public stock issuance) must legibility-wrap their outputs in MM-legible form. This wrapping forces DM machines to re-express their outputs in categories MM can measure, suppressing the `argument_of_progress_adoption` logic that makes DM outputs valuable. DM machines that bypass the wrap (routing entirely around MM capital channels) avoid the trap at cost of limited scale.
- **Observable signal**: Licensing/certification cost as fraction of total operating cost for DM-Day machines; `narrative_coherence` requirement in regulatory filings; time-to-market for regulated DM machines vs. unregulated DM machines in adjacent sectors. University credential `zombie_persistence_index` proxy: degree-requirement rates in employer postings rising despite wage premium falling 40% since 1980 (notes/zombie-institutions.md).
- **Coupling kind**: `hostile_inheritance` (MM `purification_index` ~0.70 — credentialing machines actively deploy licensing requirements to constrain DM output forms; not passive zombie but active constraint mechanism)
- **Worked example**: MM-31 (`post-humboldtian-research-university`, energetic_zombie) × DM-27 (`arxiv-preprint-infrastructure`). ArXiv (DM-27) explicitly routes around MM-31's credentialing OPP: no peer review required, no institutional affiliation mandatory, citation metrics DM-native. Yet to receive tenure, grants, or hire via MM-31 channels, ArXiv authors must also publish in peer-reviewed journals — legibility-wrapping their DM outputs for MM consumption. The wrap costs the DM machine ~2yr average publication delay and directs >50% of researcher effort toward MM-legible formatting.
- **Confidence**: 0.80 [CANON] — DeLanda `coding` mismatch between MM strata (~0.85) and DM assemblage (~0.28) is the mechanism; empirically observable in academic and professional licensing sectors.
- **Failure mode**: When DM machine is so far outside MM legibility range that wrapping is structurally impossible (e.g., crypto, peer mutual-aid). In this case, the DM machine forms a `sublimation_coupling` instead (renders MM legibility OPP irrelevant) rather than a `hostile_inheritance`. Test: can the DM machine's primary output be expressed in MM input categories at all?
- **Generator tag**: machine-space adjacency — adjacency with MM-Day information-systems and capital-allocation machines detectable by high φ overlap in input/output categories (certification machinery, capital access, labor market).
- **Sources**: (Wave 0 findings, §"MM state variables — legibility_coverage"); (DeLanda findings, §"Mapping MM/DM/LM — T/C quadrant"); (notes/zombie-institutions.md — university credentialing data); (Geels findings, §"Political lock-in" as slowest regime element)

---

### Mechanism M03 — Scar-Tissue Niche Creation

- **Pair regime**: MM-Dusk × DM-Day
- **Signature**:
  ```
  mm.class_agency_delta[labor] declining (MM collapse events: deindustrialization, austerity)
    → displaced_population.opportunity_cost ↓ sharply
    → dm_platform.elastic_labor_pool_size ↑
    pathway: substrate_jump (corporeal deindustrialized labor → incorporeal gig-platform capacity)
  ```
- **Operational definition**: MM-Dusk collapse events — deindustrialization (1970s–1990s), austerity (2010s), automation (2015+) — produce population segments with severely lowered opportunity cost. The same individuals who previously had stable MM-era employment (union jobs, career ladders, credential-backed professional tracks) enter the labor market with no equivalent replacement. DM-Day platform machines capture this as elastic labor pools: Uber, DoorDash, TaskRabbit, Mechanical Turk. The MM byproduct (excess labor from collapsed manufacturing/service sectors) becomes the DM-Day platform's operational substrate. This is mechanism (b) `byproduct_becomes_substrate` at the demographic scale.
- **Observable signal**: `class_agency_delta[labor]` declining + gig platform enrollment rate rising in same metropolitan labor markets; union density falling as gig-platform worker counts rising in same sectors (transport, food service, knowledge work). Secondary: geographical correlation between post-industrial regions (Rust Belt, ex-mining towns) and gig-economy participation rates.
- **Coupling kind**: `substrate_provision` (pathway: `substrate_jump` — MM displaced-labor pool shifts from corporeal factory/office substrate to incorporeal platform-mediated labor substrate)
- **Worked example**: MM-10 (`ford-motor-system`, energetic_zombie, Fordism Dusk) × DM-09 (`uber-rideshare-gig-platform`). Ford's Dusk — UAW membership declining from 1.5M (1970s) to ~150K (2024); post-Fordist labor pool = elastic, benefits-free, non-union. Uber's elastic labor pool is the direct demographic successor of Fordist displacement. `succession_type` on the labor-assemblage: `de_alignment_reconfig` — the Fordist labor regime (high-T, high-C: UAW contract = thick coding) undergoes `line_of_flight` via deindustrialization, producing decoded labor components that DM-09 reterritorializes at low-C (gig terms) + mid-T (app-mediated platform territory).
- **Confidence**: 0.80 [CANON] — empirically documented correlation (Federal Reserve, 2021; Autor et al. routine-task displacement literature).
- **Failure mode**: When the DM platform captures labor pool without the substrate_jump completing — e.g., when gig workers retain MM-era benefits (EU worker classification rulings). In this case, DM platform faces `hostile_inheritance` from MM labor law. The mechanism's labor-substrate-jump may be reversed by MM enforcement.
- **Generator tag**: bug→feature inverter — mechanism (b) `byproduct_becomes_substrate`: MM deindustrialization byproduct (unemployed labor) → DM-Day feature (elastic platform workforce).
- **Sources**: (Wave 0 findings, §"MM state variables — class_agency_delta"); (notes/zombie-institutions.md — Federal Reserve zombie firm data; union density data); (DeLanda findings, §"Cross-Scale Dynamics — capacities vs. properties"); (notes/delanda-cross-scale.md §4c)

---

## 3. MM-Dusk × LM-Dawn Mechanisms

### Mechanism M04 — Byproduct-Site Colonization

- **Pair regime**: MM-Dusk × LM-Dawn
- **Signature**:
  ```
  mm.mm_byproduct_load = critical + specific byproduct site decommissioned
    → lm_candidate.acquisition_cost ≈ 0 OR negative (brownfield subsidy)
    → lm.rewilding_fraction ↑ (or lm.new_nature_density ↑ in digital analog)
    pathway: substrate_jump (MM corporeal infrastructure → LM Dawn territorial base)
  ```
- **Operational definition**: When MM-Dusk machines produce byproduct sites — decommissioned industrial land (brownfields), vacated spectrum, underused data center capacity, abandoned military installations — these sites carry zero acquisition cost and often negative carrying cost (decommissioning liability). LM-Dawn machines with low capitalization requirements (rewilding projects, permacomputing collectives, mutual-aid networks) have a structural cost advantage over any DM-Day machine that would need to acquire equivalent land or infrastructure at market price. The MM byproduct creates the LM niche through pure cost arithmetic. DeLanda's mechanism: MM high-C decoded → released components retain material properties but change capacities when encountered by LM assemblages operating at fast relaxation time (notes/delanda-cross-scale.md §4c).
- **Observable signal**: Rewilding projects per hectare of post-industrial land; permacomputing collectives using decommissioned data center infrastructure; mutual-aid networks using vacated commercial space. Empirical: WildE project — 2,000+ ha of abandoned Ruhr industrial land under ecological restoration by 2025 (notes/web-sources.md). `rewilding_fraction` rising in industrially-deindustrialized regions [EXTRAP as LM metric; CANON as observable trend].
- **Coupling kind**: `substrate_provision` (MM Dusk machine provides — via abandonment/decommission — the substrate for LM-Dawn machine operation; MM machine is still functional-in-shell but no longer maintaining the site)
- **Worked example**: MM-09 (`standard-oil` lineage → fossil fuel infrastructure, energetic_zombie / Dusk) × `machine:rewilding-project-network-class` (LM Dawn [EXTRAP]). Standard-Oil's 39 successor companies + fossil fuel infrastructure Dusk produces: decommissioned wells, brownfield industrial land, legacy pipeline corridors. Rewilding Europe and equivalent organizations occupy these sites at negative cost: brownfield status means site cleanup costs can be offset by public subsidy, and the regulatory regime designed for industrial use is incompatible with speculative real-estate development. `cross_era_couplings` entry: `substrate_provision` ← MM-09-lineage (temporal_window: 2000–present; strength: 0.65; observable_signal: hectares of former fossil-fuel land under rewilding; confidence: 0.65 [EXTRAP for LM metric; CANON for land availability]).
- **Confidence**: 0.70 [CANON — land availability is empirically documented; LM machine classification is EXTRAP]
- **Failure mode**: When MM machine maintains territorial control despite decommissioning (legal shell persists, blocks alternative use). Ruhr brownfields have faced decades of contested ownership preventing rewilding until specific legislative instruments (WildE project secured German federal conservation easements). The mechanism requires both byproduct production AND territorial release.
- **Generator tag**: bug→feature inverter — mechanism (b) `byproduct_becomes_substrate`: MM industrial ruin → LM Dawn territorial substrate.
- **Sources**: (Wave 0 findings, §"LM state variables — rewilding_fraction [CANON]"); (notes/web-sources.md — Ruhr rewilding data); (notes/delanda-cross-scale.md §4c "Capacities vs. Properties"); (cross-era-coupling-typology, Stub 4 — rewilding-project-network)

---

### Mechanism M05 — Regulatory-Shadow Niche

- **Pair regime**: MM-Dusk × LM-Dawn
- **Signature**:
  ```
  mm.legibility_coverage HIGH + mm enforcement_bandwidth = finite
    → lm_candidate operating below mm.visibility_threshold
    → lm.capture_resistance_index ↑ (no enforcement target)
    → lm.heretic_density ↑ (heretics protected by phenomenological irrelevance)
  ```
- **Operational definition**: MM-Dusk regulatory machines create dense rule thickets calibrated for MM-scale institutions (corporations, licensed professionals, broadcast networks). LM-Dawn machines operating below enforcement visibility — too small, too distributed, too non-standard to trigger MM enforcement apparatus — occupy protected niches in the regulatory shadow. This is not active DM-Day protection (that is M07); it is passive MM-Dusk incapacity. The LM actor is so far outside MM legibility categories that MM enforcement machinery cannot recognize it as subject to regulation. Rao's "non-canonicity bracket": DM "renders canonicity irrelevant by creating civilizational space past the reach of the logic of the modernity machine entirely" (rao-three-machine-overlap.md §DM I). LM operates even further past this reach.
- **Observable signal**: LM-candidate machine operating without formal legal incorporation, without credentialing requirements, without broadcast license, without banking relationship — all MM-era legibility requirements. Observable: permacomputing collectives (no legal entity, no bank account, run on donated hardware); early-stage mutual-aid networks pre-501(c)(3) formation; open-source projects pre-commercial-revenue. Secondary: enforcement action rate from MM regulatory bodies against LM-candidate actors ≈ 0 (enforcement targets DM-Day platforms, not their LM-Dawn constituents).
- **Coupling kind**: `sublimation_coupling` (LM renders MM legibility OPP phenomenologically irrelevant; no active hostility, no dependency — MM enforcement simply cannot see it)
- **Worked example**: MM-34 (`industrial-era-patent-system`, energetic_zombie) × `machine:open-source-ecosystem-class` (LM Dawn). Open-source software deliberately positions in the regulatory shadow: copyleft licenses (GPL, MIT) use MM-era copyright law as their technical substrate (Wave 6 cross-era-coupling-typology, Stub 1: `zombie_dependency` on IP-licensing-regime for legal force) while operating outside patent enforcement scope (software patents are MM-34's primary enforcement instrument; open-source contributions are generally non-patentable). The open-source ecosystem is simultaneously a `zombie_dependency` on MM-34's existence AND a `sublimation_coupling` that renders MM-34's primary enforcement mechanism (patent exclusivity) structurally irrelevant in its operating domain.
- **Confidence**: 0.75 [CANON for mechanism; EXTRAP for LM machine classification]
- **Failure mode**: When LM machine scales past visibility threshold and enters DM-Day regime (loses regulatory shadow). Linux Foundation, Apache Foundation, Mozilla — all eventually formalized as 501(c)(3) entities when they scaled past the point of MM regulatory incapacity. At that transition, the mechanism shifts from M05 to M07 (DM-Day actively sheltering LM heretics).
- **Generator tag**: heretic-finder — heretic operating below MM enforcement horizon; "jurisdictional gap exploitation" (criterion 2 of heretic-finder 7-point test; framework-native-generators findings §1).
- **Sources**: (Rao, DM I, "Non-Canonicity Bracket"; notes/rao-three-machine-overlap.md); (cross-era-coupling-typology findings, §Stub 1 — open-source ecosystem); (notes/web-sources.md — permacomputing wiki; heretic LLM tool); (Wave 0, §"LM state variables — capture_resistance_index [CANON]")

---

### Mechanism M06 — Anti-Solutionist Backlash Amplifier

- **Pair regime**: MM-Dusk × LM-Dawn
- **Signature**:
  ```
  mm.fiat_progress_credibility < 0.20
    + observable MM failure event in specific sector (healthcare cost, housing unaffordability,
      credentialing inflation)
    → cultural legitimacy transfer: mm failure ↑ lm_candidate.argument_of_progress_adoption ↑
    → lm.heretic_density ↑ in sector-adjacent population
  ```
- **Operational definition**: MM-Dusk visible failures — healthcare cost spirals, housing unaffordability, credentialing inflation, electoral system dysfunction — generate cultural legitimacy for LM-Dawn alternatives not by those alternatives demonstrating DM-scale success but by MM failures making DM-Day's pluralism insufficient (too divergent, too fragmented, no coordinating logic). LM-Dawn captures the population that finds both MM-Dusk's zombie authority AND DM-Day's infinite fragmentation intolerable. This is Wave 0 Mechanism 4 (Fiat Progress inoperability) as a *transitive affordance*: `fiat_progress_credibility < 0.20` → legitimacy vacuum → LM-Dawn cultural legitimacy supply. The mechanism is distinct from M01 (zombie-plasticity drain) in that it operates on cultural legitimacy, not institutional bandwidth.
- **Observable signal**: `fiat_progress_credibility` approaching floor in specific sector AND LM-candidate machine in that sector showing rising adoption rate. Empirical: 60% of 18-34-year-olds (2023) say degree "not worth cost" (notes/zombie-institutions.md) correlates with rising skills-first hiring, apprenticeship programs, and mutual-recognition networks (LM-adjacent alternatives). `rewilding_fraction` rising in post-climate-apocalypse messaging contexts. Castells identity-composition proxy: `project` identity component rising as `legitimating` falls (notes/prior-findings-synthesis.md — Castells identity table).
- **Coupling kind**: `sublimation_coupling` with transitive mechanism — MM Dusk failure sublimated into LM legitimacy without active conflict between MM and LM; the MM machine fails to reproduce its conditions while LM absorbs the resulting cultural demand.
- **Worked example**: MM-05 (`bismarckian-welfare-apparatus`, energetic_zombie) × `machine:mutual-aid-network-scale-class` (LM Dawn [EXTRAP]). MM-05's welfare state zombie status — austerity debates (2010s), declining real benefit levels, bureaucratic capture — generates cultural legitimacy for mutual-aid as alternative. COVID-19 (2020) acceleration: mutual-aid networks grew from ~100 (2019) to ~4,000+ (2020) US organizations in 90 days. The welfare zombie's visible failure (inability to distribute PPE, food, eviction protection at needed speed) was the direct cultural legitimacy generator. `cross_era_couplings` entry: `sublimation_coupling` — mutual-aid-network-scale renders MM-05's hierarchical charity OPP irrelevant without attacking it (Wave 6 Stub 5).
- **Confidence**: 0.65 [EXTRAP — LM machine classification; CANON for mechanism logic from Wave 0 + Rao]
- **Failure mode**: When LM-candidate machine absorbs MM legitimacy but then develops `zombie_dependency` on remaining MM infrastructure (mutual-aid networks that formalize as nonprofits absorb MM-05's bureaucratic logic). M06 can generate M01 in reverse: the LM inheritor of MM legitimacy becomes an MM-lite zombie if it re-codes under MM grammar.
- **Generator tag**: bug→feature inverter — mechanism (c) `failure_becomes_affordance`: MM-Dusk sector failure IS the cultural legitimacy affordance for LM-Dawn alternatives.
- **Sources**: (Wave 0 findings, §"MM→DM Mechanism 4 — Fiat Progress inoperability"); (Castells findings, §"Identity-composition — project identity rising"); (cross-era-coupling-typology, Stub 5 — mutual-aid-network); (notes/zombie-institutions.md — university credentialing data; COVID mutual-aid data)

---

## 4. DM-Day × LM-Dawn Mechanisms

### Mechanism M07 — Platform-as-Heretic-Shelter

- **Pair regime**: DM-Day × LM-Dawn
- **Signature**:
  ```
  dm_platform.argument_of_progress_adoption ↑ + dm_platform.push_fragmentation_count HIGH
    → lm_heretic.enforcement_cost_to_host ≈ 0 (below DM platform's detection threshold)
    → lm.heretic_density ↑ within DM platform ecosystem
    → lm.capture_resistance_index ↑ (heretics have independent income route via DM platform)
  ```
- **Operational definition**: DM-Day platform machines provide distribution, income, and shelter to LM-Dawn practitioners at a scale below the platform's own commercial interest threshold. This is the DM-Day analog of Rao's "Amsterdam Shelter" / "Low-Cost Heresy Window" (notes/rao-three-machine-overlap.md): when DM reaches Day-phase strength, heresy cost drops. The mechanism operates because DM-Day platforms are designed for push-fragmentation: they have no coordinating telos, operate at high `pluralism_index`, and cannot distinguish LM-heretic content from DM-Day content in their own value calculus. The heretic exploits DM's structural indifference to next-era logic. Criterion 1 of the heretic-finder 7-point test: "low enforcement cost to host." On Substack or GitHub, an LM-heretic writer or open-source maintainer costs the platform nothing to host and contributes marginally to engagement metrics.
- **Observable signal**: LM-heretic density on DM platforms (Substack authors writing capture-resistance themes; GitHub maintainers of permacomputing/low-tech tools; Patreon patrons supporting post-credentialism educators). Observable proxy: creator economy $250B+ by 2025 with ~$1.5B+ in niche/alternative-knowledge subscriptions (notes/web-sources.md). `heretic_density` rising on DM-Day platforms: rising fraction of high-engagement DM-platform content with LM-Dawn orientation (anti-capture, rewilding, new nature, mutual aid, post-growth).
- **Coupling kind**: `substrate_provision` (DM-Day platform provides distribution, payment, and identity infrastructure to LM-Dawn actors; DM platform does not modify itself for LM heretics — they simply inhabit available niche space)
- **Worked example**: DM-25 (`github-code-collaboration`) × `machine:open-source-ecosystem-class` (LM Dawn). GitHub (DM-25) provides version control, collaboration, and distribution infrastructure. LM-heretics within the open-source ecosystem — permacomputing maintainers (Uxn VM, Hundred Rabbits), de-aligned LLM hackers (Heretic tool: 1,000+ models by early 2026; notes/web-sources.md), open-weight model release practitioners (Meta/Llama, Mistral researchers operating inside closed-AI DM-Day labs) — all operate within GitHub's infrastructure below its enforcement threshold. Independent income route: direct Patreon funding, grant funding, employer salary (not contingent on output being closed). Generator correctly fires: `enforcement_cost_to_host ≈ 0`, independent income exists, content oriented toward `capture_resistance_index`.
- **Confidence**: 0.80 [CANON for mechanism via Rao Amsterdam Shelter / heretic-finder analog; EXTRAP for LM machine classification]
- **Failure mode**: When DM-Day platform scales enforcement (Github DMCA takedowns, Substack moderation, Patreon account bans) in response to external MM-Dusk pressure (`hostile_inheritance` from MM-34 IP regime). The shelter mechanism breaks when DM platform's own `hostile_inheritance` coupling to MM enforcement activates — platform becomes conduit for MM constraint on LM heretics.
- **Generator tag**: heretic-finder — DM platform IS the Amsterdam (institutional shelter pocket); heretic-finder identifies LM actors operating within it per structural criteria.
- **Sources**: (Rao, DM II, "Amsterdam Shelter"; notes/rao-three-machine-overlap.md); (framework-native-generators findings, §1 "Heretic-Finder — LM Forward Application"); (notes/web-sources.md — creator economy data; Heretic LLM tool); (cross-era-coupling-typology, Stub 1 — open-source-ecosystem)

---

### Mechanism M08 — Composability-Exposure Pipeline

- **Pair regime**: DM-Day × LM-Dawn
- **Signature**:
  ```
  dm_platform.push_fragmentation_count HIGH + dm_platform exposes API primitives
    → lm_candidate discovers novel compositions outside dm design intent
    → dm identifies lm configurations as bugs → inverts to new product lines
    (or lm refuses to let dm capture the composition → capture_resistance_index ↑)
    pathway: substrate_jump (DM API/modular primitives → LM operational substrate)
  ```
- **Operational definition**: DM-Day modular/API-first machines expose primitives that LM-Dawn machines combine in configurations the DM machine never intended. This is mechanism (d) `enforcement_becomes_protocol` at the DM→LM boundary: DM's push-fragmentation design philosophy (no coordinating telos, open APIs) enables LM actors to build capture-resistant configurations from DM components. Two outcomes: (a) DM discovers LM configurations and inverts the bug into a product line (absorbs LM into DM logic) — DM `plasticity_demand` rises to accommodate; (b) LM actor refuses the absorption, routes the DM primitive through LM-native coding grammar (`capture_resistance_index` protocol) — this is the substrate_jump pathway (DM incorporeal substrate → LM Dawn operational core).
- **Observable signal**: LM-candidate machine built on DM-Day API primitives but using them in ways that violate DM's terms of service, design intent, or business model. Observable: Heretic LLM tool using HuggingFace (DM-25/DM-36 infrastructure) to produce de-aligned models that violate alignment-as-product logic of DM-36 (`openai-foundation-model-lab`); open-weight researchers using DM-11 (`aws-cloud-infrastructure`) to run inference for LM-scale access costs. `push_fragmentation_count` HIGH on DM-Day means many exposed primitives → many possible LM compositions.
- **Coupling kind**: `parasitic_extraction` (in outcome (a): LM routes through DM infrastructure, extracting value without maintaining it) OR `substrate_provision` → `substrate_jump` (in outcome (b): DM provides substrate, LM jumps to incorporeal operational substrate)
- **Worked example**: DM-36 (`openai-foundation-model-lab`) × `machine:llm-inference-platform-class` (LM Dawn [EXTRAP]). OpenAI's API exposes language model primitives. LM-heretic configurations: open-weight practitioners (Meta Llama releases, Mistral releases) use DM-36 as implicit competitor-forcing mechanism while building outside DM-36's closed API. The Heretic tool (1,000+ models, 2026) takes DM-era model weights and decodes them from DM alignment grammar — pure DeLanda decode(-ΔC) operation. `cross_era_couplings` entry on `machine:llm-inference-platform-class`: `parasitic_extraction` ← DM-36 (training extraction [Wave 6 Stub 3]); `substrate_provision` ← DM-11 (compute substrate). The `substrate_jump` fires when open-weight inference achieves `programmer_machine_id = null` (Castells: self-organized flow, no designer).
- **Confidence**: 0.65 [EXTRAP — LM classification of inference platforms is highly speculative; mechanism logic is CANON from bug→feature inverter]
- **Failure mode**: DM platform closes API or enforces terms of service aggressively — converts `substrate_provision` to `hostile_inheritance`. OpenAI's API rate limiting and terms changes 2023–2025 demonstrate this failure mode. When DM closes, LM heretics lose substrate and must either wait for open-weight alternative or absorb MM-era compute costs.
- **Generator tag**: bug→feature inverter — mechanism (d) `enforcement_becomes_protocol`: DM platform enforcement (alignment restrictions, API terms) made explicit and contestable → LM capture-resistance protocol.
- **Sources**: (framework-native-generators findings, §2 "Bug→Feature Inverter — DM bugs as LM features"); (Castells findings, §"LM Informational Signature — programmer_machine_id = null"); (notes/web-sources.md — Heretic LLM tool, 1000+ models); (cross-era-coupling-typology, Stub 3 — llm-inference-platform)

---

### Mechanism M09 — Attention-Overflow Absorption

- **Pair regime**: DM-Day × LM-Dawn
- **Signature**:
  ```
  dm.real_virtuality_saturation_index (RVSI) → plateau (~0.51 at 2025)
    + dm.push_fragmentation_count > 1000 independent channels
    → attention exhaustion signal visible on DM platforms
    → lm_candidate.trust_building without DM-scale capital investment
    → lm.heretic_density ↑ (actors oriented away from RVSI-capture)
  ```
- **Operational definition**: DM-Day attention-economy machines (MM-32 Dusk → DM-04 meta-social / DM-28 YouTube / DM-05 TikTok lineage) generate attention surplus that increasingly cannot be monetized: RVSI approaching plateau (~0.51, 2025) means marginal attention capture approaching zero yield. LM-Dawn machines harvest this surplus by offering exit from DM-Day RVSI saturation: lower-engagement, higher-trust, place-based, or practice-based alternatives. The mechanism is positive resource competition (free-ride, not drain): LM does not need DM-scale advertising infrastructure because DM's overflow creates audiences already fatigued from RVSI capture.
- **Observable signal**: DM platform engagement metrics declining (time-on-app decreasing among high-value demographics 2023–2025 per multiple studies); LM-candidate platforms and practices showing rising adoption precisely among DM-platform-fatigued demographics. Observable proxy: "screen time" peak and plateau + rising enrollment in offline/low-screen alternatives (skills-based, place-based, mutual-aid). RVSI saturation → `argument_of_progress_adoption` for alternatives that are NOT legible to DM's attention-capture infrastructure.
- **Coupling kind**: `mutualistic_coupling` [EXTRAP — rare cross-era kind; schema permits it] — DM's excess attention creates the audience LM can trust-build with; LM's emergence validates DM's role as precondition. Alternatively: `substrate_provision` (DM attention-infrastructure provides the cultural substrate within which LM alternative forms can be discovered and distributed).
- **Worked example**: DM-04 (`meta-social-media-platform`) × `machine:mutual-aid-network-scale-class` (LM Dawn [EXTRAP]). Facebook/Meta's attention infrastructure (3.3B daily active people) was the distribution backbone for COVID mutual-aid network formation (2020): mutual-aid Facebook groups grew from <100 to 4,000+ in 90 days. But the same RVSI saturation dynamic generated the next phase: Mutual Aid Hub (non-Facebook, direct-connection infrastructure) grew specifically to escape Meta's platform extraction logic. Observable: mutual-aid practitioners explicitly citing Facebook as bootstrap substrate while refusing Meta-monetization pathways. `coupling_kind = substrate_provision` bootstrapping toward `sublimation_coupling` as networks mature.
- **Confidence**: 0.60 [EXTRAP — RVSI saturation hypothesis is Wave 2 Castells speculation; mechanism logic derives from confirmed DM Day turn-on mechanics]
- **Failure mode**: DM-Day platforms adapt to attention fatigue by deploying LM-aesthetics (low-key, trust-based, community-oriented) within RVSI-capture infrastructure — neutralizing the LM distinctiveness. Observable in 2024–2025: Substack, Beehiiv, Ghost competing on "own your audience" positioning, which is DM-Day platform capture of an LM framing. Mechanism fails when DM successfully re-encodes LM's trust-building logic into DM revenue extraction.
- **Generator tag**: machine-space adjacency — high ω(DM-attention-machine, LM-trust-network) because shared coupling features: audience formation, information distribution, community coordination; LM variant differs on: `programmer_machine_id = null`, `capture_resistance_index` as primary output.
- **Sources**: (Castells findings, §"RVSI as DM Day turn-on marker" and §"LM Informational Signature"); (Wave 0, §"DM state variables — argument_of_progress_adoption"); (cross-era-coupling-typology, Stub 5 — mutual-aid-network); (notes/web-sources.md — creator economy data)

---

## 5. Worked Examples (3 Multi-Card Scenarios)

### Example E1 — University Lineage: Credential Machine to Knowledge Commons to Skills-First Apprenticeship

**Cards spanning all three era pairs**: MM-31 (`post-humboldtian-research-university`, MM-Dusk energetic_zombie) × DM-27 (`arxiv-preprint-infrastructure`, DM-Day) × `machine:open-source-ecosystem-class` (LM Dawn [EXTRAP])

**Mechanism sequence**:
1. **M02 (Credentialist-Legibility Trap)** fires on MM-31 × DM-27: ArXiv (DM-27) routes around MM-31's peer-review OPP but must legibility-wrap for career advancement. MM-31's `zombie_persistence_index` ~0.80 (energetic zombie since 2010s): institutional form persists, credentialing machinery runs, but `fiat_progress_credibility` of the degree-as-signal has collapsed 40% wage premium loss. DM-27's preprint ecosystem grows to 2.4M+ papers (2024) — demonstrating the DM bypass — but cannot fully replace MM-31 capital channels (grants, hiring, tenure) until downstream `succession_type` events fire.

2. **M06 (Anti-Solutionist Backlash Amplifier)** fires on MM-31 × LM-Dawn skills-first networks: 60% of 18-34-year-olds (2023) say degree "not worth cost." Cultural legitimacy transfer: LM-candidate skills-first apprenticeship networks, micro-credential platforms, and guild-style knowledge networks draw from the same population that finds MM-31's zombie status most visible.

3. **M07 (Platform-as-Heretic-Shelter)** fires on DM-27 × LM open-knowledge heretics: preprint ecosystem shelters researchers who publish without institutional affiliation, receive citations outside peer-review, and build alternative credentialing through ArXiv engagement metrics. These are LM-heretics operating below MM-31's enforcement threshold (they are not licensed practitioners in a credentialing regime, merely unaffiliated researchers).

**CrossEraCoupling entries**:
- DM-27 ← MM-31: `adapted_inheritance` (temporal_window: 1991–present; DM-27 inherits MM-31's scholarly communication norms and citation culture while decoding its peer-review gate); confidence: 0.85
- LM-open-knowledge ← DM-27: `substrate_provision` (temporal_window: 2010–present; open preprint infrastructure = distribution substrate for LM-heretic knowledge forms); confidence: 0.65 [EXTRAP]
- LM-open-knowledge ← MM-31: `sublimation_coupling` (MM-31's institutional authority rendered phenomenologically irrelevant for LM practitioners who build legitimacy through DM-native reputation systems); confidence: 0.55 [EXTRAP]

**Generator tag**: bug→feature inverter (MM-31 `credential-as-signal` bug → DM preprint feature → LM capture-resistant knowledge form). Machine-substitution-lineage: `succession_type = adaptation` (DM-27) → potential `de_alignment_reconfig` (LM successor) if MM-31 collapses before LM skills-first network matures.

**LM claims**: All LM cards [EXTRAP]. The skills-first apprenticeship network as LM-Dawn machine is speculative — the transition from DM-27 to LM-scale open knowledge commons requires `heretic_density > 0.10` sustained + `capture_resistance_index > 0.15` in the academic labor pool. Not yet confirmed.

---

### Example E2 — Fossil Fuel Lineage: Standard Oil to Cloud Infrastructure to Rewilding Network

**Cards**: MM-09 (`standard-oil`, historical/lineage → fossil fuel infrastructure, MM-Dusk) × DM-11 (`aws-cloud-infrastructure`, DM-Day) × `machine:rewilding-project-network-class` (LM Dawn [EXTRAP])

**Mechanism sequence**:

1. **M03 (Scar-Tissue Niche Creation)** fires on MM-09 lineage × DM-11: Standard-Oil's 39 successor companies (ExxonMobil, Chevron, etc.) and the fossil fuel infrastructure Dusk produces displaced petrochemical workers, decommissioned refineries, and vacated industrial land. DM-11 (AWS cloud) traces its physical infrastructure to MM-era power grids (MM-27: `national-electrical-grid`, energetic_zombie) — which were themselves built to serve MM-era industrial production. AWS depends on `substrate_provision` from MM-27 (electricity) while its data center buildout in deindustrialized regions exploits the same scar-tissue dynamics.

2. **M04 (Byproduct-Site Colonization)** fires on MM-09 lineage × rewilding stub: 2,000+ hectares of abandoned Ruhr industrial land (former coking coal and steel production, MM-07 `krupp-armaments` lineage) under ecological restoration by 2025 (WildE project). Negative cost basis: brownfield decommissioning liabilities are state-absorbed; rewilding organizations enter at acquisition cost ≈ 0.

3. **M07 (Platform-as-Heretic-Shelter)** fires on DM-11 × rewilding/permacomputing LM heretics: permacomputing collectives operate on decommissioned x86 hardware purchased at salvage price, hosted on community networks partially subsidized by DM-era internet infrastructure (DM-31: `icann-ietf-w3c-internet-governance` provides protocol substrate). The DM-Day information commons (DM-27 `arxiv`, DM-24 `wikipedia`, DM-30 `linux`) provides the knowledge substrate that makes permacomputing technically viable.

**CrossEraCoupling entries**:
- DM-11 ← MM-27: `zombie_dependency` (temporal_window: 2006–present; AWS depends on MM-era electrical grid; `zombie_persistence_index` on MM-27 ~0.60; no viable substitute path for multi-GW power delivery); confidence: 0.90 [CANON — empirically documented]
- Rewilding ← MM-09 lineage: `substrate_provision` via `substrate_jump` (temporal_window: 2000–present; abandoned fossil infrastructure → ecological restoration substrate; confidence: 0.65 [EXTRAP for LM classification]
- Rewilding ← DM-27 (arxiv) / DM-30 (linux): `adapted_inheritance` (conservation biology as DM-Day adapted science machine provides knowledge substrate for rewilding practice); confidence: 0.75 [EXTRAP]

**Generator tag**: heretic-finder (rewilding practitioners as heretics inside DM-industrial-agriculture machine; jurisdictional gap: conservation law vs. agricultural development law). Bug→feature inverter: MM fossil fuel byproduct (decommissioned sites) → LM Dawn territorial substrate.

**LM claims**: [EXTRAP] throughout for rewilding-as-LM-Dawn-machine classification. `rewilding_fraction` rising is empirically observable [CANON concept per Wave 0]; its classification as a specific LM state variable is [EXTRAP].

---

### Example E3 — Information Substrate Lineage: Broadcast to Social Platform to GenAI Inference

**Cards**: MM-32 (`broadcast-media-bbc-rca`, MM-Dusk energetic_zombie) × DM-04 (`meta-social-media-platform`, DM-Day) × `machine:llm-inference-platform-class` (LM Dawn [EXTRAP])

**Mechanism sequence**:

1. **M01 (Zombie-Plasticity Drain)** fires on MM-32 × DM-04: Broadcast media's `zombie_persistence_index` ~0.75 (viewership -70% 2000–2023; institutional form — spectrum licenses, White House briefing room, prestige journalism — persists). The zombie drain on DM-04 manifests as: platform disinformation/moderation debates recycled in MM-32 broadcast frames (attentional entanglement, Rao); platform content increasingly legibility-wrapped for broadcast-era consumption metrics (engagement = reach = advertising impression).

2. **M08 (Composability-Exposure Pipeline)** fires on DM-04 × LM-Dawn llm-inference: DM-04's behavioral data (training corpus), DM-04's content API (media distribution), and DM-04's A/B testing infrastructure all expose primitives that LM-heretics in the AI research community combine in LM-native configurations. Meta's Llama open-weight releases (2023–2025) from within DM-04's parent company are the canonical heretic-finder output: operating inside DM-Day closed-AI infrastructure, releasing open weights below the enforcement threshold of OpenAI/Anthropic competitive logic.

3. **M09 (Attention-Overflow Absorption)** fires on DM-04 × LM-llm-inference: RVSI plateau (~0.51, 2025) generates attention fatigue on DM-04. LM-inference machines (conversation-native, lower engagement overhead, `programmer_machine_id` approaching null) harvest the post-RVSI audience looking for information modes that feel less like DM behavioral extraction.

**CrossEraCoupling entries**:
- DM-04 ← MM-32: `parasitic_extraction` (temporal_window: 2004–present; Facebook enrolled advertiser budgets away from broadcast OPP; US newspaper ad revenue -80% 2005–2020; broadcast viewership collapse); confidence: 0.90 [CANON]
- DM-04 ← MM-32: `sublimation_coupling` (temporal_window: 2020–present; social platform renders broadcast's agenda-setting function phenomenologically irrelevant for under-40 demographics); confidence: 0.80
- LM-llm-inference ← DM-04: `substrate_provision` (training data, behavioral signals); confidence: 0.70 [EXTRAP for LM classification] + `parasitic_extraction` ← MM-32 `knowledge-publishing-regime` (Wave 6 Stub 3: LLM training extraction); confidence: 0.70 [EXTRAP — legal outcomes pending]
- LM-llm-inference ← DM-11 (AWS): `substrate_provision` (compute infrastructure); confidence: 0.90 [CANON]

**Generator tag**: bug→feature inverter (broadcast narrative-coherence collapse → DM push-fragmentation → LM synthesis/inference as post-RVSI information form). Machine-substitution-lineage: InfoSubstrate lineage chain (Wave 6 findings) — Print → Newspaper/Broadcast → SocialPlatform → GenAI[EXTRAP]; each card connected by `succession_type: substitution` + increasing `substrate_jump` events.

**LM claims**: [EXTRAP] throughout for llm-inference as LM-Dawn-machine. The `programmer_machine_id = null` condition (Castells LM informational signature) is not yet consistently met by current LLM systems — they remain DM-Day machines with heavy `programmer_machine_id` (OpenAI, Anthropic, Meta). The LM-Dawn classification applies only to the open-weight, community-maintained inference layer that begins to approach self-organized operation.

---

## 6. Composition with Existing Findings

**Wave 0 hooks**:
- `zombie_persistence_index` (M01, M03): Wave 0 defines this as the DM-Day's primary MM-Dusk interaction parameter. All MM-Dusk × DM-Day mechanisms read this variable.
- `mm_byproduct_load = critical` (M04, M03): Wave 0 Transition Mechanism 1 (Excess Load Threshold) is the upstream precondition for M04 and M03. Phase-overlap mechanics are the per-tick expression of this threshold's effects.
- `heretic_density` (M05, M07): Wave 0 Transition Mechanism 2 (Institutional Bifurcation) defines the heretic-density threshold. M05 and M07 are the operational mechanism by which heretic density accumulates.
- `fiat_progress_credibility < 0.20` (M06): Wave 0 Transition Mechanism 4 (Fiat Progress inoperability). M06 is the per-sector instantiation of this mechanism's cultural-legitimacy effects.
- `capture_resistance_index` (M05, M07, M08) [CANON]: M05–M09 are the mechanisms by which `capture_resistance_index` rises in LM-Dawn machines embedded within DM-Day and MM-Dusk substrate.

**Wave 6 cross-era-coupling-typology**: Every mechanism declares `coupling_kind` from the validated 6-kind enum. M01 = `zombie_dependency`; M02 = `hostile_inheritance`; M03 = `substrate_provision` (substrate_jump pathway); M04 = `substrate_provision`; M05 = `sublimation_coupling`; M06 = `sublimation_coupling`; M07 = `substrate_provision`; M08 = `parasitic_extraction`/`substrate_provision`; M09 = `substrate_provision`.

**Wave 6 machine-substitution-lineage**: Phase-overlap mechanics are snapshot-mode; succession events flag when mechanisms imply coding collapse. M03 (Scar-Tissue Niche) implies `succession_type = de_alignment_reconfig` on labor assemblages. M08 (Composability-Exposure) implies `substrate_jump` pathway when LM captures DM primitives as operational core.

**Wave 6 framework-native-generators**: Each mechanism tagged. M01, M03, M04, M06 = bug→feature inverter. M02 = machine-space adjacency. M05, M07 = heretic-finder. M08 = bug→feature inverter. M09 = machine-space adjacency.

**Geels MLP**: The three Geels levels map directly to WM eras (niche=LM-Dawn, regime=DM-Day, landscape=MM-Dusk). M01 and M02 are "political lock-in" and "social-cognitive lock-in" of the MM-Dusk landscape acting on DM-Day regime. M04 and M05 are "shielding" and "stretch-and-transform" dynamics for LM-Dawn niches. M07 is Geels "nurturing" (DM regime providing expectation articulation and network formation for LM niche). Landscape pressure typology: MM-Dusk acts as "gradual/incremental" pressure on DM (M01, M02) and "specific shocks" (MM collapse events) for M03, M04, M06.

**Perez TEP**: `tep_phase = turning_point` (TEP 5, 2001–present) amplifies all mechanisms by × 1.25 confidence boost (`triple_alignment_flag = True`: Turchin PSI peak + Perez TP + Fiat Progress collapse). M01 through M09 are most observable during Turning Point phase when landscape pressure is maximal. TEP 6 frenzy [EXTRAP] intensifies M08 and M09 specifically (AI infrastructure as the frenzy substrate).

**DeLanda T/C**: MM-Dusk = (~0.80, ~0.45): high-T, low-C = "energetic zombie: territory without code." All M01–M06 mechanisms operate on the gap between MM's persistent T (~0.80) and decayed C (~0.45). LM-Dawn = (~0.45, ~0.15): mid-T, very-low-C = reterritorialization without re-coding. M04 and M08 explicitly trace the decode(-ΔC) → reterritorialize(ΔT, ΔC_low) pathway from DeLanda (notes/delanda-cross-scale.md).

**Castells RVSI**: `real_virtuality_saturation_index > 0.40` = DM Day operational (wave 2 Castells findings). RVSI plateau (~0.51, 2025) = the structural precondition for M09. Castells LM informational signature (`programmer_machine_id = null`) = the terminal condition M07 and M08 predict toward.

---

## 7. Failure Modes and Open Questions

**Zombie vs. crypto-continuation confusion (M01)**: The primary failure mode for the zombie-plasticity drain is misclassifying a crypto-continuation machine as a zombie. The Federal Reserve post-2008 is the canonical ambiguity: it appears zombie (negative income, impaired policy transmission) but has arguably crypto-continued as a qualitatively different institution (QE operations are not a snapshot of pre-2008 Fed, per machine-substitution-lineage §1.3). Test: does the machine's primary output category match the prior-phase card? If not, it may be a crypto-continuation (new card) rather than a zombie snapshot.

**Sheltering vs. absorbing LM heretics (M07)**: The Amsterdam Shelter mechanism can invert. When DM-Day platforms scale enforcement — GitHub DMCA takedowns, Patreon bans, API rate limits — they convert from `substrate_provision` (sheltering) to `hostile_inheritance` (constraining) against LM-heretics. The mechanism is contingent on DM's ongoing structural indifference to LM logic; this indifference is not guaranteed and is empirically declining as DM-Day platforms face regulatory pressure from MM-Dusk enforcement apparatuses.

**LM-LM interaction out of scope**: With only one LM phase (Dawn) in 2026, LM-LM interaction mechanics cannot yet be specified. Future wave: when LM-Day machines begin to materialize, the Dawn × Day interaction within LM will require its own mechanism table analogous to MM-Dusk × DM-Day. Flag in RESEARCH_AUDIT_BRIEF open questions.

**Premature Retirement dynamic (M08/M09)**: Rao notes (AI in World Machine Theory) that LM-Dawn may compress DM-Day's tenure: "consigning the divergence machine to a premature retirement." If AI crosses the SOC threshold faster than DM-Day achieves full maturity, M08 and M09 may not have sufficient time to mature. The mechanism table assumes DM-Day reaches normal Day-phase maturity; early-LM-Day scenario would require revised mechanics.

**Calibration gap**: All LM mechanism confidence values are [EXTRAP] ≤ 0.70. The mechanism table is structurally grounded but empirically thin for LM-Dawn claims. The MM→DM backtest (framework-native-generators §5) must be run before LM confidence values can be upgraded. Until then, treat all M04–M09 LM claims as "hypothesis class," not causal prediction.

**Wave 0 open question: Characteristic LM pathologies**: Wave 0 open question 4 (characteristic pathologies of Dawn, Day, Dusk phases) applies here. The mechanism table assumes LM-Dawn can absorb MM-Dusk byproducts and DM-Day shelter without pathological deformation. If LM-Dawn machines absorb too much MM-legacy coding grammar (M06 failure mode: mutual-aid formalizing as nonprofit), they may not exhibit `capture_resistance_index` as primary property. This is the LM equivalent of the MM energetic zombie: a machine that reterritorializes with LM aesthetics but re-codes under MM grammar.

---

## 8. Hookup to the Simulator's Tick Procedure

The 9 mechanisms provide Brander Stage 5 (LLM edit agent) with a per-tick vocabulary for cross-era reasoning. At each tick, for any `Machine` node with `cross_era_couplings` declared, the edit agent checks:

1. **Coupling kind = `zombie_dependency`**: Read `zombie_persistence_index` on the referenced MM machine. If > 0.60 AND rising, emit `<|stress|>` on DM-Day machine (M01 firing). Proposed edit: `update_state_variable(dm_machine, {name: "plasticity_demand", value: plasticity_demand + 0.15 × zombie_persistence_index})`.

2. **Coupling kind = `hostile_inheritance`**: Read `purification_index` on MM machine. If > 0.60, emit `<|signal|>` = "legibility-wrap pressure active." Proposed edit: `add_path` from MM enforcement machine to DM machine with `path_type = semiotic, relation_type = constraining`.

3. **Coupling kind = `substrate_provision`** + `substrate_jump` pathway: Check if LM machine's `coding` < 0.20 (decoded, as per DeLanda LM-Dawn position). If yes AND DM machine's `argument_of_progress_adoption` > 0.40, emit `<|signal|>` = "LM heretic shelter active." No immediate edit required; this is a landscape-stability signal.

4. **Coupling kind = `sublimation_coupling`** (M05, M06): Check if MM machine's `fiat_progress_credibility` < 0.20. If yes, emit `<|signal|>` = "MM legitimacy vacuum active for LM sector"; `<|stress|>` on LM-adjacent DM machines to reflect rising cultural legitimacy pressure toward LM alternatives.

5. **Cross-era signal propagation**: Any `<|stress|>` propagated across era boundaries must be tagged with the mechanism ID (M01–M09) and `canon_flag`. LM-adjacent stresses emit as [EXTRAP] in simulator output until `heretic_density > 0.10` sustained.

The composite generator (framework-native-generators §4) uses these mechanism signals as input context for `<|new_machine|>` proposals: M01–M03 signals indicate DM-Day stress requiring new-machine proposals; M04–M06 signals indicate LM-Dawn niche availability; M07–M09 signals indicate LM heretic density rising toward the 0.05 threshold that fires Wave 0 Transition Mechanism 2 (Institutional Bifurcation) at LM→DM scale.

---

## Source Index

### Read directly by this agent

| Source | Notes file |
|---|---|
| WHAT_THIS_IS.md | notes/project-framing.md |
| RESEARCH_AUDIT_BRIEF.md §7 | notes/project-framing.md |
| research/03-cyclical-dynamics/phase-overlap-mechanics/brief.md | direct read |
| research/00-world-machines-eras/findings.md | notes/prior-findings-synthesis.md |
| research/01-ontology/cross-era-coupling-typology/findings.md | notes/prior-findings-synthesis.md |
| research/02-causal-substrate/framework-native-generators/findings.md | notes/prior-findings-synthesis.md |
| research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md | notes/prior-findings-synthesis.md |
| research/03-cyclical-dynamics/perez-techno-economic/findings.md | notes/prior-findings-synthesis.md |
| research/01-ontology/delanda-assemblage/findings.md | notes/prior-findings-synthesis.md |
| research/06-network-information/castells-network-society/findings.md | notes/prior-findings-synthesis.md |
| research/01-ontology/machine-substitution-lineage/findings.md | notes/prior-findings-synthesis.md |
| research/09-atlas/dm-mm-industrial-stubs/findings.md | notes/prior-findings-synthesis.md |
| prime_radiant/schema.py (CrossEraCouplingKind, SuccessionType, TransitionPathway) | direct read |
| matiswiki/essays/Essays/concepts/liveness-machine.md | direct read |
| Web: polycrisis literature | notes/web-sources.md |
| Web: creator economy / DM platform shelter | notes/web-sources.md |
| Web: permacomputing / rewilding niche emergence | notes/web-sources.md |
| Web: open-source heretic dynamics | notes/web-sources.md |

### Delegated to sub-subagents

| Source | Notes file | Summary |
|---|---|---|
| Rao Contraptions essays (DM I/II, Engineering Liveness, worldmachines.org/theory, AI in WMT) | notes/rao-three-machine-overlap.md | 15 named interaction mechanisms; Energetic Zombie, Attentional Entanglement, Amsterdam Shelter, Infrastructure Inheritance, Low-Cost Heresy Window, Friction |
| Zombie institution empirics (Tooze, DeLong, Collins, contemporary data) | notes/zombie-institutions.md | Six MM-Dusk zombies with observable proxies; three proxy classes; bypass acceleration as primary signal |
| Geels multi-regime coexistence (2002, 2007, Smith et al. 2010, 2019) | notes/geels-multi-regime.md | Competitive vs. symbiotic coexistence; ignore→resist→absorb arc; shielding/nurturing/empowerment; landscape pressure typology |
| DeLanda cross-scale assemblage dynamics (ANPH, AT, Thousand Years) | notes/delanda-cross-scale.md | Relations of exteriority + nesting; decode(-ΔC) → reterritorialize(ΔT, ΔC_low); relaxation time differentials; capacity-switch under new encounter |
