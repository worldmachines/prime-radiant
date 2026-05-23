# Mesa 3: Agent-based modeling with Python in 2025 (JOSS 2025) — Notes
Source: ter Hoeven et al. (2025), JOSS 10(107), 7668. DOI: 10.21105/joss.07668
URL: https://joss.theoj.org/papers/10.21105/joss.07668

---

## What changed in Mesa 3

Mesa 3 represents a major API overhaul from Mesa 1.x/2.x:

**Scheduler removed**: All five legacy scheduler classes (RandomActivation, SimultaneousActivation, etc.) deprecated and removed. Replaced by `AgentSet` with methods:
- `AgentSet.shuffle_do("step")` — random-order activation (replaces RandomActivation)
- `AgentSet.do("step")` — fixed-order activation

**AgentSet**: New first-class citizen. `Model.agents` is an `AgentSet`. Can be filtered, sorted, shuffled. Agents added with `self.agents.add(agent)`.

**Spatial model**: New Cell/CellAgent model. Primary grid types:
- `OrthogonalMooreGrid` — 8-neighbor grid (Moore neighborhood)
- `OrthogonalVonNeumannGrid` — 4-neighbor grid
- `NetworkGrid` — NetworkX graph (key for Prime Radiant integration)
- `ContinuousSpace` — continuous 2D space

**DataCollector**: Unchanged API. `DataCollector(model_reporters={...}, agent_reporters={...})` in `__init__`; `datacollector.collect(self)` called each step.

## Stable current API shape

```
class MyModel(mesa.Model):
    def __init__(self, N, **kwargs):
        super().__init__(**kwargs)
        self.datacollector = mesa.DataCollector(
            model_reporters={"metric_name": lambda m: compute(m)}
        )
        for i in range(N):
            self.agents.add(MyAgent(self))

    def step(self):
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)
```

## NetworkGrid for Prime Radiant

`NetworkGrid(G)` where G is a NetworkX graph. Place nodes from Bryant schema can be the NetworkX nodes. Agents positioned on nodes. `grid.get_neighbors(node_id)` returns adjacent nodes. This is the correct spatial extension for Place-to-Place diffusion modeling.

## batch_run

`mesa.batch_run(MyModel, parameters={...}, iterations=N, max_steps=M)` returns a list of dicts (one per step per run), directly convertible to pandas DataFrame. This is the interface for running N-step parameter sweeps and extracting aggregate metrics.

## Key insight for Prime Radiant integration

Model parameters are passed as constructor kwargs — graph_state fields (machine ids, state variables, connectivity weights) inject cleanly at `Model.__init__`. `DataCollector` returns metrics as pandas DataFrame, which maps to `update_state_variable` operations on the graph. The framework has no special mechanism for external state injection/extraction — it's just Python constructor args and DataFrame output.
