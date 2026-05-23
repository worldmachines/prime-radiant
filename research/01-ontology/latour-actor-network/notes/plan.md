# Research Plan — Latour ANT (Wave 2)

## Objective

Produce `findings.md` that adds the ANT residue *beyond* Bryant's schema to the Prime Radiant simulator. Three mandatory outputs:
1. `translation_event` as a typed sub-graph operation (required fields)
2. `purification_index` as a concrete state variable with Wave 0 hookup
3. Hybrids ↔ MM hidden by-products mapping (confirm or refute; propose simulator interface)

## Source inventory and reading strategy

### Delegate to sub-subagents (long books)

1. **Latour, *We Have Never Been Modern*** — MM thesis, modern constitution, purification, hybrid proliferation. Sub-subagent writes `notes/whnbm.md`.
2. **Latour, *Reassembling the Social*** — ANT methodological statement; actants, translation, black-boxing, obligatory passage points. Sub-subagent writes `notes/reassembling.md`.
3. (Optional) **Latour, *Facing Gaia* / *Down to Earth*** — skip unless budget allows; covered adequately by SEP + matiswiki for DM diagnosis.

### Read myself (web + local)

4. **SEP entry on ANT** — comprehensive overview; read myself with WebFetch/WebSearch.
5. **Callon 1986 "Some Elements of a Sociology of Translation"** — four moments (problematization, interessement, enrolment, mobilization); web-fetch.
6. **John Law 1992 "Notes on the Theory of the Actor-Network"** — short; web-fetch.
7. **AIME modes of existence documentation page** — Latour's 15 modes; web-fetch.
8. **matiswiki bruno-latour.md** — already read directly above.

## Sequence

1. [DONE] Write plan.md
2. [DONE] Read background files (Prime Radiant.md, Wave 0 findings, Bryant findings, brief.md, matiswiki/latour)
3. Launch 2 sub-subagents in parallel (WHNBM + Reassembling)
4. Fetch SEP + Callon + Law + AIME myself while sub-subagents run
5. Collect sub-subagent outputs, write notes files
6. Compose findings.md from notes files
7. Write STATUS.md
8. Commit

## Key dependencies

- Wave 0 canonical variable `mm_byproduct_load` (enum: low|moderate|high|critical) → must interface with `purification_index`
- Bryant schema fields `actant_type`, `black_box_depth` — propose as additions beyond current Bryant schema
- Bryant EditOps `add_path`, `reroute_path` — `translation_event` sits alongside or extends these

## Risks

- Books may not be available locally; sub-subagents fall back to WebFetch/web sources
- AIME is a complex 15-mode system; extract only the first-class vs. emergent distinction for the simulator
