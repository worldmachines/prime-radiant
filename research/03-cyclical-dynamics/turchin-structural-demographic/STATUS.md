# STATUS — turchin-structural-demographic

status: DONE

files_changed:
  - research/03-cyclical-dynamics/turchin-structural-demographic/findings.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/STATUS.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/plan.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/project-context.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/secular-cycles-book.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/ages-of-discord.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/futures-2025.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/seshat-sources.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/matiswiki-concepts.md
  - research/03-cyclical-dynamics/turchin-structural-demographic/notes/perez-superposition.md

word_count_findings: 3724
notes_files_count: 8
sub_subagents_spawned: 2

methodology_applied:
  delegated_long_reading: PASS    # 2 sub-subagents for Secular Cycles book + Ages of Discord/End Times
  wrote_notes_to_files: PASS      # 8 notes files written before composing findings
  composed_findings_from_notes: PASS   # all notes files read; findings composed from them
  no_runnable_code: PASS          # no .py/.ts files; cycle_example.py not created despite old brief
  web_search_used: PASS           # WebSearch + WebFetch used for PSI equations, Seshat, retraction, Perez

self_pass_fail:
  structure: PASS                  # all 7 required sections present
  sdt_equations_present: PASS      # Ψ = MMP × EMP × SFD; full expanded form; all 7 variables defined; component formulas
  time_unrolled_worked_example: PASS  # England 1485–1640: full adjacency list (18 causal nodes × 6 timesteps), PSI trajectory table, structural equation at POP feedback node
  perez_superposition_analyzed: PASS  # 2 historical events (1848, 1920-1929) + 1 out-of-phase case (1950-1970)
  wm_clustering_tested: PASS       # MM→DM ~2020 alignment analyzed; necessity vs. coincidence argument with 3 mechanisms
  seshat_variables_mapped: PASS    # 20 variables with coverage flags for pre-1500 OW vs post-1500
  citations_inline: PASS           # PMC IDs, arXiv IDs, book chapter refs, Nature retraction URL inline
  world_machines_lens: PASS        # POP/EOVR/FSCL/INST mapped to Wave 0 variables; WM-transition hooks specified; `fiat_progress_credibility` crosswalk
  pearl_handles_used: PASS         # time_unroll format used; causal + persistence edges; feedback edge identified; structural equations; adjacency list format
  word_budget: PASS                # 3724 words ≤ 4500 ceiling
  wave0_variables_referenced: PASS # POP/EOVR/FSCL/INST explicitly mapped; `fiat_progress_credibility`, `heretic_density`, `excess_complexity_index` all referenced

overall: PASS

blockers: none

notes: |
  - The Futures 2025 paper (Sciencedirect) was paywalled (403); research proceeded via the PLOS ONE 2020 retrospective (PMC7430736) and the Poland PSI paper (arXiv 2405.01163) which contain the same formalism.
  - Cliopatria Nature paper was also paywalled; used GitHub README instead.
  - No open-access published PSI time series exists for the Tudor-Stuart England case; findings.md documents this explicitly and reconstructs PSI-component direction from Chapter 3 data. The PSI scalar series was formally computed by Turchin primarily for post-1780 US data.
  - SDT applicability to industrial societies is documented as a failure mode (PMC10621949: only 18% variance explained) — this is a significant limit that finding documents prominently.
  - The Whitehouse/Slingerland retraction (2021) is noted inline in Seshat section and in seshat-sources.md notes.
  - SFD vs SFS terminology: Turchin uses both; "SFD" (State Fiscal Distress) is used in the 2020 retrospective; findings.md uses SFS per the brief's notation with SFD noted as alias.
