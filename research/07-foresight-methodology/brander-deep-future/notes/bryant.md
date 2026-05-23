# Notes — Bryant Onto-Cartography findings (schema substrate)

Source: `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md`

## Relevant schema fields for Brander integration

### `pace_layer` field on Machine (required)

Already defined in Bryant findings as a required field:
```
pace_layer: PaceLayer  # required
PaceLayer enum: nature | culture | governance | infrastructure | commerce | fashion
```

This field is what the Brander brief says to "bake pace-layer rate into the Machine schema." It already exists. The Brander brief refines the assignment rules.

### `regime` field on Machine (required)

```
regime: Regime  # required; MM=complicated, DM=complex, LM=chaotic
Regime enum: clear | complicated | complex | chaotic
```

This is the field that flips LLM reasoning mode per Cynefin.

### Bryant gravitational types — pace layer correlation

| Gravitational type | Typical pace layer | Rationale |
|---|---|---|
| `bright` (Day machine) | Infrastructure / Governance | Major attractors change on decade-century timescales |
| `dark` (new entry) | Commerce / Fashion | New machines enter fast layers first |
| `rogue` (Dawn entry) | Fashion → Commerce | Disrupts existing order; initially fast-layer visible |
| `satellite` | Commerce / Infrastructure | Orbits a bright object; same or one layer faster |
| `dim` (Dusk) | Infrastructure → Governance | Legacy infrastructure decays slowly |
| `black_hole` | Nature / Culture | Total organizational capture; changes only at geological pace |

### Venice 1500 worked example (already in Bryant findings)

| Machine | `pace_layer` | `regime` | Rationale |
|---|---|---|---|
| Venice (Place) | governance | complex | City-state governance; complex Cynefin |
| Arsenale (Machine) | infrastructure | complicated | State shipyard; industrial complex |
| Constantinople route (Path) | commerce | complicated | Trade route; commercial pace |
| Alexandria route (Path) | commerce | complicated | Commercial spice trade |

## Edit operations for pace-layer changes

From Bryant edit language:
- `reroute_path` = the core DM-bracketing-MM operation = also a pace-layer signal
- When a fast-layer machine (Commerce) starts routing around a slow-layer machine (Governance), it signals pace-layer mismatch → potential regime change

## Key constraint for Brander pipeline

At Stage 3 (Structural Analysis), the pace-layer sort separates forces into:
- **Slow forces**: Nature + Culture + Governance machines → structural constraints
- **Fast forces**: Commerce + Fashion machines → visible trend signals

Pace-layer tension points (fast pushing against slow) = "pivot points" per Brander = candidates for pivotal uncertainty in CIA matrix.
