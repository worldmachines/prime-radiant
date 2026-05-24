# Research Plan — framework-native-generators (Wave 6)

Date: 2026-05-23

## Objective

Produce three generator predicates for the cross-era machine prediction simulator:
1. Heretic-finder
2. Bug→feature inverter
3. Machine-space adjacency (Hidalgo lift)

Plus composite policy (mapped to §6.4 task taxonomy) and falsifiability sketch.

---

## Sources I will read directly (short, on-disk or fetchable)

| Source | Format | Rationale |
|--------|---------|-----------|
| `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` | Short MD | Structural prediction framing |
| `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` | Medium MD | §6.4 task taxonomy; critical |
| `/Users/aneeshsathe/Code/prime-radiant/research/README.md` | Short MD | World-machines lens |
| `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` | Medium MD | heretic_density, MM byproducts, transitions |
| `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/framework-native-generators/research/02-causal-substrate/framework-native-generators/brief.md` | Short MD | MY brief |
| `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/hidalgo-economic-complexity/findings.md` | Medium MD | can_produce_next template |
| `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` | Medium MD | niche emergence |
| `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` | Medium MD | TEP phase-substitution |
| `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` | Medium MD | RVSI, DM Day trigger |
| `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md` | Medium MD | translation_event |
| `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` | Medium MD | territorialization-decoding |
| `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/brander-deep-future/findings.md` | Medium MD | Stage 5 LLM edit agent destination |
| Matiswiki: modernity-machine.md | Short MD | MM concept definition |
| Matiswiki: divergence-machine.md | Short MD | DM concept definition |
| Matiswiki: liveness-machine.md | Short MD | LM concept definition |

---

## Sources I will delegate via Agent sub-subagent

| Source | Sub-subagent task | Output file | Word budget |
|--------|------------------|-------------|-------------|
| Rao Contraptions essays (Substack): *The Modernity Machine I/II/III*, *The Divergence Machine I/II*, *Engineering Liveness* | Web-fetch each; extract heretic-mechanism, byproduct-mechanism, cross-era succession logic | `notes/rao-essays.md` | 1500 |
| Hume/Smith as DM-heretics-inside-MM (Israel, Pocock, Skinner) | Structural fingerprint of heretic-inside-Day-Machine from canonical intellectual historians | `notes/enlightenment-heretics.md` | 1200 |
| Hidalgo `can_produce_next` mathematical detail (PNAS 2009 + *Why Information Grows*) | φ-matrix, density-ω formula, what generalizes to non-product domains | `notes/hidalgo-math.md` | 1000 |
| Pearl on counterfactual generation (interviews + *Causality* Ch 7-9) | LLM-as-generator permissions/limits per Pearl's three rungs | `notes/pearl-counterfactual.md` | 800 |

---

## Web searches I will do myself

- Boyd & Richerson cultural evolution as generator (short summary)
- Hodgson/Beinhocker on institutional emergence
- Novel institutions prediction literature
- Stratechery + contemporary LM candidate machines
- Generative AI as cross-domain generator (hallucination literature)

---

## Execution order

1. Write this plan [DONE]
2. Read all on-disk sources (parallel where possible)
3. Launch 4 sub-subagents for delegated sources
4. Run direct web searches
5. Write per-source notes files
6. Compose findings.md from notes
7. Write STATUS.md
8. Commit
