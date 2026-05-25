# Open Question §6.2 — Wave 0 firing-predicate variable definitions

## Summary

Wave 0 (`research/00-world-machines-eras/findings.md`) names four state variables inside transition-mechanism firing predicates without giving them rows in its variable tables: `divergence_index` (MM→DM M2), `mutual_intelligibility` (DM→LM M1), `legibility_overhead` and `coordination_yield_index` (MM→DM M1 observable signal pair). Below I derive formal definitions by triangulating (a) the predicate semantics quoted verbatim from `phase-0-DONE-schema/outputs/notes/00-world-machines-eras.md` lines 110–118, (b) the Wave-0 canonical 21 state variables that surround them, (c) Wave 2/3/6 adjacent constructs (Tainter MBOC, Turchin PSI, Castells RVSI/space-of-flows, Pearl/Meadows narrative-coherence chain), and (d) a small amount of external grounding (Gooskens sociolinguistic intelligibility, Tainter overhead-cost). Three variables resolve as **`[CANON-extension]`** composites of already-canonical Wave-0 vars; one (`mutual_intelligibility`) is **`[EXTRAP]`** because Rao explicitly disclaims metric rigor on the DM essay ("intuition pumps, not rigorous theories" — Rao, *The Divergence Machine I*).

The proposed pattern is: keep all four in the `CANONICAL_STATE_VARIABLE_NAMES` registry (§3.49); add a `derived_from: list[str]` field per variable; pin their normalization ranges so the firing predicates become machine-executable; tag each with the confidence flag derived below.

---

## `divergence_index`

- **Definition.** The fraction of public-discourse identity/value formations that are organized around **non-pluralist mutual exit** (active retreat from a shared canonical frame) rather than pluralist coexistence. It is the **directional / kinetic** component of variety: pluralism counts how many distinct formations exist; divergence measures how fast they are *moving apart* in the "civilizational configuration space" (Rao's own term).
- **Type and range.** `float ∈ [0.0, 1.0]`.
- **Measurable proxy.** Rate-of-change of `pluralism_index` (bits/decade) normalized by current `pluralism_index`, gated by the fraction of formations that have stopped citing a shared canon. Operationally: `divergence_index ≈ (d(pluralism_index)/dt × Δt_decade) / max(pluralism_index, ε)` evaluated under the constraint that cross-formation citation rate is below a polity-median.
- **Composition (derivable from Wave-0 canonical vars).**
  - `divergence_index ≈ (1 − fiat_progress_credibility) · argument_of_progress_adoption · normalize(d(pluralism_index)/dt)`
  - Argument: the M2 predicate is `heretic_density > 0.05 AND divergence_index > 0.20`. M2 is "Institutional Bifurcation" — Dawn (LM-oriented) heretics multiplying *and* the DM `argument_of_progress_adoption` (pluralist exploration replacing canonical Progress) lifting off. So divergence is operationally the **product** of "no shared telos" (`1 − fiat_progress_credibility`) and "active uptake of plural exploration" (`argument_of_progress_adoption`) scaled by how fast pluralism is widening. This satisfies the predicate semantics: the M2 fires precisely when heretics multiply *and* the discourse space is widening non-pluralistically.
  - Note: this composition reproduces the brief's distinction between `pluralism_index` (DM variable, *count* of formations in bits) and `divergence_index` (DM kinematic, *rate of mutual retreat*) which Rao distinguishes as "variety in a state of expansion and mutual retreat, something like the cosmological red shift" (*The Divergence Machine I*).
- **Historical signature.**
  - MM-Day (~1500): ~0.02 (canonical Christendom; Reformation just beginning).
  - MM-Dusk (~1900): ~0.10 (Romantic counter-Enlightenments, but inside the Progress frame).
  - MM-Dusk → DM-Dawn cross (~2000): ~0.20 (the M2 threshold — exactly when Wave 0 says M2 fires).
  - DM-Day (~2026): ~0.35–0.45 (post-Covid+GenAI step-change in `argument_of_progress_adoption` per Wave 0; rate of pluralism widening sharply).
  - DM-Day projected (~2100): ~0.6+.
- **Confidence.** `[CANON-extension]` — composition is from named Wave-0 canonical vars; the predicate threshold `> 0.20` is verbatim Wave 0.
- **Sources cited.**
  - `phase-0-DONE-schema/outputs/notes/00-world-machines-eras.md` line 111 (M2 predicate verbatim) and lines 49–50 (`pluralism_index`, `argument_of_progress_adoption` canonical definitions).
  - Rao, *The Divergence Machine I*, "variety in a state of expansion and mutual retreat, something like the cosmological red shift playing out in civilizational configuration space" (WebFetch 2026-05-24).
  - Rao, *The Divergence Machine II*, "The Argument of Progress can be defined as a dynamic pluralist discourse reflecting a changing understanding of a rapidly expanding scope of experienced reality" (WebSearch 2026-05-24).

---

## `mutual_intelligibility`

- **Definition.** The probability that a random pair of distinct identity/discourse formations on a polity can transact a 5-minute exchange of structured claims with the recipient correctly recovering ≥70% of intended propositions. Borrowed by analogy from Gooskens-style sociolinguistic intelligibility tests, lifted from spoken-language pairs to **discourse-community pairs** (factions, subcultures, professional cohorts). This is the **comprehension-floor** of pluralism, not its breadth.
- **Type and range.** `float ∈ [0.0, 1.0]`.
- **Measurable proxy.** Three layered proxies:
  1. **Lexical overlap** of top-1000-tokens between the two discourse corpora (extends Gooskens lexical-similarity methods).
  2. **Cross-citation rate** between formation-anchored publication clusters (network metric, computable post-1990 from scholarly + media graphs).
  3. **Cross-comprehension behavioral test**: structured surveys asking respondents to predict the other side's response to a vignette (proxy for shared frames). Pre-1990 data uses #2 only; post-2010 augments with #1 and #3.
  4. **Aggregate**: `mutual_intelligibility = mean(corpus_overlap, cross_citation_rate, frame_prediction_accuracy)` weighted by data availability.
- **Composition (derivable from Wave-0 canonical vars — partial).**
  - There is no exact Wave-0 composition (this is the one variable where Rao gives no canonical anchor). Indirect bound:
  - `mutual_intelligibility ≈ 1 − f(real_virtuality_saturation, push_fragmentation_count, plasticity_demand)`
  - Argument: the DM→LM M1 predicate is `pluralism_index > 3.5 bits AND mutual_intelligibility < 0.30`. M1 is "Pluralism Saturation": discourse fragmented past the point where formations can co-comprehend. Castells (Wave 6, `notes/06-netinfo-castells.md` lines 122, 132) gives the mechanism: `real_virtuality_saturation > 0.40` creates "two parallel universes of flows and places not yet bridged" (RNS p. 459 — "structural schizophrenia"); each push-fragmented innovation center spawns a closed-frame discourse with its own jargon and citation graph. So mutual intelligibility falls as **network-mediated fragmentation rises** — empirically a function of Wave 6 `real_virtuality_saturation` and Wave 0 `push_fragmentation_count`.
  - Threshold relation: when `pluralism_index > 3.5` *and* mutual intelligibility falls below the comprehension floor (~0.30), the polity has crossed from "many voices, one conversation" into the LM regime where shared discourse no longer exists at civilizational scale.
- **Historical signature.**
  - MM-Day (~1700): ~0.85 (single dominant canon — *res publica litterarum*; high cross-comprehension within the elite).
  - MM-Dusk (~1950): ~0.70 (mass media converges discourse despite class differences; the broadcast-era plateau).
  - DM-Dawn (~2000): ~0.55 (cable + early internet starts fragmenting; "filter bubbles" not yet entrenched).
  - DM-Day (~2026): ~0.30 ± 0.10 (post-RVSI crossover ~2015–2018; this is the **M1 threshold** — exactly when DM→LM M1 fires per Wave 0).
  - DM-Day projected (~2100): ~0.15 (full Castells "structural schizophrenia").
- **Confidence.** `[EXTRAP]` — Rao explicitly disclaims metric rigor for DM variables; the predicate threshold `< 0.30` is verbatim Wave 0 but the operationalization (Gooskens lift + Castells RVSI bridge) is a synthesis-agent extension.
- **Sources cited.**
  - `phase-0-DONE-schema/outputs/notes/00-world-machines-eras.md` line 115 (M1 predicate verbatim) and lines 49 (pluralism_index in bits).
  - `phase-0-DONE-schema/outputs/notes/06-netinfo-castells.md` lines 50 (`RVSI > 0.40` → DM-Day fire), 73 (RVSI composition formula), 122 ("two parallel universes"), 138 ("structural schizophrenia" — RNS p. 459).
  - Gooskens (2013) "Experimental methods for measuring intelligibility of closely related language" — sociolinguistic operationalization; see also Wikipedia "Mutual intelligibility" §Measurement (no canonical numerical threshold; intelligibility is gradual) (WebFetch 2026-05-24).
  - Rao, *The Divergence Machine I*, "Is there plurality in the mechanics? Does it involve people understanding each other less, but getting along better?" — this is the closest Rao-canonical anchor for the construct.

---

## `legibility_overhead`

- **Definition.** The fraction of total state/administrative throughput consumed by **measuring, classifying, and standardizing** the polity (the cost of producing `legibility_coverage`) rather than acting on what is measured. A Tainter-style overhead ratio, narrowed from "all complexity" to "the legibility-producing share of complexity."
- **Type and range.** `float ∈ [0.0, 1.0]`. Possibly extends beyond 1.0 in pathological Dusk states (legibility apparatus consuming more than the polity produces) but normalize-cap at 1.0 for v0.1 schema.
- **Measurable proxy.**
  - `legibility_overhead ≈ admin_employment_share + survey/census_GDP_share + regulatory_compliance_cost_share`
  - Concretely: (count of administrative + professional + measurement employment) / total employment, plus statistical-bureau + census + regulatory budget as fraction of GDP. Pre-modern proxy: scribes + cadastral officers + tax assessors as fraction of polity payroll.
- **Composition (derivable from Wave-0 canonical vars + Wave 3 Tainter).**
  - `legibility_overhead ≈ (legibility_coverage · purification_index) / marginal_benefit_of_complexity` — where `marginal_benefit_of_complexity` is the Wave-3 Tainter variable already in `CANONICAL_STATE_VARIABLE_NAMES` §3.49 (line 863).
  - Argument: legibility *coverage* (Wave 0, line 36 of notes — fraction of population/territory measured) describes the achieved fraction. The *overhead* is the unit cost of that coverage. Tainter's framework (`notes/03-cyclical-tainter.md` line 91, "continued investment in complexity as a problem-solving strategy yields a declining marginal return") makes this overhead rise non-linearly as you push coverage toward 1.0. Latour's `purification_index` (`notes/01-ontology-latour.md` line 67, "`d(mm_byproduct_load)/dt ∝ purification_index × legibility_coverage`") provides the multiplicative coupling: legibility-purification is the MM regime's signature. As marginal-benefit-of-complexity falls (Tainter Dusk), the same coverage costs more, i.e. overhead rises.
  - Note: Pearl notes (`notes/02-causal-pearl.md` line 49) already alias `FSCL` (Turchin state-fiscal-distress) ≈ `legibility_overhead` as a "transitional proxy". That ratifies the SDT connection: state fiscal distress at Turchin-PSI peak is partly Tainter overhead from runaway legibility apparatus.
- **Historical signature.**
  - MM-Day peak (~1900): ~0.15 (apparatus expanding but yielding huge legibility-coverage returns; MBOC positive).
  - MM-Dusk (~2000): ~0.30 (regulatory complexity, compliance, professionalization — share of US workforce in "managers and professionals" rose from ~10% in 1900 to ~35% per Brink Lindsey / Niskanen citing Tainter, WebSearch 2026-05-24).
  - MM-Dusk (~2026): ~0.40–0.50 — this is exactly the M1 observable signal regime per Wave 0.
  - DM-Day (~2100 projected): falls back as the polity gives up on universal legibility (the push-fragmentation alternative).
- **Confidence.** `[CANON-extension]` — composition is from already-canonical Wave-0 vars (`legibility_coverage`, `purification_index`) and Wave-3 Tainter `marginal_benefit_of_complexity`; both already in `CANONICAL_STATE_VARIABLE_NAMES`. Pearl already aliases this term (notes line 49) so the schema has internal warrant.
- **Sources cited.**
  - `phase-0-DONE-schema/outputs/notes/00-world-machines-eras.md` line 137 (referenced-but-undefined flag).
  - `phase-0-DONE-schema/outputs/notes/03-cyclical-tainter.md` lines 32–43 (MBOC definitions, EROI/complexity ratio), 91 ("declining marginal return") and 64 ("regulatory complexity overhead" as Dusk-phase signature checklist item 1).
  - `phase-0-DONE-schema/outputs/notes/01-ontology-latour.md` line 67 (`purification_index × legibility_coverage` coupling).
  - `phase-0-DONE-schema/outputs/notes/02-causal-pearl.md` line 49 (FSCL ≈ `legibility_overhead` alias).
  - Brink Lindsey / Niskanen Center on Tainter, "share of the US workforce accounted for by managers and professionals has risen from around 10 percent in 1900 to roughly 35 percent today" (WebSearch 2026-05-24).

---

## `coordination_yield_index`

- **Definition.** Ratio of cross-class / cross-institution coordinated output to total coordination cost — the **inverse pair** of `legibility_overhead`. How much problem-solving work the polity gets per unit of legibility-administrative investment. The Tainter benefit/cost curve, expressed positively.
- **Type and range.** `float ∈ [0.0, 1.0]` (normalized to era-peak; see normalization note below).
- **Measurable proxy.**
  - `coordination_yield_index ≈ normalize(societal_output / coordination_cost)` where `societal_output` is West-scaling polity output (GDP-equivalent), `coordination_cost` is `legibility_overhead × administrative_throughput`.
  - Equivalently: `coordination_yield_index ≈ marginal_benefit_of_complexity` normalized to [0,1]. Both should track tightly; if they diverge, that itself is a Wave-3 Tainter signal.
  - Pre-modern proxy: net tax-revenue-after-administrative-cost per capita, normalized to polity peak.
- **Composition (derivable from Wave-0/3 canonical vars).**
  - `coordination_yield_index ≈ normalize(1 / legibility_overhead × narrative_coherence)`
  - Argument: M1 ("Bureaucratic Saturation") fires when `mm_byproduct_load = critical AND narrative_coherence < 0.35` (Wave 0 line 110). The observable signal pair is `legibility_overhead ↑` + `coordination_yield_index ↓`. So the schema must produce a high-overhead-low-yield reading exactly at the M1 firing point. The composition: yield rises with narrative coherence (shared story coordinates action without paying per-transaction frame-negotiation cost) and falls with overhead. Wave 0 line 42 makes coordination-via-shared-story explicit: "narrative_coherence: degree to which shared story coordinates cross-class action without requiring genuine value consensus."
  - Note: Wave 3 Tainter (`notes/03-cyclical-tainter.md` line 85) explicitly flags this gap: "Tainter's framework is primarily material-energetic. DM/LM machines may operate primarily on information / coordination yield, where MBOC proxy needs replacement." `coordination_yield_index` *is* that replacement for MM/DM cognitive machines.
- **Historical signature.**
  - MM-Day peak (~1850): ~0.85 (legibility apparatus delivering huge problem-solving gains per unit cost; high narrative coherence; Tainter-positive regime).
  - MM-Day late (~1950): ~0.65 (post-war administrative state; still positive but diminishing).
  - MM-Dusk (~2000): ~0.35 (MBOC crossing zero in Wave 3 sense; coordination yield collapses below threshold).
  - MM-Dusk (~2026): ~0.20–0.25 — this is the M1 observable signal regime per Wave 0; matches MBOC<0 + narrative_coherence collapse.
  - DM-Day (~2100): not applicable in same form; DM optimizes for variety not coordinated output. Use `pluralism_index / push_fragmentation_count` as the DM-equivalent yield metric.
- **Confidence.** `[CANON-extension]` for MM/MM-Dusk regime (composition from canonical vars: `narrative_coherence`, `mm_byproduct_load`, `marginal_benefit_of_complexity`). `[EXTRAP]` for DM-Day cognitive-machine extension where Tainter's framework doesn't apply.
- **Sources cited.**
  - `phase-0-DONE-schema/outputs/notes/00-world-machines-eras.md` line 110 (M1 predicate), line 42 (`narrative_coherence` canonical definition).
  - `phase-0-DONE-schema/outputs/notes/03-cyclical-tainter.md` line 85 ("coordination yield where MBOC proxy needs replacement" — explicit gap statement), lines 34 (MBOC definition + computable proxy).
  - Tainter (1988) p. 93 (verbatim quote in Wave-3 notes line 91, "continued investment in complexity … yields a declining marginal return").
  - Coordination-cost literature: Harrington (Penn State, 2023); Leontief × Shannon "Measuring the Complexity of the Economic System" (arXiv 1705.02154); coordination-cost ≈ transaction-cost-of-aligning-activity (WebSearch 2026-05-24).

---

## Recommended schema patch

Apply to `phase-0-DONE-schema/outputs/schema_v0.1_draft.md` §3.49 (`CANONICAL_STATE_VARIABLE_NAMES` registry) — replace the four placeholder rows (lines 836–839) with the following formally-pinned rows. Add a new optional column `derived_from` and `canon_flag` column (the §3.49 table already implicitly uses provenance; this just adds explicit fields):

| name | type | range / values | wave_source | derived_from | canon_flag | rationale |
|---|---|---|---|---|---|---|
| `divergence_index` | float | [0.0, 1.0] | 00 firing predicate (MM→DM M2) | `pluralism_index`, `argument_of_progress_adoption`, `fiat_progress_credibility` | CANON-extension | M2 fires at threshold `> 0.20`; defined as rate-of-pluralist-retreat under collapsed shared canon |
| `mutual_intelligibility` | float | [0.0, 1.0] | 00 firing predicate (DM→LM M1) | `real_virtuality_saturation` (Wave 6), `push_fragmentation_count`, `plasticity_demand` | EXTRAP | M1 fires at threshold `< 0.30`; cross-discourse comprehension floor (Gooskens lift to discourse communities); Rao disclaims metric rigor |
| `legibility_overhead` | float | [0.0, 1.0] (cap) | 00 firing predicate (MM→DM M1 signal) | `legibility_coverage`, `purification_index`, `marginal_benefit_of_complexity` | CANON-extension | Tainter overhead ratio narrowed to legibility-producing complexity; FSCL alias in Pearl notes |
| `coordination_yield_index` | float | [0.0, 1.0] | 00 firing predicate (MM→DM M1 signal) | `narrative_coherence`, `legibility_overhead`, `marginal_benefit_of_complexity` | CANON-extension (MM) / EXTRAP (DM) | inverse pair of legibility_overhead; replaces Tainter MBOC for cognitive machines per Wave-3 explicit gap flag |

Additional schema notes:
1. The §6.2 "Recommendation" block (schema lines 1246–1252) can be tightened from "These are interpretations the supervisor should adjudicate" to the four definitions above, with the supervisor adjudicating only the `mutual_intelligibility` `[EXTRAP]` flag (i.e. whether to accept Castells/Gooskens synthesis as the operationalization).
2. v0.1 should add a `derivation_formula` optional field to `StateVariable` (§3.13 closed-registry entries) so composite derivations are first-class metadata, not buried in rationale prose. The four pinned formulas above become the inaugural entries.
3. Firing predicates in §3.49 / transition-mechanism cards should reference the canonical names exactly as listed; the predicate text in Wave 0 notes line 110 ("inter-group mutual intelligibility") should be canonicalized to `mutual_intelligibility` (drop the "inter-group" prefix; that semantics lives in the composition).

---

## Open sub-questions

1. **`mutual_intelligibility` is the only EXTRAP of the four.** Defensible because Rao explicitly disclaims metric rigor on DM essays ("intuition pumps, not rigorous theories"). But the Gooskens-lift from spoken-language pairs to discourse communities is a real extrapolation. Supervisor should adjudicate whether to (a) accept the synthesis (recommended), (b) demote to a soft `[EXTRAP]` warning on the predicate, or (c) defer the M1 firing semantics entirely until Phase 1 cards surface empirical anchors.
2. **`coordination_yield_index` for DM/LM** is not well-defined under Tainter — Wave 3 explicitly says MBOC doesn't apply to "differently-complex" successor configurations. The schema should permit per-era functional forms (Wave 2 Pearl notes line 106 already raises this), but v0.1 only commits the MM/MM-Dusk form. The DM-equivalent (`pluralism_index / push_fragmentation_count`?) is sketched here but not pinned.
3. **`legibility_overhead` cap at 1.0** is a normalization decision. In real Dusk states (USSR 1986; arguably late Bourbon France) the legibility apparatus arguably costs more than it produces. Schema may want `float ∈ [0.0, 2.0]` with `> 1.0` flagged as "Tainter-critical" zone. Defer to v0.2.
4. **Cross-validation with `psi` (Turchin SDT, schema line 864)** — `legibility_overhead` and `psi` should track loosely in MM-Dusk (both rise with state fiscal distress). If they diverge sharply, that itself is a Wave-3 multi-framework triangulation signal. The schema should expose this as a derived-cross-check, not enforce it.
5. **All four variables become candidates for *trajectory* state (per-snapshot) rather than scalar**, the same upgrade Wave 9 already required for `class_agency_delta` (schema line 819). Recommend pinning trajectory-typed in v0.1 if it doesn't conflict with the §3.13 base type rules.

---

## Sources / web fetches

On-disk notes (read directly):
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/00-world-machines-eras.md` (Wave 0 anchor — verbatim firing-predicate quotes)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/03-cyclical-tainter.md` (MBOC, overhead, EROI)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/06-netinfo-castells.md` (RVSI, space of flows, structural schizophrenia)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/03-cyclical-turchin.md` (PSI formula, FSCL alias)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/01-ontology-latour.md` (purification_index × legibility_coverage coupling)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/02-causal-pearl.md` (FSCL ≈ legibility_overhead alias)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/02-causal-framework-native-generators.md` (`divergence_index` per host-machine inventory)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/notes/07-foresight-dator.md` (M2 archetype-shift cross-reference to `divergence_index > 0.20`)
- `/Users/aneeshsathe/.supacode/repos/prime-radiant/agent/schema-synthesis-v2/phase-0-DONE-schema/outputs/schema_v0.1_draft.md` (§3.49 registry, §6.2 open question text)

Web fetches (2026-05-24):
- `https://contraptions.venkateshrao.com/p/the-divergence-machine` — Rao DM I; "variety in a state of expansion and mutual retreat" quote; explicit disclaimer "intuition pumps, not rigorous theories"
- `https://contraptions.venkateshrao.com/p/the-divergence-machine-ii` (via search) — Argument of Progress as "dynamic pluralist discourse"
- `https://en.wikipedia.org/wiki/Mutual_intelligibility` — Gooskens (2013) reference; intelligibility is gradual (no canonical numeric threshold); 68–70% range cited for Tunisian-Libyan Arabic as a data point
- Brink Lindsey / Niskanen Center on Tainter — administrative-class share 10%→35% (1900→present) US as legibility_overhead trend data
- arXiv 1705.02154 (Leontief × Shannon) and Harrington (Penn State, 2023) — coordination-cost literature as backing for `coordination_yield_index` measurement framing

Web searches (2026-05-24):
- "Tainter marginal benefit of complexity legibility Scott Seeing Like a State overhead cost ratio"
- "mutual intelligibility sociolinguistics measurement Greenberg lexical similarity quantitative threshold"
- "Venkatesh Rao divergence index divergence machine pluralism progress definition"
- "coordination cost coordination yield measurement bureaucracy throughput economic complexity"
- "Tainter energy per capita complexity diminishing returns formula societal output transactions per administrator"
