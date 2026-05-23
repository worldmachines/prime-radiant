# STATUS — bryant-onto-cartography (restarted v2)

status: DONE

files_changed:
  - research/01-ontology/bryant-onto-cartography/findings.md
  - research/01-ontology/bryant-onto-cartography/STATUS.md
  - research/01-ontology/bryant-onto-cartography/notes/plan.md
  - research/01-ontology/bryant-onto-cartography/notes/pilot-findings-notes.md
  - research/01-ontology/bryant-onto-cartography/notes/wave0-required-fields.md
  - research/01-ontology/bryant-onto-cartography/notes/matiswiki-notes.md
  - research/01-ontology/bryant-onto-cartography/notes/bryant-onto-cartography-book.md
  - research/01-ontology/bryant-onto-cartography/notes/larval-subjects-notes.md
  - research/01-ontology/bryant-onto-cartography/schema.py    # DELETED

word_count_findings: 3752
notes_files_count: 6
sub_subagents_spawned: 2

methodology_applied:
  delegated_long_reading: PASS    # used Agent tool for *Onto-Cartography* book (full PDF, Ch.1,6,7,8) and Larval Subjects + NDPR
  wrote_notes_to_files: PASS      # 6 notes files written before composing findings.md
  composed_findings_from_notes: PASS    # findings.md composed by re-reading all notes files
  no_runnable_code: PASS          # schema.py deleted; zero .py / .ts files in folder
  web_search_used: PASS           # Larval Subjects sub-subagent fetched 6 blog URLs + NDPR review
  pilot_findings_read_and_refined: PASS   # pilot findings.md + STATUS.md + schema.py all read; decisions carried forward with refinements

self_pass_fail:
  structure: PASS                  # all required headings present: Schema, Worked Example, Typology↔WM mapping, Pre-1800, Map Types, Edit-Language, Open Questions, Source Index
  operational_handles: PASS        # every field has type + unit/range + allowed values; enums exhaustively listed
  worked_example_complete: PASS    # Venice 1500: Venice (Place), Arsenale (Machine), Venice-Constantinople (Path), Venice-Alexandria (Path) — all fields as markdown tables; state variables as sub-tables
  citations_inline: PASS           # Bryant page refs throughout (p.6, p.38, p.114, p.143, p.144, p.158, p.197-211, p.257-267, etc.)
  world_machines_lens: PASS        # Dawn/Day/Dusk ↔ rogue/bright/dim + plasticity mapping table; bracketing = reroute_path
  wave0_required_fields_present: PASS    # regime, pace_layer, machine_lifespan all on Machine schema; all 8 MM + 8 DM + 7 LM state variables listed with canonical names, types, ranges
  word_budget: PASS                # 3752 ≤ 4500

overall: PASS

blockers: none

notes: |
  REFINEMENTS OVER PILOT:
  - Venice 1500 worked example converted from prose paragraphs to full markdown tables (every field of every object).
  - schema.py content extracted into markdown tables; schema.py deleted.
  - findings.md now stands alone without reference to schema.py.
  - `regime` replaces `cynefin_regime` as canonical field name (per Wave 0 spec); reconciled in architectural decisions section.
  - `machine_lifespan` field added to Machine base (Wave 0 required field; absent from pilot schema).
  - All 23 Wave 0 state variables (8 MM + 8 DM + 7 LM) enumerated in StateVariable repertoire with canonical names, types, ranges, and canon_flag annotations.
  - `class_agency_delta` corrected from pilot's `class_agency_ratio` (pilot used wrong field name).
  - Gravitational typology (dark/bright/dim/satellite/black_hole/rogue) cited with page refs (Ch.7 pp.197-211) throughout.
  - Heavy/light distinction: confirmed NOT present as explicit technical terms in Bryant's text (both sub-subagents searched extensively; book sub-subagent confirmed absence). Handled as inferential reading from gravitational typology; noted in architectural decisions.
  - Place as explicit ontological category: confirmed NOT a formal Bryant definition (no "chora"/"topos" definition at Ch.8 p.233 as pilot assumed). Correctly defined as stable topological field produced by machine-couplings at a location, itself a machine-assemblage. Pilot decision (Place IS Machine) preserved and strengthened.
  - Path definition: "densities and fluid vectors" paraphrase in pilot was inaccurate. Actual Bryant quote (p.143): "Space is conceived of as a network of paths between machines or nodes produced by machines." Corrected.
  - Bryant's *Democracy of Objects* not read in this run (time/budget constraint); substrate ontology referenced via matiswiki secondaries. Wave 5 (network/info layer) should read it for the virtual/local distinction before finalizing incorporeal machine handling.

primary_sources_used:
  - Bryant, Onto-Cartography (Edinburgh UP 2014): full PDF; Ch.1 (pp.1-36), Ch.2 (pp.37-74), Ch.6 (pp.140-183), Ch.7 (pp.184-232), Ch.8 (pp.233-286)
  - Larval Subjects blog: "Five Types of Objects" (2012-06-17); "The Gravity of Things" (2011-09-19); "Rogue Objects" (2011-05-25); "Onto-Cartography" (2013-01-13); "The Idea of Onto-Cartography" (2015-06-16); "The Topology of Historical Time" (2016-03-09)
  - NDPR: Bannon, Bryan E. "Review of Onto-Cartography." Notre Dame Philosophical Reviews, 2015.
  - matiswiki: onto-cartography.md, bryant-machine-concept.md, bryant-object-typology.md, bryant-gravity-as-power.md, bryant-topology-of-worlds.md, bryant-pluralism-of-worlds.md, limits-of-mapping-bryant.md
  - Wave 0 findings.md: all 23 state variables + required schema fields

architectural_decisions_resolved:
  - Place IS Machine subclass (not separate table): flat ontology; severable-vs-tight-relations is the functional distinction, not an ontological kind
  - Path IS Machine subclass (not edge): Bryant p.143 literal; hyperedge via source_id + target_id
  - gravitational_type: relational/cached annotation, never set independently; recomputed after topology edits
  - symbiotic/parasitic: RelationType enum on Path (not a separate Relation object)
  - gravity/power slot: gravitational_weight float on Path + gravitational_type enum on Machine
  - heavy/light: NOT a schema field; inferential from gravitational topology; query over gravitational_weight distribution
  - regime (not cynefin_regime): canonical Wave 0 field name adopted
