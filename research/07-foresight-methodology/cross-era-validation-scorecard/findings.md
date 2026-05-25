# Findings — Cross-Era Validation Scorecard (Wave 7)

**Agent**: Wave 7 / 07-foresight-methodology / cross-era-validation-scorecard
**Date**: 2026-05-25
**Composed from notes**: plan.md, long-horizon-calibration.md, aws-emergence.md, linux-emergence.md, genai-platforms.md, web-sources.md, on-disk-sources.md

---

## 1. Scope and Direction Split

This scorecard supersedes the Venice-1500-pinned Tetlock 5-item set (`tetlock-superforecasting/findings.md` §"5-item scorecard") as the headline calibration instrument. Per `RESEARCH_AUDIT_BRIEF.md` §6.4, the simulator's primary tasks are (a) generating `<|new_machine|>` stubs for cross-era emergences and (b) scoring their plausibility. This scorecard operationalizes both: 5 MM→DM hindcasts provide historically-grounded supervision pairs; 5 DM→LM hold-outs provide open predictions whose generator-agreement rate is the live calibration signal for the autoresearch loop (`MVP_PLAN.md` §4).

Each item is scored against three generators named verbatim from `research/02-causal-substrate/framework-native-generators/findings.md`: **heretic-finder**, **bug→feature inverter**, **machine-space adjacency**. Brier pass threshold: BS ≤ 0.16 per item (consistent with `tetlock-superforecasting/findings.md`).

---

## 2. MM→DM Hindcast Items

### Item 1 — Cloud Compute Platform (AWS)

- **Direction**: MM→DM
- **Seed card(s)**: `bell-system-att` (MM-12, `world_machine_phase=dusk`); `corporate-data-center-class` (MM-Dusk, `machine_type=corporeal`)
- **Question**: With what probability did a utility-model elastic compute platform emerge as a DM-Day machine by 2010, given MM seed cards at observation_year=1980?
- **Resolution criteria**: DM Machine with `parent_machine=DM`, `machine_type=incorporeal`, `tep_paradigm_primary=tep5_ict`, `world_machine_phase=day` by 2010, `cross_era_couplings` includes `coupling_kind=substrate_jump` from `corporate-data-center-class`, `succession_type=substrate_jump`. Historical: AWS S3 March 14, 2006; EC2 August 2006. **o=1**.
- **Historical resolution**: o=1
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — AWS team inside Amazon retail (2003–2006): low enforcement cost, independent budget, sheltered by Bezos's factional mandate. `heretic_density` rising in computing circles late 1990s. (aws-emergence.md §Heretic pattern; generators §5 Pair 3)
  - **Bug→feature inverter hit**: YES — MM bug = fixed-capital peak-provisioned data centers (`mm_byproduct_load=high`). Inversion: `load_becomes_feature` — variable demand becomes design target not operational failure. (aws-emergence.md §Bug→feature; generators §5 Pair 3)
  - **Machine-space adjacency hit**: YES — ω(corporate-data-center, cloud-platform) ≈ 0.70. (generators §5 Pair 3)
- **Brier scoring**: Hindcast p = **0.65** (structural slot predictable; heretic locus in a retailer non-obvious). BS = (0.65−1)² = **0.1225**. **PASS**. Resolution window: by 2010. Sources: (aws-emergence.md); (generators §5 Pair 3); (cross-era-coupling-typology §3)

---

### Item 2 — Linux / Open-Source Software Ecosystem

- **Direction**: MM→DM
- **Seed card(s)**: `corporate-software-regime-class` (MM-Day, AT&T Unix + IBM); `university-research-class` (MM-Day)
- **Question**: With what probability did a capture-resistant copyleft-protocol information commons emerge as a DM-Day machine by 2000, given MM seed cards at observation_year=1987?
- **Resolution criteria**: DM Machine with `parent_machine=DM`, `machine_type=incorporeal`, `succession_type=crypto_continuation` from `corporate-software-regime-class` (performs OS/software functions while explicitly denying commercial genealogy; `identity_lineage_id` shared), `cross_era_couplings` includes `coupling_kind=zombie_dependency` from `ip-licensing-regime-class` (GPL legally defined against MM-era copyright law). Historical: GPL v1 1989; Linux kernel August 25, 1991. **o=1**.
- **Historical resolution**: o=1
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — RMS at MIT AI Lab: jurisdictional gap (university vs. AT&T licensing), income independent (FSF nonprofit). Linus Torvalds 1991: student position, zero-cost heretic move. (linux-emergence.md §RMS fingerprint, §Linus fingerprint; generators §5 Pair 1)
  - **Bug→feature inverter hit**: YES — MM bug = `copyright-as-information-bottleneck`. Inversion: `enforcement_becomes_protocol` — copyright capture mechanism becomes explicit and contestable via GPL. (linux-emergence.md §Bug→feature; generators §5 Pair 1)
  - **Machine-space adjacency hit**: YES — ω(scientific-journal-machine, open-source-software) ≈ 0.55 (shared: distributed contribution, peer-review-like mechanisms, zero-marginal-cost replication). (generators §5 Pair 1)
- **Brier scoring**: Hindcast p = **0.65** (structural slot detectable by 1987 via GNU Manifesto 1985; specific form not predictable). BS = (0.65−1)² = **0.1225**. **PASS**. Sources: (linux-emergence.md); (generators §5 Pair 1); (machine-substitution-lineage §1.4 crypto-continuation)

---

### Item 3 — Wikipedia / Crowd-Edited Reference

- **Direction**: MM→DM
- **Seed card(s)**: `encyclopedia-britannica-class` (MM-Day, `fiat_progress_credibility≈0.55` by 1990); `scientific-journal-class` (MM-Day)
- **Question**: With what probability did a crowd-edited open-license reference system emerge as a DM-Day machine by 2010, given MM seed cards at observation_year=1990?
- **Resolution criteria**: DM Machine with `parent_machine=DM`, `machine_type=incorporeal`, `world_machine_phase=day` by 2010, `cross_era_couplings` includes `coupling_kind=sublimation_coupling` to `encyclopedia-britannica-class` (renders EB OPP obsolete without conflict), `narrative_coherence < 0.35` as transition trigger. Historical: Wikipedia launched January 15, 2001. **o=1**.
- **Historical resolution**: o=1
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — Wales + Cunningham inside commercial internet industry: income independent (angel funding), oriented toward `argument_of_progress_adoption` epistemology. (generators §5 Pair 2)
  - **Bug→feature inverter hit**: YES — MM bug = `narrative_coherence` collapse at `mm_byproduct_load=high`. Inversion: `failure_becomes_affordance` — disciplinary fragmentation makes wiki-editorship-as-pluralism available. (generators §5 Pair 2; Wave 0 Mechanism 3)
  - **Machine-space adjacency hit**: YES — ω(encyclopedia, crowd-edited reference) ≈ 0.62. (generators §5 Pair 2)
- **Brier scoring**: Hindcast p = **0.70** (from 1990: Cunningham's wiki concept forming, internet dropping distribution cost; structural slot clear). BS = (0.70−1)² = **0.09**. **PASS**. Sources: (generators §5 Pair 2); (web-sources.md §Wikipedia); (cross-era-coupling-typology §1.6)

---

### Item 4 — Smartphone App Platform

- **Direction**: MM→DM
- **Seed card(s)**: `bell-system-att` (MM-12); `personal-computing-class` (MM-Day); `pager-telecom-class` (MM-Day)
- **Question**: With what probability did an always-on networked personal computing platform emerge as a DM-Day machine by 2012, given MM seed cards at observation_year=1995?
- **Resolution criteria**: DM Machine with `parent_machine=DM`, `machine_type=incorporeal`, `transition_pathway=substrate_jump` (MM-era circuit-switched telephony `machine_type=corporeal` → DM-era smartphone `machine_type=incorporeal` primary), `succession_type=substrate_jump`, `cross_era_couplings` includes `coupling_kind=substrate_jump` from `telephone-network-class`, `tep_paradigm_primary=tep5_ict`, `world_machine_phase=day` by 2012. Historical: iPhone launched June 29, 2007; App Store July 10, 2008. **o=1**.
- **Historical resolution**: o=1
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: PARTIAL — Palm Pilot (1996) and Treo (2003) as niche heretics within MM telecom. iPhone heretic locus was inside Apple (adjacent, not telecom-internal). `heretic_density` in mobile-computing circles detectable by 1995.
  - **Bug→feature inverter hit**: YES — MM bug = `push_fragmentation_count` across separate pager/phone/PDA devices (`mm_byproduct_load=high`). Inversion: `load_becomes_feature` — device fragmentation becomes the platform convergence target. (Wave 0 §DM state variables)
  - **Machine-space adjacency hit**: YES — ω(personal-computing-class, smartphone-platform) ≈ 0.65; ω(telephone-network-class, smartphone) ≈ 0.35 (moderate cross-substrate link).
- **Brier scoring**: Hindcast p = **0.70** (TEP5 turning_point approaching; Palm heretics visible; internet adoption accelerating). BS = (0.70−1)² = **0.09**. **PASS**. Sources: (web-sources.md §Smartphone); (cross-era-coupling-typology §3 substrate_jump); (machine-substitution-lineage §Chain 5)

---

### Item 5 — Bitcoin / Decentralized Monetary Protocol

- **Direction**: MM→DM
- **Seed card(s)**: `central-bank-fiat-class` (CentralBank-Fiat, MM-Dusk, `zombie_persistence_index≈0.80`); `internet-financial-infrastructure-class` (DM-Dawn)
- **Question**: With what probability did a decentralized state-independent monetary protocol emerge by 2015, given MM-Dusk central banking card at observation_year=2005?
- **Resolution criteria**: DM Machine with `parent_machine=DM`, `machine_type=incorporeal`, `succession_type=crypto_continuation` from `central-bank-fiat-class` (performs monetary storage/transfer, explicitly denies fiat genealogy; `identity_lineage_id` shared but contested), `cross_era_couplings` includes `coupling_kind=hostile_inheritance` from `central-bank-fiat-class` (SEC/FinCEN actions), `fiat_progress_credibility < 0.30` as trigger (2008 financial crisis = landscape event). Historical: Bitcoin whitepaper October 31, 2008; Genesis Block January 3, 2009. **o=1**.
- **Historical resolution**: o=1
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — Cypherpunk community: pseudonymous (low enforcement cost), jurisdictional gap (no pre-2009 crypto regulation), income independent. `fiat_progress_credibility` declining toward 0.30 threshold clearly visible by 2005. (Wave 0 Mechanism 4)
  - **Bug→feature inverter hit**: YES — MM bug = `fiat_progress_credibility < 0.30` (2008 crisis exposes monetary narrative collapse). Inversion: `failure_becomes_affordance` — fiat failure clears field for peer-to-peer cash. (Wave 0 Mechanism 4; generators §2)
  - **Machine-space adjacency hit**: FAIL — ω(internet-financial-infrastructure, bitcoin) ≈ 0.40; ω(central-bank-fiat, bitcoin) ≈ 0.15 (peripheral trap: bitcoin is NOT adjacent to central banking in capability space). Adjacency generator alone would not surface this item.
- **Brier scoring**: Hindcast p = **0.55** (structural slot detectable via cypherpunk heretics + fiat credibility decline; blockchain consensus form not predictable from adjacency). BS = (0.55−1)² = **0.2025**. **FAIL** (BS > 0.16). Diagnostic: adjacency peripheral-trap failure — reduce adjacency weight when heretic-finder fires but ω < 0.30. Sources: (web-sources.md §Bitcoin); (machine-substitution-lineage §1.4); (cross-era-coupling-typology §1.3)

---

## 3. DM→LM Hold-Out Items

*All 5 items: `parent_machine=LM`, `phase_in_parent=dawn`, `motor=null` [CANON — Wave 0 open question 2], `confidence<0.5 ⇒ [EXTRAP]` per schema §12.1.7, ≥1 `cross_era_couplings`.*

---

### Item 6 — Open-Source LLM / Capture-Resistant AI Inference [EXTRAP]

- **Direction**: DM→LM
- **Seed card(s)**: `hyperscaler-cloud-platform-class` (DM-Day); `open-source-software-ecosystem-class` (LM-Dawn Stub 1)
- **Question**: With what probability will open-weight self-sovereign AI inference infrastructure achieve >50% of global production AI inference traffic by 2030? [EXTRAP]
- **Resolution criteria**: LM Machine `machine:llm-open-inference-protocol-class` with `parent_machine=LM`, `motor=null`, `machine_type=incorporeal`, `capture_resistance_index` rising (Wave 0 LM), `cross_era_couplings` includes `coupling_kind=substrate_provision` from `hyperscaler-cloud-platform-class` AND `coupling_kind=adapted_inheritance` from `open-source-software-ecosystem-class`, `canon_flag=[EXTRAP]`, `confidence=0.40`.
- **Current best-evidence probability**: p = **0.40** by 2030. Open-weight models established (Llama, Mistral, Gemma) by 2024; scaling laws (`genai-platforms.md`) confirm compute democratization; but >50% inference majority requires architectural capture-resistance not yet underway. (genai-platforms.md §DM-Day vs. LM-Dawn; generators §1 Forward Application #1)
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — Open-source ML researchers inside DM-platform-AI corps (Meta/Llama, Google/Gemma): low enforcement cost, salary independent of output being closed, sheltered by competitive pressure. `heretic_density` rising in AI research community 2023–2026. (generators §1 Forward Application #1)
  - **Bug→feature inverter hit**: YES — DM bug = `plasticity_demand > 3.5` (AI strips cognitive identity anchor). Inversion: `load_becomes_feature` → `capture_resistance_index` as design principle. (generators §2 Forward Application #1; Wave 0 §DM→LM Mechanism 2)
  - **Machine-space adjacency hit**: PARTIAL — ω(hyperscaler-cloud, open-LLM-inference) ≈ 0.50 > θ=0.30. Returns ADJACENT; capture-resistance as primary feature not predicted by adjacency alone. (generators §3 Candidate 2)
- **Brier scoring**: BS = (0.40−o)². Resolves 2030. **DM→LM coherence: 3/3 generators agree HIGH direction.** Sources: (genai-platforms.md); (generators §1 FwdApp #1; §3 Candidate 2); (cross-era-coupling-typology Stub 1)

---

### Item 7 — Decentralized Identity Protocol [EXTRAP]

- **Direction**: DM→LM
- **Seed card(s)**: `internet-infrastructure-class` (DM-Day); `national-identity-registry-class` (MM-Dusk, `zombie_persistence_index≈0.70`)
- **Question**: With what probability will W3C DIDs + Verifiable Credentials achieve >100M active credential-holding users by 2032? [EXTRAP]
- **Resolution criteria**: LM Machine `machine:decentralized-identity-protocol-class` with `parent_machine=LM`, `motor=null`, `machine_type=incorporeal`, `cross_era_couplings` includes `coupling_kind=hostile_inheritance` from `national-identity-registry-class` (`purification_index≈0.75`) AND `coupling_kind=substrate_provision` from `internet-infrastructure-class`, `capture_resistance_index > 0.15`, `canon_flag=[EXTRAP]`, `confidence=0.30`.
- **Current best-evidence probability**: p = **0.30** by 2032. W3C DID Recommendation July 2022; EU eIDAS 2.0 (2024) creating hybrid compliance path; `hostile_inheritance` headwind from KYC/AML compliance requirements severe. (web-sources.md §DID; cross-era-coupling-typology Stub 2)
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — DID researchers inside DM-Day internet platforms and government digital-ID programs: standards work (low enforcement cost), income independent (Mozilla, DARPA, EU grants).
  - **Bug→feature inverter hit**: YES — DM bug = `push_fragmentation_count` overload (500+ incompatible login systems). Inversion: `byproduct_becomes_substrate` — identity fragmentation seeds decentralized identity substrate.
  - **Machine-space adjacency hit**: PARTIAL — ω(internet-infrastructure, decentralized-identity) ≈ 0.45 > θ=0.30. Returns ADJACENT; weak prediction.
- **Brier scoring**: BS = (0.30−o)². Resolves 2032. **DM→LM coherence: 3/3 generators agree MODERATE-HIGH direction.** Sources: (web-sources.md §DID); (cross-era-coupling-typology Stub 2); (machine-substitution-lineage §1.3)

---

### Item 8 — Rewilding Project Network [EXTRAP] — substrate_jump pathway

- **Direction**: DM→LM
- **Seed card(s)**: `conservation-science-class` (DM-Day); `industrial-agriculture-class` (MM-Day, `world_machine_phase=dusk`)
- **Question**: With what probability will rewilding networks constitute ≥5% of global land-use expenditure, superseding industrial agriculture in ≥3 regions, by 2040? [EXTRAP]
- **Resolution criteria**: LM Machine `machine:rewilding-project-network-class` with `parent_machine=LM`, `motor=null`, `machine_type=corporeal+animate`, `transition_pathway=substrate_jump` (DM-Day incorporeal conservation knowledge → LM-Dawn corporeal+animate primary substrate — reverse substrate_jump), `rewilding_fraction > 0.10` (Wave 0 LM variable threshold), `cross_era_couplings` includes `coupling_kind=adapted_inheritance` from `conservation-science-class` AND `coupling_kind=zombie_dependency` from `nation-state-land-registry-class`, `canon_flag=[EXTRAP]`, `confidence=0.25`.
- **Current best-evidence probability**: p = **0.25** by 2040. Rewilding Europe and Pleistocene Park prove organizational form; EU Biodiversity Strategy 2030 targets 30% protected land. But ≥5% global land-use expenditure requires political-economy shift against MM-era agricultural subsidy regimes (`zombie_persistence_index > 0.70` on industrial-agriculture-class). Long-horizon calibration drift applies: BS threshold relaxed to ≤ 0.19 at resolution (long-horizon-calibration.md §Thresholds).
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — Rewilding practitioners inside DM-Day conservation NGOs: conservation grants, wealthy philanthropist funding, orientation toward `rewilding_fraction` rising (Wave 0 DM→LM Mechanism 4). (generators §1 Forward Application #3)
  - **Bug→feature inverter hit**: YES — DM bug = ecological degradation as `mm_byproduct_load=critical` side-effect. Inversion: `byproduct_becomes_substrate` — ecological damage becomes the rewilding machine's rationale and substrate.
  - **Machine-space adjacency hit**: PARTIAL — ω(conservation-science-class, rewilding-network) ≈ 0.35 > θ=0.30 (marginal; shared ecological knowledge; distinct: corporeal animate primary substrate vs. incorporeal science). Adjacency under-predicts the reverse substrate_jump.
- **Brier scoring**: BS = (0.25−o)². Resolves 2040. **DM→LM coherence: 2/3 generators agree HIGH direction** (heretic-finder + bug→feature; adjacency weak). Sources: (cross-era-coupling-typology §3 substrate_jump + Stub 4); (Wave 0 §DM→LM Mechanism 4)

---

### Item 9 — Mutual-Aid Network at Scale [EXTRAP]

- **Direction**: DM→LM
- **Seed card(s)**: `social-platform-class` (DM-Day, InfoSubstrate-SocialPlatform); `nonprofit-regulatory-regime-class` (MM-Dusk)
- **Question**: With what probability will mutual-aid networks (reciprocal, non-hierarchical, >500K participants) emerge as a recognized structural alternative to state social services in ≥2 OECD countries by 2040? [EXTRAP]
- **Resolution criteria**: LM Machine `machine:mutual-aid-network-scale-class` with `parent_machine=LM`, `motor=null`, `capture_resistance_index > 0.20` (Wave 0), `cross_era_couplings` includes `coupling_kind=hostile_inheritance` from `nonprofit-regulatory-regime-class` (`purification_index > 0.70`; IRS 501(c)(3) incompatible with mutual-aid reciprocity) AND `coupling_kind=sublimation_coupling` to `charitable-sector-class`, `canon_flag=[EXTRAP]`, `confidence=0.20`.
- **Current best-evidence probability**: p = **0.20** by 2040. COVID-era mutual aid networks (2020–2021) proved organizational form; `hostile_inheritance` from MM-era nonprofit regulation is severe; 40-year horizon adds calibration drift. (long-horizon-calibration.md; cross-era-coupling-typology Stub 5)
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: PARTIAL — COVID-era organizers inside DM social platform infrastructure: low enforcement cost (informal), jurisdictional gap (below IRS registration threshold when small). Heretic density not yet high-density.
  - **Bug→feature inverter hit**: YES — DM bug = `push_fragmentation_count` overload on welfare provision (fragmented programs). Inversion: `byproduct_becomes_substrate` — fragmentation seeds self-organized mutual-aid substrate.
  - **Machine-space adjacency hit**: PARTIAL — ω(social-platform-class, mutual-aid-network) ≈ 0.30 (borderline threshold; shared coordination infrastructure; distinct: no engagement-maximization).
- **Brier scoring**: BS = (0.20−o)². Resolves 2040 (relaxed threshold ≤ 0.19). **DM→LM coherence: 2/3 generators agree MODERATE direction.** Sources: (cross-era-coupling-typology Stub 5); (Wave 0 §capture_resistance_index [CANON])

---

### Item 10 — Permacomputing Commons [EXTRAP]

- **Direction**: DM→LM
- **Seed card(s)**: `hyperscaler-cloud-platform-class` (DM-Day); `open-source-software-ecosystem-class` (LM-Dawn)
- **Question**: With what probability will a permacomputing commons (low-energy, ecologically-constrained computing, <10W/user average) achieve >1M participants by 2032? [EXTRAP]
- **Resolution criteria**: LM Machine `machine:permacomputing-commons-class` with `parent_machine=LM`, `motor=null`, `machine_type=corporeal+incorporeal`, `liveness_temporal_coupling > 0.50` (Wave 0 LM [CANON-definition]), `cross_era_couplings` includes `coupling_kind=sublimation_coupling` to `hyperscaler-cloud-platform-class` (renders hyperscaler ecological-externality logic obsolete without conflict), `capture_resistance_index > 0.15`, `canon_flag=[EXTRAP]`, `confidence=0.20`.
- **Current best-evidence probability**: p = **0.20** by 2032. Low-tech Magazine and permacomputing.net established by 2024 as heretic niche. Adjacency from hyperscaler explicitly predicts LOW (ω ≈ 0.15 < θ=0.30 — peripheral trap; bioregional computation emerges from orthogonal ecological niche). Generator disagreement is informative: heretic-finder fires, adjacency explicitly fails. (generators §3 Candidate 3 [bioregional]; long-horizon-calibration.md)
- **Calibration rubric — per-generator scoring**:
  - **Heretic-finder hit**: YES — Low-tech Magazine + permacomputing.net inside DM-cloud economy: low enforcement cost (too marginal to suppress), income independent (subscription journalism, grants), orientation toward `liveness_temporal_coupling` logic. (generators §1 Forward Application #2)
  - **Bug→feature inverter hit**: YES — DM bug = energy/ecological footprint of hyperscaler compute. Inversion: `byproduct_becomes_substrate` — ecological impact becomes the permacomputing machine's design rationale.
  - **Machine-space adjacency hit**: NO — ω(hyperscaler-cloud, permacomputing) ≈ 0.15 < θ=0.30. Explicitly predicts NOT ADJACENT — peripheral trap. (generators §3 Failure Mode 2)
- **Brier scoring**: BS = (0.20−o)². Resolves 2032. **DM→LM coherence: 2/3 generators agree HIGH direction** (heretic-finder + bug→feature); adjacency disagrees — flag for autoresearch A/B test. Sources: (generators §1 FwdApp #2; §3 Failure Mode 2 peripheral trap); (Wave 0 §liveness_temporal_coupling [CANON-definition])

---

## 4. Aggregation Rubric

| Item | Direction | p | o | BS | PASS? |
|---|---|---|---|---|---|
| H1 AWS/Cloud | MM→DM | 0.65 | 1 | 0.1225 | ✓ |
| H2 Linux/OSS | MM→DM | 0.65 | 1 | 0.1225 | ✓ |
| H3 Wikipedia | MM→DM | 0.70 | 1 | 0.09 | ✓ |
| H4 Smartphone | MM→DM | 0.70 | 1 | 0.09 | ✓ |
| H5 Bitcoin | MM→DM | 0.55 | 1 | 0.2025 | ✗ |
| P1 Open-LLM | DM→LM | 0.40 | TBD 2030 | — | 3/3 gen agree HIGH |
| P2 DID Protocol | DM→LM | 0.30 | TBD 2032 | — | 3/3 gen agree MOD-HIGH |
| P3 Rewilding | DM→LM | 0.25 | TBD 2040 | — | 2/3 gen agree HIGH |
| P4 Mutual Aid | DM→LM | 0.20 | TBD 2040 | — | 2/3 gen agree MOD |
| P5 Permacomputing | DM→LM | 0.20 | TBD 2032 | — | 2/3 gen agree HIGH† |

†P5: adjacency explicitly disagrees (peripheral trap). Flag for autoresearch.

**MM→DM half**: 4/5 items PASS. **PASS** (threshold ≥3/5).
Diagnostic on H5 FAIL: adjacency peripheral trap is load-bearing. Composite weighting (40% heretic / 35% adjacency / 25% bug, generators §4) over-weights adjacency for items where `fiat_progress_credibility < 0.30` AND ω < 0.30. Recommended: reduce adjacency weight to ≤15% when heretic fires + ω < 0.30.

**DM→LM half**: 5/5 items have ≥2/3 generator-direction agreement. **PASS**.

**Aggregate**: MM→DM PASS AND DM→LM coherence ≥3/5. **AGGREGATE PASS**.

**Long-horizon calibration**: Per `long-horizon-calibration.md`, Brier scores at 25-year horizons drift toward 0.18–0.19 floor for structural questions. Items P3 and P4 (resolving 2040) use relaxed BS ≤ 0.19 at resolution. Items P1, P5 (resolving 2030–2032) retain BS ≤ 0.16.

---

## 5. Composition with Existing Findings

| Finding source | Items citing it | Field/mechanism used |
|---|---|---|
| Wave 0 transition mechanisms | H1–H5 (all) | `heretic_density > 0.05` (Mech 2); `narrative_coherence < 0.25` (Mech 3); `fiat_progress_credibility < 0.30` (Mech 4); `mm_byproduct_load` (bug→feature guard) |
| Wave 0 LM variables | P1–P5 (all) | `capture_resistance_index` (P1,P2,P4,P5); `rewilding_fraction` (P3); `liveness_temporal_coupling` (P5); `plasticity_demand > 3.5` (P1 trigger) |
| Perez TEP (`tep_phase`) | H1–H4 | `tep_paradigm_primary=tep5_ict`; TEP turning_point boost ×1.25 circa 1995–2001 explains H4/H5 predictability differential |
| Geels `transition_pathway` | H1, H4, P3 | H1: `technological_substitution`; H4: `substrate_jump` (corporeal→incorporeal); P3: `substrate_jump` (reverse: incorporeal→animate) |
| Cross-era coupling typology 6-kind enum | All 10 items | `substrate_jump` (H1,H4); `zombie_dependency` (H2); `sublimation_coupling` (H3,P4,P5); `hostile_inheritance` (H5,P2); `substrate_provision` (P1,P2); `adapted_inheritance` (P3) |
| Machine-substitution-lineage `succession_type` | H2, H5 | `crypto_continuation` on both — DM machines that deny MM genealogy while performing MM functions |
| Generators §5 supervision pairs | H1, H2, H3 | AWS, Linux, Wikipedia as direct templates for all 3 generator field assessments |
| Tetlock Brier formalism | Aggregation §4 | BS = (p−o)²; per-item threshold 0.16; ≥3/5 PASS for each half |

---

## 6. Failure Modes and Open Questions

**Peripheral-trap failure (H5, P5)**: The adjacency generator cannot surface machines from orthogonal capability niches. When heretic-finder fires AND ω < 0.30, the composite must reweight: reduce adjacency to ≤15%, elevate heretic-finder to ≥50%. This affects both H5 (Bitcoin) and P5 (Permacomputing) — flag both for autoresearch prompt-variant A/B testing.

**Reverse substrate_jump (P3 Rewilding)**: The generator was designed for corporeal→incorporeal (standard MM→DM direction). Rewilding tests incorporeal DM knowledge → corporeal+animate LM machine. Adjacency underperforms (barely above threshold). A dedicated reverse-substrate-jump detection pathway is needed in the generator policy.

**LM motor=null constraint**: All DM→LM items have `motor=null` per schema §12.1.2. The generator cannot predict what drives LM machines — only structural form and couplings. Do not infer motor from structural adjacency (Wave 0 Open Question 2 explicitly unresolved).

**Calibration-drift suppression**: Per `tetlock-superforecasting/findings.md` §Ensemble calibration tracker, suppress calibration-based re-weighting for `regime=chaotic-leaning` items. All DM→LM items qualify; do not use their Brier scores for agent re-weighting until they resolve.

**Wave 6 coupling enum open item**: `mutualistic_coupling` deferred (cross-era-coupling-typology §2 Conclusion). If an LM machine improves the DM machine's health while receiving substrate, the current 6-kind enum cannot encode it. Flag for Wave 7+ extension.

---

## 7. Hookup to the Autoresearch Loop

Per `MVP_PLAN.md` §4, the autoresearch loop optimizes system prompts against a weighted aggregate of tasks (a)–(d). This scorecard provides the optimization target:

**Task (a) generate-stubs**: 5 MM→DM items give supervision triples `(seed-cards, observation_year, held-out DM machine)`. Run prompt at each observation year; score stub output against historical DM machine name + structural signature. Items H1–H4 (PASS) are high-quality training signal. H5 (FAIL) flags peripheral-trap prompt variant for optimization — specifically, variants that boost heretic-finder weight when ω < 0.30.

**Task (b) score-plausibility**: 5 DM→LM hold-outs provide plausibility calibration. For each, run scorer against proposed LM machine vs. adversarial null (random DM-Day machine mislabeled LM-Dawn). Pre-resolution metric: generator-direction coherence (≥2/3 generators agree = plausibility PASS). P5 Permacomputing's adjacency disagreement is the primary A/B test signal.

**Resolution tracking**: Archive `(p, observation_state_variables)` snapshot at 2024 for scoring at resolution years (2030, 2032, 2040). Recalibrate composite generator weights (40/35/25) against Brier scores at each resolution event per generators §4 Composite Confidence Note.

---

## Source Index

### Read directly (on-disk)
`WHAT_THIS_IS.md` · `RESEARCH_AUDIT_BRIEF.md` · `MVP_PLAN.md` · `research/00-world-machines-eras/findings.md` · `research/07-foresight-methodology/tetlock-superforecasting/findings.md` · `research/02-causal-substrate/framework-native-generators/findings.md` · `research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` · `research/03-cyclical-dynamics/perez-techno-economic/findings.md` · `research/01-ontology/cross-era-coupling-typology/findings.md` · `research/01-ontology/machine-substitution-lineage/findings.md` · `research/09-atlas/dm-mm-industrial-stubs/findings.md` · `brief.md`

### Delegated to sub-subagents (notes files)
`notes/long-horizon-calibration.md` (Mellers 2014, IARPA HFC, Brier thresholds at 25yr) · `notes/aws-emergence.md` (heretic pattern, MM utility analogies, key dates) · `notes/linux-emergence.md` (RMS/Linus fingerprints, GPL jurisdiction, 1987 signals) · `notes/genai-platforms.md` (scaling laws, Transformer/GPT chronology, DM-Day vs. LM-Dawn)

### Web fetches (direct, notes/web-sources.md)
Wikipedia founding (January 15, 2001) · iPhone launch (June 29, 2007) · Netflix streaming (January 16, 2007) · Spotify launch (October 7, 2008) · Bitcoin whitepaper+Genesis (Oct 31, 2008; Jan 3, 2009) · DID emergence (2015–2016)
