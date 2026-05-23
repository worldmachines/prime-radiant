# STATUS — 01-ontology/bryant-onto-cartography

status: DONE

files_changed:
  - research/01-ontology/bryant-onto-cartography/findings.md
  - research/01-ontology/bryant-onto-cartography/schema.py
  - research/01-ontology/bryant-onto-cartography/STATUS.md

word_count: 2743

self_pass_fail:
  structure: PASS          # all 7 required sections present (Schema, Venice, Typology, Pre-1800, MapTypes, EditLang, OpenQ)
  schema_runs_clean: PASS  # python3 schema.py exits 0; 4 Venice objects serialize to valid JSON
  schema_completeness: PASS  # Machine(22 fields), Place(27), Path(30), Throughput(5), StateVariable(4)
  worked_example: PASS     # Venice 1500 — all 4 objects (Place, Machine, Path×2) fully populated
  wave_stubs: PASS         # secular_cycle_phase, tep_phase, geels_level present on Machine base class
  wave0_compatibility: PASS  # legibility_coverage, class_agency_ratio in Venice example; wave_source field on StateVariable
  map_types_pinned: PASS   # all 4 map types operationalized with Bryant citations (pp.259, 263, 264, 266) + query/UI spec
  world_machines_lens: PASS  # Dawn/Day/Dusk ↔ rogue/bright/dim + plasticity mapping; bracketing = reroute_path
  pre_1800: PASS           # per-substrate-type assessment with position statement; uncertainty-multiplier note
  edit_language: PASS      # 9 operations with preconditions; 5 consistency predicates
  word_budget: PASS        # 2743 ≤ 3600

overall: PASS

blockers: none

primary_sources_used:
  - Bryant, Onto-Cartography (Edinburgh UP 2014): Ch.1 (intro; machine definition p.6), Ch.6 (topology
    of space/time; paths-as-machines p.143; topological space p.144; path types p.149),
    Ch.8 (geophilosophy pp.233-262; four map types pp.257-267)
  - Larval Subjects blog: "The Gravity of Things" (2011-09-19); "Five Types of Objects" (2012-06-17);
    "Rogue Objects" (2011-05-25); "Onto-Cartography" (2013-01-13); "The Idea of Onto-Cartography"
    (2015-06-16); "The Topology of Historical Time" (2016-03-09)
  - matiswiki summaries: onto-cartography.md, bryant-machine-concept.md, bryant-object-typology.md,
    bryant-gravity-as-power.md, bryant-topology-of-worlds.md, bryant-pluralism-of-worlds.md,
    limits-of-mapping-bryant.md, the-earth-as-onto-cartographic-scale.md
  - Notre Dame Philosophical Reviews: Onto-Cartography review (Hickman / S.C. Hickman socialecologies)

architectural_decisions_resolved:
  - Place IS Machine subclass (not separate table): flat ontology; severable-vs-tight-relations
    is the functional distinction, not an ontological kind difference
  - Path IS Machine subclass (not edge): Bryant p.143 literal; hyperedge via source_id + target_id
  - gravitational_type: relational/cached annotation, never set independently; recomputed after topology edits
  - symbiotic/parasitic: RelationType enum on Path (not a separate Relation object)
  - gravity/power slot: gravitational_weight float on Path + gravitational_type enum on Machine

notes: |
  - Wave stubs (secular_cycle_phase, tep_phase, geels_level) are Optional[str] with free-text values;
    downstream agents (Waves 2-4) should impose enum constraints in their own schemas and validate
    against this base. Do not change the field types here — keep them open for now.
  - temporal_rate is illustrative in the Venice example (inputs/yr is a rough proxy for Bryant's
    temporal pluralism). A production simulator needs heterogeneous clocks; this field is the hook.
  - for-itself machines (has_interiority=True) are the schema's Liveness hook. Venice is marked
    has_interiority=True (the Doge-council system monitors and adjusts its own operations).
    The Arsenale is False. Downstream: liveness_attractor_strength (wave0 LM variable) should
    correlate with has_interiority density in an assemblage.
  - incorporeal machines lack instantiated_by tracking (open question 3 in findings.md). If Wave 6
    (network/info) finds this limiting, add List[str] field without breaking existing schema.
  - Bryant's map type naming is inconsistent across the text: Ch.8 uses "topographical" where
    the brief (and PRD) uses "cartographical." The schema uses Bryant's Ch.8 pp.257-267 terminology
    (topographical = snapshot; genetic = history; vector = trajectory; modal = intervention).
    The MapType enum is provided for query-mode annotation; it is not a required field on Machine/Path.
  - pre-1800 legibility_coverage values should carry uncertainty multiplier ≥2× for non-European
    nodes (echoing Wave 0 recommendation). Schema does not enforce this; recommend a
    StateVariable convention: name="legibility_coverage_uncertainty", value=float for those nodes.
