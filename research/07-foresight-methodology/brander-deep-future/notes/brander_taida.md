# Notes — Gordon Brander, TAIDA (gordonbrander.com/notes/taida/)

Source: https://gordonbrander.com/notes/taida/

## TAIDA Method — Five Phases

TAIDA is a Swedish futures methodology (originated by Karlöf & Lundgren, developed by Chalmers / Swedish Institute for Futures Studies). Brander adopts it as the per-cycle loop scaffold.

| Phase | Name | Description |
|---|---|---|
| **T** | Tracking | "trace and describe changes that affect the focal question" — environmental scanning; STEEPED force identification |
| **A** | Analyzing | "analyze changes and generate scenarios" — structural analysis, cross-impact ranking, quadrant scenario generation |
| **I** | Imaging | "gathering insights about plausible futures; create images of what is desired" — scenario development; narrative construction |
| **D** | Deciding | "identify strategies to meet threats and achieve goals" — strategic development; robust strategies across scenarios |
| **A** | Acting | "plans don't carry out themselves; make it happen" — implementation; signpost monitoring |

## Related Methodologies Referenced

From the TAIDA page, Brander links to:
- Cross-impact analysis (for the Analyzing phase)
- Pace layers (for the Tracking/Analyzing phases — what changes slowly constrains what changes fast)
- Amara's Law ("we tend to overestimate the short-term and underestimate the long-term" — relevant to Tracking phase calibration)
- VUCA (Volatility, Uncertainty, Complexity, Ambiguity — the uncertainty characterization that Cynefin supersedes)

## Mapping TAIDA to Brander's 7-Stage Pipeline

| TAIDA Phase | Maps to Brander Stage | Maps to Prime Radiant operation |
|---|---|---|
| Track | Stage 2: Environmental Scanning | STEEPED scan over Bryant graph nodes at tick T |
| Analyze | Stage 3–4: Structural + Scenario ID | Pace-layer sort + CIA + quadrant generation |
| Image | Stage 5: Scenario Development | LLM edit agent populates 4 scenario branches |
| Decide | Stage 7: Strategic Development | Ensemble debate; robust-strategy identification |
| Act | Stage 6: Signpost Monitoring | Per-scenario signpost list; track at T+1 |

Note: TAIDA's "Act" maps to signpost monitoring rather than implementation because the Prime Radiant is a simulator, not an execution engine. "Acting" in the simulator = setting signpost thresholds that determine which scenario branch gets weight at the next tick.

## Operational handles for Prime Radiant

TAIDA provides the per-tick scaffolding that organizes the 7-stage pipeline:
```
tick(T):
  T: scan_steeped(graph_at_T)             # Track
  A: rank_forces_cia(steeped_output)      # Analyze
  I: generate_quadrant_scenarios(top_2)   # Image
  D: wind_tunnel_strategies(4_scenarios)  # Decide
  A: emit_signposts(4_scenarios)          # Act → monitor at T+1
```

## Key property: TAIDA is cyclic

Unlike the 7-stage pipeline (which reads linearly), TAIDA is explicitly a cycle. The "Act" phase feeds back into the next cycle's "Track" phase. In the Prime Radiant:
- Signposts emitted at tick T become additional scan targets at tick T+1
- Confirmed signposts at T+1 shift the scenario probability distribution
- Updated distribution seeds the next CIA ranking
