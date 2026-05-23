# Plan — massey-for-space Wave 2 research agent

**Date**: 2026-05-23  
**Agent**: massey-for-space (Wave 2, branch agent/massey-for-space)

---

## Objective

Produce `findings.md` grounded in Massey's *For Space* that refines the Bryant Place schema with flows-first ontology, proposes `local_time_rate`, specifies the per-step stories-so-far output format, and adds `power_geometry_position` as a state variable.

---

## Sources inventory

### Long texts — delegate to sub-subagents

| Source | Path | Sub-subagent target | Notes |
|--------|------|---------------------|-------|
| Massey, *For Space* (2005) | `/Users/aneeshsathe/Code/matiswiki/essays/raw_sources/massey-for-space.pdf` | `notes/massey-for-space-book.md` | **Primary**. Focus Ch.1 (three propositions), Ch.6 (power-geometry from SPG), Ch.8 (aspatial globalisation), Part Four Ch.11-12 (throwntogetherness, global sense of place), Part Two (multiplicity). Word budget 1200 |
| Massey, *Space, Place, and Gender* (1994) | Check `/Users/aneeshsathe/Code/matiswiki/essays/raw_sources/` | `notes/massey-spg-notes.md` | For power-geometry origin. May not exist on disk; sub-subagent checks and falls back to web. Word budget 600 |

### Short texts — read directly (DONE above)

| Source | Notes file | Status |
|--------|-----------|--------|
| matiswiki/doreen-massey.md | notes/matiswiki-doreen-massey.md | To write |
| matiswiki/the-three-propositions.md | notes/matiswiki-concepts.md (combined) | To write |
| matiswiki/simultaneity-of-stories-so-far.md | — combined | To write |
| matiswiki/power-geometry.md | — combined | To write |
| matiswiki/throwntogetherness.md | — combined | To write |
| matiswiki/global-sense-of-place.md | — combined | To write |
| matiswiki/coexisting-heterogeneity.md | — combined | To write |
| matiswiki/space-as-always-under-construction.md | — combined | To write |
| matiswiki/aspatial-globalisation.md | — combined | To write |
| matiswiki/space-as-relational-product.md | — combined | To write |
| matiswiki/synthesis/massey-bryant-multiplicity.md | notes/matiswiki-synthesis.md | To write |
| matiswiki/synthesis/massey-bryant-relational-space.md | — combined | To write |
| Wave 0 findings.md | Already read | — |
| Bryant findings.md | Already read | — |

---

## Execution steps

1. **[DONE]** Read `Prime Radiant.md`, `research/README.md`, `brief.md`, Wave 0 findings, Bryant findings.
2. **[DONE]** Read all matiswiki short concept and synthesis files directly.
3. **Write `notes/plan.md`** (this file).
4. **Write `notes/matiswiki-concepts.md`** — consolidated notes from all matiswiki concept pages read above.
5. **Write `notes/matiswiki-synthesis.md`** — consolidated notes from synthesis pages.
6. **Spawn sub-subagent A**: Extract key material from *For Space* PDF → `notes/massey-for-space-book.md`.
7. **Spawn sub-subagent B**: Extract power-geometry material from *Space, Place, and Gender* → `notes/massey-spg-notes.md`.
8. **Read back all notes files**.
9. **Write `findings.md`** composing from notes only.
10. **Write `STATUS.md`**.
11. **Commit** with message `Wave 2 findings (v2): massey-for-space (concepts only, no code)`.

---

## Key schema questions to answer in findings.md

1. **Place schema**: `flows_in: list[Flow]` and `flows_out: list[Flow]` as primary attributes. How do these interact with Bryant's `contained_machine_ids`? What new fields does Massey require? Specifically: `trajectory_count`, `throwntogetherness_index`, `power_geometry_position`.
2. **`local_time_rate`**: How to reconcile with Bryant's `temporal_rate` (per-Machine). Massey's "multiple coexisting times" → each Place has its own temporal thickness. Venice 1500 vs. Tikal 1500 worked example required.
3. **`power_geometry_position`**: Tuple of (mobility_score, connectivity_score, agency_over_flows) per actor/place. Concrete values for 3-5 actor types at 2026.
4. **Stories-so-far output format**: Verbatim JSON/text spec. List of coexisting narrative blobs, one per active Place/trajectory at the tick. Venice 1500 + Tikal 1500 + Beijing 1500 example.
5. **Bryant supersession**: ≥2 things Massey adds that Bryant misses. Likely: (a) power asymmetry within flows (Bryant's `relation_type` captures symbiotic/parasitic but not *who controls* the flow); (b) temporal multiplicity at the Place level (Bryant's `temporal_rate` is per-Machine, not per-Place; Massey says each Place has its own coexisting times).

---

## Word budget allocation (findings.md)

Total: ≤2600 words

| Section | Target words |
|---------|-------------|
| Place schema table + discussion | 400 |
| local_time_rate proposal + worked example | 350 |
| power_geometry_position table | 250 |
| stories-so-far spec + worked example | 500 |
| Where Massey supersedes Bryant | 200 |
| Reconciliation table | 300 |
| Source index | 150 |
| **Total** | **2150** |

---

## Cost discipline

- 2 sub-subagents (primary text + SPG for power-geometry origin)
- All matiswiki files read directly (short)
- No web-search unless SPG PDF not found on disk
