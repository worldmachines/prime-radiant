# STATUS — pearl-causal-dag

status: DONE

files_changed:
  - research/02-causal-substrate/pearl-causal-dag/findings.md
  - research/02-causal-substrate/pearl-causal-dag/dag.py
  - research/02-causal-substrate/pearl-causal-dag/STATUS.md

word_count: 3649

artifact_runs_clean: PASS
  # python -c "import dag; print(dag.__all__)" → clean output
  # python dag.py → Turchin demo: 20 nodes, 35 edges, Is DAG: True
  # do() test: parents of intervened node = [] (all severed) ✓
  # is_valid_edit(existing edge): True; is_valid_edit(nonexistent node): False ✓

turchin_unroll_complete: PASS
  # Explicit edges at t=0,25,50,75,100 yr named in findings.md §DAG-vs-cycle
  # Adjacency form provided (sorted, machine-readable)
  # Feedback closing edge INST_t75 → POP_t100 demonstrated as forward edge
  # Verified by dag.py demo: [('INST_t0','POP_t25'),('INST_t25','POP_t50'),
  #                            ('INST_t50','POP_t75'),('INST_t75','POP_t100')]

intervention_example_complete: PASS
  # do(fiat_progress_credibility_t25 = 0.0) traced for DM and LM effects
  # do(print_titles_per_capita_t1450 = 0.001) traced to 2025 across table
  # d-separation argument made explicit

self_pass_fail:
  structure: PASS
    # All 7 sections present in correct order per brief spec
  operational_handles: PASS
    # All 8 required API methods present in dag.py with 4+ line docstrings
    # Identifiability checks: merge_nodes (no-common-children), split_node (partition_parents)
    # Acyclicity checks: add_edge, add_node, time_unroll
    # do() returns mutilated copy, is_valid_edit() non-destructive predicate
  worked_examples: PASS
    # Turchin secular cycle: POP/EOVR/FSCL/INST at t=0,25,50,75,100 in findings.md
    # Counterfactual: printing press stays in Mainz (print_titles_per_capita_t1450=0.001)
    # Table: 8-row counterfactual trace from 1475 to 2025 CE
  citations_inline: PASS
    # Pearl 2009, Pearl & Mackenzie 2018, CausalLens interview Aug 2024 (direct quotes)
    # Gkountouras et al. 2024 (read in full, 150× planning result cited)
    # Zecevic et al. 2023 + EMNLP 2024 follow-up
    # Wave 0 findings (state variables referenced by exact field names)
    # Turchin, Geels, Meadows (for cycle reconciliation generalization)
  world_machines_lens: PASS
    # do(MM_active = 0) encoded as do(fiat_progress_credibility_t25 = 0.0)
    # DM_active_t50 structural equation spelled out with MM-suppression term
    # LM_active effects traced through generative_ai_integration_fraction chain
    # MM/DM/LM all appear in dag.py node metadata (machine_era field)
  word_budget: PASS
    # 3649 words (ceiling 4200)
  bryant_handles_used: PARTIAL
    # Bryant field names (machine, place, path, throughput) used as node_type
    # in dag.py (add_node signature and StructuralCausalModel docstring)
    # NOTE: Bryant Wave 1 findings.md not yet available at write time;
    # used Bryant brief for field names. When bryant-onto-cartography/findings.md
    # ships, the dag.py node_type enum should be validated against it.
  wave0_variables_referenced: PASS
    # excess_complexity_index → EOVR in Turchin worked example
    # legibility_overhead → FSCL mapping
    # fiat_progress_credibility → INST inverse mapping
    # heretic_density, print_titles_per_capita, legibility_coverage,
    # class_agency_ratio, DM_active, generative_ai_integration_fraction,
    # capture_resistance_rate all used explicitly in intervention table

overall: PASS

blockers: none

notes: |
  - dag.py uses pure stdlib (no networkx) to guarantee importability. For
    production, swap _SimpleGraph for nx.DiGraph and wire do() into
    dowhy.CausalModel for the Identify/Estimate/Refute steps per §Library Choice.
  - The time_unroll() feedback_edges parameter accepts edges NOT present in the
    synchronic SCM (the caller deliberately omits them to avoid triggering the
    synchronic acyclicity check). This is documented in the function docstring.
  - Pearl 2024-26 quotes sourced from CausalLens/causaLens fireside interview
    (Aug 2024, causalai.causalens.com) via WebFetch. Molak interview and
    CausalBandits Ep 21 transcript not directly accessible; positions confirmed
    consistent via search results.
  - Geels and Meadows cycle reconciliation (YES/YES) argued in ≤200 words each
    per brief spec, inline in §DAG-vs-cycle reconciliation.
  - Bryant Wave 1 findings.md is parallel work. Coordinate: when it ships,
    validate dag.py node_type values against the pinned Bryant schema.
