# Notes — Gordon Brander, "Thing from the Future" (gordonbrander.com/notes/thing-from-the-future/)

Source: https://gordonbrander.com/notes/thing-from-the-future/ (redirected from /pattern/thing-from-the-future/)

Created by: Stuart Candy & Jeff Watson / Situation Lab

## Four Card Types

The game uses four combinatorial card categories:

| Card type | Description | Examples |
|---|---|---|
| **Arc** | Future trajectory + timeframe | Grow / Collapse / Discipline / Transform; 10 years / 100 years / etc. |
| **Terrain** | Context / domain | Education, Security, Health, Transportation, etc. |
| **Object** | The concrete thing from that future | An artifact, document, tool, product, organism |
| **Mood** | Emotional inflection | Excitement, Dread, Confusion, Hope, Nostalgia |

## How It Works

1. Draw one card from each deck (Arc + Terrain + Object + Mood)
2. The combination creates a constrained scenario prompt: "In a [timeframe] [Arc] future, in the domain of [Terrain], there is a [Object] that evokes [Mood]"
3. Participant creates a tangible artifact representing that imagined future state
4. The artifact forces concretization — you cannot stay abstract when designing a specific thing

## Arc Cards = Dator Archetypes

The four Arc directions map exactly to Dator's Four Futures Archetypes:

| Arc card | Dator archetype | Wave 0 / Bryant regime |
|---|---|---|
| **Grow** | Continuation | MM Day, `complicated`, `fiat_progress_credibility > 0.50` |
| **Collapse** | Collapse | MM Dusk, `complex/chaotic`, `mm_byproduct_load = critical` |
| **Discipline** | Disciplined Society | DM-adjacent, `complicated`, `zombie_persistence_index > 0.60` |
| **Transform** | Transformation | DM Day, `complex`, `heretic_density > 0.05`, `pluralism_index > 2.5` |

This mapping is CONFIRMED by Brander's scenario planning notes (gordonbrander.com/notes/scenario-planning/) where the Arc types appear with the same four categories as Dator.

## Purpose as a Foresight Tool

Thing from the Future is a "tool for scenario planning" — specifically for Stage 5 (Scenario Development) in Brander's pipeline. It forces generation of scenarios that wouldn't arise from deliberate planning by:
- Constraining the domain (Terrain) to prevent topic drift
- Forcing emotional grounding (Mood) to make scenarios visceral rather than abstract
- Requiring a concrete object (Object) to prevent hand-waving
- Setting directional trajectory (Arc) to ensure distinct quadrant characters

## Calvino Story-Prompt Mode UI Design (for Prime Radiant)

The Prime Radiant's Calvino story-prompt mode adapts Thing from the Future as follows:

**Card-shuffle UI affordance**:
- **Arc card**: automatically set from current step's dominant Dator archetype distribution (e.g., if Disciplined 0.35 + Transformation 0.26, player can choose Arc or let it be randomly weighted)
- **Terrain card**: derived from the active graph node (city/region/machine type selected in the constellation-graph view)
- **Object card**: randomly drawn from a set generated from the current step's Bryant `machine_type` × `substrate` combinations (e.g., a `corporeal/inanimate` machine from the Venice graph = a ship, a warehouse, a canal gate)
- **Mood card**: derived from the step's `narrative_coherence` + `mm_byproduct_load` composite (low coherence + high load → Dread; high coherence + low load → Excitement)

**Generated story prompt** = "In a [timeframe] [Arc] future for [Terrain/city-name], there is a [Object/machine-type] that carries the mood of [Mood]. Tell the story of one day in its life."

This forces the Calvino narrative layer to be:
1. Grounded in the current graph state (not free-floating fantasy)
2. Constrained to one of the four scenario branches
3. Emotionally calibrated to the current era's state variables

## What the card shuffle does NOT solve

- Long-horizon coherence: each card draw is independent; no memory across 25-year steps
- Consistency with the scenario graph: the LLM must be prompted to constrain the story to facts established in the scenario branch
- Disambiguation when Mood conflicts with Terrain (e.g., Excitement + Collapse arc)
