# Research Plan — delanda-assemblage (Wave 2)

## Objective

Extract DeLanda's assemblage formalism as typed operational handles for the Prime Radiant simulator. Two new state variables `(territorialization, coding)` ∈ [0,1]², three-flows decomposition decision, three worked phase-transitions.

## Sources: read myself (short)

| File | Reason |
|---|---|
| `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/contingent-vs-self-maintaining-assemblage.md` | Defines contingent vs self-maintaining — core to assemblage type taxonomy |
| `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/machinic-assemblage.md` | Core assemblage definition; components |
| `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/entropy-and-assemblage-maintenance.md` | Entropy gradient → self-maintenance mechanism |
| `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/territorialization.md` | Formal definition of the parameter axes |
| `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/renewal-of-materialism.md` | DeLanda's broader philosophical frame (short) |
| DeLanda "Markets and Antimarkets" essay — web fetch | Short essay; political-economy substrate |
| Recent secondary scholarship (WebSearch) | Any formalization of (territorialization, coding) as numeric parameters |

Already read (required background):
- `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` ✓
- `/Users/aneeshsathe/Code/prime-radiant/research/README.md` ✓
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` ✓
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` ✓
- `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/findings.md` ✓
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/brief.md` ✓

## Sources: delegate via Agent tool (long books)

| Source | Notes file output | Budget | Extraction targets |
|---|---|---|---|
| DeLanda, *A Thousand Years of Nonlinear History* (Zone Books, 1997) | `notes/thousand-years-book.md` | 1200 words | Intro + opening of each of 3 chapters (geological/biological/linguistic); identify: flow decomposition structure, explicit named transitions, any numeric/continuous variables, parameter axes, worked historical examples with before/after states |
| DeLanda, *Assemblage Theory* (Edinburgh UP, 2016) | `notes/assemblage-theory-book.md` | 1000 words | Chapters most operational on parameter space; exact definitions of territorialization, coding, line of flight; any formal mappings; secondary machine / primary assemblage distinction; page refs |
| DeLanda, *A New Philosophy of Society* (Continuum, 2006) | `notes/new-philosophy-society.md` | 800 words | Formal assemblage definition; role of components (material + expressive); parameters as axes; contingent vs self-maintaining distinction with page refs |

## Composition sequence

1. Write plan.md (this file) ✓
2. Read matiswiki files (5 short reads)
3. Delegate 3 book-reading sub-subagents in parallel
4. Web fetch DeLanda "Markets and Antimarkets" + run secondary WebSearch
5. Write notes for each self-read source and web results
6. Compose findings.md from notes files only (never from memory)
7. Write STATUS.md
8. Git commit

## Key open questions to answer

- Should `(territorialization, coding)` be separate StateVariable entries per machine, or a single tuple field?
- Are three flows separate sub-graphs, edge labels, or state-variable annotations?
- What exact edit operations do `territorialize(node, ∆)`, `code(node, ∆)`, `line_of_flight(node)` compose from Bryant's EditOp vocabulary?
- How does `line_of_flight` appear in a time-unrolled DAG?
- What is the LM's position on the (territorialization, coding) plane — and what [CANON]/[EXTRAP] applies?
