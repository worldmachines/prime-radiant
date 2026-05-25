# A.3 — Prior Sample Cards: Structural Digests

**Purpose**: Per-card structural digests of the four Opus-authored YAML sample cards under `phase-1-TODO-cards/sample-cards/opus/`. These cards were authored against the markdown schema spec (`schema_v0.1.md`), not against a Pydantic v2 implementation — they are **reference, not ground truth**. The digests below are intended to guide Sonnet sub-subagents that will re-author fresh versions of these four cards against the Pydantic v2 schema, so the sub-subagents inherit shape, idioms, and the patches each card exercises without inheriting any schema-vs-markdown drift.

Scope: read-only. No edits to source cards.

---

## 1. Joint-Stock Company (Mercantile form) — MM-Day class card

- **Card id**: `machine:joint-stock-company-mercantile-1602`
- **File path**: `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-validation/phase-1-TODO-cards/sample-cards/opus/MM/joint-stock-company-mercantile-1602.yaml`
- **Top-level kind**: classes-first — `class_card: true`, `is_place: false`, `is_path: false`. First link in the canonical JSC lineage chain (Mercantile → Industrial-1850 → Platform-1980).

### Bryant block
- `machine_type: corporeal`
- `substrate: [corporeal, social]` (ships + forts + humans + charter; deliberately no `cognitive` — that flips in at Industrial-1850)
- `plasticity: rigid` (charter-locked)
- `has_interiority: true`
- `actant_type: organization`
- `mode_set: [ORG, POL, LAW]` (AIME modes)
- `motor: pull`, `motor_secondary` not set
- `heavy_or_light: heavy`
- `gravitational_weight: 0.78`

### Era / phase / pace
- `parent_machine: MM`, `phase_in_parent: day`, `world_machine_phase: day`
- `pace_layer: commerce`
- `regime: complicated`
- `machine_lifespan: 250` (within MM-trend bracket [200, 800])

### TEP / cyclical / artifact
- `tep_paradigm_primary: pre_tep_atlantic`
- `tep_paradigm_secondary: tep1_industrial`, `tep_paradigm_contested: false`
- `secular_cycle_phase: integrative`
- `wallerstein_position_geographic: core`, `wallerstein_position_functional: core`
- `artifact_type_in_2026: historical`
- `kondratiev_wave` / `dm_current` NOT set (correctly — MM card)

### Temporal
- `t_emerge: 1600` (EIC chartered), `t_active_start: 1602` (VOC operational), `t_active_end: 1850` (typology break threshold, not legal dissolution)

### Lineage
- `successor_of`: not set on card (this is the first link)
- `preceded_by: []`, `identity_lineage_id` not explicit (links downstream via `couplings.precedes`)
- Forward-linked via `coupling:jsc-merc-precedes-industrial-jsc → machine:joint-stock-company-industrial-1850`

### Throughputs
- inputs: 4 (silver = capital/material, sovereign-charter legitimacy = semiotic/linguistic, maritime expertise = information, passive-shareholder capital = capital). All `is_flow: false`.
- outputs: 4 (monopoly trade-rent revenue = capital, spices = matter, bureaucratic-corporate technique = information/linguistic, coercive periphery infrastructure = matter). All `is_flow: false`.
- **No Castells Flow throughputs** — entirely conventional inputs/outputs.

### Couplings + CrossEraCouplings
- Intra-era `couplings`: 5 (instruments[dutch-state], anchored_by[amsterdam-bourse], depends_on[cadastral-system-1086], instrument_of[mercantilist-policy], precedes[jsc-industrial-1850])
- `cross_era_couplings`: 3
  1. `cross-era:jsc-merc-substrate-for-platform-corp` → `machine:joint-stock-company-platform-1980`, kind: `substrate_provision`, path_type: `semiotic`, confidence: 0.75 — **the canonical Mercantile → Platform JSC forward link**.
  2. `cross-era:jsc-merc-template-for-llc-platform-forms` → `machine:platform-corporation-2000`, kind: `adapted_inheritance`, path_type: `semiotic`, confidence: 0.65.
  3. `cross-era:jsc-merc-sublimated-by-dao` → `machine:dao-decentralized-autonomous-org-2016`, kind: `sublimation_coupling`, path_type: `technological`, confidence: 0.45 ([EXTRAP] since confidence < 0.5 per §12.1.7).

### State variables (card-level, 7)
`legibility_coverage`, `fiat_progress_credibility`, `narrative_coherence`, `opp_strength`, `delanda_territorialization`, `delanda_coding`, `gravitational_weight`. All `[CANON]`.

### Phase snapshots (2)
- `snapshot-dawn-1602-1700` (MM dawn) — 7 state vars; 1 throughput (silver inflow); 2 coupling_strengths; `class_agency_delta` includes Monarch-Oligarchy/Oligarchy-Workers/Oligarchy-Technocracy.
- `snapshot-day-1700-1850` (MM day) — 8 state vars (adds `excess_complexity_index`); 1 throughput; 2 coupling_strengths; `pace_layer_mismatch_stress: true`, `regime_fragility_counter: 1`.

### Place fields
N/A (`is_place: false`).

### Provenance
- 4 distinct top-level sources (Robins, de Vries & van der Woude, Braudel, Atlas Wave 9). Single inline `[STUB] approximate` flags on uncertain quantitative claims.
- Predominantly `[CANON]`; one cross-era coupling is `[EXTRAP]`; one mixed `'[CANON-framing; EXTRAP-strength]'`.

### Notable [STUB]/[EXTRAP] sites
- VOC silver-flow figures (inline `[STUB] approximate` on the silver source and the day-snapshot throughput)
- DAO sublimation strength (`[EXTRAP]`, confidence 0.45)
- Platform-form adapted_inheritance strength (`[CANON-framing; EXTRAP-strength]`)

### Patches absorbed
- `mode_set`: YES (`[ORG, POL, LAW]`)
- `dm_current`: NO (correctly absent for MM card)
- `lineage_substrate`: NO (not set; instances chained via couplings.precedes instead)
- `double_click_error`: NO
- `mutualistic_coupling`: NO
- `proletarianization_terminus`: NO

### Extras worth noting
Also carries `notable_instances` (VOC, EIC, Hudson's Bay), `organizational_history` (VOC permanent-capital → 1773 Regulating Act), and `tool_set_generations` (1602–1700, 1700–1850).

---

## 2. Joint-Stock Company (Platform form) — DM-Day class card

- **Card id**: `machine:joint-stock-company-platform-1980`
- **File path**: `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-validation/phase-1-TODO-cards/sample-cards/opus/DM/joint-stock-company-platform-1980.yaml`
- **Top-level kind**: classes-first — `class_card: true`, `is_place: false`, `is_path: false`. Third link in the canonical JSC lineage chain.

### Bryant block
- `machine_type: incorporeal`
- `substrate: [incorporeal, cognitive, semiotic, social]` (substrate flip from MM corporeal/social)
- `plasticity: plastic`
- `has_interiority: true`
- `actant_type: organization`
- `mode_set: [TEC, ORG, ATT]`
- `motor: flywheel`, `motor_secondary: push` (atlas-derived 5th-enum)
- `heavy_or_light: heavy_light_asymmetric` (massive datacenters + IP/algorithm asymmetry)
- `gravitational_weight: 0.92`
- `temporal_rate: 5000.0`

### Era / phase / pace
- `parent_machine: DM`, `phase_in_parent: day`, `world_machine_phase: day`
- `pace_layer: commerce` (notes spans commerce + fashion)
- `regime: complex`
- `machine_lifespan: 50` (`[EXTRAP-LM-style]`)

### TEP / cyclical / artifact
- `tep_paradigm_primary: tep5_ict`, `tep_paradigm_secondary: tep6_ai_biotech`, `tep_paradigm_contested: true`
- `tep_phase: synergy`, `tep_period: deployment`
- `kondratiev_wave: K5`, `kondratiev_phase: K_B`
- `secular_cycle_phase: disintegrative`
- `wallerstein_position_geographic/functional: core/core`
- `dm_current: late_modernity` (energetic_zombie pathology flag)
- `artifact_type_in_2026: live`

### Temporal
- `t_emerge: 1976` (Apple Computer founding), `t_active_start: 1980`, `t_active_end: null`

### Lineage
- `successor_of: [machine:joint-stock-company-industrial-1850]` — explicit chain link
- `preceded_by: []`
- `identity_lineage_id: jsc-lineage-cluster-7a3c`
- `succession_type: substitution`
- `succession_date_range: [1975, 1995]`
- `typology_break_pattern: [substrate_replacement, output_category_replacement, coupling_typology_shift]`
- `lineage_substrate: hybrid` (institutional charter custody + technical_memory codebase/algorithm)

### Throughputs
- inputs: 4 (venture/public capital, **user_attention_and_behavioral_data [is_flow: true]**, software-engineering labor, datacenter electricity)
- outputs: 3 (**algorithmically_curated_attention_allocation [is_flow: true]**, market_dominance_and_rent_extraction, **cloud_infrastructure_as_substrate_for_other_machines [is_flow: true]**)
- **3 Castells Flow throughputs** with `is_flow: true`:
  - `user_attention_and_behavioral_data`: programmer_machine_id = self, directionality: unidirectional, materiality: digital, temporal_signature: "real-time"
  - `algorithmically_curated_attention_allocation`: programmer_machine_id = self, directionality: unidirectional, materiality: digital
  - `cloud_infrastructure_as_substrate_for_other_machines`: programmer_machine_id = self, directionality: bidirectional, materiality: digital

### Couplings + CrossEraCouplings
- Intra-era `couplings`: 3 (depends_on[vc-ecosystem], parasitic_extraction[open-source-ecosystem], depends_on[cloud-computing-platform-class-2006])
- `cross_era_couplings`: 4 (REQUIRED ≥1 for DM)
  1. `cross_era:jsc-platform-adapted-inheritance-jsc-industrial` → `machine:joint-stock-company-industrial-1850`, kind: `adapted_inheritance`, path_type: `corporeal`, confidence: 0.88
  2. `cross_era:jsc-platform-zombie-westphalian-state` → `machine:nation-state-westphalian-1648`, kind: `zombie_dependency`, path_type: `semiotic`, confidence: 0.80
  3. `cross_era:jsc-platform-substrate-provision-electrical-grid` → `machine:national-electrical-grid-1882`, kind: `substrate_provision`, path_type: `energetic`, confidence: 0.90
  4. `cross_era:jsc-platform-hostile-inheritance-securities-regulation` → `machine:securities-regulation-sec-1934`, kind: `hostile_inheritance`, path_type: `semiotic`, confidence: 0.70

### State variables (card-level, 8)
`pluralism_index`, `push_fragmentation_count`, `real_virtuality_saturation`, `zombie_persistence_index`, `argument_of_progress_adoption`, `black_box_depth`, `opp_strength`, `gravitational_weight`. All `[CANON]`. Castells-derived (pluralism, push_fragmentation, real_virtuality) prominent.

### Phase snapshots (3)
- `snapshot:jsc-platform-1985-1999-dm-day-early` (DM day) — 4 state vars
- `snapshot:jsc-platform-2000-2014-dm-day-mid` (DM day) — 5 state vars; `pace_layer_mismatch_stress: true`, `regime_fragility_counter: 2`
- `snapshot:jsc-platform-2015-2025-dm-day-mature` (DM day) — 6 state vars; `archetype_distribution` (Dator: continuation 0.50, collapse 0.15, disciplined 0.20, transformation 0.15); `regime_fragility_counter: 3`

### Place fields
N/A.

### Provenance
- 3 distinct top-level sources (Srnicek, Zuboff, Atlas). Snapshot state-vars also cite Castells, Pasquale, Rao, IEA.
- Predominantly `[CANON]`. `machine_lifespan` flagged `[EXTRAP-LM-style]` in description but not in canon_flag.

### Notable [STUB]/[EXTRAP] sites
- inputs: venture_capital_and_public_equity (quantity null, `# [STUB] approximate aggregate not load-bearing for class`)
- inputs: electricity_for_datacenters (quantity null, `# [STUB] approximate`)

### Patches absorbed
- `mode_set`: YES (`[TEC, ORG, ATT]`)
- `dm_current`: YES (`late_modernity`)
- `lineage_substrate`: YES (`hybrid`)
- `double_click_error`: YES (`true`)
- `mutualistic_coupling`: NO (uses parasitic_extraction, depends_on)
- `proletarianization_terminus`: NO (`proletarianization_risk: null` — LM-relevant field)

### Extras worth noting
- `dynamics_model: hybrid`
- 4 `tool_set_generations` (PC software → web platforms → social/mobile → AI/foundation models)
- 2 `organizational_history` entries (Delaware C-corp + dual-class share innovation)
- 4 `notable_instances` (Apple, Amazon [promotion_candidate: true], Alphabet, Meta)

---

## 3. Wikipedia — DM-Day instance-as-own-card

- **Card id**: `machine:wikipedia-2001`
- **File path**: `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-validation/phase-1-TODO-cards/sample-cards/opus/DM/wikipedia-2001.yaml`
- **Top-level kind**: instance-card — `class_card: false`, with `class_parent_id: machine:crowd-edited-reference-works-class`. Per RESEARCH_AUDIT_BRIEF §6.1, Wikipedia is singularly load-bearing and gets its own card (not as an InstanceRef). `is_place: false`, `is_path: false`.

### Bryant block
- `machine_type: incorporeal`
- `substrate: [incorporeal, cognitive, semiotic, social]`
- `plasticity: plastic`
- `has_interiority: true`
- `actant_type: organization`
- `mode_set: [REF, ORG, ATT]`
- `motor: emergence` (crowdsourced sub-type annotated inline, not as a typed field)
- `motor_secondary: null`
- `heavy_or_light: light`
- `gravitational_weight: 0.74`
- `temporal_rate: 1000000.0`

### Era / phase / pace
- `parent_machine: DM`, `phase_in_parent: day`, `world_machine_phase: day`
- `pace_layer: culture`
- `regime: complex`
- `machine_lifespan: 100` (`[EXTRAP-LM-style]`)

### TEP / cyclical / artifact
- `tep_paradigm_primary: tep5_ict`, `tep_paradigm_secondary: null`, `tep_paradigm_contested: false`
- `tep_phase: synergy`, `tep_period: deployment`
- `kondratiev_wave: K5`, `kondratiev_phase: K_B`
- `wallerstein_position_geographic/functional: core/core`
- `dm_current: divergentism` (the positive DM-Day case — emergent peer production as DM-Dawn template)
- `artifact_type_in_2026: live`

### Temporal
- `t_emerge: 2000` (Nupedia proto), `t_active_start: 2001`, `t_active_end: null`, `dormancy_period_years: 1`

### Lineage — **P29 VIOLATION SITE**
- `successor_of: []` (explicit: Wikipedia is NOT a formal lineage successor to Britannica; emergent DM machine)
- `preceded_by: []`
- `identity_lineage_id: null`
- `class_parent_id: machine:crowd-edited-reference-works-class` (set above in identity block)

**P29 violation**: the Wikipedia → Britannica relationship is encoded under `cross_era_couplings` at lines 258–268 with `kind: substitution`. `SuccessionType` (`substitution`, `crypto_continuation`, `adaptation`, etc.) is the enum for lineage-level relationships and is **not** a valid `CrossEraCouplingKind`. The correct `CrossEraCouplingKind` for "emergent DM machine displaces a long-running MM machine across an era boundary" is `sublimation_coupling` (newer renders older's OPP irrelevant). The author conflated the SuccessionType enum with the CrossEraCouplingKind enum at the `kind:` field on line 261 of the file. Sub-subagent re-authoring this card under Pydantic v2 must:
1. Change `kind: substitution` → `kind: sublimation_coupling` on this cross_era coupling.
2. Optionally surface the substitution relationship at the lineage layer (but per the author's own comment `successor_of: []`, the card explicitly denies a lineage chain — so the sublimation_coupling is the only correct encoding).

### Throughputs
- inputs: 4 (volunteer editor labor, prior secondary sources for citation, foundation donations, server-infrastructure electricity)
- outputs: 3 (**open_licensed_encyclopedia_articles [is_flow: true]**, **structured_data_via_wikidata [is_flow: true]**, **training_corpus_for_llms [is_flow: true]**)
- **3 Castells Flow throughputs** (all outputs):
  - open_licensed_encyclopedia_articles: programmer_machine_id = self, directionality: unidirectional, materiality: digital, temporal_signature: "near-real-time"
  - structured_data_via_wikidata: programmer_machine_id = self, directionality: bidirectional, materiality: digital
  - training_corpus_for_llms: programmer_machine_id = null (consumed as substrate by LLMs; no Wikipedia-side programmer), directionality: unidirectional, materiality: digital

### Couplings + CrossEraCouplings
- Intra-era `couplings`: 4 (owned_by[wikimedia-foundation], depends_on[creative-commons-licensing], **mutualistic_coupling[alphabet-platform-1998]**, template_for[wiki-software-ecosystem])
- `cross_era_couplings`: 4
  1. `cross_era:wikipedia-substitution-britannica` → `machine:encyclopaedia-britannica-1768`, kind: `substitution` **[P29 VIOLATION — should be `sublimation_coupling`]**, path_type: `semiotic`, confidence: 0.90 (file lines 258–268)
  2. `cross_era:wikipedia-substrate-provision-print-culture` → `machine:mm-print-culture-1450`, kind: `substrate_provision`, path_type: `semiotic`, confidence: 0.85
  3. `cross_era:wikipedia-adapted-inheritance-humboldtian-university` → `machine:humboldtian-university-1810`, kind: `adapted_inheritance`, path_type: `semiotic`, confidence: 0.78
  4. `cross_era:wikipedia-substrate-provision-public-libraries` → `machine:public-library-1850`, kind: `substrate_provision`, path_type: `corporeal`, confidence: 0.72

### State variables (card-level, 8)
`pluralism_index` (4.5 bits), `push_fragmentation_count`, `real_virtuality_saturation`, `heretic_density`, `capture_resistance_index`, `narrative_coherence`, `opp_strength`, `gravitational_weight`. All `[CANON]`.

### Phase snapshots (3)
- `snapshot:wikipedia-2001-2005-dm-dawn` (DM dawn) — 4 state vars; high `heretic_density: 0.65`, low `gravitational_weight: 0.25`
- `snapshot:wikipedia-2006-2014-dm-day` (DM day) — 5 state vars
- `snapshot:wikipedia-2015-2025-dm-day-late` (DM day) — 6 state vars; `pace_layer_mismatch_stress: true`, `regime_fragility_counter: 2`, `archetype_distribution` (continuation 0.45, collapse 0.10, disciplined 0.20, transformation 0.25), `signposts: [ai_summarization_referral_decline_50pct, ai_generated_content_detection_systematized, wikidata_supersedes_articles_as_primary_output]`

### Place fields
N/A.

### Provenance
- 4 distinct top-level sources (Reagle, Benkler, Atlas, Wikimedia Foundation). Snapshots also cite Castells, Rao.
- Entirely `[CANON]` at card level; 2 inputs flagged `[STUB] approximate` (foundation_donations quantity, server_infrastructure_electricity).

### Notable [STUB]/[EXTRAP] sites
- foundation_donations: `[STUB] approximate` on the ~$180M/yr donations figure
- server_infrastructure_electricity: `[STUB] approximate` (quantity null)

### Patches absorbed
- `mode_set`: YES (`[REF, ORG, ATT]`)
- `dm_current`: YES (`divergentism`)
- `lineage_substrate`: NO (set to null implicitly; uses `class_parent_id` instead since this is an instance-card)
- `double_click_error`: YES (`false` — explicitly resists "transparent transfer" claims via verifiability policy)
- `mutualistic_coupling`: YES (intra-era coupling to alphabet-platform-1998)
- `proletarianization_terminus`: NO (`proletarianization_risk: null`)

### Notable instances field
Explicit comment: "notable_instances NOT applicable: class_card=false". Correct discipline — instance cards do not enumerate their own instances.

### Extras worth noting
- `dynamics_model: abm` (peer-production best modeled as agent-based)
- 2 `organizational_history` entries (Bomis-hosted 2001–2003, WMF 501(c)(3) 2003–)
- `black_box_depth: 2` (very low — processes are transparent, edit history public). Sharp contrast with platform JSC at 8.

---

## 4. Bioregional Rewilding Initiative — LM-Dawn class card

- **Card id**: `machine:bioregional-rewilding-2020`
- **File path**: `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-validation/phase-1-TODO-cards/sample-cards/opus/LM/bioregional-rewilding-2020.yaml`
- **Top-level kind**: classes-first — `class_card: true`, `is_place: false`, `is_path: false`. LM-Dawn [EXTRAP] stress-test card.

### Bryant block
- `machine_type: corporeal`
- `substrate: [corporeal, animate, social]` (uses LM-distinctive `animate` substrate token)
- `plasticity: plastic`
- `has_interiority: true` (LM-distinctive: monitors its own ecological state)
- `actant_type: organization`
- `mode_set: [TEC, ATT, MOR, REL]` (REL = ceremonial/land-back framing, first-class per oq-6-11)
- `motor: null` **(LM HARD RULE: motor MUST be null per Wave 0 Q2, pitfall P1)**
- `motor_secondary: null`
- `heavy_or_light: heavy` (land-bound, embodied)
- `gravitational_weight: 0.18` (honest LM-Dawn value: weak gravitational pull as of 2026)
- `temporal_rate: 50.0`

### Era / phase / pace
- `parent_machine: LM`, `phase_in_parent: dawn`, `world_machine_phase: dawn`
- `pace_layer: nature` (Brand outer layer)
- `regime: chaotic` (Wave 0 LM trend)
- `machine_lifespan: 300` (Wave 0 LM trend value)

### TEP / cyclical / artifact
- `tep_paradigm_primary: tep6_ai_biotech` (`[EXTRAP]`), `tep_paradigm_secondary: null`, `tep_paradigm_contested: true`
- `tep_phase: irruption`, `tep_period: installation`
- `kondratiev_wave: K6` (`[EXTRAP]`), `kondratiev_phase: K_A`
- `secular_cycle_phase: disintegrative`, `collapse_mode: null`
- `wallerstein_position_geographic: contested`, `wallerstein_position_functional: semi_periphery`
- `dm_current: null` (correctly null — DM-specific field on LM card)
- `artifact_type_in_2026: live`

### Temporal
- `t_emerge: 1995` (Yellowstone wolf reintroduction proof-of-concept), `t_active_start: 2020` (post-COVID bioregional coalescence), `t_active_end: null`

### Lineage
- `successor_of: [machine:national-park-1872, machine:conservation-ngo-1960]` (both `[STUB-target]`)
- `preceded_by: []`
- `identity_lineage_id: lineage:conservation-to-rewilding-uuid-pending`
- `succession_type: crypto_continuation` (rewilding denies straight genealogy but structurally builds on infrastructure)
- `succession_date_range: [2010, 2025]`
- `typology_break_pattern: [substrate_addition, coupling_typology_shift, operational_grammar_collapse]`
- `lineage_substrate: hybrid` (institutional NGO charters + technical_memory sensor/restoration playbooks per oq-6-14)

### Throughputs
- inputs: 4 (degraded_industrial_land, keystone_species_reintroductions, indigenous_and_local_ecological_knowledge, **citizen_science_sensor_streams [is_flow: true]**)
- outputs: 3 (re-coupled_ecological_function, living_competence_in_place, redrawn_tenure_arrangements). All outputs `is_flow: false`.
- **1 Castells Flow throughput** (input): citizen_science_sensor_streams with programmer_machine_id = `machine:citizen-science-platforms-dm-2010` (cross-era programmer), volume: 1.0e6 obs/yr, latency: 86400.0 s, directionality: bidirectional, temporal_signature: batch, materiality: digital, is_blocked: false
- Multiple `[EXTRAP]` proxy mappings: `commodity: timber` used as approximation for soil/land/fauna because the Commodity enum lacks "fauna" (flagged for schema-extension)

### Couplings + CrossEraCouplings
- Intra-LM `couplings`: 2 (mutualistic_coupling[indigenous-land-back-2014], complements[bioregional-governance-2024]) — both targets `[STUB-target]`
- `cross_era_couplings`: 4 **(LM HARD RULE: ≥3 required; this card has 4)**
  1. `cross_era:rewilding-vs-industrial-agriculture` → `machine:industrial-agriculture-1850` (DM), kind: `parasitic_extraction`, path_type: `corporeal`, confidence: 0.65, programmer_machine_id = self (parasitic_extraction → non-null per Castells)
  2. `cross_era:rewilding-from-national-park-1872` → `machine:national-park-1872` (MM), kind: `adapted_inheritance`, path_type: `corporeal`, confidence: 0.70
  3. `cross_era:rewilding-with-citizen-science-platforms` → `machine:citizen-science-platforms-dm-2010` (DM), kind: `mutualistic_coupling`, path_type: `technological`, confidence: 0.60 (oq-6-5 patch: symmetric)
  4. `cross_era:rewilding-zombie-on-property-law` → `machine:property-law-westphalian-1648` (MM), kind: `zombie_dependency`, path_type: `semiotic`, confidence: 0.55
- All targets are `[STUB-target]` — none resolve yet

### State variables (card-level, 6)
- LM-canonical: `rewilding_fraction` (0.32), `capture_resistance_index` (0.62), `liveness_temporal_coupling` (0.60), `new_nature_density` (0.30) — all carry `pearl_rung: observational`, `time_window`, and mixed canon flags (`[CANON-definition; EXTRAP-2026-metric]` or `[CANON-framing; EXTRAP-2026-metric]`)
- Bridge state vars: `machine_lifespan` (300 years, `[CANON-trend; EXTRAP-LM-value]`), `regime` (chaotic, `[CANON]`)

### Phase snapshots (2)
- `snap:rewilding-2020-2030-dm-dusk-overlap` (LM dawn) — 4 LM state vars; `archetype_distribution` (transformation 0.55, continuation 0.20, disciplined 0.15, collapse 0.10); `pace_layer_mismatch_stress: true`; `regime_fragility_counter: 3`; **`brier_update`** block (prediction_id, forecast_value, realized_value: null, regime_tag: chaotic, forecast_style: fox, overconfidence_flag: false)
- `snap:rewilding-2050-lm-dawn-speculative` (LM dawn) — 4 LM state vars at lower confidence; `archetype_distribution` shifts toward transformation 0.65; year_uncertainty: 75 (deeper speculation); `brier_update.overconfidence_flag: true` (honest flag)

### Place fields
N/A (`is_place: false`), but the card does carry `jurisdiction_splits` (2 entries: Cascadia bioregion, European Rewilding Network jurisdictions) — typically a Place-style field repurposed here for trans-national governance scope.

### Provenance
- 7 distinct top-level sources (Rao, Wave-0, Wilson, Monbiot, Tsing, Estes, Stiegler; Kimmerer added inline on one input). Predominantly Medium / Medium-High confidence_class.
- Hybrid mix: `[CANON-framing; EXTRAP-LM-values]` at card level. ~60% of fields carry `[EXTRAP]` or mixed flags. Card confidence: 0.55.

### Notable [STUB]/[EXTRAP] sites
- Card-level `canon_flag: "[CANON-framing; EXTRAP-LM-values]"` — the schema-validation pattern: definitions canonical, 2026 metric values extrapolated
- All targets in couplings/cross_era_couplings marked `[STUB-target]` (none authored yet)
- citizen_science_sensor_streams volume/latency: `[EXTRAP]` order
- 2050 snapshot: low confidence (0.30), wide year_uncertainty (75), honest `overconfidence_flag: true`
- Commodity enum mapping (`commodity: timber` for land/fauna): flagged as schema-extension candidate

### Patches absorbed
- `mode_set`: YES (`[TEC, ATT, MOR, REL]` — uses LM-distinctive MOR/REL)
- `dm_current`: NO (correctly null for LM card)
- `lineage_substrate`: YES (`hybrid`)
- `double_click_error`: YES (`false` — rewilding practitioners reject "transparent transfer" of nature)
- `mutualistic_coupling`: YES (both intra-era and cross-era — to indigenous-land-back and citizen-science-platforms)
- `proletarianization_terminus`: YES (`proletarianization_risk: 0.20` LOW — rewilding REQUIRES living competence; not susceptible to inscription-only collapse)

### Extras worth noting
- `dynamics_model: abm`
- 2 `tool_set_generations` (2020s established + 2030s [EXTRAP] speculative)
- 1 `organizational_history` entry (federated NGO coalition)
- 4 `notable_instances` (Cascadia Rewilding Network, European Rewilding Network [promotion_candidate: true], Half-Earth Project, Indigenous-led Land Restoration Networks [promotion_candidate: true])
- `delanda_territorialization: 0.35` (low — rewilding deterritorializes industrial form); `delanda_coding: 0.45`; `black_box_depth: 1`; `purification_index: 0.20` (low — Latour-aware mixing of nature/culture)
- `phase_snapshots[*].brier_update`: stored but per card note scored under chaotic-regime suppression rules (§6.7)

---

## Summary observations for sub-subagent re-authoring

1. **JSC lineage chain**: Mercantile-1602 forward-links to Platform-1980 via `cross_era_couplings` (substrate_provision). Platform-1980 back-links to Industrial-1850 via `successor_of` + `cross_era_couplings.adapted_inheritance`. The intermediate Industrial-1850 card is not in this sample set but is the explicit hinge.
2. **Castells Flow throughput density** rises sharply by era: MM Mercantile = 0 flows, DM Platform = 3 flows, DM Wikipedia = 3 flows, LM Rewilding = 1 flow.
3. **CrossEraCoupling counts**: MM Mercantile = 3, DM Platform = 4, DM Wikipedia = 4, LM Rewilding = 4 (LM hard rule ≥3 met).
4. **Discriminator coverage in sample**: 3 class cards + 1 instance card; 0 places, 0 paths. Sub-subagents re-authoring under Pydantic should preserve this distribution.
5. **Wikipedia P29 violation**: file lines 258–268 — `kind: substitution` must become `kind: sublimation_coupling`. SuccessionType vs CrossEraCouplingKind are distinct enums; the author confused them.
6. **LM motor rule**: rewilding card correctly uses `motor: null`. Sub-subagent must preserve this and not auto-fill with a default.
7. **Patch coverage matrix** across the four cards:

| Patch | MM-JSC | DM-Platform-JSC | DM-Wikipedia | LM-Rewilding |
|---|---|---|---|---|
| mode_set | YES | YES | YES | YES |
| dm_current | n/a | YES (`late_modernity`) | YES (`divergentism`) | n/a (null) |
| lineage_substrate | no | YES (`hybrid`) | n/a (instance) | YES (`hybrid`) |
| double_click_error | no | YES (true) | YES (false, explicit) | YES (false, explicit) |
| mutualistic_coupling | no | no | YES (intra-era) | YES (intra + cross-era) |
| proletarianization_risk/terminus | no | null | null | YES (0.20) |
