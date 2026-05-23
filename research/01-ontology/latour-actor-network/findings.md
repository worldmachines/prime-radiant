# Findings — Bruno Latour, Actor-Network Theory
*Wave 2 / 01-ontology / latour-actor-network*
*Composed from notes files. All citations trace to notes/ sources.*

---

## ANT primitives and their schema mappings (vs. Bryant)

Bryant inherits Latour's symmetry principle and flat ontology directly. The residue is in the *dynamics*: Latour adds a theory of how networks form (translation), how they fail (betrayal, counter-translation), how they stabilize (black-boxing), and what the active suppression of hybrid acknowledgment costs a civilization (purification index). The static schema fields below are mostly additive; the operational handles in later sections are the load-bearing additions.

| ANT concept | Bryant equivalent | Residue: what Latour adds |
|---|---|---|
| **Actant** | Machine (any node, human or non-human) | Explicit symmetry principle; `actant_type` enum adds `quasi-object` as a first-class type for entities that cross nature/society |
| **Intermediary** | Path (pass-through coupling) | Latour distinguishes transport (unchanged throughput) from mediator (transformed); Bryant's Path has no `coupling_kind` field |
| **Mediator** | Path (no direct analog) | A mediator *transforms* what flows through it; must be modeled in detail, not black-boxed. Proposed `coupling_kind: {transport, transform}` on Path |
| **Translation** | `add_path` result-state | Latour adds the *process*: four sequential moments, failure modes, betrayal possibility. `translation_event` captures this (see §2) |
| **Black-boxing** | `gravitational_type = bright` (derived) | `black_box_depth: int` — how deeply nested a machine's internals are; crisis *reduces* this. Bryant has no depth field |
| **Obligatory Passage Point** | Bright node with many satellite dependencies | `opp_strength: float [0,1]` (derived) — indispensability of OPP; proxy: inverse count of viable alternative routes |
| **Modern constitution** | MM-level dynamics only | `purification_index: float [0,1]` per polity — the active enforcement of nature/society separation (see §3) |
| **Hybrid / quasi-object** | Any machine crossing substrate types | `actant_type = quasi-object` for machines simultaneously natural, social, and discursive; Bryant has no named type for this |
| **Mode of existence** | `substrate` type (partial match) | 15 AIME modes with distinct felicity conditions; only 5 are first-class nodes; others are emergent properties (see §5) |

**Proposed new schema fields** (not in Bryant v1):
- `actant_type: {human, organization, artifact, infrastructure, document, place, quasi_object}` — replaces or extends `substrate`; `quasi_object` is the Latourian addition for boundary-crossing entities
- `black_box_depth: int [0, ∞]` — 0 = transparent; high = deeply black-boxed; recomputed when crisis opens the box
- `coupling_kind: {transport, transform}` — on Path objects; intermediary = transport; mediator = transform
- `opp_strength: float [0, 1]` — derived on Machine nodes; high = many actants must route through this node; vulnerable if alternative paths appear
- `purification_index: float [0, 1]` — per polity (Place or Machine with `substrate = social`); see §3

---

## Translation as a typed sub-graph operation

### `translation_event` — required fields

Bryant's `add_path` describes the *structural result* of two machines being coupled. Latour's translation describes the *process* by which that coupling is built — a process that can fail at any stage. These are complementary: a completed `translation_event` terminates in an `add_path` call; a failed one terminates in no structural change or in a rival OPP winning.

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | `str` | ✓ | namespaced: `"translation:pasteur-anthrax-1880"` |
| `source_id` | `str` | ✓ | The actant establishing the OPP (doing the translating) |
| `target_ids` | `list[str]` | ✓ | Actants being enrolled; at least one required |
| `program` | `str` | ✓ | The problem definition that establishes OPP: "if you want X, pass through me" |
| `mediator_ids` | `list[str]` | — | Instruments, texts, devices that hold enrolled actors in position (the "interessement devices") |
| `current_moment` | `enum {problematization, interessement, enrolment, mobilization, stabilized, betrayed}` | ✓ | Four Callon moments + terminal states |
| `opp_strength` | `float [0,1]` | — | How indispensable the OPP is; proxy: 1 − (count of viable alternative routes / total routes) |
| `path_result_id` | `str` | — | The Path created when `current_moment = stabilized`; null while in-process |
| `rival_translation_ids` | `list[str]` | — | Competing `translation_event` nodes; used to model betrayal via counter-translation |

**How it sits alongside Bryant's EditOps**:
- `translation_event` is a *process node*, not a structural edit
- `current_moment = stabilized` → triggers `add_path(path_result)` 
- `current_moment = betrayed` → triggers nothing (or `reroute_path` to winning rival translation)
- `problematization` stage → optionally triggers `update_state_variable(source_id, opp_strength)`
- Bryant's edit language describes *what to do*; `translation_event` describes *what is happening* in network formation

**New EditOp**:
```
begin_translation(t: TranslationEvent) → creates process node
advance_translation(id, new_moment)  → moves through four stages
complete_translation(id)             → calls add_path; closes process node
betray_translation(id, by_whom)      → closes with betrayal; logs which enrolled actor defected
```

### Four moments — schema encoding

| Moment | Encoding in schema |
|---|---|
| **Problematization** | `translation_event.program` field; `translation_event.current_moment = problematization`; update `source.opp_strength` |
| **Interessement** | Add `mediator_ids` to the event; `current_moment = interessement`; these are Path nodes with `coupling_kind = transform` |
| **Enrolment** | `current_moment = enrolment`; `target_ids` now have `gravitational_type = satellite` relative to source |
| **Mobilization** | `current_moment = mobilization`; check that `target_ids` representatives are reliable; `betray_translation` available for any defecting target |

### Worked example: Carbon emissions reduction translation chain

- **Source** (OPP): `machine:ipcc-1988` — problematization: "climate policy must pass through our assessment reports"
- **Program**: UNFCCC Art.2 — defines all nations as needing to pass through IPCC findings to legitimate climate action
- **Mediator chain** (5 steps, each `coupling_kind = transform`): IPCC → COP (adds loss-and-damage politics) → UNFCCC secretariat (adds NDC compliance tracking) → national ministry (adds budget constraints, electoral cycles) → grid operator (adds engineering constraints) → utility regulator (adds ROE calculation, rate-case proceedings)
- **Betrayal potential**: US withdrawal from Paris = betrayal at step 3; utility regulatory capture = betrayal at step 5. Bryant would model this as one `path:ipcc-to-utility`; Latour shows 5 mediators, each a potential betrayal point, each transforming what flows.

---

## MM-as-modern-constitution: purification as state variable

### Three concrete MM purification mechanisms

**Mechanism 1 — Fact/value split (REF colonizes POL)**
Science speaks for "mute Nature" in political debates, removing the legitimacy of non-expert political subjects to contest technical facts. The MM state legitimates interventions by appeal to scientific expertise, formally severing the political from the ecological. Purification act: "this is a scientific question, not a political one." Example: 1960s French nuclear program — technical decision shielded from democratic deliberation. Result: nuclear-political-ecological hybrid proliferates without democratic accounting.

**Mechanism 2 — Legal/political split (LAW colonizes POL)**
Law presents itself as neutral procedural arbiter, claiming independence from political interest. MM's legal machine (courts, constitutions, property registries) encodes specific power relations while presenting as apolitical. Purification act: "rule of law, not rule of men." Example: early US labor cases (late 1800s) — courts strike down collective action as "restraint of trade," encoding a specific political order as legal neutrality.

**Mechanism 3 — Science/society split (REF colonizes MOR)**
Scientists produce facts that transcend social interest. In practice, laboratory results are co-produced with funding agencies, regulatory bodies, and publication systems. Purification act: peer review as proof of political disinterest. Example: pharmaceutical RCTs that simultaneously reflect market incentives, regulatory requirements, and publication bias while claiming to "follow the science."

### `purification_index: float [0,1]` — per polity

**Definition**: The strength of a polity's formal enforcement of nature/culture separation, measured against the actual density of hybrid actants it produces but refuses to acknowledge. *Not* a measure of actual purity — modernity never achieves actual purity. A measure of the *effort* to enforce the boundary, which paradoxically drives hybrid proliferation.

**Measurable proxy**:
- Primary: Ratio of purification-enforcing governance instruments (independent scientific advisory processes that forbid political input; "depoliticized" regulatory agency rulings) to hybrid-acknowledging instruments (environmental impact assessments, precautionary principle invocations, multi-stakeholder co-production processes) per polity per decade
- Secondary: Count of contested jurisdictional cases where fact/value or nature/society boundary is explicitly adjudicated (these mark moments where the boundary is under stress)
- Historical signature: peak ~1750–1950 (MM Day: strong formal separation + maximal unacknowledged hybrid production); declining post-1970 (environmental law, bioethics, regulatory science studies begin institutionalizing hybrids); low under DM Day (hybrid acknowledgment normative)

**Wave 0 hookup**:

Latour's core paradox: higher `purification_index` → faster rate of *unacknowledged* hybrid production → faster accumulation of `mm_byproduct_load`.

| `purification_index` | `mm_byproduct_load` | System state |
|---|---|---|
| HIGH (0.7–1.0) | high → critical | MM Dusk: purification enforcement failing; hybrids erupting as uncontainable political objects |
| DECLINING (0.3–0.7) | critical → high | MM→DM transition: parliament-of-things pressure; hybrids begin getting representation |
| LOW (0.0–0.3) | low or moderate | DM Day: hybrid acknowledgment normative; `purification_index` as MM-zombie flag |

```
purification_index: float [0,1]
  wave_source: "wave2_latour"
  hookup: mm_byproduct_load (Wave 0 canonical)
  direction: purification_index HIGH → mm_byproduct_load accumulates faster
```

---

## Hybrids ↔ MM hidden by-products: testing the mapping

| Rao by-product | Wave 0 variable | Latour hybrid form | Confirmed/Refuted | Mechanism |
|---|---|---|---|---|
| **Excess agency** (more actor types than can be integrated) | `excess_complexity_index` (int) | Actor-multiplication via enrollment: each new technical system adds non-human actants with their own programs | **CONFIRMED** | Latour deepens Rao: excess agency is not just more human groups but more *kinds of being*. A printed text persists as an actant even when the guild that built it dissolves. Technology enrollment is irreversible in a way social enrollment is not. |
| **Excess information** (more than can be interpreted in one framework) | `narrative_coherence` declining | Reference chain proliferation: each scientific inscription is a mediator that transforms what it carries; synthesis across heterogeneous chains is structurally impossible past a threshold | **CONFIRMED** | Information excess is structural, not quantitative. Narrative coherence must decline because synthesis requires treating inscriptions as intermediaries — which they are not; they are mediators. |
| **Excess scale** (more than can be narrated in one framework) | `mm_byproduct_load = critical`; `push_fragmentation_count` | Hybrid scale-crossing objects (ozone hole, climate, supply chains): simultaneously molecular + regional + planetary + historical; cannot be contained within any single purification boundary | **CONFIRMED** | Scale hybrids span multiple ontological registers simultaneously. No single purification move can contain them — explaining *why* MM→DM is narrative exhaustion: the hybrid objects resist single-register narration. |

**Verdict**: The mapping holds. Rao's three by-products are the political-economic phenomenology of what Latour predicts from first principles. Causal arrow: high `purification_index` → unacknowledged hybrid accumulation → all three by-product forms simultaneously → `mm_byproduct_load = critical`.

**Proposed simulator interface**:
```
mm_byproduct_load (Wave 0, enum: low|moderate|high|critical)
purification_index (Wave 2, float [0,1])
Rate: d(mm_byproduct_load)/dt ∝ purification_index × legibility_coverage
Transition: mm_byproduct_load = critical AND purification_index declining
  → MM→DM transition (parliament-of-things pressure exceeds containment)
```

---

## Modes of existence: first-class vs. emergent

Based on `notes/aime-modes.md`. [EXTRAP from secondary sources — AIME text not directly accessed.]

**First-class nodes** (instantiate as Machine Cards with id, substrate, throughputs):

| Mode | Abbr | Machine type / substrate |
|---|---|---|
| Technology | [TEC] | `machine_type = corporeal`, `substrate = inanimate` or `cognitive` |
| Politics | [POL] | `substrate = social`, governance machines |
| Law | [LAW] | `substrate = semiotic`, legal machines (codes, courts, registries) |
| Organization | [ORG] | `substrate = social`, bureaucratic machines |
| Attachment / Economics | [ATT] | `substrate = social` + `semiotic`, capital-flow machines |

**Emergent properties** (encoded as state variables on machines, not separate nodes):

| Mode | Abbr | Wave 0 / Wave 2 variable |
|---|---|---|
| Fiction | [FIC] | `narrative_coherence` (Wave 0) |
| Religion | [REL] | `fiat_progress_credibility` (Wave 0) + `purification_index` (Wave 2) |
| Morality | [MOR] | `ontological_doubt_prevalence` (Wave 0 DM variable) |
| Metamorphosis | [MET] | `plasticity_demand` (Wave 0 DM) + `capture_resistance_index` (Wave 0 LM) |
| Habit | [HAB] | `black_box_depth` (proposed Wave 2 field) |
| Reference/Science | [REF] | `legibility_coverage` (Wave 0) — partially; full REF chain would require sub-machine for inscription apparatus |

**Special meta-modes** (no schema instantiation needed):
- [REP] Reproduction → background condition on all machines; operationalized via `machine_lifespan` and temporal reproduction fidelity
- [NET] Network → the simulator's own graph topology; ANT is the meta-model for the whole system
- [PRE] Prepositions → abstract crossing operator; no schema field needed
- [DC] Double-Click → pathological mode; useful as a *detector flag* (`purification_error: bool`) on machine nodes that are claiming unmediated access to nature (= MM constitution in action)

---

## What ANT gives that Bryant doesn't (≥2 additions)

### Addition 1 — Translation as process operation (`translation_event`)

Bryant has `add_path` (result) but no operation for the *process* by which paths form and fail. `translation_event` with four sequential moments adds:
- **Failure modeling**: paths can be attempted and betrayed; network formation is contingent, not automatic
- **OPP detection**: the `program` field makes explicit which actant is claiming to be the obligatory passage point
- **Instability source**: rival translations and betrayal explain *why* previously stable black-boxed paths suddenly fail (regime transition events in Wave 0)

Schema additions: `TranslationEvent` entity; new EditOps `begin_translation`, `advance_translation`, `complete_translation`, `betray_translation`; `coupling_kind: {transport, transform}` on Path; `opp_strength: float` on Machine.

### Addition 2 — `purification_index` as regime-level state variable

Bryant's schema has no state variable for the active *suppression* of hybrid acknowledgment. This is the mechanism driving `mm_byproduct_load` accumulation — but it is absent from Bryant's ontology. `purification_index` is the specifically Latourian addition:

- It captures the *gap* between a polity's formal ontological claims (nature and society are separate) and its actual practice (hybrid production at maximum rate)
- It predicts the MM→DM transition trigger more precisely than any Wave 0 variable alone: the transition fires when `purification_index` is declining AND `mm_byproduct_load = critical` — i.e., when the suppression mechanism is failing at the same time as the byproduct pressure is maximal

Schema addition: `purification_index: float [0,1]` as a Wave 2 StateVariable on polity-level Place or Machine nodes; `wave_source = "wave2_latour"`.

**Additional schema additions**:
- `black_box_depth: int` — crisis as box-opening event (no analog in Bryant)
- `coupling_kind: {transport, transform}` — distinguishes intermediary paths from mediating ones
- `actant_type = quasi_object` — names boundary-crossing machines Bryant allows but does not type

---

## Source index

### Read by sub-subagents (delegated — long books)

| Source | Notes file | Sub-subagent access method |
|---|---|---|
| Latour, *We Have Never Been Modern* (Harvard UP, 1993) | `notes/whnbm.md` | Web search + secondary literature (no local file); 10 sources accessed |
| Latour, *Reassembling the Social* (Oxford UP, 2005) | `notes/reassembling.md` | Web search + secondary literature (no local file); 12 sources accessed |

### Read directly by this agent (web + local)

| Source | Notes file | Method |
|---|---|---|
| Callon (1986), "Some Elements of a Sociology of Translation" | `notes/callon-law.md` | WebSearch; multiple sources (ResearchGate, Wikipedia, Scribd index, dl1.cuni.cz) |
| Law (1992), "Notes on the Theory of the Actor-Network" | `notes/callon-law.md` | WebSearch; secondary summaries and ScienceDirect overview |
| Latour, *An Inquiry into Modes of Existence* (2013) — AIME | `notes/aime-modes.md` | WebSearch; terenceblake.wordpress.com, installingorder.org, aimegroup.wordpress.com, poptheory.org; modesofexistence.org (cert error); bruno-latour.fr (cert error) |
| matiswiki `essays/Essays/entities/bruno-latour.md` | `notes/matiswiki-latour.md` | Read directly |
| Wave 0 findings.md | (read directly; no notes file needed) | Read directly |
| Bryant findings.md | (read directly; no notes file needed) | Read directly |

### Source access gaps / caveats

- AIME text not directly accessed; mode descriptions from secondary sources only → `[EXTRAP from secondary sources]` flag applied in findings §5
- Latour *Facing Gaia* and *Down to Earth* not read; DM-era diagnosis adequately covered by matiswiki + WHNBM/Reassembling
- `modesofexistence.org` and `bruno-latour.fr` unavailable (cert errors); no direct AIME platform access
