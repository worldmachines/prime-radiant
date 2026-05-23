# Research Plan — dator-four-archetypes

## Goal
Produce `findings.md` with a classifier rubric, pseudocode + LLM prompt template, worked US 1950–2026 trace, ensemble-init strategy, archetype-shift WM-transition mapping, and limits analysis.

## Sources (priority order)

### Read myself (web fetch):
1. ForesightGuide on Dator's Four Futures — https://foresightguide.com/dator-four-futures/ (primary secondary source, short)
2. Search for Wendy Schultz Manoa School blog posts
3. Search for Sohail Inayatullah on Four Futures + CLA

### Delegate to sub-subagent:
1. Dator JFS 2009 "Alternative Futures at the Manoa School" — open-access PDF — HIGHEST PRIORITY
   - Canonical definitions, empirical claim, classification guidance, limits

### Skip (not open-access / low marginal gain):
- Advancing Futures (Praeger 2002) — book, not easily open-access; skip and rely on JFS paper

## Output files
- notes/plan.md  ← this file
- notes/dator-jfs-2009.md  ← sub-subagent writes this
- notes/foresightguide-dator.md  ← I write this from web fetch
- notes/schultz-inayatullah.md  ← I write this from web fetch
- research/07-foresight-methodology/dator-four-archetypes/findings.md  ← composed from notes
- research/07-foresight-methodology/dator-four-archetypes/STATUS.md

## Execution sequence
1. [DONE] Write this plan
2. Spawn sub-subagent for JFS 2009 (in parallel with step 3)
3. Web-fetch ForesightGuide + search Schultz/Inayatullah (in parallel with step 2)
4. Write notes files for web-fetched sources
5. Read all notes files, compose findings.md
6. Write STATUS.md
7. Commit

## Key design decisions (pre-loaded from context)
- Wave 0 canonical variable names: `narrative_coherence`, `fiat_progress_credibility`, 
  `zombie_persistence_index`, `pluralism_index`, `capture_resistance_index`, 
  `heretic_density`, `mm_byproduct_load`, `excess_complexity_index`, `class_agency_delta`,
  `argument_of_progress_adoption`, `regime`
- Dator↔WM mapping from brief.md:
  - Continuation = MM Day operation (self-narrative of the MM)
  - Collapse = MM Dusk dark scenario (Tainter-flavored)
  - Disciplined = MM-revival/extension (energetic zombie consolidation)
  - Transformation = DM/LM viewed from MM perspective (heretic-DM-inside-MM)
- Brief hypothesis: US Continuation 1950–2000, Continuation+Collapse 2000–2020, Continuation+Disciplined 2020–2026 — confirm or refine
- Classifier returns ∆³ distribution (4 weights summing to 1.0)
- Ensemble-init: K members with different archetype priors for scenario-space coverage
