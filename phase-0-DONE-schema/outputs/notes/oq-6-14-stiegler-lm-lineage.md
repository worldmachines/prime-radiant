# Open Question §6.14 — Stiegler LM lineage propagation

## Closure status

**Resolved (at the schema-affordance level).** Primary text (Stiegler 1998, *Technics and Time, 1: The Fault of Epimetheus*, ~300pp) not directly accessed, but the three key Stieglerian concepts — *epi-phylogenesis*, *tertiary retention*, *proletarianization* — are tightly and consistently defined across four high-quality secondary sources (the 3am Magazine essay on Stiegler's memory, *Philosophy Now*, the Sam Kinsley reading guide, and the *electronicbookreview.com* "Automation and Loss of Knowledge" piece), with quoted phrasing that converges enough to extract a clean schema-level affordance. The LM-lineage failure mode and its operational expression in the schema can be specified concretely; the remaining residual [EXTRAP] is on the quantitative *threshold* at which proletarianization triggers a lineage break, not on the conceptual mechanism.

## Concepts clarified

### Epi-phylogenesis

A third kind of memory / inheritance distinct from genetic (phylogenetic) inheritance and individual lived (epigenetic) memory. Defined as "a third form of memory … the externalization of memory in technical objects — tools and cultural artifacts — that preserve knowledge from ancestors and transmit it to future generations" (3am Magazine summary of *Technics and Time 1*). Key feature: epi-phylogenesis is transmitted **not by genes and not by direct apprenticeship but by inscribed technical supports** (tools, texts, archives, codebases) that carry organized memory across generations. Quote from the secondary source: "we are defined by a past that we ourselves, as individuals, have not lived; this past is brought to us through culture."

For Prime Radiant: epi-phylogenesis is the substrate of lineage propagation in the LM era. Where MM lineage propagates through guild/apprenticeship + chartered-institution shells (institutional re-internalization), and DM lineage propagates through both institutional shells and codified technical memory, LM lineage propagates **primarily through inscribed technical memory** (models, weights, codebases, protocols, datasets, schemas) with institutional shells thinning or absent.

### Tertiary retention

The class of memory supports that "exist outside the flow of consciousness, yet make consciousness possible" — i.e., the material/technical media that store memory exosomatically. The hierarchy (per *3am* and *Philosophy Now*):
- **Primary retention**: what consciousness holds in the immediate just-past of perception (Husserl).
- **Secondary retention**: recollected memory, linguistically framed.
- **Tertiary retention**: external technical inscription (writing, recording, weights, code) — "the inscription of knowledge in the world."

Stiegler quoted: "tertiary retention always already precedes the constitution of primary and secondary retention" — i.e., we are constituted by inherited tertiary retentions before we can think. Tertiary retentions are the **mechanism** by which epi-phylogenesis works; epi-phylogenesis is the **process** of inheritance, tertiary retention is the **substrate**.

### Proletarianization (as failure mode)

The loss of knowledge / skill / capacity that occurs when the cycle epi-phylogenetic-inheritance → re-internalization → enriched-individuation → contribution-back-to-tertiary-retentions is **broken**. Concretely:
- Sam Kinsley summary: "Stiegler defines the proletariat as those economic actors who are without knowledge because they are without memory: their memory has passed into the machine."
- *electronicbookreview*: "Proletarianization represents 'the loss of knowledge through grammatization.' Tertiary retentions … can be controlled by cultural and digital industries to manipulate primary and secondary retentions. When tertiary retentions replace embodied practice, knowledge atrophies."
- Stiegler's grammatization mechanism: knowledge gets fragmented into discrete "grains" detached from the cognitive continuum of retention-and-protention; once externalized in this grammatized form, the original holders lose access to the continuous skill, and downstream holders inherit only the grains.
- The proletarianization-of-knowledge thesis extends across three waves Stiegler tracks: (1) the worker (manual skill passes into the machine; Marx's case), (2) the consumer (sensibility passes into marketing systems; mid-20th-c case), (3) the knower (cognition and judgment pass into algorithmic systems; current-LM case).

**Failure-of-lineage mechanism** (the load-bearing finding for the schema): in Stieglerian terms, a lineage chain terminates not when the institutional shell dissolves (an MM-DM intuition) but when the **re-internalization loop fails** — when the tertiary retentions that should carry knowledge forward are no longer being taken back up into living individuation by the next generation of practitioners. The technical memory persists (the weights are still on disk, the protocol RFCs are still archived) but no one re-internalizes them as living competence. The lineage is **inscribed-but-dead**.

This is the LM-distinctive failure mode: MM lineages fail through institutional dissolution (Bryant rigidity + crisis); LM lineages can fail while the technical artifact perfectly persists, because the human (or successor-system) capacity to re-internalize it has atrophied.

## Schema implication

Three concrete affordances the schema needs to express LM lineage cleanly:

### 1. `lineage_substrate` field on LineageEdge

Add an enum to every LineageEdge classifying *what carries the lineage*:

```
lineage_substrate: enum {
    institutional,          # MM-dominant: charter + apprenticeship + guild
    technical_memory,       # LM-dominant: code, weights, schemas, archives
    hybrid                  # DM-dominant: charter + codified technical memory
}
```

This makes the MM→DM→LM era-specific lineage-carrier shift visible at the edge level. JSC-Mercantile → JSC-Industrial: `institutional`. JSC-Industrial → JSC-Platform: `hybrid`. JSC-Platform → next-era successor: `technical_memory`.

### 2. `proletarianization_risk` field on Machine (LM-era and late-DM-era cards)

A float `[0, 1]` per Machine card, representing the risk that the lineage carried by this machine's tertiary retentions is no longer being re-internalized by living practitioners. Proxies:

- Ratio of (active practitioners with deep operational mastery) to (operators relying on opaque outputs).
- Degree of grammatization of the practice (continuous skill vs. discrete operationalized steps).
- Whether the system's "explainability"/"interpretability" is degrading toward black-box-without-recovery (distinct from `black_box_depth`, which Latour treats as recoverable on crisis; Stiegler proletarianization is the *irrecoverable* version).

When `proletarianization_risk > θ` and re-internalization mechanism is broken, the lineage terminates — even if the artifact persists. This is the LM lineage failure mode.

### 3. New `succession_type: "proletarianization_terminus"` enum entry

Add to the 8-value `SuccessionType` enum (currently in `01-ontology-machine-substitution-lineage.md` §Vocabularies) a 9th value:

```
proletarianization_terminus  # LM-distinctive: lineage chain ends with the
                             # tertiary-retention substrate intact but
                             # re-internalization broken. Predecessor's
                             # technical artifact persists but no longer
                             # generates living lineage. Distinct from
                             # `vestigial` (which has co-existing living
                             # successor) and `de_alignment_reconfig`
                             # (which has interregnum and convergence).
                             # Test vs. vestigial: is there ANY card,
                             # current or candidate, performing the
                             # function via re-internalized competence?
                             # If no: proletarianization_terminus.
```

This gives the schema a concrete way to mark the Stieglerian LM-end-of-lineage condition without conflating it with MM-era dissolution or DM-era zombie persistence.

### 4. Composition with existing fields

- Composes with Bryant `plasticity`: a `rigid` LM machine with high `proletarianization_risk` is the worst case — cannot adapt structurally AND cannot regenerate competence to operate.
- Composes with DeLanda `coding` (C): proletarianization is *grammatization-induced* coding collapse — the grammar of practice has been broken down into discrete units to the point where C drops below the threshold for living regeneration, even while the formal coding (the on-disk schema) remains intact. This is the LM analog of MM-era `operational_grammar_collapse`.
- Composes with Latour `black_box_depth`: proletarianization is the Stieglerian extension of black-boxing — when the box can no longer be opened on crisis because no one alive has the un-boxed competence. (`black_box_depth = max AND proletarianization_risk = high` is the diagnostic for irrecoverable opacity.)

## Recommended schema patch

Concrete v0.2 deltas to apply:

1. **Add `lineage_substrate: enum {institutional, technical_memory, hybrid}` on LineageEdge.** Required field. Default per era: MM → `institutional`, DM → `hybrid`, LM → `technical_memory`. Era-spanning edges should set explicitly.

2. **Add `proletarianization_risk: float [0, 1]` on Machine.** Optional; default `null` for MM-era machines, computed-or-elicited for DM-late and LM machines. `wave_source = "wave6_stiegler"`. Mark as **[CONFIRMED-via-secondary]** since the conceptual basis is solid in secondary sources but the quantitative proxy will be [EXTRAP] until calibrated.

3. **Extend `SuccessionType` enum with `proletarianization_terminus`.** Document the test-vs-vestigial discriminator as: "Is there ANY card, current or candidate, performing the function via re-internalized competence (not just artifact persistence)? If no: proletarianization_terminus."

4. **Document the composition rules** in `01-ontology-machine-substitution-lineage.md` §"Tensions / deferred decisions" — replace the current `[EXTRAP]` Stiegler-failure-condition bullet with a closure note pointing to this resolution.

5. **Retain [EXTRAP] on the quantitative threshold θ** for `proletarianization_risk` — the conceptual mechanism is closed but the specific calibration (when does risk become terminus?) needs empirical work in Phase 1 and beyond.

**Defer to v0.2** for points 1–3 if MVP day-of pinning is tight; the [EXTRAP] flag on LM lineage chains can stay as a placeholder for the current pinned schema with the resolution note attached as a TODO. But the conceptual work is done — the affordance is well-specified.

## Sources / web fetches attempted

Successful:
- WebSearch: "Stiegler epi-phylogenesis tertiary retention Technics Time Vol 1 Fault Epimetheus definition" — surfaced 9 sources including 3am Magazine, Philosophy Now, Sam Kinsley, and the FOOTPRINT special issue announcement.
- WebSearch: "Stiegler proletarianization loss of knowledge tertiary retention failure mode" — surfaced 8 sources including the c-scp.org review, Radical Philosophy critique, and electronicbookreview.com.
- WebFetch: `https://www.3ammagazine.com/3am/stieglers-memory-tertiary-retention-and-temporal-objects/` — direct definitions of epi-phylogenesis and tertiary retention with quoted phrasing.
- WebFetch: `https://c-scp.org/2011/12/10/bernard-stiegler-for-a-new-critique-of-political-economy` — Stiegler's proletariat definition ("without memory; their memory has passed into the machine") and grammatization mechanism.
- WebFetch: `https://electronicbookreview.com/publications/automation-and-loss-of-knowledge/` — clearest account of LM-era proletarianization-as-skill-lineage-failure: weaver-loom case, retentional-flows-spatialized-into-instructions, three reasons skill lineage fails (speed over depth, information substitution, standardization).

Not attempted (sufficient material from above):
- Internet Archive direct text of *Technics and Time 1* — secondary sources were tight enough that primary-text fetch was not needed for closure at the schema-affordance level.
- Stiegler's Ars Industrialis essays — convergent material already available; would only add quotes.

The Stieglerian conceptual machinery for LM-lineage failure is well-enough specified in the accessed sources to support the recommended schema patch with [CONFIRMED-via-secondary] flags on the mechanism, and a residual [EXTRAP] only on the quantitative threshold for `proletarianization_risk`.
