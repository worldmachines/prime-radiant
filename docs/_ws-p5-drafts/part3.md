
## 5. Wave 0 firing-predicate variables (named in Wave 0, defined in patch oq-6-2)

All four were *used* undefined in Wave 0's transition mechanisms and *defined* in
`phase-0-DONE-schema/outputs/notes/oq-6-2-firing-predicate-definitions.md` (2026-05-24), then pinned
in `schema_v0.1.md` §10 lines 551–557. None is in `CANONICAL_23`; none reaches `state_emb`.

### `divergence_index`

- **Definition**: The fraction of public-discourse identity/value formations organised around
  *non-pluralist mutual exit* — active retreat from a shared canonical frame — rather than pluralist
  coexistence. It is the **kinetic** component of variety: `pluralism_index` counts how many
  formations exist; `divergence_index` measures how fast they are moving apart (Rao: "variety in a
  state of expansion and mutual retreat, something like the cosmological red shift playing out in
  civilizational configuration space").
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Composition `≈ (1 − fiat_progress_credibility) ·
  argument_of_progress_adoption · normalize(d(pluralism_index)/dt)`; measurable proxy
  `(d(pluralism_index)/dt × Δt_decade) / max(pluralism_index, ε)` gated by cross-formation citation
  rate below the polity median. Not dimensionally homogeneous (two levels times a rate); the
  threshold is Wave 0's, the composition a `[CANON-extension]`.
- **Direction**: Higher = formations retreating faster. MM→DM M2 fires above **0.20** with
  `heretic_density > 0.05`. Signature ~0.02 (1500), ~0.10 (1900), ~0.20 (2000), ~0.35–0.45 (2026).
- **Era affinity**: DM (kinematic)
- **Coining source**: Name — `research/00-world-machines-eras/findings.md` line 173 (Rao, DM II,
  §"Hume and Smith"). Definition — `phase-0-DONE-schema/outputs/notes/oq-6-2-firing-predicate-definitions.md`
  lines 11–30. The draft's ratio form (`schema_v0.1_draft.md` line 1257) is superseded.
- **Worked example**: `machine:dawn-machine-substrate-knowledge-class` = 0.88 — a machine defined
  by mutual exit from the DM canon; `machine:doughnut-economics-municipality-class` = 0.20.
- **Known conflicting uses**: `machine:bantu-iron-age-expansion-1000bce` uses it (0.25 → rising) for
  *linguistic* divergence across the Bantu family — an analogical reading (formations = languages,
  retreat = drift) that the definition does not cover but does not break. 134 entries, uniform scale.
- **Status**: `stable`

### `mutual_intelligibility`

- **Definition**: The probability that a random pair of distinct identity/discourse formations in a
  polity can transact a five-minute exchange of structured claims with the recipient correctly
  recovering at least 70 % of the intended propositions — Gooskens-style sociolinguistic
  intelligibility lifted from language pairs to discourse-community pairs. It is the
  *comprehension floor* of pluralism, not its breadth; Castells's "structural schizophrenia" is the
  mechanism, Rao's "people understanding each other less, but getting along better?" the canonical
  anchor. Wave 0 wrote it only as the prose phrase "inter-group mutual intelligibility"; the
  snake-case name was canonicalised in oq-6-2 (line 130) — which is why `grep` over `research/`
  finds no hits.
- **Unit**: `fraction` (probability)
- **Range**: [0.0, 1.0]
- **Normalisation rule**: `mean(corpus_lexical_overlap, cross_citation_rate, frame_prediction_accuracy)`
  weighted by data availability; indirect bound `≈ 1 − f(real_virtuality_saturation,
  push_fragmentation_count, plasticity_demand)`.
- **Direction**: Higher = formations still comprehend one another. DM→LM M1 fires below **0.30**
  with `pluralism_index > 3.5 bits`. Signature ~0.85 (1700), ~0.70 (1950), ~0.55 (2000), ~0.30
  ± 0.10 (2026), ~0.15 (2100).
- **Era affinity**: DM→LM boundary; `[EXTRAP]` (the only one of the four so flagged; the 5-minute /
  70 % test is the synthesis agent's, not Rao's)
- **Coining source**: Name in prose — `research/00-world-machines-eras/findings.md` line 195 (Rao,
  DM II, §"Covid + AI as Final Stage"). Definition — `oq-6-2-firing-predicate-definitions.md` lines
  34–59 (Gooskens 2013; Castells RNS p. 459).
- **Worked example**: `machine:gregorian-calendar-1582` = 0.93 — a coordination artefact almost
  every formation can read; `machine:eid-al-fitr-coordination-class` = 0.15 — moon-sighting
  authorities that do not recognise one another's claims.
- **Known conflicting uses**: `machine:bantu-iron-age-expansion-1000bce` reads it literally as
  linguistic intelligibility across ~500 languages (the source domain of the analogy);
  `machine:socialist-international-second-1889` as "shared conceptual vocabulary across national
  affiliates". Both are within the definition's spirit. 67 entries, uniform scale.
- **Status**: `stable`

### `legibility_overhead`

- **Definition**: The fraction of total state/administrative throughput consumed by measuring,
  classifying and standardising the polity — the *cost* of producing `legibility_coverage` — rather
  than acting on what is measured. A Tainter overhead ratio narrowed from "all complexity" to the
  legibility-producing share. Its crossing above `coordination_yield_index` is the MM→DM Mechanism 1
  observable signal (the "Excess Load Threshold"); Pearl's FSCL (fiscal stress) is an alias.
- **Unit**: `fraction` of administrative throughput
- **Range**: [0.0, 1.0], capped (oq-6-2 notes it "possibly extends beyond 1.0 in pathological Dusk
  states" and proposes [0, 2] with `> 1.0` = Tainter-critical for v0.2)
- **Normalisation rule**: Composition `≈ (legibility_coverage · purification_index) /
  marginal_benefit_of_complexity`, capped at 1.0; measurable proxy `admin_employment_share +
  survey/census_GDP_share + regulatory_compliance_cost_share` (pre-modern: scribes + cadastral
  officers + tax assessors as a fraction of polity payroll). Division by zero when
  `marginal_benefit_of_complexity → 0` is unaddressed anywhere.
- **Direction**: Higher = more throughput spent producing legibility; rising is the MM-Dusk
  signature. Signature ~0.15 (1900), ~0.30 (2000), ~0.40–0.50 (2026); falls back in DM Day.
- **Era affinity**: MM (`[CANON-extension]`)
- **Coining source**: Name — `research/00-world-machines-eras/findings.md` line 168 (Rao, MM III,
  §"Why Repair is Impossible"); FSCL alias `research/02-causal-substrate/pearl-causal-dag/findings.md`
  line 58. Definition — `oq-6-2-firing-predicate-definitions.md` lines 63–85 (Tainter 1988 p. 93;
  Scott; Lindsey/Niskanen).
- **Worked example**: `machine:discord-voice-community-2015` = 0.82 — moderation/classification
  overhead dominates the platform's administrative throughput; `machine:cadastral-system-norman-1086`
  = 0.25 — Domesday's survey cost was small against what it enabled.
- **Known conflicting uses**: 53 entries, uniform scale, 14 declare `fraction`. None off-referent.
- **Status**: `stable`

### `coordination_yield_index`

- **Definition**: The ratio of cross-class / cross-institution coordinated output to total
  coordination cost — how much problem-solving the polity gets per unit of legibility-administrative
  investment; the Tainter benefit/cost curve expressed positively and the inverse pair of
  `legibility_overhead`. The two are circular by construction (each contains the other), so their
  Wave 0 "crossing" is partly built in.
- **Unit**: `normalized_index` (ratio normalised to era peak)
- **Range**: [0.0, 1.0]
- **Normalisation rule**: `≈ normalize(narrative_coherence / legibility_overhead)` to the era peak
  (`schema_v0.1.md` §10); proxies `normalize(societal_output / coordination_cost)` with
  `coordination_cost = legibility_overhead × administrative_throughput`, or
  `marginal_benefit_of_complexity` normalised to [0,1]; pre-modern: net tax revenue after
  administrative cost per capita. The DM analogue `pluralism_index / push_fragmentation_count` is
  sketched, unpinned.
- **Direction**: Higher = more coordinated output per unit of legibility investment. Signature ~0.85
  (1850), ~0.65 (1950), ~0.35 (2000, "MBOC crossing zero"), ~0.20–0.25 (2026). Falling below
  `legibility_overhead` is the M1 signal.
- **Era affinity**: MM (`[CANON-extension]`); DM `[EXTRAP]` — "DM optimizes for variety not
  coordinated output"
- **Coining source**: Name — `research/00-world-machines-eras/findings.md` line 168; prose precursor
  `research/03-cyclical-dynamics/tainter-collapse/findings.md` line 118. Definition —
  `oq-6-2-firing-predicate-definitions.md` lines 89–112 (Tainter 1988; Harrington 2023).
- **Worked example**: `machine:double-entry-bookkeeping-1494` = 0.92 — a coordination technology
  with near-zero administrative overhead per unit of coordination it enables;
  `machine:pacific-climate-resilience-network-class` = 0.05.
- **Known conflicting uses**: Seven prose units re-scope the referent to village-level or
  intercropping "coordination effectiveness" — output-per-cost of a *local* coordination unit rather
  than a polity's; same scale. 339 entries.
- **Status**: `stable`

## 6. Per-machine indices (Latour, DeLanda, Bryant, Stiegler) and Wave 0 structural fields

These are typed Machine or MachineSnapshot fields in `schema.py` **and** registry names. A card may
carry the same name in both slots (e.g. `opp_strength` on 400 cards as a field and 1,101 times as an
entry); the audit's `location` column separates them.

### `delanda_territorialization`

- **Definition**: DeLanda's T axis: the degree of component homogeneity and boundary impermeability
  of an assemblage — "high = standardized components, fixed spatial-temporal boundaries, strong
  identity; low = fluid membership, porous boundaries, open system" (*Assemblage Theory* p. 3, "a
  measure of homogeneity" and "the extent to which defining boundaries have been made
  impermeable"). Edit operations `territorialize(Δ)` / `deterritorialize(Δ)` move it;
  `line_of_flight` resets it sharply downward (−0.5).
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Author's judgement of the balance point on [0,1]. `state_emb` slot 23
  (cross-cutting).
- **Direction**: Higher = more homogeneous, more impermeable, stronger identity ("strata"); lower =
  meshwork. Era signatures MM Day ~0.80, MM Dusk ~0.80 ("institutions persist"), DM Day ~0.30, LM
  Dawn ~0.45 `[EXTRAP]`. Quadrant rule: high-T + high-C = strata; low-T + low-C = classic
  assemblage.
- **Era affinity**: any
- **Coining source**: `research/01-ontology/delanda-assemblage/findings.md` line 22 (as
  `territorialization`) and lines 118–125 (DeLanda, *Assemblage Theory* 2016, pp. 3, 19, 39, via
  Daniel Little). The `delanda_` prefix first appears in
  `research/01-ontology/cross-era-coupling-typology/findings.md` line 35 with no rename note.
- **Worked example**: `machine:westphalian-nation-state-1648` = 0.95 — fixed borders, standardised
  citizenship; `machine:double-entry-bookkeeping-1494` = 0.10 — a technique with no boundary of its
  own.
- **Known conflicting uses**: 290 entries plus 411 card fields, uniform scale. Ten prose units;
  none off-referent. The source's own caveat: T is a process, not a property — the float is "a
  momentary balance point".
- **Status**: `stable`

### `delanda_coding`

- **Definition**: DeLanda's C axis: the degree to which outcomes are generated by a grammar or
  algorithm rather than participant discretion — "high = rule-governed, algorithmic; low =
  improvised, discretionary, decoded" (*Assemblage Theory* p. 3). Coding decay with T held high
  ("territory without functioning code") is the energetic zombie; a `delanda_coding` delta > 0.30
  across a phase transition with lifespan and charter continuity is the `adapted_inheritance`
  coupling signal.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Author's judgement on [0,1]; not embedded.
- **Direction**: Higher = more rule-governed. Era signatures MM Day ~0.85, MM Dusk ~0.45, DM Day
  ~0.28, LM Dawn ~0.15 `[EXTRAP]`.
- **Era affinity**: any
- **Coining source**: `research/01-ontology/delanda-assemblage/findings.md` lines 23, 25, 118–125
  (DeLanda 2016 p. 3, p. 39; *A Thousand Years of Nonlinear History* 1997 for the Académie
  Française coding-consolidation); `delanda_coding` name in `cross-era-coupling-typology/findings.md`
  line 37.
- **Worked example**: `machine:double-entry-bookkeeping-1494` = 0.98 — outcomes are fully
  algorithmic; `machine:mesopotamian-canal-irrigation-class` = 0.05 at its earliest snapshot,
  peaking "with the Code of Hammurabi's codified canal-maintenance liability law".
- **Known conflicting uses**: 418 entries plus 411 fields, uniform scale. Eleven prose units. The
  oq-6-14 note extends "coding" to Stiegler's practice-grammar (proletarianisation as
  grammatization-induced coding collapse "even while the on-disk schema remains intact") — two
  codings under one axis; no card yet exploits the ambiguity.
- **Status**: `stable`

### `purification_index`

- **Definition**: The strength of a polity's formal enforcement of the nature/culture separation,
  measured against the actual density of hybrid actants it produces but refuses to acknowledge —
  Latour's *modern constitution* as a regime variable. "*Not* a measure of actual purity — modernity
  never achieves actual purity. A measure of the *effort* to enforce the boundary, which
  paradoxically drives hybrid proliferation." Measurable proxy: the ratio of purification-enforcing
  governance instruments to hybrid-acknowledging ones per polity per decade.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Ratio proxy on [0,1]; store directly. Feeds `legibility_overhead` and the
  rate law `d(mm_byproduct_load)/dt ∝ purification_index × legibility_coverage`.
- **Direction**: Higher = stronger enforcement of separation → faster unacknowledged hybrid
  production. Bands: HIGH 0.7–1.0 (MM Dusk), DECLINING 0.3–0.7 (transition), LOW 0.0–0.3 (DM
  Day). `hostile_inheritance` fires when the older machine is above **0.60**.
- **Era affinity**: MM (peak 1750–1950; an MM-zombie flag in DM Day)
- **Coining source**: `research/01-ontology/latour-actor-network/findings.md` lines 96–120, 189–196
  (Latour, *We Have Never Been Modern* 1993); coupling threshold in
  `cross-era-coupling-typology/notes/latour-translation-betrayal.md` lines 27–34. Patch oq-6-11
  severed the earlier REL→purification derivation (authoring guide pitfall P24).
- **Worked example**: `machine:inquisition-spanish-1478` = 0.92 — the paradigm enforcement of a
  category boundary; `machine:dawn-machine-substrate-knowledge-class` = 0.08.
- **Known conflicting uses**: 59 entries plus 389 fields, uniform scale. Latour scopes it per polity;
  the schema places it per Machine — cards apply it to firms and platforms without incident.
- **Status**: `stable`

### `black_box_depth`

- **Definition**: How deeply nested a machine's internals are — Latour's black-boxing (a
  heterogeneous network that "functions so reliably and routinely that it is treated as a single
  entity"), opened by "breakdown, crisis, or controversy". 0 = transparent; high = deeply
  black-boxed; crisis *reduces* it. Mapped to the AIME [HAB] Habit mode. Recoverable on crisis —
  contrast `proletarianization_risk`, which is the irrecoverable form.
- **Unit**: `count` (nesting depth, integer)
- **Range**: [0, ∞) per the coining source; the corpus declares `[0, 20]` on 29 of 44 entries and
  holds values in [3, 12]
- **Normalisation rule**: Raw depth; not embedded. Declare `[0, 20]` if a range is given (the
  corpus convention) — 15 entries carry none.
- **Direction**: Higher = more hidden internals. OPP chokepoints are high-depth; "`black_box_depth =
  max AND proletarianization_risk = high` is the diagnostic for irrecoverable opacity".
- **Era affinity**: any
- **Coining source**: `research/01-ontology/latour-actor-network/findings.md` lines 17, 25, 167, 199
  (Latour, *Reassembling the Social* 2005; Callon–Law punctualisation); HAB mapping
  `phase-0-DONE-schema/outputs/notes/oq-6-11-aime-mode-mappings.md` line 31. No recomputation rule
  exists ("crisis-driven decrease is qualitative").
- **Worked example**: `machine:info-substrate-genai-EXTRAP` = 12 (`[0, 20]`) — weights, training
  data, RLHF, deployment stack, each opaque to the next; `machine:joint-stock-company-platform-1980`
  = 3.
- **Known conflicting uses**: 44 entries plus 411 fields. `schema.py` line ~1418 types the field
  `Optional[int]` with no non-negativity bound and no "derived" status despite the phase-0 note
  calling it hookable-derived. No semantic conflict.
- **Status**: `stable`

### `opp_strength`

- **Definition**: The indispensability of an Obligatory Passage Point — Callon's "if you want to
  achieve X, you must pass through *me*". An OPP "is held together by the continuous re-enrollment of
  passing actors. If alternatives become viable, the OPP collapses." Proxy: the inverse count of
  viable alternative routes. Declining `opp_strength` with persisting infrastructure is an MM machine
  going `bright → satellite` (zombie).
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: `opp_strength = 1 − (viable alternative routes / total routes)`; a second,
  different proxy (PageRank / betweenness centrality) is suggested in `notes/reassembling.md` line 98.
  `state_emb` slot 21 (cross-cutting).
- **Direction**: Higher = more actants must route through this node.
- **Era affinity**: any
- **Coining source**: `research/01-ontology/latour-actor-network/findings.md` lines 18, 27, 46
  (Callon 1986, "Some Elements of a Sociology of Translation"; Latour). Marked "derived" in
  `schema_v0.1.md` §3.11 and on `TranslationEvent`; `schema.py` carries it as plain
  `Optional[Float01]` with no derivation code.
- **Worked example**: `machine:asml-euv-lithography-monopoly-2019` = 0.98 — there is no second EUV
  route; `machine:ig-farben-chemical-cartel-1925` 2026 value = 0.0 (dissolved 1952).
- **Known conflicting uses**: 1,101 entries plus 400 fields, uniform scale; 41 prose units. One
  self-flagged departure: `machine:cotton-american-south-plantation-1793` Union-blockade snapshot
  notes "the export chokepoint disrupted, not strengthened … a sharp departure from the state
  variable's usual meaning at this card". No scale conflict.
- **Status**: `stable`

### `double_click_error`

- **Definition**: A detector flag for Latour's AIME anti-mode [DC] Double-Click — "the modernist
  illusion of unmediated information transfer". Coined as `purification_error` (fires on claims of
  unmediated access to nature = the MM constitution in action); patch oq-6-11 renamed and broadened
  it to fire on *any* cross-modal "transparent transfer" claim without translation work
  (REL-read-as-REF = creationism; POL-read-as-LAW = legalism; TEC-read-as-POL = technological
  determinism) and made it a `mode_set` consistency check.
- **Unit**: `bool`
- **Range**: {true, false}
- **Normalisation rule**: Boolean; `state_emb` would coerce to 0/1 but the name is not in
  `CANONICAL_23`.
- **Direction**: `true` = the machine makes a Double-Click category error.
- **Era affinity**: any (post-patch; originally MM)
- **Coining source**: Original — `research/01-ontology/latour-actor-network/findings.md` line 174;
  rename — `phase-0-DONE-schema/outputs/notes/oq-6-11-aime-mode-mappings.md` lines 41, 98–101, 111
  (Latour, *An Inquiry into Modes of Existence* 2013, via secondary sources — the primary text was
  never accessed). `research/SYNTHESIS.md` line 53 still lists the old name.
- **Worked example**: `machine:openai-gpt4-instance-2023` = `true` — the interface claims transparent
  transfer of meaning from weights to answer; `machine:k-pop-trainee-system-sm-1995` = `false`.
- **Known conflicting uses**: 11 entries (10 bool) plus 332 fields. `machine:gemini-instance-2023`
  stores **0.45 with `[0, 1]`** — a probability of error, not a flag. Minor; one card.
- **Status**: `stable` (the one float should become a bool at the next card pass)

### `proletarianization_risk`

- **Definition**: The risk that the lineage carried by a machine's tertiary retentions is no longer
  being re-internalised by living practitioners — Stiegler's proletarianisation ("those economic
  actors who are without knowledge because they are without memory: their memory has passed into the
  machine"). The LM-distinctive lineage failure: the technical memory persists (weights on disk,
  archived RFCs) but no one re-internalises it as living competence — "inscribed-but-dead". Proxies:
  the ratio of practitioners with deep operational mastery to operators relying on opaque outputs;
  degree of grammatisation of the practice; whether interpretability is degrading toward
  black-box-without-recovery.
- **Unit**: `fraction` (risk)
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Proxy ratio on [0,1]; store directly. The termination threshold θ is
  `[EXTRAP]`, uncalibrated; the authoring guide (P27) reads `> 0.5` as loop failure.
- **Direction**: Higher = the re-internalisation loop is closer to failure.
- **Era affinity**: LM and late DM; `null` for MM cards by convention
- **Coining source**: `phase-0-DONE-schema/outputs/notes/oq-6-14-stiegler-lm-lineage.md` lines
  54–62, 85–89, 97 (Stiegler, *Technics and Time, 1* 1998; *For a New Critique of Political Economy*,
  via secondary sources; `wave_source = wave6_stiegler`). `research/SYNTHESIS.md` line 54 credits
  "Stiegler-Sloterdijk via DM-Four"; `schema_v0.1.md` §10 says "01-latour / stiegler" — three
  provenance labels for one field.
- **Worked example**: `machine:llm-inference-platform-class` = 0.75 — operators rely on outputs no
  practitioner can re-derive; `machine:community-land-trust-class` = 0.15 — competence is
  re-internalised by every stewardship cohort.
- **Known conflicting uses**: 242 entries plus 82 fields, uniform scale, 100 declare `fraction`.
  None off-referent.
- **Status**: `stable`

### `gravitational_weight`

- **Definition**: Path strength — the weight of a coupling edge over which `gravitational_type`
  (bright / dim / dark / rogue / satellite / black_hole) is derived by PageRank. Operationalises
  Bryant's *gravity*, "the manner in which one machine bends the space-time movement and becoming of
  another entity" (*Onto-Cartography* p. 188). Coined as a required **Path** field; the schema also
  carries it as an optional Machine field and a registry name, and cards author it on the machine as
  "how much this machine bends the field around it".
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Author's judgement on [0,1]; `state_emb` slot 22 (cross-cutting);
  `gravitational_type` = NetworkX `pagerank(weight="gravitational_weight")` over the Path graph.
- **Direction**: Higher = stronger bending of other machines' trajectories; heaviness ≈ high weight
  plus many satellite dependencies. Geels reconfiguration signal: niche→regime path weights rising
  monotonically.
- **Era affinity**: any
- **Coining source**: `research/01-ontology/bryant-onto-cartography/findings.md` lines 92, 140, 389
  (Bryant, *Onto-Cartography* 2014, ch. 7 — the field name is the agent's coinage on Bryant's
  "gravity"); pilot `notes/pilot-findings-notes.md` line 17.
- **Worked example**: `machine:suez-canal-1869` = 0.95 — a chokepoint that bends global shipping;
  `machine:notion-knowledge-workspace-2016` = 0.05.
- **Known conflicting uses**: 695 entries plus 420 fields, uniform scale. Scope drift (Path field →
  Machine field) is a schema fact, not a card conflict.
- **Status**: `stable`

### `machine_lifespan`

- **Definition**: The expected total lifespan of the machine in years — Rao's lifespan
  acceleration (Paleolithic ~100,000 → Neolithic ~15,000 → Bronze Age ~4,000 → Medieval ~700 → MM
  ~800 → LM possibly ~300), the "required field for non-stationary cycle-time modeling". The schema
  does not say whether it is (a) the class's typological lifetime, (b) the card's elapsed time, or
  (c) the mean instance lifetime (`implementation_notes.md` §V2.1 lines 358–369 proposes splitting
  into `class_lifespan_estimate` + derived `elapsed_years`). Dominant corpus usage is (a).
- **Unit**: `years`
- **Range**: `schema.py` enforces [25, 100,000] on the Machine field (v0.1's [100, 100,000] floor
  was relaxed for DM platforms); the 53 `state_variables[]` entries hold [90, 400]
- **Normalisation rule**: Raw years. **Declare `normalization_range: [25, 100000]`** if authored as an
  entry — none of the 53 does, and although the name is not in `CANONICAL_23`, any future embedding
  would clamp them to 1.0.
- **Direction**: Higher = longer expected life; the secular trend is downward across eras.
- **Era affinity**: any (required on every machine)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 31, 156–158 (Rao, via
  matiswiki `world-machines`); made required in
  `research/01-ontology/bryant-onto-cartography/findings.md` line 45.
- **Worked example**: `machine:community-radio-india-class` = 90 years (the corpus minimum, below
  v0.1's old floor); `machine:pluralism-substrate-infrastructure-class` = 400.
- **Known conflicting uses**: All 53 entries are on `*-class` LM/DM cards and all read as (a). The
  420 Machine fields are the primary home. The (a)/(b)/(c) ambiguity is documented, not exhibited.
- **Status**: `needs-schema-change` — adopt the V2.1 split, or at minimum pin reading (a) in
  `schema_v0.1.md` §3.4.

### `regime`

- **Definition**: The Cynefin domain of the machine: `clear` / `complicated` (ordered — cause and
  effect knowable or discoverable; Knightian *risk*) versus `complex` / `chaotic` (unordered —
  deducible only in hindsight or not at all; Knightian *uncertainty*). It sets the LLM reasoning
  mode at each edit step. Per-era defaults: MM Dawn/Day `complicated`; MM Dusk `complex → chaotic`;
  DM Dawn/Day `complex`; LM Dawn `chaotic` (Wave 0's "chaotic-leaning" collapsed to the enum).
- **Unit**: `enum`
- **Range**: {`clear`, `complicated`, `complex`, `chaotic`} (`schema.py` `Regime`; Snowden's fifth
  domain, Disorder, is not adopted)
- **Normalisation rule**: None; a string. As a `state_variables[]` entry it is masked out of any
  embedding.
- **Direction**: Ordered → unordered along Snowden's axis; not a scalar. Ritchey CCA hard-rejects
  `MM-Day + chaotic`; Tetlock calibration is suppressed in `complex`/`chaotic`.
- **Era affinity**: any (required on every Machine and every MachineSnapshot)
- **Coining source**: `2026-04-27.md` line 307 (Brander augmentation); canonicalised
  `research/00-world-machines-eras/findings.md` lines 122–124; per-era table
  `research/07-foresight-methodology/brander-deep-future/findings.md` lines 173–193 (Snowden & Boone,
  HBR 2007).
- **Worked example**: `machine:open-source-ecosystem-class` = `complex` as an entry (the class-level
  assemblage regime) alongside its Machine field; `machine:wikipedia-as-lm-commons-instance-2001` =
  `chaotic`.
- **Known conflicting uses**: 14 entries (12 `chaotic`, 2 `complex`), 420 Machine fields, 1,181
  snapshot fields. The entry form is redundant with the field on every card that uses it.
- **Status**: `stable`

### `class_agency_delta`

- **Definition**: Rao's six bilateral class relationships of Modernity (Monarch↔Oligarchy,
  Monarch↔Technocracy, Monarch↔Workers, Oligarchy↔Technocracy, Oligarchy↔Workers,
  Technocracy↔Workers), each scored for the agency of the weaker party: −1.0 = complete
  subordination, +1.0 = parity or better. Secular trend: "previously suppressed classes gain
  persistent new agency"; MM→DM M5 fires when all six hold stable non-negative parity for 25 years.
  The atlas made it per-snapshot after Manchester's "rising then falling" trajectory flipped sign
  within one card's life; Dator reads its trend (`falling` → Disciplined Society, `regressing` →
  Collapse).
- **Unit**: `signed_score` per relation
- **Range**: [−1.0, +1.0] per relation; the dict's keys are free strings in `schema.py`
  (`dict[str, float]` on `MachineSnapshot`) — no `ClassRelation` enum exists
- **Normalisation rule**: Store the dict on the snapshot; the card-level `state_variables[]` entry, if
  any, should be a dict of the same shape or omitted. Not embedded.
- **Direction**: Higher = more agency for the previously weaker party. All six expected to move
  −0.8 → 0.0 over 1200 → 2000.
- **Era affinity**: MM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 74–76, 185 (Rao, "The
  Modernity Machine I", §"The Six Relationships"); per-snapshot shape
  `research/09-atlas/dm-mm-industrial-stubs/findings.md` §3.1 item 5 (line 624); trend enum
  `research/07-foresight-methodology/dator-four-archetypes/findings.md` lines 37, 44, 49.
- **Worked example**: `place:johannesburg-1886-2025` snapshot 1902–1948:
  `{Chamber-of-mines-over-african-migrant-labour: 0.70, White-mineworkers-over-chamber-wage-policy:
  -0.35}` — note the keys name the *dominant* party and the sign reads as that party's agency, which
  is the corpus's dominant convention and the **inverse** of Wave 0's weaker-party scoring.
- **Known conflicting uses**: **Three value types at card level.** Of 47 entries: 28 are strings
  ("[CANON] PER-SNAPSHOT dict — see phase_snapshots…", "TRAJECTORY: see per-snapshot dicts",
  "POSITIVE(labor): see per-snapshot dict", "[STUB] — per-snapshot dict"), 10 are dicts, 9 are
  floats in [−0.75, −0.45] (`machine:container-shipping-sealand-1956` −0.75,
  `machine:walmart-logistics-complex-1962` −0.45 — a single scalar for six relations). The 1,093
  snapshot dicts are the real data and use free-text keys that name a dominant party
  ("Chinese-state-linked-industrial-capital-over-DRC-cobalt-assets: 0.70"), so the sign convention is
  the reverse of the coining source's. Strings pass validation because `value: Any`.
- **Status**: `needs-schema-change` — type the snapshot field's keys (or at least require a
  `dominant-over-weaker` key grammar and pin the sign convention), and reject non-dict card-level
  entries.
