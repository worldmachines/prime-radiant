# Research Plan — chase-dunn-wallerstein-arrighi (Wave 4)

Date: 2026-05-23

## Goal

Produce `findings.md` with 5 load-bearing sections:
1. World-systems formalism + schema fields (`wallerstein_position`, Kondratiev)
2. Hegemonic cycle phase data (Venice → US, named years)
3. MM adoption-ordering test (≥5 legibility moves × 3 rings)
4. American subsystem trace 1776→2026 + forward sketch to 2276 (HIGHEST VALUE)
5. Multi-polar DM transition: framework strain (2 scenarios)

Plus hookup paragraphs to Braudel / Sassen / Perez.

## Context already loaded

From prior readings:
- Wave 0: MM/DM/LM state variables; `wallerstein_position` confirmed canonical (used in Braudel findings hub table)
- Braudel findings: 8-hub anti-market succession (Champagne→Venice→Genoese→Antwerp→Amsterdam→London→Wall St→Digital); `gravitational_type`, `wallerstein_position` fields confirmed
- Sassen findings: decentralization thesis result = multipolar expansion NOT decentralization; GlobalCity schema; expulsion_index; Braudel DM hub → multiple Alpha+ peers verdict
- Perez findings: TEP 1–5 table with turning points; Turchin×Perez interlock; 2001–2025 = maximum constructive alignment = WM transition trigger
- matiswiki: Landes (design-climbs-stack; timepiece manufacture = legibility move); globalisation-as-inevitability = Massey's name for rhetorical naturalization

## Source strategy

### Delegate to sub-subagents (long content)
1. Arrighi, *The Long Twentieth Century* (1994/2010) — hegemonic cycle phases + signal/terminal crisis markers + page refs; also Venice→Genoa→Netherlands→Britain→US succession
2. Wallerstein, *World-Systems Analysis: An Introduction* (Duke 2004) — compact intro; core/SP/periphery criteria; Kondratiev; decolonization mechanics
3. Arrighi, *Adam Smith in Beijing* (2007) — China-as-next-hegemon thesis; multi-polar scenario

### Fetch directly (web)
4. Wikipedia "Hegemonic stability theory" + "World-systems theory" — orientation + quick Wallerstein/Chase-Dunn summary
5. irows.ucr.edu — Chase-Dunn quantitative datasets and classification criteria
6. Babones world-systems classifications — semi-periphery criteria
7. Sabetti / Eric Nelson on Venice → American founders
8. Hume-Franklin relationship summary

## Five deliverables I need from sources

From Arrighi LTC:
- Material expansion start/end + financial expansion start/end + signal crisis year + terminal crisis year for each hegemon (Genoa, Venice, Netherlands, Britain, US)
- Page refs

From Wallerstein intro:
- Core/SP/periphery operational criteria
- Kondratiev A/B phase dates

From Arrighi Beijing:
- China-as-hegemon thesis; timeline and conditions

From web:
- Chase-Dunn quantitative test methodology
- Babones classification criteria and data points 1500–2026
- Venice→founders transmission pathway
- Hume↔Franklin specific instances

## Execution order

1. Write plan.md (this file) ✓
2. Spawn 3 sub-subagents (Arrighi LTC, Wallerstein intro, Arrighi Beijing) simultaneously
3. While waiting: fetch Wikipedia pages + IROWS + Babones + Sabetti/Nelson directly
4. Write notes from web fetches
5. Read sub-subagent outputs (they write notes/)
6. Compose findings.md from notes/
7. Write STATUS.md
8. Git commit

## Schema pre-decisions (from context already loaded)

- `wallerstein_position: enum {core | semi_periphery | periphery}` — canonical spelling confirmed from Braudel findings hub table
- Kondratiev A/B schema: A-phase = expansion (~25 yr), B-phase = contraction (~25 yr), ~50 yr total
- Hegemonic cycle schema: `hegemonic_cycle_phase: enum {pre_hegemony | material_expansion | financial_expansion | signal_crisis | terminal_crisis | post_hegemony}`
- American subsystem overlay: trace Venice republicanism → founders → US hegemony → signal crisis → terminal crisis → ?
- Forward sketch: [CANON] for confirmed Arrighi positions; [EXTRAP] for 2026→2276 projections
