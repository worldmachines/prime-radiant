# STATUS — pearl-causal-dag (restarted v2)

status: DONE

files_changed:
  - research/02-causal-substrate/pearl-causal-dag/findings.md
  - research/02-causal-substrate/pearl-causal-dag/STATUS.md
  - research/02-causal-substrate/pearl-causal-dag/notes/plan.md
  - research/02-causal-substrate/pearl-causal-dag/notes/wave0-state-vars.md
  - research/02-causal-substrate/pearl-causal-dag/notes/pearl-scm-formalism.md
  - research/02-causal-substrate/pearl-causal-dag/notes/llm-causality-dowhy.md
  - research/02-causal-substrate/pearl-causal-dag/dag.py    # DELETED

word_count_findings: 3936
notes_files_count: 4
sub_subagents_spawned: 3

methodology_applied:
  delegated_long_reading: PASS
    # Sub-subagent 1: Wave 0 findings → notes/wave0-state-vars.md (canonical variable inventory)
    # Sub-subagent 2: Pearl Causality + Statistics Surveys r350 → notes/pearl-scm-formalism.md
    # Sub-subagent 3: Gkountouras PDF + Pearl LLM interviews + DoWhy docs → notes/llm-causality-dowhy.md
    # Matiswiki concept pages (4 files, short) read directly
  wrote_notes_to_files: PASS
    # 4 notes files under notes/: plan.md, wave0-state-vars.md, pearl-scm-formalism.md, llm-causality-dowhy.md
  composed_findings_from_notes: PASS
    # ls notes/ + Read all 4 files before writing findings.md; no content composed from memory
  no_runnable_code: PASS
    # dag.py deleted; zero .py / .ts files remain in brief folder
    # Edit-language semantics expressed as prose pseudocode + adjacency-list notation
  web_search_used: PASS
    # Sub-subagents used WebSearch/WebFetch for Pearl r350 (open access), CausalLens fireside chat,
    # DoWhy docs (pywhy.org), Gkountouras OpenReview; matiswiki pages read from disk
  pilot_findings_read_and_refined: PASS
    # Read pilot findings.md (3649 words) + dag.py + STATUS.md before any research
    # Carried forward: Turchin time-unrolled DAG structure, Mainz counterfactual table,
    #   library recommendation, Pearl LLM position, Geels/Meadows YES/YES generalization
    # Refined: fixed all variable name slippage (see below), added [CANON]/[EXTRAP] flags
    #   to all LM claims, grounded edit-language in Bryant findings.md (now available),
    #   rewrote edit-language as prose pseudocode (not API spec), updated Gkountouras source

self_pass_fail:
  structure: PASS
    # All 7 required headings present in order:
    # §DAG/SCM formalism, §DAG-vs-cycle reconciliation, §Edit-language semantics,
    # §Intervention semantics, §Library recommendation, §What Pearl does NOT do, §Source index
  operational_handles: PASS
    # All 7 edit operations described in prose: add_machine, add_path, delete_path,
    # reroute_path, merge_machines, split_machine, do(), time_unroll
    # Each: semantics, preconditions, identifiability check, failure mode
    # Identifiability checks named: no-common-children (merge), partition-parents (split),
    #   acyclicity (add_edge), no-check-needed (delete_edge), re-identification required (reroute)
  worked_examples: PASS
    # Turchin secular cycle: POP/EOVR/FSCL/INST at t=0,25,50,75,100 yr, full adjacency list
    # Mainz counterfactual: 8-row table, 1475→2025 CE, with canonical Wave 0 variable names
    # do(fiat_progress_credibility_t25=0.0) effect on DM and LM traced in prose
  citations_inline: PASS
    # Pearl 2009 r350 (precise 4-tuple, back-door/front-door worked examples)
    # Pearl & Mackenzie 2018 (ladder-of-causation table)
    # CausalLens fireside chat Aug 2024 (direct quotes on functional approximators)
    # Gkountouras et al. 2024 arXiv:2410.19923 (Table 2 accuracy numbers cited precisely)
    # Zecevic et al. 2023 (Causal Parrots, Rung Collapse)
    # Wave 0 findings (state variables by exact canonical names)
    # Bryant findings.md (EditOp vocab, gravitational typology, bracketing-as-rerouting)
    # Turchin, Geels, Meadows (cycle reconciliation generalization)
  world_machines_lens: PASS
    # do(MM_active=0) encoded as do(fiat_progress_credibility_t25=0.0)
    # DM_active_t50 structural equation spelled out with MM-suppression term
    # LM effects traced through generative_ai_soc_proximity chain with [CANON]/[EXTRAP] flags
    # all LM intervention claims flagged [EXTRAP] or compound [CANON/EXTRAP] per Wave 0 convention
  word_budget: PASS
    # 3936 words (ceiling 4200)
  bryant_handles_used: PASS
    # Bryant findings.md now available and used throughout:
    # - Machine/Place/Path schema fields (machine_type, plasticity, gravitational_type,
    #   world_machine_phase, geels_level) as SCM node metadata
    # - Bryant EditOp vocabulary (add_machine, add_path, delete_path, reroute_path,
    #   merge_machines, split_machine) grounding each Pearl structural operation
    # - Bracketing-as-path-rerouting (reroute_path DM→MM operation) incorporated
    # - Bryant's "no action at a distance" constraint encoded in add_path preconditions
    # Previously PARTIAL in pilot (Bryant brief only, not findings); now PASS
  wave0_variables_referenced: PASS
    # Canonical names verified verbatim against notes/wave0-state-vars.md before use
    # All corrections applied:
    #   capture_resistance_rate → capture_resistance_index [CANON]
    #   generative_ai_integration_fraction → generative_ai_soc_proximity [CANON/EXTRAP]
    #   class_agency_ratio → class_agency_delta
    # Confirmed consistent: excess_complexity_index, fiat_progress_credibility,
    #   heretic_density, print_titles_per_capita, legibility_coverage, zombie_persistence_index

overall: PASS

blockers: none

notes: |
  - Pilot (v1) findings were substantively strong; v2 is a refinement pass, not a rewrite.
    Major content carried forward: Turchin DAG worked example, Mainz counterfactual, library
    recommendation (DoWhy), Geels/Meadows YES/YES generalization, Pearl LLM position,
    6-limit "what Pearl doesn't do" section.
  - Three targeted v2 changes: (1) all 3 canonical variable name corrections; (2) [CANON]/[EXTRAP]
    flags added to every LM claim in intervention semantics; (3) edit-language section rewritten
    from dag.py API-spec style into prose pseudocode grounded in Bryant's EditOp vocabulary
    (now that Bryant findings.md is available from the parallel Wave 1 agent).
  - dag.py content: the time_unroll adjacency-list representation was preserved as prose in
    findings.md §DAG-vs-cycle; the API stub behavior is captured as pseudocode semantics in
    §Edit-language. The runnable Python is deleted.
  - Gkountouras source confirmed as arXiv:2410.19923 (not only OpenReview y9A2TpaGsE);
    Table 2 accuracy numbers verified: 0.758 CWM vs 0.005 BLM at 8-step GridWorld inference.
  - Pearl 2024 quotes now sourced precisely from CausalLens fireside chat (Acalytica/causalai.causalens.com);
    direct-quote format used in §formalism overview.
  - Bryant open questions (#5 LM for-itself machines, #6 deconstruction as practice) noted in
    edit-language section as informing future simulator design; not in scope for this brief.
  - `legibility_overhead` and `coordination_yield_index` appear as transition-mechanism proxies
    in Wave 0 findings but are NOT formally defined state variables with type/range. The pilot
    used `legibility_overhead` as a Wave 0 variable name — notes/wave0-state-vars.md flagged
    this. In findings.md, FSCL→legibility_overhead mapping is described as "correlates with
    elevated legibility_overhead" (a transitional proxy), not an equivalence.
