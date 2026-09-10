
## 3. DM core (Wave 0)

### `pluralism_index`

- **Definition**: The Shannon entropy, in bits, of the distinct identity/value formations visible in
  a polity's public discourse — the DM's core optimisation target ("spawns variety and
  proliferation"). It counts *how many* formations exist and how evenly attention is spread across
  them; it says nothing about how fast they are moving apart (that is `divergence_index`) or whether
  they can still understand one another (`mutual_intelligibility`).
- **Unit**: `bits`
- **Range**: [0, ~6] (Wave 0: "asymptote unknown"; the corpus's own ceiling is 6.0 bits ≈ 64
  equiprobable formations)
- **Normalisation rule**: `H = −Σ pᵢ log₂ pᵢ` over formations. **Always declare
  `normalization_range: [0, 6]`** — `state_emb` slot 8 divides by the declared range, and the
  `[0,1]` fallback clamps every value above 1 bit to 1.0.
- **Direction**: Higher = more, and more evenly weighted, formations. ~0.5 bits (1600) → ~1.5 (1900)
  → explosive post-2000. DM→LM M1 fires above **3.5 bits** AND `mutual_intelligibility < 0.30`.
- **Era affinity**: DM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 94–96 (Rao, "The
  Divergence Machine I", §"Core Optimization"; matiswiki `divergence-machine`). Alias `pluralism`.
- **Worked example**: `machine:reddit-community-platform-2005` = 5.1 bits, `[0, 6]` — tens of
  thousands of subreddits with a long-tailed attention distribution; `machine:asml-euv-lithography-monopoly-2019`
  = 0.0 — one formation, no entropy.
- **Known conflicting uses**: **Two scales.** 131 entries are in bits (77 with `[0,6]`, 1 with
  `[0,5]`, 54 with **no range** — clamped to 1.0 in `state_emb`, so Apple at 3.2 bits and Airbnb at
  1.0 bit embed identically). 62 entries declare `[0,1]` and hold values in [0, 0.8] with no unit:
  `machine:adyen-merchant-payments-2006` 0.38/0.70/0.50, `machine:aws-cloud-infrastructure-2006`
  0.25, `machine:pluralism-substrate-infrastructure-class` 0.8 (`fraction`) — these are fractions of
  *something* (share of discourse that is plural?) that the authors never named; they are not
  entropies. Fifteen entries carry neither unit nor range, mixing both readings
  (`place:hong-kong-1980-2020` 3.2/3.8/2.4 are bits; `machine:foxconn-global-assembly-platform-1988`
  0.65/0.35/0.52 are not). One card uses both forms: `place:dubai-2000-2020` (1.0 rangeless, 1.2
  `[0,6]`). The two populations are **not comparable**; 0.7 in the fraction population is a
  high-pluralism reading, 0.7 bits is ASML-adjacent.
- **Status**: `contested` — bits is dominant (131 vs 62) and is the coined meaning; the `[0,1]`
  population needs a card-side repair (either re-express in bits or move to a different name).

### `argument_of_progress_adoption`

- **Definition**: The fraction of discourse that treats progress as non-stationary pluralist
  exploration rather than as an optimism-versus-pessimism debate — Rao's *Argument of Progress*, the
  DM epistemology that replaces Fiat Progress ("a dynamic pluralist discourse reflecting a changing
  understanding of a rapidly expanding scope of experienced reality"). It is the complement of
  `fiat_progress_credibility` in kind, not arithmetically.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Share of discourse; store directly. `state_emb` slot 9.
- **Direction**: Higher = more discourse in Argument-of-Progress mode. ~0.02 (1650) → ~0.10 (1800) →
  ~0.35 (2000) → ~0.65 (2025, "Covid + AI as step-change"). M4 signal `> 0.20`; DM→LM M1 signal
  ~0.80+; POM tick rule `> 0.40`.
- **Era affinity**: DM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 98–100 (Rao, "The
  Divergence Machine II", §"The Turned On Threshold"; matiswiki `argument-of-progress`). Alias
  `argument_of_progress`.
- **Worked example**: `machine:ipcc-climate-science-machine-1988` = 0.88 — consensus-by-argument
  under explicit uncertainty ranges is the institutional form of the Argument of Progress;
  `machine:joint-stock-company-industrial-1850` = 0.90 is the outlier (see below).
- **Known conflicting uses**: `machine:joint-stock-company-industrial-1850` = 0.90 on an MM Day
  machine reads as a misapplication (an 1850 industrial company running on pluralist non-stationary
  progress discourse is not what Rao describes); `machine:congolese-cobalt-mining-class` re-scopes it
  to "global credibility of the EV/decarbonization 'progress' narrative", which is a
  *Fiat*-progress credibility measure wearing the Argument-of-Progress name. Scale is uniform.
- **Status**: `stable`

### `push_fragmentation_count`

- **Definition**: The count of independent innovation centres — cities, labs, movements, protocol
  families — operating without a shared coordinating telos. It is the DM's *push* character made
  countable: DM history "is a much stronger function of grounding conditions — local context,
  initial state, particular contingencies — than convergent history", so the number of uncoordinated
  sources is the state. Wave 0 anchors: MM Day ~5–20, DM Dawn 20–200, DM Day 200–2,000. The
  denominator is *the machine's own field*: what counts as an "independent centre" is set by the
  card (competing pathways, forks, instances, sites) and must be named in `unit`.
- **Unit**: `count` (raw observation); stored either as the raw integer **with a declared
  `normalization_range`**, or as a `normalized_index` in [0,1]
- **Range**: [0, ∞) raw; [0,1] normalized
- **Normalisation rule**: Proposed canonical: `value = clamp(log10(count + 1) / 3, 0, 1)` (1 → 0.10,
  10 → 0.35, 100 → 0.67, 1,000 → 1.0, matching POM's `> 1000` saturation and Wave 0's DM Day band).
  Raw integers are admissible only with a `normalization_range` whose upper bound is the field's
  plausible ceiling — `state_emb` slot 10 min-max normalises by that range and, absent one, clamps to
  1.0.
- **Direction**: Higher = more uncoordinated centres (stronger push).
- **Era affinity**: DM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 102–104 (matiswiki
  `pull-vs-push-machines`; Rao, DM I). `schema_v0.1.md` §10 pins `int | open | log normalize`. Wave 0
  open question 8 (line 236): the *source* of push forces is unspecified — "do not wire causal edges
  from a 'push source' node". Alias `fragmentation`.
- **Worked example**: `machine:fediverse-protocol-collective-class` = 8,000 (`count (active Fediverse
  instances …)`, `[1, 100000]`) — instances are the natural centre; under the proposed rule 8,000 →
  1.0. `machine:linux-open-source-ecosystem-1991` = 600 (`[1, 10000]`, distributions) → 0.93.
- **Known conflicting uses**: **This is the escalation's exhibit and the audit confirms it is
  worse than reported.** 240 entries, 18 distinct declared ranges (`[0,20]`, `[1,20]`, `[1,100]`,
  `[0,50]`, `[1,100000]`, `[0,500]`, `[1,200]`, `[1,10000]`, `[10,1000000]`, `[0,1000000000]`…),
  85 raw integers with **no** range (all embedded as 1.0), 6 floats in [0.35, 0.8] on
  `machine:australian-iron-ore-pilbara-class`, `machine:congolese-cobalt-mining-class`,
  `machine:factory-fishing-fleet-class` that are normalized indices. The escalation's pair:
  `machine:cuban-medical-internationalism-class` = 51 with `[1, 100000]` (deployment destinations)
  → 0.0005 in `state_emb`; `machine:ivf-clinic-reproductive-economy-class` = 7 with `[0, 20]`
  (competing institutional pathways) → 0.35. The most fragmented machine in the corpus by count,
  `machine:github-code-collaboration-2008` = 420,000,000 (`public-repositories`, one entry
  `[0, 1e9]` → 0.42, three entries rangeless → 1.0), sits below the IVF clinic on the IVF clinic's
  scale. Referents also range from *sites* (Cuban destinations) through *institutional pathways*
  (IVF, gay-marriage) to *artifacts* (repositories, DID methods) to *actors* (ASM miners, flag
  states). Only the log rule makes any of these commensurable, and only after each card names its
  referent.
- **Status**: `contested`

### `ontological_doubt_prevalence`

- **Definition**: The fraction of elite actors operating without premature commitment to an existing
  moral or ideological scheme — the "divergentist move": "accept the dread, avoid premature
  commitment, choose instead to live in ontological doubt while the nature of reality shakes itself
  out." A polity-level share of elites, not a property of a sub-machine.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Share of elite actors; store directly. `state_emb` slot 11.
- **Direction**: Higher = more elites in ontological doubt (DM Day maturing). DM Dawn ~0.05 (Spinoza,
  Hume, Smith); DM Day 0.10 → 0.45 (2000–2200 est.).
- **Era affinity**: DM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 106–108 (Rao, "The
  Divergence Machine II", §"Progress is Not a Game"). Alias `ontological_doubt`.
- **Worked example**: `machine:openai-foundation-model-lab-2015` = 0.82 — a lab whose elite explicitly
  refuses to commit to what its artefact is; `machine:argument-of-progress-collective-class` = 0.28.
- **Known conflicting uses**: `machine:congolese-cobalt-mining-class` uses it for *consumer* doubt
  about whether EV supply chains are clean — public, not elite, and about a product rather than an
  ontology. `framework-native-generators` reads it per sub-machine (`sm.ontological_doubt_prevalence`)
  where Wave 0 defines it per polity. Scale uniform; 31 entries.
- **Status**: `stable`

### `zombie_persistence_index`

- **Definition**: The fraction of institutional energy that maintains Modernity Machine forms during
  the DM Day — Rao's *energetic zombie*: "massive energy, little evolutionary intelligence. Almost
  everything in current news headlines is late modern." It is authored on the MM machine that is
  persisting, and read by DM-Day mechanisms as the drag they must overcome. Distinguish from
  *crypto-continuation* (the Fed post-2008: an MM form hosting a DM-Dawn machine), which is a
  `succession_type`, not a high zombie value.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Share of institutional energy; store directly. `state_emb` slot 12.
- **Direction**: Higher = more energy still flowing through MM forms. ~0.99 at 2000, declining.
  POM M01 fires above **0.60** and rising (drain rate ≈ 0.15 per unit above 0.60); Geels substitution
  pathway `> 0.60`; heretic shelter criterion `> 0.30`.
- **Era affinity**: DM (measures MM residue; `schema_v0.1.md` §10 lists it under DM core)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 110–112 (Rao, "The
  Divergence Machine I", §"Taxonomy of Post-Modernity Currents"). Alias `zombie`.
- **Worked example**: `machine:sears-roebuck-mail-order-1886` = 0.92 — the catalogue form persists at
  full energy long after its evolutionary logic ended; `machine:ig-farben-chemical-cartel-1925` = 0.0
  ("historical card: machine dissolved 1952; no zombie persistence").
- **Known conflicting uses**: Twenty-seven prose units, several of which encode the
  `artifact_type_in_2026` enum in the note ("energetic_zombie: BASF ~$90B revenue"; "intelligent_ghost:
  keiretsu structural DNA persists") — consistent with the definition. Two entries measure something
  else on the same scale: `fraction (deferred-maintenance fraction of replacement value)` on the
  highway card and `fraction (persistence despite formal illegality)` on the dowry card are
  *persistence-of-practice* measures, not institutional-energy shares.
- **Status**: `stable`

### `plasticity_demand`

- **Definition**: The required rate of identity-form change per individual per lifetime — Malabou's
  *plasticity* (actively giving and taking form) as distinct from MM *flexibility* (adapting within a
  fixed form); "AI automation of cognitive labor is current driver". Wave 0 coins it "normalized"
  but unbounded, with anchors ~0.1 (1600) → ~1.0 (2000) → ~3.0 (2026) and a DM→LM fire at **3.5**
  sustained 25 years. The corpus uses it, on all 143 entries, as a [0,1] index (range [0.3, 0.95]).
  This entry pins the [0,1] index as canonical with the Wave 0 fire threshold at the top of the
  scale.
- **Unit**: `normalized_index` (raw observation: identity-form changes per lifetime)
- **Range**: [0.0, 1.0]
- **Normalisation rule**: `value = clamp(raw / 4.0, 0, 1)` so Wave 0's 1.0 (2000) → 0.25, 3.0
  (2026) → 0.75, and the 3.5 fire threshold → 0.875. `state_emb` slot 13. (The corpus median of
  0.80 then reads as ≈3.2 changes per lifetime — high, but the corpus is DM-platform-heavy.)
- **Direction**: Higher = faster required identity change.
- **Era affinity**: DM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 114–116 (Rao, DM I,
  §"Relation to the Modernity Machine"; matiswiki `divergence-machine` §"Plasticity vs.
  Flexibility"; Malabou). `schema_v0.1.md` §10 pins `unbounded | log normalize`. POM tick rule 1:
  `+ 0.15 × zombie_persistence_index` per tick. Alias `plasticity`.
- **Worked example**: `machine:tsmc-advanced-semiconductor-foundry-1987` = 0.95 — a workforce whose
  competence must be re-formed every process node; `machine:salesforce-crm-platform-1999` = 0.30.
- **Known conflicting uses**: Scale is uniform in the corpus (143/143 in [0,1]); the conflict is
  with the coining source's unbounded scale, under which no card value exceeds 1 and the 3.5 fire
  threshold can never be reached. Nothing in the corpus was authored against the Wave 0 scale.
- **Status**: `needs-schema-change` — re-pin `schema_v0.1.md` §10 from `unbounded | log normalize`
  to `[0,1] | normalized_index` with the `/4.0` rule.

### `heretic_density`

- **Definition**: The fraction of high-status actors whose intellectual work is oriented toward the
  Dawn machine of the next era rather than the Day machine they nominally inhabit — the indicator of
  Dawn-machine strength inside the incumbent. It is era-relative: Spinoza, Hume and Smith are MM
  heretics oriented to DM; a DM heretic today is oriented to LM.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0] (added at schema synthesis; Wave 0 gives only `float`, "fraction")
- **Normalisation rule**: Share of high-status actors; store directly. `state_emb` slot 14.
- **Direction**: Higher = stronger Dawn machine. ~0.001 (1650) → ~0.01 (1780) → ~0.10 (2000).
  MM→DM M2 fires above **0.05** AND `divergence_index > 0.20`; generator guard `< 0.001` = "too
  early"; Geels LM lock-in `> 0.20`; POM `> 0.10` sustained.
- **Era affinity**: DM (measures LM-Dawn strength inside DM Day; MM cards use it for DM-Dawn)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 118–120 (Rao, DM II,
  §"Hume/Smith"; matiswiki `dawn-day-dusk-machine-typology`). Alias `heretic`.
- **Worked example**: `machine:linux-as-lm-heretic-instance-1991` = 0.88 — a machine defined as an
  LM heretic inside DM; `machine:ipcc-climate-science-machine-1988` = 0.08 — an orthodox DM
  institution.
- **Known conflicting uses**: 271 entries, uniform scale. Three 3.v cards re-scope it to
  *alternative-institutional-form density* ("formalization/cooperative ASM pilots and cobalt-free
  battery chemistry"; "cultured/plant-based protein incubation") — nascent-substitute share rather
  than elite orientation; comparable in spirit, not in referent.
- **Status**: `stable`

## 4. LM core (Wave 0; `[CANON-def]` or `[EXTRAP]`)

### `capture_resistance_index`

- **Definition**: The fraction of active agents exhibiting resistance to extrinsic
  instrumentalisation — "the zero-order property of liveness". Canonical minimal model: the useless
  machine that turns itself off when turned on, existing "to assert control over its own destiny".
  The only LM core variable flagged `[CANON]` outright.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Share of active agents; store directly. `state_emb` slot 15.
- **Direction**: Higher = more agents resist capture. MM Day ~0.02; DM Day ~0.10–0.25; LM Day
  ~0.50+ (speculative). DM→LM M3 fires when this "rises above 0.15" with
  `generative_ai_soc_proximity > 0.70`; Gramsci Gap composite `> 0.15`; Brander LM-Dawn regime
  condition `> 0.15`.
- **Era affinity**: LM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 132–134 (Rao, *Engineering
  Liveness*, Contraptions, Jan 2026; matiswiki `capture-resistance`). Alias `capture_resistance`. The
  pilot name `capture_resistance_rate` is non-canonical.
- **Worked example**: `machine:permacomputing-collective-class` = 0.92; `machine:x-twitter-public-discourse-2006`
  = 0.05 — fully instrumentalised discourse.
- **Known conflicting uses**: 440 entries, uniform scale. Two 3.v entries re-scope it to an
  *institution's* independent capacity to resist industry capture (`machine:australian-iron-ore-pilbara-class`:
  "the WA heritage-consent framework's own independent capacity"); one to "NGO independence from
  corporate donor and government capture" — institutional autonomy rather than agent-level
  resistance. Same scale.
- **Status**: `stable`

### `generative_ai_soc_proximity`

- **Definition**: How close generative-AI systems are to the self-organised-criticality threshold —
  Rao's "Shoggoth Threshold": GenAI is "poised between a divergent non-living process and a
  self-organized critical living process". A narrower sibling of
  `self_organized_criticality_proximity` (which ranges over key technology stacks generally).
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Proximity on [0,1]; store directly. `state_emb` slot 16.
- **Direction**: Higher = closer to SOC. 2020 ~0.10; 2025 ~0.25 (est.). DM→LM M3 **fires** above
  0.70 (with `capture_resistance_index` rising above 0.15); Brander LM-Dawn regime condition `> 0.50`.
- **Era affinity**: LM (`[CANON — framing; EXTRAP — threshold values]`)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 136–138 (Rao, *Engineering
  Liveness*; matiswiki `liveness-machine`). Pilot name `generative_ai_integration_fraction` is
  non-canonical.
- **Worked example**: `machine:indigenous-data-sovereignty-class` = 0.55 — the only card that uses
  it (two entries), reading it as how close the data-sovereignty machine's AI components are to
  self-organising.
- **Known conflicting uses**: None (one card). Note the near-duplication with
  `self_organized_criticality_proximity` — both fire at 0.70, differing only in scope.
- **Status**: `stable`

### `new_nature_density`

- **Definition**: The count, per civilizational sector, of technologically mediated regulatory
  systems operating at near-natural-law durability — Rao's *New Nature*: "regimes of reality governed
  by technologically mediated laws that are nearly as inviolable, immutable, and persistent as those
  of nature" (buried fibre, protocol standards, "mussel-covered pier piling: illegible, competitive,
  dense"). Coined as a count and a normalized index at once; the corpus uses the index.
- **Unit**: `normalized_index` (raw observation: per-sector `count`)
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Author's judgement of density on [0,1]; no numeric anchor exists (Wave 0:
  "~1 at 2000 CE → rising", no threshold). `state_emb` slot 17.
- **Direction**: Higher = more near-natural-law technological regimes.
- **Era affinity**: LM (`[CANON — concept; EXTRAP — metric]`)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 140–142 (Rao, *Engineering
  Liveness*, §"New Nature"). `schema_v0.1.md` §10's normalisation column reads "per-sector count",
  which is a denominator, not a method.
- **Worked example**: `machine:knepp-estate-rewilding-2001` = 0.55 (`normalized per-sector`) — a
  managed ecosystem whose regulatory regime is designed to become self-enforcing;
  `machine:p2p-energy-grid-class` = 0.02.
- **Known conflicting uses**: Five distinct denominators in `unit` (`fraction`,
  `fraction_productive_land`, `fraction_urban_built_environment_with_active_biotic_density`,
  `normalized per-sector`, `normalized per-sector count`) on 29 entries; the land-fraction readings
  are rewilding measures wearing this name (compare `rewilding_fraction`). Same scale.
- **Status**: `stable`

### `liveness_temporal_coupling`

- **Definition**: The degree to which time and memory exhibit bidirectional coupling — "a process
  condition in which time tells memory how to grow, and memory tells time which way to point". MM
  legibility is unidirectional memory-capture (~0.30–0.50); DM push forces reduce the memory
  constraint (~0.20); LM restores the loop (0.70–0.90, speculative). The only LM variable that is
  non-monotone across eras.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Degree on [0,1]; store directly. `state_emb` slot 18.
- **Direction**: Higher = more bidirectional coupling (more liveness). No firing threshold.
- **Era affinity**: LM (`[CANON — definition; EXTRAP — measurement]`)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 144–146 (Rao, *Engineering
  Liveness*, §"Liveness and Memory/Time"). The ledger registry (`src/prime_radiant/ledger/registry.py`
  ~line 135) later classifies it as a non-integrable coupling strength — a downstream gloss.
- **Worked example**: `machine:disaster-collectivism-network-class` = 0.90 — memory of the last
  disaster directly shapes the next response; `machine:knepp-estate-rewilding-2001` = 0.10 at its
  founding snapshot.
- **Known conflicting uses**: 157 entries, uniform scale, 80 declare `fraction`. None off-referent.
- **Status**: `stable`

### `rewilding_fraction`

- **Definition**: The fraction of the civilizational surface where liveness–death entanglement is
  permitted rather than sanitised to the periphery ("death concentrated at periphery — slaughterhouses,
  hospices, foreign wars; 'ersatz heaven of anemic liveness at center'"). The DM→LM Mechanism 4
  proxy is budgetary: the share of institutional budgets allocated to decommission/decay relative
  to maintenance/expansion. "Civilizational surface" is otherwise undefined in the coining source.
- **Unit**: `fraction` — **the denominator must be named in `unit`** (land area, estate area, budget
  share, …) because the coining source does not fix it
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Share of the named denominator; store directly. `state_emb` slot 19.
- **Direction**: Higher = more of the surface permits entanglement. MM Day ~0.05; DM Day ~0.10–0.20;
  LM Dawn ~0.30+. M4 signal: rises above **0.20**.
- **Era affinity**: LM (`[CANON — definition; EXTRAP — metric]`)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 148–150 (Rao, *Engineering
  Liveness*, §"Liveness and Death"); M4 proxy at line 207. POM line 257: the rise is `[CANON
  concept]`, its status as an LM state variable `[EXTRAP]`.
- **Worked example**: `machine:knepp-estate-rewilding-2001` = 0.85 (`fraction_of_estate_area`) —
  the estate is the surface; `machine:bioregional-rewilding-2020` = 0.55.
- **Known conflicting uses**: Eleven distinct denominators across 40 entries:
  `fraction_global_land_area` (3), `fraction_land_area`, `fraction_of_estate_area`,
  `fraction_municipal_land_in_bioregional_stewardship`, `fraction_watershed_under_ecological_stewardship`,
  `fraction_urban_built_environment_under_ecological_stewardship`,
  `fraction_of_cooperative_land_under_multistrata_canopy` … A 0.85 estate value and a 0.02 global
  value are not on the same surface; both are correct on their own. Comparison across cards is only
  defensible within one denominator. No numeric scale conflict.
- **Status**: `contested` — by denominator, not by scale; the fix is the unit vocabulary plus a
  required `denominator` note, not a card repair.

### `self_organized_criticality_proximity`

- **Definition**: Proximity to the self-organised-criticality threshold in key technology stacks —
  "SOC events in AI training are candidate signals; power-law distributions in model emergent
  capabilities as observable precursor". The general form of `generative_ai_soc_proximity`. Bak is
  not named in Wave 0; the SOC concept is unattributed there.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Proximity on [0,1]; store directly. `state_emb` slot 20.
- **Direction**: Higher = closer to SOC. DM→LM M3 *signal*: `≥ 0.70` in multiple simultaneous
  stacks; Meadows leverage-point 1 "LM threshold: crosses 0.70".
- **Era affinity**: LM (`[EXTRAP]` — the only fully-extrapolated LM core variable)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 152–154 (matiswiki
  `liveness-machine`; Rao, *Engineering Liveness*). Pearl brief: SOC dynamics are what SCMs "cannot
  natively encode" — candidate for the Mesa ABM.
- **Worked example**: `machine:hajj-saudi-administration-class` = 0.85 — crowd dynamics at the
  Jamarat are the corpus's clearest SOC system; `machine:self-organized-criticality-flow-class` =
  0.18 at its founding snapshot.
- **Known conflicting uses**: 48 entries, uniform scale, 25 declare `fraction`. The Hajj usage is
  physical-crowd SOC rather than technology-stack SOC — an extension of referent the definition
  tolerates ("key technology stacks" is illustrative).
- **Status**: `stable`
