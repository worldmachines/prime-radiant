# Masad & Kazil, "Mesa: An Agent-Based Modeling Framework" (SciPy 2015) — Notes
Source: https://proceedings.scipy.org/articles/Majora-7b98e3ed-009 (SciPy Proceedings, pp. 51-58)
DOI: 10.25080/Majora-7b98e3ed-009

---

## What it introduces

Mesa is an open-source Apache 2.0 Python package for agent-based models. Original design goals:
1. Built-in core components OR customized implementations
2. Browser-based visualization
3. Results analyzable with Python data analysis tools (pandas, numpy)

## Original core abstractions (Mesa 1.x)

- **Model**: the world; holds scheduler, agents, DataCollector. `__init__` takes any parameters. `step()` advances simulation one tick.
- **Agent**: subclass with `step()` method. Has `unique_id` and `model` reference. Subclassed to add behavior.
- **Scheduler**: determines activation order. Original types: RandomActivation, SimultaneousActivation, StagedActivation (all deprecated in Mesa 3)
- **DataCollector**: collects model-level and agent-level data each step into pandas DataFrames. `get_model_vars_dataframe()`, `get_agent_vars_dataframe()`.
- **Grid/Space**: MultiGrid (multiple agents per cell), SingleGrid, NetworkGrid (NetworkX-based)

## Significance

- First Python-native ABM framework (vs. Java-based NetLogo, MASON, Repast)
- NetworkGrid was the key innovation for network-topology-based models (relevant to Prime Radiant: agents on a Bryant Place graph)
- Minimal dependencies; composable design

## Integration pattern (original)

```
model = MyModel(**graph_state_params)
for _ in range(N_steps):
    model.step()
results = model.datacollector.get_model_vars_dataframe()
```
Graph state injected at `__init__`; results extracted as pandas DataFrame after N steps.

## Limitations acknowledged

- No parallel execution (single-threaded Python)
- Visualization is browser-based but basic
- No built-in geographic/GIS integration
- No LLM coupling (2015 — pre-GPT)
