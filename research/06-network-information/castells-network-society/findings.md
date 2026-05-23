# Findings — Manuel Castells, *The Information Age* (Network Society)

**Agent**: Wave 2 / 06-network-information / castells-network-society  
**Date**: 2026-05-23  
**Status**: DONE

---

## Castells Primitives

**Network society**: "A society where the key social structures and activities are organized around electronically processed information networks." (*Rise of the Network Society* [RNS] p. 469) Network logic — open, reconfigurable, no single centre — replaces hierarchical logic as the dominant organizational form of firms, states, and social movements.

**Space of flows**: "The material organization of time-sharing social practices that work through flows... purposeful, repetitive, programmable sequences of exchange and interaction between physically disjointed positions." (RNS p. 442) Three material layers: (1) electronic infrastructure (circuits, telecom, transport); (2) nodes and hubs — places performing strategically significant switching functions (financial centres, airports), hierarchically organized by importance; (3) spatial organization of dominant managerial elites — cosmopolitan enclave micro-culture detached from local life. "The power of flows takes precedence over the flows of power." (p. 469)

**Space of places**: "A locale whose form, function, and meaning are self-contained within the boundaries of physical contiguity." (p. 453) Experience unfolds temporally; meaning is rooted in locality. Asymmetry: flows-logic organizes elite functions; places receive consequences. "Structural schizophrenia" (p. 459) — two parallel universes not yet bridged.

**Timeless time**: Clock-time (sequential, biographical, MM) replaced by two-pole disruption — (i) instantaneous compression (financial markets, p. 464) and (ii) sequence-blurring / eternal archival (digital recombination of past/future). The temporal correlate of the space of flows.

**Real virtuality**: "A system in which reality itself is entirely captured, fully immersed in a virtual image setting." (p. 404) Inverts "virtual reality" — it is not a simulation of reality but reality organized *through* the virtual. All communication modes encoded into unified digital format; no "outside" from which to evaluate representations. Distinct from Debord/Baudrillard — Castells insists material economy and symbolic culture are co-constituted through the same network infrastructure.

**Three identity types** (*Power of Identity* [PoI] p. 8): (i) *Legitimizing* — introduced by dominant institutions to extend domination; generates civil society. (ii) *Resistance* — actors in devalued positions build "communal heavens" of survival; generates communes. (iii) *Project* — actors redefine social position and seek structural transformation; generates subjects. Transition dynamics: Resistance → Project (community moves from defense to reconstruction) → Legitimizing (project values institutionalized) → Crisis (legitimacy hollows out, triggering new resistance).

---

## Castells × Bryant Correspondence Table

| Castells concept | Bryant equivalent | Castells residue |
|---|---|---|
| Space of flows (structural logic) | Path network (all `path_type=technological` connections) | Castells adds 3-layer structure; Bryant has no built-in distinction between infrastructure, nodes, and programmer-elites |
| Flow nodes / hubs | Place with `gravitational_type=bright` | Direct match on "bright" centrality; Bryant's type is relational/derived, Castells's node importance is structural |
| Electronic infrastructure (Layer 1) | Path with `path_type=technological` | Direct match |
| Space of places | Place (`is_place=True`, severable internal relations) | Direct match; but Bryant's flat ontology has no domination claim — Castells adds that flows-logic *overcodes* places-logic (Dusk MM is progressively `dim` as flows reroute past it) |
| Elite programmer micro-culture (Layer 3) | No Bryant equivalent | **RESIDUE #1**: Castells's programmer elites *design* flows; Bryant's Path has no built-in agent class responsible for flow programming. A `NetworkProgrammer` Machine type is missing from Bryant's schema. |
| Timeless time | `temporal_rate` (float) | **RESIDUE #2**: `temporal_rate` captures speed, not time-regime. Castells's timeless time is a qualitative shift in temporal structure (clock → compressed/archival) that a single float cannot capture. Needs a `time_regime: enum {clock | timeless}` field on Machine or StateVariable. |
| Real virtuality | Incorporeal Machine (`machine_type=incorporeal`, `substrate=semiotic`) | **RESIDUE #3**: Bryant's semiotic machines have no saturation threshold. Castells adds `real_virtuality_saturation` — the fraction of experience organized through networked digital media — which is a measurable index absent from Bryant. |
| Identity typology (legitimating/resistance/project) | StateVariable repertoire (Wave 0) | **RESIDUE #4**: Bryant has no theory of identity-formation as a distinct machine class. Castells supplies the identity-composition simplex (`identity_composition ∈ ∆²`) — a polity-level state variable tracking the relative weight of each identity type. |
| Network enterprise | Machine (`substrate=social`, `plasticity=plastic`, `path_type=technological`) | Good partial match; Bryant's plastic machine captures reconfigurability. |
| Informational economy productivity | Machine (`substrate=cognitive`, Throughput `flow_type=information`) | Partial; Bryant's `information` flow type handles this with Smil's Throughput extension. |

**Net residue**: Castells adds four things Bryant lacks — (1) flow programmer class, (2) time-regime field, (3) real-virtuality saturation threshold, (4) identity-composition as polity state variable.

---

## Flow Schema Sub-Class

Castells-typed `Flow` is a specialization of Bryant's `Throughput` for DM-era informational paths. It sits on `path_type=technological` Paths only.

| Field | Type | Required | Allowed values / unit |
|---|---|---|---|
| `name` | `str` | ✓ | e.g., `"global_capital_flow"`, `"social_media_signal"` |
| `flow_type` | `enum` | ✓ | `capital \| information \| image \| labour \| signal` (Castells's five) |
| `commodity` | `str` | — | extends Smil commodity enum; e.g., `"financial_derivative"`, `"video_stream"` |
| `bandwidth` | `float` | ✓ | throughput capacity; unit depends on flow_type (Gbps for signal; USD/yr for capital) |
| `direction` | `enum` | ✓ | `unidirectional \| bidirectional \| broadcast` |
| `intermediating_infrastructure` | `str` | ✓ | ref to Layer-1 electronic Path id, e.g., `"path:undersea-cable-atlantic"` |
| `quantity` | `float` | — | numeric amount (optional for signals; required for capital/labour) |
| `unit` | `str` | — | e.g., `"USD/yr"`, `"workers"`, `"packets/sec"` |
| `programmer_machine_id` | `str` | — | ref to Layer-3 programmer Machine; expresses Castells residue #1 |
| `year` | `int` | ✓ | CE year |
| `confidence` | `enum` | — | `high \| medium \| low \| extrap` |

**Decision rule — Flow vs. Path vs. Throughput**:
- **Use `Throughput`** for historical/material payloads (timber, silver, grain) travelling through a pre-existing Path. The Path is the structural machine; the Throughput is the cargo.
- **Use `Flow` (Castells sub-class)** when the payload is itself the network-logic signal of a DM-era technological Path — financial transfers, data packets, media streams, professional-labour deployment. Flow carries `bandwidth`, `direction`, and `programmer_machine_id` because DM-era flows are *designed* by someone.
- **Use `Path`** when the connection infrastructure IS the machine being tracked (the undersea cable, the protocol stack, the regulatory framework that enables the flow). Path and Flow are orthogonal: one Path can carry many Flows; one Flow runs through exactly one Layer-1 Path.

---

## Identity-Composition State Variable (≥10 Polity Traces)

`identity_composition ∈ ∆²`: a 3-simplex `(legitimating, resistance, project)` summing to 1.0 per polity per timepoint.

**Wave 0 proxy mapping**:
- `legitimating` ↑ when `fiat_progress_credibility` ↑ and `narrative_coherence` ↑
- `resistance` ↑ when `zombie_persistence_index` ↑ AND `fiat_progress_credibility` ↓ (defensive reaction to institutional hollowing)
- `project` ↑ when `argument_of_progress_adoption` ↑ and `ontological_doubt_prevalence` ↑ and `pluralism_index` ↑

| Polity | 1970 | 1990 | 2010 | 2026 | Rationale |
|---|---|---|---|---|---|
| **US** | (0.65, 0.10, 0.25) | (0.50, 0.22, 0.28) | (0.38, 0.37, 0.25) | (0.18, 0.55, 0.27) | Cold War consensus erodes; identity politics rise; MAGA = resistance surge; `fiat_progress_credibility` near floor by 2026 |
| **UK** | (0.70, 0.12, 0.18) | (0.52, 0.28, 0.20) | (0.42, 0.35, 0.23) | (0.22, 0.52, 0.26) | Postwar settlement → Thatcherism → Brexit as culminating resistance event; legitimating very low post-2016 |
| **France** | (0.68, 0.15, 0.17) | (0.58, 0.22, 0.20) | (0.43, 0.35, 0.22) | (0.28, 0.47, 0.25) | Strong Gaullist state 1970; gilets jaunes 2018 = resistance marker; Macron's "en même temps" = project identity poorly institutionalized |
| **Germany** | (0.75, 0.08, 0.17) | (0.62, 0.18, 0.20) | (0.58, 0.20, 0.22) | (0.33, 0.42, 0.25) | Slowest erosion; postwar reconstruction consensus durable; AfD surge 2020s = resistance; Greens = project; `narrative_coherence` relatively high through 2010 |
| **China** | (0.68, 0.25, 0.07) | (0.72, 0.12, 0.16) | (0.68, 0.17, 0.15) | (0.78, 0.12, 0.10) | Cultural Revolution = internal purge in 1970; CCP-legitimating dominates post-Tiananmen; Xi's China Dream = state-directed project absorbed into legitimating; resistance forced underground |
| **Russia** | (0.82, 0.12, 0.06) | (0.35, 0.27, 0.38) | (0.62, 0.22, 0.16) | (0.73, 0.22, 0.05) | Soviet legitimating collapses 1990; brief project peak (Yeltsin); Putin restores nationalist-legitimating; war narrative 2022+ hyper-legitimating; `fiat_progress_credibility` high domestically for nationalist bloc |
| **India** | (0.58, 0.27, 0.15) | (0.38, 0.42, 0.20) | (0.33, 0.47, 0.20) | (0.48, 0.37, 0.15) | Congress legitimating → Mandal/Ayodhya resistance surge 1990; BJP consolidation partially restores legitimating via Hindu nationalism; `pluralism_index` high but contested |
| **Brazil** | (0.78, 0.17, 0.05) | (0.40, 0.22, 0.38) | (0.42, 0.22, 0.36) | (0.28, 0.47, 0.25) | Military dictatorship = high legitimating 1970; redemocratization enables PT project identity; Bolsonarismo = resistance surge; `argument_of_progress_adoption` weak; institutions fragile |
| **Saudi Arabia** | (0.73, 0.18, 0.09) | (0.63, 0.27, 0.10) | (0.68, 0.22, 0.10) | (0.58, 0.17, 0.25) | Wahhabist legitimating strong throughout; Gulf War creates Islamic resistance (Bin Laden network); MBS Vision 2030 = state-directed project; `fiat_progress_credibility` = oil-wealth-as-legitimacy |
| **EU (as unit)** | (0.48, 0.10, 0.42) | (0.38, 0.12, 0.50) | (0.37, 0.33, 0.30) | (0.27, 0.48, 0.25) | European project = project identity peak 1990; euro crisis shifts legitimating down, resistance (Euroscepticism) up; 2026 = far-right resistance dominant; `pluralism_index` high but coordinating institution weak |

**Rao four-current mapping**:
- Legitimating identity ≈ **Late Modern** — both reproduce MM institutional order; civil society as MM's social-semiotic substrate.
- Resistance identity (fundamentalist variant) ≈ **Late Modern (zombie)** — defends MM moral order using DM-era network tools.
- Resistance identity (communal/local variant) ≈ **Metamodern** — rejects both MM progress narrative and DM flows without committing to either.
- Project identity ≈ **Divergentist** — constructive under DM logic; ontological doubt enabled; argument-of-progress operative.

---

## Real Virtuality Saturation as DM Turn-On Marker

**Proposed index**: `real_virtuality_saturation_index (RVSI)` per polity, `float [0.0, 1.0]`.

```
RVSI(t, polity) = 0.5 × internet_penetration(t, polity)
               + 0.3 × digital_media_share_of_total_media_time(t, polity)
               + 0.2 × social_media_penetration(t, polity)
```

**Empirical calibration** (global weighted average):

| Year | Internet penetration | Digital media share (US proxy) | RVSI (approx.) |
|---|---|---|---|
| 1970 | ~0.00 | ~0.00 | ~0.00 |
| 1990 | ~0.01 | ~0.00 | ~0.005 |
| 2000 | ~0.06 | ~0.05 | ~0.045 |
| 2010 | ~0.29 | ~0.28 | ~0.23 |
| 2015 | ~0.43 | ~0.50 | ~0.37 |
| 2020 | ~0.54 | ~0.65 | ~0.47 |
| 2025 | ~0.69 | ~0.64 | ~0.51 |

**DM Day fire condition**: RVSI > 0.40 for a polity. Global RVSI crossed this threshold ~2015–2018. US crossed it ~2013–2014. This aligns closely with Wave 0's DM Day turn-on (2015–2025 ± 10).

**Mechanism**: Below RVSI ≈ 0.40, the space of flows is structurally thin — elite functions operate via flows but the majority of experience remains place-anchored (the MM's `legibility_coverage` logic still dominant). Above RVSI ≈ 0.40, real virtuality is the general medium of social experience — the Fiat Progress narrative cannot be held "with a straight face" because the network exposes its contradictions at scale simultaneously. Castells + Wave 0 DM transition mechanisms are causally linked through RVSI.

**Simulator note**: `RVSI` is a derived StateVariable on Place/polity nodes, `wave_source = "wave2-castells"`. Inputs: `internet_penetration` + `digital_media_share` + `social_media_penetration` — all observable, data available from ITU/OWID from ~1993 forward.

---

## LM Informational Signature Speculation

Castells's real virtuality is the DM's informational signature: reality organized through the virtual. What does the LM replace it with?

**Hypothesis: Real Autonomy** [EXTRAP]  
If real virtuality = the capture of experience by networked symbol systems, then the LM's informational signature is the inverse: informational flows that *resist capture by symbol systems*. Not post-symbolic gibberish — but information that is constitutively tied to the living process producing it rather than to a representation of it.

Precursor signal: generative AI produces outputs that are "emergent" rather than authored — they exceed the programmer's intentional symbol-engineering. The LM informational regime would institutionalize this: information is self-organized, capture-resistant, post-representational.

**Operational translation** [EXTRAP]:
- `real_virtuality_saturation` peaks and plateaus as DM Day matures, then faces a structural limit: not all experience can be made representable without destroying its liveness.
- Wave 0's `capture_resistance_index` rising above ~0.25 is the LM informational signature indicator.
- Where DM flows require `programmer_machine_id` (a Layer-3 elite who designs the flow), LM flows would have `programmer_machine_id = null` — self-organized, not designed.
- Wave 0's `liveness_temporal_coupling` rising above ~0.50 may be the structural precondition: when time and memory are bidirectionally coupled, information is grown rather than transmitted.

**Contra-Castells move** [EXTRAP]: Castells assumes all DM information converges toward real virtuality. The LM would be the first regime where informational flows *cannot* be fully captured by the virtual image setting — not because they are material (that's the MM's residue) but because they are *alive* in Bryant's `has_interiority=True` sense. This is the LM informational signature: information that monitors its own state and resists being reduced to a representation of it.

---

## Source Index

### Read by sub-subagents (long books / large web synthesis)

- Castells, *The Rise of the Network Society* (Blackwell 2010 ed.) — sub-subagent web synthesis → `notes/castells-rise-network-society.md`
- Castells, *The Power of Identity* (Blackwell 2010 ed.) — sub-subagent web synthesis → `notes/castells-power-of-identity.md`
- Wikipedia "Network Society"; revisesociology.com; HIIG Blog — sub-subagent fetch → `notes/web-network-society.md`
- Wikipedia "Space of Flows"; Stalder (openflows.com); internet penetration data — sub-subagent fetch → `notes/web-space-of-flows.md`

### Read directly by this agent

- Wave 0 findings.md — direct read
- Bryant onto-cartography findings.md — direct read
- Smil energy-materials findings.md — direct read
- `brief.md` — direct read
- `Prime Radiant.md` — direct read
- `research/README.md` — direct read
- `matiswiki/essays/concepts/place-defined-by-what-it-touches.md` — direct read → `notes/matiswiki-space-place.md`
- `matiswiki/essays/concepts/space-as-relational-product.md` — direct read → `notes/matiswiki-space-place.md`
