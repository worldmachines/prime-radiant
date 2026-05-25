# Notes — research/01-ontology/latour-actor-network/findings.md

## Source

Bruno Latour, Actor-Network Theory — *We Have Never Been Modern* (1993), *Reassembling the Social* (2005), *An Inquiry into Modes of Existence* (2013, AIME); Callon (1986) "Some Elements of a Sociology of Translation"; Law (1992). Inherits Bryant's flat ontology and symmetry; adds (a) a typed *process* node for translation distinct from `add_path`, (b) `purification_index` as the load-bearing MM regime-level state variable, and (c) several refining typology fields on Machine/Path (`actant_type`, `coupling_kind` on Path, `black_box_depth`, `opp_strength`).

## Entities the schema must represent

- **Actant** (= Bryant Machine; any node, human or non-human, with symmetric ontological treatment). Latour adds `actant_type` enum including the boundary-crossing `quasi_object`.
- **Intermediary vs. Mediator** (refines Bryant Path): an intermediary transports input unchanged; a mediator *transforms* what flows through it. Encoded as new field `coupling_kind: {transport, transform}` on Path.
- **TranslationEvent** (NEW process node — not a structural edit, not a Path): captures the four-stage Callon process by which a coupling forms (or fails). Terminates by triggering `add_path` (success), no change (in-process), or `reroute_path` to a winning rival (betrayal). Fields:
  - `id: str` (namespaced, e.g. `"translation:pasteur-anthrax-1880"`)
  - `source_id: str` (required) — the actant establishing the OPP
  - `target_ids: list[str]` (required, ≥1) — actants being enrolled
  - `program: str` (required) — the problem definition that establishes OPP ("if you want X, pass through me")
  - `mediator_ids: list[str]` — interessement devices (instruments, texts, devices holding enrolled actors in position)
  - `current_moment: enum {problematization, interessement, enrolment, mobilization, stabilized, betrayed}` (required) — four Callon moments + terminal states
  - `opp_strength: float [0, 1]` (optional, derived) — indispensability of OPP; proxy: `1 − (count of viable alternative routes / total routes)`
  - `path_result_id: str` — id of Path created when `current_moment = stabilized`; null while in-process
  - `rival_translation_ids: list[str]` — competing TranslationEvent nodes; used to model betrayal via counter-translation
- **Modes of existence** — first-class node types (5) vs. emergent-property state variables (≥6) (from AIME, [EXTRAP from secondary sources]):
  - First-class (instantiated as Machine Cards): Technology [TEC], Politics [POL], Law [LAW], Organization [ORG], Attachment/Economics [ATT].
  - Emergent (state variables only, not separate nodes): Fiction [FIC] → `narrative_coherence`; Religion [REL] → `fiat_progress_credibility` + `purification_index`; Morality [MOR] → `ontological_doubt_prevalence`; Metamorphosis [MET] → `plasticity_demand` + `capture_resistance_index`; Habit [HAB] → `black_box_depth`; Reference/Science [REF] → `legibility_coverage` (partial).
  - Meta-modes (no schema instantiation): Reproduction [REP], Network [NET — ANT is the meta-model for the whole simulator], Prepositions [PRE], Double-Click [DC] — used as a detector flag (`purification_error: bool`) on nodes claiming unmediated access to nature.

## Relations the schema must encode

- **TranslationEvent → Path**: a successful `current_moment = stabilized` triggers `add_path(path_result)`. A `current_moment = betrayed` triggers nothing or `reroute_path` to the winning rival's path.
- **TranslationEvent → Machine state**: `current_moment = problematization` optionally triggers `update_state_variable(source_id, opp_strength)`. `current_moment = enrolment` implies `target_ids` are now `gravitational_type = satellite` relative to source.
- **`mediator_ids` → Path nodes**: mediators are interessement-device Paths with `coupling_kind = transform`.
- **Bryant's `add_path` describes the structural result; TranslationEvent describes the process**: they are complementary, not redundant. EditOps `add_path` is *what to do*; TranslationEvent is *what is happening*.
- **`purification_index` ↔ `mm_byproduct_load`**: causally linked. Higher `purification_index` → faster rate of *unacknowledged* hybrid production → faster accumulation of `mm_byproduct_load`. Transition predicate: `mm_byproduct_load = critical AND purification_index declining` → MM→DM transition (parliament-of-things pressure exceeds containment).

## Attributes / state variables

- **`actant_type: enum {human, organization, artifact, infrastructure, document, place, quasi_object}`** — on Machine. Replaces or extends Bryant's `substrate`; `quasi_object` is the Latourian addition for boundary-crossing entities (simultaneously natural, social, discursive).
- **`black_box_depth: int [0, ∞]`** — on Machine. 0 = transparent; high = deeply black-boxed. Recomputed (decreased) when crisis opens the box. Maps to AIME [HAB] mode.
- **`coupling_kind: enum {transport, transform}`** — on Path. Intermediary = transport; mediator = transform.
- **`opp_strength: float [0, 1]`** — derived on Machine. High = many actants must route through this node; vulnerable if alternative paths appear. Proxy: inverse count of viable alternative routes.
- **`purification_index: float [0, 1]`** — per polity (Place or Machine with `substrate = social`), `wave_source = "wave2_latour"`. **Definition**: strength of a polity's formal enforcement of nature/culture separation, measured against the actual density of hybrid actants it produces but refuses to acknowledge. NOT a measure of actual purity — modernity never achieves actual purity. Measures the *effort* to enforce the boundary, which paradoxically drives hybrid proliferation.
  - Measurable proxy: ratio of purification-enforcing governance instruments (independent scientific advisory processes forbidding political input; "depoliticized" regulator rulings) to hybrid-acknowledging instruments (environmental impact assessments, precautionary principle, multi-stakeholder co-production processes) per polity per decade.
  - Secondary proxy: count of contested jurisdictional cases where fact/value or nature/society boundary is explicitly adjudicated.
  - Historical signature: peak ~1750–1950 (MM Day: strong formal separation + maximal unacknowledged hybrid production); declining post-1970 (environmental law, bioethics, regulatory science studies institutionalizing hybrids); low under DM Day (hybrid acknowledgment normative).
- **`purification_error: bool`** — detector flag on machines claiming unmediated access to nature ([DC] double-click pathology).

## Vocabularies / enums

- `actant_type`: `human | organization | artifact | infrastructure | document | place | quasi_object`
- `coupling_kind` (on Path): `transport | transform`
- `current_moment` (on TranslationEvent): `problematization | interessement | enrolment | mobilization | stabilized | betrayed`
- AIME first-class modes (used as `actant_type` or `substrate` refinements): `[TEC], [POL], [LAW], [ORG], [ATT]`
- New EditOps for translation lifecycle:
  - `begin_translation(t: TranslationEvent)` — creates process node.
  - `advance_translation(id, new_moment)` — moves through four stages.
  - `complete_translation(id)` — calls `add_path`; closes process node.
  - `betray_translation(id, by_whom)` — closes with betrayal; logs which enrolled actor defected.

## Constraints

- TranslationEvent is a process node, NOT a structural edit. It does not appear in the graph topology; it appears in a process-log table.
- TranslationEvent `target_ids` requires ≥1 entry.
- TranslationEvent `current_moment` must transition through stages in order (problematization → interessement → enrolment → mobilization → {stabilized | betrayed}); state machine.
- `opp_strength` is derived (not directly editable).
- `black_box_depth` is recomputed on crisis events (translation betrayal, line_of_flight, etc.) — must be a hookable derived field.
- `purification_index` is per-polity, attached to Place or Machine with `substrate = social`.
- **Causal hookup constraint** (predictive rule):
  - `d(mm_byproduct_load)/dt ∝ purification_index × legibility_coverage`
  - Transition firing rule: MM→DM fires when `purification_index DECLINING AND mm_byproduct_load = critical`.
- `coupling_kind: transform` (mediator) Paths cannot be black-boxed away — must be modeled explicitly (Latour's deep methodological rule).
- All AIME-mode mappings to existing Wave 0/2 state variables ARE [EXTRAP from secondary sources] because AIME text not directly accessed — flag in schema documentation.

## Tensions / deferred decisions

- **AIME modes [EXTRAP]**: full text not accessed; all 15 mode mappings come from secondary sources only.
- **`black_box_depth` open**: no explicit recomputation algorithm; crisis-driven decrease is qualitative. Needs concrete update rule.
- **`coupling_kind: transform` modeling cost**: every transform-Path must be explicitly modeled in detail (no black-boxing), which inflates graph size — methodological tension with computational tractability.
- **Bryant's `relation_type` (symbiotic/parasitic/competitive/neutral) vs. Latour's `coupling_kind` (transport/transform)** — these are orthogonal axes on Path; both required, no conflict.
- **Many-to-one Machine → AIME mode mapping**: a single Machine might instantiate multiple modes simultaneously (a Court is [LAW] + [POL]); current encoding via `actant_type` allows only one — may need a multi-valued tag set.
- **`purification_index` measurement at historical scales**: precise per-polity per-decade enforcement-instrument ratios require legibility that pre-1800 data largely lacks; expect heavy [EXTRAP] flagging.

## Direct quotes worth preserving

- Causal predictive rule for MM→DM trigger: "the transition fires when `purification_index` is declining AND `mm_byproduct_load = critical` — i.e., when the suppression mechanism is failing at the same time as the byproduct pressure is maximal."
- Translation = the process; `add_path` = its structural result: "Bryant's `add_path` describes the structural result of two machines being coupled. Latour's translation describes the process by which that coupling is built — a process that can fail at any stage."
- Definition of `purification_index`: "The strength of a polity's formal enforcement of nature/culture separation, measured against the actual density of hybrid actants it produces but refuses to acknowledge."
- On the Latour-Rao mapping (CONFIRMED): "Latour deepens Rao: excess agency is not just more human groups but more *kinds of being*. A printed text persists as an actant even when the guild that built it dissolves. Technology enrollment is irreversible in a way social enrollment is not."
- IPCC mediator-chain example: 5 mediators (IPCC → COP → UNFCCC secretariat → national ministry → grid operator → utility regulator), each `coupling_kind = transform`, each a potential betrayal point — what Bryant would model as one path Latour expands to five.
- On three MM purification mechanisms: fact/value split (REF colonizes POL), legal/political split (LAW colonizes POL), science/society split (REF colonizes MOR).
