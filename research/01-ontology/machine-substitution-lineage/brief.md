# Brief — Machine-Substitution Lineage Mechanism

**Wave**: 6 (post-reframe). **Category**: 01-ontology. **Status**: open.

## Why this brief exists

`RESEARCH_AUDIT_BRIEF.md` §3 introduces a discrimination rule for when two phase-snapshots belong to the **same Machine** vs. when one is a **distinct successor Machine** linked by lineage. Quoting §3.3:

> Same Machine across snapshots **if and only if** the typed schema fields (input/output categories, substrate set, machine_type, coupling typology) remain identifiable through human reading across the entire trajectory. Once the structural typing breaks, spawn a new card with a lineage link.

The worked example (§3.4) is the joint-stock company as three distinct cards: **JSC-Mercantile (1602–1850)** → succeeded-by **JSC-Industrial (1850–1980)** → succeeded-by **JSC-Platform (1980–present)**. Each is a single card with multiple phase-snapshots; the three are linked by `identity_lineage_id` and `succession_type ∈ {evolution | substitution | adaptation | hostile_takeover}` on the lineage edge.

This mechanism is **load-bearing** because cross-era prediction (the project's actual goal per `WHAT_THIS_IS.md`) requires the model to learn TWO distinct succession modes:
- **Within-card phase succession** — quantitative snapshot evolution under stable typology
- **Cross-card lineage succession** — structural typology breaks that spawn a new card with shared identity

These are different prediction modes. The existing corpus covers within-card evolution moderately well (Bryant `plasticity`, Geels `transition_pathway`, Perez `tep_phase`). The cross-card lineage mechanism is **largely absent** from the 23 merged findings.

This brief formalizes the lineage mechanism with research grounding sufficient to pin it into the schema.

## What you're producing

1. **Discrimination rule formalization.** Refine §3.3's rule into operational form:
   - What counts as "structural typing breaks"? Enumerate canonical typology-break patterns. Candidates: substrate addition (corporeal → corporeal + cognitive); substrate replacement (corporeal → incorporeal); input-set expansion (state-charter capital → equity-exchange capital); input-set replacement (manual labor → cognitive labor); output category replacement (geopolitical projection → data extraction); coupling typology shift (asymmetric monopoly → network-effect platform).
   - For each typology-break pattern, ≥1 worked historical example.
   - Where the rule is ambiguous, document the ambiguity rather than papering over it.

2. **`succession_type` enum.** Refine the proposed `{evolution | substitution | adaptation | hostile_takeover}` set:
   - Define each operationally with ≥1 worked historical example.
   - Distinguishing test between adjacent members (e.g., `evolution` vs. `adaptation`; `substitution` vs. `hostile_takeover`).
   - Recommend additions, collapses, or renames; do not preserve the proposed set out of deference.
   - Likely additions to consider: `branching` (one Machine spawns multiple successors); `merger` (two Machines fuse into one successor); `vestigial` (predecessor survives as zombie while successor takes function); `crypto-continuation` (successor denies lineage but is genealogically continuous).

3. **5+ worked lineage chains across MM/DM (and into LM where canonical).** Required examples (use these AT LEAST; add more if useful):
   - **Joint-stock company** (Mercantile 1602 → Industrial 1850 → Platform 1980)
   - **University** (medieval scholastic → MM research university → DM credentialing-platform → LM ???)
   - **Central bank / monetary authority** (Amsterdam Wisselbank 1609 → Bank of England 1694 → Federal Reserve 1913 → digital-currency-issuer 2026 [EXTRAP])
   - **Military force** (mercenary company → standing professional army → national-conscript mass army → drone-and-cyber complex)
   - **Information substrate** (print press → newspaper → broadcast TV → social platform → generative-AI content layer)

   For each chain: list the cards in succession, fill the lineage edges with `succession_type`, identify the typology-break pattern that triggered each transition, and explain WHY this is one identity (with shared lineage) rather than multiple unrelated Machines.

4. **`identity_lineage_id` semantics.** How do lineage IDs work?
   - Are they cluster-IDs (all cards in a chain share one) or chain-IDs (each card points to its immediate predecessor)?
   - Tree vs. DAG? Can a card have multiple predecessors (merger)? Multiple successors (branching)?
   - How do lineage IDs interact with cross-era couplings (from the sibling cross-era-coupling-typology brief)? A successor card almost always has an `adapted_inheritance` cross-era coupling to its predecessor; how do these representations compose without redundancy?

5. **Failure modes — when apparent lineage is actually two unrelated Machines.** Some surface-level continuities are misleading. The "Federal Reserve" name persists 1913–present but the institution underwent at least 3 typology breaks (gold standard era; Bretton Woods era; post-1971 fiat era). The "university" survived through the Industrial Revolution but is it the same Machine? When does shared name / shared building / shared legal entity mislead a naive analyst? Provide 3+ cautionary examples and the test for distinguishing real lineage from coincidental continuity.

6. **Cross-era lineage handling.** How does a Machine seeded in MM persist into DM and possibly into LM? Through which `succession_type` sequences? Joint-stock company is the canonical example — what does it look like as a card-chain when the trajectory crosses ~2 era boundaries (MM-Day → MM-Dusk + DM-Dawn → DM-Day)? Does each era boundary force a typology break, or can a single card span multiple eras?

7. **Hookup to existing findings.** Explicitly reference:
   - Bryant `plasticity ∈ {rigid, plastic}` — is plasticity the within-card stability and rigidity the trigger for lineage break? Or both?
   - DeLanda `(territorialization, coding)` mutations — when does decoding break identity?
   - Geels `transition_pathway` (transformation / reconfiguration / technological_substitution / de_alignment_re_alignment) — which of these implies within-card vs. cross-card succession?
   - Perez `tep_phase` and `tep_paradigm` — does a paradigm-shift mean a typology break?
   - Latour `translation_event` and `purification_index` — does sustained high purification stabilize identity within a card vs. trigger lineage break?

## Output structure (follow exactly)

```
## 1. Discrimination rule — operational formalization
   [refined rule, typology-break patterns with worked examples, ambiguity cases]

## 2. succession_type enum — validated set
   [each member with definition + worked example + distinguishing test;
    recommended additions/collapses/renames]

## 3. Worked lineage chains
   [≥5 chains (JSC, University, Central Bank, Military, Information substrate);
    each chain a full card-list with succession_type per edge and typology-break rationale]

## 4. identity_lineage_id semantics
   [cluster vs chain; tree vs DAG; mergers and branchings; composition with cross-era couplings]

## 5. Failure modes — coincidental continuity vs real lineage
   [3+ cautionary examples; distinguishing tests]

## 6. Cross-era lineage trajectories
   [how MM-seeded Machines persist into DM/LM; era-boundary handling;
    JSC across MM→DM as the canonical worked example]

## 7. Composition with existing findings
   [Bryant plasticity, DeLanda T/C, Geels pathway, Perez paradigm, Latour translation]

## 8. Failure modes and open questions
   [where the lineage mechanism is fragile or under-determined]

## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 3500 words. Hard ceiling 4200.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` (the reframe; §3 is the discrimination rule you're formalizing, §3.4 is the JSC worked example)
- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` (project framing)
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` (Wave 0 — transition mechanisms)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` (Bryant `plasticity`)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` (territorialization-decoding as typology-break mechanism)
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` (`transition_pathway` enum)
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` (`tep_phase` and `tep_paradigm`)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md` (`translation_event`, `purification_index`)
- `/Users/aneeshsathe/Code/prime-radiant/research/SYNTHESIS.md` (current schema baseline)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/modernity-machine.md` (MM "Engineers" — Velitchkov's three-engineers framing)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/divergence-machine.md` (Hume/Smith as DM heretics inside MM — relevant to crypto-continuation)

**Delegate via sub-subagent:**

- **Personal identity philosophy** — Parfit *Reasons and Persons* Pt 3, Hume on personal identity, Locke on the prince and the cobbler. The lineage-vs-substitution discrimination is a personal-identity problem at the Machine scale. Sub-subagent: read SEP entries + canonical chapter summaries; produce 1200-word notes file on the four-dimensionalist / psychological-continuity / closest-continuer accounts and which best fits Machine lineage.
- **Stiegler tertiary retention** — *Technics and Time* trilogy. Lineage as inscribed technical memory. Sub-subagent: web-search for accessible secondary summaries (Stiegler is dense); 1000-word notes.
- **Joint-stock company history** — Micklethwait & Wooldridge *The Company* (2003); Wikipedia "history of joint-stock companies" + East India Company materials. Sub-subagent: produces 1200-word notes chronicling the 1602 → 1850 → 1980 typology breaks with primary-source dates.
- **University history** — Verger / Charle / Wieruszowski on medieval university; Clark Kerr *Uses of the University* on MM research university; Christensen on DM credentialing-platform. Sub-subagent: 1200-word notes.

**Web search aggressively** for: Stewart Brand's "pace layering" applied to institutional identity, anything on "ship of Theseus institutions", JSC-history blog posts, central-banking-historiography articles. Do not write "sparingly" — use WebFetch/WebSearch.

## Constraints

- **No runnable code.** Markdown tables + adjacency-list prose.
- **Do not modify any other brief or finding.**
- **Cite inline** as `(author, work, year, page/section)`.
- **Use canonical Wave 0 state variable names.**
- **Mark LM claims with [CANON] / [EXTRAP]** flags inline per Wave 0 convention.

## Acceptance

Supervisor §3.5 gate applies. Structure (8 sections + source index), operational handles (formalized discrimination rule + `succession_type` enum + `identity_lineage_id` semantics), worked examples (5+ lineage chains, 3+ failure-mode examples), world-machines lens (cross-era lineage handled explicitly), no slop.
