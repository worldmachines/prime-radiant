# Research brief — Mesa and agent-based modelling (ABM) as bounded sub-component

**Read first**: `../../00-world-machines-eras/brief.md`. Recall the PRD's stance: ABM is *optional* and *bounded* — not an architectural replacement.

## Why this matters for the Prime Radiant

The Prime Radiant is **top-down**: hand-authored DAG + LLM-proposed edits + ensemble validation. ABM is **bottom-up**: agents with micro-rules that produce emergent macro patterns. These are different epistemologies that *compose at the sub-component level but fight at the architecture level*.

ABM earns a brief because some sub-dynamics need genuine bottom-up emergence: trade network formation, migration flows, disease-analog diffusion, niche formation in Geels' MLP terms. For those, drop in Mesa as a bounded sub-model that reads from / writes to the main graph state.

## What to extract

### Mesa (Python ABM framework)

- **Mesa 3.x** (stable as of 2025 JOSS publication): mature, well-documented, growing community.
- Core abstractions: `Model` (the world), `Agent` (entities with rules), `Scheduler` (turn order), `DataCollector` (output).
- Spatial extensions: grids, networks, continuous space.
- Visualization: built-in browser-based viz.

### Use cases relevant to the Prime Radiant

- **Trade network formation**: agents = polities or merchants; rules = preferential attachment, distance penalty; emergent = trade network structure that matches historical record (Champagne fairs → Atlantic).
- **Migration flows**: agents = households; rules = push/pull from origin/destination; emergent = aggregate migration patterns.
- **Disease-analog diffusion**: agents = nodes; rules = local infection; emergent = epidemic curves, useful for modelling idea-diffusion (e.g., Reformation, scientific revolution).
- **Niche emergence (Geels MLP)**: agents = early adopters; rules = adoption thresholds; emergent = niche-to-regime takeover dynamics.

### What ABM does NOT do for the simulator

- Does not give us the symbolic structure of the world machines (legibility-vs-variety-vs-liveness optimization regimes are not naturally emergent from micro-rules).
- Does not give us causal-interventional reasoning (Pearl gives us that).
- Does not give us per-step narrative generation.

### Watching

- **AgentSociety** (arXiv 2502.08691) — LLM+ABM coupling, ongoing research.
- **AgentScen 2025** — workshop on LLM-driven ABM scenarios.
- These hybrid architectures may eventually supersede pure-Pearl-DAG-with-LLM-edits; for the MVP we don't bet on them.

## Questions for the research agent

1. **Sub-component candidates**: identify 3 specific sub-dynamics in the MM/DM/LM modeling task where ABM clearly outperforms a top-down approach. Justify each.
2. **Mesa interface design**: specify the data contract for Mesa sub-models to integrate with the main graph state. Schema: graph_state → Mesa.Model.init; Mesa.Model.step × N; Mesa.Model.collect → graph_state updates.
3. **Boundary discipline**: how do we prevent ABM sub-models from drifting the simulator's epistemology toward bottom-up? Recommend a hard rule (e.g., ABM sub-models can only update *aggregate state variables*, never propose graph edits).
4. **Worked example**: build a tiny Mesa model (~30 lines of code) for one sub-dynamic — say, printing press diffusion across European cities 1450–1550 — that integrates with the main graph state.
5. **Hybrid frontiers**: review AgentSociety, AgentScen 2025, and any 2026 LLM+ABM work. Identify which patterns might be ready to adopt for v2 of the simulator.

## Operational handles

- A Mesa-to-graph data contract
- A boundary rule preventing ABM from proposing graph edits
- One worked sub-model that matches one PRD-spike scorecard item

## Primary sources

- Project Mesa: https://mesa.readthedocs.io/ — docs and tutorials
- David Masad & Jacqueline Kazil, "Mesa: An Agent-Based Modeling Framework" (PROC. SciPy 2015)
- Kazil et al., "Mesa 3" (JOSS 2025) — current stable
- Joshua Epstein & Robert Axtell, *Growing Artificial Societies: Social Science from the Bottom Up* (Brookings, 1996) — Sugarscape, foundational ABM
- Project Sid / AgentSociety (arXiv 2411.00114) — civilizational-scale agent simulation precedent
- AgentSociety (arXiv 2502.08691) — LLM-ABM coupling

## Output

```
findings.md
  ## ABM where it earns its place (3 sub-dynamics)
  ## Mesa-to-graph data contract
  ## Boundary discipline rule
  ## Worked example (≤30 lines, integrates with main graph state)
  ## LLM+ABM frontier review (≥3 papers)
  ## Source index

mesa_diffusion_example.py  (optional: the printing-press example)
```

Keep under ~2000 words. ABM is bounded sub-component, not architecture.
