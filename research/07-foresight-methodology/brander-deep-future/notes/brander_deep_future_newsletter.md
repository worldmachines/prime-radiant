# Notes — Gordon Brander, "Deep Future" Newsletter (squishy.computer, Oct 2025)

Source: https://newsletter.squishy.computer/p/deep-future

## 7-Stage Scenario Planning Pipeline

Brander operationalizes the Wack/Schwartz/Dator lineage as a 7-stage pipeline:

1. **Framing** — establish a focal question with clear timeframe and scope to guide research
2. **Environmental Scanning** — catalog forces driving change across domains (Social, Technological, Economic, Environmental, Political — and by extension Ethical, Demographic); map major actors; build research database
3. **Structural Analysis** — examine actor and force interactions; rank by impact × uncertainty; analyze pace layers (Stewart Brand); reveals what is changing quickly vs slowly; "pivot points" occur where fast and slow collide
4. **Scenario Identification** — identify pivotal forces (high-impact, high-uncertainty); explore collisions via 2×2 matrix or cross-impact analysis; yields "four or more windows into possible futures"
5. **Scenario Development** — develop in-depth descriptions exploring how futures might unfold; actor behavior; implications for focal question
6. **Signpost Monitoring** — develop list of indicators as "early warning signals for one scenario or another"; track them regularly
7. **Strategic Development** — identify strategies across scenarios; develop contingency plans; identify new research questions

## Key Concepts

**STEEP/STEEPED scanning**: Social, Technological, Economic, Environmental, Political (the article does not explicitly add Ethical and Demographic, but the broader STEEPED is the family standard)

**Pace layers** (Stewart Brand): reveal "what is changing quickly, and what is changing slowly." Pivot points occur where fast layers meet slow layers. Used in Stage 3 (Structural Analysis) to sort forces by change rate.

**Quadrant generation**: cross the two most pivotal uncertain forces on a 2×2 matrix → 4 scenario quadrants. Each quadrant is a distinct window into a possible future.

**Signposts**: "early warning signals" that indicate which scenario branch is materializing. Developed per scenario; monitored over time.

**Deep Future product**: closed-beta LLM tool by Subconscious (Gordon Brander's company), funded by Future of Life Foundation "AI for Human Reasoning" program. Not open-source. Methodology comes from published newsletter posts only.

## What the article does NOT specify

- No exact format for the 2×2 quadrant matrix (how pivotal uncertainties are selected)
- No explicit TAIDA reference (Brander covers this in a separate notes page)
- No Cynefin definitions (covered in "Strategy in Four Worlds")
- No Dator archetype names (though arc types in "Thing from the Future" map to Dator)
- No word budget or length constraint for signposts

## Operational handles for Prime Radiant

- Stage 3 = pace-layer sort on Bryant Machines (required `pace_layer` field)
- Stage 4 = Ritchey CCA filters the 4 quadrant candidates
- Stage 5 = LLM edit agent generates per-scenario graph states
- Stage 6 = per-scenario signpost list (3-5 observable indicators per scenario branch)
