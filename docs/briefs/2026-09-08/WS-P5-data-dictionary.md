# WS-P5 — State-variable data dictionary

Plan section: `docs/PLAN_PROVENANCE_AND_GRAPH.md` §3 "WS-P5". Phase 0. Read `COMMON.md` first.

## Mission

Close the standing escalation #3 "same-named state variables with divergent semantics /
normalization". The 51-name registry (`CANONICAL_STATE_VARIABLE_NAMES`, `schema.py` line ~643) pins
names but not meanings. Without definitions and units, cross-card numeric comparison is
indefensible — session 3.v leaned on exactly that when it called `labour_polarization_index`
0.80 / 0.72 / 0.20 an inversion pair.

## You own

- `docs/DATA_DICTIONARY.md` (new) — the deliverable.
- `scripts/audit_state_variables.py` (new) — read-only corpus scan that generated your evidence.
- `tests/test_data_dictionary.py` (new) — keeps the dictionary and the registry in sync.
- `data/02_intermediate/state_variable_audit/` (new) — the audit's CSV/JSON output, committed.

**Not yours**: `schema.py` (WS-P1 owns it this cohort). Any schema change you want — units enum,
per-variable range validators, renames — goes into your report as a proposed follow-up commit, with
the exact diff in a fenced block, to be applied after WS-P1 merges.
**Not yours**: cards. Do not "correct" any value; record conflicts.

## Where the meaning currently lives (read all of these before writing definitions)

- `src/prime_radiant/schema.py` — the registry, `StateVariable`/`StateSnapshot`-type models and
  their comments; the `regime` enum; anything that already normalises a variable.
- `research/` findings that coined each name — e.g. `research/01-ontology/*`,
  `research/02-causal-substrate/*`, Sassen (`expulsion_index`, `command_function_density`,
  `aps_export_orientation`), Bettencourt/West (`beta_*`, `density_frontier`), Hidalgo (`eci`,
  `product_diversity`), DeLanda (`delanda_territorialization`, `delanda_coding`), Chaisson
  (`energy_rate_density`), Tainter (`marginal_benefit_of_complexity`, `excess_complexity_index`),
  Latour (`purification_index`, `black_box_depth`), Stiegler (`proletarianization_risk`), Castells
  (`real_virtuality_saturation`), Bak (`self_organized_criticality_proximity`). Use `grep -rl` over
  `research/` to find the coining brief for each; cite the file path in the dictionary.
- `phase-1-TODO-cards/prompts/card-authoring-guide.md` — how authors were told to set them.
- `docs/CARD_TO_KG.md` — how they are embedded (`state_emb`, 53d) and any normalisation applied
  in `src/prime_radiant/embeddings/`.
- `research/PROGRESS.md` / `phase-1-TODO-cards/STATUS.md` — the escalation text itself.

## Steps

1. **Audit script**: for every card, every state variable occurrence (in whatever fields hold them —
   state snapshots, phase snapshots, firing predicates), collect `(card_id, variable, value, unit
   if any, phase/date, surrounding note text)`. Emit per-variable: count, min/max/mean, the set of
   distinct units or scales implied (0–1 index? count? share? years? per-capita?), and the cards at
   the extremes. Flag names used with obviously mixed scales (e.g. values both in [0,1] and > 1).
   Output CSV + JSON under `data/02_intermediate/state_variable_audit/`. Also list any variable
   names present in cards that are *not* in the registry (there should be none — the validator
   rejects them — but check the rewrite path at schema.py ~line 920, which silently maps some names).
2. **Dictionary**: one entry per registry name (all 51 — count them from the source; if the set is
   not 51 say so), in a fixed template: **name · definition (one paragraph) · unit · range ·
   normalisation rule (how to get from a raw observation to the stored value) · direction (what
   "higher" means) · era affinity (MM/DM/LM/any) · coining source (research file path + author) ·
   worked example (a real card + its value + why) · known conflicting uses (card ids + values +
   what they seem to mean instead)** · status (`stable` / `contested` / `needs-schema-change`).
   Where the corpus is internally inconsistent, say what the dominant usage is and propose the
   canonical meaning; do not paper over it.
3. **Sync test**: `tests/test_data_dictionary.py` parses `docs/DATA_DICTIONARY.md` and asserts
   every registry name has an entry and every entry names a registry variable, so the two cannot
   drift.
4. **Report**: the list of `contested` variables with the cards involved; the proposed schema
   follow-up diff (units enum / range validators); and whether the 3.v `labour_polarization_index`
   inversion claim survives your definitions.

## Acceptance (from the plan)

Every registry name has a definition and a unit; conflicting existing uses are listed with card ids.
