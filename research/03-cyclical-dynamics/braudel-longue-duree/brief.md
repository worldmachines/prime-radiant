# Research brief — Fernand Braudel, *longue durée* and three-tiered civilization-and-capitalism

**Read first**: `../../00-world-machines-eras/brief.md`. Braudel is methodologically foundational for the whole framework — every other historical brief implicitly stands on him.

## Why this matters for the Prime Radiant

Braudel is the **methodological grandfather** of any historical-scale simulation. He distinguishes three temporal layers that operate at different speeds, and that distinction *is* the world-machine framework's three-machine-simultaneity structure read at higher resolution.

The PRD lists Braudel as honorable mention with the note "heavyweight reading; the priors above already operationalize most of what Braudel argued for. Add if a future iteration needs a deeper account of how slow material life undergirds fast political events." For the MVP, this brief produces the *minimum* Braudel we need.

## What to extract

### Three temporal layers

1. **Long-term structures (la longue durée)** — slow change at the scale of centuries: geography, climate, demography, mentalités, technological substratum. The *almost-immobile history*.
2. **Medium-term conjunctures (la conjoncture)** — change at the scale of decades to a century: economic cycles, demographic waves, state formation.
3. **Short-term events (l'événement, histoire événementielle)** — change at the scale of years or less: battles, crises, treaties. Surface foam.

For Braudel, the explanatory power runs *upward* from longue durée: events are mostly determined by conjuncture, which is mostly determined by longue durée. The historian's mistake is to focus on the surface.

### *Civilization and Capitalism* — three-tier economic model

1. **Material life** (the *structures of everyday life*): subsistence, basic transport, domestic economy. Stable, slow.
2. **Market economy** (transparent exchange): regulated, visible, competitive. Medium-paced.
3. **Capitalism** (the *anti-market*): monopolistic, opaque, predatory; high-level networks that capture rather than serve markets.

This three-tier distinction is operationally important: Braudel's "capitalism" is *not* the market — it sits above it and extracts from it.

### Braudel ↔ World Machines

- The three world machines' simultaneity is Braudel's three temporal layers at civilizational scale: the **Dusk machine** is short-term event-foam (zombie persistence); the **Day machine** is conjuncture (operating regime); the **Dawn machine** is *longue durée* (slow accumulation of new substrate).
- Inversely: the simulator's stepping must respect Braudel's layers. A 25-year tick captures conjuncture well, undersamples longue durée (need 100-yr ticks for that, which the PRD already specifies pre-1800), and oversamples événement (which we shouldn't try to capture at all).
- Braudel's *anti-market* (capitalism in his sense) is what Rao's MM produces by 1600 and what Arrighi tracks through hegemonic cycles. The DM may or may not produce its own anti-market form.

## Questions for the research agent

1. **Temporal layer mapping**: confirm the simulator's variable-step regime (100-yr ticks pre-1800; 25-yr ticks post-1800; possibly 25-yr ticks for forward simulation) against Braudel's layers. Identify which variables move at which layer and require which sampling rate.
2. **Three-tier economy as schema layers**: should the simulator carry `material_life`, `market`, `anti-market` as three separate sub-graphs that influence each other? Or as edge-labels? Propose.
3. **Mentalité as state variable**: Braudel's "mentalités" (slow-changing cognitive structures) maps onto Meadows' rung-2 leverage point (paradigms) and onto Rao's world-machine phenomenology. Propose a *measurable* mentalité proxy per machine (probably composite of: literacy mix, dominant cosmology, governing temporal sense).
4. **Anti-market signatures**: identify the historical anti-market formations from 1200–2026 (the Champagne fairs network → Genoese banker-merchants → Antwerp / Amsterdam centers → London City → Wall Street). For each, characterise its node-type in the simulator schema.
5. **Critique**: Braudel's framework is mid-20th-century and Mediterranean-centric. Identify what Braudel misses about the DM (probably: digital flows; networked rather than centered anti-market; post-national / sub-national mentalité formations).

## Operational handles

- A three-layer time-stepping scheme: `longue_durée_state`, `conjoncture_state`, `event_state`, each updated at its own rate
- A `mentalité_index` per polity, composite, updated at the longue durée rate
- A separate `anti_market` sub-graph that overlays the market sub-graph
- Anti-market hub nodes (Genoa, Antwerp, Amsterdam, London, NYC) with hegemonic-cycle phase information that interlocks with Arrighi (see `../../05-world-systems/chase-dunn-wallerstein-arrighi/brief.md`)

## Primary sources

- Fernand Braudel, *The Mediterranean and the Mediterranean World in the Age of Philip II* (1949). Read the methodological introduction and the layer-1 (geography) chapters.
- Fernand Braudel, "Histoire et sciences sociales: La longue durée" (*Annales*, 1958). The methodological manifesto. Read this if you read nothing else by Braudel.
- Fernand Braudel, *Civilization and Capitalism, 15th–18th Century*, three volumes (1979): I. *The Structures of Everyday Life*; II. *The Wheels of Commerce*; III. *The Perspective of the World*. Volume III is the most directly relevant.
- For the Annales school context: Lucien Febvre, Marc Bloch. Note that the *Annales* tradition is the historiographic ancestor of cliodynamics; Turchin is partial heir.
- For critique: Bernard Bailyn, "Braudel's Geohistory — A Reconsideration" (*Journal of Economic History*, 1951); Olivia Harris on mentalité; Renaud Morieux on geography.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/fernand-braudel.md`.

## Output

```
findings.md
  ## Three-layer temporality with sampling-rate mapping
  ## Three-tier economy as schema layers (proposal)
  ## Mentalité as state variable
  ## Anti-market hub inventory 1200–2026
  ## Critique: what Braudel misses about DM
  ## Source index
```

Keep under ~2500 words. Braudel is foundational; the operational payoff is moderate but the methodological discipline is high.
