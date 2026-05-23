# Research Plan — hidalgo-economic-complexity

**Date**: 2026-05-23  
**Agent**: Wave 3, 04-physical-substrate/hidalgo-economic-complexity

---

## Deliverable summary

Five load-bearing outputs for findings.md:
1. ECI / Product Space formalism + schema fragment (new StateVariables on Bryant Place)
2. Historical validation table ≥20 polities × 5 timepoints (1962/1980/2000/2020/2023)
3. `can_produce_next(polity, product, year)` predicate pseudocode + worked example
4. Pre-1962 ECI proxies (≥3, mapped to capability clusters)
5. Product Space evolution (MM Day → Dusk → DM) + LM product candidates ≥5
Plus: West × ECI composition rule, Bryant schema hookup, Smil throughput composition.

---

## Sources plan

### Long-read delegation (sub-subagents)
1. **Atlas of Economic Complexity** (Hidalgo & Hausmann, MIT Press 2014) — delegate; extract ECI formula, Product Space construction, proximity definition, path-dependency examples.
2. **"The product space conditions the development of nations"** (*Science* 2007) — delegate; get proximity formula, Product Space topology, empirical validation.
3. **Why Information Grows** (Hidalgo, Basic Books 2015) — delegate; extract personbyte concept, crystallized imagination, philosophical framing.

### Read myself (web)
4. **atlas.cid.harvard.edu** — Atlas summary, methodology summary, ECI ranking tables.
5. **oec.world** — OEC country dashboard data for the historical validation table (≥20 polities).
6. **Hidalgo, "Economic complexity: from useless to keystone"** (*Nature Physics* 2018) — short perspective, ~3-5 pages; fetch directly.
7. **Recent ECI update commentary** (2024–25) — search for updated rankings.

### Read directly (on-disk, already done)
8. **matiswiki/essays/Essays/entities/cesar-hidalgo.md** ✓ — personbyte, crystallized imagination, ECI.
9. **All five prior findings.md files** ✓ — Bryant schema, Smil throughput, West scaling, Wave 0 variables, Braudel anti-market hubs.

---

## Execution sequence

1. ✓ Read required context (brief.md, all prior findings, matiswiki Hidalgo)
2. ✓ Write plan.md (this file)
3. Fetch web sources (atlas.cid.harvard.edu, oec.world, Nature Physics 2018) — PARALLEL
4. Spawn sub-subagents for Atlas book, Science 2007 paper, Why Information Grows — PARALLEL
5. Write notes files per source
6. Compose findings.md from notes
7. Write STATUS.md
8. Git commit

---

## Key hookup decisions (pre-noted from context reading)

- Bryant Place schema already has `state_variables: list[StateVariable]` with `wave_source` field. ECI fields add as new StateVariables with `wave_source = "wave3_hidalgo"`.
- Three new StateVariables on Place: `eci` (float), `product_basket` (list[ProductCode]), `capability_bundle` (list[Capability]).
- West's `beta_socioeconomic ≈ 7/6` composes with ECI: high-ECI cities at large N should exhibit super-linear output per the West predicate — the composition rule captures this.
- Smil throughput: capability_bundle items map to specific throughput-commodity requirements (e.g., "semiconductor_fab" capability requires silicon + electricity + skilled_labor throughputs).
- Pre-1962 proxies: Maddison GDP, Braudel anti-market hub presence (already in braudel findings), Smil energy per capita proxy for capability density.
- Proximity threshold θ ≈ 0.20 (Hausmann/Hidalgo empirical working value from density analysis).

---

## Notes files to write

- `notes/plan.md` — this file ✓
- `notes/matiswiki-hidalgo.md` — from matiswiki reading (done above)
- `notes/web-atlas-oec.md` — from atlas.cid.harvard.edu and oec.world
- `notes/nature-physics-2018.md` — Hidalgo perspective piece
- `notes/atlas-book-subagent.md` — from sub-subagent delegation
- `notes/science-2007-subagent.md` — from sub-subagent delegation
- `notes/why-information-grows-subagent.md` — from sub-subagent delegation
