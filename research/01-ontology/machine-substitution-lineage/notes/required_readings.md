# Notes: Required Readings Synthesis

## WHAT_THIS_IS.md + RESEARCH_AUDIT_BRIEF.md (core reframe)

**Project purpose**: Cross-era structural prediction. Train on MM cards to predict DM emergences; DM → predict LM. Unit of prediction = institutional class, not event.

**Discrimination rule** (§3.3 verbatim):
> "Same Machine across snapshots if and only if the typed schema fields (input/output categories, substrate set, machine_type, coupling typology) remain identifiable through human reading across the entire trajectory. Once the structural typing breaks, spawn a new card with a lineage link."

**JSC worked example** (§3.4):
- JSC-Mercantile (1602–1850, MM-Dawn→Day): substrate=corporeal+social; inputs: state charter, private capital, ship expertise; outputs: monopoly trade rights, dividends, geopolitical projection
- → succeeded_by (substitution) JSC-Industrial (1850–1980, MM-Day→Dusk): substrate=corporeal+social+cognitive; inputs: public capital via exchange, limited liability statute, industrial labor; outputs: infrastructure, wages, share-price returns
- → succeeded_by (substitution+substrate-jump) JSC-Platform (1980–present, MM-Dusk→DM-Day): substrate=incorporeal+cognitive+semiotic; inputs: network-effect data, equity-as-compensation; outputs: market dominance, data extraction, shareholder value

**succession_type proposed enum**: {evolution | substitution | adaptation | hostile_takeover}
**Candidates to add** (from brief.md): branching, merger, vestigial, crypto-continuation

**identity_lineage_id**: pointed at across typology breaks; shares legal/conceptual identity

**Typology-break patterns enumerated in RESEARCH_AUDIT_BRIEF §3.1**:
- Substrate addition: corporeal → corporeal + cognitive
- Substrate replacement: corporeal → incorporeal
- Input-set expansion: state-charter capital → equity-exchange capital
- Input-set replacement: manual labor → cognitive labor
- Output category replacement: geopolitical projection → data extraction
- Coupling typology shift: asymmetric monopoly → network-effect platform

---

## Wave 0 (world-machines-eras/findings.md)

**Transition mechanisms** load-bearing for lineage:
- Mechanism 1 (Excess Load Threshold): `mm_byproduct_load = critical` + `narrative_coherence < 0.35` → replacement not repair
- Mechanism 2 (Institutional Bifurcation): heretics inside MM become founders of DM Dawn
- Mechanism 5 (class-agency saturation): machine's structural work complete when six relations at parity

**Zombie persistence**: `zombie_persistence_index` = MM forms persisting in DM Day. Implies "vestigial" successor type — predecessor survives as zombie while successor takes function.

**Gramsci Gap**: "old is dying, new cannot be born" — the interregnum IS the lineage-break moment for most Machines.

**Machine lifespan acceleration**: ~100,000 yr Paleolithic → ~300 yr LM — faster era cycling implies shorter lineage chain intervals

---

## Bryant onto-cartography/findings.md

**Plasticity**: `rigid | plastic`
- Rigid: Day Machine (consolidated, fixed roles, complicated regime). High gravitational_type = bright. Rigidity = BOTH within-card stability indicator AND typology-break trigger (rigid machines cannot adapt in-place; when landscape pressure exceeds rigid buffer, they break)
- Plastic: Dawn Machine (reorganizing, rogue/dark gravitational type). Plastic machines can absorb pressure and adapt without typology break.

**Key inference**: `plasticity = rigid` + high landscape pressure → triggers lineage break rather than in-place adaptation. `plasticity = plastic` → same pressure → in-place snapshot evolution.

**EditOp `split_machine`**: A Machine splits into parts — maps to "branching" in lineage. Parts collectively inherit all external paths.

**EditOp `merge_machines`**: Two Machines fuse — maps to "merger" in lineage. Result inherits union of external paths.

**Gravitational_type degradation**: `bright → satellite → dim` during Dusk = **within-card snapshot evolution**. When it degrades to dark + line_of_flight → potential lineage break.

**Bryant's genetic map**: `GET /lineage/{machine_id}?depth=N` = temporal DAG of predecessor machines. This IS the lineage_id structure.

---

## DeLanda assemblage/findings.md

**Territorialization (T) + Coding (C)** as the typology-break axis:
- High-T + High-C (strata): MM Day = (~0.80, ~0.85). Identity stable; within-card snapshots.
- High-T + Low-C (zombie): MM Dusk = (~0.80, ~0.45). Institutions persist; codes lose legitimacy. Territory stays, grammar collapses.
- Low-T + Low-C (assemblage): DM Day = (~0.30, ~0.28). Both T and C drop.

**Line_of_flight**: "discontinuous phase-boundary break. Not gradual drift — a rapid event." DeLanda's key mechanism for typology break. In the time-unrolled DAG: shock equation at one tick. T drops by 0.4–0.8 shock_magnitude.

**Critical insight**: DeLanda's coding is the "grammar" of a machine's operations. When coding collapses (decoding event), the machine's operations are no longer recognizable as continuations of the prior typology → lineage break triggers. This is more precise than just "substrate changes."

**Decoding breaks identity when**: `coding` drops below a threshold such that the machine's output-generating grammar is no longer the same grammar. The substrate (T) may persist (institutions still exist, buildings still stand) but the code has changed — this IS a typology break.

**Key mapping**: DeLanda's "Markets and Antimarkets" essay: antimarkets (Braudel capitalism) ≈ high-T/high-C strata = Machine with stable coding; markets (meshwork exchange) ≈ low-T/low-C = plastic machine. MM→DM secular deterritorialization + decoding event.

---

## Geels MLP/findings.md

**transition_pathway** enum: `transformation | reconfiguration | technological_substitution | de_alignment_re_alignment`

**Mapping to lineage types**:
- `transformation`: incumbents adapt internally. **→ Within-card snapshot evolution**. No lineage break.
- `reconfiguration`: symbiotic niche innovations absorbed sequentially. **→ Within-card snapshot evolution** (gradual architectural change). No lineage break unless threshold crossed.
- `technological_substitution`: niche breaks through and replaces regime. **→ Cross-card lineage succession** (substitution type). Old card enters Dusk; new card emerges with lineage link.
- `de_alignment_re_alignment`: shock collapses regime before niche ready. **→ Cross-card lineage succession** (potentially multiple branching successors). Extended Gramsci Gap before re-alignment.

**De-alignment/re-alignment** IS the mechanism for multiple-branching lineage: the JSC-Mercantile → JSC-Industrial transition was a de-alignment/re-alignment event (collapse of mercantile monopoly charter logic, multiple industrial forms competing, re-alignment around limited liability + stock exchange). Implies `succession_type = de_alignment_reconfig` as a possible lineage type.

**Pathway sequencing**: transitions can begin as transformation, shift to reconfiguration, tip to substitution. This means within-card evolution can BECOME a cross-card lineage break mid-process.

---

## Perez TEP/findings.md

**tep_paradigm + tep_phase**: Paradigm shift = potential typology break for the machines that are paradigm-constitutive.

**Key insight**: Paradigm shifts don't necessarily mean lineage breaks for ALL machines — only for machines whose substrate or coupling typology is constituted by the paradigm. The joint-stock company underwent typology breaks at paradigm shifts; the university mostly didn't (paradigm-adjacent, not paradigm-constitutive).

**TEP turning points** correlate with lineage breaks: major typology breaks cluster at Turning Points (financial crash → institutional reorganization → new typology established). 1848 = TEP2 turning point = JSC Industrial typology crystallizes. 1929–45 = TEP4 turning point = modern corporation (Berle-Means separation) crystallizes. 2001–2025 = TEP5 turning point = Platform typology crystallizes.

**Proto-paradigm Commercial Revolution (1290–1345)**: Bardi/Peruzzi collapse at the Turning Point. Pre-JSC (trading consortium) → JSC-Mercantile is a lineage break triggered by a proto-paradigm turning point.

---

## Latour ANT/findings.md

**translation_event**: Process by which network formation occurs. A Machine achieves stable identity when translation is stabilized — `current_moment = stabilized`. When betrayed, the identity breaks.

**purification_index**: High purification = hybrid proliferation is suppressed and accelerated simultaneously. When purification declines AND mm_byproduct_load = critical → lineage break opportunity.

**black_box_depth**: Deep black-boxing = stable Machine identity (high coding, high T). Crisis = box opening = T and C decline → potential lineage break.

**Key insight for lineage discrimination**: A Machine that has been deeply black-boxed (high `black_box_depth`) can undergo a `translation` betrayal event — what looked like a stable identity (VOC, Federal Reserve, University) is revealed to have changed its core operations. This is the mechanism for the "crypto-continuation" failure mode: the black box prevented observers from detecting the typology break.

**OPP strength**: High `opp_strength` = Machine is an Obligatory Passage Point = everything must route through it = bright gravitational type. When alternative routes appear, `opp_strength` declines → possible lineage break (successor takes the OPP role, predecessor becomes vestigial).

---

## SYNTHESIS.md

**EditOp `transition_event`**: carries `transition_pathway` from Geels when it changes `world_machine_phase` or `geels_level`. This is the hook for lineage break events.

**New fields needed** (not in current schema):
- `identity_lineage_id`: cluster ID or chain pointer
- `succession_type`: enum for lineage edge
- `phase_snapshots`: dict of (era, phase, year_range) → MachineState

**What the schema does NOT have** that we need:
- Per-Machine lineage tracking (the discrimination rule is a schema-design decision, not just a research question)
- `succession_type` enum values
- Branching/merger/vestigial/crypto-continuation lineage types

---

## Matiswiki (modernity-machine, divergence-machine, liveness-machine)

**MM engineers** (Fugger, Wedgwood, Voltaire): each represents a legibility intervention that is a within-era within-card evolution — all fall under the same Machine type (financial legibility machine, industrial machine, epistemic machine). No lineage break between Fugger 1500 and central banking 1600 — it's a snapshot evolution within the same MM financial-order Machine.

**DM heretics inside MM** (Hume/Smith): operating "quietly in the background of the noisy modernity machine." This is the CRYPTO-CONTINUATION failure mode operationalized — Hume appears to be an MM-compatible actor but is actually seeding DM logic inside MM institutions. Crypto-continuation danger: an analyst categorizes Hume's output as an MM card (Scottish Enlightenment philosophy) when it should be the seed of a DM-Dawn card.

**LM**: "Resist the temptation to jump the gun on it." All LM lineage speculation = [EXTRAP].

---

## Key synthesis points for findings.md

1. **Discrimination rule has two axes**: (a) structural typing break (substrate, input/output categories, coupling typology) AND (b) operational grammar break (DeLanda coding collapse). A machine can have a substrate jump WITHOUT a coding collapse (substrate addition only) → might not trigger lineage break. A machine can have a coding collapse WITHOUT substrate change → does trigger lineage break.

2. **Geels pathway → lineage type mapping**: transformation/reconfiguration → within-card; technological_substitution → cross-card succession; de_alignment_reconfig → cross-card branching.

3. **Plasticity as gating mechanism**: plastic machines absorb pressure within-card; rigid machines force pressure to produce lineage breaks.

4. **Bryant's `split_machine` + `merge_machines`** = lineage branching + lineage merger at the EditOp level.

5. **Latour black-box depth** = identity stability indicator; crisis/betrayal = box-opening = lineage break opportunity.

6. **Crypto-continuation**: The Hume/Smith example — actors can operate DM logic inside MM cards. This is the "false lineage" failure mode: a card appears to be an MM machine but is actually seeding a DM successor. Discrimination test: check if core coupling typology is to MM-regime machines or to DM-niche machines.
