# STATUS — cross-era-coupling-typology (Wave 6)

status: DONE

files_changed:
  - research/01-ontology/cross-era-coupling-typology/findings.md
  - research/01-ontology/cross-era-coupling-typology/STATUS.md
  - research/01-ontology/cross-era-coupling-typology/notes/plan.md
  - research/01-ontology/cross-era-coupling-typology/notes/wave0-anchor.md
  - research/01-ontology/cross-era-coupling-typology/notes/bryant-path-typology.md
  - research/01-ontology/cross-era-coupling-typology/notes/delanda-adapted-inheritance.md
  - research/01-ontology/cross-era-coupling-typology/notes/latour-translation-betrayal.md
  - research/01-ontology/cross-era-coupling-typology/notes/geels-pathway-extension.md
  - research/01-ontology/cross-era-coupling-typology/notes/cdwa-arrighi-zombie.md
  - research/01-ontology/cross-era-coupling-typology/notes/castells-flow-crossera.md
  - research/01-ontology/cross-era-coupling-typology/notes/matiswiki-world-machines.md
  - research/01-ontology/cross-era-coupling-typology/notes/arrighi-zombie-hegemony.md
  - research/01-ontology/cross-era-coupling-typology/notes/stiegler-tertiary-retention.md
  - research/01-ontology/cross-era-coupling-typology/notes/delanda-platform-infrastructure.md

word_count_findings: 3999
notes_files_count: 12
sub_subagents_spawned: 3

methodology_applied:
  delegated_long_reading: PASS   # Arrighi, Stiegler, DeLanda/platform-infrastructure delegated to 3 sub-subagents
  wrote_notes_to_files: PASS     # 12 notes files on disk before composing findings.md
  composed_findings_from_notes: PASS  # findings.md composed by reading notes/ files, not from context memory
  no_runnable_code: PASS         # zero .py/.ts files; schema fragment is markdown tables only
  web_search_used: PASS          # all 3 sub-subagents used WebSearch/WebFetch aggressively
  read_reframe_docs: PASS        # WHAT_THIS_IS.md + RESEARCH_AUDIT_BRIEF.md both read before brief.md

self_pass_fail:
  structure: PASS                        # 7 sections + source index; follows brief.md Output Structure exactly
  operational_handles: PASS              # validated enum (6 kinds) + observable signals + distinguishing tests on every kind
  worked_examples: PASS                  # 3 substrate_jump examples (music/banking/communication); 5 LM card stubs each with ≥2 cross-era couplings
  citations_inline: PASS                 # all claims cited inline with (author, work, year, page/section)
  world_machines_lens: PASS              # cross-era couplings are the document's explicit subject; [CANON]/[EXTRAP] flags applied
  word_budget: PASS                      # 3999 words (target 3500, ceiling 4000)
  wave0_variable_names_canonical: PASS   # zombie_persistence_index, capture_resistance_index, heretic_density, delanda_coding, delanda_territorialization, purification_index — all Wave 0/Wave 2 canonical names used

overall: PASS

blockers: none

notes: >
  1. Added sublimation_coupling as a 6th coupling kind (Bryant "brackets rather than subverts"; Rao canon). Brief explicitly
     listed it as a plausible addition. Grounded in Wave 0 + Bryant findings. Recommended for inclusion in enum.

  2. mutualistic_coupling (where both sides reinforce each other) deferred — no strong historical examples surfaced.
     Recommend Wave 7 revisit if LM Day machines become more empirically visible.

  3. All 5 LM card stubs and their coupling declarations are [EXTRAP]. The coupling kinds themselves are grounded in
     MM→DM historical evidence; the LM projections follow from the coupling typology logic but are not Rao canon.

  4. The directionality convention for cross_era_couplings (declare on both machines or one?) is flagged as an open
     question in §7 and requires pinning before schema.py is written.

  5. word_count=3999 is at the hard ceiling. Any additions require equivalent cuts.

  6. Source access: Arrighi LTC + Beijing, Stiegler T&T, DeLanda ATY — all accessed via sub-subagent web search
     (secondary summaries), not direct book text. Page references may be approximate. Flagged [FROM-WEB] inline.

  7. Primary Bratton source (*The Stack*, 2016) accessed via Wikipedia + MIT Press publisher page + secondary commentary —
     no full text access. Core six-layer framework is well-established in secondary sources.
