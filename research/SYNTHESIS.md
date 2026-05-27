# Research-Phase Synthesis v2 — Prime Radiant

**Author**: Supervisor (Claude Opus 4.7 / 1M context), 2026-05-25
**Inputs**: 30 accepted-merged findings.md files across Waves 0–7 + Phase 0 Pydantic v0.1 schema (`prime_radiant/schema.py`, 1489 lines; `prime_radiant/validators.py`, 230 lines) + 6 worked-example YAML cards (`data/cards/`)
**Purpose**: Close the research phase under the **cross-era structural prediction** spec (`WHAT_THIS_IS.md`; `RESEARCH_AUDIT_BRIEF.md`). Supersedes SYNTHESIS v1 (Venice-1500 within-era spike).

This document is concept-pinning. No `.py` / `.ts`. Treat each pinned field as the contract Phase 1 (Sonnet bulk card generation) must instantiate.

---

## 1. Project framing — cross-era prediction supersedes the Venice spike

The Prime Radiant's primary capability, as of 2026-05-23, is **cross-era structural prediction across Rao's three world-machine eras** (Modernity, Divergence, Liveness). Training corpus = curated Machine Cards spanning MM (1500–1900s industrial) and DM (1980–2026); held-out task = generate plausible LM (post-2025 Dawn) card stubs, score plausibility of human/model-proposed candidates, classify era/phase of an unlabeled card, and predict transition timing (`RESEARCH_AUDIT_BRIEF.md` §6.4 task taxonomy a/b/c/d, with (a) and (b) as headline weights).

The Northern Italy 1500→1600 backward-simulation spike, which framed Waves 0–5 and SYNTHESIS v1, is **retired** as the headline capability — it remains in `2026-04-27.md` as a historical reference, not a live target. The 23 Wave-0-through-5 findings remain valid (extending, not invalidating) because their handles (Bryant schema, Pearl SCM, Geels MLP, Perez TEP, Castells RVSI, Tetlock Brier, etc.) are era-agnostic.

Waves 6 and 7 (8 new findings total) close the cross-era audit gaps that Waves 0–5 left silent (`RESEARCH_AUDIT_BRIEF.md` §7 gaps 1–8 + supervisor-extra blockers A/B). Audit gap 5 (state-variable orthogonality / embedding-readiness) is deferred to MVP_PLAN Phase 2 as build-time empirical work, not research synthesis.

What follows pins the schema, the three generators, the snapshot-vs-lineage rule, the cross-era coupling typology, the atlas seed list, the validation scorecard, the phase-overlap mechanics, the Mesa boundary decision, the open questions, and the go/no-go.

---

## 2. Pinned Machine Card schema (v0.1)

The schema is no longer "candidate" — it is the law going forward. `prime_radiant/schema.py` (Pydantic v2, 19 models, 61 enums, 15 hard invariants + 7 soft warnings + P29 anti-pitfall) is the authoritative form; `prime_radiant/validators.py` adds 6 cross-card rules. 32/32 pytest pass on main; 6 worked-example YAML cards round-trip cleanly (Venice 1500 Place + JSC 3-card lineage chain + Wikipedia classes-first + bioregional-rewilding LM gauntlet).

This synthesis surfaces the schema's structure as a markdown table for the cross-era-prediction reader. The Python file is the source of truth; this table is human-orientation.

### 2.1 Top-level Machine (selected fields; ~70 fields total in Pydantic)

| Field | Type / enum | Cardinality | Source brief / Wave |
|---|---|---|---|
| `id` / `name` / `description` / `lifecycle_status` | str / LifecycleStatus | 1 | Bryant + Phase-0 |
| `class_card` / `is_place` / `is_path` | bool discriminators (mutually exclusive) | 1 | Bryant + Phase-0 |
| `wave_source` / `canon_flag` / `confidence` / `sources` (≥1 SourceCitation) | str / CanonFlag / Float01 / list | 1 / 1 / 0..1 / 1+ | Bryant + Wave 0 |
| `machine_type` / `substrate` (list) / `plasticity` / `has_interiority` / `actant_type` | MachineType / SubstrateType / PlasticityType / bool / ActantType | 1 / 1+ / 1 / 1 / 1 | Bryant (Wave 1) |
| `mode_set` (≥1) / `temporal_rate` / `gravitational_weight` / `gravitational_type` (DERIVED) | ModeCode / float / Float01 / GravitationalType | 0..n | Bryant + atlas-driven |
| `parent_machine` / `phase_in_parent` / `world_machine_phase` / `regime` / `pace_layer` | Era / Phase / WorldMachinePhase / Regime / PaceLayer | 1 | Wave 0 (anchor) |
| `machine_lifespan` / `motor` / `motor_secondary` / `heavy_or_light` | int(25..100_000) / Motor / Motor / HeavyOrLight | 1 / 0..1 / 0..1 / 0..1 | Wave 0 |
| `landscape_pressure` (list) / `pressure_response` / `transition_pathway` / `geels_level` | LandscapePressure / PressureResponse / TransitionPathway / GeelsLevel | 0..n | Geels (Wave 4) |
| `tep_paradigm_primary` / `tep_paradigm_secondary` / `tep_paradigm_contested` / `tep_phase` / `tep_period` | TepParadigm × 2 / bool / TepPhase / TepPeriod | 0..1 | Perez (Wave 3) |
| `kondratiev_wave` / `kondratiev_phase` | KondratievWave / KondratievPhase | 0..1 | CDWA (Wave 4) |
| `secular_cycle_phase` / `collapse_mode` | SecularCyclePhase / CollapseMode | 0..1 | Turchin + Tainter (Wave 2) |
| `wallerstein_position_geographic` / `wallerstein_position_functional` / `wallerstein_position_trajectory` | WallersteinPosition × 2 / list | 0..1 / 0..1 / 0..n | CDWA (Wave 4) |
| `dm_current` / `artifact_type_in_2026` | DMFourCurrent / ArtifactTypeIn2026 | 0..1 | Wave 0 + atlas |
| `t_emerge` / `t_active_start` / `t_active_end` / `dormancy_period_years` | int / int / int / int (DERIVED) | 0..1 / 1 / 0..1 / 0..1 | Bryant + atlas |
| `inputs` / `outputs` (each ≥1 Throughput) / `target` | list[Throughput] / str | 1+ / 0..1 | Smil (Wave 1) |
| `couplings` (intra-era) | list[Coupling] | 0..n | Bryant + atlas |
| `cross_era_couplings` | list[CrossEraCoupling] | 0..n; LM ≥1 (HF6 soft) | Wave 6 cross-era-coupling-typology |
| `successor_of` / `preceded_by` / `identity_lineage_id` / `succession_type` / `succession_date_range` / `typology_break_pattern` (list) / `lineage_substrate` / `class_parent_id` | list / list / str / SuccessionType / tuple / list[TypologyBreakPattern] / LineageSubstrate / str | 0..n | Wave 6 machine-substitution-lineage |
| `state_variables` (≥1; name ∈ CANONICAL_STATE_VARIABLE_NAMES) / `phase_snapshots` / `tool_set_generations` / `organizational_history` / `jurisdiction_splits` | list[StateVariable] / list[MachineSnapshot] / etc. | 1+ / 0..n | Wave 0 + Bryant + atlas |
| `delanda_territorialization` / `delanda_coding` | Float01 × 2 | 0..1 | DeLanda (Wave 2) |
| `black_box_depth` / `purification_index` / `double_click_error` / `opp_strength` | int / Float01 / bool / Float01 | 0..1 | Latour (Wave 2) |
| `proletarianization_risk` | Float01 | 0..1 | Stiegler-Sloterdijk via DM-Four oq-* |
| `place_id` / `contained_machine_ids` / `dynamics_model` | str / list / DynamicsModel | 0..1 / 0..n / 0..1 | Bryant |
| `notable_instances` (class cards only) | list[InstanceRef] | 0..n | atlas + Phase-0 |
| `semantic_emb` / `state_emb` / `graph_emb` (computed at Phase 2) | list[float] | 0..1 | MVP_PLAN |
| Place-extra (when `is_place=true`): `flows_in` / `flows_out` (both ≥1; §12.1.9) / `local_time_rate` / `stories_so_far` / `place_subtype` / `lat` / `lon` / `spatial_extent` / `scaling_state` / `power_geometry_position` / `gawc_tier` / `command_function_density` / etc. | various | as marked | Massey + West + Sassen (Wave 2/3) |
| Path-extra (when `is_path=true`): `source_id` / `target_id` / `path_type` / `path_mediation_kind` / `relation_type` / `bidirectional` / `flow_aggregation_level` / `programmer_machine_id` | various | as marked | Bryant + Castells (Wave 2) |

### 2.2 Key sub-models

- **`Coupling`** — intra-era. Open-vocabulary `kind` string per atlas §858. Fields: `id`, `target_id`, `kind`, optional `path_id`, `strength`, `severity_scalar`, `temporal_window`, `confidence`, `canon_flag`, `causal_kind`, `wave_source`.
- **`CrossEraCoupling`** — cross-era; closed enum `kind: CrossEraCouplingKind` (10 values; see §5). Required: `id`, `target_id`, `kind`, `path_type`, `temporal_window`, `strength` (Float01), `confidence` (Float01), `canon_flag`, `wave_source`. Optional: `severity_scalar`, `observable_signal`, `programmer_machine_id` (required for `parasitic_extraction` + `path_type=technological`; Castells), `causal_kind`. P29 anti-pitfall: rejects `SuccessionType` values misused as `CrossEraCouplingKind` (and vice versa on `Machine.succession_type`).
- **`MachineSnapshot`** — per-(era, phase, year-range) state record on a Machine; carries `state_variables`, `throughputs`, `coupling_strengths`, `class_agency_delta`, `archetype_distribution` (Dator; must sum to 1.0 ±0.01), Brander STEEPED + ranked_forces + CIA matrix + quadrant_scenarios + signposts + brier_update.
- **`TranslationEvent`** — top-level Latour primitive; carries `source_id` / `target_ids` / `program` / `mediator_ids` / `current_moment` / `opp_strength` / `path_result_id` / `rival_translation_ids`.
- **`StateVariable`** — `name` must be in `CANONICAL_STATE_VARIABLE_NAMES` (51-name closed registry §10) or alias-rewritten via the closed alias map (e.g., `heretic → heretic_density`).

### 2.3 The 22 atlas-driven schema absorbances

Wave 6 `dm-mm-industrial-stubs` produced 80 stubs and surfaced **22 schema-stress findings**. The Phase 0 schema absorbed most of these:

- **5 field failures absorbed**: `motor` extended (handled at card level via `motor_secondary` + `flywheel` patterns); `wallerstein_position` split into `_geographic` / `_functional` / `_trajectory`; `tep_paradigm` admits primary + secondary + `tep_paradigm_contested` bool for multi-paradigm cards; `heavy_or_light` retained (asymmetric handled via `motor_secondary` + per-input/output marking); `class_agency_delta` made per-snapshot.
- **3 enum gaps absorbed**: `historical` added to `ArtifactTypeIn2026`; `periphery_irruption` added to `Phase` (gramsci_gap retained); `EmergenceSubtype` enum added (`crowdsourced` | `meritocratic_hierarchy`).
- **3 coupling typology gaps absorbed into 10-value `CrossEraCouplingKind`**: `black_hole_dependency` (ASML→TSMC pattern), `tool_set_evolution_of` (Fed 1913 → Fed QE), `withholds_from` (export-controls).
- **7 class-vs-instance disagreements** resolved via `class_card: bool = True` default + `notable_instances: list[InstanceRef]` for class cards + `class_parent_id` for instance cards (Gold-Standard 3 cards; ICANN/IETF/W3C 3 bodies; Stablecoin instances; Chinese-AI-Labs class+instances; etc.).
- **4 granularity issues addressed**: `t_active_end` admits null for ongoing; `dormancy_period_years` derived; `organizational_history: list[OrganizationalForm]` for legal-form mutations; `jurisdiction_splits: list[JurisdictionSplit]` for ByteDance-style dual-jurisdiction cards.

Two round-trip surfaces from Phase 0 A.3 also patched the spec post-synthesis: S2 (`temporal_window` second element admits null for ongoing) and S3 (`SourceCitation` gains inline `notes` field). Five additional v0.2 candidates remain deferred (`implementation_notes.md` V2.1–V2.7 + 3 round-trip surfaces).

### 2.4 Architectural commitments (pinned across findings)

- **Cards are CLASSES by default**; instances are Massey-Place attachments via `notable_instances`. Place is the locus for `local_time_rate`, `flows_in/out`, `stories_so_far` (Massey, Wave 2).
- **LM Machines MUST have `motor=null`** (§12.1.2; Wave 0 Q2 invariant — LM has no characteristic motor by design).
- **`gravitational_type` is DERIVED** (PageRank over `gravitational_weight` in Phase 2; §12.1.3 — never settable by author).
- **`confidence < 0.5` ⇒ `canon_flag` must include `EXTRAP`** (§12.1.7).
- **`is_place` XOR `is_path`** (§12.1.1 — mutually exclusive).
- **Place Machines must have `flows_in` AND `flows_out` non-empty** (§12.1.9 — Massey identity-by-touch).
- **DAG acyclicity** across `successor_of` / `preceded_by` / `identity_lineage_id` chains (validators.py rule 1).
- **CrossEraCoupling target era must differ from source era** (validators.py rule 2).
- **Schema version = `0.1` literal on every Machine** (Pydantic default; bump triggers re-validation across data/cards/).

---

## 3. Three framework-native generators (composite policy)

`framework-native-generators/findings.md` (Wave 6) operationalized three cross-era generator predicates. The composite policy maps each to `RESEARCH_AUDIT_BRIEF.md` §6.4 tasks.

### 3.1 Generator signatures

- **Heretic-finder**: `find_heretic_sub_machines(day_machine_card, observation_year) → list[HereticCandidate]`. A heretic is an actor/sub-process operating under Dawn-Machine logic while nominally inside a Day-Machine institution: low enforcement cost, independent income route, oriented toward next-era optimization (variety for DM-heretics inside MM; capture-resistance for LM-heretics inside DM). 7-point structural test (`framework-native-generators §1`). Worked: Spinoza inside Dutch Republic 1660 [CANON]; LM-heretics inside DM-Day platforms (open-source ecosystem, useless-machine art, permacomputing).
- **Bug→feature inverter**: `predict_dawn_features_from_day_bugs(day_machine_card, observation_year) → list[FeatureCandidate]`. Four inversion mechanisms: (a) `load_becomes_feature` (MM excess_complexity → DM pluralism), (b) `byproduct_becomes_substrate` (MM excess information → DM data substrate), (c) `failure_becomes_affordance` (MM fiat_progress collapse → DM argument_of_progress), (d) `enforcement_becomes_protocol` (MM capture mechanisms → DM explicit/contestable protocols).
- **Machine-space adjacency (Hidalgo lift)**: `machine_adjacent_candidates(seed_machine_card, target_era, threshold_θ) → list[AdjacentMachine]`. Bipartite (machine × coupling-feature) graph; proximity φ over coupling-features; density ω = weighted count of seed's existing-couplings pointing at candidate's coupling-set. Worked: AWS 2015 → LM candidates with ω > 0.30 [EXTRAP].

### 3.2 Composite policy (mapped to §6.4 tasks)

| Task | Generator role | Composite weights (`framework-native-generators §4`) |
|---|---|---|
| **(a) generate stubs** | heretic-finder primary; bug→feature secondary; adjacency ranks | 40% heretic / 25% bug-feature / 35% adjacency, with TEP turning_point ×1.25 confidence boost when `triple_alignment_flag=True` |
| **(b) score plausibility** | adjacency primary (density ω = plausibility); heretic + bug→feature as positive priors | 50% adjacency / 25% heretic / 25% bug-feature |
| **(c) classify era/phase** | bug→feature for `parent_machine` inference; adjacency for `phase_in_parent` inference | 60% bug-feature / 40% adjacency |
| **(d) predict transition timing** | orthogonal — uses Wave 0 + Geels + ABM timing, not these generators | n/a; routes to Mesa-niche timing distribution |

### 3.3 Falsifiability sketch (cross-era backtest)

Train on MM cards through 1900; predict DM emergences 2000–2025. Supervision pairs include Spinoza→DM, Hume+Smith→DM, Linux, Wikipedia, AWS, smartphone platform, generative-AI inference. Per-generator expected hit rates per `framework-native-generators §5` are speculative [EXTRAP] until the backtest runs. The Wave 7 cross-era-validation-scorecard (§7 below) operationalizes the 5 MM→DM supervision items.

---

## 4. Snapshot-vs-lineage discrimination (`machine-substitution-lineage`)

`machine-substitution-lineage/findings.md` (Wave 6) pinned **two prediction modes** that the simulator must learn separately.

### 4.1 Discrimination rule (two necessary conditions for "same machine")

A pair of records belongs to the **same card** (snapshot mode) iff BOTH:

1. **Structural typing continuity** — `(input_categories, output_categories, machine_type, substrate, coupling_typology)` survive transformation. Operationally: ≤1 element of the 5-tuple changes between the two records.
2. **DeLanda operational grammar continuity** — `(territorialization, coding)` quadrant unchanged AND `relaxation_time / operational_period < 0.20` (the grammar persists fast enough to interpret the machine as the same assemblage at observation rate).

Otherwise, the pair belongs to **distinct cards** (lineage mode) linked by `successor_of` + `identity_lineage_id`, with `succession_type ∈ SuccessionType` (9-value enum: `substitution`, `adaptation`, `hostile_takeover`, `branching`, `merger`, `vestigial`, `crypto_continuation`, `de_alignment_reconfig`, `proletarianization_terminus`) and zero or more `typology_break_pattern ∈ TypologyBreakPattern` (6 patterns).

### 4.2 The 5 canonical lineage chains (Wave 6, all on disk in atlas)

- **JSC** (Joint-Stock-Company): Mercantile-1602 → Industrial-1850 → Platform-1980 (3 cards; `identity_lineage_id` = `jsc-lineage-cluster-1602`; succession_types: adaptation, substitution; round-tripped in Phase 0 worked-example set).
- **University**: Medieval-Bologna-1088 → Humboldtian-1810 → Platform-Bayh-Dole-1980 (+ LM Open-Knowledge [EXTRAP]).
- **CentralBank**: Wisselbank-1609 → Gold-BoE-1844 → Fiat-post-Nixon-1971 → Digital [EXTRAP] (4 cards; `crypto_continuation` flags after Bretton Woods).
- **Military**: Mercantile-1300 → Standing-Louis-XIV-1660 → Conscript-Levée-1793 → Drone&Cyber-2000 (4 cards, with `branching` at the end).
- **InfoSubstrate**: Scribal → Print-Gutenberg-1450 → NewspaperBroadcast-1830 → SocialPlatform-1995 → GenAI [EXTRAP] (5 cards).

### 4.3 Training-signal separation

Snapshot prediction = within-card MachineSnapshot trajectory (uses `phase_snapshots` field). Lineage prediction = cross-card successor proposal (uses `identity_lineage_id` cluster). The simulator must learn both modes; conflating them confuses the prediction surface. Open question (Wave 6 §"Open questions"): exact minimum break threshold + how to encode `succession_date_range` as a Pearl-compatible structural-edit event.

---

## 5. Cross-era coupling typology (10-kind enum + `substrate_jump` pathway)

`cross-era-coupling-typology/findings.md` (Wave 6) validated 6 canonical cross-era coupling kinds; Phase 0 schema synthesis added 4 more (atlas-driven absorbances + the `mutualistic_coupling` open-question recently used by Wave 7 phase-overlap-mechanics M09). The pinned `CrossEraCouplingKind` enum (10 values) is the closed vocabulary for `Machine.cross_era_couplings[*].kind`.

| Kind | Meaning | Worked example | Atlas / Wave-6 source |
|---|---|---|---|
| `zombie_dependency` | DM/LM machine depends on MM-Dusk infrastructure; MM cannot reproduce its own conditions | Uber rideshare ← post-Fordist labor pool ← MM-Ford-Motor-System | Wave 6 typology §1.1 |
| `adapted_inheritance` | Successor inherits ancestor's coupling structure with operational adaptation | DM platform-university ← Humboldtian (Bayh-Dole reterritorialization) | Wave 6 §1.2 |
| `hostile_inheritance` | Successor inherits coupling structure with explicit hostility / contest | Bitcoin ← central-bank-fiat (SEC/FinCEN enforcement target) | Wave 6 §1.3 |
| `parasitic_extraction` | Successor extracts value from ancestor without maintaining it (Castells: `programmer_machine_id` required if `path_type=technological`) | LLM-training-extraction ← knowledge-publishing-regime | Wave 6 §1.4 |
| `substrate_provision` | Predecessor provides operational substrate for successor (energy/material/identity) | AWS-cloud-platform → LM-llm-inference-platform-class (compute substrate) | Wave 6 §1.5 |
| `sublimation_coupling` | Successor renders ancestor's OPP phenomenologically irrelevant without active conflict | Mainframe→PC (Rao "brackets rather than subverts"); Wikipedia → Britannica | Wave 6 §1.6 (canonical) |
| `black_hole_dependency` | Successor concentrates dependency on a single ancestor that cannot be substituted | TSMC ← ASML EUV lithography (single-vendor lock) | Atlas-driven (`dm-mm-industrial-stubs` §3) |
| `withholds_from` | Predecessor actively withholds a flow / capability from successor | Export-controls regime → semiconductor capability denial | Atlas-driven |
| `tool_set_evolution_of` | Successor's tool-set IS a structural evolution of ancestor's | Fed-QE ← Fed-1913 (`tool_set_generations` trace) | Atlas-driven |
| `mutualistic_coupling` | Mutualistic — each machine improves the other's health while exchanging substrate | DM-platform × LM-creator-economy [Wave 6 deferred; Phase-0 admits; Wave-7 M09 used] | oq-* resolution; Wave 7 phase-overlap-mechanics M09 |

### 5.1 `substrate_jump` is a `TransitionPathway` value, NOT a coupling kind

This is the most common authoring confusion (P29 anti-pitfall surfaces it). `TransitionPathway` (Geels enum extended in Wave 6) admits: `transformation`, `reconfiguration`, `technological_substitution`, `de_alignment_re_alignment`, `substrate_jump`. The latter encodes corporeal→incorporeal (or reverse) Machine migrations distinctive to cross-era succession (music distribution vinyl→streaming; retail banking branch→mobile-native; postal→email→messaging; reverse: DM-conservation-science → LM-rewilding corporeal+animate substrate).

When a Machine migrates substrate cross-era, the **CrossEraCoupling** still uses one of the 10 `CrossEraCouplingKind` values (typically `substrate_provision` or `sublimation_coupling`); the **TransitionPathway** records that the structural form is a substrate-jump. The two fields encode different facts about the same transition. Wave 7 scorecard items H1 and H4 illustrate the trap (treated `substrate_jump` as `coupling_kind` and `succession_type` — invalid; see §10 v0.2 patch surface).

---

## 6. The 80-stub atlas (seed list for Phase 1)

`research/09-atlas/dm-mm-industrial-stubs/findings.md` (Wave 6) delivered 80 Machine-Card stubs in compact stub-block format. These are the seed list for `MVP_PLAN.md` §3 Phase 1 bulk card generation (Sonnet sub-subagents producing ~485 cards target; the 80 atlas stubs anchor the MM/DM core, the rest is hand-curated lateral coverage per `phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7). Target revised 2026-05-27 from ~360 → ~485 per user direction; MVP_PLAN.md §1.6 range 200-500.

### 6.1 Atlas composition

**40 MM-industrial (MM-01 to MM-40, 1750–1970) across 7 clusters**:

- Cluster A: British Empire (MM-01 British-Empire-State, MM-02 East-India-Company, MM-03 Indian-Colonial-Railway-State)
- Cluster B: German/European Industrial (MM-04 German-Imperial-Nation-State-1871, MM-05 Bismarckian-Welfare-Apparatus, MM-06 German-Chemical-Industry, MM-07 Krupp-Armaments, MM-08 Manchester-Cotton-Mill-Complex)
- Cluster C: US Industrial (MM-09 Standard-Oil, MM-10 Ford-Motor-System, MM-11 GM-Sloan-Era, MM-12 Bell-System-AT&T)
- Cluster D: Soviet + New Deal (Gosplan, US-New-Deal-Admin-State MM-14, USSR-MIC)
- Cluster E: MM Financial (Bank-of-England, Fed-1913, Gold-Standard, Bretton-Woods, IMF-World-Bank, NYSE)
- Cluster F: MM Logistics + Infrastructure (Container-Shipping, Interstate-Highway, Sears, Conscript-Army, Trucking, Electrical-Grid MM-27, Gas-Pipeline, Freshwater-Sanitation, Streetcar)
- Cluster G: MM Info + Non-Western (MM-31 Post-Humboldtian-Research-University, MM-32 Broadcast-Media-BBC-RCA, Wire-Services, MM-34 Industrial-Era-Patent-System, Britannica, Meiji, Qing, Ottoman, Zaibatsu, Electronics-Assembly)

**40 DM (DM-01 to DM-40, 1980–2026) across 3 clusters**:

- DM Platforms (Amazon, Google, Apple, Meta DM-04, ByteDance/TikTok DM-05, Tencent, Alibaba, Walmart, Uber DM-09, Airbnb)
- DM Cloud + Financial (AWS DM-11, Azure, Cloudflare, TSMC, ASML, SMIC, Foxconn, Visa-Mastercard, SWIFT, Fed-QE, BlackRock-Vanguard, Stablecoins, JPMorgan)
- DM Knowledge + Governance (Wikipedia DM-24, GitHub DM-25, StackOverflow, ArXiv DM-27, YouTube DM-28, X-Twitter, Linux DM-30, ICANN-IETF-W3C DM-31, IPCC, GDPR, COP, BRICS, OpenAI DM-36, DeepMind, Chinese-AI-Labs, Belt-Road, mRNA-Platform)

### 6.2 Atlas's role in Phase 1 + smoke tests

- **Phase 1 bulk generation** (Sonnet sub-subagents per `MVP_PLAN.md` §3, with `phase-1-TODO-cards/prompts/card-authoring-guide.md` as system prompt) expands each stub to a full Pydantic-validated YAML card. Targets ~485 cards (80 atlas stubs + 5 Wave-6 LM stubs + ~280 hand-curated geographic/MM-Day expansion + Wave-6 lineage-chain instances + ~120 lateral-lens cards across 18 clusters covering culture/cosmology/care/biophysical/criminal/subaltern/ecclesiastical/knowledge-infra/surveillance/gift/diaspora/space/Paths/cartel — see `phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7). Target revised 2026-05-27 from ~360 → ~485.
- **Cross-era coupling density** in the atlas: 49 MM→DM couplings across 80 stubs (≥1 per DM, average 1.2) — already supplies a non-trivial DAG for early simulator iteration.
- **Smoke-test seeds** for the scorecard (§7): hindcast items H1–H5 use MM-09 (Standard-Oil), MM-10 (Ford), MM-12 (Bell-System-AT&T), MM-34 (Industrial-Era-Patent-System), MM-31 (Post-Humboldtian-Research-University) as observation-year=1980/1987/1990/1995/2005 seeds; hold-out items P1–P5 use DM-11 (AWS), DM-04 (Meta), DM-31 (ICANN-IETF-W3C), DM-36 (OpenAI), DM-30 (Linux) as DM-Day seeds for LM-Dawn projection.

---

## 7. Cross-era validation scorecard (10 items)

`cross-era-validation-scorecard/findings.md` (Wave 7) operationalizes `WHAT_THIS_IS.md`'s falsifiability test. 5 MM→DM hindcasts (historically resolved, o=0/1) + 5 DM→LM hold-outs (stated horizon years, current best-evidence probabilities). Each item scored against the 3 generators (heretic-finder, bug→feature inverter, machine-space adjacency) with Brier scoring (BS ≤ 0.16 per-item PASS; ≤ 0.19 relaxed for 25+ yr horizons per long-horizon-calibration notes).

### 7.1 MM→DM hindcast items (all o=1)

| # | Item | Seed cards (observation year) | p | BS | PASS? | Coupling features |
|---|---|---|---|---|---|---|
| H1 | AWS / Cloud Compute Platform | bell-system-att (MM-12); corporate-data-center (1980) | 0.65 | 0.1225 | ✓ | `transition_pathway=substrate_jump` (atlas verified). [v0.2 patch: H1 originally also misuses `substrate_jump` as `coupling_kind`/`succession_type`; correct values are `substrate_provision` and `substitution` — see §10] |
| H2 | Linux / Open-Source Ecosystem | corporate-software-regime; university-research (1987) | 0.65 | 0.1225 | ✓ | `succession_type=crypto_continuation`; `coupling_kind=zombie_dependency` on MM-34 (ip-licensing-regime) |
| H3 | Wikipedia / Crowd-Edited Reference | encyclopedia-britannica; scientific-journal (1990) | 0.70 | 0.09 | ✓ | `coupling_kind=sublimation_coupling` to Britannica |
| H4 | Smartphone App Platform | bell-system-att; personal-computing; pager (1995) | 0.70 | 0.09 | ✓ | `transition_pathway=substrate_jump`. [v0.2 patch: same H1 issue applies] |
| H5 | Bitcoin / Decentralized Monetary Protocol | central-bank-fiat; internet-financial-infra (2005) | 0.55 | 0.2025 | ✗ | `succession_type=crypto_continuation`; `coupling_kind=hostile_inheritance` |

**MM→DM half = 4/5 PASS** (threshold ≥3/5). Diagnostic on H5 FAIL: adjacency peripheral-trap (ω(central-bank-fiat, bitcoin) ≈ 0.15 < θ=0.30). Recommended composite re-weighting: when heretic-finder fires AND ω < 0.30, reduce adjacency weight to ≤15%, elevate heretic to ≥50%. Same diagnostic applies to P5 below.

### 7.2 DM→LM hold-out items (all [EXTRAP], `motor=null`)

| # | Item | Seed | Horizon | p | Generator agreement |
|---|---|---|---|---|---|
| P1 | Open-Source LLM / Capture-Resistant AI Inference | hyperscaler-cloud-platform; open-source-ecosystem | 2030 | 0.40 | 3/3 generators agree HIGH |
| P2 | Decentralized Identity Protocol (W3C DIDs + VCs >100M users) | internet-infrastructure; national-identity-registry | 2032 | 0.30 | 3/3 agree MOD-HIGH |
| P3 | Rewilding Project Network (≥5% global land-use; reverse substrate_jump) | conservation-science; industrial-agriculture | 2040 | 0.25 | 2/3 agree HIGH (adjacency under-predicts) |
| P4 | Mutual-Aid Network at Scale (>500K participants in ≥2 OECD) | social-platform; nonprofit-regulatory-regime | 2040 | 0.20 | 2/3 agree MOD |
| P5 | Permacomputing Commons (<10W/user; >1M participants) | hyperscaler-cloud-platform; open-source-ecosystem | 2032 | 0.20 | 2/3 agree HIGH (adjacency disagrees — peripheral trap) |

**DM→LM half = 5/5 ≥2/3 generator coherence**. **AGGREGATE PASS** (MM→DM PASS AND DM→LM coherence ≥3/5).

### 7.3 Hookup to the autoresearch loop

Per `MVP_PLAN.md` §4, autoresearch optimizes system-prompt variants against weighted aggregate of tasks (a)–(d). This scorecard supplies the optimization target:

- **Task (a)** supervision triples: H1–H4 high-quality (PASS); H5 flags the peripheral-trap prompt-variant for A/B test.
- **Task (b)** pre-resolution metric: per-item generator-direction coherence (≥2/3 agree = plausibility PASS). P5's adjacency disagreement is the primary A/B test signal.
- **Resolution tracking**: archive `(p, observation_state_variables)` snapshot at 2026; score at resolution years (2030, 2032, 2040). Recalibrate composite generator weights (40/35/25) against Brier scores at each resolution.
- **Long-horizon discipline**: P3 + P4 (resolving 2040) use relaxed BS ≤ 0.19 threshold; P1 + P2 + P5 (resolving 2030–2032) retain BS ≤ 0.16. Items in `regime=chaotic-leaning` (all DM→LM) excluded from autoresearch agent re-weighting until they resolve (per `tetlock-superforecasting/findings.md` §Ensemble calibration tracker).

---

## 8. Phase-overlap mechanics (9 mechanisms across 3 pair regimes)

`phase-overlap-mechanics/findings.md` (Wave 7) operationalizes Wave 0's three-machine-overlap framing as a mechanism table. Each mechanism declares `coupling_kind` from the frozen 10-value enum (or notes `substrate_jump` as `transition_pathway`) and tags the responsible generator. 9 mechanisms total + 3 multi-card worked examples.

| Mechanism | Pair regime | Coupling | Generator tag |
|---|---|---|---|
| **M01** Zombie-Plasticity Drain | MM-Dusk × DM-Day | `zombie_dependency` | bug→feature inverter (c) failure_becomes_affordance |
| **M02** Credentialist-Legibility Trap | MM-Dusk × DM-Day | `hostile_inheritance` | machine-space adjacency |
| **M03** Scar-Tissue Niche Creation | MM-Dusk × DM-Day | `substrate_provision` via `substrate_jump` | bug→feature inverter (b) byproduct_becomes_substrate |
| **M04** Byproduct-Site Colonization | MM-Dusk × LM-Dawn | `substrate_provision` | bug→feature inverter (b) byproduct_becomes_substrate |
| **M05** Regulatory-Shadow Niche | MM-Dusk × LM-Dawn | `sublimation_coupling` | heretic-finder |
| **M06** Anti-Solutionist Backlash Amplifier | MM-Dusk × LM-Dawn | `sublimation_coupling` (transitive) | bug→feature inverter (c) failure_becomes_affordance |
| **M07** Platform-as-Heretic-Shelter | DM-Day × LM-Dawn | `substrate_provision` | heretic-finder (DM platform IS the Amsterdam) |
| **M08** Composability-Exposure Pipeline | DM-Day × LM-Dawn | `parasitic_extraction` / `substrate_provision`+`substrate_jump` | bug→feature inverter (d) enforcement_becomes_protocol |
| **M09** Attention-Overflow Absorption | DM-Day × LM-Dawn | `mutualistic_coupling` / `substrate_provision` (RVSI plateau) | machine-space adjacency |

### 8.1 Worked-example chains (atlas-grounded)

- **E1 University lineage**: MM-31 × DM-27 (arxiv) × LM-open-knowledge [EXTRAP]. M02 (credentialist-legibility trap) + M06 (anti-solutionist backlash) + M07 (platform shelter). `succession_type = adaptation → de_alignment_reconfig` on lineage backbone.
- **E2 Fossil-fuel lineage**: MM-09 (Standard-Oil) × DM-11 (AWS) × rewilding [EXTRAP]. M03 (scar-tissue) + M04 (byproduct-site colonization) + M07. `cross_era_coupling: substrate_provision` via `substrate_jump` on rewilding ← MM-09-lineage; `zombie_dependency` on DM-11 ← MM-27 (electrical grid).
- **E3 Information substrate**: MM-32 (broadcast) × DM-04 (Meta) × LM-llm-inference [EXTRAP]. M01 (zombie-plasticity drain) + M08 (composability exposure) + M09 (attention overflow). Wave 6 InfoSubstrate lineage chain (scribal→print→broadcast→social→GenAI) fully traced.

### 8.2 Hookup to Brander Stage 5

The 9 mechanisms provide the LLM edit agent's per-tick cross-era reasoning vocabulary. For any Machine with `cross_era_couplings` declared, the agent reads the coupling kind and the referenced machine's state variables, then emits `<|stress|>` / `<|signal|>` tokens with mechanism IDs (M01–M09) and `canon_flag`. The composite generator policy (§3) consumes these mechanism signals as input context for `<|new_machine|>` proposals.

The mechanism schema is operationally dense (`findings.md` 6782 words vs. 3500 ceiling — see §10 v0.2 note); content trimming would lose worked-example fidelity that the cross-era prediction task requires.

---

## 9. Mesa boundary decision — Option A picked

`mesa-abm/findings_v2.md` (Wave 7; Wave 5 `findings.md` preserved frozen) closes audit blocker B by picking **Option A: the Brander Stage 5 LLM edit agent owns ALL structural emissions; Mesa narrows to timing-only**.

### 9.1 Decision rationale (4 first-principles arguments)

1. **Pearl rung discipline cannot be delegated to ABM.** Mesa operates at Rung 1 (observational emergence); structural edits are Rung 2. Edge addition removes a conditional-independence assertion — DoWhy does not auto-re-check identifiability after `add_edge()`; cached estimates silently go stale. Concrete Prime Radiant counterexample: a Mesa-proposed `trade_network → literacy` edge invalidates an existing front-door proof for `printing_press → literacy → fiscal_system` by opening the back-door `printing_press ← trade_network → literacy`. A safe zone exists (strict-descendants-only edge addition) but requires full DAG traversal — the Rung-2 gate only Stage 5 LLM can provide.
2. **Framework-native-generators already own Stage 5 structural emissions** (`framework-native-generators §4`). Option B (relaxed Mesa boundary) creates competing structural-edit pipelines → duplicate proposals + conflicting edits + validation ambiguity. Option A eliminates these conflicts by design.
3. **Schema compliance requires LLM-level semantic understanding.** A valid stub satisfies `prime_radiant/schema.py §12.1` (lifecycle_status=`stub`; `parent_machine ∈ Era`; `phase_in_parent ∈ Phase`; ≥1 StateVariable in CANONICAL_STATE_VARIABLE_NAMES; ≥1 source; HF4 — `CrossEraCoupling.kind` must be from `CrossEraCouplingKind`, not `SuccessionType`). Numerical threshold-crossing cannot generate `coupling_kind = sublimation_coupling` vs `parasitic_extraction`.
4. **Published LLM+ABM systems confirm "LLM-proposes, engine-disposes"** (AgentSociety arXiv 2502.08691; Project Sid arXiv 2411.00114; GraphAgent-Generator arXiv 2410.09824; graph rectification arXiv 2510.04195). No published system gives the ABM rule engine autonomous authority to add novel node/edge categories at runtime.

### 9.2 Integration contract (per-tick)

```
PHASE 1 — Init: graph_state → Mesa.Model (Wave 5 contract, unchanged)
PHASE 2 — Run: N annual Mesa ticks (internal; no external calls)
PHASE 3 — Collect: DataCollector → update_state_variable (scalars only):
  niche_adoption_fraction, heretic_density, t_estimated_breakthrough
PHASE 4 — Threshold check:
  IF niche_adoption_fraction > 0.65 AND landscape_pressure.intensity > 0.65:
    emit <|stress|>niche_breakthrough_imminent@machine_id (perception log)
PHASE 5 — Stage 5 LLM edit agent:
  Reads: STEEPED + ABM perception log + Bryant full graph
  Runs: composite generator policy (heretic-finder → bug→feature → adjacency)
  Emits: <|new_machine|>, <|coupling|>, <|transition|>
  Routes: proposals/ (lifecycle_status=stub; not auto-merged)
```

### 9.3 Primitive-grammar emission contract

| Token | Owner | Constraint |
|---|---|---|
| `<\|new_machine\|>` | Stage 5 LLM only | JSON-validate §12.1 minimum fields |
| `<\|coupling\|>` | Stage 5 LLM only | `kind ∈ CrossEraCouplingKind`; source+target exist |
| `<\|transition\|>` | Stage 5 LLM only | year plausible given state variables |
| `<\|stress\|>` / `<\|signal\|>` | Mesa → perception log | StateVariable name in CANONICAL_STATE_VARIABLE_NAMES |
| `<\|machine\|>` / `<\|trace\|>` | Stage 5 LLM only | card_id exists in graph |

### 9.4 Worked tick example

`findings_v2.md §5` worked example: Simulation year 2025; seed = `machine:llm-platform-class` (DM-Day); state `heretic_density=0.09`, `landscape_pressure.intensity=0.71`, `niche_adoption_fraction` on open-source-AI sub-machine at 0.62 growing. Mesa ticks 2025–2030; tick 6 (2031) crosses 0.68 threshold. PHASE 4 emits `<|stress|>niche_breakthrough_imminent@machine:open-source-ai-class`. PHASE 5 LLM runs composite generator: heretic-finder identifies Meta/Llama team as heretic locus (low enforcement cost, independent income, capture-resistance orientation); bug→feature inverts DM `plasticity_demand > 3.5` → LM `capture_resistance_index`; adjacency ω≈0.40 > θ=0.30. LLM emits `<|new_machine|>{id: machine:open-source-ai-infra-class, parent_machine: LM, motor: null, cross_era_couplings: [{kind: sublimation_coupling, target: machine:llm-platform-class, confidence: 0.45, canon_flag: [EXTRAP]}], lifecycle_status: stub}` into `proposals/`.

---

## 10. Open questions and known limitations

### 10.1 Audit gaps — status

- **Gaps 1, 2, 6, 7, 8 + generator-function blocker A**: closed by Wave 6 (cross-era-coupling-typology, machine-substitution-lineage, dm-mm-industrial-stubs, framework-native-generators).
- **Gaps 3, 4 + blocker B**: closed by Wave 7 (cross-era-validation-scorecard, phase-overlap-mechanics, mesa-boundary-renegotiation).
- **Gap 5 (state-variable orthogonality / embedding-readiness)**: deferred to MVP_PLAN Phase 2 as build-time empirical work (cluster the 51 CANONICAL_STATE_VARIABLE_NAMES against a held-out card embedding to evaluate redundancy/missing axes). Not a research deliverable.

### 10.2 Wave 7 v0.2 patch surface (for Phase 1 / SYNTHESIS v3)

1. **Scorecard H1 + H4 substrate_jump misuse**: items use `coupling_kind=substrate_jump` and `succession_type=substrate_jump` in resolution criteria — both invalid (the value is only a `TransitionPathway` enum member). Correct: H1 `coupling_kind=substrate_provision` (or `sublimation_coupling`); H4 `coupling_kind=substrate_provision`; both `succession_type=substitution`; `transition_pathway=substrate_jump` is correct for H4. Root cause: brief §2 wording "substrate_jump cross-era coupling type" elided two distinct schema concepts. Does not affect generator-scoring analysis or autoresearch hookup.
2. **Brief word-budget under-calibration**: phase-overlap-mechanics required 6782 words vs. 3500 ceiling for 9-mechanism schemas + 3 worked examples + composition + tick procedure. Future Wave-N briefs with similar structure require ~5000-word ceilings.
3. **Wave 6 6-kind vs Phase 0 10-value enum reconciliation**: Wave 6 cross-era-coupling-typology described 6 canonical kinds and deferred `mutualistic_coupling` as open question; Phase 0 schema froze 10 values (added `black_hole_dependency`, `withholds_from`, `tool_set_evolution_of`, `mutualistic_coupling`). Wave 7 phase-overlap-mechanics M09 already used `mutualistic_coupling` (schema-valid). Future authoring guides should cite the 10-value list, not the 6.
4. **Phase 0 deferred v0.2 items** (`phase-0-DONE-schema/outputs/implementation_notes.md` V2.1–V2.7 + spec-iteration-notes.md S1, S4, S5): aggregate v0.2 patch surface of 7 schema-stress items + 3 deferred round-trip surfaces, to be batched after Phase −1 closure as a single schema-v0.2 release.

### 10.3 Open questions surfaced by Wave 6/7 findings (research-silent)

- **Minimum break threshold for lineage mode** (Wave 6 machine-substitution-lineage): how many of the 5 typing-tuple elements must change before snapshot→lineage flips? Currently "≤1 changes ⇒ snapshot; ≥2 ⇒ lineage" is heuristic; empirical study needed.
- **`succession_date_range` Pearl-compatible encoding** (Wave 6 lineage): lineage events are structural edits; their temporal extent needs do-calculus-compatible representation.
- **Reverse `substrate_jump` detection** (Wave 7 scorecard P3 + phase-overlap-mechanics): the generator policy was designed for corporeal→incorporeal; rewilding (DM-conservation-science incorporeal → LM corporeal+animate) under-performs adjacency. Dedicated detection pathway needed.
- **LM-LM interaction mechanics** (Wave 7 phase-overlap-mechanics §7): only one LM phase (Dawn) exists in 2026; LM-Day × LM-Dawn cannot yet be specified. Future wave when LM-Day machines materialize.
- **Premature retirement dynamic** (Wave 7 phase-overlap-mechanics §7; Rao "AI in World Machine Theory"): if AI crosses SOC threshold faster than DM-Day matures, M08/M09 may not have time to mature; current table assumes normal Day-phase progression.
- **Wave 0 Q4 — characteristic LM pathologies**: phase-overlap-mechanics §7 flags the risk of LM-Dawn machines absorbing too much MM-legacy coding grammar (mutual-aid formalizing as nonprofit re-codes under MM grammar). LM-equivalent of MM energetic zombie.
- **Calibration drift on DM→LM scorecard items**: empirical Brier floors at 25+ yr horizons sit at 0.18–0.19 per Mellers/Tetlock literature; relaxed threshold ≤0.19 applied for P3, P4. As resolution years approach, recalibrate composite generator weights against actual Brier scores.

### 10.4 Source-access caveats (carry-forward)

- Smil books not on disk; sub-subagents used open-access secondaries citing canonical Smil figures (Wave 1).
- Castells trilogy accessed via web synthesis (no local PDFs); page refs verified across multiple independent secondaries (Wave 2).
- Arrighi LTC + Beijing accessed via Wikipedia/secondary; China sectoral-core qualifier [EXTRAP from canonical Wallerstein but consistent with Chase-Dunn per-sector ops] (Wave 4).
- Rao Contraptions essays accessed via web fetch from Contraptions Substack (Waves 6, 7).

---

## 11. Go/no-go assessment for the cross-era prediction MVP

### 11.1 GO

The cross-era prediction MVP per `WHAT_THIS_IS.md` and `MVP_PLAN.md` is **GO**. Justification:

1. **Schema is law.** `prime_radiant/schema.py` Pydantic v0.1 + `validators.py` cross-card rules + 32/32 pytest + 6 worked-example cards round-tripping cleanly. Phase 1 has a hard contract to author against (`phase-1-TODO-cards/prompts/card-authoring-guide.md` + 16 sample cards across MM/DM/LM × Opus/Sonnet; Sonnet quality confirmed sufficient for bulk gen).
2. **Three generators are operationally specified.** Heretic-finder, bug→feature inverter, machine-space adjacency each have signature, pseudocode, worked historical example, training-data structure, failure modes, and a composite policy mapped to §6.4 task taxonomy. Stage 5 LLM edit agent has a concrete operating manual.
3. **Cross-era coupling typology is closed.** 10-value `CrossEraCouplingKind` enum + `substrate_jump` pathway; 5 canonical lineage chains; snapshot-vs-lineage discrimination rule; P29 anti-pitfall enforced at schema layer.
4. **80-stub atlas is the Phase 1 seed.** Concrete card IDs (MM-01 through MM-40 + DM-01 through DM-40 + 5 Wave-6 LM stubs) with 49 cross-era couplings already enumerated. Phase 1 expansion to ~485 cards (revised 2026-05-27 from ~360) is mechanical from this seed plus the lateral-lens clusters in `phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7.
5. **Validation scorecard is operational.** 10 items (5 hindcasts + 5 hold-outs) with explicit probabilities, resolution criteria using typed schema fields, per-generator scoring rubric, Brier thresholds. Hindcast half PASSES 4/5 on first construction (H5 Bitcoin FAIL diagnoses adjacency peripheral-trap; concrete prompt-variant A/B-test target for autoresearch).
6. **Phase-overlap mechanics are operationally specified.** 9 mechanism table + 3 multi-card worked examples (atlas-grounded). Brander Stage 5 has a per-tick cross-era reasoning vocabulary.
7. **Mesa boundary decision is pinned.** Option A; LLM-edit-agent owns structural emissions; Mesa is timing-only. Integration contract (PHASE 1–5) concrete; worked-tick example for open-source-AI-infra DM→LM 2031 demonstrates the full handoff.

### 11.2 Risks (documented, mitigated)

- **Autoresearch optimization may overfit to the scorecard's 10 items.** Mitigation: scorecard is calibration-grade for prompts, not for cards; Phase 4 rubric (`opus-card-quality-judge.md` 7 dimensions, 14 hard-fails, 16 soft-warnings) provides orthogonal card-quality signal.
- **DM→LM hold-outs do not resolve until 2030–2040.** Mitigation: pre-resolution generator-coherence metric (≥2/3 agree) supplies live signal; backtest items H1–H4 supply already-resolved training signal.
- **LM `motor=null` invariant under-tested.** Only 1 worked-example card so far (`bioregional-rewilding-2020` Phase 0 set). Mitigation: Phase 1 must include ≥10 LM cards to stress-test the invariant; sample-cards-vs-Sonnet calibration suggests this is feasible.
- **v0.2 patch surface (§10.2)**: 7 schema-stress items + 3 round-trip surfaces + Wave 7 patches (H1/H4 substrate_jump, enum reconciliation) to batch as schema v0.2 release after Phase 1 first 50 cards are validated.

### 11.3 Recommended next step

Phase 1 (`MVP_PLAN.md` §3) bulk Sonnet card generation against the pinned schema, seeded from the 80-stub atlas + 5 Wave-6 LM stubs + 5 Wave-6 lineage chains + 18 lateral-lens clusters (`phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7). Use `phase-1-TODO-cards/prompts/card-authoring-guide.md` (ready-to-paste system prompt) + `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md` (rubric) as the dispatch contract. Target: ~485 cards (revised 2026-05-27 from ~360; MVP_PLAN.md §1.6 range 200-500) validated against `prime_radiant/schema.py`, landing in `data/cards/`. Then Phase 2 (DuckDB+VSS embedding pipeline) + Phase 3 (HippoRAG-lite retrieval) + Phase 5 (Brander Stage 5 LLM edit agent + Mesa Phase 4 perception-log integration).

The research substrate is complete. The project moves to build.

---

**End SYNTHESIS v2.**
