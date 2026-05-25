# Notes — research/01-ontology/massey-for-space/findings.md

## Source

Doreen Massey, *For Space* (Sage, 2005) + *Space, Place, and Gender* (1994 via matiswiki). Refines Bryant's Place from a containment object into a *flows-first, relational, throwntogether* construct. Adds three load-bearing schema additions: (1) `flows_in`/`flows_out` as primary identity carriers on Place; (2) `local_time_rate` as a per-Place temporal multiplier (resolves Bryant's open question on heterogeneous clocks); (3) `power_geometry_position` as a directional-political triple distinct from Bryant's structural `gravitational_type`. Also pins the per-step simulator OUTPUT FORMAT as `stories_so_far: list[StoryEntry]` with mid-sentence narrative truncation.

## Entities the schema must represent

- **Place** (extends Bryant Machine) — IDENTITY is now relational, not coordinate-based. Per Massey 2005: 130: "places are collections of those stories, articulations within the wider power-geometries of space." A Place is defined by **what it touches**, not by what it contains. `lat`/`lon`/`contained_machine_ids` are kept but reduced to secondary location markers; `flows_in/out` are primary.
- **Flow** (NEW typed object — flows-first identity carrier). Fields:
  - `id: str` (namespaced, e.g. `"flow:silk-venice-1500"`)
  - `flow_type: FlowType` (Bryant's existing enum: `energy | matter | information | semiotic | capital`)
  - `origin_id: str` (Place.id or Machine.id)
  - `destination_id: str` (Place.id or Machine.id)
  - `direction_controlled_by: str` (Machine.id of who initiates/controls this flow — the power-geometry carrier)
  - `blocked: bool` (`True` = excluded/refused flow; missing-links are AS CONSTITUTIVE as present flows)
- **TrajectoryRef** — identifier referencing an ongoing story-so-far meeting at this place (including non-meetings).
- **PowerGeometryPosition** (typed triple, attachable to any Machine or Place) — see Attributes.
- **SimulatorStep** / **StoryEntry** — the per-step OUTPUT FORMAT structure (see Vocabularies/Output spec).

## Relations the schema must encode

- **`flows_in: list[Flow]`** and **`flows_out: list[Flow]`** (BOTH REQUIRED on Place) — primary identity. Place is *constituted by* inbound and outbound trajectories. Blocked/refused flows count too: "the non-meetings-up, the disconnections and the relations not established, the exclusions" (Massey 2005: 130) are constitutive of place specificity.
- **`active_trajectories: list[TrajectoryRef]`** (optional on Place) — ongoing stories-so-far meeting at this place.
- **`contained_machine_ids` vs. `flows_in/out`** are ORTHOGONAL (both required, not equivalent):
  - `contained_machine_ids` answers: what is HERE? (containment — Bryant's primary handle)
  - `flows_in/out` answers: what TOUCHES here? (relational — Massey's primary handle)
- **Direction of flow control** is encoded on Flow as `direction_controlled_by: str` (which Machine controls direction, volume, inclusion/exclusion).

## Attributes / state variables

- **`flows_in: list[Flow]`** (REQUIRED on Place).
- **`flows_out: list[Flow]`** (REQUIRED on Place).
- **`local_time_rate: float [0.1, 10.0]`** (REQUIRED on Place), baseline 1.0. Per-place temporal multiplier on the global simulation step.
  - 1.0 = global baseline (~25 yr/tick).
  - >1.0 = faster local time (high-flow hub).
  - <1.0 = slower local time (low-flow periphery).
  - Recomputed at each step from `flows_in/out` density + `active_trajectories` count:
    - `flow_density = len(flows_in) + len(flows_out)`
    - `trajectory_count = len(active_trajectories)`
    - `local_time_rate = clamp(0.5 + (flow_density / FLOW_DENSITY_BASELINE) * 0.3 + (trajectory_count / TRAJECTORY_BASELINE) * 0.2, min=0.1, max=10.0)`
  - Resolves Bryant's open question #2 (heterogeneous clocks) at the PLACE level — complementary to Bryant's `temporal_rate` (per-Machine operational clock).
- **`power_geometry_position`** (optional triple on Machine or Place):
  - `mobility_score: float [0.0, 1.0]` — fraction of relevant flows this actor can initiate or re-route at will.
  - `connectivity_score: float [0.0, 1.0]` — fraction of global network reachable; derived from `gravitational_weight` of incident paths.
  - `agency_over_flows: float [0.0, 1.0]` — fraction of flows passing through this actor that this actor CONTROLS (direction, volume, who is included/excluded).
  - Distinct from Bryant's `gravitational_type` which is structural-topological. PowerGeometryPosition adds a *directional political* dimension: two equally bright objects may differ radically in who controls their flows.
  - Measurable historical proxy: `agency_over_flows ≈ toll/tariff_revenue / total_flows_passing_through`.
- **`active_trajectory_count`** (optional state variable) — count of ongoing stories meeting at this Place.

## Vocabularies / enums

- `FlowType` (on Flow): inherited from Bryant — `energy | matter | information | semiotic | capital`.
- `PowerGeometryPosition` is a typed TUPLE (not an enum): `(mobility_score, connectivity_score, agency_over_flows)` ∈ `[0.0, 1.0]^3`.
- **Per-step simulator output format** (pinned by Massey at the schema/output-spec boundary):

```
SimulatorStep {
  tick: int,                       // global step number (e.g. tick=60 = 1500 CE)
  tick_range: (int, int),          // (1500, 1525)
  world_machine_phase: {           // from Wave 0
    MM: "day", DM: "dawn", LM: null
  },
  stories_so_far: [                // ONE entry per active Place at this tick
    {
      place_id: str,
      place_name: str,
      local_time_rate: float,      // Massey: per-place temporal modifier
      effective_years: float,      // tick_range_duration × local_time_rate
      story_so_far: str,           // 2–4 sentence narrative ending mid-sentence
                                    // or with explicit "so far" qualifier — NO CLOSURE
      active_flows: [
        { flow_id, flow_type, direction, controlled_by }
      ],
      blocked_flows: [             // exclusions are as constitutive as inclusions
        { flow_id, exclusion_reason }
      ],
      power_geometry_positions: [
        { actor_id, mobility, connectivity, agency_over_flows }
      ],
      state_variables: [
        { name, value, wave_source, canon_flag }
      ]
    },
    ...
  ]
}
```

## Constraints

- **`flows_in` and `flows_out` are REQUIRED on every Place** — primary identity carriers, not optional metadata.
- **`local_time_rate` is REQUIRED on every Place**, range `[0.1, 10.0]`, baseline 1.0, recomputed each step.
- **`blocked: bool` on Flow IS a first-class field** — refused/excluded flows count toward place specificity. A Place's identity includes what it does NOT touch (Massey: "the non-meetings-up, the disconnections").
- **`story_so_far` string MUST end mid-sentence or with explicit "so far" qualifier** — no closure. This operationalizes Massey's Proposition 3 (space as always-under-construction) at the output-format level. NOT a stylistic preference: a structural constraint on the simulator's output.
- **One `StoryEntry` per active Place per tick** — output format must be a LIST of coexisting narratives, not a single canonical state. Massey: "space as a simultaneity of stories-so-far."
- **Reconciliation with Bryant fields** (the Massey additions do NOT modify Bryant's existing fields):
  - `lat`, `lon`, `spatial_extent`: kept unchanged (location markers only).
  - `contained_machine_ids`: kept; complemented by `flows_in/out` (orthogonal, both required).
  - `temporal_rate` (on Machine): kept; `local_time_rate` (on Place) is additive.
  - `gravitational_type`: kept; `power_geometry_position` is additive (different axis).
  - `wallerstein_position`: kept; `power_geometry_position` is finer-grained.
  - `is_place` discriminator: kept; Massey confirms Place IS Machine (throwntogetherness is a machine-assemblage phenomenon).

## Tensions / deferred decisions

- **`FLOW_DENSITY_BASELINE` and `TRAJECTORY_BASELINE` calibration constants** are not pinned — needed for `local_time_rate` formula. Defer to empirical tuning.
- **Mapping `power_geometry_position` to `gravitational_type` recompute** — these are independent axes but should be jointly used in queries. Composition rule not specified.
- **`agency_over_flows` historical measurement gap** — toll/tariff_revenue / total_flows_passing_through is the proposed proxy but historical data sparsity prevents precise estimation pre-1700.
- **Multi-Place membership of single Machine** — a transnational Machine (e.g., the Catholic Church c. 1500) constitutes flows at MANY Places simultaneously. Current schema treats Place containment as scalar (`place_id` on Machine); does not capture distributed machines whose flow-presence at multiple places is constitutive.
- **`SPG (1994)` page references via matiswiki secondaries** — power-geometry three dimensions not from direct PDF read. Some risk of secondary-source drift.
- **Output-format vs. schema boundary** — `SimulatorStep` / `StoryEntry` is technically an output format, not a schema. But Massey's claim is ontological: the per-step output STRUCTURE encodes the ontological commitment to multiplicity. Tension between treating it as a Pydantic class (in schema.py) vs. a render-only template.

## Direct quotes worth preserving

- Massey 2005: 9: "space as a simultaneity of stories-so-far."
- Massey 2005: 130 (load-bearing): "If space is rather a simultaneity of stories-so-far, then places are collections of those stories, articulations within the wider power-geometries of space. Their character will be a product of these intersections within that wider setting, and of what is made of them. And, too, of the non-meetings-up, the disconnections and the relations not established, the exclusions. All this contributes to the specificity of place."
- Massey 2005: 145 (multiple coexisting times): "The times of these places are many. Science parks embody not only recent economic calculation but also long histories of social struggle… Place as event... The containment is impossible."
- Massey 1994: 149 / 2005: 101 (power-geometry): "Different social groups have distinct relationships to this anyway differentiated mobility: some are more in charge of it than others; some initiate flows and movement, others don't; some are more on the receiving end of it than others; some are effectively imprisoned by it."
- Massey 2005: 14 (warning against the inverse error): "in the gadarene rush to abandon the singularity of the modernist grand narrative... what has been adopted in its place is a vision of an instantaneity of interconnections. But this is to replace a single history with no history." (The simulator must produce MANY histories, all ongoing, all now.)
- Bryant's open question #2 (this brief resolves it): "`temporal_rate` is a single float — crude approximation of Bryant's pluralistic time. Production simulator needs heterogeneous clocks. The field is the hook."
- Identity claim: "A Place is defined by what it touches, not by what it contains. The `flows_in`/`flows_out` lists are primary identity carriers; `lat/lon` and `contained_machine_ids` are secondary location markers."
- Skiddaw rocks example (pp. 133–137): geological time (500M years), glacial time (10k years), and tourist-economy time (decades) coexist at the same place with no common temporal denominator.
