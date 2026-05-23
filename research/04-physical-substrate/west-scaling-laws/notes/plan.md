# Research Plan — west-scaling-laws

**Date**: 2026-05-23  
**Agent**: Wave 2 / 04-physical-substrate / west-scaling-laws  
**Branch**: agent/west-scaling-laws

---

## Goal

Produce `findings.md` with three load-bearing outputs:
1. Scaling-law formalism with canonical exponents + `scaling_exponents` schema fragment (plugs into Bryant Place)
2. `is_scaling_plausible(city, year) → bool` predicate (pseudocode) with Venice 1500 worked example using Smil throughputs
3. City schema decision (aggregation vs. separate node) in markdown table

Plus: temporal stability, pre-modern applicability, DM/LM signatures.

---

## Context already loaded

- **Wave 0 findings**: WM eras, MM/DM/LM state variables, transition mechanisms, [CANON]/[EXTRAP] discipline
- **Bryant findings**: Place IS Machine; Place schema with `is_place`, `contained_machine_ids`, `lat/lon`, `spatial_extent`; Throughput schema; StateVariable with `wave_source` and `canon_flag`
- **Smil findings**: Throughput formalism; Venice 1500 throughput table (Venice ~3 PJ/yr biomass, ~100k pop); `is_energy_balanced` predicate pattern to follow
- **Brief**: Canonical exponents already stated (β≈0.85 infra, β≈1.15 socioeconomic, β≈1.0 individual); need to verify, expand, and source-check
- **Matiswiki superlinear-scaling.md**: β=0.85 (infra), β=1.15 (social), finite-time singularity dynamic
- **Matiswiki geoffrey-west.md**: Bettencourt et al. 2007 PNAS confirmed as foundational; West *Scale* 2017

---

## Sources to investigate (priority order)

### Tier 1 — Delegate to sub-subagent (long reads)
1. **Bettencourt et al., PNAS 2007** — foundational; need exact exponent values per indicator with CIs, dataset scope, analytical method → delegate
2. **Bettencourt & Lobo, JRSI 2016** — temporal stability across European cities → delegate  
3. **Ortman et al., Science Advances 2014** — pre-modern Mesoamerica → delegate

### Tier 2 — Fetch directly (shorter, web)
4. **Bettencourt 2013 Science** — "Origins of scaling in cities" — 1–3 page web fetch; need the social-interaction rate model
5. **SFI summary / West Scale Ch summaries** — a few short web fetches for supplemental numbers

### Tier 3 — Already loaded (on-disk matiswiki)
- superlinear-scaling.md ✓ (read)
- geoffrey-west.md ✓ (read)

---

## Execution steps

1. **Write plan.md** (this file) ← current step
2. **Spawn sub-subagent A**: Bettencourt et al. PNAS 2007 → `notes/bettencourt-pnas-2007.md`
3. **Spawn sub-subagent B**: Bettencourt & Lobo JRSI 2016 + Ortman et al. 2014 (bundled — both shorter papers) → `notes/temporal-stability-premod.md`
4. **Fetch directly**: Bettencourt 2013 Science → `notes/bettencourt-science-2013.md`
5. **Write matiswiki synthesis notes** → `notes/matiswiki-west-notes.md`
6. **ls notes/**, read all notes files, compose `findings.md`
7. **Write `STATUS.md`**
8. **Commit**

---

## Key questions to answer

- What are the exact per-indicator β values with source citations? (not just the three canonical clusters)
- Are β values stable across: (a) different countries/cultures? (b) different time periods 1600–2000? (c) pre-modern cities?
- What is West's theoretical derivation mechanism? (social interaction rate density)
- Ortman et al. 2014: which Mesoamerican dataset, what exponent values, what confidence?
- How does `Y = Y₀·N^β` compose with Smil's per-machine throughputs?
- Venice 1500: population ~100k (Smil note), claimed throughput ~3 PJ/yr biomass. Can we run the scaling predicate?

---

## Deliverables

- `notes/plan.md` ← this file
- `notes/bettencourt-pnas-2007.md` ← sub-subagent A
- `notes/temporal-stability-premod.md` ← sub-subagent B  
- `notes/bettencourt-science-2013.md` ← direct fetch
- `notes/matiswiki-west-notes.md` ← direct synthesis
- `research/04-physical-substrate/west-scaling-laws/findings.md`
- `research/04-physical-substrate/west-scaling-laws/STATUS.md`

---

## Venice 1500 worked example data (from Smil findings)

- Population: ~100,000 (city proper)
- Biomass throughput: ~3,000,000 GJ/yr = ~3 PJ/yr
- Per-capita energy: ~3 PJ / 100k = **30 GJ/capita/yr** ✓ (matches Smil's 25–35 GJ/yr range for wealthy medieval city)
- Infrastructure proxies: Arsenale (timber 2–5k t/yr, 3k workers); galley fleet 20–30 ships/yr
- Socioeconomic proxies: spice trade revenue, silver flows ~50–150 t/yr east

Scaling check target: use β=0.85 (infra) and β=1.15 (socioeconomic) with Venice population to derive expected magnitudes, compare to Smil actuals.
