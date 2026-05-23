# Research Plan — mesa-abm (Wave 5)

**Date**: 2026-05-23  
**Branch**: agent/mesa-abm  
**Goal**: Produce findings.md for bounded ABM sub-component, concepts only (no .py/.ts). Five deliverables: 3 sub-dynamics, Mesa-to-graph contract, boundary rule, pseudocode example, LLM+ABM frontier review.

---

## Prior context absorbed (required reading done)

- `Prime Radiant.md` — model-not-prediction, revisable, probability flows
- `research/README.md` — folder map, world-machines lens, era optimization
- `00-world-machines-eras/findings.md` — Wave 0 canonical state variables (23 vars), transitions, machine phases
- `01-ontology/bryant-onto-cartography/findings.md` — Bryant schema: Machine/Place/Path, EditOp vocabulary, gravitational types, data contract fields
- `02-causal-substrate/pearl-causal-dag/findings.md` — SCM formalism, what Pearl does NOT do (item 4: SOC/emergence = Mesa sub-model candidate), edit-language semantics
- `03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — MLP 3-level formalism, `geels_level` enum stub, niche emergence as highest-leverage ABM candidate
- `brief.md` — output spec

---

## Source strategy

### Delegate to sub-subagents (long content)

1. **Mesa docs** — https://mesa.readthedocs.io/ — extract: Model/Agent/Scheduler/DataCollector abstractions, spatial extensions, API shape. Notes → `notes/mesa-docs.md`
2. **Epstein & Axtell, *Growing Artificial Societies*** — foundational ABM; Sugarscape emergence patterns. Notes → `notes/epstein-axtell-sugarscape.md`
3. **AgentSociety arXiv 2502.08691** — LLM+ABM coupling pattern. Notes → `notes/agentsociety-2502.md`

### Fetch myself (short web content)

4. Masad & Kazil 2015 SciPy short paper — Mesa original
5. Kazil et al. JOSS 2025 — Mesa 3 current stable
6. Project Sid arXiv 2411.00114 — civilizational-scale ABM
7. AgentScen 2025 workshop summary
8. Eisenstein / Buringh & van Zanden on printing-press diffusion (historical data anchor)

### matiswiki (short concept pages)

9. Search matiswiki for ABM / agent-based / Mesa

---

## Synthesis plan (5 deliverables)

### 1. Three ABM sub-dynamics

Draw on: Pearl findings (item 4: emergence/SOC not SCM-capable), Geels findings (niche formation), Wave 0 variables that require bottom-up to populate.

Candidates (to develop with full justification):
- **Trade network formation**: preferential attachment + distance penalty → Champagne fairs → Atlantic shape. Top-down misses: path-dependency of network topology, clustering coefficients, non-linear threshold effects.
- **Idea diffusion (printing press / Reformation)**: local adoption thresholds → epidemic curve across city-nodes. Top-down misses: heterogeneous local adoption rates, network-topology-dependent diffusion timing.
- **Geels niche emergence**: agents = early adopters with threshold rules; emergent = niche critical mass and regime-breakthrough timing. Top-down misses: stochastic cascade dynamics, timing uncertainty under heterogeneous adoption.

### 2. Mesa-to-graph data contract

Map Bryant fields → Mesa.Model attributes. Use Wave 0 canonical state variable names as output keys. Three-phase interface:
- `__init__`: graph_state → Mesa.Model initialization
- `step() × N`: internal dynamics
- `DataCollector → graph_state update`: which derived metrics return as aggregate state-variable updates (no graph edits)

### 3. Boundary discipline rule

Core rule: ABM can only `update_state_variable`, never `add_machine`, `add_path`, `delete_path`, `reroute_path`, etc.
- Define aggregate state variable (float/int, no structural graph edits)
- List forbidden ops (the full EditOp enum minus `update_state_variable`)
- Detection: runtime check at Mesa→graph integration point
- Failure mode: ValueError + ABM output quarantined; simulation continues from pre-ABM state

### 4. Pseudocode example: printing-press diffusion 1450–1550

Mesa-API-shape pseudocode (~25 lines). Cities as agents. Adoption rule: city adopts if printing_press_neighbor_count × connectivity_weight > threshold. Show graph_state init and post-run state_variable update. Ground-truth: Buringh & van Zanden (2009) book production data; Eisenstein (1979) city diffusion timing.

### 5. LLM+ABM frontier review

- AgentSociety (2502.08691): LLM-driven agent behavior; maturity medium
- Project Sid (2411.00114): civilizational-scale; precedent but not coupled to structured graph
- AgentScen 2025: scenario generation; watch for v2
- Verdict: MVP uses Mesa standalone; v2 integrates LLM-steered agents

---

## Execution sequence

1. [DONE] Write this plan
2. Spawn 3 sub-subagents in parallel (Mesa docs, Epstein/Axtell, AgentSociety)
3. Fetch short papers myself (Mesa JOSS 2025, Project Sid, Masad 2015, Buringh & van Zanden)
4. Write notes for each short source
5. Compose findings.md from all notes files
6. Write STATUS.md
7. Commit

---

## Constraints

- NO .py/.ts files (even though brief.md mentions mesa_diffusion_example.py as optional — overridden)
- Word budget: ~1800, hard ceiling 2200
- All 7 sections must be present in findings.md
- Bryant handles, Wave 0 variables, Pearl causal-vs-emergent contrast must appear
