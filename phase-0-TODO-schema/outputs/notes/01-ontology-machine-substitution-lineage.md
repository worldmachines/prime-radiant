# Notes — research/01-ontology/machine-substitution-lineage/findings.md

## Source

Machine-Substitution Lineage Mechanism (Wave 6 post-reframe) — defines the operational rule for when a cross-snapshot trajectory remains the SAME Machine card vs. when it must spawn a NEW card with an `identity_lineage_id` pointing back to a predecessor. Covers the typology-break discrimination rule, the 8-value `succession_type` enum, lineage DAG semantics, and composition with Bryant `plasticity`, DeLanda `coding`, Geels `transition_pathway`, and Latour `black_box_depth`. Includes worked chains for joint-stock company, university, central bank, military, and information substrate.

## Entities the schema must represent

- **Machine card** (existing — class by default per RESEARCH_AUDIT_BRIEF §6.1) — but now with new fields supporting lineage. Within-card evolution is captured by snapshots; cross-card lineage by a separate edge layer.
- **LineageEdge** (implicit relation between Machine cards): connects a successor card to its immediate predecessor(s). Carries `succession_type`, `succession_date_range`, `typology_break_pattern`. Edges form a directed acyclic graph (NOT a tree — merger and branching both supported).
- **Identity cluster** (UUID): all cards in a single identity chain share one `identity_lineage_id`. Cluster ID enables `GET /lineage?identity_lineage_id=X` to return all cards in the chain without traversal.
- No new node types are added; lineage is encoded as cluster id + edge fields on Machine.

## Relations the schema must encode

- **`successor_of: list[str]`** on Machine — machine_id(s) of immediate predecessor(s). List (not scalar) supports the **merger** case (two predecessors fuse into one successor).
- **`preceded_by: list[str]`** on Machine — machine_id(s) of immediate successor(s). List supports the **branching** case (one predecessor spawns ≥2 simultaneous successors).
- **`identity_lineage_id: str`** — shared UUID identifying the full cluster.
- **DAG, not tree**: enforced acyclic by temporal ordering (lineage edges always go from earlier to later year-ranges).
- **Lineage edge vs. CrossEraCoupling edge** (CRITICAL DISTINCTION):
  - **Lineage edge** (`successor_of`): an IDENTITY claim. "This card IS the successor of that card — same institutional identity, new typology."
  - **CrossEraCoupling** (`adapted_inheritance`, `substrate_provision`, etc.): a FUNCTIONAL DEPENDENCY claim. "This card DEPENDS ON or INHERITS FROM that card for substrate, infrastructure, or legitimacy."
  - These are different in kind: many machines have `adapted_inheritance` to MM machines they are NOT lineage successors of (a DM open-source project adapts from MM copyright law without being copyright's successor). Both fields populated on successor cards.
- **Era boundaries do NOT automatically force lineage breaks**. A single card can span MM-Dusk and DM-Day (JSC-Platform). The criterion is always structural typing, not era membership.

## Attributes / state variables

- `identity_lineage_id: str` — UUID, cluster identifier.
- `successor_of: list[str]` — predecessor machine ids.
- `preceded_by: list[str]` — successor machine ids.
- `succession_type: SuccessionType` — enum from §2 (8 values, see below).
- `succession_date_range: tuple[int, int]` — year-range of the typology break event. Most breaks span 5–20 years (JSC-Mercantile → Industrial spans 1844–1862 across four UK acts). Schema should encode as range, not point.
- `typology_break_pattern: list[str]` — one or more of the six canonical patterns (see Vocabularies). Multi-valued because real breaks often combine patterns.

Existing fields composed in by the lineage rule (read, not added):
- Bryant `plasticity` — `rigid` + high landscape pressure → lineage break (machine cannot adapt in-place); `plastic` + same pressure → within-card snapshot evolution.
- DeLanda `coding` (C) — decisive lineage axis. High C: grammar stable → within-card snapshot. Coding collapse (line_of_flight: C drops 0.4–0.8 in one tick): grammar generating outputs has fundamentally changed → spawn new card. **`coding collapse → lineage break; territorialization loss alone ≠ lineage break`** (territorialization-only loss is zombie-vestigial state).
- DeLanda `territorialization` — high-T + low-C = MM-Dusk zombie → `vestigial` succession_type.
- Latour `black_box_depth` — deep black-boxing hides internal coding drift (crypto-continuation mechanism); crisis/betrayal opens box.
- Latour `purification_index` + Wave-0 `mm_byproduct_load` — high purification + critical byproduct load → suppressed hybrids demand representation → lineage break opportunity window.

## Vocabularies / enums

- **`SuccessionType`** (refined 8-value enum, REPLACES the proposed `{evolution | substitution | adaptation | hostile_takeover}` which was under-specified — `evolution` dropped because gradual change is within-card):
  - `substitution` — niche matures and displaces predecessor; predecessor enters Dusk. Distinguishing test (vs. `hostile_takeover`): niche was independent; predecessor expired, not captured. Example: JSC-Industrial replaces JSC-Mercantile; standing armies replace mercenary companies.
  - `adaptation` — predecessor restructures in response to pressure; restructured form requires new card. Test (vs. within-card snapshot): requires ≥1 substrate or coupling-typology shift, not just quantitative change. Example: University-Humboldtian; CentralBank-Fiat post-1971.
  - `hostile_takeover` — successor captures and restructures predecessor's infrastructure; predecessor dissolves into successor. Test (vs. `substitution`): predecessor did not expire independently. Example: MM state apparatus repurposed for DM logic (speculative, rare).
  - `branching` — one predecessor spawns ≥2 simultaneous successor cards; all share lineage_id. Test (vs. `substitution`): substitution has one clear winner; branching has parallel viable successors. Example: Military-DroneAndCyber branching alongside state professional armies.
  - `merger` — two distinct predecessor cards fuse into one successor card. Test (vs. `substitution`): two inputs, one output. Example: Print + broadcast → platform-media after 1995.
  - `vestigial` — predecessor persists as Dusk zombie while successor takes function; both coexist. Test (vs. `substitution`): predecessor does NOT dissolve. Example: University-Medieval legal shell persisting while Platform performs function.
  - `crypto-continuation` — successor is structurally continuous with predecessor but denies the genealogical link. Test (vs. `substitution`): link is unacknowledged or actively denied. Example: open-source projects performing JSC-Platform functions while denying corporate identity; Hume/Smith seeding DM inside MM shell.
  - `de_alignment_reconfig` — shock collapses predecessor before successor is ready; interregnum; eventual re-alignment. Test (vs. `branching`): branching produces stable parallelism; this produces interregnum then convergence. Example: horse-to-car 1880–1920; MM legitimacy collapse 2000–2025.

- **Six canonical `typology_break_pattern` values** (multi-valued list field on Machine):
  - `substrate_replacement` — `substrate` field changes type entirely (corporeal → incorporeal). Ex: JSC-Industrial (corporeal) → JSC-Platform (incorporeal+semiotic).
  - `substrate_addition` — new substrate type added to set (corporeal → corporeal+cognitive). Ex: JSC-Mercantile (corporeal) → JSC-Industrial (corporeal+cognitive).
  - `input_set_replacement` — dominant input category replaced entirely. Ex: state charter → statutory registration (JSC-Mercantile → JSC-Industrial).
  - `output_category_replacement` — primary output changes category. Ex: trade rents → industrial goods → data extraction (across all three JSC cards).
  - `coupling_typology_shift` — constitutive relationship changes partner. Ex: state-constitutive → market-regulatory → platform-network (JSC chain).
  - `operational_grammar_collapse` — `coding` undergoes line_of_flight; rule-set generating outputs is no longer recognizable. Ex: Federal Reserve post-1971 (gold-backed → inflation-targeting).

- **`transition_pathway` ↔ lineage_type mapping** (Geels MLP integration):
  - `transformation` → within-card snapshot (incumbents adapt; regime survives).
  - `reconfiguration` → within-card snapshot (symbiotic additions; architectural drift only).
  - `technological_substitution` → cross-card `succession_type: substitution`.
  - `de_alignment_re_alignment` → cross-card `succession_type: de_alignment_reconfig` or `branching`.

## Constraints

- **Base discrimination rule (BR)**: Same Machine across snapshots if and only if (a) the typed schema fields — input/output categories, substrate set, `machine_type`, and coupling typology — remain identifiable through human reading across the entire trajectory, AND (b) the operational grammar (DeLanda `coding`) remains recognizable. Any structural break on these axes spawns a new card.
- **Rule calibration — withhold the break when**:
  - Change is quantitative within a stable category (10k → 10M investors; 100 → 50,000 students) — snapshot update, not break.
  - Substrate addition without replacement (new substrate enriches, prior substrate's outputs still dominant) — not a break; the break fires only when new substrate's logic *displaces* prior as dominant input/output organizer.
- **Acyclicity** enforced by temporal ordering on lineage edges.
- **DAG, not tree**: `successor_of` and `preceded_by` are `list[str]` (not scalar).
- **Same `identity_lineage_id`** must be inherited by all cards in a chain, even across branching.
- **Cross-era couplings on every era-spanning successor card**: must declare its couplings to still-active prior-era machines. For JSC-Platform: `adapted_inheritance` → JSC-Industrial; `substrate_provision` → MM-state; `zombie_dependency` → MM-financial-system.
- **Minimum break threshold (proposed calibration, OPEN)**: require ≥2 of the 6 patterns to fire simultaneously, OR require primary output category to change. Needs empirical testing.
- **Failure modes** (discrimination tests for false continuity / false lineage):
  - Failure 1 (shared name + zombie persistence): test — remove name and charter; can an expert classify the two time-points as same Machine type from inputs/outputs/coupling alone? Federal Reserve 1913 vs. post-1971 fails this test → genuine break.
  - Failure 2 (functional analogy as false lineage): test — is there a causally continuous institutional custody chain (records, buildings, staff)? Holy Roman Empire ↛ Roman Empire (no chain) → NOT lineage.
  - Failure 3 (crypto-continuation as misclassification): test — what era's logic does the dominant coupling target? Hume/Smith institutional address (Scottish universities) ≠ coupling typology (DM-Dawn network); coupling typology wins.
- **Three ambiguity zones** in the rule (documented):
  - **Crypto-continuation**: legal shell continuous, core coupling typology shifted. Disambiguation: primary output category test.
  - **Zombie persistence**: territory (T) high, grammar (C) low. NOT same Machine; Dusk-card + successor with `succession_type: vestigial`.
  - **Branching without dominant successor**: multiple candidate successors, none dominant. Resolution: spawn multiple successor cards pointing to same predecessor; lineage DAG branches.

## Tensions / deferred decisions

- **Minimum break threshold OPEN**: "any pattern" may be too permissive. Proposed: require ≥2 patterns OR primary output category change. Empirical calibration pending.
- **`succession_date_range`**: spans 5–20 years typically; encode as `tuple[int, int]` not single year — already accepted.
- **Granularity underdetermines breaks**: typing is partly a function of description granularity. Resolution stated: rule applies at the *class* level (cards are classes by default). Question is whether class-level typing is stable, not whether any component has changed.
- **Interregnum without clear winner**: in `de_alignment_re_alignment`, predecessor-Dusk and multiple candidate successor cards coexist for decades. Convention: candidate cards flagged `world_machine_phase = dawn` + `succession_type = de_alignment_reconfig (candidate)` until re-alignment.
- **Crypto-continuation detection cost**: name/shell-based tests fail; must probe primary coupling directly. Computationally expensive.
- **Stiegler failure condition [EXTRAP]**: LM-era machines may lack institutional shell entirely; lineage propagates through inscribed technical memory (epi-phylogenesis). If re-internalization mechanism breaks (proletarianization), lineage terminates. Mark LM lineage chains [EXTRAP].
- **Training-signal separation**: within-card snapshot evolution vs. cross-card lineage succession are distinct prediction tasks; risk of model learning year-range heuristics rather than structural typing. Mitigation: include adversarial cases.
- **`evolution` enum value dropped**: gradual change is within-card by definition; if change triggers cross-card, it has a discrete event and belongs in `substitution` or `adaptation`.

## Direct quotes worth preserving

- Base rule (refined): "Same Machine across snapshots if and only if the typed schema fields — input/output categories, substrate set, `machine_type`, and coupling typology — remain identifiable through human reading across the entire trajectory. When any of these axes undergoes a structural break, spawn a new card with `identity_lineage_id` pointing back to the predecessor and `succession_type` on the lineage edge."
- "Territory without grammar is a zombie, not the same Machine."
- DeLanda mapping (load-bearing): "`coding collapse → lineage break; territorialization loss alone ≠ lineage break`."
- On lineage vs. CrossEraCoupling: "Lineage edge marks identity; the coupling edge marks functional dependency. Both fields should be populated on successor cards."
- "Era boundaries do not automatically force lineage breaks. A single card can span multiple eras." (JSC-Platform spans MM-Dusk and DM-Day as one card.)
- Closest-Continuer Theory mapping (Nozick → Machine scale): "The successor card is whichever candidate scores highest on structural-typing closeness and clears a minimum threshold. In branching (tie), BOTH get cards — neither IS the predecessor; both CONTINUE it."
- Parfit insight: "what matters is degree of Relation R (structural-typing continuity), not strict numerical identity as a further determinate fact."
- Bryant plasticity reading: "Rigidity is both a within-card stability signal AND a lineage-break predictor. Both readings are correct simultaneously."
- Discrimination test for shared-name failure: "Remove the name and legal charter. Could a domain expert reading only the input/output/coupling descriptions at two time points classify them as the same Machine type? If no: lineage break required."
