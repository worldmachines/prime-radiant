# Brief — Cross-Era Validation Scorecard (MM→DM and DM→LM)

**Wave**: 7 (post-reframe, post-Phase-0). **Category**: 07-foresight-methodology. **Status**: open.

## Why this brief exists

Per the cross-era prediction audit (`RESEARCH_AUDIT_BRIEF.md` §7 gap 3), the existing Tetlock scorecard (`research/07-foresight-methodology/tetlock-superforecasting/findings.md` §"5-item scorecard") is **Venice-1500-pinned**: all 5 items resolve within Northern Italy 1500→1600 and were sized for the within-era backward-simulation spike that has since been retired (`WHAT_THIS_IS.md`; `MVP_PLAN.md`).

The reframed project (`RESEARCH_AUDIT_BRIEF.md` §1 + §6.4) targets **cross-era structural prediction**: train on MM cards, predict DM emergences; train on DM cards, predict LM emergences. The Tetlock-style validation scorecard must be re-cut for that test: items must span world-machine boundaries, resolution criteria must be machine-card-shaped (not "trade-share-of-Mediterranean" shaped), and the rubric must score each item against the three generators (`research/02-causal-substrate/framework-native-generators/findings.md` §1-3): heretic-finder, bug→feature inverter, machine-space adjacency.

Without this scorecard, the simulator has no falsifiable success criterion — task (a) "generate stubs" and task (b) "score plausibility" from §6.4 cannot be tracked over autoresearch iterations (`MVP_PLAN.md` Phase 4).

This brief produces the cross-era validation scorecard that replaces the Venice-1500 5-item set as the headline calibration instrument.

## What you're producing

A 10-item scorecard split into two halves: **5 MM→DM hindcasts** (cards from the MM era; predict whether a specific DM emergence occurred and when) and **5 DM→LM hold-outs** (cards from the DM era observable today; predict probabilities for LM emergences by stated horizon years).

Each of the 10 items must include the seven fields below.

### Per-item schema (use this exact structure)

```
### Item <NN> — <short name>

- **Direction**: MM→DM | DM→LM
- **Seed card(s)**: <list of MM card ids (atlas IDs from `research/09-atlas/dm-mm-industrial-stubs/findings.md`
   or named Wave-6 worked examples) used as context>
- **Question**: <single sentence ending with a probability phrasing — "With what probability will/did <X>
   by <year>?">
- **Resolution criteria**: <observable conditions for YES — name the typed schema fields from
   `prime_radiant/schema.py` that must hit thresholds; e.g., "DM Machine exists with
   `parent_machine=DM`, `tep_paradigm_primary=tep5_ict`, `world_machine_phase=day`,
   and `couplings` includes ≥1 entry to a printing-press-descended information substrate">
- **Current best-evidence probability** (DM→LM items only; MM→DM items get historical resolution o=0/1):
   <a calibrated p ∈ [0,1] with one-line rationale citing one or more findings>
- **Calibration rubric — per-generator scoring**:
    - **Heretic-finder hit**: <yes/no/partial + which heretic sub-machine inside the seed card
       should have been flagged; cite the Day-Machine and the Dawn-Machine pattern>
    - **Bug→feature inverter hit**: <yes/no/partial + which Day-Machine byproduct/bug → next-era
       feature pair the generator should have produced; cite the inversion mechanism>
    - **Machine-space adjacency hit**: <yes/no/partial + which adjacent machines in the corpus
       would have shown high density ω toward this candidate>
- **Brier scoring**: BS = (p − o)². PASS threshold per item: BS ≤ 0.16 (i.e., p ≥ 0.60 for o=1,
   p ≤ 0.40 for o=0). Specify the resolution year/window.
- **Sources**: ≥2 inline citations to existing findings, atlas stubs, or external primary sources.
```

## Constraints on item selection

### MM→DM half (5 items, all historically resolved)

Each item must be a **DM machine that actually emerged 1900–2025**, predictable in principle from the MM card set on disk circa some `observation_year` ∈ [1850, 1980]. The agent is performing a hindcast: given MM context at `observation_year`, what should the simulator have produced?

- **Item must be a specific DM card** that is either already in the atlas (`research/09-atlas/dm-mm-industrial-stubs/findings.md` DM section) or that the agent introduces by name with full schema discriminators (id, `parent_machine=DM`, `phase_in_parent`, ≥1 `cross_era_couplings` to an MM source machine).
- **Spread across DM clusters** — at least 3 of the 5 must hit different DM clusters (platform, AI infra, decentralized identity, open-source, attention economy, etc.).
- **Spread across observation years** — at least two distinct `observation_year` values used across the 5; allows scoring "how much MM context is sufficient."
- **At least one of the 5 must be a `substrate_jump` cross-era coupling type** (Wave 6 `cross-era-coupling-typology` finding); at least one must be a `crypto_continuation` lineage (Wave 6 `machine-substitution-lineage` finding) where the DM machine's identity claim toward an MM predecessor is contested. These force the scorecard to discriminate snapshot-vs-lineage modes.
- **Suggested seed pool** (pick 5; you may substitute with rationale):
    - AWS / cloud-as-utility (predictable from MM electric-utility + telco circa 1980)
    - Linux + open-source ecosystem (predictable from MM-Dusk heretic communities + university research culture circa 1980)
    - Wikipedia / crowdsourced knowledge production (predictable from MM scientific-journal + encyclopaedia tradition circa 1990)
    - Smartphone / always-on platform substrate (predictable from MM telephony + personal computer circa 1995)
    - Generative-AI inference platforms 2022+ (predictable from MM-Industrial R&D labs + DM cloud infra circa 2015)
    - Decentralized identity / cryptocurrency protocols (predictable from MM central-bank-Dusk + DM information substrate circa 2005)
    - Streaming / attention economy (predictable from MM broadcast + recording industry circa 1995)

### DM→LM half (5 items, currently unresolved, resolve by stated horizon)

Each item must be a **candidate LM machine** with stated resolution horizon (e.g., 2040, 2050, 2075). Probabilities are `[EXTRAP]` per Wave 0 convention. The agent must commit to a calibrated p ∈ [0,1] with rationale — not "depends" or ranges.

- **Item must propose a specific LM-candidate card** with id, `parent_machine=LM`, `phase_in_parent` (typically `dawn`), and ≥1 `cross_era_couplings` to a still-active DM source machine. LM Machine MUST have `motor=null` (schema §12.1.2 invariant).
- **Spread across LM hypotheses** — capture-resistance protocols, post-fiat-progress identity machines, AI infrastructure, rewilding/permacomputing, mutual-aid-at-scale, civic-cred replacing legibility-cred. Pull seed candidates from Wave 6 `cross-era-coupling-typology` findings (5 LM stubs) and `framework-native-generators` §1 forward-application list.
- **At least one item must explicitly test the `substrate_jump` LM-prediction pathway** (corporeal→incorporeal migration).
- **Mark all `confidence < 0.5` items with `[EXTRAP]` canon flag** (schema §12.1.7 invariant).

## Aggregation and pass/fail (item §"Aggregation")

After the 10 items: include an aggregation section.

- **Per-item PASS**: BS ≤ 0.16 (consistent with existing Tetlock convention).
- **MM→DM half PASS**: ≥3 of 5 items at PASS. Diagnostic: which generator failed on which item.
- **DM→LM half PASS**: at simulator training time, ≥3 of 5 items must have all three generators' confidence agreeing on the same direction (high-p or low-p). At resolution year, score with same BS threshold.
- **Aggregate PASS**: MM→DM PASS AND DM→LM coherence ≥3/5. Aggregate FAIL diagnostic: enumerate the generator-level diagnostic per Tetlock findings §"Aggregation and pass/fail threshold".

## Composition with existing findings

You must explicitly hook each generator to each item, plus:

- Cite Wave 0 `transition_mechanisms` triggers when the item depends on a transition (`mm_byproduct_load → critical`, `heretic_density > 0.05`, `fiat_progress_credibility < 0.30`, etc.).
- Cite Perez `tep_phase` lookup for timing.
- Cite Geels `transition_pathway` for the structural-substitution direction; include `substrate_jump` when the item's pathway is corporeal→incorporeal.
- Cite Wave 6 `cross-era-coupling-typology` 6-kind enum (`zombie_dependency`, `adapted_inheritance`, `hostile_inheritance`, `parasitic_extraction`, `substrate_provision`, `sublimation_coupling`) when calling out the coupling on resolution criteria.
- Cite Wave 6 `machine-substitution-lineage` `succession_type` enum when the item is a lineage-mode prediction (snapshot mode = within-card phase-shift; lineage mode = structural break with `identity_lineage_id` shared across cards).
- Cite Wave 6 `framework-native-generators` 3 generators explicitly per-item.

## Output structure (follow exactly)

```
## 1. Scope and direction split
   [1-paragraph framing; pointer to RESEARCH_AUDIT_BRIEF.md §6.4 task taxonomy]

## 2. MM→DM hindcast items (5 items)
   ### Item 1 — <name>      [per-item schema above]
   ### Item 2 — <name>
   ### Item 3 — <name>
   ### Item 4 — <name>
   ### Item 5 — <name>

## 3. DM→LM hold-out items (5 items)
   ### Item 6 — <name>      [per-item schema above]
   ### Item 7 — <name>
   ### Item 8 — <name>
   ### Item 9 — <name>
   ### Item 10 — <name>

## 4. Aggregation rubric
   [per-item BS, half-PASS, aggregate-PASS, generator-diagnostic decomposition]

## 5. Composition with existing findings
   [Wave 0 + Perez + Geels + Wave 6 (3 briefs) + framework-native-generators — explicit hooks]

## 6. Failure modes and open questions
   [where the scorecard is fragile or under-determined; calibration drift across the 25-yr DM→LM window]

## 7. Hookup to the autoresearch loop
   [how (a) generate-stubs and (b) score-plausibility scores are computed from this scorecard;
    pointer to MVP_PLAN.md Phase 4]

## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 3000 words. Hard ceiling 3500.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` — cross-era falsifiability test design.
- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` — §1, §6.4 task taxonomy, §7 gap 3.
- `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` — §4 autoresearch judge rubric ties to this scorecard.
- `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — orientation.
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — Wave 0 state-variable vocabulary, MM byproducts, transition mechanisms.
- `/Users/aneeshsathe/Code/prime-radiant/research/07-foresight-methodology/tetlock-superforecasting/findings.md` — existing 5-item scorecard (Venice-pinned; you supersede it), Brier formalism, aggregation rule.
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` — `tep_phase`, transition-probability lookup.
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` — `transition_pathway`, niche-emergence, LM landscape sensor, `substrate_jump`.
- `/Users/aneeshsathe/Code/prime-radiant/research/02-causal-substrate/framework-native-generators/findings.md` — the 3 generators (heretic-finder, bug→feature inverter, machine-space adjacency); §5 falsifiability sketch references AWS/Wikipedia/Linux supervision pairs you can build on.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 6-kind cross-era coupling enum + `substrate_jump` pathway.
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — `succession_type` enum + `identity_lineage_id` semantics.
- `/Users/aneeshsathe/Code/prime-radiant/research/09-atlas/dm-mm-industrial-stubs/findings.md` — 80-stub atlas; pull seed card ids for items.
- `/Users/aneeshsathe/Code/prime-radiant/prime_radiant/schema.py` — Pydantic v0.1 (1489 lines); §12.1 hard invariants you must respect when proposing LM cards in resolution criteria.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/{modernity,divergence,liveness}-machine.md` — Rao framing.

**Delegate via sub-subagent (Agent tool, write to `notes/<topic>.md`):**

- **Tetlock + Mellers calibration literature on long-horizon (>10-yr) forecasting** — what's the empirical floor on Brier scores at 25-yr horizons? Sub-subagent reads Mellers et al. 2014 *Psychological Science* + Tetlock 2017 commentary; produces ~1000-word notes on long-horizon calibration drift. This informs the aggregation rubric thresholds for the DM→LM half.
- **AWS / cloud-as-utility emergence pre-2006** — was the heretic-pattern (unused excess EC2 capacity → AWS as a product) visible in MM electric-utility analogies? Sub-subagent web-fetches Brad Stone *The Everything Store* + Christensen *Innovator's Dilemma* analyses + the Andy Jassy AWS founding interviews; ~1200-word notes. Strong supervision pair candidate.
- **Linux / open-source as DM-heretic-inside-MM-Dusk** — heretic-pattern (RMS, Linus inside MM university-Dusk and corporate-Dusk environments); ~1000-word notes.
- **AI inference platforms 2022+ as DM-Day emergence** — what MM/DM context circa 2015 should have predicted GPT-4–class infra by 2024? Sub-subagent: web-fetches Sutton bitter lesson, Kaplan scaling laws, OpenAI Sora/GPT history + Anthropic position; ~1000-word notes.

**Fetch yourself (web):**

- Mellers et al. 2014 on long-range forecasting calibration.
- Stratechery and similar on contemporary LM-candidate machines (open-source ecosystems, AI labs, decentralized-identity protocols, civic cred).
- Recent Brier-calibration commentary on superforecaster long-horizon limits.
- Wikipedia adoption history (Cunningham wiki → MediaWiki → 2001 Wikipedia) — was it heretic-finder-detectable circa 1995?

Use WebSearch and WebFetch aggressively.

## Constraints

- **No runnable code.** Schema fragments expressed as YAML or markdown tables, not Python.
- **Probabilities must be specific numbers.** "Likely" and "depends" do not satisfy the format.
- **All LM items must obey schema invariants** — `motor=null`, `[EXTRAP]` flag if `confidence<0.5`, ≥1 `cross_era_couplings` per Wave 6 rule.
- **Generator hits must reference the named generators verbatim** — heretic-finder, bug→feature inverter, machine-space adjacency. Do not invent new generators here.
- **Cite inline** as `(author, work, year)` or `(<finding-name>, §<section>)`. A claim without an inline citation fails the no-slop gate.
- **Use canonical Wave 0 state-variable names** (`heretic_density`, `mm_byproduct_load`, `argument_of_progress_adoption`, `plasticity_demand`, `push_fragmentation_count`, `zombie_persistence_index`, `fiat_progress_credibility`, `excess_complexity_index`, `narrative_coherence`).
- **Mark LM claims with `[CANON]` / `[EXTRAP]`** inline per Wave 0 convention.
- **Do not modify any other brief or finding.** If a Wave 6 finding seems incomplete relative to this scorecard, note it in §6 open questions — do not silently override.

## Acceptance

Supervisor §3.5 gate applies. Specifically:

1. **Structure**: 7 sections + source index; all 10 items present with all 7 per-item fields filled.
2. **Operational handles**: probabilities are numbers; resolution criteria name typed schema fields; generator hits cite named generators; Brier thresholds explicit.
3. **Worked examples**: 5 MM→DM items with historical resolution o=0/1; 5 DM→LM items with stated horizon years.
4. **Factual spot-check**: at least 3 historical claims verifiable from inline sources (AWS founding year, Wikipedia launch year, Linux first release year, etc.).
5. **World-machines lens**: every item explicitly spans an era boundary; LM gets [CANON]/[EXTRAP] inline flags.
6. **No slop**: every item has all 7 fields; no "see Wave 6" placeholders.
