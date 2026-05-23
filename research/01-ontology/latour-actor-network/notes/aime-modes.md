# Notes — Latour, *An Inquiry into Modes of Existence* (AIME) (2013)

Sources: Web search summaries; terenceblake.wordpress.com; installingorder.org; poptheory.org; interpretingnetworks.ch; aimegroup.wordpress.com; combined with training-knowledge baseline on Latour AIME. No local file available. Treat mode descriptions as approximate; primary text not directly accessed.

---

## What AIME Is

*An Inquiry into Modes of Existence* (2013) is Latour's attempt to move *beyond* ANT's critique to a *positive ontology*. Where WHNBM showed what modernity *denies* (the hybrid proliferation), and where Reassembling showed how to *trace* networks without pre-formed categories, AIME asks: *what kinds of beings are actually at stake in modern life, and what are the different truth-conditions for each?*

The central argument: modernity is not simply wrong to distinguish nature from society — it is wrong to use *the wrong distinctions*. The right distinctions are not nature/society but rather the 15 different *modes of existence*, each with its own "felicity conditions" (what counts as getting it right) and "infelicity conditions" (what counts as getting it wrong, i.e., category error).

---

## Felicity / Infelicity Conditions

Each mode of existence has its own criteria for truth-telling, distinct from the others. A "crossing" error is when you apply one mode's criteria to evaluate claims from another:
- Demanding scientific proof from religion (crossing REF into REL) = category error; religion's felicity condition is transformation of beings, not correspondence-to-fact
- Demanding moral justification from law (crossing MOR into LAW) = category error; law's felicity condition is procedural correctness (following established procedures), not moral rightness
- Confusing the market's attachment logic (ATT) with organizational efficiency (ORG) = crossing error

This is Latour's diplomatic project: recognizing each mode's own truth regime rather than letting one mode (science/REF, or politics/POL) colonize all the others.

---

## The 15 Modes — Summary Table

| Abbr | Mode | Domain | Core truth-condition (felicity) | Simulator relevance |
|------|------|---------|--------------------------------|---------------------|
| [REP] | Reproduction | Biological/ecological | Persisting through time by reproducing across the hiatus of each moment | Background condition for all machines; machines must reproduce themselves |
| [MET] | Metamorphosis | Beings of the soul / quasi-subjects | Transformation of souls, affects, psyche through discontinuous jumps | DM's plasticity demand; identity transformation; capture resistance |
| [HAB] | Habit | Practical skill / routines | Reliable bodily/practical repetition without recalling origins | Tacit knowledge in machines; Black-box stability |
| [TEC] | Technology | Artifacts / technical systems | Achievement through detour — bypassing direct action, using delegation to non-humans | First-class; directly maps to machines with `substrate = inanimate` |
| [FIC] | Fiction | Narrative / imagination | Autonomous beings of fiction that "subsist" and act back on readers | Narrative coherence (`narrative_coherence`); not a first-class node but a machine property |
| [REF] | Reference | Science / chains of inscription | Maintaining chains of reference intact across transformations; "correspondence" through aligned transformations | Science as machine type; closely tied to `legibility_coverage` |
| [POL] | Politics | Political circle | Speaking in the name of the collective; the closed circle of representation | First-class; maps to governance machines in Bryant schema |
| [LAW] | Law | Legal order | Following the text as given, independent of moral evaluation | First-class; major MM machine type (legal codes, courts as machines) |
| [REL] | Religion | Religious transformation | Transformation of the near/distant relation; saving beings from corruption | Emergent from machine properties; `fiat_progress_credibility` tied to REL |
| [ATT] | Attachment | Economics / market | Calculating attachments, following passions of interest | First-class; capital flows in Bryant schema; ties to `mm_byproduct_load` |
| [ORG] | Organization | Institutions / management | Getting beings to take on new forms through organizational procedures | First-class; bureaucracy as machine type |
| [MOR] | Morality | Ethical | Following hesitation, the moral "pass" that interrupts normal flow | Emergent; state variable, not a first-class node |
| [PRE] | Prepositions | Meta-mode: "how" of each mode | Marks the modality of an utterance — how to take what follows | Abstract; not directly instantiated in schema |
| [NET] | Network | ANT itself | Tracing associations without stabilizing them prematurely | The graph topology level of the simulator itself |
| [DC] | Double-Click | Pathological mode (bad translation) | Collapses all distinctions — claims direct, unmediated access to truth | The "bad" crossing; MM's characteristic epistemological error |

**Note on [DC]**: Double-Click is Latour's name for the modern epistemological error of claiming unmediated access — as if clicking a link gave you direct reality rather than a chain of mediations. It is the pathological mode that the modern constitution enacts: bypassing all the mediators to claim "we just follow the facts / just follow the science." Identifying DC is what makes the modern constitution visible as an error.

---

## First-Class vs. Emergent for Prime Radiant Simulator

**First-class nodes** (instantiated as Machine Cards with their own id, substrate, throughputs):
- [TEC] Technology — artifact and infrastructure machines (roads, ships, arsenals, printing presses, power grids)
- [POL] Politics — governance machines (state, parliament, monarch, party)
- [LAW] Law — legal machines (courts, codes, property registries, treaty systems)
- [ATT] Attachment/Economics — market machines (banks, exchange systems, capital flows)
- [ORG] Organization — bureaucratic machines (ministries, universities, guilds, firms)

**Emergent properties** (encoded as state variables on machines, not separate nodes):
- [FIC] Fiction → `narrative_coherence` (Wave 0 state variable); emerges from the population of machines
- [REL] Religion → `fiat_progress_credibility` (Wave 0) + proposed `purification_index` (see findings.md); religion is a *property of* a polity or era, not a stand-alone node unless specifically modeling a religious institution
- [MOR] Morality → `ontological_doubt_prevalence` (Wave 0 DM variable); emergent from agent density
- [MET] Metamorphosis → `plasticity_demand` (Wave 0 DM) + `capture_resistance_index` (Wave 0 LM)
- [HAB] Habit → `black_box_depth` field (proposed addition); tacit knowledge as machine internals

**Special/meta modes** (not instantiated in schema):
- [REP] Reproduction → background condition on all machines (they must reproduce to persist); operationalized via `machine_lifespan` and temporal_rate
- [REF] Reference → partially captured by `legibility_coverage`; scientific knowledge as a machine sub-type of TEC
- [NET] Network → the simulator's own graph topology; ANT is the meta-model
- [PRE] Prepositions → abstract; no schema instantiation needed
- [DC] Double-Click → useful as a *pathology detector*: identify when a machine is operating with DC error (claiming unmediated access = MM purification in action)

---

## Relation to MM-as-Modern-Constitution

The modern constitution *crosses* modes systematically:
1. **REF colonizes POL**: Science is supposed to speak for mute nature in political debates — but this crosses reference into politics without acknowledging the crossing. The ozone hole becomes a political fact because science "speaks" for it directly.
2. **MOR colonizes LAW**: Law is supposed to be value-neutral procedure, but moral arguments are smuggled into legal reasoning — again a crossing error. MM's legal machine claims procedural neutrality while encoding specific social values.
3. **ORG colonizes ATT**: Economic organizations claim to be following "rational market logic" while actually expressing organizational imperatives (quarterly reporting rhythms, shareholder primacy as organizational norm, not market truth-condition).

These three crossings are Latour's concrete examples of purification operations — and they map directly onto the three MM purification mechanisms in findings.md.

---

## Source Quality
No direct access to AIME text or modesofexistence.org (cert errors). Summary based on: terenceblake.wordpress.com partial content, installingorder.org blog, aimegroup.wordpress.com, interpretingnetworks.ch (cert error, no content), web search summaries, and training-knowledge baseline on Latour. Mode list treated as HIGH CONFIDENCE (well-attested in secondary literature); felicity condition descriptions treated as MEDIUM CONFIDENCE (approximate). Flag with [EXTRAP from secondary sources] in findings.md.
