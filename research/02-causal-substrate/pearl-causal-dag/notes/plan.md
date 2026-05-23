# Research Plan — pearl-causal-dag v2

Date: 2026-05-22
Agent: pearl-causal-dag-v2 (redispatch)

## Goal
Refine pilot findings.md to v2 standard: fix variable-name slippage, add [CANON]/[EXTRAP] flags,
ground Bryant node types, convert dag.py content to pseudocode prose, delete dag.py.

## Prior pilot artifacts to read myself (short, in worktree)
- research/02-causal-substrate/pearl-causal-dag/findings.md — prior pilot draft (3649 words)
- research/02-causal-substrate/pearl-causal-dag/STATUS.md — pilot status
- research/02-causal-substrate/pearl-causal-dag/dag.py — pilot code violation to extract + delete

## Required reading (reading myself, short)
- /Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md — Asimov-frame essay
- /Users/aneeshsathe/Code/prime-radiant/2026-04-27.md — PRD Gap Analysis section
- /Users/aneeshsathe/Code/prime-radiant/research/README.md — orientation
- /Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md — Bryant schema
- /Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/pearl-causal-dag/brief.md — my brief

## Wave 0 variables — borderline length, dispatching sub-subagent
- /Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md (~4300 words)
  → delegate to sub-subagent to extract variable inventory to notes/wave0-state-vars.md

## Matiswiki concept pages (reading myself, short)
- /Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/causal-inference.md
- /Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/dag-directed-acyclic-graph.md
- /Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/data-generating-process.md
- /Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/confounding-variables.md

## Sources to delegate via sub-subagents (long content)

### Sub-subagent 1: Pearl SCM formalism
- Pearl *Causality* 2009 chapters (SCM, do-operator, d-separation)
- Pearl 2009 "Causal Inference in Statistics: An Overview" (Statistics Surveys, open-access)
- Deliverable: notes/pearl-scm-formalism.md (1200-1500 words)

### Sub-subagent 2: Pearl interviews + DoWhy/PyWhy
- CausalLens podcast, Aleksander Molak / Causal Bandits Ep 21 transcripts (web fetch)
- DoWhy README + tutorial pages (web fetch)
- Deliverable: notes/pearl-interviews-dowhy.md (800-1000 words)

### Sub-subagent 3: Gkountouras + Causal Parrots papers
- /Users/aneeshsathe/Code/prime-radiant/research/papers/gkountouras_2024_language-agents-meet-causality.pdf
- Zecevic et al. "Causal Parrots" (web fetch)
- Deliverable: notes/llm-causality-papers.md (900-1200 words)

## Composition sequence
1. Write plan.md ← THIS FILE
2. Read pilot findings.md, STATUS.md, dag.py
3. Read required short docs (Prime Radiant.md, 2026-04-27.md, README.md, brief.md, Bryant findings)
4. Launch 3 sub-subagents in parallel for long content + Wave 0 extraction
5. Read matiswiki concept pages
6. Await sub-subagent notes files
7. ls notes/, read all notes files
8. Synthesize findings.md from notes (NOT from memory)
9. Write STATUS.md
10. Delete dag.py
11. Commit

## Budget allocation
- Sub-subagents: 3 (Wave0 extractor + Pearl formalism + interviews/DoWhy + papers grouped into 2)
- Total spawned: 3-4 max
