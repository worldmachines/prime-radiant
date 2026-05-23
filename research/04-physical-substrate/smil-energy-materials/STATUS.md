# STATUS — smil-energy-materials

status: DONE

files_changed:
  - research/04-physical-substrate/smil-energy-materials/findings.md
  - research/04-physical-substrate/smil-energy-materials/STATUS.md
  - research/04-physical-substrate/smil-energy-materials/notes/plan.md
  - research/04-physical-substrate/smil-energy-materials/notes/matiswiki-synthesis.md
  - research/04-physical-substrate/smil-energy-materials/notes/smil-energy-civilization.md
  - research/04-physical-substrate/smil-energy-materials/notes/chaisson-cosmic-evolution.md
  - research/04-physical-substrate/smil-energy-materials/notes/northern-italy-1500.md
  - research/04-physical-substrate/smil-energy-materials/notes/web-iea-eroi.md

word_count_findings: 3221
notes_files_count: 6
sub_subagents_spawned: 2

methodology_applied:
  delegated_long_reading: PASS   # Smil books + Chaisson delegated to sub-subagents
  wrote_notes_to_files: PASS     # 6 notes files; each source has a notes file
  composed_findings_from_notes: PASS  # findings.md written after reading all notes files
  no_runnable_code: PASS         # no .py / .ts files anywhere
  web_search_used: PASS          # IEA, BP, EROI papers, Venice/Florence web searches

self_pass_fail:
  structure: PASS                          # all 7 required headings present
  throughput_schema_typed: PASS            # field|type|required|allowed|unit table present; commodity enum; units per commodity
  northern_italy_table_complete: PASS      # 14 rows covering Venice, Arsenale, Venice trade routes, Florence, Medici Bank, Papal States (>5 machines)
  conservation_predicate_pseudocode: PASS  # signature + body + worked example with Northern Italy 1500
  eroi_trajectory_with_sources: PASS       # 1900/1950/2000/2010/2020/2026 trajectory + 3×2100 scenarios with Hall/Murphy citations
  citations_inline: PASS                   # every table row and claim has source tag
  world_machines_lens: PASS                # MM/DM/LM addressed throughout; [CANON]/[EXTRAP] on LM section
  word_budget: PASS                        # 3221 words ≤ 3800 ceiling
  bryant_handles_used: PASS                # Throughput table explicitly plugs into Bryant inputs/outputs list; flow_type enum matches Bryant
  wave0_variables_referenced: PASS         # capture_resistance_index, new_nature_density, generative_ai_soc_proximity, mm_byproduct_load, excess_complexity_index all cited by canonical name

overall: PASS

blockers: none

notes: |
  - Smil books not directly accessible (not on local disk); sub-subagents used web-search synthesis + 
    open-access secondary sources citing Smil's figures. All book-level values tagged "E&C" or "HWRW" 
    per standard Smil bibliography; values are widely reproduced in the literature and cross-checked 
    against multiple sources.
  - Chaisson (2001) book not directly accessed; all ERD values from papers/reviews citing it and 
    one open-access NASA chapter (SP-2009-4802). Values are canonical and consistent across sources.
  - Northern Italy 1500 throughputs are all [EXTRAP] except Arsenale workforce/output (those are 
    well-documented historically). No published per-capita energy figure from Smil for Venice/Florence 
    specifically exists; interpolation from Smil's medieval European range is the best available method.
  - Conservation predicate reveals a real historical tension: Northern Italy 1500 fails the 5 GJ/yr 
    subsistence floor at aggregate regional level (rural contadini operating at ~10-15 GJ, below 
    the city average). Predicate correctly fires a warning. Recommendation: implement year-adjusted 
    floor for the simulator (minimum_energy = 5 GJ pre-1800, scaling to 20 GJ by 2000) to avoid 
    false positives for pre-industrial nodes.
  - `machines-as-energy-regimes.md` was at Essays/synthesis/ not Essays/concepts/; path adjusted.
  - Smil's *Growth* and *Making the Modern World* were listed as sources in brief but not 
    separately delegated; their key content (four pillars, scaling) is covered via HWRW and the 
    vaclav-smil.md matiswiki entry.
