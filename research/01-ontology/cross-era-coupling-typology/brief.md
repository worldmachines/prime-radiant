# Brief — Cross-Era Coupling Typology

**Wave**: 6 (post-reframe). **Category**: 01-ontology. **Status**: open.

## Why this brief exists

`RESEARCH_AUDIT_BRIEF.md` §2 introduces a 5-element typology for couplings that span world-machine eras:

- `zombie_dependency` — newer Machine relies on a Machine that no longer reproduces its conditions
- `adapted_inheritance` — older Machine modified to serve in newer era
- `hostile_inheritance` — older Machine actively opposes newer era's logic
- `parasitic_extraction` — newer Machine extracts from older Machine without sustaining it
- `substrate_provision` — older Machine provides infrastructure the newer Machine takes for granted

This typology is **asserted but not research-grounded**. The existing Bryant Path typology (corporeal / technological / semiotic / energetic) handles within-era machine-to-machine relations. Castells `Flow` sub-class handles DM-internal informational flows. Nothing in the 23 merged findings explicitly enumerates cross-era couplings as a typed first-class concept.

Additionally, `RESEARCH_AUDIT_BRIEF.md` §5 introduces "substrate jump" as a missing cross-era transition pathway type that Geels's 4-pathway MLP enum doesn't cover (corporeal→incorporeal Machine migrations, e.g., banking branch→banking app).

This is **load-bearing** for the cross-era prediction reframe. Every LM Machine Card must declare its couplings to still-active MM (and DM) machines. Without a validated typology, those declarations will be ad hoc and inconsistent across cards, breaking the training signal.

## What you're producing

1. **Validation of each of the 5 proposed coupling kinds** against canonical sources (Arrighi for `zombie_dependency`; DeLanda for `adapted_inheritance` via territorialization-decoding; Latour for `parasitic_extraction` via translation that betrays; Bryant Path for `substrate_provision`; etc.). For each, provide:
   - One-paragraph definition refined from the proposed text
   - Canonical-source grounding (≥2 sources per kind, with inline citations)
   - ≥1 worked historical example per kind
   - Observable signal that the coupling kind is operative (what an analyst would look for)
   - Distinguishing test vs. nearest other kind (when do you choose `adapted_inheritance` vs. `parasitic_extraction`?)

2. **Extend or refine the enum.** If the 5 kinds are insufficient or overlap, propose changes with explicit rationale. Examples of plausible additions to consider: `mutualistic_coupling` (both sides reinforce), `sublimation_coupling` (newer Machine renders older obsolete without conflict), `inversion_coupling` (newer treats older's bug as feature). Examples of plausible collapses: `parasitic_extraction` and `zombie_dependency` may be variants of one mechanism. Do NOT preserve the proposed list out of deference; recommend the set that survives the validation.

3. **Cross-era pathway type "substrate_jump".** Define when a Machine migration counts as a substrate-jump pathway (extending Geels's 4-pathway enum). Distinguish from `adapted_inheritance` (substrate-jump is structural; adapted_inheritance is functional). ≥3 worked examples (e.g., music industry: vinyl→cassette→CD→streaming; retail banking: branch→ATM→online→app; postal mail→telegraph→email→messaging). Provide the detection criteria for substrate-jump vs. ordinary technological substitution.

4. **Schema fragment** showing how a Machine Card declares cross-era couplings. Should include:
   - `cross_era_couplings: list[CrossEraCoupling]` field
   - `CrossEraCoupling` shape: `{target_card_id, coupling_kind, temporal_window: (year_from, year_to), strength: float, observable_signal: str, confidence: float}`
   - Discrimination rule: when is a coupling intra-era vs cross-era? (Hint: depends on each card's `parent_machine` field — if they differ, the coupling is cross-era.)
   - How `cross_era_couplings` relates to the existing `couplings: list[Coupling]` field — additive sub-class or separate field

5. **≥5 worked LM card stubs each with ≥2 cross-era couplings declared.** Each stub should be a candidate LM machine (open-source ecosystems; DAOs; AI labs as machines; generative-art collectives; rewilding projects; mutual-aid networks at scale; decentralized identity protocols; etc.) with explicit cross-era coupling declarations back to MM and/or DM machines. Each coupling must use one of your validated kinds, with rationale.

6. **Hookup to existing findings.** Explicitly cross-reference:
   - Bryant's `Path` typology (`corporeal | technological | semiotic | energetic`) — how does the cross-era coupling typology compose with Path types? (A `substrate_provision` coupling is presumably one of the Path types, just qualified by era-span.)
   - Castells `Flow` sub-class — does Flow extend into cross-era territory?
   - Latour `translation_event` — when a translation crosses an era boundary, which cross-era coupling kind is it?
   - Arrighi's "zombie hegemony" — confirm `zombie_dependency` matches Arrighi's analysis of American hegemony post-2008
   - Geels `transition_pathway` enum + `substrate_jump` proposal

7. **Failure modes / open questions.** Where the typology breaks, is ambiguous, or needs empirical grounding before pinning.

## Output structure (follow exactly)

```
## 1. Coupling typology — validated set
   [for each of the 5 proposed kinds + any additions you recommend: definition,
    grounding, worked example, observable signal, distinguishing test]

## 2. Recommended enum changes
   [add / collapse / rename, with rationale]

## 3. Substrate-jump as a cross-era pathway type
   [definition, distinguishing test vs adapted_inheritance, ≥3 worked examples,
    detection criteria, Geels-enum extension proposal]

## 4. Schema fragment — CrossEraCoupling
   [field shape, discrimination rule, relationship to existing couplings field]

## 5. Worked LM card stubs with cross-era couplings
   [≥5 LM machine stubs, each with ≥2 cross-era couplings declared and justified]

## 6. Composition with existing findings
   [Bryant Path, Castells Flow, Latour translation, Arrighi zombie hegemony,
    Geels transition_pathway]

## 7. Failure modes and open questions
   [where the typology is fragile or under-determined]

## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 3500 words. Hard ceiling 4000.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` (the reframe; §2 is the proposed typology you're validating)
- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` (project framing; cross-era prediction is the actual goal)
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` (Wave 0 anchor; eras + transition mechanisms + the simultaneity property)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` (Path typology; the typology you're extending)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/latour-actor-network/findings.md` (`translation_event`; how mediators couple distant machines)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/delanda-assemblage/findings.md` (`(territorialization, coding)` and assemblage mutations — sources for `adapted_inheritance`)
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md` (4-pathway transition typology; you're extending with substrate_jump)
- `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/chase-dunn-wallerstein-arrighi/findings.md` (zombie hegemony as canonical `zombie_dependency` example)
- `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` (`Flow` sub-class)
- `/Users/aneeshsathe/Code/prime-radiant/research/SYNTHESIS.md` (current schema baseline § 2; you're extending, not replacing)
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/modernity-machine.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/divergence-machine.md`
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/liveness-machine.md`

**Delegate via sub-subagent (long/external):**

- Arrighi *The Long Twentieth Century* (1994) and *Adam Smith in Beijing* (2007) — chapters on zombie hegemony / terminal crisis / financial expansion. If books inaccessible, sub-subagent web-searches for open-access summaries + lectures.
- DeLanda *A Thousand Years of Nonlinear History* — territorialization/deterritorialization mechanisms across eras. If inaccessible, sub-subagent uses Protevi (LSU) lecture notes + Daniel Little blog summaries.
- Stiegler on "tertiary retention" — Bernard Stiegler's *Technics and Time* — for inherited substrate as inscription. Likely needs sub-subagent web search for accessible secondary summaries.

**Web search aggressively** for any of: contemporary writing on "zombie institutions" (Beck), "infrastructural inheritance", "legacy systems as infrastructure", post-Soviet zombie-state literature, Bratton on platforms-as-infrastructure, generic "platform-as-substrate" literature. Use WebFetch/WebSearch — not sparingly.

## Constraints

- **No runnable code.** Schema fragment is markdown with field-name : type : range tables. No `.py` or `.ts`.
- **Do not modify any other brief or finding.** Only write inside your own folder.
- **Cite inline** as `(author, work, year, page/section)`. A claim without an inline citation reads as boilerplate and will fail validation.
- **Use canonical Wave 0 state variable names.** `capture_resistance_index`, `heretic_density`, `zombie_persistence_index`, etc. — not invented variants.
- **Mark LM claims with [CANON] / [EXTRAP]** flags inline per Wave 0 convention.

## Acceptance

Supervisor §3.5 gate applies. Structure (7 sections + source index), operational handles (validated enum + observable signals + distinguishing tests), worked examples (≥3 for substrate-jump, ≥5 LM card stubs with ≥2 cross-era couplings each), factual spot-check, world-machines lens (cross-era is the brief's whole subject), no slop.
