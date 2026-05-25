# Notes — research/06-network-information/castells-network-society/findings.md

## Source

- Wave 2 brief: `06-network-information/castells-network-society`
- Status: DONE (2026-05-23)
- Composed from sub-subagent notes: `castells-rise-network-society.md`, `castells-power-of-identity.md`, `web-network-society.md`, `web-space-of-flows.md`, `matiswiki-space-place.md`
- Primary works (web synthesis): Castells *The Rise of the Network Society* (Blackwell 2010 ed.) [RNS]; Castells *The Power of Identity* (Blackwell 2010 ed.) [PoI]
- Internet/digital empirical: ITU + OWID series from ~1993 forward
- Dependencies: Wave 0 (MM/DM/LM state vars); Bryant onto-cartography (Place/Path/Machine schema); Smil energy-materials (Throughput class)

## Entities the schema must represent

- **Network society** — a meta-organisational regime where key social structures are organised around electronically processed information networks. Network logic replaces hierarchical logic.
- **Space of flows** — three material layers:
  - **Layer 1: electronic infrastructure** — circuits, telecom, transport. Maps to Bryant Path (`path_type=technological`).
  - **Layer 2: nodes / hubs** — places performing strategically significant switching functions. Maps to Bryant Place with `gravitational_type=bright`.
  - **Layer 3: dominant managerial elites** — cosmopolitan enclave micro-culture detached from local life. **No Bryant equivalent** — this is the `NetworkProgrammer` Machine class (Castells residue #1).
- **Space of places** — Bryant Place (`is_place=True`, severable internal relations). Castells residue: places are *overcoded* by flows-logic; MM Dusk Place transitions from `bright` to `dim` as flows reroute past it.
- **Flow (Castells sub-class)** — specialisation of Bryant Throughput for DM-era informational paths. Sits on `path_type=technological` Paths only. Required field `programmer_machine_id` references Layer-3 elite.
- **Network enterprise** — reconfigurable, plastic Machine; `substrate=social`, `plasticity=plastic`, `path_type=technological`.
- **Informational economy Machine** — `substrate=cognitive`, Throughput `flow_type=information`.
- **Incorporeal Machine / Real virtuality** — `machine_type=incorporeal`, `substrate=semiotic`. The DM-era informational regime where reality is "organised through the virtual".
- **Identity Machine** (three types):
  - `legitimating` — extends dominant institutions → generates civil society
  - `resistance` — defends devalued position → generates communes
  - `project` — redefines social position toward structural transformation → generates subjects
- **Transition dynamics**: Resistance → Project → Legitimating → Crisis → new Resistance.
- **LM informational regime / "Real Autonomy"** (speculative `[EXTRAP]`) — flows that resist capture by symbol systems; `programmer_machine_id = null` (self-organised, not designed).

## Relations the schema must encode

- **Castells × Bryant correspondence**: explicit mapping table; some Castells primitives map 1:1 (space of places → Place), others add structure (space of flows = Path + Place + new Machine class), some have no Bryant equivalent (Layer-3 programmer = residue #1).
- **Flow ↔ Path 1:N**: one Path carries many Flows; one Flow runs through exactly one Layer-1 Path. Orthogonal axes.
- **Flow ↔ Programmer**: `Flow.programmer_machine_id` → Machine (Layer-3 elite firm/individual). DM-era flows are *designed* by someone.
- **Flow ↔ Throughput distinction (decision rule)**:
  - Use `Throughput` for historical/material payloads (timber, silver, grain) through pre-existing Path.
  - Use `Flow` (Castells sub-class) when the payload IS the network-logic signal of a DM-era technological Path (financial transfer, data packet, media stream, professional-labour deployment).
  - Use `Path` when the connection infrastructure IS the machine being tracked (the undersea cable, the protocol stack, regulatory framework).
- **Identity composition** lives on Polity Place: `identity_composition ∈ Δ²` = `(legitimating, resistance, project)` summing to 1.0.
- **Identity ↔ Wave 0 vars**:
  - `legitimating ↑` ⇔ `fiat_progress_credibility ↑` AND `narrative_coherence ↑`
  - `resistance ↑` ⇔ `zombie_persistence_index ↑` AND `fiat_progress_credibility ↓`
  - `project ↑` ⇔ `argument_of_progress_adoption ↑` AND `ontological_doubt_prevalence ↑` AND `pluralism_index ↑`
- **Identity ↔ Rao currents**:
  - legitimating ≈ Late Modern
  - resistance (fundamentalist) ≈ Late Modern (zombie)
  - resistance (communal/local) ≈ Metamodern
  - project ≈ Divergentist
- **RVSI ↔ DM Day turn-on**: `RVSI > 0.40` is the empirical threshold; global crossed ~2015–2018; US crossed ~2013–2014. Aligns with Wave 0 DM Day (2015–2025 ± 10). RVSI causally couples Castells's real virtuality to Wave 0's DM transition.

## Attributes / state variables

### Flow sub-class fields

- `name: str` — e.g., `"global_capital_flow"`, `"social_media_signal"`
- `flow_type: enum {capital, information, image, labour, signal}` — required (Castells's five)
- `commodity: str` — extends Smil commodity enum; e.g., `"financial_derivative"`, `"video_stream"`
- `bandwidth: float` — required; unit depends on flow_type (Gbps for signal; USD/yr for capital)
- `direction: enum {unidirectional, bidirectional, broadcast}` — required
- `intermediating_infrastructure: str` — required; ref to Layer-1 Path id
- `quantity: float` — optional for signals, required for capital/labour
- `unit: str` — `"USD/yr"`, `"workers"`, `"packets/sec"`
- `programmer_machine_id: str` — ref to Layer-3 programmer Machine (residue #1)
- `year: int` — required
- `confidence: enum {high, medium, low, extrap}`
- `direction_controlled_by: str` — ref to programmer (cross-references Sassen Layer-3 elite)

### Machine fields (added by Castells residues)

- `time_regime: enum {clock, timeless}` — residue #2: Bryant `temporal_rate` (float) captures speed but not regime shift
- `real_virtuality_saturation: float [0,1]` — residue #3: fraction of experience organised through networked digital media

### Polity Place fields

- `identity_composition: tuple (legit, resist, project) ∈ Δ²`, sums to 1.0 (residue #4)
- `RVSI: float [0,1]` — real virtuality saturation index, derived state variable. Composition:
  - 0.5 × internet_penetration
  - 0.3 × digital_media_share_of_total_media_time
  - 0.2 × social_media_penetration
- `wave_source = "wave2-castells"`

### Inputs to RVSI (observable from ITU/OWID)

- `internet_penetration: float [0,1]` per polity per year (from ~1993)
- `digital_media_share: float [0,1]` (US proxy data)
- `social_media_penetration: float [0,1]`

## Vocabularies / enums

- `flow_type` (Castells): `capital | information | image | labour | signal` — five canonical flows
- `direction`: `unidirectional | bidirectional | broadcast`
- `time_regime`: `clock | timeless`
- `machine_type`: extend to `incorporeal` (already in Bryant?) — for real-virtuality machines
- `substrate`: extend to `semiotic`, `cognitive`, `social` (Bryant) — Castells uses these
- `identity_type`: `legitimating | resistance | project`
- `Rao_current`: `late_modern | late_modern_zombie | metamodern | divergentist`
- `confidence`: `high | medium | low | extrap` (on Flow)
- `flow_aggregation_level` (cross-reference Sassen): `city | metro | sub_national | national | trans_national` — Castells does NOT define but Flow.intermediating_infrastructure must compose with this

## Constraints

- **Flow sub-class ⊂ Throughput**: Flow is a specialisation of Bryant Throughput, NOT a parallel class. Inheritance must preserve Throughput's commodity/quantity/unit.
- **Flow lives ONLY on `path_type=technological`** Paths. Not on physical-only or social-only paths.
- **1:N Path↔Flow cardinality**: one Layer-1 Path carries many Flows; each Flow has exactly one `intermediating_infrastructure`.
- **`programmer_machine_id` is required for DM-era flows but null for LM "Real Autonomy" flows** — the schema must permit null with semantic meaning (self-organised, not designed).
- **Identity composition is a simplex (Δ²)** — three components sum to 1.0 per polity per timepoint. Constraint: each component ∈ [0,1], sum = 1.0.
- **Identity proxy mappings via Wave 0 vars** are CAUSAL CLAIMS, not definitional — schema needs both the (proxied) state vars AND the identity_composition as separately stored derived field for cross-validation.
- **`time_regime` is qualitative, not numeric** — cannot be captured by a single float `temporal_rate`. Both fields coexist: `temporal_rate` for speed, `time_regime` for regime.
- **RVSI threshold ≈ 0.40 for DM Day fire condition** — schema should store the threshold as a parameter not a hard-coded constant.
- **Flow vs. Throughput decision rule must be deterministic** — given a payload + path, schema must pick one class. Rule:
  - if `path_type ≠ technological` → Throughput
  - if payload is material historical (timber, silver, grain) → Throughput
  - if payload is DM-era informational/network signal → Flow
  - if the connection infrastructure IS what's tracked → Path

## Tensions / deferred decisions

- **Layer-3 programmer Machine = Castells residue #1**: requires NEW Machine class (`NetworkProgrammer`) not present in Bryant. Schema decision: introduce `programmer_machine_id: str` on Flow + add `NetworkProgrammer` to Machine subtypes? Same stratum as Sassen's "high-end professional class" — risk of double-encoding across Wave 3 and Wave 6.
- **Castells assumes all DM information converges toward real virtuality**; LM Dawn hypothesis (Real Autonomy) is contra-Castells `[EXTRAP]`. Schema must permit `programmer_machine_id = null` semantically (self-organised flow) without invalidating Castells's DM characterisation.
- **`time_regime` enum {clock, timeless}** is coarse — does LM Dawn need a third value (`liveness` or `bidirectional_temporal`)? Castells's two-pole "instantaneous compression + sequence-blurring" may need finer typology.
- **`real_virtuality_saturation` and RVSI**: are these the same variable? Findings define RVSI per polity, real_virtuality_saturation per Machine. Schema needs to specify the level (Machine-level vs. Polity Place-level) and avoid duplication.
- **Identity composition is Wave-0-proxiable** — risk of treating Castells's identity typology as merely derived from Wave 0 state vars. Findings explicitly note identity_composition is a SEPARATE state variable (residue #4). Schema must keep both layers.
- **Flow sub-class vs. Throughput** decision rule has edge cases: a video stream traveling over a 19th-century telegraph cable would be `path_type=technological` but the payload predates Castells DM era. Resolution: era of the payload OR era of the network logic? Findings choose era of network logic (DM signal in DM logic).
- **`flow_type=labour`**: Castells includes labour as a network flow. Conflicts with Bryant's labour-as-Throughput from material economy. Decision: labour is BOTH (Throughput on material paths; Flow on technological paths — e.g., professional-labour deployment via APS network).
- **Rao current mapping is interpretive**, not formal — schema should store the mapping as a relation, not embed Rao current as a field on identity.

## Direct quotes worth preserving

> "A society where the key social structures and activities are organized around electronically processed information networks." — RNS p. 469 (network society definition).

> "The material organization of time-sharing social practices that work through flows... purposeful, repetitive, programmable sequences of exchange and interaction between physically disjointed positions." — RNS p. 442 (space of flows definition).

> "The power of flows takes precedence over the flows of power." — RNS p. 469 (the DM-era asymmetry slogan).

> "A locale whose form, function, and meaning are self-contained within the boundaries of physical contiguity." — RNS p. 453 (space of places definition).

> "Structural schizophrenia" — RNS p. 459 (two parallel universes of flows and places not yet bridged).

> "A system in which reality itself is entirely captured, fully immersed in a virtual image setting." — RNS p. 404 (real virtuality definition — distinct from virtual reality).

> Three identity types (PoI p. 8): legitimating (extends domination → civil society); resistance ("communal heavens of survival" → communes); project (redefines social position → subjects).

> Castells's residues against Bryant:
> 1. `NetworkProgrammer` Machine class — Layer-3 elite programmers of flows have no Bryant equivalent.
> 2. `time_regime: enum {clock, timeless}` — `temporal_rate` float insufficient.
> 3. `real_virtuality_saturation: float` — Bryant semiotic machines have no saturation threshold.
> 4. `identity_composition ∈ Δ²` — Bryant has no identity-as-Machine theory.

> LM hypothesis (`[EXTRAP]`): "information is self-organized, capture-resistant, post-representational"; `programmer_machine_id = null`; emerges where `capture_resistance_index > 0.25` AND `liveness_temporal_coupling > 0.50`.
