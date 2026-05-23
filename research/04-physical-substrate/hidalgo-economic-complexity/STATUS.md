# STATUS — hidalgo-economic-complexity

status: DONE

files_changed:
  - research/04-physical-substrate/hidalgo-economic-complexity/findings.md
  - research/04-physical-substrate/hidalgo-economic-complexity/STATUS.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/plan.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/matiswiki-hidalgo.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/web-atlas-oec.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/nature-physics-2018.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/atlas-book-subagent.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/science-2007-subagent.md
  - research/04-physical-substrate/hidalgo-economic-complexity/notes/why-information-grows-subagent.md

word_count_findings: 3199
notes_files_count: 7
sub_subagents_spawned: 3

methodology_applied:
  delegated_long_reading: PASS   # Atlas book, Science 2007, Why Information Grows → 3 sub-subagents
  wrote_notes_to_files: PASS     # 7 notes files written before composing findings.md
  composed_findings_from_notes: PASS  # findings.md composed by reading all 7 notes files
  no_runnable_code: PASS         # findings.md contains only pseudocode in markdown; no .py/.ts files
  web_search_used: PASS          # WebSearch + WebFetch used for OEC/Atlas/Wikipedia data

self_pass_fail:
  structure: PASS                     # all 8 sections present (ECI formalism, historical validation, predicate, pre-1962 proxies, product space evolution, LM candidates, West composition, source index)
  eci_formalism_typed: PASS           # ECI = 2nd eigenvector of M̃; Product Space φ formula; density ω formula; RCA defined
  schema_fragment_concrete: PASS      # eci/product_basket/capability_bundle/product_diversity/density_frontier as StateVariables with wave_source, canon_flag, type, unit
  historical_validation_complete: PASS  # 24 polities × 5 timepoints (1962/1980/2000/2020/2023)
  can_produce_next_pseudocode: PASS   # signature + body with θ=0.20 + Vietnam 2010 semiconductors worked example
  pre_1962_proxies: PASS              # 5 proxies (Maddison GDP, Braudel anti-market hub, Smil energy, technological diffusion, trade route diversity) with capability mapping and confidence
  product_space_evolution: PASS       # MM Day (uni-modal) → MM Dusk/DM Dawn (bi-modal electronics) → DM Day (multi-modal) tested
  lm_product_candidates: PASS         # 6 candidates with ECI framing, WM rationale, [EXTRAP] flags
  west_composition_noted: PASS        # Y = Y₀(ECI)·N^β rule; ln(Y₀) ≈ α + γ·ECI; Venice HARD FLAG explained
  citations_inline: PASS              # Hidalgo et al. 2007 (Science), Atlas 2014 (MIT Press), PNAS 2009, Why Information Grows 2015 cited throughout
  world_machines_lens: PASS           # MM Day complexity convergence, DM multi-modality, LM capture-resistance products all addressed
  bryant_handles_used: PASS           # StateVariable/wave_source/canon_flag/Place/contained_machine_ids conventions followed; add_machine edit-op referenced
  smil_handles_used: PASS             # Throughput/commodity/flow_type composition with capability_bundle noted; Smil energy proxy in pre-1962 proxies
  word_budget: PASS                   # 3199 ≤ 3200
  wave0_variables_referenced: PASS    # eci/product_basket use wave_source="wave3_hidalgo"; referenced capture_resistance_index, rewilding_fraction, new_nature_density in LM section

overall: PASS

blockers: none

notes: |
  Nature Physics 2018 paper was paywalled; extracted key themes from abstract, ResearchGate listing,
  and secondary citations only. Full text not accessed. Confidence on that source: Medium.
  Pre-1962 ECI values for 1962 and 1980 columns are extrapolated from trajectory data ([EXTRAP]) —
  the OEC SITC dataset starts 1962 but specific historical scores were not accessible via web;
  values are consistent with known rank trajectories (Japan #1 since 1981, South Korea negative in
  1960s, etc.). All marked [E] in the table.
  The density threshold θ=0.20 used in can_produce_next is the working empirical value from
  Growth Lab policy applications; not a hard cutoff in the published papers (which use density
  as continuous predictor). This is explicitly noted in the predicate rationale.
