# Research brief — Frank Geels, Multi-Level Perspective (MLP) on sociotechnical transitions

**Read first**: `../../00-world-machines-eras/brief.md`, `../turchin-structural-demographic/brief.md`, `../perez-techno-economic/brief.md` (Geels operates between these two altitudes).

## Why this matters for the Prime Radiant

Geels's MLP is the **transition-mechanism layer**. Turchin gives socio-political cycles at high altitude. Perez gives techno-economic paradigms at mid altitude. Smil gives material throughputs at low altitude. Geels gives us *how transitions actually happen* between niche, regime, and landscape — at 25–50 year timescales that align perfectly with our 25-year stepping resolution.

This is the layer the PRD specifically calls out as filling the gap between Turchin/Perez (high altitude) and Smil (low altitude).

## What to extract

### Three-level structure

- **Niches**: protected spaces where radical innovations are nurtured (R&D labs, subsidized markets, social movements). High variation, low stability.
- **Regime**: the dominant sociotechnical configuration in a sector (e.g., car/oil regime, fossil-electricity regime, modern medicine regime). Stable, locked-in.
- **Landscape**: exogenous slow-changing context (climate, demography, geopolitics, cultural macro-trends).

### Transition pathways (Geels & Schot 2007 typology)

1. **Transformation** — landscape pressure on regime, regime adapts gradually; niches play minor role.
2. **Reconfiguration** — landscape pressure on regime, regime absorbs niche innovations selectively, reconfiguring without full overthrow.
3. **Technological substitution** — landscape pressure on regime + mature niche ready; niche substitutes regime.
4. **De-alignment / re-alignment** — landscape pressure destabilises regime before a mature niche exists; period of uncertainty, then re-alignment around a new regime.

These four pathways are an **operational handle** — each can be encoded as a transition-class label that the LLM edit proposal agent can be conditioned on.

### Geels ↔ World Machines

- Each world machine is a **landscape** at civilizational scale. The MM landscape was *legibility-progress*; the DM landscape is *plurality-throwntogetherness*; the LM landscape would be *liveness-self-organization*.
- Within a Day machine, regimes are sector-specific configurations consistent with the machine's logic (the modernist nation-state regime; the modernist factory regime).
- Within a Day machine, niches host the next machine's seeds — DM-flavored niches inside the MM (Spinoza's pluralism; the Lunar Society; vernacular print culture as decoupled from official scripture).
- A WM transition is Geels' **de-alignment / re-alignment** pathway at civilizational scale: landscape pressure destabilises the regime before a mature niche exists; this is the Gramsci Gap.

## Questions for the research agent

1. **Pathway typology operationalization**: each 25-year tick, the simulator classifies each sector's transition activity as one of the four pathways. Define detection criteria. Worked example: classify the 1900–1950 transition from horse to car in the US.
2. **Niche-as-Dawn-machine-shelter hypothesis**: test whether DM-flavored niches existed inside the MM operation phase. Find at least three concrete niches (Lunar Society, vernacular print culture, Hume-Smith heretical circles) and characterize them in Geels' terms.
3. **Landscape pressure as exogenous driver**: identify the 5–10 most consequential landscape pressures of the past century (climate change, demographic transition, decolonization, digitization, mass migration, AI emergence). Encode each as a `landscape_pressure` typed node in the schema.
4. **Coupling with Perez**: a Perez turning point in a paradigm corresponds to which Geels pathway? Likely *de-alignment / re-alignment* by default, but maybe *technological substitution* if the niche is mature (this is the Schumpeterian reading).
5. **Liveness Machine landscape signature**: what landscape pressures would have to accumulate for the LM landscape to lock in? Climate breakdown? AI ubiquity? Materials/energy bottlenecks? Propose a sensor for "LM landscape coming online."

## Operational handles

- `level: {niche, regime, landscape}` on every machine in the schema (in addition to its world-machine-era tag)
- `transition_pathway: {transformation, reconfiguration, substitution, de-alignment_re-alignment}` on every transition event
- `landscape_pressure` as a typed node sub-class with `target_regimes` and `intensity` fields
- Detection criteria for each pathway (codified as a classification function)

## Primary sources

- Frank W. Geels, "Technological transitions as evolutionary reconfiguration processes" (*Research Policy*, 2002). The foundational MLP paper.
- Frank W. Geels & Johan Schot, "Typology of sociotechnical transition pathways" (*Research Policy*, 2007). The pathway typology.
- Frank W. Geels, *Technological Transitions and System Innovations* (Edward Elgar, 2005).
- Frank W. Geels, "Socio-technical transitions to sustainability: A review of criticisms and elaborations of the Multi-Level Perspective" (*Current Opinion in Environmental Sustainability*, 2019).
- Smith, Voß, & Grin, "Innovation studies and sustainability transitions" (*Research Policy*, 2010) — secondary view.

## Output

```
findings.md
  ## MLP three-level formalism
  ## Pathway typology with detection criteria
  ## US horse→car transition (1900–1950) worked example
  ## DM-niche-inside-MM case studies (≥3)
  ## Landscape pressure node inventory + schema
  ## Perez × Geels coupling
  ## LM landscape sensor proposal
  ## Source index
```

Keep under ~3000 words.
