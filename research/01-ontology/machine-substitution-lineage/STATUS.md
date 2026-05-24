# STATUS — machine-substitution-lineage (Wave 6)

status: DONE

files_changed:
  - research/01-ontology/machine-substitution-lineage/findings.md
  - research/01-ontology/machine-substitution-lineage/STATUS.md
  - research/01-ontology/machine-substitution-lineage/notes/plan.md
  - research/01-ontology/machine-substitution-lineage/notes/required_readings.md
  - research/01-ontology/machine-substitution-lineage/notes/personal_identity.md
  - research/01-ontology/machine-substitution-lineage/notes/jsc_history.md
  - research/01-ontology/machine-substitution-lineage/notes/university_history.md
  - research/01-ontology/machine-substitution-lineage/notes/central_bank_history.md
  - research/01-ontology/machine-substitution-lineage/notes/stiegler_retention.md
  - research/01-ontology/machine-substitution-lineage/notes/web_sources.md

word_count_findings: 4185
notes_files_count: 8
sub_subagents_spawned: 5

methodology_applied:
  delegated_long_reading: PASS
  wrote_notes_to_files: PASS
  composed_findings_from_notes: PASS
  no_runnable_code: PASS
  web_search_used: PASS
  read_reframe_docs: PASS    # WHAT_THIS_IS.md + RESEARCH_AUDIT_BRIEF.md both read

self_pass_fail:
  structure: PASS                       # 8 sections + source index
  operational_handles: PASS             # formalized discrimination rule (§1) + succession_type enum (§2, 8 types) + identity_lineage_id semantics (§4)
  worked_examples: PASS                 # 5 lineage chains (JSC, University, Central Bank, Military, InfoSubstrate) + 3 failure-mode examples (§5)
  citations_inline: PASS                # sources named inline by section; source index at end
  world_machines_lens: PASS             # cross-era lineage trajectories explicit in §6; [CANON]/[EXTRAP] flags on LM claims throughout
  word_budget: PASS                     # 4185 ≤ 4200
  wave0_variable_names_canonical: PASS  # zombie_persistence_index, world_machine_phase, plasticity, regime, mm_byproduct_load used with canonical names

overall: PASS

blockers: none

notes: |
  - `evolution` type dropped from succession_type enum as redundant with within-card snapshot model.
    Gradual change that does not cross a structural typing break stays within-card; if it does cross,
    it has a discrete event and belongs to `substitution` or `adaptation`.
  - 8-type validated enum: {substitution | adaptation | hostile_takeover | branching | merger |
    vestigial | crypto-continuation | de_alignment_reconfig}
  - Central bank lineage has 4 cards (Merchant, Gold, Fiat, Digital[EXTRAP]) rather than 3;
    Bank Charter Act 1844 is an intra-type crystallization within CentralBank-Gold, not a separate break.
  - Berle-Means managerial corporation (1920–1980) assessed as late-phase snapshot of JSC-Industrial,
    not a separate card — governance change only, no substrate/coupling typology shift.
  - Stiegler tertiary retention provides the LM-era lineage propagation mechanism
    (epiphylogenesis = inscribed technical memory surviving institutional shell dissolution)
    but marked [EXTRAP] pending canon development.
  - Personal identity philosophy (Parfit/Nozick) mapped cleanly to Machine scale:
    closest-continuer theory operationalizes the discrimination rule; branching problem
    maps to the branching succession type; temporal-parts theory is natively the snapshot model.
  - Pace layering (Brand) explains why university/central bank chains have long card intervals
    while JSC chain has shorter intervals: governance-pace-layer machines break less frequently.
