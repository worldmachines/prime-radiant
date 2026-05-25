# Notes — research/00-world-machines-eras/findings.md

## Source
Wave 0 anchor brief defining the three world-machine eras (MM, DM, LM) per Venkatesh Rao's canon: their construction/operation/decline phases on a calendrical timeline, their canonical state variables, MM→DM and DM→LM transition mechanisms, and ten explicit open questions. Carries the canon-confidence policy ([CANON] vs. [EXTRAP]) that the rest of Prime Radiant inherits.

## Entities the schema must represent
- **Machine** (civilizational scale; current canon supplies three named instances: MM, DM, LM). Open question 6 (fractal structure) leaves room for sub-civilizational machine instances at city/industry scale — schema should not lock out non-civilizational machines.
- **Phase / Phase-snapshot** within a machine: each machine has three Dawn/Day/Dusk phases on a dated interval; phase boundaries are *fuzzy* (e.g. "1600 ± 25 → 2000 ± 25") so phase intervals need uncertainty bounds, not point dates.
- **Era-overlap regions** — MM, DM, LM coexist (Dusk-MM and Day-DM and Dawn-LM are simultaneously active in 2026); a single calendrical moment maps to multiple (machine, phase) pairs.
- **Calibration event / Historical anchor**: discrete dated events (Magna Carta 1215, Crécy 1346, Black Death 1347, Gutenberg ~1450, Don Quixote 1605, Spinoza ~1650, Hume/Smith 1740–1790, Covid+GenAI 2020–2025) that anchor phase-turn-on / turn-off claims; each carries a confidence label and a "machine signal" string.
- **Transition mechanism** — a named, multi-mechanism causal pathway between machines (5 for MM→DM, 4 for DM→LM); each has a logic, an observable signal, and a firing predicate over state variables.
- **Class / Class-relation** — four canonical MM classes (Monarch, Oligarchy, Technocracy, Workers) and six bilateral relations among them; relations carry signed scalar agency deltas through time. (LM class structure is an open question.)
- **Agents / Heretics** — named actors anchoring transitions (Bruno, Spinoza, Hume, Smith, Darwin, Fugger, Wedgwood, Voltaire); the "heretic" status is itself a typed role tied to Dawn-machine orientation.
- **Source citation** — each variable / event carries an explicit source attribution (author, work, date, optional matiswiki/raw-notes path). Schema needs first-class citation references on attributes.
- **Canon-confidence flag** — `[CANON]`, `[EXTRAP]`, and a third class for "[CANON — framing; EXTRAP — threshold values]" hybrid forms (see `generative_ai_soc_proximity`, `machine_lifespan`).
- **Open question / Unresolved item** — ten enumerated items that downstream agents must "flag rather than silently resolve" — schema should track unresolved-canon markers on any field that depends on them.

## Relations the schema must encode
- **Machine → Phase**: 1-to-3 (Dawn, Day, Dusk), each with start/end interval ± uncertainty.
- **Machine → State-variable trajectory**: per-variable time series with signature anchors (year → expected value).
- **Machine → Machine (transition)**: directed edges MM→DM and DM→LM, each with a set of named mechanisms; each mechanism carries a firing predicate (boolean combination of state-variable thresholds).
- **Class-relation (bilateral)**: 6 ordered pairs among the 4 MM classes, each carrying `class_agency_delta ∈ [-1.0, +1.0]` time series. Treat as multi-attribute edge on the class-graph.
- **Heretic-sheltering** relation: actors operating under "Dawn machine" logic while nominally inside "Day machine" institutions — this is a typed cross-machine actor-role.
- **Calibration anchor → Machine signal**: each event registers a signal on a particular machine (often as a phase-turn-on or class-relation pivot).
- **Source citation → attribute**: attribution is per-field, not per-card; multiple sources can co-attest a single attribute.
- **Open-question → Field**: open questions attach to specific fields/edges and propagate uncertainty (e.g. Q1 → DM institutions list; Q2 → LM `motor` field is `null`; Q7 → planetary-connectivity precondition).

## Attributes / state variables

Per-machine state variables. **Total: 21 distinct state variables defined across the three machines (8 MM, 8 DM, 7 LM; one variable — `regime` — is required on *every* machine; one — `machine_lifespan` — is listed under LM but is canon-trend across all machines).** The brief itself does not number them and does not claim "23 canonical state variables"; the count below is what the document actually defines.

### MM state variables (8)

| Name | Type | Range / values | Normalization hint | Rationale / signature |
|---|---|---|---|---|
| `legibility_coverage` | `float` | [0.0, 1.0] | fraction of population/territory under standardized state measurement | ~0.05 (1200) → ~0.95 (1900); monotonic rise during MM Day; "to control space, time, people, resources, goods and money, they had to be made readable" |
| `cadastral_coverage` | `float` | [0.0, 1.0] approx (no explicit upper bound) | fraction of land area under administrative land registry | MM 0.05 → 0.95 (1200→1900); DM 0.90+ but contested; LM est. <0.70 by 2200; replaces complex evolved ownership with simple legible registry |
| `print_titles_per_capita` | `float` | open (~0.0001 → ~50) | titles per 1000 people per year | exponential rise 1200→1900; first use was mass-produced fill-in-the-blank indulgences (press accelerated corruption before reform) |
| `fiat_progress_credibility` | `float` | [0.0, 1.0] | fraction of elite discourse with shared teleological narrative backed by state/religious authority | ~0.10 (1200) → ~0.85 peak (1800–1950) → ~0.20 (2000) → ~0.05 (2025); observable proxy = optimism/pessimism framing ratio |
| `class_agency_delta` | `time_series<float[6]>` | each of 6 entries ∈ [−1.0, +1.0] | −1.0 = complete subordination of weaker party, +1.0 = parity | all six relations expected to move −0.8 → 0.0 over 1200→2000; six relations: Monarch↔Oligarchy, Monarch↔Technocracy, Monarch↔Workers, Oligarchy↔Technocracy, Oligarchy↔Workers, Technocracy↔Workers |
| `mm_byproduct_load` | `enum {low, moderate, high, critical}` | 4-level ordinal | composite of excess agency + excess information + excess scale | low (1200–1400) → moderate (1400–1600) → high (1600–1850) → critical (1850–2025); at `critical`, internal repair is structurally impossible |
| `narrative_coherence` | `float` | [0.0, 1.0] | degree to which shared story coordinates cross-class action without requiring genuine value consensus | MM peak ~0.75 (1700–1850); Dusk 0.75 → 0.15 over 1850→2025; Don Quixote (1605) as leading indicator of exhaustion |
| `excess_complexity_index` | `int` | open count | distinct social actor types unnarratable within a single coordinating framework | ~4 (1200) → ~50 (1900) → ~1000s (2000); saturation precedes MM→DM transition |

### DM state variables (8)

| Name | Type | Range / values | Normalization hint | Rationale / signature |
|---|---|---|---|---|
| `pluralism_index` | `float` | bits, unbounded | Shannon entropy of distinct identity/value formations in public discourse | ~0.5 bits (1600) → ~1.5 (1900) → explosive rise post-2000; DM core optimization is "spawn variety and proliferation" |
| `argument_of_progress_adoption` | `float` | [0.0, 1.0] | fraction of discourse treating progress as non-stationary pluralist exploration vs. optimism/pessimism debate | ~0.02 (1650) → ~0.10 (1800) → ~0.35 (2000) → ~0.65 (2025); Covid+AI as step-change |
| `push_fragmentation_count` | `int` | open count | independent innovation centers without shared coordinating telos | MM Day ~5–20; DM Dawn 20–200; DM Day 200–2000 (est.) |
| `ontological_doubt_prevalence` | `float` | [0.0, 1.0] | fraction of elite actors operating without premature commitment to existing moral/ideological scheme | DM Dawn ~0.05 (Spinoza/Hume/Smith); DM Day 0.10 → 0.45 (est. 2000–2200) |
| `zombie_persistence_index` | `float` | [0.0, 1.0] | fraction of institutional energy maintaining MM forms during DM Day era | ~0.99 (2000) → declining; "Late Modernity = energetic zombie — massive energy, little evolutionary intelligence" |
| `plasticity_demand` | `float` | unbounded (current ~3.0 by 2026) | required rate of identity-form change per individual per lifetime, normalized | ~0.1 (1600) → ~1.0 (2000) → ~3.0 (2026); plasticity (Malabou: actively giving/taking form) vs. MM-flexibility (adapting within fixed form) |
| `heretic_density` | `float` | [0.0, 1.0] | fraction of high-status actors whose intellectual work is oriented toward Dawn (LM) rather than the Day (DM) they nominally inhabit | ~0.001 (1650 Spinoza) → ~0.01 (1780 Hume/Smith) → ~0.10 (2000) → rising |
| `regime` (required on every machine) | `enum {clear, complicated, complex, chaotic}` | 4-value | Cynefin-style regime label | MM=`complicated`; DM=`complex`; LM=`chaotic-leaning`; **field is required on every machine node** |

### LM state variables (7; all marked [CANON] or [EXTRAP])

| Name | Flag | Type | Range | Rationale / signature |
|---|---|---|---|---|
| `capture_resistance_index` | [CANON] | `float` | [0.0, 1.0] | fraction of active agents resisting extrinsic instrumentalization; MM Day ~0.02; DM Day ~0.10–0.25; LM Day ~0.50+; canonical minimal model = useless machine ("zero-order property of liveness") |
| `generative_ai_soc_proximity` | [CANON framing; EXTRAP threshold values] | `float` | [0.0, 1.0] | proximity of generative AI to self-organized-criticality threshold; 2020 ~0.10; 2025 ~0.25; "poised between divergent non-living process and self-organized critical living process — Shoggoth-like" |
| `new_nature_density` | [CANON concept; EXTRAP metric] | `float` | normalized index | count of technologically-mediated regulatory systems per civilizational sector operating at near-natural-law durability; ~1 (2000) → rising; "buried fiber, protocol standards as mussel-covered pier piling" |
| `liveness_temporal_coupling` | [CANON definition; EXTRAP measurement] | `float` | [0.0, 1.0] | degree of bidirectional time/memory coupling; "time tells memory how to grow, and memory tells time which way to point"; MM ~0.30–0.50; DM ~0.20; LM ~0.70–0.90 (speculated) |
| `rewilding_fraction` | [CANON definition; EXTRAP metric] | `float` | [0.0, 1.0] | fraction of civilizational surface where liveness-death entanglement is permitted (vs. sanitized to periphery); MM Day ~0.05; DM Day ~0.10–0.20; LM Dawn ~0.30+ |
| `self_organized_criticality_proximity` | [EXTRAP] | `float` | [0.0, 1.0] | proximity to SOC threshold in key tech stacks; power-law distributions in emergent capabilities as observable precursor |
| `machine_lifespan` | [CANON trend; EXTRAP LM value] | `int` (years) | open | expected total lifespan of current Dawn machine; Paleolithic ~100,000 → Neolithic ~15,000 → Bronze Age ~4,000 → Medieval ~700 → MM ~800 → LM ~300 ± 100; **required for non-stationary cycle-time modeling** |

### Schema-required fields explicitly named in the brief

- `regime` — required on every machine node (per DM section).
- `machine_lifespan` — explicitly called "required field for non-stationary cycle-time modeling."
- `[CANON]` / `[EXTRAP]` — every LM variable must carry one of these flags, and "downstream agents must preserve these flags." This is a per-attribute provenance requirement, not just per-card.
- `motor` — mentioned in Open Question 2: MM=pull, DM=push, LM=unknown; "LM nodes must have `regime = chaotic-leaning` with motor-mechanism field null." So `motor` is a typed field on each machine, with explicit nullability for LM.
- `pace_layer` — referenced in MVP_PLAN per the CLAUDE.md framing but **not defined in this findings.md**. Schema synthesis must treat `pace_layer` as undefined-by-Wave-0 and look elsewhere or flag.

### Additional implicit attributes the schema must support

- `phase` on a machine: `{construction/dawn, operation/day, decline/dusk}` plus possibly `gramsci_gap` as a distinct phase (see Open Question 10).
- `confidence` on date intervals (± years).
- `gravitational_type` — referenced in CLAUDE.md framing but **not defined in this findings.md** — flag as undefined here.

## Vocabularies / enums

| Enum | Values | Provenance | Per-value notes |
|---|---|---|---|
| `phase` | `dawn`, `day`, `dusk` (+ candidate `gramsci_gap`) | Rao canon throughout | Dawn = construction; Day = operation; Dusk = decline. Gramsci Gap is open question 10 — Rao canon ambiguous on whether it is a distinct phase or transition point. |
| `machine_name` (named instances) | `MM`, `DM`, `LM` | Rao canon | three currently named; fractal structure (Q6) leaves room for more |
| `regime` | `clear`, `complicated`, `complex`, `chaotic` (with `chaotic-leaning` as a sub-modifier for LM) | Cynefin framework, cited via 2026-04-27.md §"Methodological Augmentations, Brander" + pull-vs-push-machines.md | MM=`complicated` (risk regime, known outcomes); DM=`complex` (uncertainty regime, bounded unknowns); LM=`chaotic-leaning` (SOC, requires robustness over multi-future not optimization) |
| `mm_byproduct_load` | `low`, `moderate`, `high`, `critical` | Rao, MM III | ordinal composite of excess agency + information + scale; at `critical` repair is structurally impossible |
| `motor` (machine motor) | `pull`, `push`, `null` (LM = unknown / candidate self-organized criticality) | pull-vs-push-machines.md; Rao DM I | MM=pull (telos of Progress); DM=push (independent small-scale forces, no specified source — Q8); LM=null pending canon |
| `canon_confidence_flag` | `[CANON]`, `[EXTRAP]`, hybrid `[CANON … ; EXTRAP …]` | brief LM section explicit policy | downstream agents must preserve; hybrid forms are real (e.g. CANON framing + EXTRAP threshold). |
| `confidence` (on calibration anchors) | `High`, `Medium-High`, `Medium` | calibration anchor table | implicit ordinal scale; not explicitly enumerated as a closed set but only these three values appear |
| `class` (MM four-class structure) | `Monarch`, `Oligarchy`, `Technocracy`, `Workers` | Rao MM I §"Six Relationships"; Velitchkov "Three Engineers" | four-class structure; whether it persists into LM is Q3 open. |
| `class_relation` (6 ordered pairs) | Monarch↔Oligarchy, Monarch↔Technocracy, Monarch↔Workers, Oligarchy↔Technocracy, Oligarchy↔Workers, Technocracy↔Workers | Rao MM I | each carries signed `class_agency_delta` |
| `discourse_framing` (for Fiat Progress detection) | `optimism`, `pessimism`, `non-binary` (Argument of Progress) | Rao DM II | implicit; "gameable as optimism vs. pessimism" is the *tell* for Fiat Progress |
| `dm_post-modernity_currents` | "four-current taxonomy" (named in source index but values not enumerated in this brief) | Rao DM I | values referenced but not listed in findings.md body — flag as needing source pull |
| `dusk_pathology` (candidate) | `energetic_zombie`, `intelligent_ghost`, `ennervated_necromancy` | Rao DM I §"Taxonomy"; Lohse "Best of All Possible Worlds" | Q4 explicitly flags: "do not assume energetic-zombie/intelligent-ghost/necromancy as generic Dusk signatures" — these may be MM-specific |

## Constraints

- **`regime` is required on every machine node.** (Per DM section, repeated implicitly by Q2 about LM nodes.)
- **`machine_lifespan` is required for non-stationary cycle-time modeling.** Machine lifespans accelerate non-linearly (100,000 → 15,000 → 4,000 → 700 → 800 → 300 yr); the simulator must support non-stationary cycle times.
- **Eras OVERLAP**: MM (1200–~2150), DM (1650–~2550), LM (~2000–~2700) — temporal intervals are overlapping, not partitioning. Schema cannot enforce a "current machine" singleton at a given date.
- **Phase boundaries carry ± uncertainty**, often ±25, ±50, ±75, or ±150 years. Phase start/end fields must be intervals, not point dates.
- **LM variables must preserve their `[CANON]` / `[EXTRAP]` flags through every downstream derivation.** This is stated as a hard requirement.
- **Cardinalities**: 3 phases per machine; 4 classes; 6 bilateral class-relations; 5 MM→DM mechanisms; 4 DM→LM mechanisms; 10 open questions.
- **Transition mechanism firing predicates** are boolean combinations of state-variable thresholds:
  - Mechanism 1 (MM→DM): `mm_byproduct_load = critical` AND `narrative_coherence < 0.35`
  - Mechanism 2: `heretic_density > 0.05` AND `divergence_index > 0.20` (note: `divergence_index` is *referenced but not defined* as a state variable in this brief — flag)
  - Mechanism 3: `narrative_coherence < 0.25` sustained > 50-yr window
  - Mechanism 4: `fiat_progress_credibility < 0.30` AND ≥1 MM-failure event in 25-yr window
  - Mechanism 5: all six `class_agency_delta` relations stable at ≥ 0.0 for > 25 yr
  - DM→LM M1: `pluralism_index > 3.5 bits` AND inter-group mutual intelligibility < 0.30 (mutual intelligibility *not defined* as state var — flag)
  - DM→LM M2: `plasticity_demand > 3.5` sustained > 25 yr
  - DM→LM M3: `generative_ai_soc_proximity > 0.70` AND `capture_resistance_index > 0.15` rising
  - DM→LM M4 (Gramsci Gap): `narrative_coherence < 0.15` AND `fiat_progress_credibility < 0.15` AND `capture_resistance_index > 0.15` simultaneously within 25-yr window
- **Sustained-over-time windows are part of the predicate semantics**: 25-yr and 50-yr windows recur. Schema must record window length on each predicate, not just threshold.
- **Non-European nodes before ~1600** carry: `legibility_coverage` uncertainty multiplier ≥ 2× AND `regime` field treated as low-confidence (Open Question 5).
- **Nodes with zero planetary-connectivity exposure** may not correctly register MM/DM/LM state; pre-contact Americas should be treated either as separate machine or as MM-equivalent with local periodization (Open Question 7).
- **Source citation is per-attribute**, not per-card — every state variable in the brief carries an inline source line.
- **Stepping resolution**: if LM operates on ~300-yr lifecycle, 25-yr stepping may need sub-stepping (Open Question 9). Schema should not hard-code step granularity.

## Tensions / deferred decisions

- **Q1: DM's characteristic institutions are unknown.** MM had nation-state, double-entry bookkeeping, division of labor, time-table, illustrated catalogue, celebrity-as-portable-influence. DM Day institutions cannot be populated by analogy. Schema must allow DM institution nodes to be empty/null without breaking validation.
- **Q2: LM motor is unknown.** Candidate is self-organized criticality / emergence-from-feedback; Rao is "mildly hostile" to cybernetics/autopoiesis traditions that would answer this. LM nodes must have `motor = null`.
- **Q3: LM class-relation dynamics unresolved.** Four-class structure may or may not persist; schema should not lock the class enum to {Monarch, Oligarchy, Technocracy, Workers} for LM.
- **Q4: Characteristic pathologies of Dawn/Day/Dusk phases not canon-fixed.** Do not assume energetic-zombie / intelligent-ghost / ennervated-necromancy as generic Dusk signatures — they may be MM-specific.
- **Q5: Non-Eurocentric periodizations unresolved.** Majapahit (~14th c.) as potential proto-MM foreclosed by colonialism; Rao gestures at India and Islamic world. Schema must allow alternative periodizations with confidence multipliers.
- **Q6: Fractal structure of machines** — can there be "thin" world machines at city- or industry-level? If yes, machine instances must allow non-civilizational scale.
- **Q7: Planetary connectivity as necessary condition.** Bronze Age tin trade as test case. Pre-contact Americas as either separate machine or MM-equivalent.
- **Q8: DM's push character lacks source mechanism.** Do NOT wire causal edges from a "push source" node — push forces are empirically-observed boundary conditions only.
- **Q9: Cycle-time acceleration → simulator stepping threshold.** Sub-stepping may be required for LM.
- **Q10: Gramsci Gap as a distinct phase?** Duration, symptom catalog, and distinguishing markers from both Dusk and Dawn are unspecified. Schema should provisionally allow `gramsci_gap` as a phase value but flag it as unresolved.
- **Undefined-but-referenced state variables in firing predicates**: `divergence_index` (M2), `legibility_overhead`, `coordination_yield_index` (M1 observable signal), inter-group `mutual_intelligibility` (DM→LM M1). These are referenced in mechanism logic but not formally defined in the variable tables — schema synthesis must either derive definitions or flag them as gaps.
- **Brief does NOT define** `pace_layer` or `gravitational_type` despite CLAUDE.md naming them as Wave-0-required schema fields. Wave 0 supplies `regime`, `machine_lifespan`, `motor` (via Q2), and the `[CANON]/[EXTRAP]` flag policy — but `pace_layer` and `gravitational_type` are not in this findings.md and must be sourced elsewhere or flagged as derived.

## Direct quotes worth preserving

- §"Authoritative timelines / Machine phase table": "MM ~800 yr; LM possibly ~300 yr. The simulator must support non-stationary cycle times."
- §"MM: legibility_coverage": "To control space, time, people, resources, goods and money, they had to be made readable."
- §"MM: cadastral_coverage": "The cadastre replaced complex ownership systems that had naturally evolved to deal with uncertainty with a simple one that made land ownership legible to the new bureaucracy."
- §"MM: mm_byproduct_load": "The machine creates more actors than it can integrate, more information than it can interpret, and more scale than it can narrate."
- §"DM: zombie_persistence_index": "Late Modernity = energetic zombie — massive energy, little evolutionary intelligence. Almost everything in current news headlines is late modern. Trumpism is late modern."
- §"DM: ontological_doubt_prevalence": "Accept the dread, avoid premature commitment, choose instead to live in ontological doubt while the nature of reality shakes itself out."
- §"DM: regime": "This field is **required on every machine node**."
- §"LM" intro: "**ALL LM variables**: mark [CANON] for direct Rao position, [EXTRAP] for reasonable extrapolation from canon. Downstream agents must preserve these flags. Rao: 'Resist the temptation to jump the gun on it.'"
- §"LM: capture_resistance_index": "Capture resistance is the zero-order property of liveness."
- §"LM: generative_ai_soc_proximity": "Poised between a divergent non-living process and a self-organized critical living process. Shoggoth-like."
- §"LM: new_nature_density": "New Nature = regimes of reality governed by technologically mediated laws that are nearly as inviolable, immutable, and persistent as those of nature."
- §"LM: liveness_temporal_coupling": "A process condition in which time tells memory how to grow, and memory tells time which way to point."
- §"LM: rewilding_fraction": "True liveness requires entanglement with death."
- §"LM: machine_lifespan": "**Required field for non-stationary cycle-time modeling.**"
- §"MM→DM Mechanism 3, on Don Quixote": "Quixote behaves impeccably within a dead symbolic system and chaos results."
- §"DM→LM Mechanism 4, Gramsci Gap" (citing Gramsci, Prison Notebooks 1929–35): "The old is dying and the new cannot be born; in this interregnum a great variety of morbid symptoms appear."
- §"Open questions / 8": "No mechanism specified for what does the pushing in the DM. … DM push forces must be treated as empirically-observed boundary conditions; do not wire causal edges from a 'push source' node."
- §"Open questions / 5": "Non-European nodes before ~1600 should carry `legibility_coverage` uncertainty multiplier ≥2× and `regime` field treated as low-confidence."
