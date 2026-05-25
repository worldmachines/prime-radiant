# Brief — Phase-Overlap Mechanics (Cross-Era Phase Interaction)

**Wave**: 7 (post-reframe, post-Phase-0). **Category**: 03-cyclical-dynamics. **Status**: open.

## Why this brief exists

Per the cross-era prediction audit (`RESEARCH_AUDIT_BRIEF.md` §7 gap 4), Wave 0 (`research/00-world-machines-eras/findings.md`) frames MM, DM, and LM as **simultaneously co-present in calendar time** — three-machine overlap is the canonical Rao framing. But no existing brief **operationalizes** how Dusk machines of an outgoing era interact with Day machines of a current era, or with Dawn machines of an incoming era, in ways that the simulator can compute.

Wave 6 produced two adjacent foundations:

- **cross-era-coupling-typology** (`research/01-ontology/cross-era-coupling-typology/findings.md`) enumerated a 6-kind coupling enum (`zombie_dependency`, `adapted_inheritance`, `hostile_inheritance`, `parasitic_extraction`, `substrate_provision`, `sublimation_coupling`) + `substrate_jump` pathway. This is the **typology** of cross-era ties.
- **framework-native-generators** (`research/02-causal-substrate/framework-native-generators/findings.md`) gave the **generators** for cross-era candidate emergence.

What is **missing** is the **interaction mechanics**: given that MM-Dusk, DM-Day, and LM-Dawn coexist in 2026, how does a `zombie_persistence_index` value on an MM machine actually modulate a DM machine's `plasticity_demand`? How does an MM byproduct (excess agency / excess information / excess scale) create a niche that an LM Dawn machine slots into? How does a DM machine's `argument_of_progress_adoption` shelter or expose an LM heretic?

The schema admits these interactions (`CrossEraCoupling` field on every Machine; Wave 6 stub LM cards declare ≥2 cross-era couplings each), but the *operational mechanism table* — the canonical interactions enumerated per phase-pair with worked examples from the 80-stub atlas — does not exist. The simulator's tick procedure (Brander Stage 5 LLM edit agent, `MVP_PLAN.md` §3) cannot reason about how `<|stress|>` and `<|signal|>` propagate across era boundaries without this table.

This brief produces that table.

## What you're producing

For each of the **three phase-pair regimes** below, enumerate the canonical interaction mechanisms (each with a typed signature, an observable signal, a confidence band, and a worked example from the 80-stub atlas). Three or more total worked examples spanning all three pair-regimes.

### The three phase-pair regimes

| Pair | Calendar window | Direction of influence |
|---|---|---|
| **MM-Dusk × DM-Day** | ~1950–present | MM-Dusk machines persist and modulate DM-Day machines (zombie effects) |
| **MM-Dusk × LM-Dawn** | ~2000–present | MM-Dusk byproducts create niches that LM-Dawn machines colonize |
| **DM-Day × LM-Dawn** | ~2020–present | DM-Day machines shelter, expose, or absorb LM heretics |

(For each pair, the agent must enumerate at least 3 named mechanisms; the table below names suggested seed mechanisms — the agent may add or substitute with rationale.)

### Mechanism schema (use this exact structure per mechanism)

```
### Mechanism M<NN> — <short name>

- **Pair regime**: <one of the three from the table>
- **Signature**: <pseudocode for the modulation function, e.g.,
   `mm.zombie_persistence_index → modulates → dm.plasticity_demand at rate r`>
- **Operational definition**: <1-3 sentences naming the typed schema fields involved>
- **Observable signal**: <empirical proxy a card author can fill — references Wave 0 state vars
   or atlas stub fields>
- **Coupling kind (from Wave 6 6-kind enum)**: zombie_dependency | adapted_inheritance |
   hostile_inheritance | parasitic_extraction | substrate_provision | sublimation_coupling
   (or substrate_jump pathway-not-coupling — call out explicitly)
- **Worked example**: <named atlas stub IDs or Wave-6 worked examples; show the mechanism
   firing concretely, e.g., "MM-09 standard-oil's zombie persistence in DM-Day fossil
   infrastructure modulates LM-Dawn rewilding niches by maintaining hydrocarbon path-dependence;
   atlas IDs MM-09 + DM-XX + LM-cross-era-coupling-typology stub 4">
- **Confidence**: float ∈ [0,1] + canon_flag ([CANON] / [EXTRAP] per Wave 0 convention)
- **Failure mode**: <when the mechanism MISFIRES — e.g., when the apparent zombie is actually a
   crypto_continuation lineage rather than a zombie dependency>
- **Sources**: ≥2 inline citations
```

### Seed mechanism list (the agent expands and grounds these)

**MM-Dusk × DM-Day (suggested 3+):**
1. `zombie_persistence_index(MM)` ↑ ⇒ `plasticity_demand(DM)` ↑ (zombie-as-friction)
2. MM `excess_complexity_index` ⇒ DM `push_fragmentation_count` (load-becomes-feature; see framework-native-generators §2 inversion mechanisms)
3. MM `mm_byproduct_load` HIGH ⇒ DM `narrative_coherence` ↓ (byproduct-becomes-substrate)
4. MM-Dusk legibility infrastructure ⇒ DM-Day platform substrate (`substrate_provision` coupling)

**MM-Dusk × LM-Dawn (suggested 3+):**
1. MM-Dusk byproduct decay (e.g., abandoned industrial land, fiscal collapse) ⇒ LM-Dawn `heretic_density` rises in resulting niches (niche-creation-by-decay)
2. MM `fiat_progress_credibility` ↓ ⇒ LM `argument_of_progress_adoption` ↑ via DM-Day mediation (transitive; failure-becomes-affordance)
3. MM enforcement infrastructure (legibility-cred, credentialism) ⇒ LM `capture_resistance` protocols (enforcement-becomes-protocol; framework-native-generators §2 mechanism d)

**DM-Day × LM-Dawn (suggested 3+):**
1. DM-Day `argument_of_progress_adoption` ↑ ⇒ shelters LM `heretic_density` (Geels niche-shelter analog)
2. DM `plasticity_demand` overload ⇒ LM `capture_resistance` protocol emergence (DM bug → LM feature)
3. DM `push_fragmentation_count` chaos ⇒ LM self-organized-criticality as substrate (DM bug → LM feature)
4. DM AI/automation infrastructure (`substrate_jump` candidate) ⇒ LM agency offload protocols

The agent must produce at least **9 mechanisms total** (3 per pair-regime, minimum), each grounded in concrete atlas stubs.

## Worked-example requirements

At least **3 fully-worked cross-pair examples** drawing from the 80-stub atlas (`research/09-atlas/dm-mm-industrial-stubs/findings.md` MM-01 through MM-40 + DM-01 through DM-40) and the Wave 6 cross-era-coupling-typology LM stubs (5 LM cards). Each worked example must:

- Name **at least 3 cards** (one from each era it spans, or two from same era + one cross-era successor).
- Show the **mechanism firing concretely** with specific `cross_era_couplings` entries (id, target_id, kind, observable_signal).
- Identify which **framework-native-generator** would surface this prediction (heretic-finder / bug→feature inverter / machine-space adjacency).
- Mark all LM claims with `[CANON]`/`[EXTRAP]`.

**Suggested worked examples (pick 3+ or substitute with rationale):**

- **Standard-Oil → Big-Oil-Day → Rewilding-Dawn** (MM-09 zombie-dependency on DM hydrocarbon infra ⇒ LM-Dawn permacomputing/rewilding niche). Three-machine overlap from 1900s onward.
- **University-Humboldtian → University-Platform → Open-Knowledge-LM** (Wave 6 machine-substitution-lineage chain extended): MM-Dusk credentialism ⇒ DM-Day platform-university (Bayh-Dole) ⇒ LM Dawn capture-resistant knowledge protocol.
- **Print-Press → Social-Platform → GenAI-Inference** (Wave 6 InfoSubstrate lineage chain): MM-Dusk newspaper/broadcast ⇒ DM-Day social platform ⇒ LM-Dawn substrate-jump candidate.
- **Bismarckian-Welfare (MM-05) → DM Late-Modernity Welfare State → LM Mutual-Aid Network at Scale** (Wave 6 LM stub).
- **Bank-of-England Gold-Standard → Fiat-Post-Nixon → Decentralized-Identity-LM** (CentralBank lineage chain): MM-Dusk fiat-credibility decline ⇒ DM-Day digital banking ⇒ LM-Dawn capture-resistant settlement.

## Composition with existing findings

You must explicitly hook each mechanism to:

- **Wave 0** transition mechanisms (the 5 MM→DM + 4 DM→LM mechanisms with their firing conditions; phase-overlap is the inter-era envelope around those triggers).
- **Wave 6 cross-era-coupling-typology** — the 6-kind enum is the typed handle for every cross-era influence; mechanisms must declare their coupling kind from this enum.
- **Wave 6 machine-substitution-lineage** — distinguish snapshot mode (within-card phase-shift) from lineage mode (structural break). Phase overlap is a *snapshot-mode* phenomenon by default but may trigger *lineage-mode* breaks; flag when a mechanism implies a `succession_type` event.
- **Wave 6 framework-native-generators** — each mechanism must be tagged with which generator would surface it (heretic-finder / bug→feature inverter / machine-space adjacency).
- **Geels MLP** (`research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md`) — landscape pressure as the cross-era envelope; niche-regime-landscape levels map to LM-Dawn / DM-Day / MM-Dusk.
- **Perez TEP** — `tep_phase` transitions ride inside these phase-overlap mechanics; cite when relevant.
- **DeLanda T/C** (`research/01-ontology/delanda-assemblage/findings.md`) — territorialization-decoding as the substrate for byproduct→feature inversion.
- **Castells RVSI** (`research/06-network-information/castells-network-society/findings.md`) — Real Virtuality as the DM-Day shelter mechanism for LM heretics.

## Output structure (follow exactly)

```
## 1. Phase-overlap framing
   [1-2 paragraphs: three-machine overlap is the canonical Rao framing; what mechanisms
    operationalize; relationship to Wave 6 typology + Wave 0 transition mechanisms]

## 2. MM-Dusk × DM-Day mechanisms
   ### Mechanism M01 — <name>     [per-mechanism schema above]
   ### Mechanism M02 — <name>
   ### Mechanism M03 — <name>
   [+ any additional]

## 3. MM-Dusk × LM-Dawn mechanisms
   ### Mechanism M04 — <name>
   ### Mechanism M05 — <name>
   ### Mechanism M06 — <name>

## 4. DM-Day × LM-Dawn mechanisms
   ### Mechanism M07 — <name>
   ### Mechanism M08 — <name>
   ### Mechanism M09 — <name>

## 5. Worked examples (3+ multi-card scenarios)
   ### Example E1 — <name>     [≥3 named atlas/Wave-6 cards; concrete CrossEraCoupling entries;
                                generator tag; canon_flag inline]
   ### Example E2 — <name>
   ### Example E3 — <name>

## 6. Composition with existing findings
   [Wave 0, Wave 6 (3 briefs), Geels, Perez, DeLanda, Castells — explicit hooks]

## 7. Failure modes and open questions
   [when mechanism categories collide (e.g., zombie-vs-crypto-continuation); under-coverage of
    LM-LM interaction (deferred — only one LM phase exists in 2026); calibration over time]

## 8. Hookup to the simulator's tick procedure
   [how the 9+ mechanisms feed Brander Stage 5 LLM edit agent's per-tick reasoning;
    what `<|signal|>` / `<|stress|>` primitives would surface mechanism firings]

## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 3000 words. Hard ceiling 3500.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md`
- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — §7 gap 4.
- `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — §1 primitive grammar table (`<|signal|>`, `<|stress|>`).
- `/Users/aneeshsathe/Code/prime-radiant/research/README.md`
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — three-machine overlap; 9 transition mechanisms; Wave 0 vocabulary.
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/phase-overlap-mechanics/brief.md` — **YOUR brief**.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 6-kind enum.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — succession_type, snapshot-vs-lineage rule.
- `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/findings.md` — 3 generators + inversion mechanisms (a/b/c/d).
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — niche-regime-landscape; `transition_pathway`; landscape-pressure.
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — `tep_phase`.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` — territorialization-decoding.
- `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` — RVSI as DM-Day shelter.
- `/Users/aneeshsathe/Code/prime-radiant/research/09-atlas/dm-mm-industrial-stubs/findings.md` — 80-stub atlas; pull seed IDs for worked examples.
- `/Users/aneeshsathe/Code/prime-radiant/prime_radiant/schema.py` — `CrossEraCoupling` model, `CrossEraCouplingKind` enum, `SuccessionType` enum, `TransitionPathway` enum, `GeelsLevel` enum, Wave 0 state-variable fields.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/{modernity,divergence,liveness}-machine.md`

**Delegate via sub-subagent (PRIORITY):**

- **Geels MLP detailed niche-regime-landscape dynamics** — Geels 2002 *Research Policy* + Geels & Schot 2007 + Smith et al. 2010 *Research Policy* review. Sub-subagent: ~1200-word notes on multi-regime interaction dynamics (particularly when two regimes coexist) and how landscape pressure modulates cross-regime influence. (`notes/geels-multi-regime.md`)
- **Rao Contraptions essays on three-machine overlap** — Rao's specific essays on simultaneity of MM-Dusk, DM-Day, LM-Dawn (esp. *Dawn-Day-Dusk Machine Typology*, *Engineering Liveness*). Sub-subagent: web-fetches and produces ~1200-word notes specifically on the *interaction* mechanics Rao names (vs. just the typology). (`notes/rao-three-machine-overlap.md`)
- **DeLanda territorialization-decoding cross-scale dynamics** — DeLanda *A New Philosophy of Society* + *Assemblage Theory*. Sub-subagent: ~1000-word notes on how decoded byproducts at one assemblage scale recode as substrate at another — this is the load-bearing mechanism for byproduct→feature inversion. (`notes/delanda-cross-scale.md`)
- **Adam Tooze / Brad DeLong on zombie institutions** — Tooze *Crashed*, DeLong *Slouching Towards Utopia*, recent commentary. Sub-subagent: ~800-word notes on the empirical contours of MM-Dusk zombie institutions in DM-Day environments (US Federal Reserve, EU bureaucracy, electoral systems, university credentialism). (`notes/zombie-institutions.md`)

**Fetch yourself (web):**

- Recent commentary on "polycrisis" and overlapping-regime dynamics (Tooze, Rodrik).
- LM-candidate niche emergence in MM-Dusk-byproduct sites (abandoned industrial land, fiscal-collapse regions, post-credentialism cohorts).
- DM-Day platform-as-shelter for LM heretics (Substack, Patreon, distributed creator economy, open-source maintainers).
- Recent academic work on multi-level cross-regime transitions (post-2015).

Use WebSearch and WebFetch aggressively.

## Constraints

- **No runnable code.** Mechanism signatures as pseudocode / adjacency-list / markdown signatures only.
- **Every mechanism must declare its coupling kind from the Wave 6 6-kind enum** (or call out `substrate_jump` pathway explicitly).
- **Every mechanism must tag the responsible generator** (heretic-finder / bug→feature inverter / machine-space adjacency).
- **Cite inline** as `(author, work, year)` or `(<finding-name>, §<section>)`.
- **Use canonical Wave 0 state-variable names** verbatim.
- **Mark LM claims with `[CANON]` / `[EXTRAP]`** inline per Wave 0 convention.
- **Atlas-stub IDs must be referenced by their exact IDs** (MM-NN, DM-NN). If a Wave 6 LM stub is referenced, cite the cross-era-coupling-typology stub's name.
- **LM-LM interaction is OUT OF SCOPE** for Wave 7 — only one LM phase exists in 2026 (Dawn). Flag in open questions if relevant.
- **Do not modify any other brief or finding.** If a Wave 6 finding seems incomplete, flag in §7 — do not silently override.
- **No new `cross_era_couplings` enum values** — use the 6 from Wave 6 + `substrate_jump` from pathway-not-coupling explicitly. Schema `CrossEraCouplingKind` is frozen.

## Acceptance

Supervisor §3.5 gate applies. Specifically:

1. **Structure**: 8 sections + source index; ≥9 mechanisms (3 per pair) + ≥3 worked examples.
2. **Operational handles**: every mechanism has signature + observable signal + coupling kind + generator tag.
3. **Worked examples**: ≥3 multi-card scenarios with explicit `CrossEraCoupling` entries.
4. **Factual spot-check**: at least 3 atlas-stub claims cross-checkable to the atlas findings.
5. **World-machines lens**: every mechanism spans an era pair; LM gets [CANON]/[EXTRAP].
6. **No slop**: every mechanism has all schema fields filled; no "TBD".
