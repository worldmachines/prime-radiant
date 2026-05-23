# Research brief — World-systems analysis (Wallerstein, Chase-Dunn, Arrighi)

**Read first**: `../../00-world-machines-eras/brief.md`, `../../03-cyclical-dynamics/braudel-longue-duree/brief.md` (Braudel is the methodological substrate), `../../03-cyclical-dynamics/perez-techno-economic/brief.md` (Arrighi and Perez interlock).

## Why this matters for the Prime Radiant

World-systems analysis supplies the **uneven spatial distribution** of every world-machine phase. Not every polity is at the same point in the MM construction/operation/decline lifecycle — the MM was *constructed* in the European core and *imposed on* peripheries. The simulator must represent this asymmetry.

World-systems also supplies the **hegemonic cycle** mechanism (Arrighi's *Long Twentieth Century*): financial expansion as terminal phase of hegemony. Directly relevant for the MM 2026 reading (US-as-late-hegemon, financialization as MM Dusk signature). The PRD notes that Arrighi is "especially relevant for 2026 projection start" and that this is directly responsive to Rao's *American subsystem of the world machine* framing in the 2026-04-27 prompts.

## What to extract

### Core concepts (Wallerstein)

- **World-system**: a self-contained economic-political unit; modern world-system is one (capitalist world-economy, since ~1500).
- **Core / semi-periphery / periphery**: structural positions in the world-economy with different production profiles (high-skill / mixed / low-skill).
- **Kondratiev cycles** (~50 years, A-phase expansion / B-phase contraction).
- **Hegemonic transitions**: Genoa-Iberia (~1500) → Netherlands (~1600) → Britain (~1800) → US (~1900) → ?
- **Decolonization and incorporation**: the world-system expands by incorporating new peripheries; once-the-globe-is-incorporated, the system has nowhere to grow.

### Arrighi's systemic cycles of accumulation

- Each hegemonic cycle has two phases: **material expansion** (real goods, infrastructure, productive capacity) and **financial expansion** (capital becomes free of productive constraints, seeks return in financial form alone).
- Financial expansion is the **terminal signature** of a hegemonic cycle.
- The transition to a new hegemon is preceded by a "signal crisis" (loss of hegemonic financial centrality) and a "terminal crisis" (loss of hegemonic political centrality).

### Chase-Dunn (world-systems formalization)

- Quantitative testing of world-systems hypotheses using historical datasets.
- Long cycles in the political-economy data: hegemony / rivalry / war / re-hegemony.
- Pre-modern world-systems (Bronze Age, classical Mediterranean) as sister formations.

### World-systems ↔ World Machines

- The MM as a *world-system* mechanism: legibility was the European core's *export* to the periphery (cadastral mapping, currency standardization, legal systems). Reading MM through Wallerstein illuminates the asymmetric phase distribution.
- Arrighi's late-financialization signal **is** an MM Dusk marker. The US financial expansion (1970s–present) is exactly Arrighi's terminal-cycle signature.
- The DM may correlate with the system-wide transition phase — neither a clean hegemonic transition (no clear successor) nor a stable re-hegemony.
- Rao's "American subsystem of the World Machine" prompt is *exactly* the world-systems request: situate the US in the world-system rather than treating it as a standalone story.

## Questions for the research agent

1. **Core/semi-periphery/periphery as state variable**: every polity carries `world_system_position: {core, semi-periphery, periphery}` per year. Source the data for 1500–2026 (Bornschier & Chase-Dunn have classifications; Babones too).
2. **Hegemonic cycle phase**: for each hegemonic candidate (Genoa, Netherlands, Britain, US, China?) identify the material-expansion vs financial-expansion phase boundary year. Operationalize as a transition event.
3. **MM-as-world-system thesis**: test by tracking which polities adopted the MM legibility moves (cadastres, surnames, standard measures) and in what order. Was adoption ordered by core → periphery? If so, MM phase-position depends on world-system position.
4. **"American subsystem" specification**: build the data for the US as a subsystem of the world machine 1776–2276. Genealogy from Venice → Netherlands → Britain → US (Rao's prompt suggests Venice influence on the founding fathers; Hume's friendship with Franklin). 250-year future trajectory: signal crisis → terminal crisis → ?
5. **Multi-polar transitions**: Arrighi's framework assumes serial hegemony. If the DM is a moment of *no clear hegemonic successor*, what does world-systems theory say? Is it stuck or in a structurally novel state?

## Operational handles

- `world_system_position: {core, semi-periphery, periphery}` per polity per year
- `hegemonic_cycle_phase: {pre-hegemony, material_expansion, financial_expansion, terminal_crisis, post-hegemony}` per candidate hegemon
- An `american_subsystem` overlay subgraph that traces US through-line from Venetian republicanism to 2276
- Cycle-phase to MM-phase mapping table

## Primary sources

- Immanuel Wallerstein, *The Modern World-System I: Capitalist Agriculture and the Origins of the European World-Economy in the Sixteenth Century* (Academic Press, 1974) — volumes II, III, IV (2011) continue.
- Immanuel Wallerstein, *World-Systems Analysis: An Introduction* (Duke UP, 2004). Compact intro.
- Giovanni Arrighi, *The Long Twentieth Century: Money, Power, and the Origins of Our Times* (Verso, 1994, 2010). Canonical for hegemonic cycles.
- Giovanni Arrighi, *Adam Smith in Beijing* (Verso, 2007). China as next hegemon thesis.
- Christopher Chase-Dunn & Thomas Hall, *Rise and Demise: Comparing World-Systems* (Westview, 1997).
- Chase-Dunn et al., "Settlement and political-military networks" — UC Riverside Institute for Research on World-Systems. http://irows.ucr.edu/
- Salvatore Babones on world-systems classifications.
- For Venice → American influence: Filippo Sabetti, *Civilization and Self-Government: The Political Thought of Carlo Cattaneo*; Eric Nelson on the Hebrew Republic and American founders; the Venetian Renaissance reception in the founders' libraries.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/david-s-landes.md` (adjacent), `globalisation-as-inevitability-rhetoric.md`.

## Output

```
findings.md
  ## World-systems formalism
  ## Hegemonic cycle phase data (Venice → US, with phase-boundary dates)
  ## MM-as-world-system: adoption ordering test
  ## American subsystem trace 1776–2026 + forward sketch
  ## Multi-polar DM transition: framework strain
  ## Source index
```

Keep under ~3000 words. American-subsystem trace is the highest-value deliverable for Rao's specific prompt.
