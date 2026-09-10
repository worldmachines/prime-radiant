# State-variable data dictionary

**Owner**: WS-P5 (plan `docs/PLAN_PROVENANCE_AND_GRAPH.md` §3). **Closes**: escalation #3, "same-named
state variables carry divergent semantics AND divergent normalization ranges"
(`phase-1-TODO-cards/STATUS.md` §3.u finding 2; `docs/HANDOFF_2026-08-27.md` "Escalation status").
**Evidence**: `data/02_intermediate/state_variable_audit/` (regenerate with
`uv run python scripts/audit_state_variables.py`). **Sync**: `tests/test_data_dictionary.py` fails if
the entry set here and `CANONICAL_STATE_VARIABLE_NAMES` in `src/prime_radiant/schema.py` drift apart.

This document is normative for *meaning*. The schema is normative for *names*. Where the two
disagree with the corpus, the entry says which usage dominates and which is proposed as canonical; it
never edits a card. Card values are quoted as evidence, not corrected.

## 0. Facts that frame every entry

1. **The registry has 56 names, not 51.** `CANONICAL_STATE_VARIABLE_NAMES` (`schema.py` ~line 643)
   contains 7 MM-core + 7 DM-core + 6 LM-core + 4 firing-predicate + 32 "other" names = **56**. The
   "51-name" label in `schema.py`'s validator message, `schema_v0.1.md` §10 and the authoring guide
   §B.8 is stale (it predates the oq-6-2 / oq-6-11 / oq-6-14 patches that added five names). This
   dictionary has 56 entries and the sync test counts them from the source.
2. **Where a name can occur.** A registry name is not only a `state_variables[]` entry. The audit
   scans five homes and the dictionary covers all of them:
   `state_variables[]` on the card (3,793 entries) and on each `phase_snapshots[]` item (5,444);
   same-named **Machine fields** (`regime`, `machine_lifespan`, `gravitational_weight`, the §3.11
   Latour/DeLanda/Stiegler indices, `local_time_rate`, the eight Sassen Place fields);
   same-named **MachineSnapshot fields** (`regime`, `class_agency_delta`,
   `pace_layer_mismatch_stress`, `regime_fragility_counter`); **`scaling_state`** (`eci`,
   `product_diversity`, `density_frontier`); and `energy_rate_density` on a Throughput. Corpus
   total at 420 cards: 17,509 occurrences, 9,237 of them `state_variables[]` entries. No card uses a
   name outside the registry and no card relies on the atlas alias map (zero rewrites).
3. **The alias rewrite is silent.** `StateVariable._alias_and_validate_name` (`schema.py` ~line 920)
   maps 14 atlas shorthands (`cadastral`, `legibility`, `fiat_cred`, `byproduct`, `narrative`,
   `pluralism`, `fragmentation`, `plasticity`, `zombie`, `heretic`, `capture_resistance`,
   `argument_of_progress`, `ontological_doubt`, `complexity`) onto registry names before validation
   and does not record that it did so. Today nothing exercises it; if a future card does, the audit's
   `raw_name` column is the only place the original spelling survives.
4. **How values reach `state_emb`** (`src/prime_radiant/embeddings/state.py`, spec
   `docs/CARD_TO_KG.md` §7). Only the 23 names in `CANONICAL_23` (MM 7 + DM 7 + LM 6 +
   `opp_strength`, `gravitational_weight`, `delanda_territorialization`) are embedded. Each value is
   min-max normalised with the entry's **own** `normalization_range`; when the range is absent the
   fallback is `[0, 1]` and the result is **clamped**. Consequence, measured by the audit: every
   count-scale value with no declared range is stored as exactly 1.0 —
   `push_fragmentation_count` 85 entries / 45 cards, `excess_complexity_index` 77 / 49,
   `pluralism_index` (bits) 54 / 29 — so along those three axes roughly half the corpus is
   indistinguishable at the top of the scale. Non-numeric values (strings, dicts) are masked out
   (`mask = 0`). No card value violates its own declared range.
5. **`unit` is being used as a note field.** 1,346 entries declare a `unit`; 546 of those are prose
   sentences (over 40 characters or with sentence punctuation), e.g. `unit: "normalized index --
   DELIBERATELY LOW, the sharpest single-number inversion against both SB5 siblings' ..."`. Session
   3.v authors did this systematically. The short-unit vocabulary actually in use is small:
   `fraction` (≈700), `bits` (131), `years` (53), `count` and count-variants (≈20),
   `normalized index` (≈10). The proposed schema follow-up (§8) turns that vocabulary into an enum and
   moves the prose to a `note` field.
6. **The coining briefs never fixed normalisation.** Every `log normalize` / `Shannon entropy` /
   `ordinal` in `schema_v0.1.md` §10 was added at schema synthesis; Wave 0 says outright that its
   ranges "are expected trajectories, not hard constraints" (`research/00-world-machines-eras/findings.md`
   line 51). The per-entry "Normalisation rule" below is therefore the first place the rule is written
   down as a rule.

## 1. Entry template and status legend

Every entry has exactly these ten fields, in this order (the sync test checks the labels):

- **Definition** — one paragraph, in the coining source's own terms.
- **Unit** — from the closed vocabulary in §8 (`fraction`, `bits`, `count`, `years`, `erg/s/g`,
  `multiplier`, `signed_score`, `simplex`, `sigma`, `bool`, `enum`, `normalized_index`).
- **Range** — the stored value's range.
- **Normalisation rule** — how a raw observation becomes the stored value, and what `state_emb` does
  with it.
- **Direction** — what "higher" means.
- **Era affinity** — MM / DM / LM / any, per the coining source.
- **Coining source** — research file path(s) with line or section, and the author the source credits.
- **Worked example** — a real card, its value, and why that value.
- **Known conflicting uses** — card ids, values, and what they seem to mean instead.
- **Status** — `stable` (corpus usage matches the definition; comparisons are defensible),
  `contested` (the corpus carries at least two incompatible readings or scales; do not compare across
  them until the card-side repair lands), or `needs-schema-change` (the definition itself must move —
  a type, range or level change in `schema.py` — before the corpus can be made consistent).

Card ids are written as they appear in `id:`; the file is `data/01_raw/cards/<id-without-prefix>.yaml`.
Line numbers into `research/` are `cat -n` numbering at commit `8bab02c`.

## 2. MM core (Wave 0)

### `legibility_coverage`

- **Definition**: The fraction of the machine's domain — for a polity, its population and territory —
  that is under standardized administrative measurement: "to control space, time, people, resources,
  goods and money, they had to be made readable". This is Scott's state legibility rendered as the
  MM Day monotone: a machine with high `legibility_coverage` can be enumerated, taxed, conscripted and
  planned against; one with low coverage is opaque to its own administrative apparatus. For a
  non-state machine (a firm, a crop system, a church) the dominant corpus reading generalises the
  referent to *the fraction of the machine's own operations that are recorded in a form an external
  assessor can audit* — which is the same Scott mechanism with the state replaced by the machine's
  own record-keeper.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Fraction of the reference population/territory/operations; store directly.
  `state_emb` slot 1; declared range `[0,1]` on 460 of 811 entries, identical to the fallback, so the
  embedding is faithful either way. One string value (`MEDIUM` on `machine:spanish-empire-1492`) is
  masked out.
- **Direction**: Higher = more legible to the administering apparatus. Monotone rise through MM Day
  (~0.05 at 1200 to ~0.95 by 1900); does not fall in Dusk — its *cost* does (see
  `legibility_overhead`).
- **Era affinity**: MM (coined as the MM Day core variable); authored on all eras in practice.
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 57–60 (Velitchkov, "Three
  Engineers of Modernity"; Scott, *Seeing Like a State* 1998, via matiswiki `legibility-as-machine-core`).
  Copied verbatim in `research/02-causal-substrate/pearl-causal-dag/notes/wave0-state-vars.md` line 17.
  Alias `legibility`.
- **Worked example**: `machine:us-postal-service-1775` = 0.99 (`fraction of US addresses in USO
  delivery network`) — the universal-service obligation makes essentially every address enumerable;
  `machine:info-substrate-scribal-pre-1450` = 0.02 — almost nothing is written down by anyone.
- **Known conflicting uses**: (a) *Referent drift to internal accounting*: `machine:japanese-zaibatsu-1880`,
  `machine:dupont-chemicals-corporation-1802`, `machine:ig-farben-chemical-cartel-1925`,
  `machine:krupp-armaments-1811` score the **firm's internal ledgers** ("HIGH — internal production
  ledgers; state-contract audit trail") while noting "external opacity HIGH" — legibility *to whom* is
  inverted relative to Scott (the state cannot see the cartel; the cartel sees itself). (b) *Population
  reach used as legibility*: the Methodist/Quaker/Lutheran/Calvinist cards use it as "fraction of
  population with doctrinal access", which is a diffusion measure. (c) One non-numeric value,
  `machine:spanish-empire-1492` = `MEDIUM`. None of these break scale; they change the referent.
  Dominant usage (≈95% of entries) is the population/territory/operations fraction.
- **Status**: `stable`

### `cadastral_coverage`

- **Definition**: The fraction of land area under an administrative land registry. The cadastre
  "replaced complex ownership systems that had naturally evolved to deal with uncertainty with a
  simple one that made land ownership legible to the new bureaucracy" — the land-specific instance
  of legibility, and the one whose *contestation* (rather than its coverage) marks DM. The
  denominator is land area, not population.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0] (added by `wave0-state-vars.md` and `schema_v0.1.md`; Wave 0 gives only the
  trajectory)
- **Normalisation rule**: Registered area / total area of the machine's territory; store directly.
  `state_emb` slot 2.
- **Direction**: Higher = more land registered. ~0.05 (1200) → ~0.95 (1900); DM ≥ 0.90 "but
  increasingly contested"; LM projected < 0.70 by 2200 as a control mechanism loses relevance.
- **Era affinity**: MM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 62–64 (Scott 1998;
  matiswiki `legibility-as-machine-core`). Alias `cadastral`.
- **Worked example**: `machine:westphalian-nation-state-1648` = 0.95 — the sovereign territorial
  state is the cadastre's owner; `machine:mesopotamian-canal-irrigation-class` = 0.02 — plot-level
  survey of irrigated land is nearly absent at the class level.
- **Known conflicting uses**: Session 3.v cards re-scope the denominator without changing the scale:
  `machine:witwatersrand-gold-mining-1886` measures the *mineral-rights* cadastre,
  `machine:california-water-project-1960` the *water-entitlement* documentation ("Table A"),
  `machine:persian-qanat-underground-class` *water-share* registration. These are cadastres of a
  non-land right; the values (0.6–0.9) are comparable in kind but not in referent with land-registry
  values. Record only; no scale conflict.
- **Status**: `stable`

### `print_titles_per_capita`

- **Definition**: The annual print output of the polity per head of population — Wave 0's proxy for
  the press as MM coordination infrastructure ("one of the earliest uses of the press was mass
  production of standardized fill-in-the-blank indulgences"). Coined as an open-scale rate in titles
  per 1,000 people per year with a log normalisation, it is used in the corpus **exclusively** as a
  [0,1] penetration index ("0 = zero; 1 = saturation"). This entry pins the corpus usage as canonical
  and records the coining scale as the raw observation behind it.
- **Unit**: `normalized_index` (raw observation: titles per 1,000 people per year)
- **Range**: [0.0, 1.0]
- **Normalisation rule**: `value = clamp(log10(raw + 1) / log10(51), 0, 1)` where raw is
  titles/1,000/yr and 50 titles/1,000/yr (Wave 0's 1900 anchor) is saturation; equivalently the
  Wave 0 trajectory 0.0001 → 0.01 → 0.2 → 5 → 50 maps to ≈0.00 → 0.00 → 0.05 → 0.46 → 1.00.
  `state_emb` slot 3.
- **Direction**: Higher = more print output per head. Exponential rise through MM; the Pearl brief's
  MM turn-on threshold of ~0.1 titles/1,000/yr maps to ≈0.02 on the index.
- **Era affinity**: MM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 66–68 (Rao, "The Modernity
  Machine I", §"Moving Parts Turned On"); `phase-0-DONE-schema/outputs/schema_v0.1.md` §10 pins
  `open | log normalize`; the ~0.1 turn-on threshold is `research/02-causal-substrate/pearl-causal-dag/findings.md`
  line 160.
- **Worked example**: `machine:info-substrate-scribal-pre-1450` = 0.0 (`normalized index (0=zero;
  1=saturation)`) → `machine:info-substrate-print-gutenberg-1450` = 0.12 → `machine:post-humboldtian-research-university-1810`
  = 0.92: the index climbs the Wave 0 curve.
- **Known conflicting uses**: (a) `machine:venice-1500-maritime-trade` declares
  `normalization_range: [0, 10]` around a value of 0.85 — the only entry that treats the value as a
  raw rate (0.85 titles/1,000/yr, plausible for 1500 Venice) rather than an index; `state_emb` stores
  it as 0.085 while every sibling stores ≈0.85, so Venice is embedded as an order of magnitude *less*
  print-saturated than it is. (b) Eight entries carry no range and no unit; they sit in [0, 0.85] and
  are read as indices. Dominant usage 41/42 = index.
- **Status**: `needs-schema-change` — `schema_v0.1.md` §10 must be re-pinned from
  `open | log normalize` to `[0,1] | normalized_index` (this entry's rule) so the coining table stops
  contradicting every card.

### `fiat_progress_credibility`

- **Definition**: The fraction of elite discourse that operates inside a shared teleological narrative
  of progress backed by state or religious authority — Rao's *Fiat Progress*. Its observable tell is
  gameability: discourse that can be run as an optimism-versus-pessimism debate is Fiat Progress
  discourse. It is the MM variable whose collapse is the MM → DM signal ("it is no longer possible to
  operate by a Fiat Progress narrative with a straight face").
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Share of elite discourse (proxy: ratio of optimism/pessimism framings to
  non-binary progress framings in elite publications); store directly. `state_emb` slot 4.
- **Direction**: Higher = stronger Fiat Progress telos. ~0.10 (1200) → peak ~0.85 (1800–1950) →
  ~0.20 (2000) → ~0.05 (2025). Mechanism-specific thresholds: MM→DM M4 fires below 0.30; heretic
  shelter below 0.60; Geels transformation band 0.40–0.60; Gramsci Gap composite below 0.15.
- **Era affinity**: MM (declines through Dusk; author per-snapshot, per authoring guide "Common MM
  pitfalls")
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 70–72 (Rao, "The Divergence
  Machine II", §"Fiat Progress vs. Argument of Progress"; matiswiki `fiat-progress`). Alias `fiat_cred`.
- **Worked example**: `machine:periodic-table-mendeleev-1869` = 0.92 — the periodic table is the
  paradigm case of a progress narrative that still holds with a straight face;
  `machine:argument-of-progress-public-class` = 0.05 — a DM machine defined by having abandoned it.
- **Known conflicting uses**: 43 entries use `unit` as a trajectory note ("2026 value; trajectory
  HIGH(1802–1939) → MIXED(1960s) → LOW-ZOMBIE(2017)") — the value is the 2026 endpoint while the
  snapshots carry the earlier points; that is correct per-snapshot authoring, not a conflict. Two
  entries redefine the referent as *doctrine credibility within a movement* ("Owenite doctrine
  credibility among working-class reformers", "guild monopoly legitimacy") — a legitimacy measure,
  not a progress-telos measure, though on the same scale. Dominant usage matches the definition.
- **Status**: `stable`

### `mm_byproduct_load`

- **Definition**: The severity of the Modernity Machine's unavoidable byproducts — a composite of
  *excess agency* (more actors than it can integrate), *excess information* (more than it can
  interpret) and *excess scale* (more than it can narrate). At `critical` "internal repair is
  structurally impossible: more law → rigidity without legitimacy; more reason → disciplinary
  fragmentation; more planning → amplified unintended consequences." Coined as an ordinal enum
  `{low, moderate, high, critical}`; used in the corpus as a float in [0,1] on **all 350 entries**
  (none carries the enum). This entry pins the float as canonical with the enum as its four bands.
- **Unit**: `fraction` (ordinal bands: `low` [0, 0.25), `moderate` [0.25, 0.5), `high` [0.5, 0.75),
  `critical` [0.75, 1.0])
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Author's composite judgement of the three excesses on [0,1]; the Wave 0
  enum is recovered by the bands above (so every mechanism written against `= critical` reads
  `≥ 0.75`). `state_emb` slot 5.
- **Direction**: Higher = heavier byproduct load. Wave 0 trajectory low (1200–1400) → moderate
  (1400–1600) → high (1600–1850) → critical (1850–2025). MM→DM M1 fires at `critical` AND
  `narrative_coherence < 0.35`; the Perez/TEP boost and the inverter guard both key on `critical`.
- **Era affinity**: MM (the `mm_` prefix is a registry string, not an era gate — LM cards use it for
  bycatch and ecological load, per `machine:factory-fishing-fleet-class`'s own note)
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 78–80 (Rao, "The Modernity
  Machine III", §"The Hidden Outputs"). Rate law `d(mm_byproduct_load)/dt ∝ purification_index ×
  legibility_coverage` from `research/01-ontology/latour-actor-network/findings.md` line 132. Alias
  `byproduct`.
- **Worked example**: `machine:ig-farben-chemical-cartel-1925` = 0.99 ("paradigm case: 25,000–35,000
  deaths at Monowitz; Zyklon B") — the civilizational nadir, `critical` band;
  `machine:persian-qanat-underground-class` pre-mechanisation snapshot = 0.05 — the gravity-fed
  limiter makes over-extraction physically impossible, `low` band.
- **Known conflicting uses**: Scale is uniform (float [0,1], 350/350). The conflict is with the
  coining type: `schema_v0.1.md` §10 says `enum | low/moderate/high/critical | ordinal`, and
  `framework-native-generators/findings.md` line 32 spells the enum `{low, medium, high, critical}`
  (`medium` is a slip). Referent varies by machine (bodies at the point of extraction for
  Witwatersrand 0.90; heritage destruction and embodied carbon for Pilbara 0.55, "DELIBERATELY LOWER
  … different, non-bodily harm register") — authors are already reasoning about commensurability in
  the `unit` field. Sixty entries carry prose in `unit`.
- **Status**: `needs-schema-change` — pin `float [0,1]` with the four bands in `schema_v0.1.md` §10
  and in the proposed `STATE_VARIABLE_SPECS`; the enum spelling must otherwise be rejected by the
  validator, which today would break 350 entries.

### `narrative_coherence`

- **Definition**: The degree to which a shared story coordinates cross-class action *without
  requiring genuine value consensus* — the MM's semiotic glue. Don Quixote (1605) is the
  narrative-exhaustion leading indicator; terminal decline begins ~1850 with the proliferation of
  competing national literatures. It is the variable that decides whether `mm_byproduct_load` at
  `critical` is survivable (M1 fires only when both hold).
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Degree on [0,1]; store directly. `state_emb` slot 6.
- **Direction**: Higher = the shared story still coordinates. Peak ~0.75 (1700–1850) → ~0.15 (2025).
  Thresholds: M1 `< 0.35`; M3 `< 0.25` sustained 50 years; Gramsci Gap `< 0.15`; generator "excess
  information" cutoff `< 0.40`; Geels transformation pathway `> 0.35`.
- **Era affinity**: MM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 82–84 (matiswiki
  `legibility-vs-divergence` synthesis; Rao, MM I). Alias `narrative`.
- **Worked example**: `machine:ig-farben-chemical-cartel-1925` 2026 value = 0.01 — "no coherent
  Progress narrative survives Auschwitz + Nuremberg"; `machine:newtonian-mechanics-1687` = 0.92.
- **Known conflicting uses**: Twenty-five entries put a trajectory in `unit`. Two re-scope the story
  to a movement's *internal* doctrine ("guild solidarity narrative coherence", "coherence of
  internationalist solidarity narrative across affiliates") — internal cohesion rather than
  cross-class coordination; same scale, narrower referent. Dominant usage matches.
- **Status**: `stable`

### `excess_complexity_index`

- **Definition**: The count of distinct social actor types that cannot be narrated within a single
  coordinating framework — Rao's *excess agency* made countable (Canterbury Tales and the Decameron
  as "early catalogs of proliferating voices"; ~4 at 1200 — monarch/oligarch/technocrat/worker —
  ~50 at 1900, thousands by 2000). Saturation precedes the MM→DM transition. The corpus splits
  80/20 between a [0,1] "normalized index of coordination overhead" reading and the coined raw count.
- **Unit**: `normalized_index` (raw observation: `count` of actor types)
- **Range**: [0.0, 1.0] stored; raw counts must declare `normalization_range`
- **Normalisation rule**: Proposed canonical: `value = clamp(log10(count) / 3, 0, 1)` so 1 → 0.0,
  10 → 0.33, 100 → 0.67, 1000 → 1.0 (Wave 0's "thousands at 2000" saturates; FNG's `> 100` excess
  threshold is 0.67; POM's `> 500` is 0.90). Raw counts are admissible only with `unit: count` and a
  declared `normalization_range` so `state_emb` slot 7 min-max normalises them instead of clamping.
- **Direction**: Higher = more un-narratable actor types; rising toward MM→DM.
- **Era affinity**: MM
- **Coining source**: `research/00-world-machines-eras/findings.md` lines 86–88 (Rao, "The Modernity
  Machine III", §"Excess Agency"); `schema_v0.1.md` §10 pins `int | open | log normalize`. Alias
  `complexity`. PD maps Turchin elite overproduction and Mesa maps `gini_coefficient` onto it as
  proxies (`pearl-causal-dag/findings.md` line 57; `mesa-abm/findings.md` line 62).
- **Worked example**: `machine:ussr-military-industrial-complex-1930` = 0.88 ("nine parallel defense
  ministries; VPK coordination overhead; duplicate design bureau system") as a normalized index;
  `place:johannesburg-1886-2025` = 45 ("raw count, no range: Rand finance-house cross-shareholding
  structure; below NYC (65)/Shanghai (50)") as a count.
- **Known conflicting uses**: **Two scales coexist.** 301 entries are floats in [0.15, 0.95] (153
  with `[0,1]` declared, 116 with none); 77 entries are integers in [25, 92] with **no**
  `normalization_range` on 76 of them — `machine:federal-reserve-qe-2008` = 92,
  `machine:central-bank-fiat-post-nixon-1971` = 88, `place:amsterdam-1650` = 30/50,
  `machine:bank-of-amsterdam-1609` = 55, `machine:wheat-mediterranean-class` = 30 ("[EXTRAP]
  qualitative index"). Every one of those 77 is embedded as 1.0 by the `[0,1]` fallback, so the Fed
  at 92 and Antwerp at 25 are identical in `state_emb`; within the float population the same card
  family (Aksum 0.48/0.72/0.68 vs the Fed's counts) is not comparable at all. Under the proposed rule
  the Fed's 92 → 0.65, which is *below* Bollywood's authored 0.72 — authors of the two populations
  clearly did not share a scale. 33 entries carry prose in `unit`.
- **Status**: `contested`
