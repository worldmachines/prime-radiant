# Notes — On-disk sources synthesis
# Covers: WHAT_THIS_IS.md, RESEARCH_AUDIT_BRIEF.md, Wave 0, Hidalgo, Geels, Perez, Castells, Latour, DeLanda, Brander, matiswiki MM/DM/LM

---

## 1. Structural prediction framing (WHAT_THIS_IS.md)

Core purpose: predict "the shape of institutions" that will emerge from the current substrate. Not event-level forecasting. "Comparative anatomy" model, not weather forecasting.

Training move: hand-author MM machine cards → train system to predict DM emergences → apply forward (DM→LM). Key falsifiability test: train on MM through 1900, predict DM emergences 2000–2025, check against reality.

Failure modes acknowledged: LM may not generalize from MM→DM pattern; card granularity may be wrong; model may learn shallow features (year ranges, not operational signatures); LLMs may not be the right substrate.

---

## 2. Task taxonomy (RESEARCH_AUDIT_BRIEF.md §6.4) — CRITICAL

| Task | Mode | Purpose |
|------|------|---------|
| (a) Generate stubs | PRIMARY | Given MM cards, emit `<|new_machine|>` stubs for DM emergences |
| (b) Score plausibility | Primary eval | Score 0–1 plausibility of candidate card against context |
| (c) Classify era/phase | Sub-eval | Given unlabeled card, predict era/phase |
| (d) Predict transition timing | Sub-eval | Predict when MM-Day machine enters Dusk + successor appearance |

Generators serve task (a) primarily. Task (b) uses density ω. Tasks (c)/(d) are competence-floor gates.

Cross-era coupling types (§2): zombie_dependency | adapted_inheritance | hostile_inheritance | parasitic_extraction | substrate_provision

---

## 3. Wave 0 — key variables for generators

**Heretic-finder inputs:**
- `heretic_density`: fraction high-status actors oriented toward Dawn Machine. Signature: 0.001 (1650/Spinoza) → 0.01 (1780/Hume-Smith) → 0.10 (2000)
- DM-Dawn heretic threshold: `heretic_density > 0.05` AND `divergence_index > 0.20`
- LM lock-in threshold: `heretic_density > 0.20`
- MM Day turn-on (1600 ± 25): 6 markers turn on simultaneously

**Bug→feature inverter inputs:**
- `mm_byproduct_load`: enum {low, moderate, high, critical}. Three byproducts: excess agency, excess information, excess scale
- `excess_complexity_index`: count of distinct actor types beyond narration (~4 at 1200 → ~1000s by 2000)
- `narrative_coherence`: float [0,1]. Peak ~0.75 (1700–1850) → ~0.15 by 2025
- `fiat_progress_credibility`: peak ~0.85 (1800–1950) → ~0.05 by 2025

**Machine-space adjacency inputs:**
- `pluralism_index`: Shannon entropy of identity formations (DM core optimization signal)
- `push_fragmentation_count`: independent innovation centers without shared telos

**Transition mechanisms used in generators:**
- Mechanism 2 (Institutional Bifurcation): heretic threshold; DM shelters actors inside MM
- Fires when: `heretic_density > 0.05` AND `divergence_index > 0.20`

DM→LM mechanisms (all [EXTRAP]):
- Mechanism 1: AoP saturation → LM required
- Mechanism 2: `plasticity_demand > 3.5` sustained
- Mechanism 3: GenAI crosses SOC threshold (`generative_ai_soc_proximity > 0.70`)
- Mechanism 4: Rewilding becomes structural (Gramsci Gap activates)

---

## 4. Hidalgo — can_produce_next predicate (direct template)

**Signature**: `can_produce_next(polity, product, year, theta=0.20) → (feasible: bool, reasons: list[str])`

**Density ω formula**: `ω(c,p) = Σᵢ xᵢ·φ(i,p) / Σᵢ φ(i,p)` — weighted fraction of existing basket items proximate to candidate product.

**Proximity φ(p,p')**: minimum of pairwise conditional co-export probabilities. Takes minimum to correct asymmetry between ubiquitous and rare.

**Key guards**: density < θ → LOW_DENSITY; max φ < 0.30 → ISOLATED; product PCI > 1.0 and ECI < 0.50 → ECI_TOO_LOW.

**Worked example (Vietnam 2010 → Semiconductors)**: density ω ≈ 0.11 < θ=0.20. Returns False with three reasons. Correct path: basic components → consumer electronics → semiconductor packaging.

**Generalizability**: The machine-space lift replaces:
- `product_basket` → set of existing machine couplings
- `φ(product, product)` → φ(machine-coupling-feature, machine-coupling-feature)
- `ω(polity, product)` → density of seed machine's coupling set intersecting candidate's expected coupling set

**Core insight**: capabilities = know-how (tacit, embodied, not codifiable). The ECI measures structural network depth, not GDP. Product-space has core-periphery: core = machinery/chemicals/electronics (densely interconnected); periphery = agriculture/garments/mining.

---

## 5. Geels — niche emergence and LM landscape sensor

**Pathway typology** (niche readiness × landscape pressure):
- Transformation: incumbents adapt; niche LOW; pressure MODERATE
- Reconfiguration: symbiotic absorption; niche MEDIUM; pressure SUSTAINED
- Technological substitution: niche MATURE; pressure STRONG+discrete
- De-alignment/re-alignment: shock collapses regime; niche LOW at shock; pressure SUDDEN+STRONG

**Heretic-finder hook (Case 3 — Spinoza/Bayle/Hume circles)**:
- Protected by Dutch commercial tolerance + exile geography + informal patronage
- Selection criteria: logical consistency + empirical observation (vs. orthodoxy + political loyalty)
- Geels level = niche; sheltered by structural gaps in MM enforcement
- This IS the Geels case study of heretic-as-niche-within-regime

**LM landscape sensor** (all [EXTRAP]):
- Signal 1: `capture_resistance_index > 0.25` for >25 yr
- Signal 2: `self_organized_criticality_proximity > 0.50` rising
- Signal 3: `liveness_temporal_coupling > 0.55`
- Lock-in: `heretic_density > 0.20` (analogous to DM's 1740–1790 milestone)

**Geels→Generators hookup**: Transformation pathway = heretic operating inside Day-Machine regime; De-alignment = when heretic threshold fires and disrupts regime.

---

## 6. Perez — TEP phase-substitution

**tep_phase_to_wm_transition_probability lookup**: Used to bias generator proposals.
- At tep5_ict / turning_point: DM-Day H; LM-Dawn L
- At tep6_ai_biotech [EXTRAP] / frenzy: DM-Day H; LM-Dawn H
- At triple_alignment_flag True: boost H → VH in MM-Dusk/DM-Day columns

**Key for bug→feature inverter**: TEP Installation period (Irruption+Frenzy) = era when byproducts accumulate fastest; Turning Point = when they flip to features of the new regime. The Turning Point is the institutional moment of byproduct inversion.

**Multiple concurrent paradigms at era boundaries**: TEP 5 turning_point (~2001–?) coincides with MM-Dusk + DM-Day + LM-Dawn simultaneously.

---

## 7. Castells — RVSI as DM Day turn-on observable

**RVSI formula**: 0.5×internet_penetration + 0.3×digital_media_share + 0.2×social_media_penetration
- DM Day fires when RVSI > 0.40 for a polity
- Global RVSI crossed threshold ~2015–2018 → aligns with Wave 0 DM Day turn-on

**Identity composition simplex**: (legitimating, resistance, project). Project identity ≈ Divergentist DM logic; resistance identity (communal) ≈ Metamodern.

**LM informational signature** [EXTRAP]: "Real Autonomy" — where DM = real virtuality (reality captured by networked symbol systems), LM = information constitutively tied to living process producing it; `programmer_machine_id = null` (self-organized, not designed).

**Bug→feature inverter hook**: DM bugs (overrepresentation, compression without loss of liveness, programmer-elite capture of flows) → LM features (self-organized flows without programmer_machine_id).

---

## 8. Latour — translation_event as heretic mechanism

**Translation**: 4-moment process (Problematization → Interessement → Enrolment → Mobilization → Stabilized|Betrayed)

**Heretic as counter-translation agent**: A heretic disrupts the OPP of the Day Machine by establishing a rival problematization: "if you want X (liveness/variety/capture-resistance), pass through me (the heretic), not through the Day Machine." The heretic's translation either stabilizes (→ Dawn Machine founder) or is betrayed (→ no structural change, martyr).

**Purification index**: `purification_index ↑` → `mm_byproduct_load` accumulates faster. Direction: HIGH purification → unacknowledged hybrid proliferation → all three MM byproducts simultaneously. This is the causal link for bug→feature: byproducts are unacknowledged hybrids that eventually can't be suppressed.

**OPP strength**: `opp_strength: float [0,1]`. High = indispensable node. Heretic reduces host Day Machine's OPP strength by providing alternative route.

---

## 9. DeLanda — territorialization/coding = bug detection

**Assemblage axes**: territorialization (T) [0,1] + coding (C) [0,1]
- MM Day: (~0.80, ~0.85) = strata (rigid, self-reproducing)
- MM Dusk: (~0.80, ~0.45) = high-T + low-C = "energetic zombie" (territory without functioning code)
- DM Day: (~0.30, ~0.28) = classic assemblage (fluid, improvised)
- LM Dawn [EXTRAP]: (~0.45, ~0.15) = low-C but regrouping T around capture_resistance_index

**Bug as coding-overload**: When C ≈ 0.85 (MM Day strata), the coding becomes overloaded — more law → rigidity without legitimacy. The MM bugs ARE high-C breakdowns. DM features ARE decoding events: `decode(MM-code, ΔC)` → DM feature.

**Line_of_flight as Dawn Machine inception**: LM-Dawn machines break free from MM/DM coding regimes via line_of_flight events, then reterritorialize at low-C around `capture_resistance_index`. [EXTRAP]

**Key for bug→feature generator**: Inversion mechanism (b) "byproduct-becomes-substrate" = `decode(-ΔC)` on the relevant MM coding operation. The DeLanda formalism makes the inversion mechanism precise.

---

## 10. Brander — Stage 5 is where generators live

**7-stage pipeline**: Stage 5 = "SCENARIO DEVELOPMENT" where LLM edit agent proposes Bryant graph edits.

Stage 5 reads: `quadrant_scenarios, Bryant full graph, CCA_MATRIX (Ritchey), Dator score_*() functions`
Stage 5 writes: `developed_scenarios: list[DevelopedScenario {quadrant, archetype, graph_diff: list[EditOp], narrative_summary, state_variable_trajectory}]`

**The three generators inhabit Stage 5's graph_diff construction**. They are subroutines within the LLM edit agent's proposal step:
1. Heretic-finder: seeds `<|new_machine|>` candidates from within existing Day-Machine cards
2. Bug→feature inverter: prunes/validates candidates against current bug-set
3. Adjacency: ranks candidates by ω density against existing machine corpus

**Cynefin mode for LM-Dawn**: `Act → Sense → Respond`; novel practice required; stabilization through imposed order fails. Generators must produce candidates that are robust across futures (Stage 7 wind-tunneling).

**STEEPED P (Political) and E (Ethical) signals**: `heretic_density`, `capture_resistance_index`, `ontological_doubt_prevalence` — all generator-relevant variables are already STEEPED scan targets.

---

## 11. Matiswiki MM/DM/LM — key phrases for generators

**MM**: "creates more actors than it can integrate, more information than it can interpret, and more scale than it can narrate" — three byproducts in one sentence.

**DM heretics**: Hume and Smith took religion entirely out of their professional work and "faced minimal institutional cost" — DM Dawn already strong enough to protect. "Real heretics, not Thielean ersatz heretics."

**Spinoza**: "first and most feature-bearing commits" to DM logic. Brussels example: bracket + variety + ontological doubt = DM first-commit fingerprint.

**DM core**: "treating bugs as features. Messiness, plurality, and contradiction are not errors to be corrected but the expected texture of the machine's operation." — This is the inversion mechanism articulated as DM identity.

**LM**: "self-organized critical living process. Shoggoth-like basically." Cusp tech = GenAI crossing SOC threshold. Open question: LM motor = unknown ("self-organization suggests emergence from feedback?").
