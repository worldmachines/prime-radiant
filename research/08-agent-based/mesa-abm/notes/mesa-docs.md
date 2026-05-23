# Mesa Framework Abstractions — Notes
Source: mesa.readthedocs.io (fetched 2026-05-23)

---

## Core Abstractions

### Model
The base class for all simulations. Subclass `mesa.Model` and call `super().__init__(seed=seed)` in `__init__`. Mesa 3.x automatically provides:
- `model.agents` — an `AgentSet` holding all live agents; auto-maintained
- `model.steps` — integer step counter, auto-incremented each call to `model.step()`
- `model.time` — float simulation time (starts 0.0), used in discrete-event scheduling
- `model.random` — seeded RNG instance derived from `seed`
- `model.running` — boolean flag; set to `False` to halt batch runs early

`Model.__init__` signature (user subclass pattern):
```python
class MyModel(mesa.Model):
    def __init__(self, n=10, seed=None):
        super().__init__(seed=seed)
        # create agents, grids, datacollector here
        MyAgent.create_agents(model=self, n=n)
```

`Model.step()` — user-defined; advances simulation one tick. Typically calls `self.agents.shuffle_do("step")` and `self.datacollector.collect(self)`. No default implementation; must be overridden.

Time advancement helpers (Mesa 3.x):
- `model.run_for(n)` — advance by n steps/time units, processing scheduled events
- `model.run_until(t)` — advance to absolute time t
- `model.schedule_event(func, at=T)` / `model.schedule_recurring(func, Schedule(interval=I))` — discrete-event API for non-uniform time steps

### Agent
Subclass `mesa.Agent`. In Mesa 3.x, agents no longer take `unique_id` as a constructor argument — Mesa assigns it automatically. Reserved attributes: `agent.unique_id`, `agent.model`.

`Agent.__init__` signature:
```python
class MyAgent(mesa.Agent):
    def __init__(self, model):
        super().__init__(model)
        self.state_var = initial_value
```

`Agent.step()` — user-defined method called by AgentSet activation. Contains the agent's per-tick logic. Removal: call `agent.remove()` (not scheduler-based as in older Mesa).

Class method `Agent.create_agents(model=self, n=n)` — bulk-creates n agents and registers them with `model.agents`.

### AgentSet (replaces Scheduler)
`model.agents` is an `AgentSet` — an ordered collection with query, filter, and activation methods. Replaces all five Mesa 2.x scheduler classes (`BaseScheduler`, `RandomActivation`, `SimultaneousActivation`, `StagedActivation`, `RandomActivationByType`).

Key activation methods:
- `agents.do("method_name")` — call method on each agent in current order
- `agents.shuffle_do("method_name")` — shuffle then call (recommended default)
- `agents.map(func)` — call and collect return values as list

Key query/filter methods:
- `agents.select(lambda a: condition)` — returns filtered AgentSet; chainable
- `agents.get("attr")` — returns list of attribute values across all agents
- `agents.agg("attr", func)` — compute aggregate (e.g., `np.mean`)
- `agents.groupby("attr")` — group agents by attribute value
- `agents.set("attr", value)` — bulk-set attribute on all agents in set

Activation patterns available via composition:
- Sequential: `agents.do("step")`
- Random: `agents.shuffle_do("step")`
- Simultaneous (compute-then-advance): two-phase `do()` calls
- Type-based: maintain separate AgentSets per type, activate independently
- Conditional: `agents.select(cond).shuffle_do("step")`

### DataCollector
Instantiated directly in `Model.__init__` (Mesa 3.x removed `initialize_data_collector()`):

```python
self.datacollector = mesa.DataCollector(
    model_reporters={"Gini": compute_gini},   # key → func(model) or attr string
    agent_reporters={"Wealth": "wealth"}       # key → agent attr string
)
```

`DataCollector.collect(model)` — call inside `Model.step()` to snapshot current state. Typically called first in the step before agents act, or after, depending on desired semantics.

Retrieving data:
- `model.datacollector.get_model_vars_dataframe()` — returns DataFrame indexed by step, columns = model reporter names
- `model.datacollector.get_agent_vars_dataframe()` — returns DataFrame with MultiIndex (Step, AgentID), columns = agent reporter names

Export:
```python
df.to_csv("results.csv")
```

---

## Spatial Extensions

Mesa 3.x restructures spatial APIs around a **Cell/CellAgent** model for discrete space:

### Discrete Grid (Cell-based, Mesa 3.x)
`OrthogonalMooreGrid(dimensions, torus=True, random=self.random)` — 2D grid where each cell has up to 8 neighbors (Moore neighborhood). Key attributes:
- `grid.all_cells` — iterable over all cell objects
- `cell.agents` — agents currently occupying the cell
- `cell.neighborhood` — neighboring cells; `cell.neighborhood.select_random_cell()` for movement

Grid variants available: `OrthogonalVonNeumannGrid` (4 neighbors), `NetworkGrid` (graph topology), `VoronoiGrid`.

Agent types for spatial models:
- `CellAgent` — mobile, can move between cells via `self.cell = new_cell`
- `FixedAgent` — immobile, permanently attached to a cell
- `Grid2DMovingAgent` — convenience subclass with built-in grid movement helpers

### Network Grid
`NetworkGrid` places agents on nodes of a networkx graph. Agents navigate by moving between connected nodes. Useful for social networks, supply chains, or any relational topology.

### Legacy Grids (Mesa 2.x, still functional but superseded)
`SingleGrid`, `MultiGrid` — classic cell-based grids. `SingleGrid` enforces one agent per cell; `MultiGrid` allows stacking. Both expose `grid.get_neighbors(pos, moore=True)` and `grid.move_agent(agent, pos)`. Continuous space (`ContinuousSpace`) allows float coordinates with `distance_to()` and neighbor queries by radius.

### PropertyLayer
Cells can carry properties (e.g., temperature, resources) stored as grid-wide numpy arrays, enabling fast vectorized environmental updates decoupled from agent logic.

---

## API Shape — Quick Reference

| Call | Purpose |
|------|---------|
| `Model.__init__(seed=None)` | Initialize; call `super().__init__(seed=seed)` |
| `Model.step()` | Advance one tick; user-defined |
| `Model.run_for(n)` | Run n steps (convenience loop) |
| `Agent.__init__(model)` | Register with model; `super().__init__(model)` |
| `Agent.step()` | Per-tick logic; user-defined |
| `agent.remove()` | Remove agent from simulation |
| `Agent.create_agents(model, n)` | Bulk-create n agents |
| `DataCollector.collect(model)` | Snapshot reporters at current step |
| `DataCollector.get_model_vars_dataframe()` | DataFrame of model-level time series |
| `DataCollector.get_agent_vars_dataframe()` | DataFrame of agent-level time series |
| `mesa.batch_run(ModelClass, parameters, max_steps, rng, data_collection_period)` | Parameter sweep runner |

Running N steps and extracting metrics:
```python
model = MoneyModel(n=100, seed=42)
for _ in range(50):
    model.step()
gini_df = model.datacollector.get_model_vars_dataframe()  # shape: (50, n_model_reporters)
agent_df = model.datacollector.get_agent_vars_dataframe() # MultiIndex: (step, agent_id)
```

Reading external state at initialization — standard pattern: pass external data as constructor args, assign to `self`, then build agents/grids from it:
```python
class WorldModel(mesa.Model):
    def __init__(self, trade_matrix, n_agents, seed=None):
        super().__init__(seed=seed)
        self.trade_matrix = trade_matrix   # external numpy array or dict
        TraderAgent.create_agents(model=self, n=n_agents)
```

Batch runs with parameter sweep:
```python
results = mesa.batch_run(
    MoneyModel,
    parameters={"n": range(10, 110, 10), "width": 10},
    max_steps=100,
    number_processes=1,
    data_collection_period=1,  # collect every step
)
results_df = pd.DataFrame(results)
```

---

## Key Observations for Integration

1. **Scheduler is gone in Mesa 3.x.** All activation logic lives on `AgentSet` via `do()`/`shuffle_do()`. This means agent-activation order is a first-class parameter, not baked into a class choice — relevant for modeling synchronous vs. asynchronous institutional change.

2. **AgentSet composability is the main leverage point.** `select()` + `shuffle_do()` lets you activate heterogeneous agent populations (e.g., "all Merchants this tick, then all States") without subclassing schedulers. Directly maps to pace-layer differentiation in Prime Radiant machine cards.

3. **DataCollector is the canonical output path.** Model-level reporters (aggregate metrics like Gini) and agent-level reporters (per-agent state) are both DataFrame-ready. The `get_model_vars_dataframe()` output is indexed by step — easy to join against external time-series data for calibration.

4. **External state injection is constructor-native.** No special API; pass numpy arrays, dicts, or networkx graphs as `__init__` args and store on `self`. Agents can then read `self.model.trade_matrix` etc. This is the integration point for loading Machine Card data into a simulation at startup.

5. **`batch_run()` handles N-step loops and parameter sweeps.** For Prime Radiant use: set `max_steps`, use `data_collection_period=1` to get per-step traces, then analyze via Pandas. The `rng` parameter accepts a list of seeds for reproducible ensemble runs.

6. **Discrete-event scheduling (`schedule_event`, `run_for`) enables non-uniform time.** Relevant if machine transitions have irregular cadences (e.g., crises at stochastic intervals rather than every tick).

7. **Mesa 3.1 will remove the Time module entirely.** Any existing code using `BaseScheduler` or its subclasses needs migration to AgentSet methods before that release. The migration guide is at `mesa.readthedocs.io/en/stable/migration_guide.html`.
