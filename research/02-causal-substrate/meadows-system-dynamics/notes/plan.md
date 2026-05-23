# Research Plan — meadows-system-dynamics

**Date**: 2026-05-23  
**Agent**: Wave 2 / meadows-system-dynamics  
**Branch**: agent/meadows-system-dynamics

---

## Context summary (from required reading)

**Gap being closed**: PRD top-5 gap #3 — Pearl-DAG vs Meadows-feedback contradiction.  
Pearl findings (already accepted) state: "Meadows describes the *functional form* inside Pearl's structural equations — the two frameworks compose, not contradict." My job is to demonstrate this with a worked example (World3 industrial capital reinforcing loop) and deliver all three load-bearing outputs.

**Key dependencies already available**:
- Wave 0 state variables (canonical names verified: `legibility_coverage`, `print_titles_per_capita`, `fiat_progress_credibility`, `class_agency_delta`, etc.)
- Bryant schema (Machine/Place/Path with full field list; Venice 1500 worked example)
- Pearl `time_unroll` formalism (Turchin worked example as template; reconciliation verdict already confirmed)

**Three load-bearing outputs**:
1. Pearl ↔ Meadows reconciliation (World3 industrial capital R-loop, 5 timesteps)
2. Leverage-point UI design notes (12 rungs → concrete interventions tied to Wave 0 vars)
3. World3-to-WM mapping proposal (5 sectors ↔ Bryant schema)

Plus: era ↔ paradigm test (find resisting phenomenon) + behavioral archetype assignments per machine.

---

## Source prioritization (cost discipline: 3–5 sources max)

### Delegate to sub-subagents (long reads)

1. **Meadows, *Thinking in Systems* (2008)** — core formalism (stocks/flows/loops/delays, leverage points, behavioral archetypes). Most important single source. Delegate.
2. **Meadows, "Leverage Points" (1999 essay)** — canonical 12-rung list with elaboration. Borderline ~4000 words; delegate for precise rung descriptions and worked examples.
3. **Meadows et al., *Limits to Growth* + *30-Year Update*** — World3 sectors, behavioral patterns, 200-year runs. Delegate; focus on sector structure and behavioral archetypes.

### Fetch myself (web, shorter)

4. **Turner 2008** — CSIRO "30 years of reality" comparison paper. Confirms standard run tracking; relevant for era ↔ paradigm framing.
5. **Herrington 2021** — Journal of Industrial Ecology update. More recent empirical comparison.

### Read myself (short, local)

- Pearl findings (already read — `time_unroll` formalism, Turchin worked example as template)
- Bryant findings (already read — Machine/Place/Path schema)
- Wave 0 findings (already read — canonical state variables)

---

## Sub-subagent assignments

### Sub-agent A: Thinking in Systems + Leverage Points

**Prompt summary**: Extract stocks/flows/feedback typology, leverage point descriptions (all 12 rungs), behavioral archetypes (S-curve, overshoot, oscillation, escalation, drift-to-low-performance, limits-to-growth). Focus: operational handles for Prime Radiant. Write to `notes/meadows-thinking-in-systems.md`. ~1200 word budget.

**Sources**: 
- Search web for Thinking in Systems content + leverage points essay
- Leverage points essay: search for "Leverage Points Places to Intervene in a System Meadows 1999"

### Sub-agent B: World3 sectors + LtG behavioral patterns

**Prompt summary**: Extract World3 five-sector structure (population, food, industrial capital, pollution, non-renewable resources), the reinforcing/balancing loop structure within/between sectors, behavioral patterns (overshoot-and-collapse, stabilization, technology scenarios). Write to `notes/world3-sectors-behavioral.md`. ~1000 word budget.

**Sources**: Web search for World3 model structure, LtG 1972 sector descriptions, Turner/Herrington validation papers.

---

## Execution sequence

1. [x] Write `notes/plan.md` (this file)
2. [ ] Spawn Sub-agent A (Thinking in Systems + Leverage Points) — background
3. [ ] Spawn Sub-agent B (World3 sectors + LtG patterns) — background
4. [ ] Fetch Turner 2008 directly (web)
5. [ ] Wait for sub-agent outputs
6. [ ] Read all notes files
7. [ ] Compose `findings.md` from notes
8. [ ] Write `STATUS.md`
9. [ ] Stage and commit

---

## Findings.md structure (preview)

1. Stocks/flows/feedback formalism (table: Stock/Flow as first-class nodes alongside Bryant types)
2. Time-unrolled DAG reconciliation — World3 industrial capital R-loop at t=0,25,50,75,100yr
3. World3-to-WM mapping proposal
4. Leverage-points UI design notes (12 rungs grouped → concrete Wave 0 interventions)
5. Era ↔ paradigm test (≥1 resisting phenomenon)
6. Behavioral archetype assignments per machine (markdown table)
7. Source index

**Word budget**: target ~2800, ceiling 3800.

---

## Key design decisions anticipated

- **Stock + Flow as sub-types of Bryant Machine**: a Stock IS a Machine (accumulation = interiority, monitors own state); a Flow IS a Path (rate coupling two Stocks). This preserves Bryant's flat ontology while adding SD semantics.
- **R-loop worked example**: World3 industrial capital → output → investment → industrial capital. Chosen because it's the cleanest canonical R-loop; parallels how Arsenale di Venezia accumulates naval throughput.
- **World3 mapping**: recommend single-graph with sector tags (not sub-graphs), because Bryant's world is a flat ecology — sector boundaries are analytical, not ontological.
- **Era ↔ paradigm resistance**: the MM Dusk / DM Dawn overlap period (roughly 1970–2025) doesn't fit cleanly as a rung-2 shift. Energetic zombies operating at rung-12 through rung-3 while the new paradigm is still forming — the rung-2 shift is incomplete, not instantaneous.
