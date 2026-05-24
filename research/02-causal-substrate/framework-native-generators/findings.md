# Findings — Framework-Native Generators for Cross-Era Machine Prediction

**Wave**: 6 (post-reframe). **Category**: 02-causal-substrate.
**Composed from notes**: plan.md, on-disk-sources.md, rao-essays.md, enlightenment-heretics.md, hidalgo-math.md, pearl-counterfactual.md, web-searches.md

---

## 1. Heretic-Finder Generator

### Signature

```
find_heretic_sub_machines(
    day_machine_card: MachineCard,
    observation_year: int,
    min_confidence: float = 0.30
) -> list[HereticCandidate]

HereticCandidate = {
    parent_machine_card_id: str,
    sub_machine_description: str,
    dawn_machine_target: str,
    evidence_of_heresy: list[str],
    heretic_density_contribution: float,  # incremental contribution to Wave 0 heretic_density
    confidence: float [0,1]
}
```

### Pseudocode

```
function find_heretic_sub_machines(day_machine_card, observation_year, min_confidence):
    candidates ← []
    sub_machines ← day_machine_card.internal_actors + day_machine_card.sub_processes

    for sm in sub_machines:
        score ← 0.0
        # A: orientation toward next-era logic (ontological_doubt_prevalence > era baseline)
        if sm.ontological_doubt_prevalence > current_era_baseline: score += 0.25
        # B: low enforcement cost to host (jurisdictional gap exploitation)
        if sm.enforcement_cost_to_host < threshold_low: score += 0.20
        # C: alternative income not dependent on host machine
        if sm.independent_income_route EXISTS: score += 0.20
        # D: sheltered by host's factional incoherence
        if day_machine_card.fiat_progress_credibility < 0.60
           AND day_machine_card.zombie_persistence_index > 0.30: score += 0.20
        # E: refuses premature commitment to canonical resolution (Rao, DM II)
        if sm.refuses_premature_commitment_to_canon: score += 0.15

        if score >= min_confidence:
            candidates.append(build_heretic_candidate(sm, day_machine_card, score))

    # Guard: if heretic_density < 0.001 on host, too early — DM shelter not yet built
    if get_state_variable(day_machine_card, "heretic_density") < 0.001: return []

    return sorted(candidates, key=lambda c: c.confidence × c.heretic_density_contribution)
```

### Operational Definition of Heresy

A heretic sub-machine operates under Dawn-Machine logic while nominally inside a Day-Machine institution. Seven structural criteria, synthesized from Spinoza/Hume/Smith historiography (notes/enlightenment-heretics.md) and Rao (DM II):

1. **Low enforcement cost** to host: position does not trigger mandatory institutional response
2. **Jurisdictional gap exploitation**: falls between enforcement jurisdictions (church vs. civil; guild vs. market)
3. **Alternative income route** independent of primary patronage chain (trade income, commercial publishing, independent wealth)
4. **Intellectual orientation toward next-era logic**: ideas articulate principles that will be *constitutive* of the successor machine (not randomly subversive)
5. **Sheltered by factional incoherence** of host: a modernizing faction shields the heretic against orthodox faction
6. **Discretion and sequencing discipline**: publishes anonymously, posthumously, or after credentialed cover (Smith: TMS before WN)
7. **Small initial audience**: ideas propagate in capable minority before triggering mass institutional response

Rao's verbatim formula: *"non-canonicity, the bugspace of the modernity machine, is the feature space of the divergence machine"* (DM I). The heretic IS the carrier of that non-canonicity before it becomes canonical.

### Historical Worked Example — Spinoza inside Dutch Republic 1660 [CANON]

**Input**: Dutch Republic 1660 card. State:
- `fiat_progress_credibility` ≈ 0.70 (still operative but declining in Republic's commercial class)
- `heretic_density` ≈ 0.001 (DM first commits — Spinoza is the first data point)
- `narrative_coherence` ≈ 0.65 (Calvinist orthodoxy contested by regent commercial pragmatism)
- Host machine's enforcement apparatus: factionally incoherent (Calvinist vs. regent class split)

**Heretic candidate output**:
- `sub_machine_description`: "Spinoza's clandestine philosophical network in Amsterdam — naturalist ontology, secular political theory, propagated through underground Latin manuscripts and commercial lens-trade income"
- `dawn_machine_target`: "DM epistemological substrate — secular governance, materialist metaphysics, democratic theory"
- `evidence_of_heresy`: ["cherem (Jewish community excommunication 1656) not followed by Dutch state action", "lens-grinding income independent of any patron", "Latin manuscripts reach small learned minority before 1678 posthumous ban", "Dutch regent class tolerates as too commercially costly to suppress"]
- `confidence`: 0.87 (strong on all five criteria)

Rao: "In most parts of the world at the time, his tendencies of thought would have gotten him killed." Geels: `geels_level = niche`; sheltered by structural gaps in MM enforcement (findings/geels). The predicate fires correctly.

### Forward Application — LM-Heretics Inside DM-Day Machines [EXTRAP]

Three candidate LM-heretics currently operating inside DM-Day machines:

1. **Open-source model ecosystem heretics inside platform-AI corporations** [EXTRAP]: researchers who release weights open-access despite working within closed-AI labs (Meta/Llama, Google/Gemma). Structural fingerprint: jurisdictional gap = legal employment allows open release; income independent = salary not contingent on output being closed; content = capture-resistant architecture design (weights as "mussel-covered pier piling" → Wave 0 `new_nature_density` rising). LM-target: capture-resistant AI infrastructure (`capture_resistance_index` rising).

2. **Permacomputing / Low-tech Magazine inside DM-cloud economy** [EXTRAP]: actors operating under radically low-energy computing ethics inside a high-throughput digital infrastructure Day Machine. Enforcement cost to host: near-zero (too marginal to suppress). Income: independent (subscription journalism, grants). Content orientation: `liveness_temporal_coupling` logic — systems that remember their own histories without server farms. LM-target: `self_organized_criticality_proximity` threshold crossing.

3. **Rewilding practitioners inside DM-industrial agriculture machine** [EXTRAP]: ecologists restoring degraded land while employed by conservation NGOs structurally dependent on DM-commercial funding. Jurisdictional gap: conservation law vs. agricultural development law. LM-target: `rewilding_fraction` rising above 0.20 (Wave 0 DM→LM Mechanism 4).

Rao defers naming specific LM heretics as of Feb 2026 ("resist the temptation to jump the gun"), but Engineering Liveness provides the structural markers: capture resistance as primary orientation; "infinite game" logic (continuing over winning); orientation toward `liveness_temporal_coupling`.

### Training-Data Structure

Supervision triples: `(Day-Machine-card, heretic-sub-machine-description, Dawn-Machine-element)`

| Day Machine | Heretic Actor | Dawn-Machine Element |
|---|---|---|
| Dutch Republic commercial republic (1650–1677) | Spinoza's network | Democratic/secular political theory |
| British academic/church institutions (1740–1790) | David Hume | Empiricist epistemology dissolving theological authority |
| British mercantilist state / Glasgow University (1750–1776) | Adam Smith | Free-market price coordination |
| Dutch Republic / Republic of Letters (1680–1706) | Pierre Bayle | Universal toleration doctrine / skeptical epistemology |
| Lunar Society of Birmingham (1765–1813) | Wedgwood/Watt/Priestley network | Industrial-commercial push logic (DM founding) |
| Early open-source software (Linux, GNU 1991–2001) inside DM-platform proto-regime | Torvalds/Stallman | Capture-resistant information commons [EXTRAP training target] |

Negative supervision (non-heretics): Bruno (failed fingerprint on enforcement-cost and discretion); Leibniz (Day Machine stabilizer, not heretic).

### Failure Modes

- **Day Machine internal reformist misclassification**: An actor who *looks* heretical but is actually reinforcing Day-Machine logic through internal reform (Leibniz: appears heterodox, actually stabilizes MM). Score on Criterion D (canonical refusal) separates them.
- **True heretic whose Dawn Machine never materializes**: heretic score high, but the target Dawn Machine fails to achieve `heretic_density > 0.05` threshold at the civilizational scale. Result: martyrdom (Bruno) or intellectual orphan. Distinguishing feature: absence of a growing shelter network.
- **Rung 1 confound** (Pearl): "looks like" next-era orientation may be caused by a third variable (resource scarcity, geographic proximity to already-transitioned actors, survivorship bias in historical record). Generator produces false positives from confounded associations.

---

## 2. Bug→Feature Inverter Generator

### Signature

```
predict_dawn_features_from_day_bugs(
    day_machine_card: MachineCard,
    observation_year: int
) -> list[FeatureCandidate]

FeatureCandidate = {
    day_bug_description: str,
    day_bug_machine_id: str,
    predicted_dawn_feature: str,
    mechanism_of_inversion: InversionMechanism,
    confidence: float [0,1]
}

InversionMechanism = enum {
    load_becomes_feature,          # variety overload → variety as native substrate
    byproduct_becomes_substrate,   # excess information → DM data-substrate
    failure_becomes_affordance,    # Fiat Progress fails → Argument of Progress available
    enforcement_becomes_protocol,  # capture mechanisms become explicit and contestable
    coding_overload_becomes_decode # DeLanda: high-C breakdown → decoded assemblage feature
}
```

### Pseudocode

```
function predict_dawn_features_from_day_bugs(day_machine_card, observation_year):
    # Guard: inversion only forced when byproduct load is high or critical
    if get_state_variable(day_machine_card, "mm_byproduct_load") NOT IN {high, critical}:
        return []

    candidates ← []
    # Read candidate bug signals from Wave 0 state variables
    excess_agency   ← excess_complexity_index > 100
    excess_info     ← narrative_coherence < 0.40
    fiat_fail       ← fiat_progress_credibility < 0.30
    excess_scale    ← legibility_overhead_inverted = True
    coding_overload ← coding (DeLanda) > 0.75

    # Emit FeatureCandidate for each active bug with mechanism label
    if excess_agency:
        emit(day_bug="excess_complexity_index", feature="pluralism_index as substrate",
             mechanism=load_becomes_feature, confidence=0.85)
    if excess_info:
        emit(day_bug="narrative_coherence collapse", feature="ontological_doubt_prevalence",
             mechanism=failure_becomes_affordance, confidence=0.80)
    if fiat_fail:
        emit(day_bug="fiat_progress_credibility < 0.30", feature="argument_of_progress_adoption",
             mechanism=failure_becomes_affordance, confidence=0.90)
    if excess_scale:
        emit(day_bug="legibility_overhead inverts", feature="push_fragmentation_count rises",
             mechanism=byproduct_becomes_substrate, confidence=0.75)
    if coding_overload:
        emit(day_bug="coding > 0.75 (DeLanda strata breakdown)",
             feature="decode → low-C reterritorialize with capture_resistance_index",
             mechanism=coding_overload_becomes_decode, confidence=0.70)

    return sorted_by_confidence_descending(candidates)
```

### Inversion-Mechanism Enumeration

Rao's verbatim formula drives all five mechanisms: *"non-canonicity, the bugspace of the modernity machine, is the feature space of the divergence machine"* (DM I):

- **(a) load_becomes_feature**: The bug is an overload of actors, information, or scale that the Day Machine treats as coordination failure. The Dawn Machine reframes this as its design specification (DM "spawns variety and proliferation" as core optimization).
- **(b) byproduct_becomes_substrate**: The Day Machine's unavoidable structural output becomes the Dawn Machine's operating environment. MM's excess information production → DM's data/information substrate (RVSI; Castells real virtuality).
- **(c) failure_becomes_affordance**: The Day Machine's central coordinating technology fails (Fiat Progress narrative inoperable) → the failure clears space for the Dawn Machine's alternative (Argument of Progress, `argument_of_progress_adoption` rising).
- **(d) enforcement_becomes_protocol**: The Day Machine's capture mechanisms (platform network effects, attention-economy locks) become explicit and contestable → DM's `push_fragmentation_count` exposes the lock-in rather than naturalizing it.
- **(e) coding_overload_becomes_decode**: DeLanda: when `coding` ≈ 0.85 (MM strata peak), the assemblage undergoes decode operation; the resulting low-C reterritorialization IS the Dawn Machine substrate (`capture_resistance_index` in LM case) [EXTRAP].

### Historical Worked Example 1 — MM excess_complexity_index → DM pluralism_index [CANON]

`excess_complexity_index` at 1900 CE: ~1000s of distinct actor types (Canterbury Tales had ~18; modernity generated thousands). MM repair logic: more law → rigidity; more reason → fragmentation. The machine crossed complexity threshold circa 1600. By 1900–2000, coordination requires institutional enforcement rather than narrative coherence.

Inversion mechanism: **load_becomes_feature**. DM treats the identical overload as `pluralism_index` — Shannon entropy of identity formations, measured in bits. Same proliferating actor-types: MM bug → DM substrate. Timing: `narrative_coherence` peak ~0.75 (1700–1850) → decline 0.75→0.15 by 2025, while `pluralism_index` rises ~0.5 bits (1600) → explosive rise post-2000.

### Historical Worked Example 2 — MM fiat_progress_credibility failure → DM argument_of_progress_adoption [CANON]

`fiat_progress_credibility`: peak ~0.85 (1800–1950) → ~0.05 by 2025. The narrative "good behavior → good outcomes" collapsed through Covid (2020) + generative AI (2022–2025) ("final stage of the modernity machine's disassembly" — Sathe/Rao, DM I).

Inversion mechanism: **failure_becomes_affordance**. The *failure* of Fiat Progress to hold "with a straight face" (Rao, DM II) is precisely what makes the Argument of Progress available as a public epistemology. `argument_of_progress_adoption` rises from 0.02 (1650) → 0.65 (2025). The affordance was always there; the bug's failure cleared the field.

### Forward Application — DM bugs as LM features [EXTRAP]

Three DM-Day bugs predicted to become LM features:

1. **`plasticity_demand` overload → `capture_resistance_index` as protocol** [EXTRAP]: DM bug = `plasticity_demand` > 3.5 (required rate of identity change exceeds what socialization can supply; AI strips last cognitive identity anchor). LM feature: capture resistance as structural design principle — LM machines are designed from the ground up to resist extrinsic instrumentalization. Mechanism: **load_becomes_feature** (overload of plasticity demand → plasticity-resistance as native operating condition).

2. **`push_fragmentation_count` chaos → `self_organized_criticality_proximity` threshold** [EXTRAP]: DM bug = 200–2000+ independent innovation centers without coordinating telos (push_fragmentation_count DM-Day range). LM feature: the fragmentation itself is the substrate for self-organized criticality — when enough independent agents operate in a shared field without coordination, SOC-like phase transitions emerge. Mechanism: **byproduct_becomes_substrate**.

3. **DM `real_virtuality_saturation` ceiling → LM "real autonomy"** [EXTRAP]: DM bug = everything captured by symbol systems without remainder (RVSI approaching saturation ~0.51 by 2025; Castells). LM feature: informational flows that resist capture by symbol systems — `programmer_machine_id = null`, self-organized flows (Castells findings: LM informational signature = "Real Autonomy"). Mechanism: **enforcement_becomes_protocol**.

### Training-Data Structure

Supervision triples: `(Day-Machine-bug, Dawn-Machine-feature, inversion-mechanism)`

| Day Bug | Dawn Feature | Mechanism | Confidence |
|---|---|---|---|
| `excess_complexity_index` overload (~1900) | DM `pluralism_index` as core substrate | load_becomes_feature | 0.85 [CANON] |
| `fiat_progress_credibility` collapse | `argument_of_progress_adoption` | failure_becomes_affordance | 0.90 [CANON] |
| MM `narrative_coherence` < 0.25 | DM `ontological_doubt_prevalence` rising | failure_becomes_affordance | 0.80 [CANON] |
| MM `legibility_overhead` exceeds coordination yield | DM `push_fragmentation_count` as feature | byproduct_becomes_substrate | 0.75 [CANON] |
| `purification_index` collapse (Latour: hybrid proliferation) | DM real virtuality / hybrid acknowledgment normative | failure_becomes_affordance | 0.70 [CANON] |
| DM `plasticity_demand` > 3.5 | LM `capture_resistance_index` as protocol | load_becomes_feature | 0.50 [EXTRAP] |

### Failure Modes

- **Within-Day-Machine pathology**: A bug that is being *repaired* within the Day Machine's own logic (not an era-transition signal). Distinguish: does the repair increase the Day Machine's operational coherence, or does it amplify byproducts? If repair → more coherence → not an inversion candidate. If repair → more amplified byproducts → potential inversion candidate.
- **False inversion** (Pearl Rung 1 confound): The observed bug-to-feature pattern is correlational, not causal. Two bugs may co-occur with two features for confounded reasons. Without an SCM over machine-space, the inversion cannot be certified as causally necessary (notes/pearl-counterfactual.md).
- **Timing error**: A bug may be a valid inversion precursor but 200 years before the Dawn Machine materializes. The generator should annotate `confidence` with TEP-phase lookup (`tep_phase_to_wm_transition_probability` table, Perez findings): confidence is higher when `tep_phase = turning_point` AND `mm_byproduct_load = critical`.

---

## 3. Machine-Space Adjacency (Hidalgo Lift)

### Signature

```
machine_adjacent_candidates(
    seed_machine_card: MachineCard,
    target_era: Era,
    threshold_theta: float = 0.30
) -> list[AdjacentMachine]

AdjacentMachine = {
    candidate_description: str,
    density_omega: float [0,1],
    nearest_neighbor_phi: float [0,1],
    inferred_coupling_features: list[str],
    cross_era_dependency: str,  # which other generator seeded this candidate
    confidence: float [0,1]
}
```

### Pseudocode

```
function machine_adjacent_candidates(seed_card, target_era, theta=0.30):
    # Step 1: Extract seed machine's coupling-feature set
    seed_features ← extract_coupling_features(seed_card)
    # coupling features = {input_categories} ∪ {output_categories} ∪ {coupling_typology_types}

    # Step 2: Build candidate set
    # For within-era: query existing machine corpus
    # For cross-era: seed candidates from heretic-finder OR bug→feature outputs
    if target_era == CURRENT_ERA:
        candidates ← query_machine_corpus(era=target_era)
    else:
        # cold-start: must use other generators
        heretic_candidates ← find_heretic_sub_machines(seed_card, observation_year)
        bug_candidates     ← predict_dawn_features_from_day_bugs(seed_card, observation_year)
        candidates ← heretic_candidates + bug_candidates + capability_genealogy_proxies(seed_card)

    # Step 3: Compute φ(seed, candidate) for each candidate
    for candidate in candidates:
        cand_features ← extract_coupling_features(candidate)
        phi ← compute_phi(seed_features, cand_features)
        # phi formula (Hidalgo lift):
        # p_seed_given_cand = |seed_features ∩ cand_features| / |cand_features|
        # p_cand_given_seed = |seed_features ∩ cand_features| / |seed_features|
        # phi = min(p_seed_given_cand, p_cand_given_seed)

    # Step 4: Compute density ω(seed, candidate)
    # ω = Σᵢ x_i · φ(feature_i, candidate) / Σᵢ φ(feature_i, candidate)
    # where x_i = 1 if feature_i is in seed_card's coupling set
    omega ← compute_omega(seed_card, candidate, phi_matrix)

    # Step 5: Apply density threshold
    if omega >= theta AND phi_nearest_neighbor >= 0.30:
        candidate.density_omega ← omega
        yield candidate

    return sorted_by_omega_descending
```

### AWS 2015 → LM Candidates: Worked Example [EXTRAP]

**Seed**: AWS 2015 as Day-Machine card. Coupling features:
- Input categories: compute capacity, network infrastructure, software talent, API standards
- Output categories: scalable application hosting, elastic storage, managed services, API-accessible ML primitives
- Coupling typology: substrate_provision to DM-Day platform corporations; adapted_inheritance from MM-era data center industry

**Adjacent LM candidates** (density ω calculation in prose):

*Candidate 1: Federated cloud infrastructure protocol* [EXTRAP]
φ(AWS-coupling-features, federated-cloud-features) ≈ 0.55 — shared: API standards, compute abstraction, network routing. Distinct: no single operator, protocol-layer capture resistance. Nearest neighbor φ = 0.65 (API standards overlap). ω ≈ 0.50 > θ=0.30. **Returns: ADJACENT.** Structural rationale: AWS has already pre-positioned the technical capabilities; the federated variant requires *removing* the single-operator layer while retaining all else. This is a decode(-ΔC) operation in DeLanda's terms — decoding the governance layer while keeping the technical substrate.

*Candidate 2: Self-sovereign AI inference infrastructure* [EXTRAP]
φ ≈ 0.40 — shared: compute primitives, ML APIs. Distinct: no programmer_machine_id (Castells), capture-resistant by design. ω ≈ 0.38 > θ=0.30. **Returns: ADJACENT.** Structural dependency: requires open-weight models (themselves heretic-finder output of DM-platform era) to fill the role that AWS currently plays with closed APIs.

*Candidate 3: Bioregional computation infrastructure* [EXTRAP]
φ ≈ 0.18 — shared: distributed compute, power infrastructure. Distinct: biological substrate considerations, non-digital sensing, place-specific rather than location-agnostic. ω ≈ 0.15 < θ=0.30. **Returns: NOT ADJACENT** at current corpus density. Requires a path-defying jump; the Hidalgo framework predicts this is low-probability from AWS-2015 seed.

### Adjacency Matrix Construction

To build the machine-machine φ matrix in practice:

1. **Extract coupling-feature vectors**: For each Machine Card, enumerate: `input_categories`, `output_categories`, `coupling_typology`, `substrate`, `pace_layer`, `machine_type`. Each distinct value is a coupling feature.
2. **Build the bipartite graph**: Machines × coupling-features, where edge exists if feature is in the machine's coupling set.
3. **Compute φ(M1, M2)**: `min(P(feature in M1 | feature in M2), P(feature in M2 | feature in M1))` over all coupling features. Uses the minimum to handle asymmetric machine sizes (small niche machine vs. large infrastructure machine).
4. **Threshold**: Apply φ ≥ 0.30 for "adjacent"; φ ≥ 0.55 for "close adjacent" (Hidalgo: 0.55 in trade product space; machine-space is more heterogeneous → lower threshold appropriate).

Machine Cards are **firmbytes** in Hidalgo's vocabulary — the minimal organizational unit crystallizing a chunk of civilizational knowhow. φ measures capability-set overlap between firmbytes (Hidalgo math notes). High φ(M1, M2) = high probability that the capability set enabling M1 also enables M2.

### Cross-Era Dependency on Other Generators

The cold-start problem is severe for cross-era prediction: when `target_era = LM-Dawn`, no LM Machine Cards exist yet. φ_sum ≈ 0 for all candidate machines → ω undefined.

Solution: **adjacency must fall back to capability-genealogy proximity** derived from the other two generators:
- Heretic-finder outputs seed the candidate pool with structurally described proto-machines
- Bug→feature inverter outputs seed additional candidates through the inversion-mechanism description
- The adjacency generator then ranks these seeded candidates by ω against the existing DM corpus

This sequential dependency is explicit: `heretic_candidates + bug_candidates → adjacency ranking`. The cold-start is resolved by treating generator outputs as probabilistic Machine Card stubs, computing φ against the existing corpus's coupling-feature space, and ranking by density ω.

### Failure Modes

- **Cold-start problem**: No LM cards in corpus → φ_sum = 0 → ω undefined for all candidates. Fall back to capability-genealogy proximity.
- **Sparsity problem**: Cross-era couplings are structurally under-counted because cards are typically authored within their native era's perspective. φ is biased toward within-era adjacency.
- **Peripheral trap**: A machine starting from an isolated (low-φ) position in the coupling space has low ω for almost everything. The framework predicts stagnation but cannot identify escape paths — a genuine limitation (Hidalgo critique: "periphery trap" in development policy).
- **Rung 1 confound** (Pearl): ω is a co-occurrence measure (associational, Rung 1). High ω predicts adjacency in the observed historical record but does not certify that a do-intervention (force the system into the adjacent machine) would succeed.

---

## 4. Composite Generator Policy

### Task-Taxonomy Mapping (RESEARCH_AUDIT_BRIEF.md §6.4)

| Task | Primary Generator | Secondary Generator | Tertiary |
|---|---|---|---|
| **(a) Generate stubs** | Heretic-finder (enumerates structurally-described candidates from within existing Day-Machine cards) | Bug→feature (validates/filters against current bug-set; ensures candidates are byproduct-coherent) | Adjacency (ranks candidates by ω; prunes low-density outliers) |
| **(b) Score plausibility** | Adjacency (density ω = plausibility score; normalizable to [0,1]) | Heretic-finder (positive prior: candidate identified as heretic ↑ plausibility) | Bug→feature (positive prior: candidate addresses a confirmed bug ↑ plausibility) |
| **(c) Classify era/phase** | Bug→feature (infer `parent_machine` era from which bug-set the card's features resolve) | Adjacency (phase inference from ω density against known era's corpus) | — |
| **(d) Predict transition timing** | Wave 0 transition mechanisms + Geels pathway detector + Perez `tep_phase_to_wm_transition_probability` (these generators are NOT for timing; see note) | — | — |

**Note on task (d)**: Transition timing is orthogonal to these generators. Use Wave 0 Mechanism 2 (`heretic_density > 0.05` AND `divergence_index > 0.20`) + Geels `transition_pathway` + Perez `tep_phase` lookup. The generators tell you *what* emerges; the existing filters tell you *when*.

### Composite Pseudocode

```
function generate_next_era_candidates(day_machine_card, observation_year):
    heretics     ← find_heretic_sub_machines(day_machine_card, observation_year)
    bug_features ← predict_dawn_features_from_day_bugs(day_machine_card, observation_year)
    # Keep heretics coherent with ≥1 bug_feature
    validated_heretics ← [h for h in heretics
                          if any(bf consistent with h.dawn_machine_target for bf in bug_features)]
    # Adjacency ranks the seeded pool by density ω
    ranked ← machine_adjacent_candidates(day_machine_card, target_era=DAWN, theta=0.30,
                                          seed_candidates=validated_heretics + bug_features)
    for c in ranked:
        c.composite_confidence ← 0.40×heretic_conf(c) + 0.35×omega_normalized(c) + 0.25×bug_coherence(c)
    return sorted_by_composite_confidence_descending(ranked)
```

### Confidence Calibration

Each generator emits confidence on a different basis:
- Heretic-finder: structural criterion score (sum of 5 criteria, normalized)
- Bug→feature: inversion-mechanism confidence (based on historical precedent + TEP-phase bonus)
- Adjacency: density ω (continuous [0,1], threshold at 0.30)

Composite: 40% heretic structural score + 35% adjacency density + 25% bug-coherence. Weights are working estimates [EXTRAP] pending backtest calibration.

**TEP-phase boost**: when `tep_phase = turning_point` AND `mm_byproduct_load = critical` AND `triple_alignment_flag = True` (Perez findings), multiply all confidence scores by 1.25 (cap at 1.0). This reflects the empirical finding that WM transitions cluster at Perez Turning Points (Perez findings: "conditional pass" for WM-cluster hypothesis).

---

## 5. Falsifiability Sketch

### Backtest Design

**Training set**: MM Machine Cards through 1900 CE.
**Test set**: Known DM-era machine emergences 2000–2025 CE.
**Task**: For each seed MM-Day machine (in Dusk by 1900), run the composite generator. Score against held-out DM reality.

**Null baseline**: Random proposal over Bryant `machine_type × substrate` combinations. Expect ~5–10% coverage of held-out DM machines. Generators should materially exceed this.

**Scoring rubric**:
- **Exact structural match** (2 pts): proposed card covers the same input/output categories, substrate, coupling typology as real DM machine
- **Functional match** (1 pt): proposed card covers the same function but with different implementation details
- **Miss** (0 pts): proposed card does not correspond to any real DM emergence

### Supervision Pairs (≥3 Known DM Emergences)

**Pair 1: Linux / Open-Source Software Ecosystem (1991) → trace to MM seed**

- **MM seed card**: Industrial publishing machine (encyclopedias, scientific journals, mass-market book industry). `mm_byproduct_load = high` (information overload); `narrative_coherence` declining.
- **Generator path**:
  - Heretic-finder: GNU/Linux community = heretics inside commercial software industry (1980s IBM/DEC regime). Fingerprint: no corporate IP obligation, network shelter (ARPANET), alternative income (academic/employer-funded).
  - Bug→feature: MM bug = copyright-as-information-bottleneck (excess information + legibility enforcement) → DM feature = copyleft as protocol; GPL as "enforcement_becomes_protocol" inversion.
  - Adjacency: φ(scientific-journal-machine, open-source-software-machine) ≈ 0.55 (shared: distributed contribution, replication-at-near-zero-marginal-cost, peer-review-like quality mechanisms).
- **Expected generator output**: "capture-resistant information commons with decentralized contribution and copy-on-right-to-copy protocol" — structurally matches Linux/GPL.

**Pair 2: Wikipedia (2001) → trace to MM seed**

- **MM seed card**: Encyclopedia Britannica / authoritative reference publishing machine. `fiat_progress_credibility` ≈ 0.55 (1980s); experts as sole legitimate knowledge producers.
- **Generator path**:
  - Bug→feature: MM bug = `narrative_coherence` collapse (competing disciplinary frameworks cannot produce unified reference) → DM feature = wiki-editorship as argument-of-progress instantiation ("progress as pluralist mutual exploration"). Mechanism: **failure_becomes_affordance**.
  - Heretic-finder: Jimmy Wales + Ward Cunningham network inside commercial internet industry = heretics w.r.t. content paywall business model. Independent income: angel funding; alternative patronage: Wikimedia Foundation model.
  - Adjacency: ω(encyclopedia machine, crowd-edited reference machine) ≈ 0.62 (high overlap: reference function, reader-writer distinction dissolving, hypertext infrastructure shared).
- **Expected generator output**: "crowd-edited reference system treating editorial pluralism as feature, not bug; open licensing; no paywall" — matches Wikipedia structurally.

**Pair 3: AWS / Cloud Infrastructure (2006) → trace to MM seed**

- **MM seed card**: Corporate data center machine (IBM mainframe era, 1960s–1990s). `zombie_persistence_index` rising (mainframes still operate but DM-native software needs are outpacing dedicated hardware logic).
- **Generator path**:
  - Bug→feature: MM bug = fixed-capital data center (legibility/standardization logic creates rigid, non-scalable infrastructure) → DM feature = elastic compute as "push infrastructure" (demand-led scaling without legibility overhead). Mechanism: **load_becomes_feature** (variable load treated as design target, not operational failure).
  - Heretic-finder: AWS/S3 team inside Amazon retail machine = heretic sub-process. Fingerprint: Amazon's commercial logic shelters compute-as-service development; very low enforcement cost (infrastructure team, not revenue-critical in 2003); independent budget allocated.
  - Adjacency: ω(corporate data center, cloud platform) ≈ 0.70 (very high: shared technical substrates, same engineering capabilities, same network infrastructure).
- **Expected generator output**: "elastic compute-as-service platform with API-driven provisioning, variable billing, and no fixed-capital commitment" — matches AWS structurally.

### Expected Generator Hit Rates (Speculative [EXTRAP])

| Generator | Predicted hit rate on MM→DM backtest | Null baseline |
|---|---|---|
| Heretic-finder alone | ~30–45% functional match | ~5–10% |
| Bug→feature alone | ~25–40% functional match | ~5–10% |
| Adjacency alone | ~20–30% exact match (within-era) / ~5–10% cross-era cold-start | ~5–10% |
| Composite (all three) | ~50–65% functional match or better | ~5–10% |

These are working hypotheses [EXTRAP] for the backtest design. The backtest either validates or falsifies them.

---

## 6. Composition with Existing Findings

- **Wave 0** (`heretic_density`, `mm_byproduct_load`, 9 transition mechanisms): Wave 0 provides the state variables that the heretic-finder and bug→feature generators read as inputs. Transition Mechanism 2 (Institutional Bifurcation) IS the heretic-finder's fire condition. The three MM byproducts ARE the bug→feature generator's input inventory.

- **Geels MLP** (`transition_pathway`, niche emergence, LM landscape sensor): Case 3 (Spinoza/Bayle/Hume circles) in Geels findings IS the canonical historical worked example for the heretic-finder. Geels' de-alignment/re-alignment pathway is the Gramsci Gap mechanism at civilizational scale — the macrostructure within which the heretic-finder operates. The LM landscape sensor (3 signals + `heretic_density > 0.20` lock-in) is the terminal condition the heretic-finder predicts toward.

- **Perez TEP** (`tep_phase_to_wm_transition_probability` lookup): TEP Turning Point = the macro-timing condition when all generators' confidence scores should receive the 1.25× boost. The bug→feature generator's inversion is most likely to be institutionalized at Perez Turning Points (institutional "common sense" reorganizes).

- **Hidalgo `can_produce_next`**: The direct structural template for the adjacency generator. The machine-space lift replaces `product_basket` → coupling-feature set; `φ(product, product)` → φ(machine, machine) over coupling features; `ω(polity, product)` → density of seed machine's coupling set intersecting candidate's expected coupling set. The firmbyte concept maps Machine Cards.

- **Castells RVSI** (DM Day turn-on observable): RVSI > 0.40 is the empirical marker that the bug→feature inversion has sufficiently fired at civilizational scale that the DM Day is operational. It is a validation signal for the generator's predictions.

- **Latour `translation_event`**: A heretic's founding act IS a translation: problematization ("if you want the next-era feature, pass through me"), interessement (enrolling allies), enrolment (network solidifies). The heretic-finder predicate's output is the beginning of a translation_event chain. Latour's four moments predict when a heretic becomes a Dawn Machine founder (stabilized) vs. when they fail (betrayed).

- **DeLanda territorialization/coding**: The bug→feature inverter's `coding_overload_becomes_decode` mechanism is precisely DeLanda's decode(-ΔC) operation. MM Dusk = high-T + low-C (energetic zombie: territory without functioning code). The inversion fires when C decays below operating threshold, producing the decoding affordance. DM Day = (~0.30, ~0.28) assemblage.

- **Brander Stage 5**: The three generators are subroutines within Stage 5's LLM edit agent operation. Stage 5 reads `quadrant_scenarios` and `Bryant full graph` and proposes `graph_diff: list[EditOp]`. The generators produce the `<|new_machine|>` stubs that become the `add_machine` EditOps in that diff.

---

## 7. Failure Modes and Open Questions

### Generator-Level Failure Modes (consolidated)

| Generator | Primary Failure Mode | Structural Cause | Mitigation |
|---|---|---|---|
| Heretic-finder | False positive from Day Machine internal reformist | Score on "canonical refusal" insufficient to distinguish heretic from reformist | Add negative training examples (Bruno, Leibniz) |
| Heretic-finder | Rung 1 confound: "looks heretical" from unobserved confounders | No causal DAG over machine-space (Pearl) | Annotate confidence as "associational only"; require ≥2 independent criteria |
| Bug→feature | Within-Day-Machine pathology mistaken for inversion | Bug being repaired coherently inside current era | Test: does repair amplify byproducts? If yes → inversion candidate |
| Bug→feature | Timing error: valid inversion candidate, wrong era | Generator proposes inversion 200 years early | TEP-phase gating: confidence bonus only at turning_point phase |
| Adjacency | Cold-start: no Dawn Machine cards → ω undefined | Empty target-era corpus | Fall back to capability-genealogy proximity + other generator outputs as seeds |
| Adjacency | Peripheral trap: low-φ seed → low ω everywhere | Sparse cross-era coupling matrix | Use within-era heretics (who ARE path-defying jumps) as bootstrapping seeds |
| All three | Pearl Rung 1 limit: all generators operate associationally | No causal DAG over civilizational machine-space | Treat all outputs as "hypothesis class" not "causal prediction"; require backtest validation |

### Open Questions

1. **Threshold calibration**: θ = 0.30 for adjacency and `min_confidence = 0.30` for heretic-finder are working estimates. The MM→DM backtest (§5) is the empirical test that calibrates these.

2. **Cross-era φ matrix construction**: The machine-machine proximity matrix must be computed over diachronic co-occurrence (which machines appear together across eras, in historical genealogies, in capability bundles) rather than synchronic trade data. The 2025 Hidalgo "Across Time and (Product) Space" paper (arXiv:2508.21616) provides a temporal extension methodology that should be applied.

3. **LM-specific byproducts**: The DM's characteristic byproducts (excess plasticity demand, push fragmentation, real virtuality saturation) are identified above [EXTRAP]. These are the raw material for the LM-generator when it eventually needs to enumerate LM-to-post-LM succession. Mark [EXTRAP] until Rao's 2026–27 LM study cycle.

4. **Composite confidence weights**: 40/35/25 split is a working prior. Empirically calibrate against backtest.

5. **What are the DM's characteristic institutions** (Wave 0 Open Question #1)? The heretic-finder predicate's forward application attempts to enumerate DM-Day-heretic-seeded LM candidates, but cannot be fully validated until the DM institution atlas is populated (Wave 6 gap hypothesis #6 from RESEARCH_AUDIT_BRIEF.md).

---

## Source Index

### Read directly (this agent)

| Source | Notes file | Format |
|---|---|---|
| `WHAT_THIS_IS.md` | integrated in `notes/on-disk-sources.md` | Short MD |
| `RESEARCH_AUDIT_BRIEF.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/00-world-machines-eras/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/04-physical-substrate/hidalgo-economic-complexity/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/03-cyclical-dynamics/perez-techno-economic/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/06-network-information/castells-network-society/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/01-ontology/latour-actor-network/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/01-ontology/delanda-assemblage/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `research/07-foresight-methodology/brander-deep-future/findings.md` | integrated in `notes/on-disk-sources.md` | Medium MD |
| `matiswiki/essays/Essays/concepts/modernity-machine.md` | integrated in `notes/on-disk-sources.md` | Short MD |
| `matiswiki/essays/Essays/concepts/divergence-machine.md` | integrated in `notes/on-disk-sources.md` | Short MD |
| `matiswiki/essays/Essays/concepts/liveness-machine.md` | integrated in `notes/on-disk-sources.md` | Short MD |
| Web: Boyd/Richerson cultural evolution | `notes/web-searches.md` | WebSearch |
| Web: Beinhocker Origin of Wealth | `notes/web-searches.md` | WebSearch |
| Web: Hidalgo generalization beyond trade | `notes/web-searches.md` | WebSearch |
| Web: contemporary LM candidate machines | `notes/web-searches.md` | WebSearch |
| Web: AI hallucination as cross-domain generation | `notes/web-searches.md` | WebSearch |

### Delegated to sub-subagents

| Source | Sub-subagent output | Notes file |
|---|---|---|
| Rao Contraptions essays: MM I/III, DM I/II, Engineering Liveness | Heretic mechanism, byproduct inversion, succession logic | `notes/rao-essays.md` |
| Enlightenment heretic historiography (Israel, Pocock, Skinner via secondary) | Structural fingerprint of heretic-inside-Day-Machine | `notes/enlightenment-heretics.md` |
| Hidalgo mathematical detail: PNAS 2009 + Why Information Grows + 2025 extension | φ-matrix, ω formula, generalizability to non-trade domains | `notes/hidalgo-math.md` |
| Pearl on counterfactual generation: Book of Why + interviews + Causal Parrots | LLM generator limits, Rung 1/2/3 assignments | `notes/pearl-counterfactual.md` |
