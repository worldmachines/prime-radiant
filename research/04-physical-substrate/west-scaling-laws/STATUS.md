# STATUS — west-scaling-laws

status: DONE

files_changed:
  - research/04-physical-substrate/west-scaling-laws/findings.md
  - research/04-physical-substrate/west-scaling-laws/STATUS.md
  - research/04-physical-substrate/west-scaling-laws/notes/plan.md
  - research/04-physical-substrate/west-scaling-laws/notes/matiswiki-west-notes.md
  - research/04-physical-substrate/west-scaling-laws/notes/bettencourt-pnas-2007.md
  - research/04-physical-substrate/west-scaling-laws/notes/bettencourt-science-2013.md
  - research/04-physical-substrate/west-scaling-laws/notes/temporal-stability-premod.md

word_count_findings: 2683
notes_files_count: 5
sub_subagents_spawned: 2

methodology_applied:
  delegated_long_reading: PASS   # PNAS 2007 + JRSI 2016 + Ortman 2014 delegated to 2 sub-subagents
  wrote_notes_to_files: PASS     # 5 notes files written before composing findings.md
  composed_findings_from_notes: PASS  # findings.md written by reading notes/, not from context memory
  no_runnable_code: PASS         # no .py/.ts files; pseudocode only in findings.md
  web_search_used: PASS          # Bettencourt 2013 Science fetched via WebFetch + pdftotext

self_pass_fail:
  structure: PASS
    # All 7 required sections present: formalism, temporal stability, pre-modern,
    # DM/LM signatures, schema decision, predicate, source index
  exponents_table_typed: PASS
    # Full per-indicator table with β values, 95% CIs, N cities, source refs
    # Both empirical (Bettencourt 2007, 2016) and theoretical (Bettencourt 2013: 5/6, 7/6)
    # Canonical cluster values (0.83, 1.0, 1.17) identified and named
  is_scaling_plausible_pseudocode: PASS
    # Signature with typed parameters; body with 5-step logic;
    # Venice 1500 worked example with Smil throughputs (30 GJ/cap, spice 500-1000 t/yr);
    # returns ScalingResult with plausible, expected, ratio, diagnostics
    # HARD FLAG triggered for Venice spice trade → explained as monopoly rent
  pre_modern_assessed: PASS
    # Ortman et al. 2015 Science Advances: Basin of Mexico 1150 BCE – 1520 CE
    # All 4 periods within theoretical range [2/3, 5/6] for area exponent
    # Socioeconomic proxies: β=1.177, 1.190 — matching modern canonical values
    # Conclusion: STRONG applicability, HIGH confidence
  temporal_stability_tested: PASS
    # Bettencourt & Lobo 2016 (European cross-section): β stable across 12 countries
    # Bettencourt et al. 2020: apparent longitudinal shifts are measurement artefacts
    # MM window (1600-2000): cross-sectional β treated as fixed primitive
  citations_inline: PASS
    # Every claim attributed to source (Bettencourt et al. 2007 Table 1 with CIs;
    # Bettencourt 2013 Fig. 1A/B with empirical β values; Ortman 2015 Tables 1-2;
    # Bettencourt & Lobo 2016 pooled EU results)
  world_machines_lens: PASS
    # MM: extremizes both β_infra (0.83) and β_socio (1.17) simultaneously
    # DM [EXTRAP]: flatter β_socio or multi-regime scaling per sub-population
    # LM [EXTRAP]: β_socio → 1.0 or below if capture-resistance breaks social-reactor logic
    # CANON/EXTRAP flags applied consistently
  bryant_handles_used: PASS
    # scaling_state block defined as StateVariable additions to Place schema
    # Uses wave_source = "wave2_west" and canon_flag conventions from Bryant findings
    # Place IS Machine confirmed; no new entity class introduced
  smil_handles_used: PASS
    # Venice 1500 worked example uses Smil's throughput values directly:
    # per-capita energy 30 GJ/yr → β=1.0 check; spice trade 500-1000 t/yr → β=1.17 check
    # Composition rule: Smil = bottom-up machine Throughputs; West = top-down aggregate check
  word_budget: PASS   # 2683 words ≤ 2800 ceiling

overall: PASS

blockers: none

notes:
  - Venice 1500 spice trade HARD FLAG is analytically correct: Venice is a structural outlier
    (Wallerstein core / monopoly entrepôt). The predicate surfaces this correctly and the
    `monopoly_premium_multiplier` recommendation handles it. Not a bug.
  - Bettencourt 2013 derivation (δ = 1/6, β = 7/6 theoretical) is the most load-bearing
    single number in findings.md — it unifies all exponents under one parameter and provides
    the first-principles basis for the scaling predicate.
  - European data from JRSI 2016 has a crucial caveat: single cross-section only, no
    longitudinal test. The temporal stability conclusion rests on the 2020 companion paper
    (Bettencourt et al. 2020) rather than the 2016 paper itself.
  - Ortman et al. citation: the paper is commonly cited as "2014" but the Science Advances
    publication is 2015 (doi:10.1126/sciadv.1400066). Both years appear in the literature;
    findings.md uses the accurate 2015 Science Advances citation.
