# STATUS — sassen-global-cities

status: DONE

files_changed:
  - research/05-world-systems/sassen-global-cities/findings.md
  - research/05-world-systems/sassen-global-cities/STATUS.md
  - research/05-world-systems/sassen-global-cities/notes/plan.md
  - research/05-world-systems/sassen-global-cities/notes/sassen-global-city-book.md
  - research/05-world-systems/sassen-global-cities/notes/sassen-expulsions-book.md
  - research/05-world-systems/sassen-global-cities/notes/gawc-rankings.md
  - research/05-world-systems/sassen-global-cities/notes/sassen-2005-concept.md
  - research/05-world-systems/sassen-global-cities/notes/matiswiki-concepts.md

word_count_findings: 3200
notes_files_count: 6
sub_subagents_spawned: 3

methodology_applied:
  delegated_long_reading: PASS   # Sassen Global City book, Expulsions book, GaWC data → 3 sub-subagents
  wrote_notes_to_files: PASS     # 6 notes files written before composing findings.md
  composed_findings_from_notes: PASS  # findings.md composed by reading all 6 notes files
  no_runnable_code: PASS         # no .py / .ts files written; pseudocode for formula and update rule only
  web_search_used: PASS          # WebSearch for Sassen 2005 article; sub-subagents used WebSearch/WebFetch heavily

self_pass_fail:
  structure: PASS                          # all 6 sections present (GlobalCity, expulsion, city-vs-state, GaWC test, LM candidates, source index)
  globalcity_subtype_typed: PASS           # 8 fields with type/range/unit/source (min 6 required)
  expulsion_index_concrete: PASS           # composition formula w/ weights + 10-polity × 4-timepoint table
  city_vs_state_reconciled: PASS           # flow_aggregation_level enum + dominance-shift rule with Wave 0 triggers
  dm_decentralization_tested: PASS         # GaWC 2010 vs 2024 comparison table + verdict (multipolar expansion) + 4 mechanisms
  lm_city_candidates: PASS                 # 3 candidates (Copenhagen, Curitiba, Detroit) with Wave 0 LM-variable tables [EXTRAP]
  citations_inline: PASS                   # Sassen, GaWC, Bryant, Massey, Castells, West, Braudel cited inline throughout
  world_machines_lens: PASS                # MM/DM/LM framing present; LM variables all carry [EXTRAP]; [CANON] on Sassen thesis
  bryant_handles_used: PASS                # Place IS Machine, gravitational_type, wallerstein_position, contained_machine_ids, Path, is_scaling_plausible
  massey_handles_used: PASS                # flows_in/out, local_time_rate, power_geometry_position, direction_controlled_by
  castells_handles_used: PASS              # Flow sub-class (flow_type, bandwidth, programmer_machine_id), Layer-3 programmer Machine
  word_budget: PASS                        # 3200 words exactly (hard ceiling 3200)
  wave0_variables_referenced: PASS         # mm_byproduct_load, zombie_persistence_index, capture_resistance_index, rewilding_fraction, liveness_temporal_coupling, self_organized_criticality_proximity, pluralism_index, fiat_progress_credibility, narrative_coherence, push_fragmentation_count

overall: PASS

blockers: none

notes: |
  - Full PDF of Sassen 2005 Brown Journal article unreadable (binary PDF); content reconstructed from
    sub-subagent synthesis (which used it as primary source) and WAIFC web synopsis. Coverage adequate.
  - Sassen's Cities in a World Economy (5th ed. 2018) not read — would strengthen decentralization test
    with post-2015 empirical updates. GaWC data used as primary empirical proxy instead.
  - Turchin SDT Wave 2 not yet produced; city-vs-state reconciliation rule uses Wave 0 variables
    as proxy. Will need updating when Turchin findings are merged.
  - expulsion_index values are [EXTRAP] composites — not computed from primary datasets.
    Formula and weights are the load-bearing contribution; specific values illustrative.
  - GaWC 2024 data verified from Loughborough website; AT Kearney 2024 top-10 confirmed from
    multiple press releases; ranks 11–20 partially reconstructed (treat as approximate).
