# On-Disk Sources — Key Facts Extracted

Date: 2026-05-25

## Wave 0 (world-machines-eras/findings.md)

Key state variables for scorecard use:
- `heretic_density`: fraction of high-status actors oriented toward Dawn Machine. Fires MM→DM when > 0.05.
- `mm_byproduct_load`: enum {low, moderate, high, critical}. Bug→feature generator fires only at high/critical.
- `fiat_progress_credibility`: fires transition mechanism 4 when < 0.30.
- `narrative_coherence`: fires mechanism 3 when < 0.25 sustained >50yr.
- `argument_of_progress_adoption`: DM variable, rises as FP collapses.
- `zombie_persistence_index`: fraction of institutional energy maintaining MM forms.
- `plasticity_demand`: required rate of identity change per lifetime; DM bug at >3.5.
- `capture_resistance_index`: LM variable [CANON].
- `rewilding_fraction`: LM variable [CANON-concept, EXTRAP-metric].
- `liveness_temporal_coupling`: LM variable [CANON-definition, EXTRAP-measurement].

DM→LM transition mechanisms (all [EXTRAP] except where noted):
- Mechanism 1: `pluralism_index > 3.5 bits` AND inter-group intelligibility < 0.30
- Mechanism 2: `plasticity_demand > 3.5` sustained >25yr (AI strips last cognitive anchor)
- Mechanism 3: `generative_ai_soc_proximity > 0.70` AND `capture_resistance_index` rising [CANON-framing]
- Mechanism 4: `rewilding_fraction > 0.20` (Gramsci Gap activates) [CANON-definition]

## Framework-Native-Generators (findings.md)

Three generators verbatim names:
1. **heretic-finder**: finds sub-machines inside Day-Machine oriented toward Dawn-Machine logic
2. **bug→feature inverter**: predicts Dawn features from Day bugs using 5 inversion mechanisms
3. **machine-space adjacency**: ranks candidates by density ω (Hidalgo lift)

Composite confidence: 40% heretic structural score + 35% adjacency density + 25% bug-coherence
TEP-phase boost: ×1.25 when `tep_phase = turning_point` AND `mm_byproduct_load = critical`

Key supervision pairs (§5):
- Linux/OSS: ω(scientific-journal, open-source) ≈ 0.55; heretic = GNU/Linux inside commercial software
- Wikipedia: ω(encyclopedia, crowd-edited reference) ≈ 0.62; bug→feature: narrative_coherence collapse → wiki-editorship
- AWS: ω(corporate-data-center, cloud-platform) ≈ 0.70; heretic = AWS team inside Amazon retail

## Cross-Era Coupling Typology (findings.md)

6 coupling kinds: zombie_dependency | adapted_inheritance | hostile_inheritance | parasitic_extraction | substrate_provision | sublimation_coupling

substrate_jump pathway (extended Geels enum):
- New card with identity_lineage_id when substrate shifts corporeal → incorporeal
- Detection: machine_type flips to incorporeal primary; input/output categories change structurally
- Key examples: vinyl→streaming (substrate_jump); retail banking→mobile banking (substrate_jump)

5 LM-Dawn card stubs (all [EXTRAP]):
- Stub 1: open-source-ecosystem-class (machine:open-source-ecosystem-class)
- Stub 2: decentralized-identity-protocol-class (machine:decentralized-identity-protocol-class)
- Stub 3: llm-inference-platform-class (machine:llm-inference-platform-class) — note: classified LM-Dawn
- Stub 4: rewilding-project-network-class (machine:rewilding-project-network-class)
- Stub 5: mutual-aid-network-scale-class (machine:mutual-aid-network-scale-class)

## Machine-Substitution-Lineage (findings.md)

8-type succession_type enum:
substitution | adaptation | hostile_takeover | branching | merger | vestigial | crypto_continuation | de_alignment_reconfig

crypto_continuation definition: "Successor is structurally continuous with predecessor but denies genealogical link."
Key example: Hume/Smith inside MM institutions while seeding DM-Dawn; open-source performing software functions while denying commercial software genealogy.

Discrimination rule: same Machine if typed schema categories (input/output categories, substrate, machine_type, coupling typology) remain identifiable across trajectory. Spawn new card when structural typing breaks.

## Geels MLP (findings.md, partial)

4 transition pathways (standard): transformation | reconfiguration | technological_substitution | de_alignment_re_alignment
+substrate_jump (Wave 6 addition)

Technological_substitution detection:
- `zombie_persistence_index > 0.60` AND `fiat_progress_credibility < 0.30`
- Niche machine `world_machine_phase = day` while incumbent has `dusk`
- Perez `tep_phase = turning_point` AND `triple_alignment_flag = True`

## Perez TEP (findings.md, partial)

TEP 5 (ICT paradigm): Irruption 1971 (Intel microprocessor), Turning Point 2001-??
TEP 6 [EXTRAP]: ~2010-2016 irruption (deep learning), ~2025-2032 Turning Point (est.)

tep_phase enum: irruption | frenzy | turning_point | synergy | maturity
Current US/global status 2026: tep5/turning_point→synergy; tep6 speculative irruption [EXTRAP]

## Tetlock Superforecasting (findings.md)

Brier score formula: BS = (f-o)² where f ∈ [0,1], o ∈ {0,1}
Per-item PASS: BS ≤ 0.16 (ensemble assigns ≥60% to correct outcome)
Overall PASS: ≥3 of 5 items at PASS

Empirical benchmarks:
- Superforecasters: Brier 0.10-0.25 (short-horizon)
- GJP superforecasters at ~1yr: ~0.14 Brier (LLM o3 equivalent)
- Accuracy degrades toward chance at ~5yr for volatile events
- Structural/institutional questions: experts remain above chance at 25yr horizons (see long-horizon-calibration.md)

## DM-MM Atlas (dm-mm-industrial-stubs/findings.md, partial)

Key MM-industrial seed cards used in scorecard:
- MM-12: bell-system-att (1876-1984, intelligent_ghost, tep4)
- MM-10: ford-motor-system (energetic_zombie, tep4)
- MM-11: general-motors-sloan (energetic_zombie, tep4)
- MM-04: german-imperial-nation-state (ennervated_necromancy, tep3)
- MM-05: bismarckian-welfare-apparatus (energetic_zombie, ongoing)

DM atlas IDs referenced in scorecard (not yet read in full — using structural descriptions):
- DM cloud/platform infrastructure (hyperscaler class)
- DM social platform (InfoSubstrate-SocialPlatform from machine-substitution-lineage §Chain 5)
- DM open-source software ecosystem
