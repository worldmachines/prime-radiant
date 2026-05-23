# Research brief — Bruno Latour, Actor-Network Theory (ANT)

**Read first**: `../../00-world-machines-eras/brief.md` and `../bryant-onto-cartography/brief.md` (Bryant draws on Latour directly).

## Why this matters for the Prime Radiant

Latour supplies the **symmetric treatment of human and non-human actors** that Bryant inherits, plus the language of *translation* — how forces are transmitted across heterogeneous chains. The PRD listed Latour as an honorable mention because most of what we want is already implicit in Bryant. Your job is to find what is *not* implicit — the residue that would meaningfully improve the simulator.

Also: Latour is one of Rao's named theoretical influences on the Modernity Machine (the pretense that science and politics don't mix enabled them to mix more effectively). This makes ANT directly relevant to modeling MM phenomenology.

## What to extract

### Core concepts

- **Actant**: anything (human or non-human) that modifies the state of affairs by making a difference. Replaces "actor" to dethrone the human/non-human asymmetry.
- **Translation**: the process by which an actant enrols others into its program. Four moments (Callon): problematization, interessement, enrolment, mobilization.
- **Black-boxing**: how a stable assemblage of actants comes to be treated as a single unit. The reverse — opening the black box — is what crisis does.
- **Modes of existence** (later Latour, AIME project): different ontological registers (reference, reproduction, religion, politics, law, technology, fiction, economics...) each with its own *truth condition*.
- **Hybrids** and the *modern constitution*: the MM enacts a pretended separation of nature and society while in practice multiplying hybrids. *We Have Never Been Modern* (1991).

### Latour ↔ World Machines

- **The MM is Latour's "modern constitution"**: a machine that produces hybrids while denying it does so. Modeling the MM well = modeling this performative purification.
- **The DM is the period when the constitution stops holding**: hybrids become visible, the nature/society split collapses, the parliament of things becomes thinkable. Latour's late work (Down to Earth, *Facing Gaia*) reads as DM diagnosis.
- **The LM is open territory**: Latour's modes of existence may supply a typology of *what a liveness machine respects* (the LM's signature could be: it treats all modes symmetrically).

## Questions for the research agent

1. **Translation chains** as a graph operation: ANT's *translation* is an edge-level operation between actants. How should the schema represent translation distinct from a generic edge? Propose `translation_event` as a typed sub-graph operation with required fields.
2. **The MM-as-modern-constitution**: identify three concrete MM mechanisms that are *purification* operations in Latour's sense (e.g., the fact/value distinction; the legal/political split; the science/society split). Propose how to model the *gap* between the constitution's claim and its practice as a measurable state variable.
3. **Hybrids as MM by-products**: Rao's "three hidden by-products" of the MM (excess agency, information, scale) map onto Latour's *proliferation of hybrids*. Test this mapping. If it holds, propose how the simulator's "hidden by-product accumulation" counter should be wired.
4. **Modes of existence**: which AIME modes are first-class actors in the simulator vs. which are emergent properties? (Politics, technology, economics are probably first-class; reference, fiction may be emergent.)
5. **Where Bryant gives Latour by free**: identify two things Latour offers that Bryant has *not* absorbed, and that the simulator should explicitly add.

## Operational handles

- `translation_event(source, target, program, mediator)` — typed edit in the LLM proposal language
- `actant_type` field on every machine: `{human, organization, artifact, infrastructure, document, place, ...}` with symmetric semantics
- `black_box_depth` integer per machine: how deeply nested its internals are hidden; opens during crises
- `purification_index` per polity: a measurable gap between modern constitution's claim and actual hybrid count

## Primary sources

- Bruno Latour, *We Have Never Been Modern* (Harvard UP, 1993). The MM thesis from Latour's side.
- Bruno Latour, *Reassembling the Social: An Introduction to Actor-Network Theory* (Oxford UP, 2005). The methodological canonical statement.
- Bruno Latour, *An Inquiry into Modes of Existence* (Harvard UP, 2013). AIME framework.
- Bruno Latour, *Facing Gaia* (Polity, 2017) and *Down to Earth* (Polity, 2018). DM-era diagnosis.
- John Law, "Notes on the Theory of the Actor-Network: Ordering, Strategy and Heterogeneity" (1992) — for the formal-network reading.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/bruno-latour.md`.

## Output

```
findings.md
  ## ANT primitives and their schema mappings
  ## Translation as a typed sub-graph operation
  ## MM-as-modern-constitution: purification as state variable
  ## Hybrids ↔ MM hidden by-products: testing the mapping
  ## Modes of existence first-class vs emergent
  ## What ANT gives that Bryant doesn't (additions to simulator)
  ## Source index
```

Keep under ~2500 words. Tighter than Bryant/DeLanda; Latour is additive, not foundational.
