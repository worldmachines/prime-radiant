# Findings — Machine-Substitution Lineage Mechanism

**Agent**: Wave 6 (post-reframe) / 01-ontology / machine-substitution-lineage
**Branch**: `agent/machine-substitution-lineage`
**Date**: 2026-05-23
**Canon confidence**: HIGH for historical chains and discrimination rule; MEDIUM for succession_type enum semantics; [EXTRAP] for all LM-era lineage claims

---

## 1. Discrimination Rule — Operational Formalization

### 1.1 The Base Rule (RESEARCH_AUDIT_BRIEF §3.3, refined)

> **Same Machine across snapshots if and only if** the typed schema fields — input/output categories, substrate set, `machine_type`, and coupling typology — remain identifiable through human reading across the entire trajectory. When any of these axes undergoes a structural break, spawn a new card with `identity_lineage_id` pointing back to the predecessor and `succession_type` on the lineage edge.

The two necessary conditions are:

**(a) Structural typing continuity**: The typed schema categories (inputs: what kinds of things flow in; outputs: what kinds of things flow out; substrate: inanimate/animate/cognitive/social/semiotic; machine_type: corporeal/incorporeal; coupling typology: who the machine constitutively depends on) remain identifiable as instances of the same categories across the trajectory. Not that the quantities stay the same — they can shift dramatically within snapshots — but the *type* is still recognizable.

**(b) Operational grammar continuity** (DeLanda `coding`): The machine's core grammar — the rule-set that generates its outputs from inputs — must remain recognizable. A machine whose `coding` has collapsed (line_of_flight event) into a fundamentally different operational mode has broken identity even if its physical infrastructure (high `territorialization`) persists. Territory without grammar is a zombie, not the same Machine.

### 1.2 Six Canonical Typology-Break Patterns

| Pattern | Discriminator | Break trigger | Example |
|---|---|---|---|
| **Substrate replacement** | `substrate` field changes type entirely | Corporeal → incorporeal substrate | JSC-Industrial (corporeal) → JSC-Platform (incorporeal+semiotic) |
| **Substrate addition** | New substrate type added to set | Corporeal → corporeal+cognitive | JSC-Mercantile (corporeal) → JSC-Industrial (corporeal+cognitive) |
| **Input-set replacement** | Dominant input category replaced entirely | State charter → statutory registration | JSC-Mercantile (charter) → JSC-Industrial (Companies Act registration) |
| **Output category replacement** | Primary output changes category | Trade rents → industrial goods → data extraction | JSC chain across all three cards |
| **Coupling typology shift** | Constitutive relationship changes its partner | State-constitutive → market-regulatory → platform-network | JSC-Mercantile (state) → JSC-Industrial (market) → JSC-Platform (network) |
| **Operational grammar collapse** | `coding` undergoes line_of_flight | Rule-set generating outputs is no longer recognizable | Post-1971 Federal Reserve: outputs shift from gold-backed currency to inflation-targeting |

### 1.3 Rule Calibration — When to Withhold the Break

Two conditions resist triggering the lineage break despite surface changes:

**Within-card evolution (snapshots)**: When the change is quantitative within a stable category (e.g., joint-stock company scales from 10k investors to 10M investors; university scales from 100 students to 50,000), this is a snapshot update, not a typology break. The Bryant `split_machine` EditOp would be inappropriate here; `update_state_variable` + `change_throughput` are correct.

**Substrate addition without replacement**: Adding a new substrate layer while retaining prior substrate (JSC-Mercantile adds `cognitive` substrate via clerical and managerial labor during its Day phase) is an enrichment, not a break — as long as the prior substrate's outputs are still the dominant output. The break fires when the new substrate's logic *displaces* the prior substrate as the dominant input/output organizer.

### 1.4 Ambiguity Cases

The rule has three documented ambiguity zones:

**(i) Crypto-continuation**: A machine whose shell (legal charter, name, building) is continuous with a predecessor, but whose core coupling typology has quietly shifted to a successor era's logic. The Federal Reserve 1913→1971 vs. 1971→present may be crypto-continuation: the legal shell persisted; the fiat/floating-exchange operational grammar is arguably a new typology. Disambiguation test: does the machine's PRIMARY output (gold-backed notes vs. inflation-targeting) map to the same output category? If not, this is a typology break.

**(ii) Zombie persistence**: A machine whose territory (physical infrastructure, legal charter, `territorialization` still high) persists while its grammar has collapsed (`coding` low). The zombie is NOT the same Machine — it is the Dusk residue of the prior card, now vestigial, while the successor card performs the function. Mark the Dusk card `world_machine_phase = dusk` and spawn a successor card with `succession_type = vestigial`.

**(iii) Branching without dominant successor**: When de-alignment/re-alignment produces multiple candidate successor cards simultaneously, none clearly dominant. The predecessor's lineage continues as a branching DAG. Resolution: spawn multiple successor cards pointing to the same predecessor; lineage DAG becomes a tree at this branch node.

---

## 2. `succession_type` Enum — Validated Set

### 2.1 Refined Enum

The proposed `{evolution | substitution | adaptation | hostile_takeover}` is **under-specified**. Recommended validated 8-type set — drop `evolution` (gradual change is within-card; if change triggers cross-card, it has a discrete event and belongs to `substitution` or `adaptation`), add five types:

| Type | Definition | Distinguishing test | Example |
|---|---|---|---|
| `substitution` | Niche matures and displaces predecessor; predecessor enters Dusk | vs `hostile_takeover`: niche was independent; predecessor expired, not captured | JSC-Industrial replaces JSC-Mercantile; standing armies replace mercenary companies |
| `adaptation` | Predecessor restructures in response to pressure; restructured form requires new card | vs within-card snapshot: requires ≥1 substrate or coupling-typology shift, not just quantitative change | University-Humboldtian; CentralBank-Fiat post-1971 |
| `hostile_takeover` | Successor captures and restructures predecessor's infrastructure; predecessor dissolves into successor | vs `substitution`: predecessor did not expire independently | MM state apparatus repurposed for DM logic (speculative; rare) |
| `branching` | One predecessor spawns ≥2 simultaneous successor cards; both share lineage_id | vs `substitution`: `substitution` has one clear winner; `branching` has parallel viable successors | Military-DroneAndCyber branching alongside state professional armies |
| `merger` | Two distinct predecessor cards fuse into one successor card | vs `substitution`: two inputs, one output | Print + broadcast merging into platform-media after 1995 |
| `vestigial` | Predecessor persists as Dusk zombie while successor takes function; both coexist | vs `substitution`: predecessor does NOT dissolve | University-Medieval legal shell persisting while Platform performs function |
| `crypto-continuation` | Successor is structurally continuous with predecessor but denies genealogical link | vs `substitution`: link is unacknowledged or actively denied | Open-source projects performing JSC-Platform functions while denying corporate identity; Hume/Smith seeding DM inside MM shell |
| `de_alignment_reconfig` | Shock collapses predecessor before successor is ready; interregnum; eventual re-alignment | vs `branching`: `branching` produces stable parallelism; this produces interregnum then convergence | Horse-to-car 1880–1920; MM legitimacy collapse 2000–2025 |

---

## 3. Worked Lineage Chains

### Chain 1: Joint-Stock Company [CANON per RESEARCH_AUDIT_BRIEF §3.4]

**Identity thread**: Separate legal personality + transferable ownership stakes + capital-aggregation function.

```
JSC-Mercantile (MM-Dawn→Day; 1602–1850)
  substrate: corporeal + social
  inputs: state charter (constitutive), private merchant capital, ship-building expertise
  outputs: monopoly trade rents, dividends, geopolitical projection for sponsoring state
  coupling: constitutive to sovereign state; parasitic to colonial territories
  typology break pattern: input-set replacement + coupling shift
  → succession_type: substitution
JSC-Industrial (MM-Day→Dusk; 1850–1980)
  substrate: corporeal + social + cognitive
  inputs: statutory registration (not charter), public equity via exchange, industrial labor, limited liability statute
  outputs: manufactured goods, infrastructure, wages, share-price returns
  coupling: regulatory to state (not constitutive); market-priced by exchange
  typology break pattern: substrate addition + output category replacement + coupling shift
  → succession_type: substitution + substrate-jump
JSC-Platform (MM-Dusk → DM-Day; 1980–present)
  substrate: incorporeal + cognitive + semiotic
  inputs: network-effect data, equity-as-compensation, platform infrastructure
  outputs: market dominance via network lock-in, data extraction, shareholder value
  coupling: platform-network logic; state has regulatory not constitutive role
```

**Key break dates**: Companies Act 1844 → Limited Liability Act 1855 → Companies Act 1862 (Industrial crystallized). Jensen-Meckling 1976 + stock options Reagan 1981 + internet 1995 (Platform crystallized). Berle-Means "managerial corporation" (1920–1980) is a late-phase snapshot of JSC-Industrial, not a separate card — governance shift only, no substrate or coupling typology change.

---

### Chain 2: University

**Identity thread**: Degree-granting monopoly (state or Church licensed) + institutional legal charter.

```
University-Medieval (MM-Dawn→Day; Bologna 1088 → ~1800)
  substrate: cognitive + social + semiotic
  inputs: student fees, Church/royal patronage, licensed texts (fixed corpus)
  outputs: trained clerics/lawyers/physicians; degrees as guild credentials; corpus transmission
  coupling: constitutive dual Church-State; internal self-governance as guild
  → succession_type: adaptation
University-Humboldtian (MM-Day; 1810 → ~1970)
  substrate: cognitive + social + semiotic
  inputs: state funding (dominant), research grants, student fees (minor)
  outputs: KNOWLEDGE PRODUCTION (new, not just transmission); trained researchers; degrees
  coupling: constitutive to state (Humboldt's explicit "unity of research and teaching" contract)
  typology break pattern: output category replacement (transmission → production) + coupling shift (Church → state dominant)
  → succession_type: adaptation
University-Platform (MM-Dusk → DM-Day; ~1980 → present)
  substrate: cognitive + social + semiotic
  inputs: student debt financing (dominant post-loan expansion), research commercialization (Bayh-Dole 1980), government grants
  outputs: CREDENTIALS as positional goods (decoupled from knowledge production); IP/patents; branded research prestige
  coupling: regulatory to state; market-priced by US News rankings 1983; constitutive coupling to debt-financing infrastructure
  typology break pattern: output category replacement (knowledge → credential commodity) + input structure shift (state subsidy → student debt)
```

**Key break dates**: University of Berlin 1810 (Humboldtian crystallized). Bayh-Dole Act 1980 + federal student loan expansion 1972 + US News rankings 1983 (Platform crystallized).

**LM successor [EXTRAP]**: AI-tutoring + skills-first apprenticeship network. Degree-granting monopoly is the moat; accreditation reform is the structural key. `succession_type = de_alignment_reconfig` likely.

---

### Chain 3: Central Bank / Monetary Authority

**Identity thread**: Government delegation of monetary sovereignty + lender-of-last-resort function.

```
CentralBank-Merchant (MM-Dawn; ~1609–1844)
  prototype: Amsterdam Wisselbank 1609; precursors in Venetian banking
  substrate: corporeal + social
  inputs: merchant deposits (commodity-backed); exchange commissions
  outputs: payment clearing; deposit safety; exchange rate stability
  coupling: to merchant class primarily; state as charter-granter
  → succession_type: substitution
CentralBank-Gold (MM-Day; ~1844–1971)
  anchored by: Bank of England Bank Charter Act 1844 (note monopoly); Bank of England 1694 as institutional ancestor
  substrate: corporeal + social + semiotic (gold reserve + note issuance as semiotic machine)
  inputs: gold reserves (commodity-anchor); government securities; banker deposits
  outputs: bank notes (note monopoly); lender of last resort; government debt monetization
  coupling: constitutive to sovereign state (government lender); regulatory to commercial banking system
  typology break: Bank Charter Act 1844 = intra-type crystallization (note monopoly added). Full break from Merchant type is the government-debt-monetization coupling.
  → succession_type: substitution
CentralBank-Fiat (MM-Dusk → DM-Day; 1971 → present)
  triggered by: Nixon Shock August 1971 (gold convertibility suspended)
  substrate: semiotic + incorporeal (fiat currency = pure semiotic; no commodity anchor)
  inputs: government securities; reserve ratio tools; fiat authority
  outputs: inflation targeting; financial stability; QE balance sheet expansion; floating exchange rates
  coupling: constitutive to Treasury (fiscal agent); global forex market (not Bretton Woods pegs)
  typology break: input-set replacement (gold → fiat) + output category shift (currency stability via gold → inflation rate via targeting)
CentralBank-Digital [EXTRAP — LM-Dawn candidate]
  substrate: incorporeal + algorithmic
  inputs: CBDC algorithm; distributed ledger or central record; programmable money contracts
  outputs: direct retail monetary services (disintermediation of commercial banks); programmable monetary policy
  coupling: direct to citizens (removing commercial bank intermediation)
```

---

### Chain 4: Military Force

**Identity thread**: State-organized coercive capacity as primary output.

```
Military-Mercantile (MM-Dawn; ~1300–1650)
  substrate: corporeal + social
  inputs: private contracts from city-states/princes; soldiers' personal loyalty to captain
  outputs: territorial control for payer; plunder distribution; protection
  coupling: to individual paymaster (constitutive); captain-brand identity
  → succession_type: substitution
Military-Standing (MM-Day; ~1650–1793)
  crystallized by: Louis XIV standing army ~1660; Peace of Westphalia 1648 (encoding state monopoly on war)
  substrate: corporeal + social + semiotic (uniform as identity; state commission)
  inputs: state treasury (permanent); noble officer corps; conscripted/paid soldiers
  outputs: territorial defense; power projection; deterrence
  coupling: constitutive to sovereign state
  typology break: coupling shift (captain → state) + substrate addition (semiotic uniform/commission)
  → succession_type: substitution
Military-Conscript (MM-Day; ~1793–1945+)
  triggered by: Levée en masse 1793 (French Revolution)
  substrate: corporeal + social + cognitive (mass military education)
  inputs: conscript citizen population (mandatory); industrial logistics chains
  outputs: mass battlefield capacity; total war; citizen-as-soldier identity formation
  coupling: constitutive to nation-state apparatus; citizen identity = military duty
  typology break: input replacement (professional → citizen-conscript) + output scale (10k → millions)
  → succession_type: substitution; some states adaptation (US all-volunteer post-1973)
Military-DroneAndCyber (MM-Dusk → DM-Day; ~2000–present)
  substrate: incorporeal + cognitive + semiotic
  inputs: defense contracts (private PMCs); autonomous systems; cyber tools; intelligence platforms
  outputs: remote precision strike; cyber degradation; information warfare; private security services
  coupling: branching — still constitutive to states + new coupling to private military markets (PMCs)
  typology break: substrate replacement (corporeal → incorporeal dominant); input-set expansion (private actors)
  succession_type: branching (state professional army AND PMC-drone-cyber coexist)
```

---

### Chain 5: Information Substrate

**Identity thread**: Dominant civilizational means of producing and distributing public information.

```
InfoSubstrate-Scribal (pre-MM; pre-1450)
  substrate: cognitive + semiotic + corporeal
  inputs: skilled copyists; Church/noble patronage; restricted text corpus
  outputs: hand-copied manuscripts; limited distribution; controlled knowledge access
  coupling: constitutive to Church + aristocracy
  → succession_type: substitution
InfoSubstrate-Print (MM-Dawn→Day; ~1450–1830)
  triggered by: Gutenberg press ~1450
  substrate: corporeal + semiotic + commerce
  inputs: type + press infrastructure; commercial booksellers; state censorship (as constraint)
  outputs: mass standardized texts; cheap pamphlets; knowledge commodification
  coupling: to commercial markets; state censorship apparatus
  typology break: input-set replacement (aristocratic patron → commercial market) + output scale collapse (cost)
  → succession_type: substitution
InfoSubstrate-NewspaperBroadcast (MM-Day; ~1830–1995)
  triggered by: penny press 1830 (advertising funding model) + radio ~1920 + TV ~1950
  substrate: corporeal + semiotic + cognitive
  inputs: professional journalists; distribution networks; advertising revenue
  outputs: shared public information agenda; mass entertainment; broadcast one-to-many
  coupling: to advertisers; state broadcast licensing
  typology break: output category shift (texts → real-time news agenda) + funding model (advertising replaces cover price as dominant)
  → succession_type: substitution
InfoSubstrate-SocialPlatform (DM-Dawn→Day; ~1995–2025)
  triggered by: World Wide Web 1995; Facebook 2004; Twitter 2006; YouTube 2005; iPhone 2007
  substrate: incorporeal + cognitive + semiotic
  inputs: user-generated content; algorithmic curation; network-effect data; ad targeting
  outputs: personalized information feed; engagement maximization; viral information propagation
  coupling: network-effect platforms as OPPs; no state licensing
  typology break: input replacement (professional editors → algorithms + users); output shift (agenda → engagement)
InfoSubstrate-GenAI [EXTRAP — LM-Dawn candidate; ~2022–present]
  substrate: incorporeal + cognitive (generative, not distributive)
  inputs: foundation model training data; user prompts; hyperscaler infrastructure
  outputs: GENERATED information (synthesis, not curation/distribution); synthetic content at scale
  succession_type: substitution [EXTRAP — nascent; not yet dominant]
```

---

## 4. `identity_lineage_id` Semantics

### 4.1 Cluster ID vs. Chain Pointer

**Recommendation: Cluster ID** (all cards in a single identity chain share one `identity_lineage_id` UUID). Chain pointers (`successor_of: machine_id`) are additional fields but are NOT the lineage_id itself.

Rationale: Cross-era prediction queries operate at the level of the full chain ("what is the lineage of the joint-stock company across all eras?"), not at individual edges. A cluster ID allows `GET /lineage?identity_lineage_id=X` to return all cards in the chain without traversal. Individual `successor_of` and `preceded_by` fields handle directed edge navigation.

### 4.2 Tree vs. DAG

**DAG** (directed acyclic graph), not a tree. Merger cards can have two predecessors (JSC-Platform: Industrial + platform-tech-company DNA); trees cannot represent this. Branching cards share the same `identity_lineage_id` and both point back to the same predecessor. **Acyclicity** is enforced by temporal ordering (lineage edges always go from earlier to later year-ranges).

### 4.3 Composition with Cross-Era Couplings

A successor card almost always has an `adapted_inheritance` cross-era coupling to its predecessor (from RESEARCH_AUDIT_BRIEF §2). How do lineage edges and coupling edges compose without redundancy?

**Lineage edge** (`successor_of`): An identity claim. "This card IS the successor of that card — same institutional identity, new typology."

**Cross-era coupling** (`adapted_inheritance`): A functional dependency claim. "This card DEPENDS ON or INHERITS FROM that card for substrate, infrastructure, or legitimacy."

They are different in kind: many machines have `adapted_inheritance` coupling to MM machines they are NOT lineage-successors of (a DM-Day open-source project adapts from MM copyright law without being the copyright machine's successor). The lineage edge marks identity; the coupling edge marks functional dependency. Both fields should be populated on successor cards.

### 4.4 Proposed Schema Fields

```
identity_lineage_id: str   # UUID shared by all cards in the chain; cluster ID
successor_of: list[str]    # machine_id(s) of immediate predecessor(s); list for merger case
preceded_by: list[str]     # machine_id(s) of immediate successor(s); list for branching case
succession_type: SuccessionType   # enum from §2
succession_date_range: tuple[int, int]   # year-range of the typology break event
typology_break_pattern: list[str]   # from §1.2 canonical list; one or more
```

---

## 5. Failure Modes — Coincidental Continuity vs. Real Lineage

### Failure Mode 1: Shared Name + Zombie Persistence (False Continuity)

**Case**: The "Federal Reserve" label persists 1913–present but the institution underwent at least 3 structural shifts.
- 1913 Federal Reserve Act: CentralBank-Gold typology
- 1933 Glass-Steagall banking separation (intra-type) 
- 1971 Nixon Shock: input-set replacement (gold → fiat); output category shift (gold-backed currency → inflation-targeting)
- 2008 onwards: QE as novel output type (balance sheet expansion)

**Test**: Does the primary output category map to the same type? Gold-backed notes vs. inflation-targeted fiat notes — these are arguably different output categories. This is a genuine typology break (CentralBank-Fiat as new card) masked by shared name and legal shell.

**Discrimination test**: Remove the name and legal charter. Could a domain expert reading only the input/output/coupling descriptions at two time points classify them as the same Machine type? If no: lineage break required.

### Failure Mode 2: Functional Analogy (False Lineage Claim)

**Case**: The Holy Roman Empire (800–1806 CE) claimed to be the successor of the Roman Empire (27 BCE–476 CE). Same name. Similar claims of universal sovereignty. But: no institutional continuity, no causal succession of governance infrastructure, no shared coupling typology (Roman Empire = pagan Mediterranean empire; HRE = feudal Christian Germanic empire).

**Test**: Is there a causally continuous chain of institutional events linking predecessor to successor? Or is the link purely ideological/symbolic? If purely symbolic: this is NOT a lineage link. These are two unrelated Machines that happen to share a name.

**Discrimination test**: Trace the institutional custody chain. Who physically inherited the predecessor's records, buildings, operating procedures, and staff? If no chain exists, the successor is asserting a false lineage (for legitimation purposes), not claiming a real one.

### Failure Mode 3: Crypto-Continuation (Misclassification Error)

**Case**: Hume and Smith (1740–1790) appear to be MM-compatible Enlightenment philosophers operating inside MM institutions (Scottish universities, Church of Scotland). A naive analyst categorizes their work as output of an MM-Cognitive machine card.

**Actual structure**: Their core coupling typology (DeLanda: low C; operating by argument-of-progress rather than fiat-progress; constitutive coupling to the nascent DM-Dawn intellectual network rather than MM-Day institutions) makes them seed actors of a DM-Dawn Machine, not outputs of an MM Machine. The Hume/Smith intellectual network is the crypto-continuing DM card operating inside MM shell.

**Test**: What is the machine's PRIMARY coupling? If a machine nominally housed inside an MM institution is constitutively coupled to DM-logic actors and produces outputs that DM-Dawn machines receive as inputs, it is crypto-continuing as a DM-Dawn card, not an MM card. The institutional address (Oxford college, Church parish) is not the coupling typology.

---

## 6. Cross-Era Lineage Trajectories

### 6.1 Does Each Era Boundary Force a Typology Break?

**No.** Era boundaries do not automatically force lineage breaks. A single card can span multiple eras. JSC-Platform spans MM-Dusk and DM-Day as one card — its typology (incorporeal substrate, data extraction, network-effect coupling) is already DM-logic even though it emerged from MM legal infrastructure. The era boundary (~2000 CE) passes through the middle of its Day phase.

The criterion is always structural typing, not era membership. If typing is continuous across an era boundary, it is one card with snapshots that include era-crossing trajectory.

### 6.2 JSC as Canonical Cross-Era Worked Example

```
JSC-Mercantile [MM-Dawn, MM-Day] (1602–1850)
  world_machine_phase trajectory: dawn → day → late-day
  era: MM throughout
  
  → succession_type: substitution
  typology_break: 1844–1862 (legislation series)
  
JSC-Industrial [MM-Day, MM-Dusk] (1850–1980)
  world_machine_phase trajectory: day → dusk
  era: MM throughout; DM-Dawn building in background
  identity_lineage_id: [shared JSC cluster ID]
  
  → succession_type: substitution + substrate-jump
  typology_break: 1975–1995 (shareholder-value ideology + equity compensation + internet)
  
JSC-Platform [MM-Dusk, DM-Day] (1980–present)
  world_machine_phase trajectory: dawn → day (DM frame); dusk-overlap (MM frame)
  era: STRADDLES MM-Dusk and DM-Day — one card, multiple era-indexed snapshots
  identity_lineage_id: [shared JSC cluster ID]
```

**Key insight**: JSC-Platform is the first card in the chain to span era boundaries. It is NOT a new card at the MM→DM era boundary; it is a DM-logic machine that emerged inside MM institutional infrastructure. Cross-era coupling is expressed through `adapted_inheritance` from JSC-Industrial (it inherits limited liability, exchange listing, shareholder structure) while coupling constitutively to DM-Day network logic.

### 6.3 Cross-Era Coupling on Successor Cards

Every card that spans era boundaries or crosses from one era to the next MUST declare its couplings to still-active machines from the prior era. For JSC-Platform:
- `adapted_inheritance` → JSC-Industrial (inherits legal form, exchange listing, shareholder structure)
- `substrate_provision` → MM-state (still provides regulatory infrastructure, property law)
- `zombie_dependency` → MM-financial-system (still uses MM-era banking for capital flows while displacing it)

---

## 7. Composition with Existing Findings

**Bryant `plasticity`**: `rigid` + high landscape pressure → lineage break (machine cannot adapt in-place). `plastic` + same pressure → within-card snapshot evolution. Rigidity is both a within-card stability signal AND a lineage-break predictor. Both readings are correct simultaneously.

**DeLanda `(T, C)`**: The `coding` (C) dimension is the decisive lineage axis. High C: grammar stable → within-card snapshots. Coding collapse (line_of_flight: C drops 0.4–0.8 in one tick): grammar generating outputs has fundamentally changed → spawn new card. High-T + low-C = MM-Dusk zombie state → `vestigial` succession. Formula: `coding collapse → lineage break; territorialization loss alone ≠ lineage break`.

**Geels `transition_pathway` → lineage type mapping**:

| Geels pathway | Lineage type |
|---|---|
| `transformation` | Within-card snapshot (incumbents adapt; regime survives) |
| `reconfiguration` | Within-card snapshot (symbiotic additions; architectural drift only) |
| `technological_substitution` | Cross-card `substitution` (niche displaces regime) |
| `de_alignment_re_alignment` | Cross-card `de_alignment_reconfig` or `branching` |

**Perez `tep_paradigm` + `tep_phase`**: Paradigm Turning Points cluster lineage break crystallization dates for paradigm-constitutive machines (JSC, central bank, information substrate). Not all machines break at each TEP — only those whose substrate or coupling typology is paradigm-constituted.

**Latour `translation_event` + `purification_index`**: `black_box_depth` = identity-stability indicator. Deep black-boxing hides internal coding drift (crypto-continuation mechanism). Crisis/betrayal opens the box. High `purification_index` + `mm_byproduct_load = critical` → suppressed hybrids demand representation → lineage break opportunity.

**Closest-Continuer Theory (Nozick → Machine Scale)**: The discrimination rule operationalizes Nozick: the successor card is whichever candidate scores highest on structural-typing closeness and clears a minimum threshold. In branching (tie), BOTH get cards — neither IS the predecessor; both CONTINUE it. Parfit's insight: what matters is degree of Relation R (structural-typing continuity), not strict numerical identity as a further determinate fact.

---

## 8. Failure Modes and Open Questions

### 8.1 Where the Lineage Mechanism is Fragile

**Granularity underdetermines breaks**: Typing is partly a matter of description granularity. Resolution: the rule applies at the *class* level (cards are classes by default per RESEARCH_AUDIT_BRIEF §6.1). The question is whether class-level typing is stable, not whether any component has changed.

**Interregnum without clear winner**: In de_alignment/re_alignment cases, predecessor Dusk and multiple candidate successor cards coexist for decades. Flag candidate successors with `world_machine_phase = dawn` and `succession_type = de_alignment_reconfig (candidate)` until re-alignment occurs.

**Crypto-continuation requires coupling probe**: Name/shell-based tests fail. The test must probe the machine's primary coupling directly — what era's logic does the dominant coupling target?

**Stiegler failure condition [EXTRAP]**: LM-era machines may lack institutional shell entirely. Lineage propagates through inscribed technical memory (Stiegler tertiary retention: epiphylogenesis). If the re-internalization mechanism breaks (proletarianization), lineage terminates. Mark LM-era lineage chains [EXTRAP].

### 8.2 Open Questions

1. **Minimum break threshold**: "Any" typology-break pattern may be too permissive. Proposed calibration: require ≥2 of the 6 patterns to fire simultaneously, OR require primary output category to change. Needs empirical testing.

2. **`succession_date_range`**: Most breaks span 5–20 years (JSC-Mercantile → Industrial spans 1844–1862 across four acts). Schema should encode as range, not point.

3. **Training signal separation**: Within-card snapshot evolution and cross-card lineage succession are distinct prediction tasks. Risk: model learns year-range heuristics rather than structural typing. Mitigation: include adversarial cases (stable typing across long periods; rapid breaks at typology-change points).

---

## Source Index

### Read directly by this agent

- `WHAT_THIS_IS.md`, `RESEARCH_AUDIT_BRIEF.md` — reframe; discrimination rule §3 + JSC worked example §3.4
- `research/00-world-machines-eras/findings.md` — Wave 0: transition mechanisms, zombie_persistence_index
- `research/01-ontology/bryant-onto-cartography/findings.md` — plasticity, split_machine, merge_machines
- `research/01-ontology/delanda-assemblage/findings.md` — T/C state variables, line_of_flight, coding collapse
- `research/01-ontology/machine-substitution-lineage/brief.md` — output spec
- `research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — transition_pathway enum
- `research/03-cyclical-dynamics/perez-techno-economic/findings.md` — tep_paradigm, turning points as break dates
- `research/01-ontology/latour-actor-network/findings.md` — translation_event, purification_index, black_box_depth
- `research/SYNTHESIS.md` — schema baseline
- matiswiki: `modernity-machine.md`, `divergence-machine.md` (Hume/Smith crypto-continuation), `liveness-machine.md`

### Read by sub-subagents (delegated)

| Sub-subagent | Notes file |
|---|---|
| Personal identity: SEP "Personal Identity"/"Temporal Parts"/"Locke"; Nozick *Philosophical Explanations* + Parfit *Reasons and Persons* Ch. 10–13 via secondary; Hume *Treatise* I.iv.6; Wikipedia "Ship of Theseus" | `notes/personal_identity.md` |
| JSC history: Wikipedia (VOC/EIC/Companies Acts 1844–1862); Harvard Law Corp Gov; NBER; Srnicek Platform Capitalism | `notes/jsc_history.md` |
| University history: Wikipedia; Clark Kerr *Uses of the University* secondary; Bayh-Dole Act sources; Christensen disruption | `notes/university_history.md` |
| Central bank history: Wikipedia; Goodhart; Bagehot *Lombard Street* secondary; Nixon Shock / Bretton Woods sources | `notes/central_bank_history.md` |
| Stiegler tertiary retention: Blue Labyrinths; 3AM Magazine; Philosophy Now; Amodern; Social Ecologies | `notes/stiegler_retention.md` |

### Web searches conducted directly → `notes/web_sources.md`

Military typology (Open Briefing, RUSI); pace layers (Wikipedia, Long Now Foundation); information substrate lineage (Nieman Lab); Ship of Theseus variants (Stanford/UW philosophy pages, philopedia.org)
