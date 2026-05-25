# delta_report.md — Reconciliation of `schema_v0.1_draft.md` against the prescribed spec

**Author**: schema-synthesis agent
**Date**: 2026-05-24
**Sources reconciled against** (all read for the first time *after* §§1–6 of `schema_v0.1_draft.md` were committed):
- `MVP_PLAN.md` §2 Phase 0 (Pydantic-style schema sketch).
- `phase-0-DONE-schema/brief.md` Appendix A (prior prescribed mandatory fields + atlas top-5 fixes).
- `phase-0-DONE-schema/brief.md` Appendix B (prior reconciliation leans).
- `research/SYNTHESIS.md` §2 (Wave 0–5 consolidated schema baseline).

**User guardrail (recorded 2026-05-24 during Step 3)**: "I still regard your schema as probably better since it read all the research, so don't change just because you read that new source." Applied throughout: every deviation has an evidentiary rationale, not "the other source said so."

---

## §0 — Headline

The two specs **converge on the load-bearing skeleton**. Of the prior spec's ~45 mandatory fields, my independent synthesis reproduces ~43. Of the 5 reconciliations, **3 converge with the prior lean (Fed 3-card, Hume/Smith own-card, atlas split-out of ICANN/IETF/W3C); 1 diverges (coupling severity — I commit BOTH the kind and the scalar; prior leaned scalar-only); 1 is original to my draft (OpenAI single-card with `organizational_history` — no prior lean recorded).** Deviations cluster on three additions (TranslationEvent process node, `dynamics_model` per Machine, `causal_kind` per coupling) and one cleanup (renaming Latour's `coupling_kind` on Path to `path_mediation_kind` to avoid collision with the cross-era enum). The prior spec catches a small number of useful Place-level fields I missed (lat/lon, spatial_extent, power_geometry_position) and one Castells expansion (the 10-field Flow sub-class) — all incorporable without architectural impact.

---

## §1 — Convergences (validation signals)

Each line below is a field, enum, or decision that **my independent synthesis matched the prescribed spec on** — high-signal validation that the research-to-schema pipeline is reproducible.

### §1.1 Architectural commitments

| # | Convergence | Where prescribed | Where in my draft |
|---|---|---|---|
| C1 | Flat ontology: Machine is base; Place & Path are subclasses via `is_place` / `is_path` discriminators | SYNTHESIS §2.1, §2.8.1 | §1.1 |
| C2 | `gravitational_type` is derived/cached (PageRank-style); never set directly | SYNTHESIS §2.8.2 | §4-T19, §3.10 |
| C3 | Bryant primitives required on every Machine: machine_type, substrate, plasticity, has_interiority | SYNTHESIS §2.1 | §2.1 |
| C4 | Wave 0 required: world_machine_phase, pace_layer, regime, machine_lifespan | SYNTHESIS §2.1 | §2.1 |
| C5 | Time-unrolled DAG at 25-yr ticks (Pearl + Meadows reconciliation) | SYNTHESIS §2.8.4 | §4-T4, §2.19 EditOp `time_unroll` |
| C6 | Wave 0 variable names are canonical (closed registry) | SYNTHESIS §2.8.3 | §3.49 (50-name registry) |
| C7 | Classes-first card granularity; named instances when load-bearing | Appendix A | §1.2 |
| C8 | Phase-snapshot trajectory within Machine; lineage links across typology breaks | Appendix A | §1.3, §2.6 |
| C9 | Lineage DAG via `successor_of: list[str]` + `preceded_by: list[str]` (supports merger + branching) | Appendix A | §2.1, §1.3 |
| C10 | `identity_lineage_id` UUID shared across cluster | Appendix A | §2.1 |
| C11 | Multi-view embeddings: semantic (768d) + state (~50d) + graph (~64d) | Appendix A | §1.6 (referenced); see §3-T11 for embedding-field gap |
| C12 | Stub-validity gradient: `stub_flag` + lifecycle (proposed → reviewed → integrated) | Appendix A | §1.7, §3.32, §2.1 `lifecycle_status` |
| C13 | Per-field provenance: `sources` + `canon_flag_per_field` | Appendix A | §1.5, §2.8 |
| C14 | ABM emits ONLY `update_state_variable` (Mesa boundary rule) | SYNTHESIS §2.6 | §1.8, §2.19 |

### §1.2 Closed enums — exact value-set match

| # | Enum | Values matched | Prescribed in | My §3 |
|---|---|---|---|---|
| C15 | `MachineType` | `corporeal \| incorporeal` | SYNTHESIS §2.1 | §3.7 |
| C16 | `SubstrateType` | `inanimate \| animate \| cognitive \| social \| semiotic` | SYNTHESIS §2.1 | §3.8 |
| C17 | `PlasticityType` | `rigid \| plastic` | SYNTHESIS §2.1 | §3.9 |
| C18 | `GravitationalType` | `bright \| dim \| dark \| rogue \| satellite \| black_hole` | SYNTHESIS §2.1 | §3.10 |
| C19 | `PaceLayer` | `nature \| culture \| governance \| infrastructure \| commerce \| fashion` | SYNTHESIS §2.1 | §3.11 |
| C20 | `Regime` (Cynefin) | `clear \| complicated \| complex \| chaotic` | SYNTHESIS §2.1 | §3.3 |
| C21 | `WorldMachinePhase` | `dawn \| day \| dusk` | SYNTHESIS §2.1 | §3.2 |
| C22 | `PathType` | `corporeal \| technological \| semiotic \| energetic` | SYNTHESIS §2.3 | §3.12 |
| C23 | `RelationType` | `symbiotic \| parasitic \| competitive \| neutral` | SYNTHESIS §2.3 | §3.14 |
| C24 | `FlowType` | `energy \| matter \| information \| semiotic \| capital` | SYNTHESIS §2.4 | §3.15 |
| C25 | `KondratievPhase` | `K_A \| K_B` | SYNTHESIS §2.1 | §3.29 |
| C26 | `SecularCyclePhase` | `integrative \| disintegrative` | SYNTHESIS §2.1 | §3.27 |
| C27 | `TepPhase` | `irruption \| frenzy \| turning_point \| synergy \| maturity` | SYNTHESIS §2.1 | §3.24 |
| C28 | `GeelsLevel` | `niche \| regime \| landscape` | SYNTHESIS §2.1 | §3.26 |
| C29 | `FlowAggregationLevel` | `city \| metro \| sub_national \| national \| trans_national` | SYNTHESIS §2.1 | §3.41 |
| C30 | `GaWCTier` | `Alpha++ \| Alpha+ \| Alpha \| Beta \| Gamma \| Sufficiency` | SYNTHESIS §2.2 | §3.42 |
| C31 | Cross-era `CouplingKind` 6-value baseline | Appendix A | §3.19 (extended to 9 — see §2.5 deviations) |
| C32 | `substrate_jump` as a transition_pathway value | Appendix A | §3.22 |
| C33 | Wave 0 LM `[CANON]/[EXTRAP]` flag per-attribute | SYNTHESIS §2.5 | §1.5, §2.8 |

### §1.3 Atlas top-5 fixes

| # | Atlas fix | Prior recommendation | My implementation |
|---|---|---|---|
| C34 | `motor` (§3.1.3) → add `flywheel` | "Add `flywheel` as 4th enum value" | §3.4 — added; my motor enum is 5-valued (`pull \| push \| emergence \| flywheel \| null`) |
| C35 | `wallerstein_position` (§3.1.2) → geographic + functional | "Add `wallerstein_position_functional` + `wallerstein_position_geographic`" | §2.1, §3.30 |
| C36 | `tep_paradigm` (§3.1.1) → multi-value | "Make `tep_paradigm: list[TEPParadigm]`" | §2.1 — used two scalar fields (`primary` + `secondary`); functionally equivalent for the empirically-attested two-paradigm-span cases. See §2-D5 stylistic deviation. |
| C37 | Coupling severity (§3.3.9) | Prior lean: `severity_scalar` only | §2-D1 partial deviation — I committed BOTH the `black_hole_dependency` enum value AND `severity_scalar` (rationale §2-D1) |
| C38 | Fed `tool_set_evolution_of` (§3.3.10) | Prior position: REJECT, force separate cards | §5-R2 canonical answer is **three cards** (matches the prior position). I additionally *admit* `tool_set_evolution_of` as a non-canonical analyst override (§2-D2). |

### §1.4 The 5 reconciliations

| # | Reconciliation | Prior lean | My decision | Match? |
|---|---|---|---|---|
| C39 | R1: Coupling severity | `severity_scalar` over new kind | **BOTH** new kind + `severity_scalar` | Partial — see §2-D1 |
| C40 | R2: Fed Reserve | separate cards (lineage brief wins) | three separate cards (Fed-1913 / Fed-Fiat-1971 / Fed-QE-2008) | **Full match** |
| C41 | R3: Hume/Smith | its-own-card (DM-Dawn class card + cross-era couplings to MM host) | **Full match** — dedicated DM-Dawn intellectual-network class card with `parasitic_extraction` + `substrate_provision` cross-era couplings | **Full match** |
| C42 | R4: OpenAI | no prior lean recorded | single card + `organizational_history` sub-field | **Original** (no comparison) |
| C43 | R5: ICANN/IETF/W3C | no prior lean recorded; atlas recommended "1 class card + 3 instance stubs" | class card + 3 separate Machine cards (each as standalone with `lifecycle_status: stub`, linked via class card's `notable_instances`) | **Matches atlas explicit recommendation** |

### §1.5 Implementation-edge convergence

- `range` constraints on `temporal_rate ∈ [0.001, 1e5]` and `machine_lifespan ∈ [100, 100,000]`: prescribed in SYNTHESIS §2.1; partially in my §2.1 (temporal_rate captured; machine_lifespan range not explicit — see §3-T6).
- `EditOp` set including `add_machine`, `delete_machine`, `add_path`, `delete_path`, `change_throughput`, `split_machine`, `merge_machines`, `reroute_path`, `update_state_variable`: SYNTHESIS §2.6 matches my §2.19, plus I add Pearl extensions (`do`, `time_unroll`) and Latour translation lifecycle ops, also flagged in §2-D7.

**Verdict.** The pipeline reproduces. Where research is concrete, my synthesis lands on the same field set and enum values as the prior spec, with the same provenance, often to the level of identical enum value-strings. This is the strongest validation signal — independent passes converge.

---

## §2 — My deviations

Each numbered deviation: **what I proposed**, **what the prescribed spec proposed**, **why my reading of the research led elsewhere**, **next-move recommendation** (Hold the line / Accept prescribed / Escalate to user).

### §2-D1 — Coupling severity: both `kind` AND `scalar`, not just scalar

**What I proposed.** Add `black_hole_dependency` as a value in `CrossEraCouplingKind` (§3.19) AND add `severity_scalar: float ∈ [0.0, 1.0]` to both Coupling and CrossEraCoupling (§2.4, §2.5). Discriminator rule for promoting `substrate_provision` + high severity into `black_hole_dependency`: severity ≥ 0.85 + no viable alternative substrate Machine in the same `path_type` + substitution time-to-replace > 18 months under crisis pressure + target's `gravitational_type = black_hole`.

**What the prescribed spec proposed.** Appendix B reconciliation #1 prior lean: `severity_scalar` only; do NOT add a new coupling kind.

**Why my reading diverged.** Wave 9 atlas §3.3.9 frames the question as either/or but my read of Bryant Ch. 7 surfaces an existing `black_hole` value in `GravitationalType` — Bryant's typology already has a primitive for "single-node gravitational dominance." Treating ASML→TSMC as `substrate_provision` with severity 0.9 *blurs* the typological category (Bowker/Star infrastructural inversion, where the older provides but does not modify) with the singular-existential-dependency category (no alternative source exists). These are different things. Bryant's flat ontology prefers orthogonal categorical + continuous attributes; the schema preserves that preference.

**Recommended next move.** **Escalate to user**. The prior lean is defensible (one mechanism is parsimonious; promoting via thresholds keeps the analyst out of the categorization fight). My addition adds expressive power at the cost of an extra value the analyst must learn. The user is the right person to pick between parsimony and expressive granularity.

### §2-D2 — `succession_type` enum: 8 values, no `evolution`, no `substrate_jump`

**What I proposed.** §3.20 lists 8 values: `substitution | adaptation | hostile_takeover | branching | merger | vestigial | crypto_continuation | de_alignment_reconfig`. `evolution` is **deliberately dropped** (the Wave 1 lineage brief explicitly says gradual change is within-card by definition; if change is cross-card it has a discrete event and belongs in `substitution` or `adaptation`). `substrate_jump` is **not** a succession_type; it is a `transition_pathway` value (§3.22).

**What the prescribed spec proposed.** MVP_PLAN §2 sketch lists 5 values: `evolution | substitution | adaptation | hostile_takeover | substrate_jump`. Appendix A correctly cites the lineage brief's 8 types — there is an internal inconsistency in the prescribed spec between MVP_PLAN §2 (5 values, includes `evolution` and `substrate_jump`) and Appendix A (8 values per the brief).

**Why my reading diverged.** The Wave 1 lineage brief is the canonical source post-Wave-6. MVP_PLAN §2 was authored before Wave 6 landed; Appendix A reflects the corrected post-Wave-6 list. I followed the canonical brief.

**Recommended next move.** **Hold the line**. The deviation aligns with Appendix A and with the load-bearing brief. The MVP_PLAN §2 sketch is the out-of-date artifact. Flag the inconsistency to the user; the canonical answer is unambiguous.

### §2-D3 — `tep_paradigm` representation: two scalar fields, not `list[TEPParadigm]`

**What I proposed.** Two scalar fields: `tep_paradigm_primary` (required for MM/DM machines) + `tep_paradigm_secondary` (optional). Plus `tep_paradigm_contested: bool`.

**What the prescribed spec proposed.** Appendix A.2 #3.1.1 recommends `tep_paradigm: list[TEPParadigm]` with `tep_paradigm_primary = list[0]`.

**Why my reading diverged.** The atlas's empirically-attested cases (EIC tep1→tep2, British Empire tep2→tep3, Gosplan tep3→tep4, Electronics Assembly tep4→tep5, Bell Labs tep5-irruption-inside-tep4) span ≤2 paradigms. A list type is more general but introduces an ordering convention (list[0] = primary) that adds ergonomic friction. Two scalar fields are simpler when the empirical cardinality is bounded.

**Recommended next move.** **Escalate to user (stylistic)**. Both encodings carry the same data; the list form is more general (supports >2 paradigms if a future case surfaces); the two-field form is more ergonomic. User picks.

### §2-D4 — `tool_set_evolution_of` admitted as a non-canonical CrossEraCoupling kind

**What I proposed.** `tool_set_evolution_of` is admitted as a value in `CrossEraCouplingKind` (§3.19) AND `tool_set_generations` is admitted as a sub-field on Machine (§2.15). The canonical encoding for the Fed-1913 → Fed-Fiat-1971 → Fed-QE-2008 case is **three cards in a lineage** (§5-R2); `tool_set_evolution_of` is available for cases where the analyst keeps a single card and the change does not trigger the discrimination rule's typology-break minimum.

**What the prescribed spec proposed.** Appendix A.2 #3.3.10 explicitly **rejects** the proposal: "Prior position: REJECT this proposal. `machine-substitution-lineage` findings §5 Failure Mode 1 treats this as a typology break requiring separate cards."

**Why my reading diverged.** My §5-R2 *agrees* with the rejection for the Fed case (three cards). But I disagree with rejecting the value entirely. The lineage brief's discrimination rule sets a minimum-break threshold (≥2 typology break patterns OR primary output category change). Below that threshold, a tool-set evolution within a single institution is a legitimate within-card description for which a coupling kind may be useful. Examples: a narrowly-scoped tool change inside the BIS (Bank for International Settlements) from one risk-weight calculation method to another, or an internal change at the WTO from one dispute-settlement procedure to another. Neither of these meets the threshold; both could plausibly use `tool_set_generations` on a single card, and an analyst might want to express a within-card edge of kind `tool_set_evolution_of` between the predecessor-tool-set and the successor-tool-set generations.

**Recommended next move.** **Escalate to user**. The prior position is a hard reject; mine is admit-but-de-prefer. The user owns the decision.

### §2-D5 — `causal_kind` annotation on Coupling/CrossEraCoupling (new field)

**What I proposed.** `causal_kind: structural | behavioral | associational` field (§3.48) on both Coupling and CrossEraCoupling. LLM/sonnet-emitted couplings default to `associational`; supervisor promotion (via Pearl `do`-EditOp) advances to `behavioral`, then `structural`.

**What the prescribed spec proposed.** No equivalent field in MVP_PLAN §2 or SYNTHESIS §2. The prior spec uses `relation_type` (symbiotic/parasitic/competitive/neutral) on Path but does not carry a causal-rung tag.

**Why my addition.** §4-T5 in my draft: Wave 2 Pearl mandates DAG with structural-causal edges; Wave 2 framework-native-generators explicitly says "all generators operate associationally" until promoted. Without a `causal_kind` tag, LLM-emitted couplings would be silently treated as structural by Pearl-based queries, leading to spurious do-calculus claims. The tag is a discipline gate, not a new ontology.

**Recommended next move.** **Escalate to user**. The field adds rigor at modest schema cost. Could be deferred to v0.2 if the user prefers a thinner v0.1.

### §2-D6 — `dynamics_model` field on Machine (new field)

**What I proposed.** `dynamics_model: scm | sd | abm | hybrid` optional field on Machine (§3.36). LM machines with `self_organized_criticality_proximity` set should typically be `abm` or `hybrid`.

**What the prescribed spec proposed.** No equivalent field. SYNTHESIS §2.8.4 reconciles Pearl + Meadows via time-unrolling but does not let cards declare their dynamics model.

**Why my addition.** §4-T8 in my draft: framework-native-generators + Wave 2 Pearl + Wave 2 Meadows imply different machines fit different dynamics models. LM SOC requires ABM side-car (Wave 0 Open Question 8 forbids causal edges from push sources). Without a per-Machine annotation, the simulator must guess. The field is descriptive, not prescriptive.

**Recommended next move.** **Escalate to user**. Same as D5: adds rigor; could be deferred.

### §2-D7 — TranslationEvent as a top-level process node (new entity)

**What I proposed.** TranslationEvent (§2.10) is a top-level *process* node, distinct from Path/Machine/Coupling. It carries `current_moment ∈ {problematization, interessement, enrolment, mobilization, stabilized, betrayed}` (Callon state machine). Stabilized translations trigger `add_path`; betrayed ones trigger `reroute_path`.

**What the prescribed spec proposed.** SYNTHESIS §2.6 includes `transition_event` as an EditOp value (single op that carries `transition_pathway`) but NOT a full process node with state-machine semantics. Appendix A does not list TranslationEvent.

**Why my addition.** Wave 1 Latour brief is explicit: "Bryant's `add_path` describes the structural result; Latour's translation describes the process — a process that can fail at any stage." Encoding only the result loses the process information (specifically: which mediator betrayed; which rival translation won). For cross-era prediction tasks involving DM-Day platform translations (Facebook's translation of newspaper-as-advertising-substrate, IPCC's 5-mediator translation chain), the failure-mode information is load-bearing for prediction.

**Recommended next move.** **Hold the line**. Wave 1 Latour is canonical; the prescribed spec's omission is a gap. Flag for user awareness but don't accept the prior spec on this point.

### §2-D8 — Wave 9 atlas sub-entities (ToolSetGeneration, OrganizationalForm, JurisdictionSplit) + enum extensions

**What I proposed.** §2.15 `ToolSetGeneration`, §2.16 `OrganizationalForm`, §2.17 `JurisdictionSplit` as embedded list sub-entities on Machine. Plus enum extensions: `historical` value on `ArtifactTypeIn2026` (§3.31); `periphery_irruption` value on `Phase` (§3.2); `emergence_subtype: {crowdsourced, meritocratic_hierarchy}` (§3.44).

**What the prescribed spec proposed.** MVP_PLAN §2 sketch does not include any of these. Appendix A.2 (atlas top-5) covers `motor` flywheel, `wallerstein_position` split, `tep_paradigm` multi-value, coupling severity, and the Fed reconciliation — but not the §3.2 enum gaps and §3.5 granularity issues from the atlas.

**Why my addition.** Wave 9 atlas explicitly flags these in §3.2.6–§3.2.8 and §3.5.19–§3.5.22. Wave 9 atlas is the load-bearing schema-stress report; not absorbing its findings would force the next worked-example agent to either suppress information or re-open the schema.

**Recommended next move.** **Hold the line** for all atlas-derived additions. The prior spec's selective coverage of atlas findings is incomplete; my draft completes it.

### §2-D9 — Latour-specific Machine fields (`actant_type`, `purification_index`, `black_box_depth`, `opp_strength`, `purification_error`)

**What I proposed.** `actant_type: {human, organization, artifact, infrastructure, document, place, quasi_object}` (§3.18) as required field on Machine. Plus state-variable additions `purification_index`, `black_box_depth`, `opp_strength`, `purification_error` (§3.49 registry).

**What the prescribed spec proposed.** MVP_PLAN §2 and SYNTHESIS §2 do not include `actant_type` explicitly. SYNTHESIS does include some Latour material via `purification_index` reference in DM diagnostics but no canonical state-var registry entry.

**Why my addition.** Wave 1 Latour brief introduces these as load-bearing additions on top of Bryant. `actant_type` captures the `quasi_object` boundary-crossing case that Bryant's `substrate` enum does not (Bryant's substrate is "kind of stuff," not "kind of being"). `purification_index` is the MM-regime-level state variable that combines with `mm_byproduct_load` to produce the MM→DM transition firing predicate — without it, the predicate is unparsable.

**Recommended next move.** **Hold the line**. These are Wave 1 brief outputs; the prescribed spec's omission is a coverage gap.

### §2-D10 — Renaming Latour's `coupling_kind` on Path to `path_mediation_kind`

**What I proposed.** Rename Latour's Path-level `coupling_kind: {transport, transform}` to `path_mediation_kind` (§3.13, §2.3) to avoid collision with the cross-era enum `CrossEraCoupling.kind`. Both can coexist on the same edge representation.

**What the prescribed spec proposed.** SYNTHESIS does not catch this collision. The Latour Path field would carry the same name as the cross-era kind, requiring disambiguation in code (e.g. `path.coupling_kind` vs. `cross_era_coupling.coupling_kind`).

**Why my rename.** §4-T6 in my draft: the same field name carrying two different value-sets in two different contexts is error-prone. The semantic distinction (intermediary-vs-mediator on Path; era-relation on CrossEraCoupling) deserves different field names.

**Recommended next move.** **Hold the line**. The rename is purely an ergonomic cleanup; no data lost. Flag to user.

### §2-D11 — Castells/Sassen state-variables added to canonical registry

**What I proposed.** `real_virtuality_saturation` (RVSI), `time_regime: {clock, timeless}`, `identity_composition: dict[(legitimating, resistance, project), float]` (∆²), `expulsion_index`, `command_function_density`, `business_services_share`, etc. in the §3.49 registry.

**What the prescribed spec proposed.** SYNTHESIS §2.2 lists some Sassen fields on Place; Castells RVSI is mentioned in passing in §3 cross-finding diagnostics. The MVP_PLAN §2 sketch is light on Castells specifics.

**Why my addition.** Wave 5 Sassen and Wave 6 Castells briefs make these canonical for DM-Day analysis. The Castells RVSI threshold (`> 0.40`) is the empirical DM-Day fire threshold — load-bearing for cross-era prediction.

**Recommended next move.** **Hold the line**. Wave 5/6 briefs are canonical.

### §2-D12 — Closed `Commodity` enum (~30 values from Smil)

**What I proposed.** Closed enum §3.17 with ~30 commodity values from Wave 4 Smil (energy carriers: coal/oil/gas/electricity/biomass/nuclear/hydro/solar/wind; matter: steel/cement/ammonia/plastic/aluminum/copper/timber/charcoal; agriculture: grain/wool/cloth/food_kcal; capital: silver/gold/spice/capital_florin).

**What the prescribed spec proposed.** SYNTHESIS §2.4 lists Throughput with `flow_type` enum but `name` is a free-text str — no closed commodity registry.

**Why my addition.** Wave 4 Smil brief mandates closed commodity vocabulary for normalization and per-Place energy-balance predicate checks. Free-text would lose this.

**Recommended next move.** **Hold the line**. Open whether the Smil enum and Hidalgo SITC-4 codes need cross-walk (open question §6.8); v0.1 ships with Smil only.

### §2-D13 — Brander STEEPED + signposts on Snapshot

**What I proposed.** `steeped_catalog`, `ranked_forces`, `cia_matrix`, `quadrant_scenarios`, `developed_scenarios`, `signposts`, `brier_update`, `robust_strategies` as optional fields on `MachineSnapshot` (§2.6).

**What the prescribed spec proposed.** MVP_PLAN §2 and SYNTHESIS §2 do not include these. Brander brief Wave 3 landed after MVP_PLAN was authored.

**Why my addition.** Wave 7 Brander brief mandates per-snapshot STEEPED + signposts (signposts must persist ≥25 yr to be Brier-scored at the next tick).

**Recommended next move.** **Hold the line**. Required by Wave 7; all fields are optional so they don't bloat stub-validity cards.

### §2-D14 — `pearl_rung` discipline gate on EditOps and StateVariables

**What I proposed.** Every EditOp carries `pearl_rung ∈ {observational, interventional, counterfactual}`; ABM emissions are always `observational` (Wave 8 boundary). StateVariable optionally carries `pearl_rung` for rung-promotion tracking.

**What the prescribed spec proposed.** SYNTHESIS §2.6 enforces the ABM-only-`update_state_variable` rule but doesn't formalize the rung-tag.

**Why my addition.** Wave 2 Pearl brief + Wave 8 Mesa boundary together demand explicit rung gating. Without the tag, do-calculus claims could leak past the LLM/ABM boundary.

**Recommended next move.** **Hold the line**. Adds discipline at minimal cost.

### §2-D15 — `CalibrationRecord` per-Snapshot

**What I proposed.** Embedded `CalibrationRecord` per Snapshot (§2.14) with REL/RES/UNC decomposition, regime_tag, overconfidence_flag, fox/hedgehog classifier.

**What the prescribed spec proposed.** Confidence is per-card in the prior spec; no Brier-component decomposition.

**Why my addition.** Wave 7 Tetlock brief mandates Brier scoring with calibration suppression in complex/chaotic regimes. The Wave 7 brief is post-MVP_PLAN.

**Recommended next move.** **Hold the line**. Wave 7 is canonical.

### §2-D16 — `class_card: bool` vs. `class_or_instance: Literal["class", "instance"]`

**What I proposed.** Boolean `class_card` field (default true) plus `notable_instances: list[InstanceRef]` on class cards. Instance cards have `class_card=false`; their relationship to the class card is via the class card's `notable_instances` entries (each `InstanceRef` carries an optional `instance_id` pointing to the standalone instance card).

**What the prescribed spec proposed.** Appendix A.1: `class_or_instance: Literal["class", "instance"]` enum + `notable_instances: list[InstanceRef]` (only when class) + `instance_of: Optional[str]` (only when instance).

**Why my deviation.** Functionally equivalent. The boolean form is slightly simpler when the discriminator is binary. The enum form is slightly more extensible if a third value ever needs to be added (e.g., `meta_class`).

**Recommended next move.** **Escalate to user (stylistic)**. Both work; user picks. The `instance_of: Optional[str]` back-reference (in the prior spec) is something my draft does NOT carry on instance cards — see §6.18 open question; user may want it for query convenience.

### §2-D17 — `succeeded_by` / `succeeds` singular vs `successor_of` / `preceded_by` list

**What I proposed.** §2.1 — `successor_of: list[str]` and `preceded_by: list[str]` for DAG support (merger + branching).

**What the prescribed spec proposed.** MVP_PLAN §2 sketch: `succeeded_by: Optional[str]` and `succeeds: Optional[str]` (singular). Appendix A.1 correctly lists list form. The MVP_PLAN sketch is inconsistent with Appendix A.

**Why my list form.** Wave 1 lineage brief is explicit: DAG, not tree; list form supports merger (two predecessors → one successor) and branching (one → multiple). The singular form blocks both.

**Recommended next move.** **Hold the line**. The deviation aligns with Appendix A and with the canonical brief. Flag the internal inconsistency in the prescribed spec to user.

### §2-D18 — `stories_so_far` and Massey power_geometry on Place

**What I proposed.** `stories_so_far: list[StoryEntry]` (or `list[str]` per §6.10 open question) on Place. Plus `flows_in` and `flows_out` as REQUIRED identity carriers on Place (per Wave 1 Massey).

**What the prescribed spec proposed.** SYNTHESIS §2.2 includes `flows_in/flows_out` as Place fields (optional), `power_geometry_position` object, and `local_time_rate`. SYNTHESIS does NOT include `stories_so_far`.

**Why my partial deviation.** Massey identity-by-touch makes `flows_in`/`flows_out` REQUIRED (not optional) — my §2.2 enforces this. `stories_so_far` is a Massey output convention not directly in SYNTHESIS §2.2 — added per Wave 1 Massey notes; flagged open §6.10 because the boundary between schema-class and render-template is uncertain.

**Recommended next move.** **Hold the line on required `flows_in`/`flows_out`**. **Escalate on `stories_so_far`** (analyst utility unclear; could be a render template).

---

## §3 — Their catches (fields the prescribed spec includes that I missed)

These are gaps in my synthesis — fields or considerations the prescribed spec has and my draft does not. Each is classified: **incorporate** (a real gap to fix), **stack-level** (out of scope for the schema), or **over-specified** (defensible to omit).

### §3-T1 — `lat`/`lon` (WGS-84) on Place

**Source.** SYNTHESIS §2.2: `lat: float`, `lon: float`.

**My draft.** Place §2.2 has `flows_in`, `flows_out`, `local_time_rate`, `place_subtype`, `scaling_state`, Sassen sub-fields. No lat/lon.

**Classification.** **Incorporate**. Place-Machines representing actual geographic locations (Venice, London, Silicon Valley) deserve coordinates. Without lat/lon, spatial-proximity queries are blocked.

**Recommended addition.** Add `lat: Optional[float]` and `lon: Optional[float]` (WGS-84) to Place fields in §2.2. Optional because abstract Place-Machines (e.g. "the offshore-banking zone") may have no single coordinate.

### §3-T2 — `spatial_extent` on Place

**Source.** SYNTHESIS §2.2: `spatial_extent: enum {city, city-state, region, empire, continent}`.

**My draft.** Place §2.2 has `place_subtype` (4-value: generic / global_city / polity / region) but not `spatial_extent`.

**Classification.** **Incorporate**. `spatial_extent` and `place_subtype` carry orthogonal information — subtype is "what kind of Place" (global_city), extent is "how big" (city / city-state / etc.). Both are useful for retrieval and reasoning.

**Recommended addition.** Add `spatial_extent: enum {city | city_state | region | empire | continent}` as optional field on Place. Open whether to extend the enum (e.g., `bioregion` for LM placecards).

### §3-T3 — `power_geometry_position` object on Place

**Source.** SYNTHESIS §2.2: `power_geometry_position: object {mobility_score, connectivity_score, agency_over_flows}` per Massey.

**My draft.** Place §2.2 has `local_time_rate` (also Massey) but not the power-geometry object.

**Classification.** **Incorporate**. Massey's power-geometry is the structural Place-identity axis beyond local_time_rate; without it, Place-comparisons miss the "who has access to flows, who is acted upon by them" axis that is central to the Place ontology.

**Recommended addition.** Add `power_geometry_position: PowerGeometryPosition` sub-object on Place with three float fields (`mobility_score`, `connectivity_score`, `agency_over_flows`), all ∈ [0.0, 1.0].

### §3-T4 — Namespaced `id` convention

**Source.** SYNTHESIS §2.1: `id: str` with namespaced format `"machine:<name>-<year>"`.

**My draft.** §2.1: `id: str (kebab-case slug, era-clustered)`. Pin format unspecified.

**Classification.** **Incorporate** (clarification). The namespace prefix (`machine:`, `path:`, `place:`, `translation:`) disambiguates entity type when ids appear unqualified in primitive-grammar tokens like `<|machine|>CARD-ID<|/machine|>`.

**Recommended addition.** Specify in §2.1: `id` follows the pattern `<entity_type>:<kebab-slug>-<era-or-year>`. TranslationEvent §2.10 already uses `translation:` prefix; extend to all entities.

### §3-T5 — Range constraint on `machine_lifespan`

**Source.** SYNTHESIS §2.1: `machine_lifespan: int [100, 100,000]`.

**My draft.** §2.1 `machine_lifespan: int (years)` — no range.

**Classification.** **Incorporate**. The bounds rule out garbage values (negative; or 5-yr ephemera).

**Recommended addition.** §2.1: `machine_lifespan: int (years), required, range [100, 100_000]`.

### §3-T6 — Castells `Flow` 10-field sub-class

**Source.** SYNTHESIS §2.4: "Flow sub-class (Castells; 10 fields including `flow_type`, `volume`, `latency`, `directionality`, `origin_node`, `destination_node`, `control_actor`, `temporal_signature`, `materiality`, `is_blocked`)."

**My draft.** §2.7: Throughput has `is_flow: bool` and `programmer_machine_id: str` to mark Castells Flow but does not elaborate the 10 fields.

**Classification.** **Incorporate**. The 10 Castells fields carry information the schema otherwise loses (latency, blocking, directionality, materiality). For Castells's analytic claims to be re-derivable from the graph, Flow needs the full attribute set.

**Recommended addition.** Expand §2.7 Throughput with the additional fields, scoping them to `is_flow=true` rows: `volume`, `latency`, `directionality`, `origin_node`, `destination_node`, `control_actor`, `temporal_signature`, `materiality`, `is_blocked`. `flow_type` already exists.

### §3-T7 — `AdaptationEvent` as a separate entity

**Source.** Appendix A.1: `adaptation_events: list[AdaptationEvent]` where AdaptationEvent = `{year, description, new_motor?}`.

**My draft.** Within-trajectory shifts are captured by transitions between MachineSnapshots — each Snapshot's per-phase state implicitly defines an adaptation event at its `year_range` start. No separate `adaptation_events` entity.

**Classification.** **Stack-level concern**. My representation is informationally equivalent: an analyst can derive AdaptationEvent rows by diffing successive MachineSnapshots. The separate-entity form is more convenient for some queries (e.g. "what year did Machine X change motor?") but does not add information.

**Recommended next move.** **Flag to user** — they may prefer the explicit entity for ergonomic reasons. v0.1 omits; v0.2 can add as a derived view.

### §3-T8 — `MachineState` vs. `MachineSnapshot` naming

**Source.** Appendix A.1 calls it `MachineState`.

**My draft.** §2.6 calls it `MachineSnapshot`.

**Classification.** **Stylistic**. The `Snapshot` framing emphasizes the discreteness of phase-trajectory points; `State` framing emphasizes the per-phase carrier of state. Either works. I prefer `MachineSnapshot` because the carrier holds *more* than state (throughputs, archetypes, STEEPED, signposts).

**Recommended next move.** **Escalate to user (stylistic)**.

### §3-T9 — `is_place` and `is_path` listed as required fields

**Source.** SYNTHESIS §2.2 lists `is_place: bool` as required (✓ discriminator); §2.3 lists `is_path: bool` as required.

**My draft.** §2.1 lists both as required with default false. Match.

**Classification.** Match — not a catch. Listed for completeness.

### §3-T10 — `transition_event` as a distinct EditOp tied to `transition_pathway`

**Source.** SYNTHESIS §2.6: "A `transition_event` op carries `transition_pathway: ...` (Geels) when the edit changes `world_machine_phase` or `geels_level`."

**My draft.** §2.19 EditOp table does not include `transition_event` as a standalone op. `update_state_variable` would carry the phase change; `transition_pathway` is a Machine field set independently.

**Classification.** **Incorporate** (clarification). The prescribed spec ties a phase change to a Geels pathway selection in one op; my representation separates them. The combined op is ergonomically tighter.

**Recommended addition.** Add `transition_event` as a composite EditOp in §2.19 that bundles a `update_state_variable` (changing `world_machine_phase` or `geels_level`) with a `transition_pathway` setting.

### §3-T11 — Multi-view embedding fields on Machine

**Source.** Appendix A.1: `semantic_emb: list[float]` (768d), `state_emb: list[float]` (~50d), `graph_emb: list[float]` (~64d) explicitly on Machine.

**My draft.** §1.6 discusses multi-view embeddings architecturally; the field names are referenced. But §2.1 does not list them as Machine fields.

**Classification.** **Incorporate**. The three embeddings ARE fields on Machine (DuckDB stores them per row, per `MVP_PLAN §3` tech stack).

**Recommended addition.** Add to §2.1: `semantic_emb: Optional[list[float, length=768]]`, `state_emb: Optional[list[float, length≈50]]`, `graph_emb: Optional[list[float, length≈64]]` — all optional and computed in Phase 2, not authored.

### §3-T12 — Implementation-language decision deferred

**Source.** `phase-0-DONE-schema/brief.md` §5: user defers implementation language (Pydantic vs RDF + JSON-LD + OWL) to A.2.

**My draft.** §0 preamble: "A downstream agent translates to Pydantic v2 (or OWL/RDF + JSON-LD). The design is OWL-style — entities + properties + relations + cardinalities + closed vocabularies — so it lifts cleanly to either implementation."

**Classification.** Match. Listed for user awareness.

### §3-T13 — Validation gate: §3.5 from SUPERVISOR_PROMPT.md

**Source.** `phase-0-DONE-schema/brief.md` §4: "Apply the standard §3.5 validation gate (per `research/SUPERVISOR_PROMPT.md`)."

**My draft.** Not applicable to me — the validation gate is supervisor-side, not schema-synthesis-side.

**Classification.** Out of scope. Listed for completeness.

### §3-T14 — `confidence` ∈ [0,1] per Source

**Source.** Appendix A.1: `Source: {field_path, citation, confidence ∈ [0,1]}`.

**My draft.** §2.12 SourceCitation has `confidence_class: enum {High, Medium-High, Medium, Low}` (Wave 0 calibration anchors) but does not carry a float confidence.

**Classification.** **Incorporate** (the prior spec uses float per-source; Wave 0 uses ordinal per-anchor). Both are useful; the float per-Source is more granular and aligns with Tetlock-style scoring.

**Recommended addition.** Add `confidence: Optional[float ∈ [0.0, 1.0]]` to §2.12 SourceCitation. Keep the ordinal `confidence_class` for Wave 0 anchor compatibility.

### §3-T15 — `canon_flag_per_field: Dict[str, Literal["CANON", "EXTRAP"]]` on Machine

**Source.** Appendix A.1: `canon_flag_per_field: Dict[str, Literal["CANON", "EXTRAP"]]`.

**My draft.** Per-attribute canon_flag is encoded inline (StateVariable.canon_flag, Coupling.canon_flag, etc.) per §1.5 / §4-T11.

**Classification.** **Stack-level / representation choice**. Both representations carry equivalent information. The Appendix-A explicit dict is more compact for querying "give me all EXTRAP fields on this card"; the inline encoding is more localized. The user picks during Pydantic translation.

**Recommended next move.** **Flag to user**. Both work; my inline form aligns with per-attribute provenance; the dict form is a derived view.

---

## §4 — Recommended next moves (summary table)

Per-deviation and per-catch recommendation, with severity:

| ID | What | Recommendation | Severity |
|---|---|---|---|
| D1 | R1: both `kind` + `severity_scalar` | **Escalate** | High — load-bearing reconciliation |
| D2 | `succession_type` 8-value (no `evolution`) | **Hold the line**; flag MVP_PLAN/Appendix-A inconsistency to user | Medium |
| D3 | `tep_paradigm` two scalar fields | **Escalate** stylistic | Low |
| D4 | `tool_set_evolution_of` admitted-but-de-preferred | **Escalate** | Medium |
| D5 | `causal_kind` on coupling | **Escalate** (could defer to v0.2) | Medium |
| D6 | `dynamics_model` on Machine | **Escalate** (could defer to v0.2) | Medium |
| D7 | TranslationEvent process node | **Hold the line** | Low (gap in prior spec) |
| D8 | Atlas sub-entities | **Hold the line** | Low |
| D9 | Latour fields (actant_type, etc.) | **Hold the line** | Low |
| D10 | `path_mediation_kind` rename | **Hold the line** | Low |
| D11 | Castells/Sassen state vars | **Hold the line** | Low |
| D12 | Closed `Commodity` enum | **Hold the line** | Low |
| D13 | Brander per-snapshot fields | **Hold the line** | Low |
| D14 | `pearl_rung` discipline gate | **Hold the line** | Low |
| D15 | CalibrationRecord per-snapshot | **Hold the line** | Low |
| D16 | `class_card: bool` vs. enum | **Escalate** stylistic | Low |
| D17 | `successor_of`/`preceded_by` lists | **Hold the line**; flag MVP_PLAN inconsistency | Medium |
| D18 | `stories_so_far` on Place | **Escalate** | Low |
| T1 | `lat`/`lon` on Place | **Incorporate** | Medium |
| T2 | `spatial_extent` on Place | **Incorporate** | Medium |
| T3 | `power_geometry_position` on Place | **Incorporate** | Medium |
| T4 | Namespaced `id` convention | **Incorporate** (clarification) | Low |
| T5 | `machine_lifespan` range | **Incorporate** | Low |
| T6 | Castells Flow 10 fields | **Incorporate** | Medium |
| T7 | `AdaptationEvent` separate entity | **Flag** | Low (informationally equivalent) |
| T8 | `MachineState` vs `MachineSnapshot` | **Escalate** stylistic | Low |
| T10 | `transition_event` composite EditOp | **Incorporate** | Low |
| T11 | Multi-view embedding fields on Machine | **Incorporate** | Medium |
| T14 | `confidence: float` per Source | **Incorporate** | Low |
| T15 | `canon_flag_per_field: Dict` representation | **Flag** | Low |

**Incorporations needed before A.3 (validation agent) dispatch:** T1, T2, T3, T4, T5, T6, T10, T11, T14. These are 9 fields, all additive, no architectural impact.

**User-decision items for A.2:** D1, D3, D4, D5, D6, D16, D18, T8, T15. These cluster on three themes:
1. The 5 reconciliations (D1).
2. Adding optional discipline fields (D4 enum admission, D5 causal_kind, D6 dynamics_model).
3. Naming and representation choices (D3, D16, T8, T15, D18).

**Hold-the-line decisions** (the agent's research-grounded deviations from the prior prescribed spec): D2, D7, D8, D9, D10, D11, D12, D13, D14, D15, D17. These are 11 items, all grounded in Wave 1, Wave 7, Wave 8, or Wave 9 brief outputs that landed after MVP_PLAN §2 was authored. They should not be regressed.

---

## §5 — Cross-cutting observations on the prescribed spec

These are not deviations but meta-observations about the prescribed material, surfaced to inform the user's review.

### §5.1 The prescribed spec has internal inconsistencies

- **`succession_type` enum**: MVP_PLAN §2 lists 5 values (including `evolution`); Appendix A correctly lists 8 (no `evolution`). The MVP_PLAN sketch predates Wave 6 and is out of date.
- **`succeeded_by`/`succeeds` singular vs. `successor_of`/`preceded_by` list**: MVP_PLAN §2 uses singular; Appendix A uses list. The list form supports merger/branching; singular blocks them.

**Implication.** Appendix A is the authoritative version where conflicts exist. MVP_PLAN §2 should be considered an early draft.

### §5.2 The prescribed spec under-uses Wave 1 ontology + Wave 7 foresight

- Wave 1 Latour: TranslationEvent as process node (omitted in prescribed).
- Wave 1 cross-era-coupling-typology: 6-value kind enum (matched), but `path_mediation_kind` collision not caught.
- Wave 7 Brander: STEEPED + signposts per-Snapshot (omitted in prescribed).
- Wave 7 Tetlock: CalibrationRecord (omitted in prescribed).

**Implication.** The prescribed spec was authored before Wave 7 dispatched. Wave 7 outputs are absorbed into my draft.

### §5.3 The prescribed spec is generally lighter on enum values

The prescribed spec lists enum *types* but tends to under-enumerate values:

- `Commodity` (free str in prescribed; closed enum in mine).
- `actant_type` (not in prescribed; 7-value in mine).
- `LatourCurrentMoment` (not in prescribed; 6-value state machine in mine).
- `RitcheyCCA`, `DatorArchetype`, `TimeRegime`, `IncompatibilityType`, `EmergenceSubtype`, `PolityScope`, `InversionMechanism` (none in prescribed; all enumerated in mine).

**Implication.** The prescribed spec leaves enum value-sets implicit; the next agent (worked-example) would have had to make value-set decisions itself. My draft pins them.

### §5.4 No prior treatment of the 50-name canonical StateVariable registry

The prescribed spec enforces "Wave 0 variable names are canonical" (SYNTHESIS §2.8.3) but does not enumerate the closed registry. My §3.49 lists 50 names with wave_source and rationale. This is the load-bearing registry the schema enforces (per Wave 8 Mesa hard constraint).

**Implication.** The registry is a load-bearing artifact for the schema validation that no prior brief composes in one place. v0.1 closes that gap.

---

## §6 — User decision packet (for A.2 review checkpoint)

When the user reviews this draft + delta report, the explicit decision items in priority order:

1. **R1 (coupling severity)** — accept my "both kind + scalar" or prior lean "scalar only"?
2. **D4 (tool_set_evolution_of admission)** — admit-but-de-prefer (mine) or reject entirely (prior)?
3. **D5 (causal_kind on coupling)** + **D6 (dynamics_model on Machine)** — include in v0.1 or defer to v0.2?
4. **T1–T6, T10, T11, T14 (their catches)** — confirm incorporations (recommended for all).
5. **Stylistic choices**: D3 (tep_paradigm form), D16 (class_card bool vs enum), T8 (MachineState vs Snapshot naming), T15 (canon_flag per-field representation).
6. **Implementation language** (deferred per `phase-0-DONE-schema/brief.md §5`): Pydantic vs RDF + JSON-LD + OWL.
7. **Worked-example set** for A.3: Set α (Venice + JSC-Industrial + AWS) or Set β (Venice + JSC 3-card lineage + Wikipedia).

---

(End of `delta_report.md`. Schema synthesis terminal step. Awaiting supervisor §3.5 gate + A.2 user review.)
