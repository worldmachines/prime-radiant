# STATUS — tainter-collapse

status: DONE

files_changed:
  - research/03-cyclical-dynamics/tainter-collapse/findings.md
  - research/03-cyclical-dynamics/tainter-collapse/STATUS.md
  - research/03-cyclical-dynamics/tainter-collapse/notes/plan.md
  - research/03-cyclical-dynamics/tainter-collapse/notes/tainter-collapse-of-complex-societies.md
  - research/03-cyclical-dynamics/tainter-collapse/notes/tainter-patzek-drilling-down.md
  - research/03-cyclical-dynamics/tainter-collapse/notes/tainter-2006-ecological-complexity.md
  - research/03-cyclical-dynamics/tainter-collapse/notes/soviet-collapse-data.md
  - research/03-cyclical-dynamics/tainter-collapse/notes/matiswiki-collapse-concepts.md

word_count_findings: 2672
notes_files_count: 6
sub_subagents_spawned: 3

methodology_applied:
  delegated_long_reading: PASS   # Tainter 1988 and Drilling Down delegated to sub-subagents A and B
  wrote_notes_to_files: PASS     # 5 source notes files + plan.md
  composed_findings_from_notes: PASS  # findings.md written after reading all notes/ files
  no_runnable_code: PASS         # markdown only; no .py or .ts
  web_search_used: PASS          # sub-subagents A, B, C all used web search

self_pass_fail:
  structure: PASS                      # all required sections present
  marginal_benefit_proxy_concrete: PASS # energy_throughput_per_unit_complexity named; linked to Smil EROI ∝ EROI − threshold
  backward_tests_complete: PASS        # Rome 300–500 CE and USSR 1970–1991 both with markdown tables; both cross zero within decade of collapse
  mm_dusk_signature_concrete: PASS     # 4 signatures (≥3 required) with Wave 0 state variables and current values
  pre_modern_cases_scripted: PASS      # 8 cases (Bronze Age, Rome, Maya, Khmer, Ming→Qing, Ottoman, Spanish Empire, USSR)
  differently_complex_extension: PASS  # Tainter gap identified; reorganization collapse_mode added; DM/LM differently-complex formalized
  citations_inline: PASS               # Tainter 1988 page refs where confirmable; Hall, Brockway, Gaidar cited
  world_machines_lens: PASS            # MM Dusk as Tainter society; Wave 0 variables used throughout; DM/LM extension
  smil_handles_used: PASS              # EROI trajectory from smil-energy-materials findings.md; Hall threshold; Brockway useful-stage correction
  word_budget: PASS                    # 2672 words (limit: 2800)
  wave0_variables_referenced: PASS     # excess_complexity_index, mm_byproduct_load, fiat_progress_credibility, heretic_density, eroi, marginal_benefit_of_complexity

overall: PASS

blockers: none

notes: |
  EROI time series for Soviet oil does not exist in peer-reviewed open sources.
  The $15/bbl extraction cost vs. $14/bbl world price (Carnegie, 1986) is the best
  available proxy for negative marginal returns on new Soviet wells; used as such,
  clearly flagged in both notes/soviet-collapse-data.md and findings.md.
  
  The three sub-subagents synthesized Tainter 1988 and Drilling Down from secondary
  sources, reviews, and academic summaries (no full-text access). All quotes from
  Tainter 1988 are confirmed across multiple independent secondary sources; page
  numbers noted as "confirmed" or "unconfirmed" accordingly.
  
  The "differently complex" extension proposal (reorganization collapse_mode) is
  a WM framework addition, not derivable from Tainter alone. It is marked as such
  and tied to Wave 0 variables (heretic_density as the availability signal for the
  reorganization pathway).
