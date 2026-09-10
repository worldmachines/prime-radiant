
## 8. Scaling, physical and dynamical variables (Hidalgo, Chaisson/Smil, Tainter, Turchin, Perez, Brander)

Nine names from the Wave 3/4 physical-substrate, cyclical-dynamics and foresight briefs. Three
(`eci`, `product_diversity`, `density_frontier`) are fields on `ScalingState` (`schema.py` lines
870–874) reached through `Machine.scaling_state`; `energy_rate_density` is a field on `Throughput`
(line 1012); `pace_layer_mismatch_stress` and `regime_fragility_counter` are fields on
`MachineSnapshot` (lines 1319–1320); `marginal_benefit_of_complexity`, `psi` and
`triple_alignment_flag` have **no field anywhere** and exist only as registry names. This is the
block where the registry and the schema disagree most: four of the nine are defined by their coining
source as *signed* or *open-range* quantities, and every one of those is used in the corpus as a
[0,1] index. None is in `CANONICAL_23`; none reaches `state_emb`.

### `eci`

- **Definition**: Hidalgo and Hausmann's Economic Complexity Index: a measure of the *productive
  knowledge* embedded in an economy, computed from nothing but which economy makes which product.
  Formally the second eigenvector of the reflections matrix `M̃ = D⁻¹ M U⁻¹ Mᵀ`, where `M` is the
  country-product matrix of revealed comparative advantage — so a high ECI means an economy makes many
  products that few other economies can make, which is a statement about tacit collective capability
  rather than about output volume.
- **Unit**: `sigma`
- **Range**: σ-normalised (mean 0, standard deviation 1) across the cohort; observed real-world range
  ≈ [−2.5, +2.5]. **Negative values are ordinary and meaningful** — they are the below-average half of
  the cohort.
- **Normalisation rule**: Compute the eigenvector, then standardise across the year's cohort (μ = 0,
  σ = 1); store the z-score. `[CANON]` from 1962 (the SITC-4 trade-data era); earlier is `[EXTRAP]`
  via `ScalingState.pre_1962_proxy`. The `can_produce_next` gate uses an ECI floor of 0.50.
  `schema.py` line 870 types it `Optional[float]` with no bound, correctly. Not embedded.
- **Direction**: Higher = more productive knowledge, more capability to make things others cannot.
- **Era affinity**: any (the formalism is era-neutral; the data is not).
- **Coining source**: `research/04-physical-substrate/hidalgo-economic-complexity/findings.md` §"ECI /
  Product Space Formalism" lines 14 and 34; Hidalgo & Hausmann, *The Atlas of Economic Complexity*
  2011/2014. Pinned at `phase-0-DONE-schema/outputs/schema_v0.1.md` lines 431 and 585. Coining anchors
  (2023): Japan +2.43, US +1.51, China +1.47, Nigeria −1.74.
- **Worked example**: `place:singapore-1965-2020` = 1.85 — the corpus maximum, and roughly right in
  σ terms for Singapore's actual ECI.
- **Known conflicting uses**: **Two departures, both corpus-wide.** (a) *No card is ever negative.*
  All 30 values are in [0.15, 1.85], with Dhaka and Nairobi at the floor of 0.15 where the real ECIs
  of Bangladesh and Kenya are around −0.5 and −1.0. The corpus is using a positive-only "capability
  quality" scale in which 0 means *no* complexity, not *average* complexity; that halves the measure's
  discriminating power at the low end and makes the sign convention — the whole point of a z-score —
  unusable. (b) *Level*: ECI is a country measure and every corpus value is set on a **city**
  (`place:new-york-city-2000` = 1.65, `place:shenzhen-1980-2020` = 1.30). Sub-national ECI is a real
  research object but is computed against a different cohort, so a city value and a country anchor
  cannot be compared. The `can_produce_next` ECI ≥ 0.50 floor was written against the country scale
  and, on the corpus's positive-only city scale, passes 24 of 30 Places.
- **Status**: `contested`

### `product_diversity`

- **Definition**: `k_c,0` in the Hidalgo formalism — the *diversity* term, the plain count of products
  in which an economy has revealed comparative advantage (RCA ≥ 1). It is the first reflection, the
  raw input from which ECI is refined by iterating diversity against ubiquity.
- **Unit**: `count`
- **Range**: integer 0–775 when computed on SITC-4 rev. 2 (the product classification the coining
  source uses); real-world country values run roughly 20–300.
- **Normalisation rule**: Count products with RCA ≥ 1 in the reference year; store the integer.
  `schema.py` line 873 types it `Optional[int]` with no upper bound; `schema_v0.1.md` line 586 leaves
  the range "open". Not embedded.
- **Direction**: Higher = the economy competitively makes more distinct things.
- **Era affinity**: any; `[CANON]` 1962+, `[EXTRAP]` earlier.
- **Coining source**: `research/04-physical-substrate/hidalgo-economic-complexity/findings.md` line
  37; Hidalgo & Hausmann 2011.
- **Worked example**: `place:new-york-city-2000` = 28 and `place:bruges-1350-1500` = 9 — the ordering
  is right and the ratio is plausible.
- **Known conflicting uses**: **Two incompatible uses of one name, one of them a different physical
  quantity.** (a) *Scale*: the 30 `scaling_state` values run 8–28, an order of magnitude below the
  SITC-4 counts the definition specifies (a city with genuine RCA in 28 SITC-4 lines would be a minor
  economy; London-1900 at 22 is not credible on that classification). The corpus is counting
  hand-enumerated *product categories*, not classification lines — internally consistent and usable
  ordinally, but not the coined measure and not comparable to any published diversity figure.
  (b) *Type and referent*: `machine:potato-andean-then-irish-class` uses the name in
  `state_variables[]` as a **float in [0.04, 0.92]** meaning "proxy for landrace/varietal genetic
  diversity under active cultivation" — the Andean varietal collapse to the Irish lumper monoculture.
  That is crop genetic diversity, not economic product diversity; it shares only the English word
  "diversity". It validates because `StateVariable.value` is `Any` and the `int` typing on
  `ScalingState` never sees it. Five occurrences on one card.
- **Status**: `contested`

### `density_frontier`

- **Definition**: How close an economy stands to the products it does not yet make: the mean *density*
  ω(c,p) — the share of a candidate product's required capabilities the economy already has, weighted
  by product-space proximity — taken over the top-20 unoccupied candidate products. It answers "what
  could this economy plausibly move into next", which is the product space's forward-looking half.
- **Unit**: `normalized_index`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: For each unoccupied product compute ω(c,p) from the proximity matrix, rank,
  take the mean over the top 20; store the result. Density threshold θ = 0.20 for a product to count as
  reachable. This is a **simulator-internal construction, not a standard Hidalgo statistic** — flagged
  as non-standard at `phase-0-DONE-schema/outputs/notes/04-physical-hidalgo.md` line 72 — so it is
  `[EXTRAP]` always, in every era, even post-1962. `schema.py` line 874, `Optional[float]`, unbounded.
  Not embedded.
- **Direction**: Higher = more adjacent opportunity; the economy is standing next to things it could
  make.
- **Era affinity**: any.
- **Coining source**: `research/04-physical-substrate/hidalgo-economic-complexity/findings.md` lines
  20–22 and 38; Hidalgo, Klinger, Barabási & Hausmann, "The Product Space Conditions the Development
  of Nations", *Science* 2007. Non-standard-construction flag at
  `phase-0-DONE-schema/outputs/notes/04-physical-hidalgo.md` line 72.
- **Worked example**: None — the name has **zero occurrences in all 420 cards**, the only Hidalgo
  field never authored. It cannot be authored by hand: unlike `eci` and `product_diversity`, it
  requires the proximity matrix to compute, so it is a derived field waiting for a pipeline.
- **Known conflicting uses**: None possible; unused.
- **Status**: `stable`

### `energy_rate_density`

- **Definition**: Chaisson's Φ_m — free energy rate density, the power flowing through a system per
  unit mass. Chaisson's claim is that this single quantity orders every complex system on one
  absolute scale, from stars through plants and animals to societies and their machines, and that its
  rise is what "complexity" physically *is*. It is a measured physical quantity, not an index.
- **Unit**: `erg/s/g` (1 erg/s/g = 10⁻⁴ W/kg)
- **Range**: open, positive, spanning ~9 orders of magnitude. Anchors: Sun ≈ 2; plants ≈ 900; animals
  ≈ 20,000; human brain ≈ 150,000; modern society ≈ 500,000; an AI compute rack ≈ 1.2–2 × 10⁹
  (`[EXTRAP]`).
- **Normalisation rule**: Power throughput ÷ mass; store the absolute figure in erg/s/g. **Do not
  normalise** — the whole point of Φ_m is that it is comparable across nine orders of magnitude
  without normalisation. One unresolved question in the coining source: whether the denominator is
  body mass or total system mass (for a society, do you include the infrastructure?).
  `schema.py` line 1012 puts the field on `Throughput`, alongside `eroi`, where an absolute physical
  quantity belongs. Not embedded.
- **Direction**: Higher = more power per gram; in Chaisson's argument, more complex.
- **Era affinity**: any — it is the cross-era yardstick, so era-neutrality is the point.
- **Coining source**: `research/04-physical-substrate/smil-energy-materials/findings.md` lines 24, 51,
  87 and 162–168, and `.../notes/chaisson-cosmic-evolution.md` §§A–B; Chaisson, *Cosmic Evolution*
  2001; Smil, *Energy and Civilization* 2017.
- **Worked example**: None on-definition. The nearest usable reading is
  `machine:tyson-broiler-chicken-system-1935` = 0.30 → 0.72, whose unit note names the underlying
  physical fact correctly ("feed-conversion and growout-speed intensity, reflecting the 1925-to-2017
  FCR/mortality/days-to-market trajectory") but stores it as an index.
- **Known conflicting uses**: **The registry name and the schema field mean different things, and the
  corpus uses only the wrong one.** All 35 occurrences are `state_variables[]` entries in [0.30, 0.85]
  with declared range `[0,1]` — every single one a normalised intensity index. The `Throughput.
  energy_rate_density` field, which is the one typed for erg/s/g, has **zero** occurrences. So the
  corpus contains no Chaisson value at all, and the one absolute cross-era scale in the schema is
  unpopulated while a same-named relative index has been authored 35 times. The index values are
  internally rankable (`machine:rice-paddy-east-asia-class` 0.85 above
  `machine:cattle-american-great-plains-class` 0.35 is a true statement about intensity) but they
  cannot be converted to Φ_m, cannot be compared to any Chaisson anchor, and must never be read as
  the physical quantity the name promises. 19 of 35 entries also carry prose in `unit`.
- **Status**: `needs-schema-change`

### `marginal_benefit_of_complexity`

- **Definition**: Tainter's central quantity: the derivative d(output)/d(complexity) — what one more
  increment of sociopolitical complexity buys. Tainter's argument is that this follows a benefit curve
  that rises, flattens and then *turns negative*, and that collapse is the rational response to a
  sustained negative marginal return: the society is paying more for complexity than it gets back and
  simplification is the cheaper option. The sign is the entire diagnostic.
- **Unit**: `signed_score`
- **Range**: open and **sign-centred**: negative = past the peak and in Tainter's collapse regime,
  zero = the peak, positive = complexity still paying. Coining zero-crossings: Rome ≈ 340–378 CE,
  the USSR ≈ 1986.
- **Normalisation rule**: Where measurable, proxy by `d(energy_throughput_gj_per_capita) /
  d(complexity_index)`; centre on zero and do not rescale. Feeds the denominator of
  `legibility_overhead`, which carries a division-by-zero hazard exactly at the peak. No schema field.
  Not embedded.
- **Direction**: Higher = complexity still pays. **Crossing zero downward is the event**, not reaching
  a low value.
- **Era affinity**: MM Dusk in practice — the coining brief scopes it to collapse diagnosis — though
  the quantity is defined for any era.
- **Coining source**: `research/03-cyclical-dynamics/tainter-collapse/findings.md` lines 27 and 40–70;
  Tainter, *The Collapse of Complex Societies* 1988.
- **Worked example**: None on-definition. `machine:tang-grand-canal-china-605` = 0.15 in its final
  snapshot is the closest in spirit — its note is a textbook Tainter statement ("continued investment
  in the old caoyun apparatus yields little once sea/rail alternatives are proven and the 1826
  reversal cannot be repeated") — but 0.15 is a floor value on a [0,1] index, not a negative marginal
  return.
- **Known conflicting uses**: **The sign is unrepresentable, so the diagnostic cannot fire.** All 24
  occurrences across 7 cards are floats in [0.15, 0.80] with declared range `[0,1]`; not one is
  negative or zero. On this scale there is no zero-crossing, so no card in the corpus can express the
  proposition Tainter's measure exists to express, and a card that *means* "returns have gone
  negative" (Tang canal, `machine:factory-fishing-fleet-class` 0.25 as "stock density collapses",
  `machine:persian-qanat-underground-class` 0.25) can only say it in prose in the `unit` field — 14 of
  24 entries do exactly that. Reading low-but-positive values as "negative returns" is an
  interpretation the data does not carry.
- **Status**: `needs-schema-change`

### `psi`

- **Definition**: Turchin's Political Stress Indicator, the structural-demographic composite whose
  rise precedes state breakdown: `PSI = MMP × EMP × SFD`, the product of mass-mobilisation potential
  (urbanisation and the youth bulge against real wages), elite-mobilisation potential (elite numbers
  against elite positions available) and state fiscal distress (debt against trust in institutions).
  It is a product, not a sum, so it moves violently and only its *relative* level means anything.
- **Unit**: `normalized_index` (unitless product of three unitless factors)
- **Range**: open and positive; **comparative only**. Turchin's US series runs ≈ 7 (2000) to ≈ 37
  (2012) — an absolute PSI number has no interpretation outside its own polity's history.
- **Normalisation rule**: `MMP = (N_urb × N_20–29) / w_rel`; `EMP = e / ε` (elites over elite
  positions); `SFD = D × (1 − T)` (debt × distrust), capped to [0,1]. Multiply; store the raw product.
  Compare against the polity's own historical peak or a rolling 100-year median — never across
  polities. The Turchin firing threshold is `PSI > polity_peak × 0.75`; Perez's coupling uses 0.60
  (see `triple_alignment_flag`).
- **Direction**: Higher = closer to breakdown.
- **Era affinity**: any — Turchin's secular cycles run from antiquity forward; MM Dusk in the corpus's
  intended use.
- **Coining source**: `research/03-cyclical-dynamics/turchin-structural-demographic/findings.md` lines
  11–48 and 301–314; Turchin, *Secular Cycles* (with Nefedov) 2009 and *Ages of Discord* 2016.
- **Worked example**: None — the name has **zero occurrences in all 420 cards**.
- **Known conflicting uses**: None in the corpus. One structural defect: both firing rules are stated
  relative to `polity_peak`, and **the schema has no field to hold a polity's historical PSI peak** —
  no `ScalingState`, `Machine` or `MachineSnapshot` field stores it, and no research file pins a
  default. So even once PSI values are authored, neither threshold can be evaluated. That is the
  reason to treat this entry as blocked rather than merely unused.
- **Status**: `needs-schema-change`

### `triple_alignment_flag`

- **Definition**: The conjunction predicate for the corpus's sharpest crisis claim: that a
  civilizational rupture requires *three* clocks to align — Perez's techno-economic paradigm reaching
  its turning point, Turchin's political stress approaching its polity peak, and the Modernity
  Machine's own legitimation failing (fiat progress credibility collapsed, byproduct load critical,
  narrative coherence gone).
- **Unit**: `bool`
- **Range**: {false, true}
- **Normalisation rule**: As written in the coining source, `tep_phase == turning_point AND psi >
  polity_peak × 0.60`. The third leg exists only in the surrounding prose — "fiat collapse, or
  `mm_byproduct_load` critical AND `narrative_coherence` < 0.25" — and was never lifted into the
  formula. No schema field. Not embedded.
- **Direction**: True = all the named clocks are aligned; the rupture window is open.
- **Era affinity**: MM Dusk / DM Day boundary.
- **Coining source**: `research/03-cyclical-dynamics/perez-techno-economic/findings.md` lines 95–107
  and 235; Perez, *Technological Revolutions and Financial Capital* 2002, composed with Turchin (see
  `psi`). `tep_phase` is a real field (`schema.py` line 1435); `polity_peak` is not.
- **Worked example**: None — the name has **zero occurrences in all 420 cards**.
- **Known conflicting uses**: None in the corpus. Two definitional defects: (a) **the name says
  triple and the formula has two conjuncts** — either the third leg is written into the predicate or
  the flag is renamed; (b) it inherits `psi`'s missing `polity_peak` and additionally disagrees with
  Turchin's own threshold (0.60 here, 0.75 in the Turchin brief) with no reconciliation anywhere. A
  boolean whose truth conditions are ambiguous in two places should not be authored until it is
  pinned.
- **Status**: `needs-schema-change`

### `pace_layer_mismatch_stress`

- **Definition**: Brand's pace layering says a healthy civilization is a stack whose layers change at
  different speeds — nature slowest, then culture, governance, infrastructure, commerce, fashion
  fastest — and that the stack is robust *because* the fast layers innovate while the slow ones
  constrain. This flag marks the pathological case: a machine whose own rate of change significantly
  exceeds the rate proper to the pace layer it sits in, so the layer below cannot absorb it.
- **Unit**: `bool`
- **Range**: {false, true}
- **Normalisation rule**: Set true when the machine's `temporal_rate` significantly exceeds the
  expected rate for its assigned pace layer. Brand's layer timescales: Nature 1,000,000+ yr, Culture
  100–1,000 yr, Governance 25–200 yr, Infrastructure 10–100 yr, Commerce 1–10 yr, Fashion 0.1–2 yr.
  **"Significantly" is nowhere defined** — no multiple, no percentile, no test. `schema.py` line 1319,
  `Optional[bool]` on `MachineSnapshot`. Not embedded.
- **Direction**: True = the machine is outrunning its layer.
- **Era affinity**: any; the corpus concentrates it in DM and LM, where commerce-layer machines
  restructure governance-layer institutions.
- **Coining source**: `research/07-foresight-methodology/brander-deep-future/findings.md` §"Pace-Layer
  Assignment Rules" and §"Schema Patch"; Brand, *The Clock of the Long Now* 1999. A float variant was
  proposed and dropped at `phase-0-DONE-schema/outputs/notes/07-foresight-brander.md` line 88.
- **Worked example**: `machine:bell-system-att-1876` = false in its regulated-monopoly snapshots — an
  infrastructure-layer machine changing at infrastructure pace, which is what the flag is *for*;
  `machine:visa-mastercard-payment-rails` = true, a commerce-layer machine that has become
  infrastructure without slowing down.
- **Known conflicting uses**: **Undefined threshold plus a duplicated home.** (a) 1,175 snapshot-field
  occurrences split 671 true / 504 false, but with no definition of "significantly" each author drew
  the line themselves, so the field records authoring judgement, not a measured condition — cross-card
  counts of "how many machines are pace-mismatched" are not defensible. The skew is much worse in the
  64 `state_variables[]` occurrences: 32 true to 2 false at card level, i.e. authors who reached for
  the variable had already decided the answer. (b) The same fact is recorded in two places — as a
  `MachineSnapshot` field and as a `state_variables[]` entry on 43 cards — with nothing keeping them
  consistent.
- **Status**: `contested`

### `regime_fragility_counter`

- **Definition**: A cliff-edge accumulator for the MM Dusk regime: an integer that counts how many
  consecutive snapshots a machine has spent under conditions that precede a Cynefin
  complex-to-chaotic fall. The point of a counter rather than a flag is that the fall is not caused by
  any one bad reading but by persistence — the regime holds, holds, holds, and then does not.
- **Unit**: `count`
- **Range**: integer ≥ 0 (`schema.py` line 1320, `Optional[int]`, unbounded); observed 0–10.
- **Normalisation rule**: **Not specified.** The coining source names the MM-Dusk conditions
  (`fiat_progress_credibility` < 0.30, `narrative_coherence` < 0.25, `mm_byproduct_load` critical,
  `zombie_persistence_index` > 0.60) but gives neither an increment rule (does it rise by one per
  snapshot under any condition, or per condition met?), nor a reset rule, nor a threshold at which the
  fall fires. Explicitly marked "not in Wave 0 spec; proposed here" at
  `phase-0-DONE-schema/outputs/notes/07-foresight-brander.md` line 92. Not embedded.
- **Direction**: Higher = longer under cliff-edge conditions, closer to a chaotic regime shift.
- **Era affinity**: MM Dusk by construction.
- **Coining source**: `research/07-foresight-methodology/brander-deep-future/findings.md` §"Cynefin
  Regime Per WM Era" ("Cliff edge"); Snowden & Boone, "A Leader's Framework for Decision Making",
  *HBR* 2007, for the underlying regime model.
- **Worked example**: The corpus's 810 values follow a plausible accumulator shape — 116 zeros, 189
  ones, 209 twos, 152 threes, decaying to 2 tens — so authors clearly treated it as "how many
  snapshots of trouble so far".
- **Known conflicting uses**: **The distribution is consistent but the rule is not written down, so
  the values are not comparable.** 810 occurrences, all as `MachineSnapshot` fields, none as
  `state_variables[]` entries. Without an increment rule, a 3 on one card and a 3 on another may
  count different things (three snapshots under any one condition versus three conditions met in one
  snapshot); without a reset rule it is undefined whether recovery zeroes the counter; without a
  threshold nothing consumes it. Values should be read within a single card's trajectory (is it
  rising?) and not across cards.
- **Status**: `contested`
