# Notes — Gordon Brander, "Strategy in Four Worlds" (squishy.computer)

Source: https://newsletter.squishy.computer/p/strategy-in-four-worlds

## Cynefin Framework (as used by Brander)

Four domains from Snowden & Boone (2007 HBR):

| Domain | Causality | Action mode | Examples |
|---|---|---|---|
| **Clear** | known-knowns; cause-effect obvious | sense-categorize-respond | production lines |
| **Complicated** | known-unknowns; factors knowable by experts | sense-analyze-respond | rocket science |
| **Complex** | unknown-unknowns; nonlinear behavior | probe-sense-respond | climate change |
| **Chaotic** | untraceable cause-effect | act-sense-respond | stampeding crowds |

## Risk vs. Uncertainty (Knight's Distinction)

Frank Knight's foundational definition:
- **Risk** = knowable outcomes with assignable probabilities (e.g., rolling a die)
- **Uncertainty** = unknowable outcome set; impossible to assign meaningful probabilities (e.g., AGI alignment)

Cynefin operationalizes this:
- **Risk regime** = Clear + Complicated (optimize for best outcome)
- **Uncertainty regime** = Complex + Chaotic (optimize for robustness across multiple futures)

## Strategic Posture per Regime

**Risk regime (Clear/Complicated)**: identify the "objectively correct" strategy; optimize.

**Uncertainty regime (Complex/Chaotic)**: "hold multiple scenarios in superposition, and use the contrasts like a wind tunnel" → develop *robust* rather than *optimal* strategies → become "antifragile to a wide range of possible plot twists."

## Methodology Steps (from article)

1. Identify drivers with uncertainty and impact (ballpark)
2. Map connections → surface feedback loops and leverage points
3. Generate scenarios from trend intersections
4. Wind-tunnel strategies across divergent scenarios
5. Develop contingency plans for specific scenarios
6. Shape futures using scenarios prescriptively

## Pivotal Uncertainty Identification

Key criteria for ranking forces:
- "Major drivers" with high "level of uncertainty" and high "potential for impact"
- "Weak signals that could have high potential impact"
- Superforecasting techniques for detailed estimation
- Mapping "feedback loops" connecting forces and actors

## Wind-Tunneling

Brander's key metaphor: "hold multiple scenarios in superposition, use contrasts like a wind tunnel." Robust strategy = performs acceptably across all quadrants, not optimally in one. This maps to ensemble debate in Prime Radiant: each ensemble member tests a strategy against their scenario branch.

## Scanning Categories

Article mentions: "social, technological, environmental, economic, political, and other categories" — confirming STEEP/STEEPED as the force-catalog framework.

## Operational handles for Prime Radiant

- `regime` field on Bryant Machine = Cynefin domain assignment per WM era
- MM = `complicated` (risk regime; optimize)
- DM = `complex` (uncertainty regime; scenarios)
- LM = `chaotic` (act-sense-respond; robustness required)
- "Wind-tunneling" = ensemble debate across 4 scenario branches
- Pivotal uncertainty selection = cross-impact analysis ranking (impact × uncertainty)
