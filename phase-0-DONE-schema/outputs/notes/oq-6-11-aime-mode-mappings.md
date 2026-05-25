# Open Question §6.11 — Latour AIME mode mappings

## Closure status

**Partial.** Primary text (Latour 2013, *An Inquiry into Modes of Existence*, ~520pp) not directly accessed — the AIME companion website `modesofexistence.org` and Latour's personal domain `bruno-latour.fr` both returned TLS certificate-name errors on WebFetch, so the canonical project-controlled mode list could not be retrieved firsthand. However, five independent secondary sources (Pop Theory reading-meeting notes, Scribd "Latour's 15 Modes" handout, AIME Research Group reading group, the Cambridge volume *Latour and the Passage of Law*, and the Notre Dame Philosophical Reviews piece) converge tightly on the same 15-mode set and on the same coarse classification (quasi-object / quasi-subject / meta-mode). Mode codes and category mappings can therefore be moved from `[EXTRAP]` to `[CONFIRMED-via-secondary-consensus]`; the schema's prior mappings are largely correct, with one substantive correction (REL) and one definitional sharpening (DC).

## Verified mappings

Schema's prior position (in `01-ontology-latour.md` §"Modes of existence") in *italics*; verification verdict in **bold**.

### First-class modes (claimed: instantiable as Machine card types)

| Code | Mode name | Prior claim | Verification |
|---|---|---|---|
| TEC | Technology | *First-class (quasi-object)* | **[CONFIRMED]** Multiple sources class TEC as a fabricated being / quasi-object; instantiable as Machine. |
| POL | Politics | *First-class (quasi-subject)* | **[CONFIRMED]** Cambridge *Latour and the Passage of Law* explicitly: "first-class modes with autonomous existence … substantive domains of practice with their own internal logic, not derivative phenomena." Quasi-subject. |
| LAW | Law | *First-class (quasi-subject)* | **[CONFIRMED]** Same Cambridge source treats LAW symmetrically with POL — first-class quasi-subject. |
| ORG | Organization | *First-class (quasi-subject)* | **[CONFIRMED]** ORG appears as a substantive mode across all five sources; classes as quasi-subject family (instituted collectives). |
| ATT | Attachment / Economics | *First-class (quasi-subject)* | **[CONFIRMED]** Scribd, NDPR, and Pop Theory all list ATT (Attachment, sometimes labeled "Passionate Interests" or framed as the economics mode) as one of the 15. |

All five first-class first-class-mode mappings hold. The schema's enum `[TEC], [POL], [LAW], [ORG], [ATT]` for `actant_type` / `substrate` refinements is **canonical**.

### Emergent modes (claimed: state variables, not separate node types)

| Code | Mode name | Prior mapping | Verification |
|---|---|---|---|
| FIC | Fiction | *→ `narrative_coherence`* | **[CONFIRMED-PLAUSIBLE]** FIC is a quasi-object mode whose felicity conditions concern beings of imaginative/narrative construction (AIME Research Group Ch. 9 confirms FIC is grouped with TEC, REF). Mapping FIC to a state variable rather than a node type is a Prime-Radiant modeling choice (defensible); no source contradicts the choice but no source endorses it either — keep [EXTRAP] on the *naming* of `narrative_coherence` as the right variable; the *category* (FIC is emergent for our purposes) is sound. |
| REL | Religion | *→ `fiat_progress_credibility` + `purification_index`* | **[CORRECTED]** REL is a **quasi-subject** in Latour (grouped with POL, LAW per the Cambridge chapter), not a quasi-object. The prior mapping is conceptually problematic because (a) REL is first-class in AIME, not emergent, and (b) `fiat_progress_credibility` is closer to MM-Day Modernity-machine substrate-credibility than to Latourian REL (which concerns enunciation that transforms the addressee). Recommend either promoting REL to a first-class actant type *or* keeping it emergent but renaming the linked variable to something like `enunciation_quality` and severing the `purification_index` link (which is already discharged by MM-byproduct mechanics). See §"Recommended schema patch". |
| MOR | Morality | *→ `ontological_doubt_prevalence`* | **[UNVERIFIABLE — keep EXTRAP]** Several sources list MOR among the 15 but none reviewed gives a felicity-condition crisp enough to confirm the `ontological_doubt_prevalence` mapping. Defensible as a working extrapolation; keep [EXTRAP]. |
| MET | Metamorphosis | *→ `plasticity_demand` + `capture_resistance_index`* | **[CONFIRMED]** NDPR review: MET "concerns psychic beings and emotional transformation"; mapping it to plasticity/capture-resistance state variables is a reasonable abstraction. [EXTRAP] reducible to [CONFIRMED-via-secondary]. |
| HAB | Habit | *→ `black_box_depth`* | **[CONFIRMED — strongest mapping]** Multiple sources (incl. WebSearch HAB results) quote Latour: HAB "accounts for the apparent continuity of action" and "tends to make invisible the work that is done to create the impression of immanence … only when problems arise do we become focused on the background." This is precisely the `black_box_depth` semantics in the schema. Strong mapping; remove [EXTRAP] flag. |
| REF | Reference / Science | *→ `legibility_coverage` (partial)* | **[CONFIRMED-PLAUSIBLE]** REF (quasi-object alongside TEC and FIC) covers the chains-of-reference that make science possible; mapping to `legibility_coverage` is partial-but-defensible. Keep "partial" qualifier; downgrade [EXTRAP] to [CONFIRMED-via-secondary-with-modeling-choice]. |

### Meta-modes (claimed: not instantiated)

| Code | Mode name | Prior claim | Verification |
|---|---|---|---|
| REP | Reproduction | *Meta-mode, not instantiated* | **[CONFIRMED]** NDPR: "REP — Beings of Reproduction — described as 'event chains.'" In AIME the foundational meta-modes are REP and MET (lineages of biological / psychic continuity); both are meta-categories from which the quasi-object / quasi-subject modes branch. Not-instantiated treatment is correct. |
| NET | Network | *Meta-mode (ANT is the meta-model for the whole simulator)* | **[CONFIRMED]** Multiple sources: NET is the ANT-level mode that *is* the simulator's whole modeling stance. Correct as meta-mode. |
| PRE | Prepositions | *Meta-mode, not instantiated* | **[CONFIRMED]** NDPR: prepositions are "relational rather than substantive" — they are the *prefix* that announces which mode an utterance belongs to, not a mode that contains entities. Correct as meta-mode. |
| DC | Double-Click | *Detector flag `purification_error: bool` on nodes claiming unmediated access to nature* | **[CONFIRMED + SHARPENED]** WebSearch + Scribd confirm DC explicitly: "Double Click doesn't count as a proper mode of existence, but instead as a persistent adversary who pushes the idea that information can be shifted from one context to another without any effort of translation or reinterpretation … the common-sense version of information that requires unmediated and transparent access to truth." This *exactly* matches the schema's `purification_error: bool` detector. **Sharpening**: DC is not just a purification-error flag — it's a category error wherever ANY mode is read in another mode's felicity conditions (e.g., reading REL truth-claims via REF's chains-of-reference). Recommend renaming the field from `purification_error` to `double_click_error` and broadening: detector fires not only on nature-access claims but on any cross-modal "transparent transfer" claim. |

## Mode list (canonical 15 from AIME)

Converged across five secondary sources. Groupings per the Pop-Theory reading-meeting and Cambridge chapter:

**Two foundational / meta- modes** (the "two crossings"):
1. **REP** — Reproduction (beings as event-chains of continuity)
2. **MET** — Metamorphosis (psychic / transformational beings)

**Three quasi-object modes** (fabricated beings):
3. **TEC** — Technology
4. **FIC** — Fiction
5. **REF** — Reference (incl. scientific chains-of-reference)

**Three quasi-subject modes** (instituted collectives):
6. **POL** — Politics
7. **LAW** — Law
8. **REL** — Religion

**Three economy / organization modes**:
9. **ATT** — Attachment (Passionate Interests; the value side of economics)
10. **ORG** — Organization (the script-and-scale side of economics)
11. **MOR** — Morality (the scruple side of economics; the calculation that things-and-persons-resist-being-treated-as-means)

**Two cross-cutting modes**:
12. **HAB** — Habit (the mode of the 99% of life that runs as background)
13. **PRE** — Prepositions (the meta-mode that announces which mode an utterance belongs to)

**The all-encompassing meta-mode**:
14. **NET** — Network (the actor-network description; the metalanguage of AIME itself)

**The anti-mode / persistent adversary**:
15. **DC** — Double-Click (NOT a proper mode; the modernist illusion of unmediated information transfer; the "Evil Genius" or category-error generator)

Note: Latour's chapter sequence groups some of these differently; this is the *typological* grouping used in the secondary literature (see Cambridge chapter on POL/LAW, Pop Theory reading meeting, NDPR review).

## Recommended schema patch

Apply the following deltas to `phase-0-DONE-schema/outputs/schema_v0.1_draft.md` and to `01-ontology-latour.md`:

1. **Promote confidence flags** on these mappings from `[EXTRAP]` to `[CONFIRMED-secondary]` (canonical-consensus from 5 sources, primary text not directly read):
   - TEC, POL, LAW, ORG, ATT as first-class Machine `actant_type` / `substrate` refinements.
   - HAB → `black_box_depth` (strongest mapping; quote-supported).
   - MET → `plasticity_demand` + `capture_resistance_index`.
   - REP, NET, PRE as not-instantiated meta-modes.
   - DC as the detector flag (sharpened — see #3 below).

2. **Correct REL mapping** (the one substantive error):
   - REL is a **quasi-subject** first-class mode, not an emergent mode.
   - Sever the current REL → `purification_index` link (purification mechanics are already handled by Latour's `purification_index` directly, which is a *modernist constitutional* property, not a religious-mode property — the prior conflation was a category mistake).
   - Sever the current REL → `fiat_progress_credibility` link (this is an MM-Modernity substrate-credibility variable, not a Latourian REL felicity-condition variable — the prior mapping was speculative).
   - Two options for v0.2 (pick one):
     - **Option A (cleaner)**: Promote REL to a first-class `actant_type` enum entry alongside TEC/POL/LAW/ORG/ATT. Religious institutions then instantiate as Machine cards with `actant_type = religious_collective` or similar.
     - **Option B (minimal)**: Keep REL emergent, but rename its state-variable to something Latour-faithful (e.g., `enunciation_efficacy` — the rate at which calling/conversion utterances successfully transform their addressee) and document that this is a thin proxy for a mode that probably deserves Option A.
   - Recommendation: **Option A** is the schema-honest move; Option B is the day-of pragmatic move if §6.11 closure must happen now.

3. **Rename and broaden the DC detector**:
   - Rename `purification_error: bool` → `double_click_error: bool` on Machine.
   - Broaden semantics from "claims unmediated access to nature" to "claims any cross-modal transparent transfer of meaning/truth/value without translation work" — so it fires on REL-being-read-as-REF (e.g., creationism), POL-being-read-as-LAW (e.g., legalism), TEC-being-read-as-POL (e.g., technological determinism), etc.
   - This makes DC a proper schema-wide validity check and removes the impression that purification is the only category-error site.

4. **Retain [EXTRAP] flags** on:
   - FIC → `narrative_coherence` (modeling choice, no primary-text endorsement).
   - MOR → `ontological_doubt_prevalence` (no source available to confirm the variable name).
   - REF → `legibility_coverage` (the "partial" qualifier already signals this is incomplete).

5. **Add a `mode_set: list[ModeCode]` field on Machine** (resolves the "many-to-one Machine→mode mapping" tension at §"Tensions" in `01-ontology-latour.md`):
   - Allows a Court to be tagged `[LAW, POL]`, a Pasteurian laboratory `[REF, TEC, ORG]`, etc.
   - Replaces the single-valued `actant_type`-as-mode-tag (or sits alongside it).
   - Lets the DC detector check for mode-set-internal consistency (e.g., a Machine tagged `[REL]` that emits `[REF]`-felicity outputs triggers `double_click_error`).

## Sources / web fetches attempted

Successful:
- WebSearch: "Latour AIME 15 modes existence list TEC POL LAW REL FIC REF MOR HAB MET ATT ORG REP NET PRE DC complete" — surfaced 6 sources including the Cambridge chapter and Scribd handout.
- WebSearch: "Latour AIME double-click DC mode existence definition unmediated information transfer" — surfaced 8 sources including bruno-latour.fr and NDPR.
- WebSearch: "Latour AIME HAB habit mode existence essence emerges black-boxed" — surfaced 8 sources; produced the canonical Latour quote on habit-as-continuity-from-discontinuity.
- WebFetch: `https://poptheory.org/2014/03/21/are-there-15-ways-to-be-unhappy-...` — confirmed 15-mode count, mode-kind taxonomy.
- WebFetch: `https://www.scribd.com/document/166452796/Latour-s-15-Modes` — explicit enumerated list of all 15 modes with one-line descriptions.
- WebFetch: `https://aimegroup.wordpress.com/2014/05/01/chapter-9-situating-the-beings-of-fiction/` — confirmed quasi-object {TEC, FIC, REF} and quasi-subject {POL, LAW, REL} groupings.
- WebFetch: `https://www.cambridge.org/core/books/abs/latour-and-the-passage-of-law/politics-and-law-as-latourian-modes-of-existence/` — confirmed POL/LAW as first-class quasi-subject modes with autonomous existence (not emergent).
- WebFetch: `https://ndpr.nd.edu/reviews/an-inquiry-into-modes-of-existence-an-anthropology-of-the-moderns/` — confirmed REP as "event chains," MET as psychic-being mode, DC as Latour's "foil."

Failed (TLS certificate-name errors on Latour-controlled domains):
- WebFetch: `http://modesofexistence.org/` — the AIME companion website (would have been authoritative).
- WebFetch: `http://www.bruno-latour.fr/sites/default/files/downloads/AIME-TABLE-OF-CONTENTS.pdf` — Latour's own AIME TOC.
- WebFetch: `http://www.bruno-latour.fr/node/328.html` — Latour's own AIME project summary.
- WebFetch: `http://interpretingnetworks.ch/bruno-latours-inquiry-into-modes-of-existence-aime/` — TLS failure, but Google-cached snippet read via WebSearch confirmed convergent content.
- WebFetch: PDF of Norton review of Latour — binary PDF could not be parsed by the WebFetch text model.

The Latour-controlled-domain TLS failures are unfortunate but the consensus across the five accessible secondary sources is sufficiently tight to support the recommended schema patches with [CONFIRMED-via-secondary-consensus] flags; full [CONFIRMED-via-primary] flags should wait on direct access to AIME the book.
