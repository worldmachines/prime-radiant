# World Machines Eras — Findings
*Anchor brief output. Wave 0. All downstream research agents read this first.*
*Canon confidence: HIGH for MM and DM; SPECULATIVE (flagged) for LM.*

---

## Authoritative timelines

### Machine phase table

| Machine | Construction (Dawn) | Operation (Day) | Decline (Dusk) | Status 2026 |
|---------|-------------------|-----------------|----------------|-------------|
| Modernity Machine (MM) | 1200 ± 50 → 1600 ± 25 CE | 1600 ± 25 → 2000 ± 25 CE | 2000 ± 25 → ~2100–2150 (est.) | Dusk — energetic zombie |
| Divergence Machine (DM) | 1650 ± 50 → 2000 ± 25 CE | 2000 ± 25 → ~2400 ± 50 CE | 2400 ± 75 → ~2550 (est.) | Day — turned on ~2015–2025 |
| Liveness Machine (LM) | ~2000 ± 75 → ~2300 ± 100 CE (proj.) | ~2300 ± 100 → ~2700 ± 150 CE (proj.) | Highly speculative | Dawn — cusp tech = generative AI |

**Confidence notes:**

- **MM start (1200 ± 50)**: Rao places MM construction "a few centuries earlier than the mainstream theory has it." Load-bearing anchors: Magna Carta 1215 (Monarch↔Oligarchy pivot), Philip IV vs. Templars 1307 (Technocracy portability), Battle of Crécy 1346 (Technocracy↔Workers), Black Death 1347 (Oligarchy↔Workers labor shift). (Rao, "The Modernity Machine I," Contraptions, Jan 2025, §"The Six Relationships"; six-relationships-of-modernity.md, matiswiki)

- **MM Day turn-on (1600 ± 25)**: Six simultaneous phase markers clear — matured print revolution, scientific sensibility, legalistic religious pluralism, final eclipse of steppe nomad military power, first full world mapping, Americas as modernity workroom. Simultaneously six markers turn off: scribal cultures, Eastern Mediterranean focus, chronologically nonsensical history, mythology as structural load-bearer, Silk Road, chivalric modes. Don Quixote (1605) as global narrative-exhaustion marker. (Rao, MM I, §"Moving Parts Turned On/Off")

- **DM first commits (~1650)**: Spinoza (1632–1677) is "first and most feature-bearing" commit to DM logic; Wedgwood and Voltaire follow in 18th century "quietly in the background of the noisy modernity machine." (Velitchkov, "Three Engineers of Modernity," Link & Think, Feb 2026; divergence-machine.md, matiswiki)

- **DM heretic-shelter milestone (1740–1790 ± 20)**: Hume and Smith take religion entirely out of their professional work and face minimal institutional cost — "real heretics, not Thielean ersatz heretics." DM Dawn already strong enough to protect actors from MM consequences. (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"Hume and Smith"; dawn-day-dusk-machine-typology.md, matiswiki)

- **DM Day turn-on (2015–2025 ± 10)**: "It is no longer possible to operate by a Fiat Progress narrative with a straight face, even with billions of dollars and massive political operation behind it." Covid (2020) + generative AI (2022–2025) as joint triggers. (Rao, DM I, Jan 2026, §"The Turned On Threshold")

- **LM construction start (~2000 ± 75)**: Generative AI as cusp technology; "poised between a divergent non-living process and a self-organized critical living process. Shoggoth-like." **Flagged highly speculative — Rao explicitly: "Resist the temptation to jump the gun on it."** Contraptions Book Club will study LM in 2026–27 cycle. (Rao, *Engineering Liveness*, Contraptions, Jan 2026; liveness-machine.md, matiswiki)

- **Machine lifespan acceleration**: Paleolithic ~100,000 yr → Neolithic ~15,000 yr → Bronze Age ~4,000 yr → Medieval ~700 yr → MM ~800 yr → LM possibly ~300 yr. The simulator must support non-stationary cycle times. (world-machines.md, matiswiki, 2026-05-05)

### Historical calibration anchors

| Date | Event | Machine signal | Confidence |
|------|-------|----------------|------------|
| 1215 | Magna Carta | MM: Monarch↔Oligarchy restructuring begins | High |
| 1307 | Philip IV vs. Templars | MM: Technocracy portability established | High |
| 1346 | Battle of Crécy | MM: Technocracy↔Workers restructuring (longbow) | High |
| 1347 | Black Death | MM: Oligarchy↔Workers power shift (labor scarcity) | High |
| ~1450 | Gutenberg press | MM: Print revolution begins (matures by 1600) | High |
| 1605 | Don Quixote | MM→DM: Narrative exhaustion leading indicator | Medium-High |
| ~1650 | Spinoza active | DM: First commits to DM logic | Medium |
| 1740–1790 | Hume and Smith | DM: Heretic-shelter milestone — DM shelters within MM | Medium-High |
| 2020–2025 | Covid + generative AI | DM Day turn-on; Fiat Progress fails at institutional scale | High |

---

## State variables per machine

**Conventions**: Names are snake_case, grep-friendly. Types use Python-style annotations. Ranges are expected trajectories, not hard constraints. Every variable carries an inline source. MM = Modernity Machine, DM = Divergence Machine, LM = Liveness Machine.

---

### Modernity Machine (MM) state variables

**`legibility_coverage`**
Type: `float`, range [0.0, 1.0], fraction of population/territory under standardized state measurement
Signature: ~0.05 at 1200 CE → ~0.95 by 1900 CE; monotonic rise during MM Day.
"To control space, time, people, resources, goods and money, they had to be made readable." (Velitchkov, "Three Engineers of Modernity," Link & Think, Feb 2026, §"The Modernity Machine's Structure"; legibility-as-machine-core.md, matiswiki)

**`cadastral_coverage`**
Type: `float`, fraction of land area under administrative land registry
Signature: MM expected 0.05 → 0.95 over 1200 → 1900. DM = 0.90+ but increasingly contested. LM = declining relevance as control mechanism (est. < 0.70 by 2200). The cadastre "replaced complex ownership systems that had naturally evolved to deal with uncertainty with a simple one that made land ownership legible to the new bureaucracy." (legibility-as-machine-core.md, matiswiki; Scott, *Seeing Like a State*, Yale UP, 1998)

**`print_titles_per_capita`**
Type: `float`, titles/1000 ppl/year
Signature: ~0.0001 at 1200 CE → ~0.01 at 1450 CE → ~0.2 at 1600 CE → ~5.0 at 1800 CE → ~50 at 1900 CE; exponential rise. One of the earliest uses of the press was mass production of standardized fill-in-the-blank indulgences — the press accelerated religious corruption before enabling reform. (Rao, MM I, §"Moving Parts Turned On"; six-relationships-of-modernity.md, §"Oligarchy↔Technocracy", matiswiki)

**`fiat_progress_credibility`**
Type: `float`, range [0.0, 1.0]; fraction of elite discourse operating with shared teleological narrative backed by state/religious authority
Signature: ~0.10 at 1200 CE → peak ~0.85 at 1800–1950 CE → declining to ~0.20 by 2000 CE → ~0.05 by 2025 CE. Observable proxy: ratio of optimism/pessimism framing in elite publications to non-binary progress framings — "it is gameable as an optimism vs. pessimism debate" is the tell for Fiat Progress. (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"Fiat Progress vs. Argument of Progress"; fiat-progress.md, matiswiki)

**`class_agency_delta`**
Type: `time_series<float[6]>`, six bilateral relations each scored [−1.0, +1.0] (−1.0 = complete subordination of weaker party, +1.0 = parity)
Signature: All six relations expected to move from −0.8 → 0.0 over 1200 → 2000 CE. Secular trend: "previously suppressed classes gain persistent new agency." Relations: Monarch↔Oligarchy, Monarch↔Technocracy, Monarch↔Workers, Oligarchy↔Technocracy, Oligarchy↔Workers, Technocracy↔Workers. (Rao, MM I, §"The Six Relationships"; six-relationships-of-modernity.md, matiswiki)

**`mm_byproduct_load`**
Type: `enum {low, moderate, high, critical}`; composite of excess agency + excess information + excess scale
Signature: low (1200–1400) → moderate (1400–1600) → high (1600–1850) → critical (1850–2025). At `critical`, internal repair is structurally impossible: more law → rigidity without legitimacy; more reason → disciplinary fragmentation; more planning → amplified unintended consequences. "The machine creates more actors than it can integrate, more information than it can interpret, and more scale than it can narrate." (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"The Hidden Outputs"; legibility-vs-divergence synthesis, matiswiki)

**`narrative_coherence`**
Type: `float`, range [0.0, 1.0]; degree to which shared story coordinates cross-class action without requiring genuine value consensus
Signature: MM peak ~0.75 (1700–1850); Dusk 0.75 → 0.15 over 1850 → 2025. Don Quixote (1605) as narrative-exhaustion leading indicator; terminal decline ~1850 with proliferation of competing national literatures. (legibility-vs-divergence synthesis, matiswiki; Rao, MM I)

**`excess_complexity_index`**
Type: `int`, count of distinct social actor types that cannot be narrated within a single coordinating framework
Signature: ~4 at 1200 CE (monarch/oligarch/techno/worker) → ~50 by 1900 CE → ~1000s by 2000 CE; saturation precedes MM→DM transition. Canterbury Tales and Decameron as "early catalogs of proliferating voices." (Rao, MM III, §"Excess Agency"; legibility-vs-divergence synthesis, matiswiki)

---

### Divergence Machine (DM) state variables

**`pluralism_index`**
Type: `float`, Shannon entropy of distinct identity/value formations visible in public discourse, in bits
Signature: ~0.5 bits at 1600 CE → ~1.5 at 1900 CE → explosive rise post-2000 CE; asymptote unknown. DM "spawns variety and proliferation" as its core optimization. (Rao, "The Divergence Machine I," Contraptions, Jan 2026, §"Core Optimization"; divergence-machine.md, matiswiki)

**`argument_of_progress_adoption`**
Type: `float`, range [0.0, 1.0]; fraction of discourse treating progress as non-stationary pluralist exploration rather than optimism/pessimism debate
Signature: ~0.02 at 1650 CE → ~0.10 at 1800 CE → ~0.35 at 2000 CE → ~0.65 at 2025 CE; Covid+AI as step-change. "It is no longer possible to operate by a Fiat Progress narrative with a straight face." (Rao, DM II, §"The Turned On Threshold"; argument-of-progress.md, matiswiki)

**`push_fragmentation_count`**
Type: `int`, count of independent innovation centers (cities, labs, movements) operating without a shared coordinating telos
Signature: MM Day ~5–20; DM Dawn 20–200; DM Day 200–2000 (est.). DM history is "a much stronger function of grounding conditions — local context, initial state, particular contingencies — than convergent history." (pull-vs-push-machines.md, matiswiki; Rao, DM I, 2026)

**`ontological_doubt_prevalence`**
Type: `float`, range [0.0, 1.0]; fraction of elite actors operating without premature commitment to existing moral/ideological scheme
Signature: DM Dawn ~0.05 (Spinoza, Hume, Smith); DM Day 0.10 → 0.45 (est. 2000–2200). The "divergentist move": "accept the dread, avoid premature commitment, choose instead to live in ontological doubt while the nature of reality shakes itself out." (Rao, DM II, §"Progress is Not a Game"; argument-of-progress.md, matiswiki)

**`zombie_persistence_index`**
Type: `float`, range [0.0, 1.0]; fraction of institutional energy maintaining Modernity Machine forms in DM Day era
Signature: ~0.99 at 2000 CE (Dusk MM still dominant) → declining. Late Modernity = "energetic zombie — massive energy, little evolutionary intelligence. Almost everything in current news headlines is late modern. Trumpism is late modern." (Rao, DM I, §"Taxonomy of Post-Modernity Currents"; divergence-machine.md, matiswiki)

**`plasticity_demand`**
Type: `float`, required rate of identity-form change per individual per lifetime, normalized
Signature: ~0.1 at 1600 CE → ~1.0 at 2000 CE → ~3.0 at 2026 CE; AI automation of cognitive labor is current driver. Distinguishes DM-required *plasticity* (Malabou: actively giving and taking form) from MM-required *flexibility* (adapting within fixed form). (Rao, DM I, §"Relation to the Modernity Machine"; divergence-machine.md, §"Plasticity vs. Flexibility", matiswiki)

**`heretic_density`**
Type: `float`, fraction of high-status actors whose intellectual work is oriented toward the Dawn Machine (LM) rather than the Day Machine (DM) they nominally inhabit
Signature: ~0.001 at 1650 CE (Spinoza) → ~0.01 at 1780 CE (Hume/Smith era) → ~0.10 at 2000 CE → rising. Indicator of LM Dawn strength. (Rao, DM II, §"Hume/Smith"; dawn-day-dusk-machine-typology.md, matiswiki)

**`regime`**
Type: `enum {clear, complicated, complex, chaotic}`
MM = `complicated` (risk regime; known outcomes, assignable probabilities); DM = `complex` (uncertainty regime; unknown possible outcomes, bounded); LM = `chaotic-leaning` (self-organized criticality; requires robustness across multiple futures rather than optimization). This field is **required on every machine node**. (2026-04-27.md, §"Methodological Augmentations, Brander"; pull-vs-push-machines.md, matiswiki)

---

### Liveness Machine (LM) state variables

**ALL LM variables**: mark [CANON] for direct Rao position, [EXTRAP] for reasonable extrapolation from canon. Downstream agents must preserve these flags. Rao: "Resist the temptation to jump the gun on it." (liveness-machine.md, matiswiki, 2026-04-09)

**`capture_resistance_index`** [CANON]
Type: `float`, range [0.0, 1.0]; fraction of active agents exhibiting resistance to extrinsic instrumentalization
Signature: MM Day ~0.02; DM Day ~0.10–0.25 (plasticity enables some resistance); LM Day ~0.50+ (speculative). Canonical minimal model: useless machine — turns itself off when turned on; exists to assert control over its own destiny; conserves energy. "Capture resistance is the zero-order property of liveness." (Rao, *Engineering Liveness*, Contraptions, Jan 2026; liveness.md; capture-resistance.md, matiswiki)

**`generative_ai_soc_proximity`** [CANON — framing; EXTRAP — threshold values]
Type: `float`, range [0.0, 1.0]; proximity of generative AI systems to self-organized criticality threshold
Signature: 2020 ~0.10; 2025 ~0.25 (est.); LM Day threshold undefined. "Poised between a divergent non-living process and a self-organized critical living process. Shoggoth-like." (Rao, *Engineering Liveness*, 2026; liveness-machine.md, matiswiki)

**`new_nature_density`** [CANON — concept; EXTRAP — metric]
Type: `float`, count of technologically mediated regulatory systems per civilizational sector operating at near-natural-law durability (normalized index)
Signature: ~1 at 2000 CE → rising. Observable signal: buried fiber, protocol standards as "mussel-covered pier piling" — illegible, competitive, dense. "New Nature = regimes of reality governed by technologically mediated laws that are nearly as inviolable, immutable, and persistent as those of nature." (Rao, *Engineering Liveness*, Jan 2026, §"New Nature")

**`liveness_temporal_coupling`** [CANON — definition; EXTRAP — measurement]
Type: `float`, range [0.0, 1.0]; degree to which time and memory exhibit bidirectional coupling
Canonical definition: "A process condition in which time tells memory how to grow, and memory tells time which way to point." MM ~0.30–0.50 (legibility = memory-capture, unidirectional); DM ~0.20 (push forces reduce memory-constraint); LM speculated 0.70–0.90. (Rao, *Engineering Liveness*, Jan 2026, §"Liveness and Memory/Time"; liveness.md, matiswiki)

**`rewilding_fraction`** [CANON — definition; EXTRAP — metric]
Type: `float`, range [0.0, 1.0]; fraction of civilizational surface where liveness-death entanglement is permitted rather than sanitized to periphery
Signature: MM Day ~0.05 (death concentrated at periphery — slaughterhouses, hospices, foreign wars; "ersatz heaven of anemic liveness at center"); DM Day ~0.10–0.20; LM Dawn ~0.30+ (speculative). "True liveness requires entanglement with death." (Rao, *Engineering Liveness*, Jan 2026, §"Liveness and Death"; liveness.md, matiswiki)

**`self_organized_criticality_proximity`** [EXTRAP]
Type: `float`, range [0.0, 1.0]; proximity to SOC threshold in key technology stacks
Signature: speculative; SOC events in AI training are candidate signals; power-law distributions in model emergent capabilities as observable precursor. Rao: GenAI is "poised between" the two states — SOC is the threshold. (liveness-machine.md, matiswiki; Rao, *Engineering Liveness*, 2026)

**`machine_lifespan`** [CANON — trend; EXTRAP — LM value]
Type: `int`, years; expected total lifespan of current Dawn machine
Signature: Paleolithic ~100,000; Neolithic ~15,000; Bronze Age ~4,000; Medieval ~700; MM ~800; LM possibly ~300 ± 100 years (highly speculative extrapolation from trend). **Required field for non-stationary cycle-time modeling.** (world-machines.md, matiswiki, 2026-05-05)

---

## Transition mechanisms

### MM → DM (Modernity to Divergence, ~1600–2025 CE, full fire ~2015–2025)

**Mechanism 1: Legibility-cost exceeds legibility-yield (Excess Load Threshold)**
Logic: The MM's compression drive generates three unavoidable byproducts — excess agency, excess information, excess scale. At `mm_byproduct_load = critical`, internal repair amplifies dysfunction: more law → rigidity; more reason → fragmentation; more planning → unintended consequences. The compression algorithm is pushed past its regime of validity — replacement, not repair, is the only option. (Rao, MM III, §"Why Repair is Impossible"; legibility-vs-divergence synthesis, matiswiki)
Observable signal: Ratio of new bureaucratic/regulatory interventions to resolved coordination failures inverts. Proxy: standardization-vocabulary density in formal documents peaks then declines (expected peak ~2000 CE, detectable by ~1980 CE). `legibility_overhead` crosses `coordination_yield_index`.
Fires when: `mm_byproduct_load = critical` AND `narrative_coherence < 0.35`.

**Mechanism 2: Heretic threshold — DM shelters actors inside MM (Institutional Bifurcation)**
Logic: As DM construction matures, it becomes strong enough to protect actors operating under DM logic while nominally inside MM institutions — they are simultaneously heretics within the Day Machine and founders of the Dawn Machine. `heretic_density` rises above detectable threshold. (Rao, DM II, §"Hume and Smith"; dawn-day-dusk-machine-typology.md, matiswiki)
Observable signal: Ratio of intellectual heretics who escape significant institutional cost to those punished rises above baseline by >2σ. Historical progression: Bruno (1600, burned) → Hume (1740s, minor friction) → Darwin (1859, institutional acceptance within decades). Fires when: `heretic_density > 0.05` AND `divergence_index > 0.20` (DM Dawn sufficiently mature).

**Mechanism 3: Narrative exhaustion — inherited symbol system decouples from action (Semiotic Failure)**
Logic: The MM uses narrative as its central coordinating technology. When inherited symbol systems can no longer synchronize action with reality, coordination requires institutional enforcement rather than emerging naturally. (Rao, MM III, §"Narrative Exhaustion"; legibility-vs-divergence synthesis, matiswiki)
Observable signal: Count of fiction satirizing MM teleology vs. fiction affirming it inverts. Don Quixote (1605): "Quixote behaves impeccably within a dead symbolic system and chaos results." Contemporary: fraction of mainstream cultural production treating state-underwritten progress narratives as ironic rather than sincere. Fires when: `narrative_coherence < 0.25` sustained over >50-yr window.

**Mechanism 4: Fiat Progress narrative fails (Inoperability Threshold)**
Logic: The MM is sustained by Fiat Progress — "an uncontroversial and relatively naive notion of increasing material well-being yoked to fiat idealism, handed down by religious leaders and the monarchs who patronized them." When the narrative can no longer be held "with a straight face," the pull-machine's telos evaporates and DM push forces become visible. (Rao, DM II, §"Fiat Progress"; fiat-progress.md, matiswiki)
Observable signal: `fiat_progress_credibility` drops below 0.30; concurrently `argument_of_progress_adoption` rises above 0.20. Empirical markers in 2020–2025: Covid destroys "good behavior → good outcomes" narrative; generative AI reveals cognitive work is not the irreducible identity anchor the knowledge economy assumed. Fires when: `fiat_progress_credibility < 0.30` AND at least one MM-failure event registers in 25-yr window.

**Mechanism 5: Class-agency saturation — six relationships completed**
Logic: When the weaker party in all six MM class relationships has extracted durable new agency without requiring active enforcement, the machine's structural work is complete; nothing left to optimize toward. (Rao, MM I, §"The Six Relationships"; six-relationships-of-modernity.md, §"The End-States", matiswiki)
Observable signal: All six `class_agency_delta` relations stabilize at ≥ 0.0 without coercive support. Historically completed ~1900–1950 CE in Western polities. Fires when: all six relations reach stable non-negative parity for >25 yr.

---

### DM → LM (Divergence to Liveness, ~2025–2300 CE, speculative)

**ALL DM→LM mechanisms**: [EXTRAP] unless flagged [CANON]. Downstream agents must mark LM simulation steps as high-uncertainty until canon establishes clearer LM structure.

**Mechanism 1: Fiat Progress inoperability + Argument of Progress saturation (DM Complete, LM Required)**
Logic: When even the Argument of Progress (DM's alternative to Fiat Progress) fails to provide orientation — high plurality with low coordination — the DM's pluralist push logic is insufficient. A new attractor becomes necessary. (Rao, DM II, §"Covid + AI as Final Stage") [EXTRAP from canon framing]
Observable signal: `argument_of_progress_adoption` reaches ~0.80+ and discourse quality declines — increasing fragmentation without emergent orientation. Fires when: `pluralism_index` exceeds 3.5 bits AND inter-group mutual intelligibility falls below 0.30.

**Mechanism 2: Plasticity demand exceeds identity-formation capacity (AI strips last anchor)**
Logic: AI automation of cognitive labor strips the last stable identity anchor within MM/DM frame — knowledge work. Required rate of identity change per lifetime (`plasticity_demand`) exceeds what education and socialization can supply. Institutions face design-for-identity-obsolescence problem they cannot solve from within DM logic. (Rao, DM I, §"AI as Final Stage"; divergence-machine.md, matiswiki) [EXTRAP]
Observable signal: `plasticity_demand` index exceeds ~3.5; fraction of workforce in identity-obsolescence transitions > 30% simultaneously; educational institutions decouple explicitly from fixed-skill acquisition. Fires when: `plasticity_demand > 3.5` sustained over >25-yr window.

**Mechanism 3: Generative AI crosses SOC threshold (Shoggoth Threshold)** [CANON — framing; EXTRAP — threshold]
Logic: GenAI systems cross from divergent-non-living to self-organized critical process. The LM's cusp technology is the crossing of the SOC threshold — when AI moves from producing divergent outputs to exhibiting self-organized coordination. (Rao, *Engineering Liveness*, 2026; liveness-machine.md, matiswiki)
Observable signal: `self_organized_criticality_proximity ≥ 0.70` in multiple simultaneous technology stacks; count of AI behaviors classified as *capture-resistant* (refusing instrumental goals) rises above zero and reproduces reliably across systems not trained for it. Fires when: `generative_ai_soc_proximity > 0.70` AND `capture_resistance_index` rising above 0.15.

**Mechanism 4: Rewilding becomes structural — Gramsci Gap activates** [CANON — definition; EXTRAP — threshold]
Logic [CANON]: Liveness "requires entanglement with death." The Gramsci Gap — "the old is dying and the new cannot be born; in this interregnum a great variety of morbid symptoms appear" (Gramsci, *Prison Notebooks*, 1929–35) — is where rewilding becomes civilizationally necessary. (Rao, *Engineering Liveness*, 2026, §"Gramsci Gap and Rewilding"; gramsci-gap.md, matiswiki)
Observable signal: `rewilding_fraction` rises above 0.20 — measurable as fraction of institutional budgets allocated to decommission/decay relative to maintenance/expansion. Gramsci Gap composite signal: `narrative_coherence < 0.15` AND `fiat_progress_credibility < 0.15` AND `capture_resistance_index > 0.15` simultaneously within 25-yr window.

---

## Open questions

The following are explicitly unresolved in the Rao canon and in WMP collaborative discussion. Downstream agents must flag rather than silently resolve these.

**1. What are the DM's characteristic institutions?**
MM had the nation-state, double-entry bookkeeping, division of labor, time-table, illustrated catalogue, celebrity as portable influence. "What are the DM's characteristic institutions? (MM had the nation-state, double-entry bookkeeping, division of labor)" — explicitly open. Simulation implication: DM Day phase institution-nodes cannot be populated by analogy with MM institutions; treat as high-uncertainty. (divergence-machine.md, §"Open Questions", matiswiki; brief.md, §"DM")

**2. What is the LM's motor?**
MM = pull (telos of Progress). DM = push (independent small-scale forces). LM motor = unknown. Candidate: self-organized criticality (emergence from feedback) — "what is the LM's motor? (Self-organization suggests something like emergence from feedback?)" Rao is non-committal and "mildly hostile" to the cybernetics/autopoiesis tradition that would answer this. Simulation implication: LM nodes must have `regime = chaotic-leaning` with motor-mechanism field null. (liveness-machine.md, §"Open Questions"; pull-vs-push-machines.md, §"What's Missing", matiswiki)

**3. What are the LM's class-relation dynamics?**
Rao's six-relationship framework (monarch/oligarchy/technocracy/workers) structures both MM and DM analysis. No equivalent framework exists for LM. Whether the four-class structure persists into LM era is unresolved. (liveness-machine.md, §"Open Questions"; brief.md)

**4. Characteristic pathologies of Dawn, Day, and Dusk phases**
Canonical open question per worldmachines.org/theory. What is a *healthy* Day Machine vs. a pathological one? Are energetic zombie / intelligent ghost / ennervated necromancy specific to MM's Dusk or generalizable? What are failure modes of Dawn phases? Simulation implication: do not assume energetic-zombie/intelligent-ghost/necromancy as generic Dusk signatures. (dawn-day-dusk-machine-typology.md, §"What's Missing"; worldmachines.org/theory, §"Five Open Questions")

**5. Non-Eurocentric machine periodizations**
The framework remains Eurocentric. Lohse raises Majapahit's cosmopolitan maritime empire (~14th c.) as potential proto-MM foreclosed by European colonialism. Rao gestures at India and the Islamic world. Whether MM/DM/LM periodization applies to non-European trajectories is unresolved. Simulation implication: non-European nodes before ~1600 should carry `legibility_coverage` uncertainty multiplier ≥2× and `regime` field treated as low-confidence. (the-world-machines-canon.md, §"What the Canon Doesn't Address"; Lohse, "History Machines in the Margins," Oct 2025, §"Majapahit")

**6. Fractal structure of machines**
Can there be "thin" world machines at only one scale — city-level, industry-level? If yes, the simulator must accommodate sub-civilizational machine instances. If no, machines are strictly civilizational. (world-machines-framework.md, §"What's Missing", matiswiki)

**7. Planetary connectivity as necessary condition**
"May be a necessary/sufficient condition for a WM to be meaningful. Bronze Age tin trade as test case." Simulation implication: nodes with zero planetary-connectivity exposure may not correctly register MM/DM/LM state. Pre-contact Americas: treat as separate machine or as MM-equivalent with local periodization. (world-machines-framework.md, §"Key Properties", matiswiki)

**8. Why does DM have push character — source of push forces unspecified**
"No mechanism specified for what does the pushing in the DM." The transition from pull (MM) to push (DM) is observable but mechanistically unexplained. Simulation implication: DM push forces must be treated as empirically-observed boundary conditions; do not wire causal edges from a "push source" node. (pull-vs-push-machines.md, §"What's Missing", matiswiki)

**9. Does cycle-time acceleration imply a qualitative threshold for the simulator?**
If LM operates on ~300-yr total lifecycle, its Dawn-to-Day transition may be too fast for 25-yr stepping resolution to capture without sub-stepping. (world-machines.md, §"Lifecycle", matiswiki)

**10. What is the role of the Gramsci Gap as a distinct simulator phase?**
The Gramsci Gap should be a distinct phase, not just a transition point. Duration, symptom catalog, and distinguishing markers from both Dusk and Dawn are unspecified. (gramsci-gap.md, matiswiki; Rao, *Engineering Liveness*, Jan 2026, §"Gramsci Gap and Rewilding")

---

## Source index

### Primary — Rao (Contraptions newsletter)

- Rao, V. "The Modernity Machine I." Contraptions, January 26, 2025. — Six relationships; Magna Carta pivot; turn-on bundle. Summary: raw-notes/aneesh/summaries/venkatesh-rao-the-modernity-machine.md
- Rao, V. "The Modernity Machine II." Contraptions, mid-2025. — Legibility and compression; phase-turn evidence. Summary: raw-notes/aneesh/summaries/venkatesh-rao-the-modernity-machine-ii.md
- Rao, V. "The Modernity Machine III." Contraptions, December 23, 2025. — Hidden byproducts; why repair impossible; narrative exhaustion. Summary: raw-notes/aneesh/summaries/venkatesh-rao-the-modernity-machine-iii.md
- Rao, V. "The Divergence Machine I." Contraptions, January 2026. — DM definition; push machine; four-current taxonomy; turn-on threshold. Summary: raw-notes/aneesh/summaries/the-divergence-machine.md
- Rao, V. "The Divergence Machine II." Contraptions, February 22, 2026. — Argument of Progress; Fiat Progress; Spinoza/Leibniz/Hume/Smith genealogy; y=f(x) framework. Summary: raw-notes/aneesh/summaries/venkatesh-rao-the-divergence-machine-ii.md
- Rao, V. "Engineering Liveness." Contraptions, January 31, 2026. — Capture resistance; useless machine; New Nature; Gramsci Gap and rewilding; liveness definition. Summary: raw-notes/aneesh/summaries/engineering-liveness-venkatesh-rao.md
- Rao, V. worldmachines.org/theory. 2025–2026. — Canonical public definition; lifecycle; five open questions; epistemological stance. Summary: raw-notes/aneesh/summaries/worldmachines-org-theory.md

### Primary — Contributors (Contraptions Book Club)

- Velitchkov, I. "Three Engineers of Modernity." Link & Think, February 27, 2026. — Fugger, Wedgwood, Voltaire; four-class version of MM; DM first commits. Summary: raw-notes/aneesh/summaries/three-engineers-of-modernity-velitchkov.md
- Lohse, F. "History Machines in the Margins." Notefields, October 30, 2025. — Distributed machine assembly; Majapahit case study. Summary: raw-notes/aneesh/summaries/history-machines-in-the-margins-lohse.md
- Lohse, F. "Shitty Castles." Notefields, 2026. — Leibniz's monadology as deliberate shitty castle; zombie ideas; paradigm transitions. Summary: raw-notes/aneesh/summaries/shitty-castles.md
- Lohse, F. "The Best of All Possible Worlds." Notefields, 2026. — Energetic zombie analysis; OpenAI hardware pivot as zombie idea. Summary: raw-notes/aneesh/summaries/the-best-of-all-possible-worlds.md
- Atwater, P. "Walking the World Machines." Pioneering Spirit, March 30, 2026. — Cyberpaleo perspective; LM epistemological caution. Summary: raw-notes/aneesh/summaries/walking-the-world-machines-atwater.md

### Secondary — on-disk canon files (matiswiki, last updated 2026-04-09 to 2026-05-05)

- matiswiki/essays/concepts/world-machines.md — Definition; lifecycle table; Gramsci Gap; acceleration
- matiswiki/essays/concepts/world-machines-framework.md — Canonical table; Dawn/Day/Dusk; pull vs. push; what's missing
- matiswiki/essays/concepts/modernity-machine.md — MM optimization; engineers; turn-on/off moving parts; six relationships
- matiswiki/essays/concepts/divergence-machine.md — DM definition; push character; Spinoza first commits; four-current taxonomy; open questions
- matiswiki/essays/concepts/liveness-machine.md — LM definition; cusp technology; epistemological caution; bicameral mind link
- matiswiki/essays/concepts/liveness.md — Formal liveness definition; capture resistance; useless machine; memory/time coupling
- matiswiki/essays/synthesis/the-world-machines-canon.md — Unified map across Rao, Velitchkov, Lohse, Atwater

### Secondary — raw-notes concept and synthesis pages (worldmachines/raw-notes/aneesh/)

- concepts/dawn-day-dusk-machine-typology.md — Phase typology; heretic dynamics; Hume/Smith canonical example
- concepts/gramsci-gap.md — Interregnum phenomenology; rewilding; morbid symptoms
- concepts/six-relationships-of-modernity.md — All six relationships with pivotal events and end-states
- concepts/pull-vs-push-machines.md — Pull/push contrast; grounding conditions; LM motor unknown
- concepts/legibility-as-machine-core.md — Legibility definitions; Fugger/Wedgwood/Voltaire; Scott parallel
- concepts/argument-of-progress.md — Non-stationary progress; Spinoza-Hume-Smith genealogy
- concepts/fiat-progress.md — Fiat Progress as MM narrative; inoperability markers
- concepts/capture-resistance.md — Capture resistance; useless machine; New Nature
- concepts/energy-rate-density.md — Chaisson erg/s/g; modern society ~500k erg/s/g
- synthesis/legibility-vs-divergence-the-civilizational-tradeoff.md — Master tension; byproducts; narrative exhaustion

### Source access gaps (flagged for downstream agents)

Primary Rao essays are available on-disk only as summaries in raw-notes/aneesh/summaries/. Full texts must be web-fetched from contraptions.venkateshrao.com for verbatim quotes. Lohse's "Shitty Castles" and "Best of All Possible Worlds" are accessed via synthesis nodes only. Velitchkov's "Voltaire the Entrepreneur" is referenced in the canon but has no direct on-disk summary. Atwater's full LM theorization is deferred to the 2026–27 Contraptions Book Club cycle.
