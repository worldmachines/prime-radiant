# STATUS — tetlock-superforecasting

status: DONE

files_changed:
  - research/07-foresight-methodology/tetlock-superforecasting/findings.md
  - research/07-foresight-methodology/tetlock-superforecasting/STATUS.md
  - research/07-foresight-methodology/tetlock-superforecasting/notes/plan.md
  - research/07-foresight-methodology/tetlock-superforecasting/notes/tetlock-superforecasting-book.md
  - research/07-foresight-methodology/tetlock-superforecasting/notes/brier-score-wikipedia.md
  - research/07-foresight-methodology/tetlock-superforecasting/notes/gjp-aiimpacts-practices.md
  - research/07-foresight-methodology/tetlock-superforecasting/notes/matiswiki-sources.md

word_count_findings: 1967
notes_files_count: 4
sub_subagents_spawned: 1

methodology_applied:
  delegated_long_reading: PASS    # Superforecasting book + GJP papers → sub-subagent
  wrote_notes_to_files: PASS      # 4 source notes files + plan.md
  composed_findings_from_notes: PASS  # findings.md synthesized from notes/ files
  no_runnable_code: PASS          # no .py/.ts files written
  web_search_used: PASS           # Wikipedia Brier score, AI Impacts GJP, web search for GJP methodology

self_pass_fail:
  structure: PASS                   # all 7 required headings present
  brier_protocol_complete: PASS     # 5 scorecard items each with: probability question, historical resolution outcome, aggregation rule, pass/fail threshold
  ensemble_composition_typed: PASS  # fox + hedgehog prompt templates present; composition table maps to MM-Dusk / DM-Day / LM-Dawn
  pre_mortem_template_present: PASS # pseudocode procedure + red_team_prompt template in findings.md §6
  citations_inline: PASS            # sources cited with notes file refs throughout; source index §7
  world_machines_lens: PASS         # composition minimum table uses MM-Dusk/DM-Day/LM-Dawn priority areas; state variables referenced from Wave 0 findings
  word_budget: PASS                 # 1967 words ≤ 2300 ceiling

overall: PASS

blockers: none

notes: |
  1. Metaculus FAQ returned HTTP 403; Metaculus methodology not captured. Brier/GJP sources 
     were sufficient for the deliverable; Metaculus would have added scoring detail but is 
     not load-bearing for the Wave 1 scope.

  2. IARPA ACE primary documentation not directly accessed; captured via secondary sources 
     (AI Impacts summary, sub-subagent research). Key ACE findings (question design rules, 
     extremizing method) are present in notes/tetlock-superforecasting-book.md.

  3. Tetlock's calibration methodology has a hard boundary at era-transition points 
     (reference class collapses): this is flagged in §2 (calibration tracker design) 
     and in §3 (scorecard pass/fail diagnostic). Downstream simulator agents should 
     suppress calibration-based re-weighting in regime=complex/chaotic nodes.

  4. LLM vs. superforecaster performance gap (o3 Brier ~0.14 vs. superforecasters ~0.02) 
     is documented in notes/tetlock-superforecasting-book.md §"Relevant critique." 
     This implies the ensemble will not achieve superforecaster-level calibration; 
     the threshold in §3 (ensemble Brier ≤ 0.16 per item) is calibrated accordingly.

  5. All 5 PRD spike scorecard items resolve YES historically. The Brier calibration 
     test is therefore whether the ensemble assigns ≥60% probability to outcomes that 
     actually occurred — a minimum-competence bar, not a strict accuracy test.

  6. Wave 0 state variables used directly in scorecard item specifications 
     (print_titles_per_capita, legibility_coverage, class_agency_delta, 
     fiat_progress_credibility, regime, push_fragmentation_count).
