# Research Plan — sassen-global-cities

**Agent**: Wave 3 / 05-world-systems / sassen-global-cities  
**Date**: 2026-05-23  
**Branch**: agent/sassen-global-cities

---

## Goal

Produce `findings.md` with five load-bearing outputs:
1. `GlobalCity` sub-type schema (Bryant Place sub-type, 6+ fields with type/range/unit/source)
2. `expulsion_index` composition formula + ≥10-polity × 4-timepoint table (2000/2010/2020/2026)
3. City-vs-state precedence reconciliation (`flow_aggregation_level` enum + dominance-shift rule)
4. DM-era global-city decentralization thesis test (GaWC 2010 vs 2024 top-20 + verdict)
5. LM-city candidates ≥3 with Wave 0 LM-variable manifestations [EXTRAP]

---

## Source Strategy

### Delegate to sub-subagents (long reads — books)

| Sub-subagent | Target | Deliverable |
|---|---|---|
| A | Sassen, *The Global City* (1991/2001) — web synthesis | `notes/sassen-global-city-book.md` |
| B | Sassen, *Expulsions* (2014) — web synthesis | `notes/sassen-expulsions-book.md` |
| C | GaWC rankings (2010, 2024) + AT Kearney + recent interview | `notes/gawc-rankings.md` |

### Fetch myself (short web content)

- Sassen, "The Global City: Introducing a Concept" (*Brown Journal of World Affairs*, 2005) — ~3000 words, accessible
- One post-2014 Sassen interview on Expulsions (YouTube/transcript)

### Read myself (on-disk, short)

- `matiswiki/essays/Essays/concepts/aspatial-globalisation.md` ✓ (done)
- `matiswiki/essays/Essays/concepts/power-geometry.md` ✓ (done)

### Context already read

- Wave 0 findings.md ✓
- Bryant onto-cartography findings.md ✓
- Massey for-space findings.md ✓
- Castells network-society findings.md ✓
- West scaling-laws findings.md ✓
- Braudel longue-duree findings.md ✓
- brief.md ✓

---

## Notes files to produce (one per source)

- `notes/plan.md` ← this file ✓
- `notes/sassen-global-city-book.md` ← sub-subagent A
- `notes/sassen-expulsions-book.md` ← sub-subagent B
- `notes/gawc-rankings.md` ← sub-subagent C
- `notes/sassen-2005-concept.md` ← self-fetch
- `notes/matiswiki-concepts.md` ← on-disk reads (already done; integrate inline)

---

## Composition sequence

1. Write plan.md ← NOW
2. Spawn sub-subagents A, B, C in parallel
3. Fetch Sassen 2005 article + write notes/sassen-2005-concept.md
4. Wait for sub-subagents to write their notes files
5. `ls notes/`, read each notes file
6. Compose findings.md from notes (never from memory)
7. Write STATUS.md
8. Stage and commit

---

## Key schema hookups to preserve

- `GlobalCity` extends Bryant `Place` via Massey `flows_in/out: list[Flow]` + Castells Layer-3 programmer-elite Machine
- `expulsion_index` maps to DM state variables: `zombie_persistence_index`, `mm_byproduct_load = critical`
- `flow_aggregation_level` reconciles Sassen city-primacy vs. Turchin state-primacy using Wave 0 `wallerstein_position`, `pluralism_index`, `mm_byproduct_load`
- GaWC decentralization thesis maps to Braudel anti-market hub succession + DM `push_fragmentation_count`
- LM-city candidates: check `capture_resistance_index`, `liveness_temporal_coupling`, `self_organized_criticality_proximity` [EXTRAP throughout]

---

## Cost discipline

Target 5 highest-leverage sources: Global City book, Expulsions book, GaWC rankings, Sassen 2005 concept piece, matiswiki Massey concepts. Remaining context from Wave dependencies already in hand.
