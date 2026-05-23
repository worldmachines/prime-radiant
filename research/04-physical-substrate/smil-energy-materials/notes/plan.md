# Research Plan — smil-energy-materials

**Date**: 2026-05-22  
**Agent**: Wave 1 / 04-physical-substrate / smil-energy-materials

---

## Sources I will read myself (short / on-disk)

Already read in session startup:
- [x] `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — Asimov frame
- [x] `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` (Gap Analysis portion) — PRD
- [x] `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation
- [x] `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 anchor
- [x] `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` — Bryant schema
- [x] `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/brief.md` — MY brief
- [x] `matiswiki/Essays/entities/vaclav-smil.md`
- [x] `matiswiki/Essays/entities/eric-chaisson.md`
- [x] `matiswiki/Essays/concepts/energy-rate-density.md`
- [x] `matiswiki/Essays/concepts/eroi-thresholds.md`
- [x] `matiswiki/Essays/concepts/solar-as-flow-vs-fossil-as-stock.md`
- [x] `matiswiki/Essays/synthesis/machines-as-energy-regimes.md`

Web searches I will do myself (short content):
- [ ] IEA historical energy stats / WEO 2023 summary: per-capita energy figures by era
- [ ] BP Statistical Review 2023-2024: fossil EROI trajectory data
- [ ] Hall/Lambert/Murphy EROI paper (2014 or 2020+) — Net Energy Cliff
- [ ] Northern Italy 1500 throughput: Venice population + energy, Arsenale output, Florentine textile
- [ ] Solar PV LCOE/EROI updates 2020+

Notes files produced from self-reads:
- `notes/matiswiki-synthesis.md` — summary of all 6 matiswiki files (already read; write immediately)
- `notes/web-iea-eroi.md` — IEA + BP data + EROI papers
- `notes/northern-italy-1500.md` — Venice / Florence / Arsenale throughputs

---

## Sources I will delegate to sub-subagents (long books)

**Sub-subagent 1** (highest priority): Smil *Energy and Civilization* (2017) + *How the World Really Works* (2022)
- Focus: historical per-capita energy mix per era, EROI for key fuels, four pillars, Northern Italy 1500 estimates
- Output: `notes/smil-energy-civilization.md` (~1200-1400 words)
- Also covers: EROI trajectory 1900–2026; four pillars (steel, cement, ammonia, plastics) production/intensity

**Sub-subagent 2**: Chaisson *Cosmic Evolution* (2001) — ERD formalism
- Focus: empirical ERD values per system type; modern-society ~500k erg/s/g figure; Life Era thesis
- Output: `notes/chaisson-cosmic-evolution.md` (~800-1000 words)

Total sub-subagents: 2

---

## Synthesis plan (after notes are written)

1. `ls notes/` — confirm all files present
2. Read each notes file in order: plan.md → matiswiki-synthesis.md → smil-energy-civilization.md → chaisson-cosmic-evolution.md → web-iea-eroi.md → northern-italy-1500.md
3. Write `findings.md` (target: 2800-3200 words, hard ceiling 3800)
4. Write `STATUS.md`
5. `git add` and `git commit`

---

## Deliverable structure (7 required headings)

1. Throughput formalism (typed fields, Bryant plug-in, commodity enum, units)
2. Northern Italy 1500 throughput table (≥5 machines, numeric, with sources)
3. MM Dusk EROI trajectory + Tainter mapping (1900/1950/2000/2026 + 3×2100 scenarios)
4. DM energy regime characterization (fossil-with-renewable vs. different logic)
5. LM energy-shift hypothesis ([CANON]/[EXTRAP] flagged)
6. Conservation-check predicate (pseudocode: signature + body + worked example)
7. Source index (self-read vs. delegated)
