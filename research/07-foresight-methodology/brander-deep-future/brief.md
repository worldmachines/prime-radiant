# Research brief — Gordon Brander, *Deep Future* (LLM-agentic scenario planning)

**Read first**: `../../00-world-machines-eras/brief.md`. Companion briefs: `../dator-four-archetypes/brief.md`, `../ritchey-morphological-analysis/brief.md`.

## Why this matters for the Prime Radiant

Brander's *Deep Future* (Subconscious / squishy.computer; closed beta 2025–26, funded by the Future of Life Foundation's "AI for Human Reasoning" program) is the **closest active analogue** to what the Prime Radiant must do procedurally per simulation step. Brander has operationalized the Wack/Schwartz/Dator scenario-planning lineage as an LLM-agentic pipeline. We won't get the source (closed beta), but we get the methodology, and the methodology maps onto our 25-year stepping cleanly.

This brief is on the priority pre-spike reading list (PRD item #4 and #5).

## What to extract

### The seven-stage pipeline (per-step template)

1. **Framing**: focal question, timeframe, scope (for us: which polity / city / region; what's the simulation question for this step).
2. **Environmental scanning (STEEPED)**: Social, Technological, Economic, Environmental, Political, Ethical, Demographic forces. Structured pre-step input that prevents anchoring on most-salient forces.
3. **Structural analysis**: actor mapping; rank forces by *impact × uncertainty*; **pace-layer sort (Stewart Brand)** — slow layers (infrastructure, culture) constrain fast layers (technology, politics).
4. **Scenario identification**: cluster pivotal forces (high-impact, high-uncertainty); generate 4 quadrant scenarios from the two most pivotal uncertainties via 2x2 matrix or cross-impact analysis. Direct adopt.
5. **Scenario development**: explore each scenario in depth (our existing per-step generation).
6. **Signpost monitoring**: per scenario, generate 3–5 observable indicators that would confirm that branch is materializing.
7. **Strategic development**: robust strategies across multiple futures (not directly used by the simulator, but useful for the UI layer).

### Pace layers (Brand) — required schema field per machine

Slow → fast: Nature, Culture, Governance, Infrastructure, Commerce, Fashion. Each layer constrains the layers above (fast) and is constrained by layers below (slow). The PRD says "bake pace-layer rate into the `Machine` schema as a required field."

### Risk vs uncertainty (Knight / Cynefin)

Brander operationalizes Knight's distinction:
- **Risk** = known outcomes with assignable probabilities (Cynefin: clear / complicated)
- **Uncertainty** = unknown possible outcomes (Cynefin: complex / chaotic)

In risk regimes, optimize. In uncertainty regimes, optimize for *robustness across multiple futures*. The simulator operates in the uncertainty regime by default. Suggested schema field: `regime: clear | complicated | complex | chaotic` per node.

### TAIDA scaffold (per-cycle structure)

Track → Analyze → Image → Decide → Act. Swedish futures method Brander uses. Adopt as the per-step loop template.

### "Thing from the Future" (Situation Lab card game)

Arc (growth / collapse / discipline / transform — same as Dator) + Terrain + Object + Mood cards combine to force generation of scenarios that wouldn't arise from deliberate planning. **Direct UI adopt for the Calvino story-prompt mode**: instead of free-form text only, offer a card-shuffle option that constrains the story prompt against the simulation graph state.

## Questions for the research agent

1. **Per-step template**: produce the canonical 7-stage flow as a pseudocode/markdown template that each forward simulation step follows.
2. **STEEPED checklist**: for each of the seven force categories, define what *graph signals* the simulator would scan to identify forces operative at that step.
3. **Pace-layer assignment**: every machine in the schema is assigned to one pace layer. Produce the rules (e.g., infrastructure machines = Infrastructure layer; trade networks = Commerce; constitutions = Governance; languages = Culture; biomes = Nature). This *is* the schema-required field.
4. **Regime classifier**: classify the world-machine eras into Cynefin regimes. (MM operation = complicated; MM Dusk = complex; DM = complex/chaotic; LM construction = chaotic.) Each step inherits a regime tag.
5. **Quadrant scenario generator**: per step, identify the two most pivotal uncertainties (probably via cross-impact + structural analysis) and generate 4 quadrant scenarios. Specify the LLM-prompt template.

## Operational handles

- A per-step pipeline implementation with 7 stages
- `pace_layer: {nature, culture, governance, infrastructure, commerce, fashion}` on every machine
- `regime: {clear, complicated, complex, chaotic}` per node, derived
- Signpost-monitoring output per scenario branch (3–5 indicators)
- Card-shuffle story-prompt UI affordance (for the Calvino layer — future work, but flag here)

## Primary sources

- https://newsletter.squishy.computer/p/deep-future — methodology announcement (Oct 2025)
- https://newsletter.squishy.computer/p/strategy-in-four-worlds — risk/uncertainty operationalization
- https://gordonbrander.com/notes/scenario-planning/ — method notes
- https://gordonbrander.com/notes/cross-impact-analysis/ — structural analysis tool
- https://gordonbrander.com/notes/taida/ — TAIDA scaffold
- https://gordonbrander.com/pattern/thing-from-the-future/ — card-game method
- Orthogonal Bet podcast Feb 2026 (Sam Arbesman, Long Now / Lux Capital) — most substantive public discussion
- https://deepfuture.now — closed beta waitlist; not open-source
- Stewart Brand, *The Clock of the Long Now* (Basic Books, 1999) — pace layers original
- Pierre Wack, "Scenarios: Uncharted Waters Ahead" (*HBR*, 1985) — Shell scenario planning origin
- Peter Schwartz, *The Art of the Long View* (Doubleday, 1991) — Scenario planning canonical
- Cynefin: David Snowden & Mary Boone, "A Leader's Framework for Decision Making" (*HBR*, 2007)

## Output

```
findings.md
  ## 7-stage per-step pipeline (pseudocode template)
  ## STEEPED checklist with graph-signal mappings
  ## Pace-layer assignment rules (with examples)
  ## Cynefin regime per WM era
  ## Quadrant scenario generator prompt template
  ## TAIDA mapping to the per-step loop
  ## "Thing from the Future" UI affordance design
  ## What Brander does NOT solve for us (long-horizon coherence, urban ontology, no open code)
  ## Source index
```

Keep under ~3500 words. The deliverable that matters most: the 7-stage per-step pipeline template, which becomes the simulator's per-tick procedure.
