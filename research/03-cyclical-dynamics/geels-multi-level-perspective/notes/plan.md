# Research Plan — Geels Multi-Level Perspective (Wave 4)

**Date**: 2026-05-23  
**Branch**: agent/geels-multi-level-perspective  
**Output location**: research/03-cyclical-dynamics/geels-multi-level-perspective/

---

## Deliverable targets (5 load-bearing outputs)

1. MLP 3-level formalism with schema fields (`level: enum {niche, regime, landscape}`)
2. Pathway typology with detection criteria (4 pathways × 3–5 criteria each)
3. US horse→car transition (1900–1950) worked example — decade-by-decade table
4. DM-niche-inside-MM case studies (≥3) + `landscape_pressure` typed schema
5. Perez × Geels coupling table + Gramsci Gap reconciliation + LM landscape sensor

---

## Source strategy

### Delegate to sub-subagents (long papers — >2000 words each)
- Geels (2002) "Technological transitions as evolutionary reconfiguration processes" — *Research Policy*
  → notes/geels-2002-paper.md
- Geels & Schot (2007) "Typology of sociotechnical transition pathways" — *Research Policy*
  → notes/geels-schot-2007-paper.md
- Geels (2019) "Socio-technical transitions to sustainability: A review of criticisms and elaborations" — *Current Opinion in Environmental Sustainability*
  → notes/geels-2019-review.md

### Fetch myself (short web content)
- Smith, Voss & Grin (2010) abstract + key claims — web
  → notes/smith-voss-grin-2010.md
- STRN (Sustainability Transitions Research Network) summary
  → notes/strn-summary.md
- US horse→car 1900–1950 statistics (horse population, car registrations, gasoline tonnage)
  → notes/horse-car-data.md

---

## Dependency on prior waves

- **Wave 0** (`research/00-world-machines-eras/findings.md`): state-variable canonical names; LM speculation; MM/DM/LM timelines; Gramsci Gap definition
- **Wave 1 Bryant** (`research/01-ontology/bryant-onto-cartography/findings.md`): Machine schema; `geels_level: str` stub on Machine (row 52); `tep_phase`/`secular_cycle_phase` stub pattern to follow
- **Wave 2 Meadows** (`research/02-causal-substrate/meadows-system-dynamics/findings.md`): Gramsci Gap (1970–2025) dual-paradigm overlay; leverage-points typology
- **Wave 3 Perez** (`research/03-cyclical-dynamics/perez-techno-economic/findings.md`): TEP phases; turning_point as candidate Geels pathway trigger
- **Wave 2 Turchin**: PSI as regime-stress detector; secular_cycle_phase variable

---

## Execution order

1. [DONE] Write this plan
2. Spawn 3 sub-subagents (parallel) for long papers
3. Fetch short web content myself (parallel with sub-subagents)
4. Write notes for all sources
5. Read all notes, compose findings.md
6. Write STATUS.md
7. Commit

---

## Key synthesis targets (findings.md sections)

### Section 1: MLP 3-level formalism
- Niche: protected high-variation space; low selection pressure; radical innovation incubated
- Regime: dominant sociotechnical configuration; locked-in; rules/routines/regulations
- Landscape: slow exogenous context; demography, climate, culture, geopolitics
- Add `geels_level: enum {niche, regime, landscape}` on Bryant Machine (fills `geels_level: str` stub)
- 6 present-day machine examples mapped to levels

### Section 2: Pathway typology (LOAD-BEARING)
| Pathway | Definition | Detection criteria (Wave 0/1/2/3 vars) |
- transformation, reconfiguration, technological substitution, de-alignment/re-alignment
- Add `transition_pathway: enum` on transition events

### Section 3: Horse→car worked example (1900–1950)
- Smil throughputs: horse population, gasoline tonnage, car registrations per decade
- Pathway verdict per decade; overall classification

### Section 4: DM-niches-inside-MM + landscape_pressure schema
- 3 case studies: Lunar Society, vernacular print culture, Spinoza/Bayle/Hume circles
- `landscape_pressure` typed sub-class: 5 fields
- 5–10 present-day landscape pressures inventoried

### Section 5: Perez × Geels coupling + Gramsci Gap
- Table: Perez phase → Geels pathway (with conditions)
- Gramsci Gap = de-alignment/re-alignment; Meadows wave 2 findings confirm

### Section 6: LM landscape sensor
- Wave 0 LM variables: capture_resistance_index, liveness_temporal_coupling, self_organized_criticality_proximity
- Threshold pattern for LM landscape lock-in
- [CANON]/[EXTRAP] flags

---

## [CANON]/[EXTRAP] discipline

- MM/DM content = [CANON] where sourced from Rao/matiswiki
- LM content = [EXTRAP] throughout (per Wave 0 mandate)
- Geels typology itself = external academic framework; treat as research scaffold, not canon
- Horse→car case study facts = citable empirical data
