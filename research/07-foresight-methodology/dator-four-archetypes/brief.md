# Research brief — Jim Dator, Four Futures Archetypes

**Read first**: `../../00-world-machines-eras/brief.md`.

## Why this matters for the Prime Radiant

Dator's Four Archetypes is the **simplest scenario-space discipline** the simulator can adopt. The PRD explicitly identifies this as a low-cost addition with high payoff: each ensemble member can be classified per step against four narrative logics, making ensemble divergence legible as a *distribution over narrative archetypes* rather than raw graph spread.

This is the right foresight primitive to operationalize first.

## What to extract

### The four archetypes

1. **Continuation** (Continued Growth): the system continues its current trajectory; trends extrapolate.
2. **Collapse**: catastrophic failure of the system; major disruption or breakdown.
3. **Disciplined Society**: in response to crisis, the system imposes order from above (authoritarian, planned, religious, ecological-discipline). Restraint-from-collapse.
4. **Transformation**: emergence of qualitatively new state — technology-mediated, spiritual, ecological. Phase transition to a new logic.

The claim is empirical: across many studies of how people imagine the future, narratives cluster into these four. They are *narrative attractors*.

### Dator ↔ World Machines

- **Continuation** = MM operation phase, naïvely extrapolated. (The MM thinks of itself as continuation.)
- **Collapse** = MM Dusk, dark scenario. (Tainter-flavored.)
- **Disciplined Society** = MM-revival / MM-extension. (Some metamodern projects are disciplined-society readings.)
- **Transformation** = DM and LM, viewed from MM's perspective. (The MM cannot see itself as transformable; the transformation archetype is the heretic-DM-inside-MM view.)

The mapping is *imperfect*. Multiple Dator archetypes can describe the same trajectory at different scales. The point is to use them as **diagnostic classifiers**, not as exclusive categories.

## Questions for the research agent

1. **Classifier design**: implement `classify_trajectory(graph_snapshots) → archetype_distribution ∈ ∆³`. Use an LLM-as-rule-engine on the per-step graph state. Specify the rubric.
2. **Worked example**: classify the actual 1950–2026 trajectory for the US into Dator archetypes (it probably reads as Continuation 1950–2000, Continuation+Collapse 2000–2020, Continuation+Disciplined 2020–2026; but test).
3. **Initialization strategy**: the PRD suggests initializing ensemble members with different archetype priors to ensure scenario-space coverage. Specify how: K members with one-hot archetype priors? Soft priors from a distribution?
4. **Mapping to WM transitions**: when an ensemble member's per-step archetype classification *changes*, what does that signal about WM transitions? Probably: a Continuation→Transformation shift signals a Dawn-machine moment.
5. **Limit**: Dator developed the framework from human imagination studies. Does it apply to *systems* (not just imagined futures)? Important: the simulator generates futures, but a classifier is what consumes them. Audit the validity transfer.

## Operational handles

- `classify_trajectory` function
- Ensemble-initialization strategy with one-hot priors
- UI signal: ensemble divergence rendered as bar chart over four archetypes

## Primary sources

- Jim Dator, "Alternative Futures at the Manoa School" (*Journal of Futures Studies*, 2009). The canonical introductory paper.
- Jim Dator, *Advancing Futures: Futures Studies in Higher Education* (Praeger, 2002).
- Foresight Guide on Dator's Four Futures: https://foresightguide.com/dator-four-futures/.
- Wendy Schultz on Manoa School methodology.
- Sohail Inayatullah on the Four Futures in CLA context.

## Output

```
findings.md
  ## Four archetypes definitions + rubric
  ## classify_trajectory function (pseudocode + LLM prompt)
  ## Worked US 1950–2026 classification trace
  ## Ensemble-initialization strategy
  ## Archetype-shift as WM-transition signal
  ## Limits of human-imagination → system-trajectory transfer
  ## Source index
```

Keep under ~2000 words.
