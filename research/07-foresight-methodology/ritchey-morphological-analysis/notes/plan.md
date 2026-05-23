# Research Plan — Ritchey GMA / Cross-Consistency Assessment

**Date**: 2026-05-23  
**Brief**: Wave 2 / ritchey-morphological-analysis  
**Goal**: Produce findings.md on GMA/CCA as the cheap pre-commit consistency check for the Prime Radiant simulator.

---

## Three load-bearing outputs

1. **Dimension selection** (5–10 parameters for the morphological field), drawn from Bryant enum fields + Wave 0 state variables
2. **Partial CCA matrix** (≥5 dimensions × 5 states, with ✓/✗/? annotations and rationale)
3. **`is_consistent(proposed_state) → (bool, list[Violation])` pseudocode** with worked example showing hard-reject on one incompatible pair

Plus: cross-impact analysis recommendation, field-size budget.

---

## Source prioritization (cost-discipline: 5 highest-leverage)

| Priority | Source | Method | Notes file |
|---|---|---|---|
| 1 | Ritchey, "GMA: A general method for non-quantified modelling" (swemorph.com, 1998/rev) | Fetch directly | `notes/ritchey-gma-paper.md` |
| 2 | Brander, "Cross-impact analysis" (gordonbrander.com) | Fetch directly | `notes/brander-cross-impact.md` |
| 3 | Brander, "Scenario planning" (gordonbrander.com) | Fetch directly | `notes/brander-scenario-planning.md` |
| 4 | Ritchey, *Wicked Problems* (Springer, 2011) | **Delegate sub-subagent** — long book | `notes/ritchey-wicked-problems.md` |
| 5 | Zwicky (1969) | Skip unless budget allows — Ritchey covers the method; Zwicky is historical credit only | — |

---

## Dependency chain

```
Read required project files (done above) 
→ Write plan (this file)
→ Fetch short web sources (parallel):
    - swemorph.com GMA paper
    - gordonbrander.com/notes/cross-impact-analysis/
    - gordonbrander.com/notes/scenario-planning/
→ Delegate Ritchey *Wicked Problems* to sub-subagent
→ Wait for sub-subagent notes
→ ls notes/, read all notes files
→ Compose findings.md from notes (never from memory)
→ Write STATUS.md
→ Commit
```

---

## Dimension selection rationale (pre-read hypothesis — to be validated by sources)

Working from Bryant findings.md enum fields + Wave 0 variables, candidate dimensions:

1. `world_machine_phase` — (`MM-Dawn`, `MM-Day`, `MM-Dusk`, `DM-Dawn`, `DM-Day`, `LM-Dawn`) — the primary ERA anchor
2. `regime` — (`clear`, `complicated`, `complex`, `chaotic`) — Cynefin, required on every machine node
3. `energy_regime` — (`pre-industrial`, `fossil-transition`, `fossil-dominant`, `renewable-shift`, `post-carbon`) — Smil throughput anchor
4. `wallerstein_position` — (`core`, `semi_periphery`, `periphery`) — world-systems position
5. `secular_cycle_phase` — (`integrative`, `disintegrative`, `gramsci-gap`) — Turchin cycle
6. `tep_phase` — (`installation`, `deployment`, `turning-point`, `null`) — Perez TEP (Wave 3 stub)
7. `geels_level` — (`niche`, `regime`, `landscape`) — MLP sociotechnical level (Wave 4 stub)
8. `pace_layer` — (`nature`, `culture`, `governance`, `infrastructure`, `commerce`, `fashion`) — Stewart Brand/Bryant

Key CCA insight: `world_machine_phase` is the master dimension — many other pairs derive from it. The CCA matrix will be densest around `world_machine_phase` × everything else.

---

## CCA matrix design (pre-read hypothesis)

Format: rows = dimension A values, columns = dimension B values  
Cells: ✓ (consistent), ✗ (incompatible), ? (unsupported/contested)

High-confidence incompatibilities (from project context):
- `world_machine_phase=MM-Day` + `energy_regime=pre-industrial` → ✗ (MM Day = Smil fossil transition at minimum)
- `world_machine_phase=LM-Dawn` + `energy_regime=pre-industrial` → ✗ (LM = post-fossil infrastructure required)
- `world_machine_phase=MM-Dusk` + `regime=clear` → ✗ (Dusk = byproduct_load=critical → complex or chaotic, not clear)
- `world_machine_phase=DM-Day` + `secular_cycle_phase=null` → ? (Turchin applies but DM institutions unmapped)

---

## `is_consistent` predicate design (pre-read hypothesis)

```
def is_consistent(proposed_state: dict) -> tuple[bool, list[Violation]]:
    violations = []
    for (dim_a, val_a), (dim_b, val_b) in all_pairs(proposed_state):
        cell = CCA_MATRIX.get((dim_a, val_a, dim_b, val_b))
        if cell == INCOMPATIBLE:
            violations.append(Violation(dim_a, val_a, dim_b, val_b, cell.rationale))
    return (len(violations) == 0, violations)
```

Failure mode TBD from Ritchey source: hard reject vs. soft penalty in ensemble vote.

---

## Field-size budget (pre-read estimate)

- 5 dims × 5 states = 3,125 raw field
- 8 dims × 5 states = 390,625
- 10 dims × 10 states = 10^10 (intractable)
- CCA typically reduces to 1–5% of raw → 8×5 yields ~4k–20k viable configs
- Ritchey software (MA/Carma) handles ~10 dims routinely → that's our ceiling

---

## Notes composition rule

**Do NOT write findings.md from memory or context.** After all sources are collected:
1. `ls notes/` to see all notes files
2. Read each notes file in turn
3. Synthesize only from what's in the notes files
