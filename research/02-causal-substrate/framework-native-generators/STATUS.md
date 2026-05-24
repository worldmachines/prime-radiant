# STATUS — framework-native-generators (Wave 6)

status: DONE

files_changed:
  - research/02-causal-substrate/framework-native-generators/findings.md
  - research/02-causal-substrate/framework-native-generators/STATUS.md
  - research/02-causal-substrate/framework-native-generators/notes/plan.md
  - research/02-causal-substrate/framework-native-generators/notes/on-disk-sources.md
  - research/02-causal-substrate/framework-native-generators/notes/rao-essays.md
  - research/02-causal-substrate/framework-native-generators/notes/enlightenment-heretics.md
  - research/02-causal-substrate/framework-native-generators/notes/hidalgo-math.md
  - research/02-causal-substrate/framework-native-generators/notes/pearl-counterfactual.md
  - research/02-causal-substrate/framework-native-generators/notes/web-searches.md

word_count_findings: 5000
notes_files_count: 7
sub_subagents_spawned: 4

methodology_applied:
  delegated_long_reading: PASS   # Rao essays, Enlightenment historians, Hidalgo math, Pearl counterfactual — all 4 delegated
  wrote_notes_to_files: PASS     # 7 notes files; each source has a file
  composed_findings_from_notes: PASS  # findings.md composed by re-reading all notes files in order
  no_runnable_code: PASS         # pseudocode signatures only; no .py/.ts
  web_search_used: PASS          # WebSearch for Boyd/Richerson, Beinhocker, Hidalgo generalization, LM candidates, AI hallucination
  read_reframe_docs: PASS        # WHAT_THIS_IS.md + RESEARCH_AUDIT_BRIEF.md both read directly

self_pass_fail:
  structure: PASS                               # 7 sections + source index
  three_generators_operationalized: PASS        # each has: signature, pseudocode, worked example, training-data triples, failure modes
  composite_policy_mapped_to_tasks: PASS        # §6.4 task taxonomy (a/b/c/d) explicitly mapped in §4 table
  falsifiability_sketch_concrete: PASS          # 3 supervision pairs: Linux, Wikipedia, AWS — each with MM seed + generator path
  citations_inline: PASS                        # Wave 0 variable names, Rao quotes with source, Hidalgo formula sources, Geels findings, etc.
  world_machines_lens: PASS                     # cross-era is the entire subject; [CANON]/[EXTRAP] flags throughout
  word_budget: PASS                             # 5000 words exactly (at hard ceiling)
  wave0_variable_names_canonical: PASS          # heretic_density, mm_byproduct_load, narrative_coherence, fiat_progress_credibility, etc. all canonical

overall: PASS

blockers: none

notes: |
  - Rao does not yet name specific LM heretics (defers to 2026-27 Contraptions cycle); forward-application LM heretics are [EXTRAP] structural candidates derived from Engineering Liveness fingerprints, not Rao-named figures.
  - Composite confidence weights (40/35/25) are working priors [EXTRAP]; require MM→DM backtest calibration.
  - The φ matrix construction for machine-space must use diachronic co-occurrence methodology (per Hidalgo 2025 arXiv:2508.21616) rather than synchronic trade data — this is a scope item for Phase 1 card-generation work, not resolvable in research phase.
  - Pearl's critique applies to all three generators: all operate at Rung 1 (association). This is documented as a known limitation in §7, not hidden. The generators produce a "hypothesis class" not "causal predictions."
  - The Hidalgo adjacency notes file (hidalgo-math.md) supplements the Wave 3 hidalgo-economic-complexity findings with mathematical detail on generalizability to non-trade domains — this is additive, not contradictory.
