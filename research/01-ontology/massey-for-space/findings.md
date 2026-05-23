# Findings — Doreen Massey, *For Space* (schema substrate: relational space)

**Agent**: Wave 2 / 01-ontology / massey-for-space  
**Sources**: *For Space* PDF (full extraction via sub-subagent); *Space, Place, and Gender* (via matiswiki + For Space back-references); matiswiki concept files (10); matiswiki synthesis files (2); Wave 0 findings; Bryant findings.

---

## Place Schema (Massey-grounded, flows-first)

Massey's positive theory: "If space is rather a simultaneity of stories-so-far, then **places are collections of those stories**, articulations within the wider power-geometries of space. Their character will be a product of these intersections within that wider setting, and of what is made of them. And, too, of the non-meetings-up, the disconnections and the relations not established, the exclusions. All this contributes to the specificity of place." (Massey 2005: 130)

A Place is defined by **what it touches**, not by what it contains. The `flows_in` / `flows_out` lists are primary identity carriers; `lat/lon` and `contained_machine_ids` are secondary location markers.

| New field | Type | Required | Rationale | Source |
|-----------|------|----------|-----------|--------|
| `flows_in` | `list[Flow]` | ✓ | Primary identity: place is constituted by inbound trajectories | Massey 2005: 130; brief.md §"Operational handles" |
| `flows_out` | `list[Flow]` | ✓ | Primary identity: place is constituted by outbound trajectories + blocked exclusions | Massey 2005: 130 |
| `local_time_rate` | `float` | ✓ | Per-place temporal modifier (see §2 below) | Massey 2005: 144–145; Bryant open question #2 |
| `power_geometry_position` | `PowerGeometryPosition` | ✗ | Actor's position in flow network: initiator/recipient, mobile/imprisoned, represents/represented | Massey 1994: 149; 2005: 101 |
| `active_trajectories` | `list[TrajectoryRef]` | ✗ | Identifiers of ongoing stories-so-far meeting at this place (non-meeting exclusions also count) | Massey 2005: 130, 141 |

### Flow object

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | namespaced: `"flow:silk-venice-1500"` |
| `flow_type` | `FlowType` | Bryant's existing enum: `energy \| matter \| information \| semiotic \| capital` |
| `origin_id` | `str` | references Place.id or Machine.id |
| `destination_id` | `str` | references Place.id or Machine.id |
| `direction_controlled_by` | `str` | references Machine.id: who initiates/controls this flow (the power-geometry carrier) |
| `blocked` | `bool` | `True` = excluded/refused flow (missing link; as constitutive as present flows) |

### Interaction with Bryant's `contained_machine_ids`

`contained_machine_ids` captures the *containment* relation — what machines exist inside a place. `flows_in/out` captures the *relational* constitution — which trajectories pass through. These are orthogonal:

- `contained_machine_ids` answers: what is *here*? (Bryant's primary handle)
- `flows_in/out` answers: what *touches* here? (Massey's primary handle)

Venice 1500: `contained_machine_ids` = [arsenale, rialto-market, doge-palace]. `flows_in` = [spice-routes-from-levant, silver-from-venice-hinterland, timber-from-dalmatia, pilgrims-to-holy-land]. These lists overlap (the Arsenale is both contained AND the destination of timber flows) but are not equivalent. Massey requires both.

---

## Multiple Coexisting Times — `local_time_rate` Proposal

Massey: "The times of these places are many. Science parks embody not only recent economic calculation but also long histories of social struggle… Place as event... The containment is impossible." (Massey 2005: 145)

The Skiddaw rocks example (pp. 133–137): geological time (500 million years), glacial time (10,000 years), and tourist-economy time (decades) coexist at the same place with no common temporal denominator.

Bryant's open question #2 (from findings.md): "`temporal_rate` is a single float — crude approximation of Bryant's pluralistic time. Production simulator needs heterogeneous clocks. The field is the hook."

**Proposal**: `local_time_rate` is a per-Place multiplier on the global simulation step, resolving Bryant's open question.

| Field name | Type | Range | Update rule | Notes |
|-----------|------|-------|-------------|-------|
| `local_time_rate` | `float` | [0.1, 10.0]; baseline = 1.0 | Recomputed from `flows_in/out` density + `active_trajectories` count at each step | 1.0 = global baseline (~25 yr/tick); >1.0 = faster local time (high-flow hub); <1.0 = slower local time (low-flow periphery) |

**Reconciliation with Bryant's `temporal_rate`**: `temporal_rate` (per-Machine) captures operational clock speed (inputs/yr). `local_time_rate` (per-Place) is a multiplier on how many global steps the place experiences per tick. Complementary, not redundant: `temporal_rate` = internal granularity (Arsenale: 365/yr); `local_time_rate` = external flow density (Venice: 1.4 = 35 effective years per 25-yr tick).

**Worked example — Venice 1500 vs. Tikal 1500** (same global tick = 1500 CE → 1525 CE):

| Place | `local_time_rate` | Experience per tick | Rationale |
|-------|------------------|--------------------|-----------|
| Venice 1500 | 1.4 | 35 effective years of change | High-density flow hub: 4+ active trade routes, daily maritime traffic, dense institutional negotiation. Throwntogetherness is maximally contested; invention is constant. |
| Tikal 1500 | 0.5 | 12.5 effective years of change | Post-Classic Maya lowland city in partial re-occupation. Low external flow density; most active trajectories are geological and ecological rather than commercial. |
| Beijing 1500 | 1.2 | 30 effective years of change | Yongle-era capital at peak of tributary-system flows; high administrative throughput but more legible/regulated than Venice's merchant heterogeneity. |

Simulator step implication: at the 1500–1525 tick, Venice generates 1.4× the state-variable changes Venice would generate at `local_time_rate=1.0`. This is how "25 years inside Venice 1500 ≠ 25 years inside Tikal 1500" becomes operational.

**`local_time_rate` update rule** (pseudocode, not runnable):

```
for each Place p at tick t:
  flow_density = len(p.flows_in) + len(p.flows_out)
  trajectory_count = len(p.active_trajectories)
  p.local_time_rate = clamp(
    0.5 + (flow_density / FLOW_DENSITY_BASELINE) * 0.3
        + (trajectory_count / TRAJECTORY_BASELINE) * 0.2,
    min=0.1, max=10.0
  )
```

---

## Power-Geometry as a State Variable

Massey: "Different social groups have distinct relationships to this anyway differentiated mobility: some are more in charge of it than others; some initiate flows and movement, others don't; some are more on the receiving end of it than others; some are effectively imprisoned by it." (Massey 2005: ~p. 101; Massey 1994: 149)

**Proposal**: `PowerGeometryPosition` as a typed tuple on any Machine or Place:

| Field | Type | Range | Definition |
|-------|------|-------|-----------|
| `mobility_score` | `float` | [0.0, 1.0] | Fraction of relevant flows this actor can initiate or re-route at will |
| `connectivity_score` | `float` | [0.0, 1.0] | Fraction of global network reachable; derived from `gravitational_weight` of incident paths |
| `agency_over_flows` | `float` | [0.0, 1.0] | Fraction of flows passing through this actor that this actor controls (direction, volume, who is included/excluded) |

`power_geometry_position = (mobility_score, connectivity_score, agency_over_flows)`

**Distinction from Bryant's `gravitational_type`**: `gravitational_type` is *derived from network topology* (which entities attract other machines). `power_geometry_position` adds a *directional* political dimension: even two equally bright objects may differ radically in who controls their flows. Example: Venice (bright + high `agency_over_flows` ≈ 0.7) vs. Alexandria 1500 (bright but lower `agency_over_flows` ≈ 0.3, since Ottoman-controlled flows pass through it).

**Worked example — 2026 actor types**:

| Actor | `mobility` | `connectivity` | `agency_over_flows` | Notes |
|-------|-----------|----------------|---------------------|-------|
| BlackRock (asset manager) | 0.95 | 0.85 | 0.80 | Initiates capital flows globally; faces minimal border friction; controls which sectors receive investment |
| Bangladeshi garment worker | 0.05 | 0.15 | 0.02 | Mobilised by others' investment decisions; minimal route-of-travel choice; zero control over supply-chain rerouting |
| AWS / cloud infrastructure | 0.70 | 0.98 | 0.75 | Semiotic/technological flow hub; high `connectivity` but mobility is infrastructural not bodily; controls API access |
| Climate refugee (2026 est.) | 0.20 | 0.10 | 0.01 | Forced movement (non-voluntary); low global connectivity; no agency over flows that displaced them |
| Anthropic (AI lab) | 0.80 | 0.65 | 0.60 | Initiates capability flows globally via API; shapes which downstream trajectories are enabled; faces state-level friction |

**Measurable proxy for historical nodes**: `agency_over_flows ≈ toll/tariff_revenue / total_flows_passing_through`. Venice 1500: ~0.70 (controls spice re-export margins). Alexandria 1500: ~0.30 (Ottoman taxation takes margin; Venice extracts further).

---

## Stories-So-Far as the Per-Step Output Format

### Rationale

Massey (2005: 9): "space as a simultaneity of stories-so-far." This is the *exact* ontological description of what each simulator step produces. The output must be a **list** of coexisting narratives, not a single canonical state.

Massey (2005: 14): "in the gadarene rush to abandon the singularity of the modernist grand narrative... what has been adopted in its place is a vision of an instantaneity of interconnections. But this is to replace a single history with no history." The simulator must not commit this error: it must produce many histories, all ongoing, all now.

### Verbatim per-step output format spec

```
SimulatorStep {
  tick: int,                    // global step number (e.g. tick=60 = 1500 CE)
  tick_range: (int, int),       // e.g. (1500, 1525) global CE range
  world_machine_phase: {        // from Wave 0 — current phase of each WM
    MM: "day",
    DM: "dawn",
    LM: null
  },
  stories_so_far: [             // ONE entry per active Place at this tick
    {
      place_id: str,            // e.g. "place:venice-lagoon-1500"
      place_name: str,
      local_time_rate: float,   // Massey: per-place temporal modifier
      effective_years: float,   // tick_range_duration × local_time_rate
      story_so_far: str,        // 2–4 sentence narrative: what is happening,
                                // what flows are active, what is contested,
                                // what is NOT yet resolved (always mid-sentence)
      active_flows: [           // which flows are constituting this place NOW
        { flow_id, flow_type, direction, controlled_by }
      ],
      blocked_flows: [          // what is excluded/refused (as constitutive as inclusions)
        { flow_id, exclusion_reason }
      ],
      power_geometry_positions: [  // key actors AT this place and their positions
        { actor_id, mobility, connectivity, agency_over_flows }
      ],
      state_variables: [        // Wave 0 canonical names for this place at this tick
        { name, value, wave_source, canon_flag }
      ]
    },
    ...                         // one entry per active place
  ]
}
```

**The `story_so_far` string must always end mid-sentence or with explicit "so far" qualifier** — no closure. This enforces Massey's Proposition 3 operationally.

### Worked example — three cities at tick 60 (1500–1525 CE)

```json
{
  "tick": 60,
  "tick_range": [1500, 1525],
  "world_machine_phase": { "MM": "day", "DM": "dawn", "LM": null },
  "stories_so_far": [
    {
      "place_id": "place:venice-lagoon-1500",
      "place_name": "Venice",
      "local_time_rate": 1.4,
      "effective_years": 35.0,
      "story_so_far": "Venice sits at the apex of Mediterranean spice re-export, channelling Levantine goods northward while Ottoman pressure accelerates the search for Atlantic alternatives — the Doge council negotiates simultaneously with Lisbon, Alexandria, and the Hanseatic League. The Arsenale produces galleys faster than it loses them, but labour grows aware of the gap between its indispensability and its pay — still in progress, outcome unknown.",
      "active_flows": [
        {"flow_id": "flow:spice-levant-venice", "flow_type": "matter", "direction": "inbound", "controlled_by": "machine:ottoman-empire"},
        {"flow_id": "flow:silver-venice-levant", "flow_type": "capital", "direction": "outbound", "controlled_by": "place:venice-lagoon-1500"},
        {"flow_id": "flow:timber-dalmatia-venice", "flow_type": "matter", "direction": "inbound", "controlled_by": "place:venice-lagoon-1500"}
      ],
      "blocked_flows": [
        {"flow_id": "flow:direct-india-trade", "exclusion_reason": "Portuguese Cape route beginning to divert; Venice cannot follow without ocean-going infrastructure it lacks"}
      ],
      "power_geometry_positions": [
        {"actor_id": "machine:doge-council", "mobility": 0.4, "connectivity": 0.75, "agency_over_flows": 0.7},
        {"actor_id": "machine:arsenale-workers", "mobility": 0.1, "connectivity": 0.2, "agency_over_flows": 0.05}
      ],
      "state_variables": [
        {"name": "legibility_coverage", "value": 0.72, "wave_source": "wave0", "canon_flag": null},
        {"name": "fiat_progress_credibility", "value": 0.65, "wave_source": "wave0", "canon_flag": null}
      ]
    },
    {
      "place_id": "place:tikal-1500",
      "place_name": "Tikal (Late Post-Classic Maya)",
      "local_time_rate": 0.5,
      "effective_years": 12.5,
      "story_so_far": "Tikal's monumental centre has been in partial occupation since the Classic collapse; the trajectories meeting here are primarily ecological (milpa cycles, forest re-encroachment) and ritual-pilgrimage rather than commercial. External flows are thin — obsidian from highland Guatemala, salt from the Yucatán coast — placing Tikal at the periphery of both Aztec and emerging Maya polities, so far.",
      "active_flows": [
        {"flow_id": "flow:obsidian-highland-tikal", "flow_type": "matter", "direction": "inbound", "controlled_by": "machine:highland-maya-traders"},
        {"flow_id": "flow:pilgrimage-routes", "flow_type": "semiotic", "direction": "inbound", "controlled_by": null}
      ],
      "blocked_flows": [],
      "power_geometry_positions": [
        {"actor_id": "machine:tikal-local-elite", "mobility": 0.15, "connectivity": 0.10, "agency_over_flows": 0.08}
      ],
      "state_variables": [
        {"name": "legibility_coverage", "value": 0.20, "wave_source": "wave0", "canon_flag": "[EXTRAP]"},
        {"name": "fiat_progress_credibility", "value": 0.30, "wave_source": "wave0", "canon_flag": "[EXTRAP]"}
      ]
    },
    {
      "place_id": "place:beijing-1500",
      "place_name": "Beijing (Ming capital)",
      "local_time_rate": 1.2,
      "effective_years": 30.0,
      "story_so_far": "Beijing in 1500 is the administrative apex of the Tribute System — the most legible centralised flow-management apparatus on earth, receiving rice, silk, and legitimation from tributaries in exchange for calendar, coinage, and protection. The northern frontier against the Mongols demands expenditure the tributary flows cannot fully absorb, and the Haijin maritime prohibition means a parallel Chinese commercial world is already building outside state legibility — so far.",
      "active_flows": [
        {"flow_id": "flow:tribute-southeast-asia-beijing", "flow_type": "capital", "direction": "inbound", "controlled_by": "machine:ming-court"},
        {"flow_id": "flow:grand-canal-rice", "flow_type": "matter", "direction": "inbound", "controlled_by": "machine:ming-court"},
        {"flow_id": "flow:ming-silver-outflows", "flow_type": "capital", "direction": "outbound", "controlled_by": "machine:ming-court"}
      ],
      "blocked_flows": [
        {"flow_id": "flow:maritime-private-trade", "exclusion_reason": "Haijin maritime prohibition blocks private merchant flows; excluded flows constitute Beijing's legibility project"}
      ],
      "power_geometry_positions": [
        {"actor_id": "machine:ming-court", "mobility": 0.5, "connectivity": 0.70, "agency_over_flows": 0.80},
        {"actor_id": "machine:jiangnan-merchants", "mobility": 0.3, "connectivity": 0.35, "agency_over_flows": 0.15}
      ],
      "state_variables": [
        {"name": "legibility_coverage", "value": 0.82, "wave_source": "wave0", "canon_flag": null},
        {"name": "fiat_progress_credibility", "value": 0.70, "wave_source": "wave0", "canon_flag": null}
      ]
    }
  ]
}
```

---

## Where Massey Supersedes Bryant (≥2)

### 1. Directional power asymmetry within flows

Bryant's schema tracks `RelationType` on Path (symbiotic / parasitic / competitive / neutral), and `gravitational_weight`. But these are *symmetric structural* descriptors: a parasitic relation tells you that one machine extracts from another, but not *which actor controls the flow direction*. The `direction_controlled_by` field on Flow and the `power_geometry_position` tuple are the Massey additions.

**Concrete gap**: Venice–Alexandria path in Bryant has `relation_type=parasitic` (Venice extracts margin). But this doesn't capture that *Venice* controls whether the flow continues, sets the price, and can reroute. Massey's `agency_over_flows` scores this: Venice ~0.7; Alexandria ~0.3. When the Cape route opens, Venice loses `agency_over_flows`, not just `gravitational_weight`.

**Recommendation**: Add `direction_controlled_by: str` to Flow / Throughput. No schema breakage to Bryant's existing fields.

### 2. Temporal multiplicity at the Place level (not just per-Machine)

Bryant's `temporal_rate` on Machine is an operational clock speed (inputs per year). It doesn't encode the fact that a *Place* experiences multiple coexisting temporalities at different rates — because a Place is an assemblage of Machines with heterogeneous `temporal_rate` values, some running at 365 inputs/yr (the Arsenale) and some at 0.04 inputs/yr (the Adriatic geological substrate).

Massey makes this a first-class spatial property: "The times of these places are many." (2005: 145) A Place's `local_time_rate` is the *resultant* of its constituent trajectories' speeds — not any single Machine's `temporal_rate`.

**Recommendation**: Add `local_time_rate: float` to Place (not Machine), with the update rule above. This resolves Bryant's open question #2 without modifying his Machine schema.

---

## Reconciliation with Bryant Schema

| Bryant Place field | Massey-grounded refinement | Rationale |
|-------------------|---------------------------|-----------|
| `lat`, `lon` | Keep unchanged | Location markers; not identity markers. Massey: identity is relational, not coordinate-based. |
| `spatial_extent` | Keep unchanged | Useful containment heuristic. Does not conflict with flows-first identity. |
| `contained_machine_ids` | Keep; complement with `flows_in/out` | `contained_machine_ids` = what is here (containment); `flows_in/out` = what touches here (relational). Orthogonal, both necessary. |
| `temporal_rate` (on Machine) | Keep on Machine; add `local_time_rate` to Place | `temporal_rate` = Machine-level operational clock; `local_time_rate` = Place-level temporal multiplier (Massey's addition). Resolves Bryant's open question #2. |
| `gravitational_type` (derived) | Keep; complement with `power_geometry_position` | `gravitational_type` = structural topology (who attracts whom); `power_geometry_position` = political-directional (who controls what). Same phenomenon at two levels. |
| `wallerstein_position` | Keep; `power_geometry_position` is finer-grained | `wallerstein_position` (core/semi-periphery/periphery) is Massey-adjacent but coarser. `power_geometry_position` as a triple adds directional precision. |
| `state_variables` | Keep Wave 0 canonical names; add Wave 2 Massey handles | New additions: `local_time_rate`, `power_geometry_position`, `active_trajectory_count` |
| `is_place` (discriminator) | Keep; Massey confirms Place IS Machine (throwntogetherness is a machine-assemblage phenomenon) | No conflict. |

---

## Source Index

**Read directly**: Wave 0 findings.md; Bryant findings.md; `Prime Radiant.md`; `research/README.md`; `brief.md`; `2026-04-27.md` §Gap Analysis; matiswiki/entities/doreen-massey.md; matiswiki/concepts/ (10 files: three-propositions, simultaneity-of-stories-so-far, power-geometry, throwntogetherness, global-sense-of-place, coexisting-heterogeneity, space-as-always-under-construction, space-as-relational-product, aspatial-globalisation, space-as-always-under-construction); matiswiki/synthesis/massey-bryant-multiplicity.md; matiswiki/synthesis/massey-bryant-relational-space.md.

**Read by sub-subagent**: Massey, *For Space* PDF (`/Users/aneeshsathe/Code/matiswiki/essays/raw_sources/massey-for-space.pdf`) → `notes/massey-for-space-book.md`.

**Not found / reconstructed**: Massey, *Space, Place, and Gender* (1994) — PDF not on disk; notes reconstructed from matiswiki/power-geometry.md + *For Space* back-refs → `notes/massey-spg-notes.md`. *World City* (2007) — deferred; not required for load-bearing outputs.

**Key gaps**: SPG full text unavailable; power-geometry three dimensions and SPG 1994: 149 page ref via matiswiki secondaries, not direct PDF read.
