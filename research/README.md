# Prime Radiant — Research

This folder houses the research briefs that feed the **minimum viable Prime Radiant** — a simulator for the three world-machine eras: **Modernity** (~1200–2025), **Divergence** (~1650–present, ascending), and **Liveness** (speculative horizon, 2000–2400).

The Prime Radiant (per Asimov's *Foundation*, see `../Prime Radiant.md`) is the model-instrument: not a prediction, but a navigational chart of probability flows across the population of possible civilizational futures, revisable as reality diverges. The full vision is in `../2026-04-27.md`. Here, the scope is narrower: a working model of the three eras and the transitions between them.

## What each subfolder is

Each leaf folder is a **research brief for one expert/model** mentioned in the PRD's theoretical priors stack. A brief is a self-contained prompt for an agent to:

1. Investigate the model from primary and high-quality secondary sources.
2. Extract **operational handles** — typed variables, mechanisms, typologies, parameters that can be lifted into the simulator.
3. Read the model **through the world-machines lens**: which era does it speak about? what does it say about transitions? how does it constrain or generate Modernity / Divergence / Liveness dynamics?
4. Produce a fixed-format `findings.md` (output spec inside each brief).

## How to use a brief

Spawn a research agent with the brief as its prompt. The agent:

- Reads `00-world-machines-eras/brief.md` first (anchor — what we are modeling).
- Reads its own folder's `brief.md`.
- Investigates (web search, primary texts, papers).
- Writes `findings.md` next to its brief.
- Optionally adds sub-artifacts (`schema_fragment.json`, `state_variables.md`, `transition_mechanism.md`).

## Folder map

| Folder | Lens |
|---|---|
| `00-world-machines-eras/` | The Rao framework itself — what we are modeling |
| `01-ontology/` | What *is* a machine? — schema substrate (Bryant, DeLanda, Latour, Massey) |
| `02-causal-substrate/` | How do nodes propagate? — formal substrates (Pearl DAG, Meadows SD) |
| `03-cyclical-dynamics/` | Why do eras turn over? — Turchin, Perez, Geels, Tainter, Braudel |
| `04-physical-substrate/` | What conservation laws bind a machine? — Smil, West, Hidalgo |
| `05-world-systems/` | How are eras unevenly distributed across space? — Sassen, Chase-Dunn/Wallerstein/Arrighi |
| `06-network-information/` | The informational/cognitive layer of an era — Castells |
| `07-foresight-methodology/` | Discipline on scenario generation — Dator, Ritchey, Brander, Tetlock |
| `08-agent-based/` | Optional bottom-up sub-models — Mesa |

## The world-machines lens (must read before any brief)

Each era has a **core optimization** and a **drive type** that the simulator must represent:

| Era | Core optimization | Drive |
|---|---|---|
| Modernity | Legibility, convergence | Pull (telos of Progress) |
| Divergence | Variety, plurality, ontological doubt | Push (small-scale independent forces) |
| Liveness | Capture-resistance, aliveness, self-organized criticality | Speculative — possibly emergence from feedback |

Each era follows a ~900–1000 year lifecycle (~400 build / ~400 operate / ~100–200 decline). At any moment three machines run in parallel — **Dawn** (constructing), **Day** (operating), **Dusk** (declining). The transition dynamics — how a Dawn machine matures into a Day machine, how heretics inside a Day machine become founders of the Dawn machine, how a Dusk machine generates "energetic zombies" and "intelligent ghosts" — are what the Prime Radiant must reproduce.

For full canonical framing, read `00-world-machines-eras/brief.md`.

## Cost discipline

The MVP target is a simulator covering ~1200 CE → ~2400 CE that can render legible the *transition mechanisms* between machines. Briefs should keep their findings within a budget — ~2000–4000 words per `findings.md`, with operational handles emphasized over historiographic detail. Theory is means, not end.
