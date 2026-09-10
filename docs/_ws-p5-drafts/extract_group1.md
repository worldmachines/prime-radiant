# Group 1 (Wave 0 core + firing predicates) — banked key facts
W0 = research/00-world-machines-eras/findings.md (state vars §lines 55-158; transitions lines 162-207). WV = research/02-causal-substrate/pearl-causal-dag/notes/wave0-state-vars.md. OQ = phase-0-DONE-schema/outputs/notes/oq-6-2-firing-predicate-definitions.md. S10 = phase-0-DONE-schema/outputs/schema_v0.1.md §10 (lines 511-560).
W0 line 51: "Ranges are expected trajectories, not hard constraints." W0 never states normalisation; log/Shannon/ordinal come from S10.
legibility_coverage W0 57-60 (Velitchkov; Scott) fraction pop/territory under standardized state measurement; 0.05 (1200) -> 0.95 (1900); MM Day.
cadastral_coverage W0 62-64 (Scott 1998) fraction of LAND AREA under registry; 0.05->0.95; DM 0.90+; LM <0.70 by 2200.
print_titles_per_capita W0 66-68 (Rao MM I) titles/1000 ppl/yr; open; S10 log normalize; anchors 0.0001(1200) 0.01(1450) 0.2(1600) 5(1800) 50(1900); PD turn-on ~0.1.
fiat_progress_credibility W0 70-72 (Rao DM II) fraction of elite discourse with shared teleological narrative; 0.10(1200) peak 0.85(1800-1950) 0.20(2000) 0.05(2025); M4 fires <0.30; thresholds 0.60/0.30/0.20/0.15 mechanism-specific.
mm_byproduct_load W0 78-80 (Rao MM III) ORDINAL ENUM {low,moderate,high,critical}; composite excess agency+info+scale; critical 1850-2025; M1 fires at critical AND narrative_coherence<0.35.
narrative_coherence W0 82-84; fraction; peak 0.75 (1700-1850) -> 0.15 (2025); thresholds <0.35 (M1), <0.25 sustained 50yr (M3), <0.15 Gramsci gap.
excess_complexity_index W0 86-88 (Rao MM III) COUNT of distinct actor types unnarratable in one frame; ~4(1200) ~50(1900) ~1000s(2000); S10 log normalize; FNG >100, POM >500.
pluralism_index W0 94-96 (Rao DM I) Shannon entropy in BITS; 0.5(1600) 1.5(1900) explosive post-2000; DM->LM M1 fires >3.5 bits AND mutual_intelligibility<0.30.
argument_of_progress_adoption W0 98-100 (Rao DM II) fraction of discourse in AoP mode; 0.02(1650) 0.10(1800) 0.35(2000) 0.65(2025); M4 >0.20; DM->LM ~0.80+.
push_fragmentation_count W0 102-104 (pull-vs-push; Rao DM I) COUNT of independent innovation centers without shared telos; MM Day 5-20, DM Dawn 20-200, DM Day 200-2000; S10 log normalize; POM >1000.
ontological_doubt_prevalence W0 106-108 (Rao DM II) fraction of elite actors without premature commitment; DM Dawn 0.05, DM Day 0.10->0.45.
zombie_persistence_index W0 110-112 (Rao DM I) fraction of institutional energy maintaining MM forms in DM Day; 0.99 at 2000 declining; POM >0.60 fires; measured on MM cards.
plasticity_demand W0 114-116 (Rao DM I; Malabou) required rate of identity-form change per individual per lifetime, "normalized" but UNBOUNDED: 0.1(1600) 1.0(2000) 3.0(2026); DM->LM M2 fires >3.5 sustained 25yr; S10 log normalize.
heretic_density W0 118-120 (Rao DM II) fraction of high-status actors oriented to Dawn machine; 0.001(1650) 0.01(1780) 0.10(2000); M2 fires >0.05 AND divergence_index>0.20; era-relative.
capture_resistance_index W0 132-134 (Rao Engineering Liveness) [CANON] fraction of active agents resisting extrinsic instrumentalization; MM 0.02, DM 0.10-0.25, LM 0.50+; M3 rising above 0.15.
generative_ai_soc_proximity W0 136-138 proximity of GenAI to SOC threshold; 2020 0.10, 2025 0.25; M3 fires >0.70.
new_nature_density W0 140-142 count per sector of tech-mediated near-natural-law regulatory systems, "normalized index"; ~1 at 2000; no threshold.
liveness_temporal_coupling W0 144-146 degree of bidirectional time/memory coupling; MM 0.30-0.50, DM 0.20, LM 0.70-0.90 (non-monotonic).
rewilding_fraction W0 148-150 fraction of civilizational surface where liveness-death entanglement permitted; MM 0.05, DM 0.10-0.20, LM 0.30+; M4 signal >0.20; proxy = decommission budget share; "surface" undefined.
self_organized_criticality_proximity W0 152-154 [EXTRAP] proximity to SOC in key tech stacks; M3 signal >=0.70 in multiple stacks; Bak not named in W0.
divergence_index: named W0 173 (M2 fires heretic>0.05 AND divergence>0.20); defined OQ 11-30: fraction of formations organized around non-pluralist mutual exit; kinetic component; formula (1-fpc)*aop*normalize(d pluralism/dt); anchors 0.02(1500) 0.10(1900) 0.20(2000) 0.35-0.45(2026); [CANON-extension].
mutual_intelligibility: named W0 195 as prose "inter-group mutual intelligibility"; snake_case coined OQ 34-59 (Gooskens analogy; Castells); probability a random pair of formations recovers >=70% of propositions in 5-min exchange; fires <0.30; anchors 0.85(1700) 0.70(1950) 0.55(2000) 0.30(2026); [EXTRAP]; mean(corpus_overlap, cross_citation_rate, frame_prediction_accuracy).
legibility_overhead: named W0 168 (M1 signal: crosses coordination_yield_index); defined OQ 63-85: fraction of admin throughput consumed producing legibility; formula (legibility_coverage*purification_index)/marginal_benefit_of_complexity; [0,1] cap (OQ suggests [0,2]); anchors 0.15(1900) 0.30(2000) 0.40-0.50(2026); FSCL alias (Pearl l.58).
coordination_yield_index: named W0 168; defined OQ 89-112: coordinated output per unit coordination cost, normalized to era peak; formula normalize(narrative_coherence/legibility_overhead); anchors 0.85(1850) 0.65(1950) 0.35(2000) 0.20-0.25(2026); MM [CANON-extension], DM [EXTRAP]; circular with legibility_overhead.
