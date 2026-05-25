# Mesa 3.x Boundary Notes — Wave 7 Research

**Compiled**: 2026-05-25
**Research question**: Does Mesa 3.x DataCollector support structural output (new nodes, graph topology changes), or only scalar/aggregate values?

---

## Mesa DataCollector — Confirmed Output Boundary

Source: mesa.readthedocs.io/stable/apis/datacollection.html (WebFetch, 2026-05-25)

Mesa's DataCollector collects four types of data:
1. **model-level data** — model_reporters: functions called with the model as argument
2. **agent-level data** — agent_reporters: functions called on each agent
3. **agent-type-level data** — agenttype_reporters: by agent type
4. **tables** — custom table data

**Return types**: All outputs are pandas DataFrames via:
- `get_model_vars_dataframe()` — model metrics indexed by tick
- `get_agent_vars_dataframe()` — agent data with tick + agent_id columns
- `get_agenttype_vars_dataframe()` — type-specific agent data
- `get_table_dataframe()` — custom tables

**Critical finding**: DataCollector is **limited to scalar and aggregate values**. It cannot capture:
- New agent types appearing during simulation
- Graph topology modifications
- Structural changes to the simulation network

This is an architectural boundary, not just a soft convention. Mesa's design is centered on collecting attribute values and computed metrics, stored in `model_vars` (maps reporters to value lists over time). No mechanism exists to output a structural edit command from a Mesa step to an external system.

---

## Implication for Option A / Option B

**Mesa's architectural design enforces Option A by construction.** Even if Option B were adopted at the conceptual level, implementing it would require:
1. A custom (non-DataCollector) output channel from Mesa model steps
2. A mechanism to serialize structural edit proposals as typed objects (not scalars)
3. A separate validation/rollback system that mirrors what the LLM-edit-agent already provides

This is architecturally redundant. Mesa does not have a native pathway for emitting `add_machine` or `add_coupling` commands. Option B would require building a custom output layer on top of Mesa — which effectively recreates the LLM-edit-agent's validation pipeline in ABM form. The cleaner design is Option A: Mesa outputs scalars (via DataCollector), LLM-edit-agent reads those as inputs, LLM-edit-agent owns structural edits.

---

## AgentSociety Architecture (from readthedocs.io/stable)

Source: agentsociety.readthedocs.io (WebFetch, 2026-05-25)

AgentSociety architecture:
- **LLM domain**: complex social behaviors (movement, employment, consumption, social interaction) — driven by psychological attributes (emotions, needs, motivations)
- **Environment/ABM domain**: urban spaces, transportation, infrastructure, public resources — governed by ABM rules

**Division of labor**: "Critical low-level mechanics (e.g., mobility, market-clearing) are governed by ABM rules, while high-level decisions deploy LLMs for soft reasoning and negotiation."

**Key finding on structural edits**: The documentation does NOT grant the ABM engine any structural edit capability. Agent creation/removal is handled through external configuration, not through runtime ABM step output. The LLM makes behavioral decisions; the ABM enforces structural mechanics.

This mirrors Option A: LLM = high-level structural decisions; ABM = low-level mechanics.

---

## Source Log

- mesa.readthedocs.io/stable/ — WebFetch (overview)
- mesa.readthedocs.io/stable/apis/datacollection.html — WebFetch (DataCollector API)
- agentsociety.readthedocs.io — WebFetch (architecture)
- WebSearch: "Mesa ABM DataCollector model reporters agent-level output types" — confirmed scalar/DataFrame output only
