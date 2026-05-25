# Notes — research/01-ontology/cross-era-coupling-typology/findings.md

## Source

Cross-Era Coupling Typology (Wave 6, post-reframe) — validates and expands the enum of coupling kinds that span MM/DM/LM era boundaries, defines `CrossEraCoupling` as an additive sub-class on top of Bryant Paths, and adds `substrate_jump` as a Geels-extension transition pathway. Composed across Wave 0, Bryant, DeLanda, Latour, Geels, CDWA/Arrighi, Castells, Stiegler, Bratton, Bowker/Star.

## Entities the schema must represent

- **CrossEraCoupling**: a typed metadata object carried on a Bryant Path, distinct from intra-era couplings. Fields: `target_card_id`, `coupling_kind`, `temporal_window` (year_from, year_to), `strength` (float [0.0, 1.0]), `observable_signal` (str), `confidence` (float [0.0, 1.0]; <0.5 for [EXTRAP] LM claims), `path_type` (Bryant PathType), `canon_flag` ([CANON] | [EXTRAP] | null).
- **Machine** (existing Bryant primitive) gains a new field `cross_era_couplings: list[CrossEraCoupling]` alongside the existing `couplings: list[Coupling]` field. Intra-era couplings remain in `couplings`; era-spanning ones go into `cross_era_couplings`.
- The Bryant `Path` type continues to be used for structural graph representation; `CrossEraCoupling` is the typed metadata layer carried on that Path.

## Relations the schema must encode

- A `CrossEraCoupling` connects two Machine cards whose `parent_machine` (era) values differ (MM vs. DM vs. LM). The era of each card is determined by its `world_machine_phase` at coupling-formation time combined with WM-era assignment of the Machine class.
- **Discrimination rule** (intra- vs. cross-era): "A coupling is cross-era if and only if `machine_a.world_machine` ≠ `machine_b.world_machine`. If so, must use `CrossEraCoupling`."
- **Directionality**: declared on BOTH machines with complementary `coupling_kind` values (recommendation, not yet pinned). Enables bidirectional graph traversal.
- Composition with Latour `translation_event`: `coupling_kind` describes the MATURE STATE after a translation resolves. `parasitic_extraction` = translation ending in `betray_translation`; `adapted_inheritance` = translation ending in `stabilized` with reterritorialization of the OPP node.
- Composition with DeLanda T/C: `adapted_inheritance` corresponds to `delanda_coding` delta > 0.30 across a phase transition with `machine_lifespan` continuity preserved.

## Attributes / state variables

- `coupling_kind: CouplingKind` (6-value enum, see below).
- `strength: float [0.0, 1.0]` — intensity of the coupling.
- `confidence: float [0.0, 1.0]` — analyst confidence; pin <0.5 for [EXTRAP] LM-era claims.
- `temporal_window: (year_from: int, year_to: int)` — calendar-year range over which the coupling is active.
- `path_type: PathType` — Bryant's medium-typology (corporeal | technological | semiotic | energetic). Always required and orthogonal to `coupling_kind`.
- `observable_signal: str` — qualitative analyst-discriminator description used for confirmation.
- `canon_flag: str` — `[CANON]` | `[EXTRAP]` | null.
- Indirect/related state variables on coupled Machines: `zombie_persistence_index` (Wave 0 DM), `purification_index` (Wave 2 Latour, on hostile_inheritance source), `delanda_coding` (Wave 2 DeLanda, on adapted_inheritance source).

## Vocabularies / enums

- **`CouplingKind`** (FINAL recommended 6-value enum):
  - `zombie_dependency` — Newer machine requires older machine's infrastructure to operate, but the older machine can no longer reproduce its own conditions of existence. Maintained by exit-cost lock-in or coordination failure. Form outlasts function. Sources: Arrighi *Adam Smith in Beijing* (2007) "Domination without Hegemony"; Beck zombie categories/institutions (*World Risk Society* 2002; Security Dialogue 47:5, 2016); Bowker & Star *Sorting Things Out* (1999) installed base. Worked example: fintech (Stripe/TransferWise, 2010–) depending on SWIFT (MM 1970s). Signal: `zombie_persistence_index > 0.60` on target + no viable substitute path.
  - `adapted_inheritance` — Older machine reterritorializes (DeLanda: T/C reset into new configuration) to serve the new era's logic. Machine identity persists (same card, new phase-snapshot — not a lineage break). Sources: DeLanda *Assemblage Theory* (2016 pp. 3, 39); DeLanda *A Thousand Years* (1997) — Flemish crop rotation → colonial Neo-European agriculture; Stiegler pharmakon "remedy" dimension. Worked example: the university adapting from Latin/theological → Humboldtian → online STEM-credentialing. Signal: `delanda_coding` delta > 0.30 + `machine_lifespan` continuity + retained legal charter/brand.
  - `hostile_inheritance` — Older machine uses incumbent OPP position (legal authority, infrastructure ownership, regulatory capture) to actively block/tax/constrain newer-era machines. Coupling is coercive; older machine's residual `gravitational_type` is deployed against the newer. Sources: Latour *We Have Never Been Modern* (1993) `purification_index`; Stiegler pharmakon "poison"; Krastev & Holmes *The Light That Failed* (2019). Worked example: RIAA v. Napster (1999–2001) via copyright. Signal: legal/regulatory action specifically targeting the newer machine; `purification_index > 0.60` on the older.
  - `parasitic_extraction` — Newer machine routes itself into the older's value-generating paths, redirects flows via Latour's `betray_translation`, provides no maintenance for the older's infrastructure. Sources: Latour/Callon (1986) translation-betrayal; Bryant `relation_type: parasitic`; Srnicek *Platform Capitalism* (2016); DeLanda antimarket logic (Braudel). Worked example: Facebook (DM-Day) extracting newspaper (MM-Day) advertising flows. Signal: older's throughput/revenue declines while newer's grows in SAME value-niche; older's `gravitational_type` degrades bright → satellite → dim.
  - `substrate_provision` — Older machine produced outputs that became foundational substrate for the newer's operations. Older does not modify itself; newer's designers assumed its existence as unquestioned given. Coupling invisible until breakdown (Bowker/Star's infrastructural inversion). Sources: Stiegler *Technics and Time* Vol. 1 tertiary retention; Bratton *The Stack* (2016); Bowker & Star *Sorting Things Out* (1999); Bryant Path typology. Worked example: DARPA's ARPANET (MM 1969) providing TCP/IP substrate for AWS/Google/Meta (DM). Signal: no substitute path for older's outputs; disruption halts the newer immediately.
  - `sublimation_coupling` (RECOMMENDED ADDITION) — Newer machine renders older's OPP irrelevant by providing superior substitute, without active conflict. Older becomes obsolete rather than hostile; newer does not depend on or extract from it. Passive mutual disengagement. Sources: Bryant "bracketing as path-rerouting" (Larval Subjects 2012); Wave 0/Rao "DM brackets the MM"; DeLanda smooth deterritorialization. Worked example: personal computing (DM-Dawn ~1980) rendering mainframe time-sharing (MM-Day) irrelevant — no RIAA-like hostility, no SWIFT-like dependency. Signal: older's `gravitational_type` degrades to dim/dark with NO corresponding coupling signal from newer.

- **`transition_pathway`** (Geels enum extended): `transformation | reconfiguration | technological_substitution | de_alignment_re_alignment | substrate_jump` (NEW).
  - `substrate_jump` — a Machine's primary operational substrate flips from `corporeal` (physically embodied, geographically located) to `incorporeal` (iterable, non-locally instantiated). Triggers a lineage break (new card with `identity_lineage_id`) because input/output categories change structurally.

- **Discrimination tests between coupling_kinds** (operational):
  - zombie_dependency vs. substrate_provision: substrate_provision = older FUNCTIONAL; zombie_dependency = older FAILING to reproduce conditions. Numeric rule: `zombie_persistence_index < 0.40` → substrate_provision; `> 0.60` → zombie_dependency; 0.40–0.60 = ambiguous, annotate both with lower confidence.
  - adapted_inheritance vs. substrate_provision: does the older modify its own operations to serve the new era's logic? Yes → adapted_inheritance. No → substrate_provision.
  - hostile_inheritance vs. zombie_dependency: hostile = older ACTIVELY DEPLOYS RESOURCES against newer; zombie = older PASSIVE, merely persisting.
  - parasitic_extraction vs. zombie_dependency: parasitic = newer accelerates older's decline; zombie = newer needs older to survive.
  - sublimation_coupling distinguishing test: neither party is coupled post-transition (no dependency, no hostility, no extraction); older simply loses gravitational relevance.

- **`technological_substitution` vs. `substrate_jump`** discriminator table:
  - Machine card: same card / new card with `identity_lineage_id`
  - `machine_type`: remains corporeal / flips to incorporeal primary
  - Input/output categories: same / new categories appear
  - Old OPP: renegotiated / cannot transfer
  - DeLanda op: `reterritorialize` sufficient / `line_of_flight` + new assemblage birth
  - Path-type signal: — / `path_type` changes from corporeal to technological/semiotic as primary

## Constraints

- `CrossEraCoupling` is additive — does not replace Bryant's `couplings: list[Coupling]` field; extends Machine with a parallel `cross_era_couplings: list[CrossEraCoupling]`.
- A `CrossEraCoupling` is valid only when the two coupled Machines have different `parent_machine`/era assignments.
- **`path_type` is mandatory and orthogonal to `coupling_kind`**: every cross-era coupling flows through exactly one of Bryant's four Path types (medium) and is exactly one of six coupling kinds (era-phase relation).
- `confidence < 0.5` requires `canon_flag = [EXTRAP]` for LM-era claims.
- `path_type: technological` cross-era couplings carry additional Castells Flow metadata: `programmer_machine_id = null` for `substrate_provision` (substrate is deposited, not targeted); `programmer_machine_id ≠ null` for `parasitic_extraction` (newer's engineers deliberately route through older).
- `substrate_jump` (new Geels enum value) requires spawning a new Machine card with `identity_lineage_id` pointing to predecessor — co-constraint with the lineage-mechanism brief.
- All 5 LM-era machine stubs and their declared coupling kinds carry [EXTRAP] flag; coupling kinds are grounded in theory but specific historical examples are extrapolated from 2022–2026 observations.

## Tensions / deferred decisions

- **zombie_dependency vs. substrate_provision temporal ambiguity**: there is no bright-line moment when one becomes the other; the older machine degrades continuously. Practical rule above (0.40/0.60 thresholds), but the 0.40–0.60 band is ambiguous and should receive both annotations with lower confidence.
- **hostile_inheritance intensity gradient underspecified**: "actively opposes" spans light regulatory friction → existential litigation. For MVP, `strength` field + `observable_signal` text suffice; a graded soft/hard hostility model may be needed later.
- **`mutualistic_coupling` (deferred)**: cross-era mutualistic couplings where both sides reinforce each other exist in theory but no strong historical examples surfaced; not first-class in MVP, flag as open question for Wave 7.
- **Directionality declaration**: recommendation is to declare on BOTH machines with complementary `coupling_kind` values, but this is not yet pinned. Needs decision before schema.py.
- **Substrate_jump detection edge case**: a machine that adds incorporeal sub-systems (airline adding digital ticketing) looks like substrate_jump but is actually `reconfiguration` — primary substrate remains corporeal. Test: is the incorporeal layer the PRIMARY operational substrate or a supplementary channel?
- **`coupling_kind` collapse verdict (informational)**: zombie_dependency and parasitic_extraction are NOT collapsed (different directionality and causal attribution). No renames needed.

## Direct quotes worth preserving

- Definition `zombie_dependency`: "The newer machine requires the older machine's infrastructure to operate, but the older machine can no longer reproduce its own conditions of existence... Form outlasts function; the coupling is inertial."
- Definition `adapted_inheritance`: "The older machine undergoes reterritorialization (DeLanda: T/C reset into a new configuration) to serve the new era's logic. Machine identity persists across the adaptation; same card with new phase-snapshot, not a lineage break."
- Definition `hostile_inheritance`: "The older machine uses its incumbent OPP position — legal authority, infrastructure ownership, regulatory capture — to actively block, tax, or constrain newer-era machines. The coupling is coercive."
- Definition `parasitic_extraction`: "The newer machine routes itself into the older machine's value-generating paths, redirects flows toward its own OPP via Latour's betrayal-translation mechanism, and provides no mechanism for maintaining the older machine's infrastructure."
- Definition `substrate_provision`: "The older machine produced outputs that became the foundational substrate for the newer machine's operations. The older machine does not modify itself for the newer machine's benefit; the newer machine's designers assumed its existence as an unquestioned given."
- Definition `sublimation_coupling`: "The newer machine renders the older machine's OPP irrelevant by providing a superior substitute, without active conflict. The older machine becomes obsolete rather than hostile."
- Cross-era discrimination rule: "A coupling is cross-era if and only if the two machines have different `parent_machine` enum values (MM vs. DM vs. LM)."
- "Substrate_jump tends to be cross-era. MM → DM generates most substrate_jumps. DM → LM boundary generates a new wave where AI is the incorporeal operational core. A substrate_jumped machine typically forms `zombie_dependency` couplings back to its predecessor's physical infrastructure while forming `substrate_provision` couplings forward from the lower Stack layers it rests on (Bratton)."
- "`coupling_kind` qualifies the ERA-PHASE RELATION; `path_type` qualifies the MEDIUM. Both are required."
