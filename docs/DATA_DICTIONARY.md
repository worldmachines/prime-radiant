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

1. **The registry has 57 names, not 51.** `CANONICAL_STATE_VARIABLE_NAMES` (`schema.py` ~line 643)
   contains 7 MM-core + 7 DM-core + 6 LM-core + 4 firing-predicate + 33 "other" names = **57**. The
   "51-name" label in `schema.py`'s validator message, `schema_v0.1.md` §10 and the authoring guide
   §B.8 is stale (it predates the oq-6-2 / oq-6-11 / oq-6-14 patches that added five names, and the
   2026-09-10 §9.4 split that added `throughput_intensity_index`). This dictionary has 57 entries and
   the sync test counts them from the source.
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
   `normalized index` (≈10). The proposed schema follow-up (§9) turns that vocabulary into an enum and
   moves the prose to a `note` field.
6. **The coining briefs never fixed normalisation.** Every `log normalize` / `Shannon entropy` /
   `ordinal` in `schema_v0.1.md` §10 was added at schema synthesis; Wave 0 says outright that its
   ranges "are expected trajectories, not hard constraints" (`research/00-world-machines-eras/findings.md`
   line 51). The per-entry "Normalisation rule" below is therefore the first place the rule is written
   down as a rule.

## 1. Entry template and status legend

Every entry has exactly these ten fields, in this order (the sync test checks the labels):

- **Definition** — one paragraph, in the coining source's own terms.
- **Unit** — from the closed vocabulary in §9.2 (`fraction`, `bits`, `count`, `years`, `erg/s/g`,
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

### Status roll-up (56 entries)

| Status | n | Names |
|---|---:|---|
| `stable` | 34 | `aps_export_orientation` `argument_of_progress_adoption` `black_box_depth` `business_services_share` `cadastral_coverage` `capture_resistance_index` `command_function_density` `coordination_yield_index` `delanda_coding` `delanda_territorialization` `density_frontier` `divergence_index` `double_click_error` `expulsion_index_city` `fiat_progress_credibility` `financial_services_share` `generative_ai_soc_proximity` `gravitational_weight` `heretic_density` `legibility_coverage` `legibility_overhead` `liveness_temporal_coupling` `local_time_rate` `mutual_intelligibility` `narrative_coherence` `network_centrality` `new_nature_density` `ontological_doubt_prevalence` `opp_strength` `proletarianization_risk` `purification_index` `regime` `self_organized_criticality_proximity` `zombie_persistence_index` |
| `contested` | 12 | `eci` `excess_complexity_index` `expulsion_index` `headquarters_count` `labour_polarization_index` `pace_layer_mismatch_stress` `pluralism_index` `product_diversity` `push_fragmentation_count` `real_virtuality_saturation` `regime_fragility_counter` `rewilding_fraction` |
| `needs-schema-change` | 10 | `class_agency_delta` `energy_rate_density` `identity_composition` `machine_lifespan` `marginal_benefit_of_complexity` `mm_byproduct_load` `plasticity_demand` `print_titles_per_capita` `psi` `triple_alignment_flag` |

Twenty-two of 56 names are not safe for naive cross-card numeric comparison today. The three sharpest
are `headquarters_count` (two definitions ~100x apart, §7), `energy_rate_density` (an absolute
physical scale and a [0,1] index sharing one name, §8) and `marginal_benefit_of_complexity` (a
sign-centred derivative stored on a positive-only index, so the collapse diagnostic cannot fire, §8).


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
- **Range**: `schema.py` enforces [1, 100,000] on the Machine field (v0.1's [100, 100,000] floor was
  relaxed to 25 for DM platforms, and to 1 on 2026-09-10 — the 25 was floor-fitting short-lived
  machines: SMOKE-REPORT-3w §A2, Medellin 1976–1993 = 17); the 53 `state_variables[]` entries hold
  [90, 400]
- **Normalisation rule**: Raw years. **Declare `normalization_range: [1, 100000]`** if authored as an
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

## 7. Polity- and city-level indices (Castells, Sassen, Massey)

Twelve names coined in the Wave 2/3 world-systems and network-society briefs. Ten of them are
**Place-extra fields** on `Machine` (`schema.py` lines 1503–1519, gated on `is_place=true`); the
`Place` sub-corpus is exactly 30 cards, so a card_field count of 30 below means "every Place card
sets it" and anything less means the field is optional and skipped. Two (`real_virtuality_saturation`,
`identity_composition`, plus polity-level `expulsion_index`) have **no schema field at all** and live
only as `state_variables[]` entries. None of the twelve is in `CANONICAL_23`; none reaches `state_emb`.

### `real_virtuality_saturation`

- **Definition**: The degree to which a population's — or, in dominant corpus usage, a machine's —
  symbolic environment has been absorbed into Castells's *culture of real virtuality*: a condition in
  which "reality itself is entirely captured, fully immersed in a virtual image setting", so that
  mediated representation is not a depiction of experience but the material in which experience is
  had. Castells's composite (RVSI) reads it off communications infrastructure and media consumption;
  the corpus reads it off how much of a given machine's operation is transacted inside such a
  setting.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Coining formula `RVSI = 0.5·internet_penetration + 0.3·digital_media_share
  + 0.2·social_media_penetration`, each component a population fraction; store the weighted sum.
  Calibration anchors: 2000 = 0.045, 2010 = 0.23, 2020 = 0.47, 2025 = 0.51 (global). Declared range
  `[0,1]` on 122 of 131 entries. Not embedded.
- **Direction**: Higher = more of lived experience mediated through the virtual setting. The DM
  "turn-on" predicate fires above 0.40 (globally ~2015–18, US ~2013–14).
- **Era affinity**: DM (Castells's network society is the DM Day substrate); LM inherits it.
- **Coining source**: `research/06-network-information/castells-network-society/findings.md` line 35
  (schema-field row) and lines 99–125 (RVSI composition); Castells, *The Rise of the Network Society*
  1996, "The Culture of Real Virtuality". Level ambiguity flagged at the brief's own line 122 and in
  `phase-0-DONE-schema/outputs/notes/` P0-C.
- **Worked example**: `machine:meta-social-media-platform-2004` = 0.92 — for its users the platform
  *is* the symbolic environment; `machine:mercado-libre-latin-america-1999` = 0.12 at founding, when
  the machine is a catalogue bolted onto physical commerce.
- **Known conflicting uses**: **Level drift, corpus-wide.** All 131 entries are machine-scoped, none
  polity-scoped, and the values are incompatible with the calibration anchors: 58 cards score
  themselves 0.12–0.92 with a median of 0.72, while the *global* RVSI in the same years is 0.23–0.51.
  `machine:linux-open-source-ecosystem-1991` = 0.92 and `machine:meta-social-media-platform-2004` =
  0.92 are not claims about internet penetration; they are claims that the machine's own coordination
  happens entirely in mediated form. That is a coherent and arguably more useful measure — but it is a
  *different* measure, and the 0.40 DM turn-on threshold was calibrated on the population one, so the
  threshold cannot be evaluated against these values. No scale conflict; a level conflict on every
  card.
- **Status**: `contested`

### `identity_composition`

- **Definition**: The mix of Castells's three forms of identity-building present in a population:
  *legitimizing* identity (introduced by the dominant institutions to extend their rationale),
  *resistance* identity (generated by devalued actors building trenches of survival against the logic
  of domination), and *project* identity (actors building a new identity that redefines their
  position and seeks to transform the whole social structure). The three shares partition the
  population, so the value is a point on the 2-simplex, not a scalar.
- **Unit**: `simplex`
- **Range**: three components each in [0.0, 1.0], summing to 1.0
- **Normalisation rule**: Classify identity-formation activity into the three Castells types and store
  the shares as a dict `{legitimating, resistance, project}` normalised to sum 1. Coining calibration:
  US 2026 ≈ (0.18, 0.55, 0.27); China ≈ (0.78, 0.12, 0.10). Not embedded. There is **no schema field**
  and no validator, so nothing enforces the sum-to-one constraint.
- **Direction**: Not a magnitude — direction is per component. Rising `resistance` marks the DM Day
  fracture; rising `project` marks a reorganisation attempt; high `legitimating` marks MM-style
  institutional monopoly on identity.
- **Era affinity**: DM (Castells writes the three types against the network society); applies to any
  era with a legible identity politics.
- **Coining source**: `research/06-network-information/castells-network-society/findings.md` line 36
  and lines 69–95; Castells, *The Power of Identity* 1997, p. 8.
- **Worked example**: There is no on-definition example in the corpus. The nearest is
  `machine:bantu-iron-age-expansion-1000bce`, and it is off-definition (below).
- **Known conflicting uses**: **The only card that uses the name means something else entirely.**
  `machine:bantu-iron-age-expansion-1000bce` carries all three occurrences (card 0.30; snapshots 0.35,
  0.40) as *scalars* denoting "estimated non-Bantu-speaking (forager/Khoisan pastoralist) ancestry
  component in descendant populations; encodes admixture rather than replacement" — genetic admixture,
  not Castells's identity typology. The value passes validation only because `StateVariable.value` is
  `Any`. Either the card's variable should be renamed (it is a population-genetics quantity with no
  registry home) or the registry name should be typed as a simplex so this use fails loudly.
- **Status**: `needs-schema-change`

### `expulsion_index`

- **Definition**: Sassen's *Expulsions*: the share of a polity's population and territory being moved
  out of the system's core rather than exploited inside it — "a savage sorting of winners and losers"
  in which people, enterprises and land are expelled from the economy, from the biosphere's
  liveable range, and from the political order. It is a composite of four structural expulsion
  channels, deliberately not a poverty measure: the expelled are not poorly served, they are no
  longer counted.
- **Unit**: `normalized_index`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: `0.30·structural_unemployment + 0.25·displacement + 0.25·
  extraction_to_investment + 0.20·ecological_loss`, each component normalised **within-year across
  polities** to [0,1] before weighting — so the index is a rank-like within-cohort score and is not
  comparable across years without re-normalising the whole cohort. The composition logic is `[CANON]`
  Sassen; the four weights are `[EXTRAP]` (the brief's own flag). Declared range `[0,1]` on 19 of 23
  entries. Not embedded.
- **Direction**: Higher = more of the population/territory expelled from the system rather than
  incorporated into it.
- **Era affinity**: MM Dusk in the brief's framing (expulsion is what the exhausted MM does instead of
  incorporating); DM Dusk in the schema-fields section. The corpus uses it on both.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` lines 37–70,
  composition at lines 41–47; Sassen, *Expulsions: Brutality and Complexity in the Global Economy*
  2014. Ten-polity calibration table in the same section (US 0.43, Nigeria 0.66 for 2026).
- **Worked example**: `place:amsterdam-1650` = 0.12 — the Dutch golden-age city incorporates its
  migrants into the guild-and-bourse economy rather than expelling them;
  `machine:cattle-american-great-plains-class` = 0.75–0.80 across the 1886–90 dissolution phase —
  bison destruction and Plains-nations dispossession as the precondition, then undercapitalised
  ranchers bankrupted by the winter collapse.
- **Known conflicting uses**: **Level drift from polity to machine.** The coining source scopes the
  index to a polity and normalises within a cross-national cohort; 14 of 23 entries are on `machine:`
  cards and score *the expulsions caused by one machine* with no cohort at all
  (`machine:cattle-american-great-plains-class` 0.80, `machine:venice-1500-maritime-trade` 0.22). A
  machine-caused-expulsion reading and a polity-cohort reading cannot be ranked against each other:
  the first is absolute, the second is relative to whoever else was normalised that year. Also note the
  overlap with `expulsion_index_city`, whose components are different (below) — a Place card can
  legitimately carry both with different values and that is not an error.
- **Status**: `contested`

### `command_function_density`

- **Definition**: The concentration in a city of the *command functions* of the world economy — the
  headquarters, advanced-producer-service (APS) firms and specialised inputs through which dispersed
  production is centrally managed. Sassen's primary global-city discriminant, and by construction the
  thing that must **not** be a population measure: the global city is defined by what is decided
  there, not by how many people live there.
- **Unit**: `normalized_index`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Normalised GaWC service-value score (Loughborough biennial survey, 175 APS
  firms). Band calibration: Alpha++ 0.90–1.0, Alpha+ 0.70–0.89, Alpha 0.50–0.69. Pre-GaWC eras are
  `[EXTRAP]` by analogy to the same bands. `schema.py` line 1512 types it as bare `Optional[float]`
  with **no `Float01` bound**, unlike its five Place-extra siblings — an inconsistency, though no card
  exceeds [0,1]. Not embedded.
- **Direction**: Higher = more of the world economy commanded from here.
- **Era affinity**: DM in the strict Sassen sense (the global city is a post-1970s formation); the
  corpus back-projects it to any era with a merchant-capital command centre.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 19 (GlobalCity
  field table); Sassen, *The Global City: New York, London, Tokyo* 1991/2001; GaWC.
- **Worked example**: `place:new-york-city-2000` = 0.93 — Alpha++ band, the reference case of the
  coining book; `place:dhaka-1971-2025` = 0.14 — a very large city that commands almost nothing,
  which is precisely the discrimination the index exists to make.
- **Known conflicting uses**: None on scale, and the corpus honours the anti-correlation-with-
  population rule (Dhaka 0.14 at ~23M against Amsterdam-1650 0.85 at ~200k). One back-projection
  worth recording: `place:istanbul-constantinople-330-1453` = 0.90 puts a pre-modern imperial capital
  in the Alpha++ band, which reads the index as "share of the *known* world commanded" — a
  within-era-relative reading rather than the absolute GaWC one. Consistent across the pre-modern
  Place cards (Bruges 0.75, Florence 0.75, Amsterdam 0.85), so pre-1900 and post-1900 values are best
  compared within their own cohort.
- **Status**: `stable`

### `headquarters_count`

- **Definition**: The number of Fortune Global 500 and Forbes Global 2000 corporate headquarters
  located in the metro area. A raw count, deliberately not normalised, so that the West scaling check
  can be run on it: HQ count is expected to scale super-linearly with population (β ≈ 1.17), and
  residuals above that line are Wallerstein core-monopoly premium.
- **Unit**: `count`
- **Range**: integer ≥ 0; bounded in practice by the size of the source lists (the Forbes Global 2000
  is 2,000 firms worldwide, so no single metro can exceed a few hundred)
- **Normalisation rule**: Count HQs in the metro from the two annual lists for the card's reference
  year; store the integer. Pre-1962 is `[EXTRAP]` (count the era's equivalent chartered
  companies/houses). Not embedded; no `Float01`; `schema.py` line 1513 `Optional[int]` with no bound.
- **Direction**: Higher = more corporate command physically seated here.
- **Era affinity**: DM (the Fortune/Forbes lists are a post-1955 instrument); `[EXTRAP]` earlier.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 20; Fortune
  Global 500, Forbes Global 2000; West, *Scale* 2017 for the β ≈ 1.17 expectation.
- **Worked example**: `place:new-york-city-2000` = 47 — on-definition and roughly right for the
  Fortune-plus-Forbes count in the NY metro.
- **Known conflicting uses**: **The sharpest scale conflict in the corpus — two definitions ~100×
  apart.** Sixteen of 30 Place cards set the field. Nine are on-definition-plausible (New York 47,
  São Paulo 16, Mumbai 15, Mexico City 14, Lagos 14, Shanghai 12, Johannesburg 10, Shenzhen 8, Cairo
  6, Dhaka 6, Jakarta 20). Five are not: `place:singapore-1965-2020` = **4200**,
  `place:dubai-2000-2020` = **1500**, `place:hong-kong-1980-2020` = **1400**,
  `place:bangalore-bengaluru-1990-2025` = **400**, `place:nairobi-2000-2025` = **200**. All five
  exceed, or approach, the total size of the Forbes Global 2000 list; they are counting *regional
  headquarters and branch offices of all multinationals*, an uncapped quantity, not Global-500/2000
  seats. Singapore 4200 against New York 47 is a two-order-of-magnitude artefact, not a finding. Any
  β-scaling check run over this field today would be dominated by the five off-definition cards.
  **Do not compute cross-city HQ statistics until this is repaired.**
- **Status**: `contested`

### `business_services_share`

- **Definition**: Advanced producer services (APS) gross value added as a share of metro GDP — the
  size of the legal, accounting, advertising, management-consulting and specialised-input cluster
  relative to the city's whole economy. Sassen's measure of whether a city *produces* the inputs to
  global management or merely consumes them.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: APS GVA / metro GDP for the reference year (OECD Metro Database, UN-Habitat,
  World Bank). Store directly; `Float01`-bounded (`schema.py` line 1514). Not embedded.
- **Direction**: Higher = a larger share of the city's output is advanced producer services.
- **Era affinity**: DM; `[EXTRAP]` before national accounts.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 21, coined
  there as `business_services_share_of_gdp` and shortened at schema pin; Sassen 1991/2001.
- **Worked example**: `place:new-york-city-2000` = 0.55 — over half of metro output is APS;
  `place:dhaka-1971-2025` = 0.09 — a manufacturing-export city with a thin service cluster.
- **Known conflicting uses**: No scale or referent conflict across the 14 cards that set it (range
  0.09–0.55, monotone in GaWC tier as expected). One definitional caution inherited from the coining
  source rather than the corpus: the brief's own anchors ("London ~40% of UK APS *exports*"; "Paris
  region >40% basic / >80% advanced") measure APS share of a *national* total, not of metro GDP, so
  the anchors cannot be used to calibrate this field. Overlap with `financial_services_share` is
  unresolved upstream — whether finance is inside APS or beside it is not settled by the brief — so
  the two fields may double-count in cities where finance dominates the service cluster. Never sum
  them.
- **Status**: `stable`

### `financial_services_share`

- **Definition**: Financial-sector gross value added as a share of metro GDP. Kept distinct from
  `business_services_share` because finance can be present without a full APS cluster — an offshore
  booking centre is not a global city — and the divergence between the two is itself diagnostic.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Financial-sector GVA / metro GDP (BIS, ECB, city-level central-bank data).
  Store directly; `Float01`-bounded (line 1515). Not embedded.
- **Direction**: Higher = a larger share of the city's output is finance.
- **Era affinity**: DM; `[EXTRAP]` earlier.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 22; Sassen
  1991/2001.
- **Worked example**: `place:new-york-city-2000` = 0.35 — the corpus maximum, and the case the
  distinction was drawn for; `place:dubai-2000-2020` = 0.04 — a city whose command function is trade
  and logistics, not banking.
- **Known conflicting uses**: None. Thirty-five entries across 19 cards, all in [0.04, 0.35], every
  value below its card's `business_services_share`, which is the expected containment. The unresolved
  finance-inside-or-beside-APS question (above) is a definitional debt, not a corpus conflict.
- **Status**: `stable`

### `network_centrality`

- **Definition**: How strongly a city is tied into the inter-city network relative to its national
  hinterland — Sassen's claim that global cities "relate to other global cities more than to their own
  national territory", operationalised as GaWC inter-city connectivity plus APS affiliate-network
  density. This is the same quantity Massey's `connectivity_score` component of
  `power_geometry_position` names from the other direction, so the corpus has two derivations of one
  number.
- **Unit**: `normalized_index`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Normalise GaWC service-value connectivity and APS affiliate density to [0,1]
  and combine; store the result. `Float01`-bounded (line 1516). Declared range `[0,1]` on 33 of 43
  `state_variables[]` entries. Not embedded.
- **Direction**: Higher = more embedded in the inter-city network (and, by Sassen's argument,
  correspondingly detached from the hinterland).
- **Era affinity**: any — the corpus uses it for trading-league cities, imperial capitals and digital
  places alike.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 23, coined as
  `network_centrality_in_inter_city_flows`; second derivation at
  `research/01-ontology/massey-for-space/findings.md` line 94 (`connectivity_score`); Sassen 1991,
  Massey *For Space* 2005, Derudder et al. on inter-city connectivity.
- **Worked example**: `place:new-york-city-2000` = 0.97 — the network's own centre;
  `place:digital-network-place-2020` = 0.25–0.30 — a Place whose whole substance is network, scored
  low because the *inter-city* graph is not its graph.
- **Known conflicting uses**: **Referent drift onto non-Place machines.** Thirty-two cards set it as a
  `state_variables[]` entry, but only 30 cards are Places; `machine:notion-knowledge-workspace-2016`
  = 0.30 and its neighbours are scoring a *firm's* position in a market network, not a city's position
  in the inter-city network. Values remain in scale and the direction is the same, so this is a
  referent widening rather than a contradiction; record it and do not mix machine and Place values in
  one ranking. Second: the Sassen and Massey derivations are never reconciled anywhere in the repo —
  a card that sets both `network_centrality` and `power_geometry_position.connectivity_score` can set
  them inconsistently and nothing will complain.
- **Status**: `stable`

### `labour_polarization_index`

- **Definition**: The degree to which a **city's employment distribution is bimodal** — an hourglass
  of high-income professional jobs at the top and low-wage service jobs at the bottom with the middle
  hollowed out. Sassen's mechanism: the APS cluster generates high-income professionals whose
  consumption directly generates low-wage service employment, so the same process produces both ends
  and erodes the middle. The stored value is an employment-share measure of the *shape* of the
  distribution. It is explicitly **not** a wage ratio, not a Gini coefficient, and not a measure of
  stratification inside a single firm or workforce.
- **Unit**: `normalized_index`
- **Range**: [0.0, 1.0] (`Float01`, `schema.py` line 1517)
- **Normalisation rule**: `(high-income professional employment share + low-wage service employment
  share) / total employment`, then normalised "for hourglass-ness" so that 0.0 is a flat distribution
  and 1.0 fully bimodal (ILO / BLS / ONS / Eurostat occupational data). Sassen's 2:3 high-to-low
  new-job ratio corresponds to ≈ 0.55–0.65 in **peak global cities** (NYC, London, Tokyo) — so 0.55–
  0.65 is the top of the observed real-world range, not its middle. Declared range `[0,1]` on all 23
  cards. Not embedded.
- **Direction**: Higher = more hourglass, more hollowed middle.
- **Era affinity**: DM (Sassen's global city); the corpus back-projects to any urban labour market.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 24 (GlobalCity
  field table); Sassen, *The Global City* 1991/2001, ch. 8–9; Hamnett's professionalisation critique
  is carried in the same brief (welfare states moderate the effect — Amsterdam, Frankfurt).
- **Worked example**: `place:new-york-city-2000` = 0.72 — on-definition, and the city the measure was
  built on; `place:shenzhen-1980-2020` rising 0.35 → 0.55 → 0.72 → 0.82 across four snapshots as the
  hukou-split workforce polarises is the clearest on-definition trajectory in the corpus.
- **Known conflicting uses**: **A second, machine-internal reading on four extractive cards, and a
  calibration ceiling breach on many.** (a) *Level*: `machine:witwatersrand-gold-mining-1886` 0.80,
  `machine:congolese-cobalt-mining-class` 0.72, `machine:chilean-copper-chuquicamata-class` 0.40 and
  `machine:australian-iron-ore-pilbara-class` 0.20 score the stratification of **one machine's own
  workforce** (compound/colour-bar labour, industrial-versus-informal artisanal mining, fly-in-fly-out
  technical staff), not a metro employment distribution. That is a coherent measure and the four use
  it consistently with each other — but it is not this variable's definition, and its values must not
  be ranked against the 19 Place cards'. (b) *Calibration*: the coining source puts **peak** global
  cities at 0.55–0.65, yet 14 of 23 cards sit above 0.65 (Dhaka 0.85, Lagos 0.82, Shenzhen 0.82,
  Cairo 0.80, Mumbai 0.80, Dubai 0.80) — the corpus is scoring formal/informal dualism in
  Global-South cities on a scale that Sassen calibrated for professional/service dualism in Northern
  ones. Both readings are defensible; they are not the same scale, and the Sassen anchor no longer
  locates the top of the range.
- **Status**: `contested`

### `aps_export_orientation`

- **Definition**: The share of a city's advanced-producer-service output consumed by non-local,
  transnational corporate clients rather than by the local or national economy. Sassen's key
  discriminant between a large service city and a global city: what matters is not how much APS a city
  produces but for whom.
- **Unit**: `fraction`
- **Range**: [0.0, 1.0]
- **Normalisation rule**: Non-local/transnational APS revenue / total APS revenue. Calibration:
  local-service cities ≈ 0.10; global cities 0.40–0.70; New York ≈ 0.45 (it supplies roughly a fifth
  to a quarter of US APS exports from 3% of the population). `Float01`-bounded (line 1518); declared
  range `[0,1]` on all 13 cards that set it as a state variable. Not embedded.
- **Direction**: Higher = more of the city's service output sold outward to transnational clients.
- **Era affinity**: DM; `[EXTRAP]` earlier.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 25; Sassen
  1991/2001.
- **Worked example**: `place:singapore-1965-2020` = 0.62 — the corpus maximum, an entrepôt whose
  service economy is almost entirely regional-headquarters work; `place:dhaka-1971-2025` = 0.06 —
  below even the local-service anchor, correctly.
- **Known conflicting uses**: None. Thirteen values in [0.06, 0.62], all within the coining
  calibration, and the ordering (Singapore 0.62 > New York 0.60 ≈ Hong Kong 0.60 > … > Cairo 0.20 >
  Dhaka 0.06) is the ordering the discriminant predicts. The one caveat is that New York's 0.60 sits
  above the coining source's own ≈0.45 anchor for New York; the difference is within authoring noise
  but means the field is not calibrated tightly enough to support small cross-city differences.
- **Status**: `stable`

### `expulsion_index_city`

- **Definition**: The city-scale instance of Sassen's expulsion: the rate at which a metro's own
  population is being pushed out of formal housing and formal employment. Distinct from polity
  `expulsion_index` in its components — housing displacement, informal-labour share and eviction rate,
  all local and all housing/labour-market specific — because at city scale expulsion is produced
  structurally by the hourglass itself, not by national labour-market failure.
- **Unit**: `normalized_index`
- **Range**: [0.0, 1.0] (`Float01`, `schema.py` line 1519)
- **Normalisation rule**: Combine local housing-displacement rate, informal-labour share and eviction
  rate (HUD, national housing ministries, ILO informal-economy data). **The coining source gives the
  three components but no weights**, so any two authors can produce different numbers from the same
  city — the largest single source of authoring variance in the Place block. Not embedded.
- **Direction**: Higher = more of the city's residents expelled from formal housing and formal work.
- **Era affinity**: DM; the corpus uses it back to 1350.
- **Coining source**: `research/05-world-systems/sassen-global-cities/findings.md` line 26 (GlobalCity
  field table); Sassen, *Expulsions* 2014. The authoring guide's calibration example is Venice 1500 =
  0.15.
- **Worked example**: `place:johannesburg-1886-2025` = 0.80 — a century of forced removals and the
  informal settlements that followed them; `place:shenzhen-1980-2020` = 0.10 in the first snapshot,
  when the SEZ is absorbing labour rather than expelling it, rising to 0.25 as hukou exclusion
  bites.
- **Known conflicting uses**: No scale conflict (47 entries, all [0.10, 0.80]). Two recording notes:
  (a) the field is set on all 30 Place cards but only 20 also carry it as a `state_variables[]` entry,
  so the time series exists for two-thirds of Places and the card-level scalar for all of them — when
  both exist they agree; (b) unweighted components mean this index should be read ordinally (which
  cities are worse) and not differenced (Johannesburg 0.80 − Mumbai 0.72 = 0.08 is not a quantity).
- **Status**: `stable`

### `local_time_rate`

- **Definition**: Massey's *multiple coexisting times* made a per-Place scalar: the multiplier on the
  simulator's global tick at which this place's own history runs. Massey's point is that a place is not
  a slice of a single universal time but a bundle of trajectories with different clocks — the Skiddaw
  rocks' geological time, the glacial time and the tourist-economy time coexisting at one location with
  "no common temporal denominator". The field collapses that bundle into one number: how much faster or
  slower than the baseline this place changes.
- **Unit**: `multiplier`
- **Range**: [0.1, 10.0] — the only Place-extra field with a schema-enforced non-unit range
  (`schema.py` line 1503, `Field(ge=0.1, le=10.0)`); **required** on every Place card
  (`schema.py` line 1612 raises if a Place omits it). 1.0 = baseline ≈ 25 years per tick.
- **Normalisation rule**: `clamp(0.5 + flow_density/BASE·0.3 + trajectories/BASE·0.2, 0.1, 10.0)`,
  where `flow_density` and `trajectories` are counted off the card's `flows_in`/`flows_out` and
  `stories_so_far`. **`BASE` is never pinned anywhere in the repo**, so the formula is not runnable and
  every corpus value is an authored judgement. Coining anchors: Venice 1500 = 1.4, Beijing = 1.2,
  Tikal = 0.5. Not embedded.
- **Direction**: Higher = this place's history moves faster relative to the global tick.
- **Era affinity**: any (it is a Massey field, not an era field).
- **Coining source**: `research/01-ontology/massey-for-space/findings.md` lines 44–81 (§"Multiple
  Coexisting Times — `local_time_rate` Proposal"); Massey, *For Space* 2005, pp. 133–137, 145.
  Distinct from Bryant's `temporal_rate` — Bryant's is a machine's internal clock, Massey's is a
  place's.
- **Worked example**: `place:digital-network-place-2020` = 6.0 — the corpus maximum, a place whose
  events turn over roughly six times per tick; `place:venice-1500-maritime-trade` = 1.4, matching the
  coining anchor exactly.
- **Known conflicting uses**: **No place in the corpus is slower than baseline.** All 31 values are ≥
  1.25 (minimum: Genoa, Istanbul, Lisbon 1.25), against a coining scheme whose baseline is 1.0 and
  whose worked slow example (Tikal 0.5) is *half* baseline. The Place sub-corpus is a set of trading
  and command cities selected for being fast, so 1.0 is not the corpus's centre — it is below its
  floor. Two consequences: (a) the "1.0 = 25 years per tick" calibration cannot be checked against any
  card; (b) any simulator that reads these values will run every Place faster than global time, with no
  slow place to balance it. Record; the fix is a slow-Place card, not a value edit.
- **Status**: `stable`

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
- **Known conflicting uses**: **Resolved by the §9.4 split, 2026-09-10.** Before the split the
  registry name and the schema field meant different things and the corpus used only the wrong one:
  all 35 occurrences were `state_variables[]` entries in [0.30, 0.85] with declared range `[0,1]` —
  every single one a normalised intensity index — while the `Throughput.energy_rate_density` field,
  the one typed for erg/s/g, had **zero**. The 35 entries have been re-pointed to
  `throughput_intensity_index`, which is what they always were. `energy_rate_density` now means
  Chaisson's Φ_m and nothing else, on both the `Throughput` field and the registry name, and has
  **zero** `state_variables[]` occurrences: the absolute cross-era scale is unpopulated, which is an
  honest empty rather than a scale filled with the wrong numbers. A value authored here must be an
  absolute erg/s/g figure comparable to the anchors above; if you are ranking one machine's
  throughput against another's, you want `throughput_intensity_index`.
- **Status**: `stable`

### `throughput_intensity_index`

- **Definition**: How intensely a machine drives matter or energy through its own conversion step,
  relative to the other machines in this corpus — the quantity the 35 pre-split
  `energy_rate_density` entries were actually authoring. It is a *ranking* instrument: a within-corpus
  ordering of throughput intensity, deliberately calibrated against sibling cards ("lower than the
  industrial-process cards, reflecting the extensive, land-hungry character of open-range grazing")
  rather than measured against any external scale. It is **not** Chaisson's Φ_m, carries no physical
  units, and cannot be converted to one.
- **Unit**: `normalized_index`
- **Range**: `[0.0, 1.0]`, closed. Authored values run [0.30, 0.85].
- **Normalisation rule**: Authored directly on [0, 1] by comparison with sibling cards; there is no
  formula and no natural denominator, which is why the unit is `normalized_index` and not `fraction`.
  Declare `normalization_range: [0.0, 1.0]`. The comparison a value encodes — which siblings, on
  which step of the process — belongs in `note`, and on most of these entries it already does. Not
  in `CANONICAL_23`, so not embedded in `state_emb`.
- **Direction**: Higher = more throughput per unit of the machine's own effort, mass or land. Within
  a card's trajectory a rise is mechanisation or intensification; a fall is exhaustion or dispersal.
- **Era affinity**: any. Populated so far on MM agrarian and extractive class cards, where the
  intensification story is the point of the card.
- **Coining source**: this document, §9.4, adopted 2026-09-10 as the resolution of the
  `energy_rate_density` name collision. The intuition being named is the one the corpus authored 35
  times; the absolute scale it is explicitly *not* is Chaisson's Φ_m
  (`research/04-physical-substrate/smil-energy-materials/findings.md` lines 24, 51, 162–168).
- **Worked example**: `machine:rice-paddy-east-asia-class` = 0.70 (0.85 at its modern snapshot)
  against `machine:cattle-american-great-plains-class` = 0.35 — a true statement about intensity,
  and the kind of comparison this name exists for.
- **Known conflicting uses**: None. The name is new and every occurrence arrived by the mechanical
  §9.4 re-point of `energy_rate_density`, so the 35 entries are internally consistent by
  construction. The one thing to watch is the inverse of the old confusion: an author with a real
  erg/s/g figure must use `energy_rate_density`, not this.
- **Status**: `stable`

### `marginal_benefit_of_complexity`

- **Definition**: Tainter's central quantity: the derivative d(output)/d(complexity) — what one more
  increment of sociopolitical complexity buys. Tainter's argument is that this follows a benefit curve
  that rises, flattens and then *turns negative*, and that collapse is the rational response to a
  sustained negative marginal return: the society is paying more for complexity than it gets back and
  simplification is the cheaper option. The sign is the entire diagnostic.
- **Unit**: `signed_score`
- **Range**: **`[-1.0, +1.0]`, zero-centred** (pinned by remediation R2, 2026-09-10). The scale is
  *signed*, not an index of magnitude:

  | value | reading |
  |---|---|
  | `+1.0` | the steepest returns this machine ever showed — each new increment of complexity buys as much as it ever did |
  | `+0.5` | returns clearly positive but visibly flattening off the peak |
  | `0.0` | **the peak: returns are flat.** One more increment of complexity buys nothing and costs nothing net |
  | `-0.5` | past the peak and in Tainter's collapse regime — each increment costs more than it returns |
  | `-1.0` | the deepest negative marginal return the machine reached; simplification is decisively the cheaper option |

  Coining zero-crossings: Rome ≈ 340–378 CE, the USSR ≈ 1986. **A small positive number does not mean
  "returns have gone negative"** — that is what a negative number is for, and the whole point of the
  sign is that the two are different claims. A value close to zero from either side is the interesting
  region; a value far from zero in either direction is a strong claim and needs a note that carries it.
- **Normalisation rule**: Where measurable, proxy by `d(energy_throughput_gj_per_capita) /
  d(complexity_index)`; centre on zero, then scale the machine's own trajectory into `[-1, +1]` so the
  sign and the zero-crossing are preserved. Never rescale a signed series onto `[0, 1]` — that
  destroys the diagnostic. Feeds the denominator of `legibility_overhead`, which carries a
  division-by-zero hazard exactly at the peak. No schema field. Not embedded.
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

## 9. Proposed schema follow-ups

`schema.py` is owned by WS-P1 in this cohort, so nothing below is applied here. These are the changes
this dictionary's evidence justifies, in priority order. Each is scoped so it can land as its own
commit; the first three are mechanical, the last four need a decision recorded in the plan first.

### 9.1 The registry label says 51 and the registry holds 56 (mechanical)

The validator message, `phase-0-DONE-schema/outputs/schema_v0.1.md` §10 and
`phase-1-TODO-cards/prompts/card-authoring-guide.md` §B.8 all say "51-name closed registry". The set
literal at `schema.py` line 644 has 56 members (7 MM + 7 DM + 6 LM + 4 firing-predicate + 32 other).
The count drifted when the oq-6-2 / oq-6-11 / oq-6-14 patches added names without updating the prose.
Interpolate the real number so it cannot drift again:

```diff
@@ class StateVariable
         rewritten = STATE_VAR_ALIAS_MAP.get(v, v)
         if rewritten not in CANONICAL_STATE_VARIABLE_NAMES:
             raise ValueError(
-                f"'{v}' is not in CANONICAL_STATE_VARIABLE_NAMES (51-name closed "
-                f"registry §10) and has no alias entry. If this is a new metric, "
+                f"'{v}' is not in CANONICAL_STATE_VARIABLE_NAMES "
+                f"({len(CANONICAL_STATE_VARIABLE_NAMES)}-name closed registry §10) "
+                f"and has no alias entry. If this is a new metric, "
                 f"add it to the registry or use one of: {sorted(CANONICAL_STATE_VARIABLE_NAMES)[:5]}..."
             )
         return rewritten
```

Companion doc edits (not `schema.py`, so free of the ownership rule): the "51" in `schema_v0.1.md`
§10 and in the authoring guide §B.8.

### 9.2 A closed unit vocabulary, and a `note` field to take the prose (mechanical + card migration)

`unit` is free text and 546 of the 1,346 entries that set it use it as an author's note rather than a
unit — see §0.5. That is why `mixed_unit` and `unit_is_prose` between them flag 33 of 56 names. The
vocabulary actually in use is twelve tokens wide. Close it, and give the prose a field of its own so
nothing is lost in migration:

```diff
+class StateVariableUnit(StrEnum):
+    fraction = "fraction"            # share of a named denominator, [0,1]
+    normalized_index = "normalized_index"  # authored [0,1] index, no natural denominator
+    count = "count"                  # integer tally
+    bits = "bits"                    # Shannon entropy
+    years = "years"
+    erg_s_g = "erg/s/g"              # Chaisson free energy rate density
+    multiplier = "multiplier"        # ratio to a baseline, 1.0 = baseline
+    signed_score = "signed_score"    # zero-centred, sign is meaningful
+    sigma = "sigma"                  # z-score against a named cohort
+    simplex = "simplex"              # components summing to 1
+    bool_ = "bool"
+    enum = "enum"
+
+
 class StateVariable(BaseModel):
     model_config = STRICT

     name: str
     value: Any  # float | int | str | bool — per-variable typed
-    unit: Optional[str] = None
+    unit: Optional[StateVariableUnit] = None
+    note: Optional[str] = None  # author's justification; NOT the unit
     normalization_range: Optional[tuple[float, float]] = None
```

Migration is mechanical and belongs to a card-authoring session, not to this workstream: for each
entry whose `unit` is prose (over 40 characters or containing sentence punctuation), move the string
to `note` and set `unit` from the entry's dictionary row. `data/02_intermediate/state_variable_audit/
occurrences.csv` already carries the per-occurrence `unit` string needed to drive it. **Do not land
9.2 before the migration** — it fails 546 existing entries.

### 9.3 Per-variable range validation (mechanical)

Nothing today checks a value against its variable's range: `StateVariable.value` is `Any`, and the
`normalization_range` an author declares is advisory. Six of the eight `mixed_scale` /
`mixed_value_type` findings in this dictionary would have been caught at authoring time by a table
lookup. Add the table next to the registry and check against it:

```diff
+# Per-variable declared domain: (unit, lo, hi) with None for an open bound.
+# Source of truth for the values: docs/DATA_DICTIONARY.md (one row per registry name).
+STATE_VARIABLE_DOMAINS: dict[str, tuple[str, Optional[float], Optional[float]]] = {
+    "legibility_coverage": ("fraction", 0.0, 1.0),
+    ...  # 56 rows, generated from the dictionary
+    "eci": ("sigma", -3.0, 3.0),
+    "marginal_benefit_of_complexity": ("signed_score", None, None),
+    "energy_rate_density": ("erg/s/g", 0.0, None),
+    "psi": ("normalized_index", 0.0, None),
+    "product_diversity": ("count", 0.0, 775.0),
+    "headquarters_count": ("count", 0.0, 2500.0),
+    "local_time_rate": ("multiplier", 0.1, 10.0),
+}
+
+
     @model_validator(mode="after")
+    def _value_in_domain(self):
+        dom = STATE_VARIABLE_DOMAINS.get(self.name)
+        if dom is None or not isinstance(self.value, (int, float)) or isinstance(self.value, bool):
+            return self
+        _unit, lo, hi = dom
+        if (lo is not None and self.value < lo) or (hi is not None and self.value > hi):
+            raise ValueError(
+                f"{self.name} = {self.value} is outside its dictionary domain "
+                f"[{lo}, {hi}]; see docs/DATA_DICTIONARY.md"
+            )
+        return self
```

Checked against the corpus as it stands, this rejects nothing — every current value is inside the
domains above — so it can land immediately and its whole effect is on future authoring. Keep the
table generated from the dictionary rather than hand-maintained, so `tests/test_data_dictionary.py`
can be extended to assert the two agree.

### 9.4 `energy_rate_density`: split the physical quantity from the intensity index (decision needed)

The `Throughput.energy_rate_density` field is typed for Chaisson's absolute erg/s/g and has zero
occurrences; the registry name of the same spelling has 35 occurrences, all [0,1] intensity indices.
One name cannot carry a nine-orders-of-magnitude absolute scale and a normalised index. Proposal:
keep `energy_rate_density` for Chaisson on `Throughput`, and add a distinct registry name for what the
corpus actually authored, so the 35 existing entries can be renamed mechanically:

```diff
 CANONICAL_STATE_VARIABLE_NAMES: set[str] = {
     ...
     "energy_rate_density",
+    "throughput_intensity_index",   # normalised [0,1]; NOT Chaisson Phi_m
     ...
 }
```

The alternative — declare the registry name to *mean* the index and rename the `Throughput` field —
is cheaper in card edits but throws away the schema's only absolute cross-era physical scale. **User
decision.**

**Resolved 2026-09-10 (remediation R1, commit 3): the proposal above was taken.**
`throughput_intensity_index` is in the registry with its own entry above; the 35 `[0,1]`
`state_variables[]` uses of `energy_rate_density` were re-pointed to it mechanically (the `name` line,
and on 19 of them the `unit`, which the §9.2 step-A migration had set from the then-current
dictionary row to `erg/s/g`); no `value` changed and `Throughput.energy_rate_density` was not touched.

### 9.5 `marginal_benefit_of_complexity` must be able to go negative (decision needed)

Tainter's measure is a derivative whose sign is the diagnostic; all 24 corpus entries are positive
values on a [0,1] index, so no card can express "returns have gone negative" except in prose. Once
9.3 lands with `("signed_score", None, None)` the schema permits the sign, but the 24 existing values
still mean something else and would need re-authoring against a zero-centred scale. That is a card
edit in a paused corpus, hence a decision rather than a patch. Same shape, smaller blast radius:
`identity_composition` (§7) needs its value typed as a three-component simplex, which would reject
the one card that currently uses it.

### 9.6 Two small type inconsistencies (mechanical)

`command_function_density` is the only Sassen Place-extra typed as a bare `float` while its five
siblings are `Float01`, and its coining source gives it the range [0.0, 1.0]:

```diff
-    command_function_density: Optional[float] = None
+    command_function_density: Optional[Float01] = None
```

`black_box_depth` is `Optional[int]` with no lower bound though it is a nesting depth:

```diff
-    black_box_depth: Optional[int] = None
+    black_box_depth: Optional[Annotated[int, Field(ge=0)]] = None
```

Neither rejects any current card value.

### 9.7 `psi` and `triple_alignment_flag` are blocked on a missing field (decision needed)

Both firing rules are stated relative to a polity's historical PSI peak, and no model has a field for
it; the two briefs also disagree on the multiplier (Turchin 0.75, Perez 0.60), and
`triple_alignment_flag`'s name promises three conjuncts where its formula has two. None of the three
names is authored on any card, so nothing breaks today — but they cannot be authored until a
`polity_peak` (or a rolling-median baseline) field exists, one multiplier is chosen, and the third leg
is either written into the predicate or the flag is renamed. Recommend blocking authoring of all
three until the plan records the decision.
