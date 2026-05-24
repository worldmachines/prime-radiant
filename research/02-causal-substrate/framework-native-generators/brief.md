# Brief — Framework-Native Generators for Cross-Era Machine Prediction

**Wave**: 6 (post-reframe). **Category**: 02-causal-substrate. **Status**: open.

## Why this brief exists

Per the cross-era prediction audit (the supervisor's audit findings, summarized in `RESEARCH_AUDIT_BRIEF.md` §0–§1 and supplemented below), the 23 merged research findings contain rich **filters** (Ritchey `is_consistent`, Pearl identifiability, Smil conservation, Bryant axioms), **triggers** (Wave 0 transition mechanisms, Perez TP probabilities, Geels pathway detectors), and **deformation trajectories** (DeLanda T/C drift, Castells RVSI rise, Wave 0 archetype-shift table).

What is **missing** is a **generator function** of the form:

```
next_era_machine_candidates(prior_machine: MachineCard, target_era: Era) -> list[CandidateMachine]
```

Without this, `RESEARCH_AUDIT_BRIEF.md` §6.4's headline task (a) — "generate new card stubs" — has no causal kernel. The LLM has filters and triggers but nothing to imitate as a generative procedure.

The Rao world-machine framework, however, **does** have a native theory of cross-era succession that the previous research phase didn't operationalize because the Venice spike didn't need it. Three candidate generators are visible in the framework:

1. **Heretic-finder.** Day-Machine heretics become Dawn-Machine founders (Spinoza inside the 1660 Dutch Republic → DM founding pattern; Hume & Smith inside 1740s British Empire → DM founding patterns). Wave 0 operationalizes this as `heretic_density`. Geels's findings operationalize the LM-lock-in threshold (`heretic_density > 0.20`). Nobody has written the generative function that ENUMERATES candidate heretic sub-machines within a Day-Machine card and identifies which are commits to the next Dawn.

2. **Bug→feature inverter.** MM treated variety/plurality as bug (to standardize away); DM treats variety as native feature. MM's three hidden byproducts (excess agency / excess information / excess scale) became the DM's natural operating environment. The pattern: identify a Day-Machine's structural byproducts (currently treated as bugs/contradictions), predict which become the Dawn-Machine's native features. Wave 0 has `mm_byproduct_load` operationalized; nothing operationalizes the inversion.

3. **Machine-space adjacency (Hidalgo lift).** Hidalgo's `can_produce_next(polity, product, year)` predicate computes density ω over the product space and returns feasibility + reasons. This is the only true generator function in the corpus, but at the polity-product level, within-paradigm. Lifting it to the **machine-machine adjacency** level (compute density over machine-couplings space, return next-machine candidates) is the structural template for cross-era prediction.

Your job is to **operationalize all three as candidate generator predicates**, identify which fits which prediction sub-task, and recommend a composite generator policy.

This is the most load-bearing brief in Wave 6.

## What you're producing

1. **Heretic-finder generator.**
   - Signature: `find_heretic_sub_machines(day_machine_card, observation_year) -> list[HereticCandidate]` where each `HereticCandidate = {parent_machine_card_id, sub_machine_description, dawn_machine_target, evidence_of_heresy, confidence}`.
   - Pseudocode (markdown / adjacency-list — NOT runnable Python).
   - Heresy operational definition: an actor / sub-process / institution operating under Dawn-Machine logic while nominally inside a Day-Machine institution; cost-to-survival low enough to persist; not punished by Day-Machine enforcement; intellectually oriented toward the next-era optimization (variety for DM-heretics inside MM; capture-resistance for LM-heretics inside DM).
   - Worked example: Spinoza inside 1660 Dutch Republic. Show the predicate's inputs (Dutch Republic 1660 card state), the heretic candidate's structural fingerprint, why Spinoza qualifies (Wave 0 `heretic_density` trajectory), what DM-pattern he commits to.
   - Forward-application worked example: candidate LM-heretics inside contemporary DM-Day machines (≥3 candidates — e.g., open-source ecosystem inside DM-platform; useless-machine art inside DM attention-economy; permacomputing / low-tech-magazine inside DM-cloud).
   - Training-data structure: what (Day-Machine, heretic-sub-machine, Dawn-Machine-emergence) triples form the supervision signal. List ≥5 historical training triples (Spinoza→DM; Hume+Smith→DM; Linux→???; etc.).
   - Failure modes: when does a heretic-pattern misfire? (E.g., a Day-Machine internal reformist who looks heretical but reinforces Day-Machine; a true heretic whose Dawn-Machine never materializes.)

2. **Bug→feature inverter generator.**
   - Signature: `predict_dawn_features_from_day_bugs(day_machine_card, observation_year) -> list[FeatureCandidate]` where each `FeatureCandidate = {day_bug_description, day_bug_machine_id, predicted_dawn_feature, mechanism_of_inversion, confidence}`.
   - Pseudocode.
   - Inversion-mechanism enumeration: (a) **load-becomes-feature** (variety overload → variety as native), (b) **byproduct-becomes-substrate** (excess information → DM data-substrate), (c) **failure-becomes-affordance** (Fiat Progress fails → Argument of Progress becomes available), (d) **enforcement-becomes-protocol** (capture mechanisms become explicit and contestable).
   - Worked example: MM's `excess_complexity_index` bug (Wave 0) → DM's `pluralism_index` feature. Identify the inversion mechanism (load-becomes-feature). Trace the historical timing.
   - Worked example: MM's `narrative_coherence` decline → DM's `ontological_doubt_prevalence` feature. Identify mechanism (failure-becomes-affordance).
   - Forward-application worked example: ≥3 current DM bugs that may become LM features (e.g., DM's `plasticity_demand` overload → LM's `capture_resistance` as protocol; DM's `push_fragmentation_count` chaos → LM's self-organized-criticality as substrate).
   - Training-data structure: (Day-Machine-bug, Dawn-Machine-feature, inversion-mechanism) triples; list ≥5 historical training triples.
   - Failure modes: when is a current bug NOT a precursor feature? (E.g., it's a within-Day-Machine pathology that gets fixed within Day-Machine logic — not an indicator of the next era at all.)

3. **Machine-space adjacency (Hidalgo lift).**
   - Signature: `machine_adjacent_candidates(seed_machine_card, target_era, threshold_theta) -> list[AdjacentMachine]`.
   - Construct the machine-machine adjacency analog of Hidalgo's product-product φ matrix. Two machines are "adjacent" if they share input categories, output categories, or coupling-typology features above some threshold. Density ω is the weighted count of seed-card's existing-couplings that point at the candidate's coupling-set.
   - Pseudocode (NOT runnable Python).
   - Worked example: lift Hidalgo's Vietnam-2010-semiconductors example to the machine level — given AWS 2015 as seed, what are the adjacent LM candidates? Show density ω calculation in prose.
   - How to assemble the adjacency matrix in practice: enumerate the couplings field of every card, build the bipartite (machine × coupling-feature) graph, compute proximity φ over coupling-features.
   - Within-era vs cross-era handling: when computing adjacency to candidate Dawn-Machines, you need to use *expected* couplings (not yet observed), which requires either the heretic-finder or bug→feature generators to seed candidates. Make this dependency explicit.
   - Failure modes: cold-start problem (no LM cards yet to compute adjacency to); sparsity problem (cross-era couplings under-counted in current corpus).

4. **Composite generator policy.**
   - When to use which generator? Match to `RESEARCH_AUDIT_BRIEF.md` §6.4 task taxonomy:
     - Task (a) generate stubs → heretic-finder primary, bug→feature secondary, adjacency for ranking
     - Task (b) score plausibility → adjacency primary (density ω = plausibility), heretic + bug→feature as positive priors
     - Task (c) classify era/phase → bug→feature for `parent_machine` inference; adjacency for phase inference
     - Task (d) predict transition timing → orthogonal; use Wave 0 + Geels triggers, not these generators
   - Pseudocode for the composite policy.
   - Plausible interactions: heretic-finder generates raw candidates → bug→feature filters for plausibility against current Day-Machine bug-set → adjacency ranks against existing machine corpus.
   - Confidence calibration: each generator emits a confidence; how does the composite combine them?

5. **Falsifiability sketch.**
   - Cross-era prediction task: train on MM cards through 1900, predict DM emergences of 2000–2025, check against reality (per `WHAT_THIS_IS.md`). What does each generator's hit-rate look like on this backtest? What's the expected null-baseline?
   - Concrete proposed backtest items: ≥3 known DM emergences (Linux, Wikipedia, AWS) — for each, which generator should have predicted them, and from what MM-card seed? Sketch the supervision pair.

6. **Hookup to existing findings.**
   - Wave 0 `heretic_density` and 9 transition mechanisms
   - Geels LM-landscape-sensor + niche emergence
   - Perez TEP phase-substitution
   - Hidalgo `can_produce_next` + Product Space evolution test (this is the direct template)
   - Castells RVSI (DM Day turn-on as inversion-mechanism observable)
   - Latour `translation_event` (heretic translates Day-Machine logic into Dawn-Machine form)
   - DeLanda territorialization/coding (bug-as-coding-overload → feature-as-decoding-affordance)
   - Brander 7-stage pipeline Stage 5 ("LLM edit agent proposes graph edits") — these generators inhabit Stage 5

## Output structure (follow exactly)

```
## 1. Heretic-finder generator
   [signature, pseudocode, heresy operational definition, worked Spinoza example,
    forward-application LM-heretics, training-data triples, failure modes]

## 2. Bug→feature inverter generator
   [signature, pseudocode, inversion-mechanism enumeration, ≥2 historical worked examples,
    forward-application DM-bug→LM-feature examples, training-data triples, failure modes]

## 3. Machine-space adjacency (Hidalgo lift)
   [signature, pseudocode, AWS→LM worked example, matrix-construction recipe,
    cross-era dependency on other generators, failure modes]

## 4. Composite generator policy
   [task-taxonomy mapping, composite pseudocode, generator-confidence calibration]

## 5. Falsifiability sketch
   [MM-through-1900 → DM-2000-2025 backtest design, ≥3 known DM emergences as supervision pairs]

## 6. Composition with existing findings
   [Wave 0, Geels, Perez, Hidalgo, Castells, Latour, DeLanda, Brander]

## 7. Failure modes and open questions
   [where the generators are fragile or fail; what corpus extensions would help]

## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 4500 words. Hard ceiling 5000.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` (the reframe; §6.4 task taxonomy; §1 cross-era-prediction primary capability)
- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` (structural prediction; the falsifiability test design)
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` (Wave 0 — `heretic_density`, 5 MM→DM mechanisms, 4 DM→LM mechanisms, MM byproducts)
- `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/hidalgo-economic-complexity/findings.md` (`can_produce_next` predicate — your direct template; product-space adjacency)
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` (LM landscape sensor; niche emergence; `transition_pathway`)
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` (TEP phase-substitution; `tep_phase_to_wm_transition_probability` lookup)
- `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` (RVSI; DM Day turn-on observable)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md` (`translation_event`)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` (territorialization-decoding)
- `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/brander-deep-future/findings.md` (7-stage pipeline; Stage 5 LLM edit agent)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/modernity-machine.md` (MM byproducts; six relationships; Hume+Smith as DM-heretics-inside-MM)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/divergence-machine.md` (Spinoza as DM "first commits"; argument-of-progress as DM feature; plasticity demand)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/liveness-machine.md` ([CANON]/[EXTRAP] discipline)

**Delegate via sub-subagent:**

- **Rao essays on MM-DM-LM mechanics** — *The Modernity Machine I/II/III*, *The Divergence Machine I/II*, *Engineering Liveness* on Contraptions (Substack). Sub-subagent: web-fetches these and produces notes specifically on the heretic-mechanism, byproduct-mechanism, and any cross-era succession logic Rao names. ~1500-word notes.
- **Hume/Smith as DM-heretics-inside-MM** — historiography (Skinner, Pocock, Israel on Spinoza). Sub-subagent: ~1200-word notes on how the canonical historians characterize these figures' relationship to their host institutions.
- **Hidalgo `can_produce_next` mathematical detail** — Hidalgo & Hausmann 2009 PNAS + Hidalgo *Why Information Grows*. Sub-subagent: ~1000-word notes on the φ-matrix construction + density-ω formula + what generalizes to non-product domains.
- **Pearl on counterfactual generation** — relevant for distinguishing what an LLM-as-generator should and should not be permitted to produce (Pearl is allergic to counterfactuals without causal models). Sub-subagent: ~800-word notes from his recent interviews.

**Web search aggressively** for: contemporary literature on "institutional emergence", "novel-institutions prediction", Beinhocker's *Origin of Wealth* on economic novelty generation, Boyd & Richerson on cultural evolution as generator, anything on Hidalgo's economic complexity applied to non-trade domains, generative-AI critique on hallucination as cross-domain generation. Use WebFetch/WebSearch — not sparingly.

## Constraints

- **No runnable code.** Generator predicates as pseudocode / adjacency-list / markdown signatures.
- **Do not modify any other brief or finding.**
- **Cite inline.**
- **Use canonical Wave 0 state variable names.**
- **Mark LM claims with [CANON] / [EXTRAP]** flags inline per Wave 0 convention.

## Acceptance

Supervisor §3.5 gate applies. Structure (7 sections + source index), operational handles (3 generator predicates with signatures + pseudocode + worked examples + training-data structure for each + composite policy), worked examples (Spinoza, MM→DM bug-inversion, AWS-adjacency forward example), world-machines lens (cross-era is the whole subject), no slop.
