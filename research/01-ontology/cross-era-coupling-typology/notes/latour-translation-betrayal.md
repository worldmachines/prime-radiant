# Notes: Latour ANT — Source for parasitic_extraction via betrayal

Source: `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md`
Word budget: 400 words

## Translation event: the mechanism for cross-era coupling formation

Translation has 4 moments: Problematization → Interessement → Enrolment → Mobilization → {Stabilized | Betrayed}

**Betrayal** = when an enrolled actor defects from the OPP's program to serve a different master. This is the Latour source for `parasitic_extraction`.

### Betrayal pattern for parasitic_extraction
1. MM machine establishes an OPP (e.g., broadcast media controls information distribution)
2. DM machine enrolls in the MM OPP's translation chain (appears to extend it)
3. DM machine betrays: uses the enrolled position to route flows AWAY from the MM machine's OPP
4. The DM machine now receives the value that previously went to the MM machine — without sustaining the infrastructure that enabled it

Example: Facebook (DM machine) enrolls in the advertising-revenue OPP that newspapers (MM machines) built. Over time, Facebook's translation of the advertising relationship betrays the newspaper's OPP: advertisers route their budgets through Facebook instead. Facebook extracts the advertising value; newspapers lose it. Newspapers' print infrastructure continues (zombie) without the revenue that justified it.

## OPP + purification_index for cross-era discrimination

Key field for detecting coupling type:
- `opp_strength: float [0,1]` on Machine — measures how indispensable an OPP is
- When an MM machine's `opp_strength` is declining while its infrastructure persists → it is transitioning from `bright` to `satellite` in Bryant's terms → potential zombie state
- When a DM machine routes around an MM OPP without betraying it first → `substrate_provision` (the MM machine provides infrastructure the DM takes for granted but doesn't actively use the MM's OPP)

## Purification index as cross-era coupling sensor

`purification_index` (Latour) = the strength of a polity's enforcement of nature/culture separation.

**Cross-era implication**: MM machines with HIGH purification_index actively RESIST hybrid acknowledgment, which makes them:
- HOSTILE to LM machines (which thrive on hybrid entanglement of nature/technology/culture)
- Generators of `hostile_inheritance` coupling toward LM machines
- HIGH `purification_index` = MM machine in active opposition to LM logic → `hostile_inheritance`

## Cross-era translation betrayal sequence

```
MM machine (OPP source)
  → builds translation chain (stabilized coupling)
  → DM/LM machine enrolls
  → DM/LM machine BETRAYS (reroutes value flow)
  → MM machine: OPP collapses but infrastructure persists (zombie)
  → DM/LM machine: extracts without sustaining = parasitic_extraction
```

## Coupling_kind on Path (load-bearing for cross-era)

Latour's mediator/intermediary distinction:
- `coupling_kind: transport` = pass-through; value unchanged
- `coupling_kind: transform` = mediator; value transformed in transmission

Cross-era couplings are ALWAYS `coupling_kind: transform` — because era-boundary crossings change what flows through the coupling by definition.
