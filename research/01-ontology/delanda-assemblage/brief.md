# Research brief — Manuel DeLanda, assemblage theory

**Read first**: `../../00-world-machines-eras/brief.md` and `../bryant-onto-cartography/brief.md` (DeLanda is the historical-specificity layer on top of Bryant's ontology).

## Why this matters for the Prime Radiant

DeLanda's *A Thousand Years of Nonlinear History* (1997) is the **closest published precursor** to the Prime Radiant. He runs a 1000-year machinic history of 1000–2000 CE organized into geological / biological / linguistic flows. If anyone has already done what we are attempting, it is DeLanda.

His *A New Philosophy of Society* (2006) and *Assemblage Theory* (2016) supply the parameter space we lack: explicit typed dimensions along which an assemblage can vary — **territorialization ↔ deterritorialization**, **coding ↔ decoding** — that map cleanly onto graph edits.

## What to extract

### Core concepts

- **Assemblage**: a heterogeneous configuration of parts whose properties are not reducible to the parts' own properties. Wholes that emerge from interaction without being identical to the sum.
- **Two assemblage axes** (operational handles):
  - *Territorialization* (stabilizing identity, fixing boundary) ↔ *Deterritorialization* (destabilizing, lines of flight)
  - *Coding* (linguistic / symbolic capture by an identity rubric) ↔ *Decoding* (escape from symbolic capture)
- **Contingent vs self-maintaining assemblages**: some configurations are merely contingent; others stabilize into self-maintaining wholes via feedback. The transition is the interesting event.
- **Three historical flows** in *Thousand Years*: lava/geology (cities, fortifications, trade routes), biomass/biology (population, disease, ecology), language/symbol (vernaculars, standardization, print).

### How DeLanda's frame maps onto the world-machine eras

- **MM** = period of intense *territorialization + coding*: nation-states, cadastres, vernaculars compressed into national languages, standard weights and measures. Pure MM logic = maximum coding + territorialization.
- **DM** = *deterritorialization + decoding*: identity proliferation, post-national affiliations, ontological doubt as a feature. DM logic literally is DeLanda's *line of flight* generalized.
- **LM** = open — possibly *meta-assemblage*: configurations of for-itself machines that re-territorialize *around their own continuity* rather than around external rubrics.

This mapping is provisional but operational — your job is to test it.

## Questions for the research agent

1. **Parameter extraction**: enumerate the variables DeLanda treats as continuous (territorialization-index, coding-index) and propose how each maps onto a Bryant-style state variable. Should each machine in the schema carry a `(territorialization, coding)` tuple in [0,1]²?
2. **Three-flows model**: DeLanda's lava / biomass / language flows — are these three orthogonal sub-graphs in our simulator? Or three views on a single graph? Pin down.
3. **Phase transitions**: in *Thousand Years*, where does DeLanda show a *transition* between assemblage configurations? Find at least three concrete transitions (e.g., decline of medieval autonomy of cities; emergence of national vernacular ~1500; industrial restructuring ~1800) and produce their schematic representation: which nodes / edges flipped which axes?
4. **Compare with Pearl**: DeLanda is implicitly causal but non-DAG (he allows cycles and feedback). How does his framework reconcile with Pearl's DAG formalism? (Likely answer: time-unrolled DAG with intra-tick ODE — see `../../02-causal-substrate/pearl-causal-dag/brief.md`.)
5. **Operationalization vs philosophy**: DeLanda is more rigorous than Bryant but still discursive. Identify the **smallest** sub-formalism that survives translation into typed code — and the **largest** thing we'd lose in that translation.

## Operational handles

- `(territorialization, coding)` ∈ [0,1]² as state variables per machine or per assemblage
- Edit-language extensions: `territorialize(node, ∆)`, `code(node, ∆)`, `line_of_flight(node)` as proposable operations
- Three-flow decomposition as edge labels: `flow ∈ {material, biotic, linguistic}`

## Primary sources

- Manuel DeLanda, *A Thousand Years of Nonlinear History* (Zone Books, 1997). Read intro + 3 chapter openings to get the schema; sample the data rendering.
- Manuel DeLanda, *A New Philosophy of Society: Assemblage Theory and Social Complexity* (Continuum, 2006). Defines the assemblage formalism.
- Manuel DeLanda, *Assemblage Theory* (Edinburgh UP, 2016). Most operational text.
- DeLanda's "Markets and Antimarkets in the World Economy" — for the political-economy substrate.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/contingent-vs-self-maintaining-assemblage.md`, `machinic-assemblage.md`, `entropy-and-assemblage-maintenance.md`, `territorialization.md`, `renewal-of-materialism.md`.

## Output

```
findings.md
  ## Assemblage formalism — parameters as types
  ## Three-flows decomposition: yes / no / how
  ## Phase-transition examples (≥3 worked)
  ## Mapping onto MM/DM/LM optimization regimes
  ## Reconciliation with Pearl DAG
  ## Smallest-survivable sub-formalism + lost-in-translation
  ## Source index
```

Keep under ~3000 words. Bias toward operational density.
