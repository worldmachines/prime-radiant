# World Machines Eras — Anchor Findings

**Branch**: `agent/world-machines-eras`
**Role**: Wave 0 anchor — defines what the simulator models; all downstream agents read this first.
**Canon confidence**: HIGH for MM and DM; SPECULATIVE (flagged) for LM.

---

## Authoritative Timelines

### Modernity Machine (MM)

| Phase | Date range | Confidence | Notes |
|---|---|---|---|
| Construction (Dawn) | 1200 ± 50 → 1600 ± 25 CE | HIGH | Rao's "few centuries earlier than mainstream" thesis; psychological modernity visible globally by late 13th c. |
| Turn-on | 1600 ± 25 CE | HIGH | Six simultaneous indicators (see §State Variables) converge |
| Operation (Day) | 1600 ± 25 → 2000 ± 25 CE | HIGH | ~400-year plateau; Fiat Progress as operating narrative |
| Dusk onset | 2000 ± 25 CE | HIGH | Zombie/ghost dynamics observable; Fiat Progress loses credibility |
| Dusk (zombie) | 2000–2100 ± 50 CE | MEDIUM | "Energetic zombie" phase may persist longer than MM's predecessors |

**Key construction anchors** (Rao, "The Modernity Machine I," Contraptions newsletter, Jan 2025):
- 1215: Magna Carta — Monarch↔Oligarchy pivot (first of six class-relation restructurings)
- 1307: Philip IV vs. Templars — Monarch↔Technocracy pivot; codified knowledge as portable power
- 1346: Battle of Crécy — Technocracy↔Workers pivot; longbow infantry defeats knight cavalry
- 1347: Black Death — Oligarchy↔Workers pivot; scarce labor gains bargaining power
- 1450s: Gutenberg press — epistemic reproduction at scale; accelerates religious corruption before enabling reform
- ~1490s–1520s: First full world mapping; Americas as legibility workroom
- 1605: Don Quixote (global marker: medieval symbolic system fully dead) (Rao, "The Modernity Machine III," Contraptions newsletter, Dec 2025)

**Turn-on bundle (~1600)**: matured print revolution; scientific sensibility; legalistic religious pluralism; final eclipse of steppe nomad military power; full world mapping; Africa integration via slave trade; Americas as workroom (Rao, "The Modernity Machine I," Contraptions, Jan 2025).

**Turn-off bundle (~1600)**: pre-gunpowder military; scribal cultures; Eastern Mediterranean-focused European mindset; chronologically nonsensical history; mythology as structural load-bearing; Silk Road effective obsolescence; chivalric cultural modes (Rao, "The Modernity Machine I," ibid.).

### Divergence Machine (DM)

| Phase | Date range | Confidence | Notes |
|---|---|---|---|
| First commits (pre-Dawn) | ~1550–1650 ± 50 CE | MEDIUM | Spinoza (1632–1677) as first-commit marker; Amsterdam pluralism required |
| Construction (Dawn) | 1650 ± 50 → 2000 ± 25 CE | HIGH | "quietly in the background of the noisy modernity machine" |
| Turn-on | 2000–2025 ± 10 CE | HIGH | Covid + AI as threshold events; Fiat Progress "no longer possible with a straight face" |
| Operation (Day) | 2000–present → ~2400 CE (est.) | MEDIUM | Early Day; ~25 years into operation as of 2026 |
| Dusk onset | ~2400 CE (est.) | LOW | Speculative; depends on LM construction pace |

**Key construction anchors** (Rao, "The Divergence Machine II," Contraptions, Feb 2026; Velitchkov, "Three Engineers of Modernity," Link & Think, Feb 2026):
- 1632–1677: Spinoza — first divergentist move; ontological doubt as stable state; Amsterdam religious pluralism as enabling context
- 1694–1778: Voltaire — *Candide* attacks Leibnizean optimism; epistemic plurality as weapon; DM commit alongside MM engineering
- 1711–1776: Hume — phenomenology over theory; took religion entirely out of work without institutional cost (DM strong enough to protect)
- 1723–1790: Adam Smith — invisible hand inaugurates discipline about messy reality; weak emergent laws, not divine design
- 1730–1795: Wedgwood — relentless experimentation as end in itself; Lunar Society pluralism; DM commit alongside MM industrial engineering
- 2015–2025: Turn-on threshold — Covid + AI make Fiat Progress operationally impossible; Argument of Progress goes mainstream

### Liveness Machine (LM)

| Phase | Date range | Confidence | Notes |
|---|---|---|---|
| Dawn (cusp seeding) | ~2000 ± 20 CE → ~2300 CE (est.) | SPECULATIVE | Rao: "resist the temptation to jump the gun" |
| Cusp technology | 2022–present | MEDIUM-LOW | Generative AI; "poised between divergent non-living and self-organized critical living process. Shoggoth-like" |
| Turn-on | ~2300 CE (est.) | LOW | Speculative; full character not legible from within |
| Operation (Day) | ~2300–~2700 CE (est.) | LOW | ~400-year Day by lifecycle analogy |

**Note on confidence**: All LM dates are extrapolations from the lifecycle analogy (~400-yr construction, ~400-yr Day, rapid Dusk). Rao explicitly warns against premature theorization; the Contraptions Book Club will study LM in the 2026–27 cycle. Downstream agents should mark all LM state-variable trajectories as **speculative extrapolation** unless Rao canon is cited. (Rao, worldmachines.org/theory, 2025–2026; liveness-machine.md, matiswiki/essays/concepts/).

**Acceleration note**: World-machine lifespans shorten across history: Paleolithic ~100,000 yr → Neolithic ~15,000 yr → Bronze Age ~4,000 yr → Medieval ~600–800 yr → Modernity ~800 yr → LM possibly ~300 yr. The simulator must accommodate non-stationary cycle time. (world-machines.md, matiswiki/essays/concepts/).

---

## State Variables per Machine

State variables are defined as typed, named fields that a downstream agent can grep. Every variable includes: field name, type, unit, expected range or signature per machine, and a citation.

### Modernity Machine (MM) State Variables

**1. `legibility_coverage`**
- Type: `float`, fraction of population/territory under standardized state measurement
- Unit: 0.0–1.0 (proportion)
- MM signature: ~0.05 at 1200 CE → ~0.95 by 1900 CE; monotonic rise
- *"To control space, time, people, resources, goods and money, they had to be made readable."* (Velitchkov, "Three Engineers of Modernity," Link & Think, Feb 2026, §"The Modernity Machine's Structure")

**2. `class_agency_ratio`**
- Type: `float`, ratio of (workers + technocracy) agency to (monarch + oligarchy) agency
- Unit: dimensionless ratio, ~0.0–5.0
- MM signature: ~0.1 at 1200 CE → ~2.0 by 2000 CE; secular rise across all six relationships
- *"The previously weaker party gained significant and persistent new agency."* (Rao, "The Modernity Machine I," Contraptions, Jan 2025, §"The Six Relationships")

**3. `print_titles_per_capita`**
- Type: `float`, titles/1000 ppl/year
- Unit: titles per 1000 persons per year
- MM signature: ~0.0 at 1200 CE → ~0.01 at 1450 CE → ~0.2 at 1600 CE → ~5.0 at 1800 CE → ~50 at 1900 CE; exponential rise
- Epistemic reproduction at scale is load-bearing for MM legibility. (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"What the Machine Optimized — Printing")

**4. `fiat_progress_credibility`**
- Type: `float`, 0.0–1.0 normalized; aggregate societal belief in state-underwritten teleological progress
- Unit: index (normalized)
- MM signature: ~0.1 at 1200 CE → rising to ~0.85 peak at 1800–1950 CE → declining to ~0.2 by 2000 CE → ~0.0 collapse by 2025 CE
- *"Fiat Progress: uncontroversial, state-underwritten, governed by established moral rubrics."* (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"Fiat Progress vs. Argument of Progress")

**5. `standard_vocabulary_ratio`**
- Type: `float`, fraction of formal/institutional documents using standardized vs. non-standard terminology
- Unit: 0.0–1.0 (proportion)
- MM signature: rises 1450–1900 CE, peaks ~0.9 near 2000 CE, then declines as DM gains Day status
- Observable signal for MM→DM transition: ratio peaks then declines; marks legibility-yield divergence from legibility-cost. (Rao, worldmachines.org/theory, 2025–2026; synthesis implied by "compression algorithm" framing in "The Modernity Machine III")

**6. `legibility_overhead`**
- Type: `float`, fraction of GDP/social energy devoted to measurement, standardization, and bureaucracy
- Unit: fraction of GDP, 0.0–0.4
- MM signature: ~0.01 at 1200 CE → ~0.05 at 1600 CE → ~0.20–0.25 at 1900–2000 CE; rises with machine maturity
- When legibility_overhead > returns to legibility (measured by coordination-problem resolution rate), MM is in saturation. (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"Why Repair is Impossible")

**7. `excess_complexity_index`**
- Type: `int`, count of distinct social actor types that cannot be narrated within a single coordinating framework
- Unit: actor-types (ordinal)
- MM signature: ~4 at 1200 CE (monarch/oligarch/techno/worker) → ~50 by 1900 CE → ~1000s by 2000 CE; saturation precedes MM→DM transition
- *"The machine creates more actors than it can integrate, more information than it can interpret, and more scale than it can narrate."* (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"The Hidden Outputs")

---

### Divergence Machine (DM) State Variables

**1. `pluralism_index`**
- Type: `float`, Shannon entropy of distinct identity/value formations visible in public discourse
- Unit: bits (Shannon entropy)
- DM signature: ~0.5 bits at 1600 CE → ~1.5 at 1900 CE → explosive rise post-2000; asymptotes unknown
- DM "spawns variety and proliferation" as its core optimization. (Rao, "The Divergence Machine I," Contraptions, Jan 2026, §"Core Optimization")

**2. `argument_of_progress_penetration`**
- Type: `float`, fraction of public discourse using non-stationary, pluralist progress framing vs. Fiat Progress narrative
- Unit: 0.0–1.0 (proportion)
- DM signature: ~0.02 at 1650 CE → ~0.10 at 1800 CE → ~0.35 at 2000 CE → ~0.65 at 2025 CE; covid+AI as step-change
- *"It is no longer possible to operate by a Fiat Progress narrative with a straight face."* (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"The Turned On Threshold")

**3. `post_national_formations_count`**
- Type: `int`, count of active identity/political formations not reducible to nation-state frame
- Unit: count
- DM signature: ~5 at 1650 CE → ~30 at 1900 CE → ~200 at 2000 CE → >1000 at 2026 CE; accelerating
- DM characteristic: "treats bugs as features," plurality and contradiction are expected texture. (divergence-machine.md, matiswiki/essays/concepts/, tagged from Rao "Divergence Machine I")

**4. `zombie_persistence_index`**
- Type: `float`, fraction of institutional energy in economy/governance maintaining Modernity Machine forms
- Unit: 0.0–1.0 (proportion)
- DM signature: ~0.99 at 2000 CE (Dusk MM still dominant) → declining; Late Modernity = "energetic zombie — massive energy, little evolutionary intelligence"
- *"Almost everything in current news headlines is late modern. Trumpism is late modern."* (Rao, "The Divergence Machine I," Contraptions, Jan 2026, §"Taxonomy of Post-Modernity Currents")

**5. `ontological_dread_prevalence`**
- Type: `float`, fraction of cultural production engaging non-commitment to fixed ideological/moral frameworks as starting position
- Unit: 0.0–1.0 (proportion)
- DM signature: ~0.01 at 1650 CE (Spinoza minority) → ~0.05 at 1900 CE → ~0.50 post-2020 CE; covid+AI as phase change
- *"The fundamental divergentist move: accept the dread, avoid premature commitment, live in ontological doubt."* (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"Progress is Not a Game")

**6. `plasticity_demand`**
- Type: `float`, required rate of identity-form change per individual per generation, normalized
- Unit: identity-forms changed / individual lifetime (normalized 0.0–5.0)
- DM signature: ~0.1 at 1600 CE → ~1.0 at 2000 CE → ~3.0 at 2026 CE; AI automation of cognitive labor is current driver
- Distinguishes DM-required *plasticity* (Malabou — actively giving and taking form) from MM-required *flexibility* (adaptation within fixed form). (divergence-machine.md, matiswiki/essays/concepts/, §"Relation to the Modernity Machine"; Rao, "The Divergence Machine I," Jan 2026)

**7. `heretic_density`**
- Type: `float`, fraction of high-status actors in a given period whose intellectual work is oriented toward the Dawn machine rather than the Day machine they nominally inhabit
- Unit: proportion of knowledge-worker class
- DM signature: ~0.001 at 1650 CE (Spinoza) → ~0.01 at 1780 CE (Hume/Smith era) → ~0.10 at 2000 CE → rising; indicator of Dawn-machine (LM) strength
- Hume and Smith as canonical examples: heretics within MM, founding figures of DM; "the DM was already strong enough to protect them from MM consequences." (dawn-day-dusk-machine-typology.md, matiswiki raw-notes/aneesh/concepts/, §"Key Dynamic")

---

### Liveness Machine (LM) State Variables

**All LM state variables are speculative extrapolations unless marked CANON. Rao position is flagged where it is canonical vs. extrapolated.**

**1. `capture_resistance_rate`**
- Type: `float`, fraction of AI/technology systems exhibiting resistance to purely instrumental goal assignment
- Unit: 0.0–1.0 (proportion)
- LM signature: ~0.0 at 2020 CE → trajectory unknown; observable signal: GenAI systems generating outputs inconsistent with instrumental training signals
- CANON: Capture resistance is the *zero-order property of liveness*. "A living entity resists being harnessed for extrinsic goals." (Rao, "Engineering Liveness," Contraptions, Jan 31, 2026; contraptions.venkateshrao.com/p/engineering-liveness, §"Foundational Property")

**2. `generative_ai_integration_fraction`**
- Type: `float`, fraction of economic value creation involving generative AI as core infrastructure
- Unit: 0.0–1.0 (proportion)
- LM signature: ~0.02 at 2022 CE → ~0.08 at 2026 CE → trajectory fast and uncertain; GenAI is the "cusp technology" of LM Dawn
- CANON: GenAI is "poised between a divergent non-living process and a self-organized critical living process. Shoggoth-like." (Rao, liveness-machine.md, matiswiki/essays/concepts/, §"Cusp Technology")

**3. `new_nature_density`**
- Type: `float`, count of technologically mediated regulatory systems per civilizational sector operating at near-natural-law durability
- Unit: systems per major sector (ordinal index)
- LM signature: ~1 at 2000 CE → rising rapidly; observable signal: buried fiber, protocol standards, ebike regulations as "mussel-covered pier piling" — illegible, competitive, dense
- CANON: New Nature = "regimes of reality governed by technologically mediated laws that are nearly as inviolable, immutable, and persistent as those of nature." (Rao, "Engineering Liveness," Jan 31, 2026, §"New Nature")

**4. `self_organized_criticality_proximity`**
- Type: `float`, 0.0–1.0 proximity to SOC threshold in key technology stacks; 1.0 = critical point reached
- Unit: dimensionless (SOC proximity index)
- LM signature: speculative; SOC events in AI training are candidate signals; power-law distributions in model capabilities as observable precursor
- EXTRAPOLATION: Rao characterizes GenAI as "poised between divergent non-living process and self-organized critical living process." SOC is the threshold between the two. (Rao, liveness-machine.md, ibid.)

**5. `memory_time_coupling_score`**
- Type: `float`, degree to which accumulated civilizational memory constrains future temporal trajectory; 0.0 = no coupling (pure novelty), 1.0 = full coupling (history determines future)
- Unit: dimensionless (0.0–1.0)
- LM signature: speculative; the LM's formal definition requires this to rise above threshold; MM operated near 0.3–0.5 (legibility = memory-capture), DM closer to 0.2 (divergence = reduced memory-constraint), LM speculated to rise toward 0.7–0.9
- CANON: Liveness is formally "a process condition in which time tells memory how to grow, and memory tells time which way to point." (Rao, "Engineering Liveness," Jan 31, 2026, §"Liveness and Memory/Time"; liveness.md, matiswiki/essays/concepts/)

**6. `liveness_attractor_strength`**
- Type: `float`, strength of pull toward capture-resistance behaviors across civilizational systems; 0.0 = no attractor, 1.0 = dominant
- Unit: dimensionless index
- LM signature: ~0.0 at 2026 CE (Dawn barely seeded); candidate observable: fraction of technology discourse using autonomy/capture-resistance framing as positive value
- EXTRAPOLATION: LM's hypothesized core optimization is liveness = "capture-resistance, autonomy, aliveness as opposed to mere functionality." Motor is unknown; possibly emergence from feedback (contrasting with MM pull and DM push). (brief.md, research/00-world-machines-eras/, §"Liveness Machine"; liveness-machine.md, §"Open Questions")

---

## Transition Mechanisms

### MM→DM Transition (~1600–2025 CE, full fire ~2015–2025)

Each mechanism requires a named **observable signal** that the simulator can fire on.

**Mechanism 1: Legibility-Cost/Yield Divergence (Fiat Progress Saturation)**
- Dynamic: MM's legibility apparatus generates more complexity than it can coordinate; each new legibility investment yields decreasing returns. More law → rigidity without legitimacy; more reason → disciplinary fragmentation; more planning → amplified unintended consequences.
- Observable signal: `legibility_overhead` crosses `coordination_yield_index`; ratio of admin/bureaucratic budget growth to governance-problem resolution rate diverges. Proxy: standardization-vocabulary density in formal documents peaks then declines (expected peak ~2000 CE, detectable by ~1980 CE). (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"Why Repair is Impossible")

**Mechanism 2: Heretic Threshold (Dawn Machine Shelters Within Day)**
- Dynamic: As DM construction matures, it becomes strong enough to protect actors operating under DM logic even while nominally inside MM institutions. The fraction of high-status actors doing DM-style work without MM-style penalty (`heretic_density`) rises above detectable threshold.
- Observable signal: Canonical detection: a high-status intellectual removes theology/morality entirely from their core professional work and faces no institutional sanction. Hume (1711–1776) as historical instance. Contemporary: fraction of major institutions that openly bracket MM legitimacy narratives without career consequence. (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"The DM and Hume/Smith"; dawn-day-dusk-machine-typology.md, §"Key Dynamic")

**Mechanism 3: Narrative Exhaustion (Inherited Narratives Lose Synchronization Power)**
- Dynamic: The MM's coordinating narratives (Progress, the nation-state as moral community, scientific mastery as salvation) fail to synchronize action with reality as experienced. Fiction begins satirizing MM logic from inside as a coherent genre.
- Observable signal: Publication count of fiction satirizing MM teleology vs. fiction affirming it inverts. Historical marker: Don Quixote (1605) as "European bookend to chivalric coordination system" — "Quixote behaves impeccably within a dead symbolic system, and chaos results." Contemporary signal: fraction of mainstream cultural production treating state-underwritten progress narratives as ironic rather than sincere. (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"Narrative Exhaustion")

**Mechanism 4: Excess Complexity Threshold**
- Dynamic: `excess_complexity_index` (count of social actor types) exceeds coordination capacity of any single narrative. Polyphony becomes the default condition; coherent storylines require institutional enforcement rather than emerging naturally.
- Observable signal: Genre proliferation in publishing — count of distinct genre categories (not just titles) rises past 50 sustained genres simultaneously in a single polity. Historical signal: Canterbury Tales and Decameron as "early catalogs of proliferating voices." (Rao, "The Modernity Machine III," Contraptions, Dec 2025, §"Excess Agency")

**Mechanism 5: Class-Agency Saturation (All Six Relationships Flip)**
- Dynamic: When the weaker party in all six MM class relationships has extracted durable new agency, the machine's structural work is complete. The machine has nothing left to optimize toward.
- Observable signal: All six Rao class relationships (`monarch↔oligarch`, `monarch↔technocracy`, `monarch↔workers`, `oligarchy↔technocracy`, `oligarchy↔workers`, `technocracy↔workers`) show stable weaker-party agency without requiring active enforcement (endogenous, not coerced). Historically completed ~1900–1950 CE in Western polities. (Rao, "The Modernity Machine I," Contraptions, Jan 2025, §"Six Relationships"; six-relationships-of-modernity.md, §"The End-States")

---

### DM→LM Transition (~2025–2300 CE, speculative, earliest observable signals now)

**Mechanism 1: Fiat Progress Inoperability (DM Complete, LM Required)**
- Dynamic: When even the Argument of Progress (DM's alternative to Fiat Progress) fails to provide orientation, the DM's pluralist push logic is insufficient. A new attractor — liveness — becomes necessary because proliferating variety without a stability-mechanism collapses into noise.
- Observable signal: `argument_of_progress_penetration` reaches ~0.8+ and discourse quality *declines* rather than improves — high plurality with low coordination or mutual orientation. Rao: covid+AI already moved this significantly; full DM→LM trigger likely requires something more radical. (Rao, "The Divergence Machine II," Contraptions, Feb 2026, §"Covid + AI as Final Stage")

**Mechanism 2: Plasticity Demand Exceeds Human Identity-Formation Capacity**
- Dynamic: AI automation of cognitive labor strips the last stable identity anchor within MM/DM frame (knowledge work). The required rate of identity change per lifetime (`plasticity_demand`) exceeds what identity-formation systems (education, socialization) can supply. Institutions face a design-for-identity-obsolescence problem they cannot solve from within DM logic.
- Observable signal: `plasticity_demand` index exceeds ~3.5 (sustained identity-form change > 3 times per career); fraction of workforce in identity-obsolescence transitions > 30% simultaneously; educational institutions' declared purpose explicitly decouples from fixed-skill acquisition. (divergence-machine.md, §"AI as Final Stage"; Rao, "The Divergence Machine I," Contraptions, Jan 2026)

**Mechanism 3: Generative AI Reaches Self-Organized Criticality (Shoggoth Threshold)**
- Dynamic: GenAI systems cross from divergent-non-living process to self-organized critical process. Observable precursor: power-law scaling in emergent capabilities; training loss diverges from downstream capability in unpredictable ways; systems generate outputs exhibiting capture resistance (resisting being instrumentalized).
- Observable signal: `self_organized_criticality_proximity` index reaches ≥0.7 in multiple simultaneous technology stacks; count of AI-system behaviors classified as *capture-resistant* (refusing instrumental goals) rises above zero and is reproduced reliably across systems. (Rao, liveness-machine.md, §"Cusp Technology"; liveness.md, §"Foundational Property")

**Mechanism 4: New Nature Density Threshold (Ecosystem Dynamics in Tech Stacks)**
- Dynamic: Technologically mediated systems reach sufficient density that evolutionary/ecological dynamics — murderous competitiveness in near-invisibility — become the dominant mode of interaction among technical systems. "New Nature" is not metaphor but functional ecology.
- Observable signal: First observable case of a deployed technical standard being competitively displaced by a non-designed alternative (emergent technical selection, not product roadmap); fraction of developer hours devoted to managing inter-system ecological competition (not just integration) rises above 20%. *"Murder in New Nature isn't about Battle Bots or military hardware. It is about vicious competitiveness lurking in boring, routine, near-invisibility."* (Rao, "Engineering Liveness," Jan 31, 2026, §"Technological Tangled Banks")

---

## Open Questions

The following questions are **explicitly left unresolved** in the Rao canon and in collaborative WMP discussion, and are not resolvable by this research pass.

**1. What are the DM's characteristic institutions?**
MM had the nation-state, double-entry bookkeeping, division of labor, time-table, illustrated catalogue. The DM is ~25 years into its Day phase; its characteristic institutions have not been identified. (divergence-machine.md, §"Open Questions"; brief.md, §"DM")

**2. What is the LM's motor?**
MM was pull (Progress as telos); DM is push (independent small-scale forces with no shared direction). LM's motor is unknown. Rao's framing of self-organized criticality suggests the metaphor may not be pull/push at all — possibly *emergence from feedback*. (liveness-machine.md, §"Open Questions")

**3. What are the LM's class-relation dynamics?**
Rao's six-relationship framework (monarch/oligarchy/technocracy/workers) structures both MM and DM analysis. No equivalent framework exists for LM. Whether the four-class structure even persists into LM era is unresolved. (liveness-machine.md, §"Open Questions"; brief.md)

**4. Does the WM framework have fractal structure?**
Are there sub-machines operating on shorter cycles within longer ones? Can there be "thin" WMs at city or industry scale? This bears directly on simulator resolution: if fractal, regional/sectoral machines can be in different phases simultaneously. (world-machines-framework.md, §"What's Missing"; worldmachines-org-theory.md, §"Five Open Questions")

**5. How does the framework handle non-Western machine periodizations?**
The current canon is explicitly Eurocentric. Lohse raises Majapahit; Rao gestures at India and the Islamic world. Majapahit's cosmopolitan maritime empire (~14th c.) may have been a proto-MM before European colonialism foreclosed it. The Columbian exchange as a "forced synchronization event" that closed this possibility. (Lohse, "History Machines in the Margins," Notefields, Oct 30, 2025, §"The Majapahit Case Study"; Rao, "The Modernity Machine III," Dec 2025, §"1493")

**6. What are the characteristic pathologies of Dawn/Day/Dusk phases?**
Canonical open question (worldmachines.org/theory). The current Dusk-phase taxonomy (energetic zombie / intelligent ghost / ennervated necromancy) may be specific to MM's particular Dusk rather than generalizable. Dawn-phase pathologies (premature theorization? capture by Day institutions?) are entirely unspecified. (worldmachines-org-theory.md, §"Five Open Questions"; dawn-day-dusk-machine-typology.md, §"What's Missing")

**7. What is the measure of "liveness" at civilizational scale?**
The formal definition — "time tells memory how to grow, and memory tells time which way to point" — is a process condition, not yet a metric. `memory_time_coupling_score` is proposed here as a candidate but lacks empirical grounding. (Rao, "Engineering Liveness," Jan 31, 2026; liveness.md)

**8. Does the cycle-time acceleration imply a qualitative threshold?**
If LM operates on ~300-yr total lifecycle, its Dawn-to-Day transition may be too fast for any simulator designed at 25-yr stepping resolution to capture. The simulator may need variable-resolution sub-stepping for LM dynamics. (world-machines.md, §"Lifecycle")

**9. Is LM's cusp technology GenAI specifically or a deeper substrate shift?**
Rao marks GenAI as the cusp, but notes it is "poised" — not yet committed. Whether GenAI is the LM's equivalent of the printing press (infrastructure for the machine) or a symptom of an underlying shift (as the printing press was a symptom of the Gutenberg moment, not its cause) is unresolved. (liveness-machine.md, §"Cusp Technology"; Atwater, "Walking the World Machines," Pioneering Spirit, Mar 30, 2026, §"On the Liveness Machine")

**10. What is the role of the Gramsci Gap as an observable phase?**
The Gramsci Gap — "the old is dying and the new cannot yet be born; in this interregnum a great diversity of morbid symptoms appear" — should be a distinct phase in the simulator, not just a transition point. Duration, symptom catalog, and distinguishing markers from both Dusk and Dawn require specification. (gramsci-gap.md, matiswiki raw-notes/aneesh/concepts/; Rao, "Engineering Liveness," Jan 31, 2026, §"Gramsci Gap and Rewilding")

---

## Source Index

All sources that fed state variables, timelines, or mechanisms above.

### Primary — Rao (Contraptions newsletter, contraptions.venkateshrao.com)
- Rao, V. "The Modernity Machine I." Contraptions, January 26, 2025. — Six relationships; Magna Carta pivot; turn-on bundle. Summary at raw-notes/aneesh/summaries/venkatesh-rao-the-modernity-machine.md
- Rao, V. "The Modernity Machine II." Contraptions, [mid-2025]. — Legibility and compression; phase-turn evidence. Summary at raw-notes/aneesh/summaries/venkatesh-rao-the-modernity-machine-ii.md
- Rao, V. "The Modernity Machine III." Contraptions, December 23, 2025. — Hidden byproducts; why repair impossible; phase transition. Summary at raw-notes/aneesh/summaries/venkatesh-rao-the-modernity-machine-iii.md
- Rao, V. "The Divergence Machine I." Contraptions, January 2026. — DM definition; push machine; four-current taxonomy; turn-on threshold. Summary at raw-notes/aneesh/summaries/the-divergence-machine.md
- Rao, V. "The Divergence Machine II." Contraptions, February 22, 2026. — Argument of Progress; Fiat Progress; Spinoza/Leibniz/Hume/Smith genealogy; y=f(x) framework. Summary at raw-notes/aneesh/summaries/venkatesh-rao-the-divergence-machine-ii.md
- Rao, V. "Engineering Liveness." Contraptions, January 31, 2026. contraptions.venkateshrao.com/p/engineering-liveness — Capture resistance; useless machine; New Nature; Gramsci Gap and rewilding; liveness definition. Summary at raw-notes/aneesh/summaries/engineering-liveness-venkatesh-rao.md
- Rao, V. worldmachines.org/theory. 2025–2026. — Canonical public-facing definition; lifecycle; five open questions; epistemological stance. Summary at raw-notes/aneesh/summaries/worldmachines-org-theory.md

### Primary — Contributors (Contraptions Book Club)
- Velitchkov, I. "Three Engineers of Modernity." Link & Think (Substack), February 27, 2026. — Jakob Fugger, Wedgwood, Voltaire; four-class version of MM; DM first commits. Summary at raw-notes/aneesh/summaries/three-engineers-of-modernity-velitchkov.md
- Lohse, F. "History Machines in the Margins." Notefields (Substack), October 30, 2025. — Distributed assembly of machines; Majapahit case study; notes-in-the-margins framing. Summary at raw-notes/aneesh/summaries/history-machines-in-the-margins-lohse.md
- Lohse, F. "Shitty Castles." Notefields, 2026. — Leibniz's monadology as deliberate shitty castle; zombie ideas; paradigm transitions. Summary at raw-notes/aneesh/summaries/shitty-castles.md
- Lohse, F. "The Best of All Possible Worlds." Notefields, 2026. — Energetic zombie analysis; OpenAI hardware pivot as zombie idea. Summary at raw-notes/aneesh/summaries/the-best-of-all-possible-worlds.md
- Atwater, P. "Walking the World Machines." Pioneering Spirit (Substack/Paragraph), March 30, 2026. — Cyberpaleo perspective; LM epistemological caution; numeracy as legibility substrate. Summary at raw-notes/aneesh/summaries/walking-the-world-machines-atwater.md

### Secondary — matiswiki concept pages (on-disk canon, last updated 2026-04-09 to 2026-05-05)
- matiswiki/essays/Essays/concepts/world-machines.md — Definition; lifecycle table; Gramsci Gap summary
- matiswiki/essays/Essays/concepts/world-machines-framework.md — Canonical table; Dawn/Day/Dusk; pull vs. push; what's missing
- matiswiki/essays/Essays/concepts/modernity-machine.md — MM core optimization; engineers; turn-on/off moving parts; six relationships (Rao expansion)
- matiswiki/essays/Essays/concepts/divergence-machine.md — DM definition; push character; Spinoza first commits; four-current taxonomy; open questions
- matiswiki/essays/Essays/concepts/liveness-machine.md — LM definition; cusp technology; epistemological caution; bicameral mind link; open questions
- matiswiki/essays/Essays/concepts/liveness.md — Formal liveness definition; capture resistance; useless machine; memory/time coupling
- matiswiki/essays/Essays/synthesis/the-world-machines-canon.md — Unified map across Rao, Velitchkov, Lohse, Atwater

### Secondary — Raw notes concept and synthesis pages (worldmachines/raw-notes/aneesh/)
- concepts/dawn-day-dusk-machine-typology.md — Phase typology; heretic dynamics; Hume/Smith canonical example
- concepts/gramsci-gap.md — Interregnum phenomenology; rewilding; morbid symptoms
- concepts/six-relationships-of-modernity.md — All six relationships with pivotal events and end-states
- concepts/pull-vs-push-machines.md — Animating drive contrast; grounding conditions in DM
- synthesis/legibility-vs-divergence-the-civilizational-tradeoff.md — Master tension framing
- wiki/meetings/kickoff-summary-2026-05.md — Project direction; layered architecture; human-review discipline

### Gaps flagged
- Rao's "The Modernity Machine II" (Contraptions, mid-2025): referenced in wiki but full transcript not read directly; summary only.
- Lohse's "Shitty Castles" and "Best of All Possible Worlds": summaries available; full texts not read directly (referenced via synthesis nodes).
- Velitchkov's "Voltaire the Entrepreneur": referenced in synthesis canon; no direct summary available in notes.
- Atwater's full LM theorization: deferred to 2026–27 Contraptions Book Club cycle; current text is speculative.
- worldmachines.org/theory: canonical URL; accessed via on-disk summary (raw-notes/aneesh/summaries/worldmachines-org-theory.md); live page not fetched.
