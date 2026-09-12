# Machine Card Authoring Guide

**Audience**: any agent (human or LLM) authoring Machine Cards for Prime Radiant. This is the operational companion to `phase-0-DONE-schema/outputs/schema_v0.1.md` (the canonical schema reference). Read both. The schema spec is the **what**; this guide is the **how**.

**Note on documents**: `schema_v0.1.md` is the **canonical reference** (data-dictionary style). `schema_v0.1_draft.md` is the **build-trace artifact** (decision rationale, cross-brief tensions, reconciliation history) — informative, but NOT the spec going forward. Cite `schema_v0.1.md` when in doubt.

**When this guide is enough**: most card-authoring work. The schema spec is dense; this guide gives you ready-to-act guidance per field and per machine kind, plus a ready-to-use Sonnet system prompt for bulk generation.

**When this guide is NOT enough**: edge cases the implementation notes (`phase-0-DONE-schema/outputs/implementation_notes.md`) cover, OR research-silent open questions (`phase-0-DONE-schema/outputs/notes/oq-*.md`).

**Date**: 2026-05-24

---

## §A — Project frame in three paragraphs

**Prime Radiant** is a civilizational-machinery simulator for cross-era prediction. The goal: train a system to predict the **kind of institutions** that will exist in 2050, 2080, 2150 — not events, not surface-level forecasts, but the *operational machinery* of the next civilizational era. To do that we hand-author a typed catalog of civilizational machines across three world-machine eras: the **Modernity Machine (MM)** (~1200–2150, in Dusk), the **Divergence Machine (DM)** (~1650–2400, in Day), and the **Liveness Machine (LM)** (~2000–2300, in early Dawn). The eras OVERLAP — a 2026 Machine card may be MM-Dusk, DM-Day, or LM-Dawn, and the catalog must encode the couplings between them.

A **Machine Card** is the unit of representation. It is a *class* by default ("joint-stock company", "central bank") with `notable_instances` (VOC, Federal Reserve) attached. The card carries **phase-snapshot trajectories** within (multiple per-era/phase state points for one card) and **lineage edges** across (when a Machine's typology breaks, a new card spawns with `successor_of` back-pointer + shared `identity_lineage_id`). Every era-spanning card carries **cross-era couplings** to still-active prior-era machines.

You are authoring against `schema_v0.1_draft.md`. Your job is to fill every required field, fill optional fields when the historical record supports it, and flag every speculative claim with `[CANON]` or `[EXTRAP]` provenance. **A card with `[STUB]` placeholders is better than a card with hallucinated values.** Honesty about gaps is load-bearing; the simulator depends on knowing what is and is not known.

---

## §B — Cross-cutting authoring rules (read first; these matter)

These rules apply to every card. If your output violates any of these, the supervisor's §3.5 validation gate will reject the card.

### B.1 — Classes-first card granularity

- Cards are **classes by default**. "Joint-stock company" is a class; VOC and BlackRock are `notable_instances` under that class.
- Promote an instance to its own card ONLY when ≥2 of: (a) the instance has distinct `motor` / `wallerstein_position` / scope from the class; (b) the instance has its own snapshot trajectory of ≥2 phases; (c) the instance is referenced as `target_id` by ≥2 cross-era couplings on other cards.
- **Singular load-bearing exceptions** (per `RESEARCH_AUDIT_BRIEF.md` §6.1): Wikipedia, ICANN/IETF/W3C (each as own card under an "internet-governance-bodies" class), TSMC, ASML, OpenAI, Bell Labs (separate from Bell System).
- When unsure: keep as InstanceRef on the class card. Promotion is reversible; un-merging is harder.

### B.2 — Phase-snapshots vs. lineage breaks (the discrimination rule)

**Same card across snapshots IFF all of the following remain identifiable through human reading across the trajectory:**

1. input categories (e.g., "state charter" vs. "statutory registration" — different category, possible break),
2. substrate set (e.g., `{corporeal}` vs. `{corporeal, cognitive}` — different set, possible break),
3. `machine_type` (corporeal vs. incorporeal — different, definite break candidate),
4. coupling typology (e.g., state-constitutive → market-regulatory — different, possible break),
5. DeLanda `coding` (the rule-set generating outputs — recognizable across the trajectory?).

**If ≥2 of these break, OR `output_category_replacement` fires alone, spawn a new card with:**
- `successor_of = [<predecessor card id>]`
- `identity_lineage_id = <shared UUID across the lineage cluster>`
- `succession_type` from `schema_v0.1.md §11.20` (**9 values** post-oq-6-14 patch; `evolution` is NOT one of them — gradual change is within-card)
- `lineage_substrate ∈ {institutional, technical_memory, hybrid}` (required when `successor_of` non-empty; per Stiegler oq-6-14 patch). LM cards often `technical_memory` or `hybrid`.
- `typology_break_pattern: list[str]` from §3.21 (6 patterns; multi-valued because real breaks combine patterns)
- `succession_date_range: tuple[int, int]` (typology breaks span 5–20 years)

**Worked example — Joint-stock company chain**: JSC-Mercantile (1602–1850) → JSC-Industrial (1850–1980) → JSC-Platform (1980–present). Three cards, shared `identity_lineage_id`. Each successor: `succession_type=substitution`, `typology_break_pattern=[substrate_addition, output_category_replacement, coupling_typology_shift]` (Mercantile→Industrial); `typology_break_pattern=[substrate_replacement, output_category_replacement]` (Industrial→Platform — substrate flips corporeal → incorporeal+semiotic).

### B.3 — Cross-era couplings: REQUIRED for DM and LM cards

- **Every DM card** MUST declare ≥1 cross-era coupling targeting an MM machine (Wave 9 atlas empirically confirms).
- **Every LM card** MUST declare ≥3 cross-era couplings targeting active MM/DM machines (`MVP_PLAN.md §5.2`).
- Each CrossEraCoupling has a typed `kind` from `schema_v0.1.md §11.19`. **10 values** (post-oq-6-5 patch):
  - `zombie_dependency` — newer needs older, older can't reproduce conditions
  - `adapted_inheritance` — older reterritorializes to serve new era's logic (asymmetric)
  - `hostile_inheritance` — older actively blocks/taxes newer
  - `parasitic_extraction` — newer extracts older's value flows without sustaining
  - `substrate_provision` — older's outputs are foundational substrate. **PREFERRED AUTHORING POSITION
    (pinned 2026-08-27): author the edge on the DEPENDENT (newer) card, pointing AT the older PROVIDER** —
    see the §B.3 worked example, which sits on a newer card as
    `substrate_provision -> machine:mm-print-culture-1450`, and the Castells rule in B.3
    (`programmer_machine_id = null`, because the dependent does not program its own substrate).
    A corpus audit on 2026-08-27 found 199 edges following this position and **121 following the opposite
    one** across 98 cards (e.g. `national-electrical-grid-insull-1882 -> aws-cloud-infrastructure-2006`,
    which reads as "I provide substrate TO AWS"). Both readings are internally coherent, which is why the
    split persisted undetected. **As of v0.2 the authoring position is a style preference, not the
    direction rule — `relation_direction` is (see B.3.2). Set `relation_direction` on every one of these.**
  - `sublimation_coupling` — newer renders older's OPP irrelevant, passive obsolescence
  - `black_hole_dependency` — single-node existential dependency (ASML→TSMC)
  - `withholds_from` — directed denial via export controls (ASML→SMIC)
  - `tool_set_evolution_of` — same institutional identity, fundamentally different tool set (use carefully; see §B.5 below)
  - `mutualistic_coupling` — both sides materially reinforce (arXiv↔peer-review, Linux↔IBM, IPCC↔nation-states). **Symmetric**, unlike adapted_inheritance.
- **Every CrossEraCoupling MUST set `path_type` AND `kind`** — orthogonal axes (medium vs. era-phase relation).
- For `path_type = technological` cross-era couplings, Castells's rule: `programmer_machine_id = null` for `substrate_provision`; `programmer_machine_id ≠ null` for `parasitic_extraction` (newer's engineers deliberately route through older).

### B.3.1 — `temporal_window`: the arrow-of-time check is TWO-SIDED (load-bearing)

**This section exists because a one-sided check generated 200 bad edges.** The escalation-#1
sweep of 2026-08-27 removed 200 couplings whose window asserted an overlap that never
happened. Every one of them had been *checked* by its author and marked VALID. The check was
wrong, it was written into card annotations in a fixed form, and it propagated by being copied
between cards and prompts.

#### The wrong form — do not use, do not copy

```
window[0] = max(src.t_active_start, tgt.t_active_start)   → marked VALID
```

**Why it is wrong: it never consults either END date.** It confirms only that the window opens
after both machines were born. A window opening in 2020 against a machine that died in 1914
passes it. It therefore certifies *every* empty window as valid, which is why 200 defects
survived authoring. The formula appears verbatim as an author's annotation on
`underground-book-trade-france-1750-1789`, `song-paper-money-jiaozi`, `mali`, `mongol-yuan` and
others. If you see it on a card you are editing, it is a defect marker — re-derive the window,
do not trust the VALID.

#### The correct form — use this

```
window[0] >= max(src.t_active_start, tgt.t_active_start)
window[0] <= min(src.t_active_end,   tgt.t_active_end)     # nulls treated as open
```

Both lines, every time. A `null` `t_active_end` means "still running", so it never constrains
the upper bound; if both ends are null, only the first line binds. If `window[1]` is set it must
also fall inside the same interval and be `>= window[0]`.

Check the **source** card as well as the target. The 3.v gate originally tested only the target
side and missed four defects on `cotton-american-south-plantation-1793` and
`opium-bengal-china-trade-class`, whose own `t_active_end` predated their windows.

#### The exception: kinds that do NOT require simultaneous liveness

The two-sided test applies to **concurrent-interaction kinds** — `substrate_provision`,
`sublimation_coupling`, `zombie_dependency`, `parasitic_extraction`, `parallel_class`,
`customer_of`, `financed_by`, `precedes` and the rest of the open vocabulary — where the window
means *a period during which both machines were simultaneously live*.

It does **not** apply to the **inheritance / succession / descent / template family**, where the
window means *the moment the inheriting, modelling, or classing happened*. For these, a window
start that postdates the target's death is the normal case, not an error:

- name-visible: `adapted_inheritance`, `hostile_inheritance`, `template_inheritance`,
  `weak_inheritance`, `descends_from`, `succeeded_by`, `successor_to_in_spirit`,
  `succeeds_in_practice`;
- **name-invisible — the ones a substring test misses**: `modeled_on`,
  `tool_set_evolution_of`, `instance_of`. The escalation-#1 sweep tested whether the kind name
  contained inherit/descend/succeed and deleted all three; they were restored. **Test what the
  relation means, never how its name is spelled.** The list is not closed.

It also does **not** apply to the **non-interacting family (2c)** — `structural_homology`
(2026-09-10), where the window means *the span over which the resemblance holds* and is a
claim about form, not about a period the two machines jointly ran. Alexandria's homology to the
Internet Archive is windowed 1996–present although Alexandria died in antiquity; that is the
correct window, and `gate_cards.py` exempts the kind from the empty-window check for exactly
this reason (family 2c in `INHERITANCE_FAMILY_KINDS`). Do **not** demand that a homology window
sit inside both endpoints' active spans — it usually cannot, and an author who applies the
two-sided test to it will decline a real edge. (`parallel_class`, the intra-era twin, is NOT
exempt: within one era co-liveness is the normal case and the window does mean that.)

The full statement of both families lives in the block comment above `class Coupling` in
`src/prime_radiant/schema.py`. No validator enforces this — the check is yours.

#### The inverse error: arguing for a coupling FROM the target's death

The distinguishing test for `substrate_provision`, quoted verbatim from
`research/01-ontology/cross-era-coupling-typology/findings.md` §1.5:

> ### 1.5 `substrate_provision`
>
> **Definition**: The older machine produced outputs that became the foundational substrate for the newer machine's operations. The older machine does not modify itself for the newer machine's benefit; the newer machine's designers assumed its existence as an unquestioned given. The coupling is invisible until breakdown (Bowker/Star's infrastructural inversion).
>
> **Sources**: Stiegler (*Technics and Time*, Vol.1) — tertiary retention: prior-era machines deposit durable technical memory objects that condition successor generations as epi-phylogenetic inheritance; Bratton (*The Stack*, 2016) — six-layer planetary computation stack where upper-layer machines (LM) rest on lower-layer infrastructure (MM/DM); Bowker & Star (*Sorting Things Out*, 1999) — installed base; Bryant Path typology (corporeal/technological/energetic/semiotic) as the medium type for substrate provision.
>
> **Worked historical example**: DARPA's ARPANET (MM-era public research machine, 1969) providing TCP/IP as substrate for DM-era platform companies. AWS, Google, Meta all run on TCP/IP designed for military/academic use; the MM institutions (DARPA, NSF, public universities) did not modify themselves to serve DM machines — their outputs became invisible substrate. [FROM-WEB: Stiegler; Bratton; Bowker/Star]
>
> **Observable signal**: The newer machine has no substitute path for the older machine's outputs; disruption halts the newer machine immediately (Bowker/Star's infrastructural inversion event). Coupling is otherwise transparent. Stiegler: tertiary retentions "transmitted not by genes but by generations."
>
> **Distinguishing test vs. `zombie_dependency`**: Substrate_provision = older machine still FUNCTIONAL. Zombie_dependency = older machine FAILING to reproduce its conditions. Ask: is the older machine healthy or decaying?

**STILL FUNCTIONAL.** "Long dissolved" therefore *disqualifies* `substrate_provision`; it does
not select it. `zombie_dependency` is the kind for an older machine that persists while failing,
and it too needs the older machine to be *standing*. A machine that is simply gone supports
neither: what it did was **bequeath**, and a bequest belongs on an inheritance-family kind, whose
window may legitimately postdate the antecedent's end.

The sweep found three place cards arguing the exact inverse, in near-identical words:

- `bangalore-bengaluru-1990-2025` → British Empire: *"the Empire gains nothing from present-day
  Bengaluru and the cantonment administration is long dissolved, which is exactly what
  substrate_provision names."*
- `nairobi-2000-2025` → British Empire: *"Britain gains nothing from present-day Nairobi and the
  protectorate apparatus is long dissolved."*
- `jakarta-1990-2025` → VOC: *"…does not functionally NEED the VOC's institutional apparatus
  (which is centuries defunct)…, which is exactly what substrate_provision names."*

Three cards phrasing one error identically is a **shared-prompt defect, not three independent
judgements** — which is why the §1.5 test is quoted above in full, so the correct wording is what
gets regenerated. When you find yourself writing "the older machine is long gone, which is
exactly what `substrate_provision` names", you have inverted the test: pick an inheritance kind.
### B.3.2 — `relation_direction`: the source of truth for coupling direction (v0.2, 2026-08-27)

**Set `relation_direction` on every direction-sensitive coupling you author.** It is optional in the
schema only so that the 420 pre-v0.2 cards stay valid; for new work, treat it as required.

**Why it exists.** A `kind` value names a relation but not its direction. `substrate_provision` between
A and B reads equally as "A provides substrate to B" and "A depends on substrate from B", so authors split
into two coherent, incompatible conventions and the KG received the same label pointing opposite ways. The
2026-08-27 audit over 420 cards: `substrate_provision` **199 / 121** (+16 indeterminate) across 231 source
cards; `parasitic_extraction` **48 / 65** (+3); and the same fracture shows in `adapted_inheritance`
(194/134) and `sublimation_coupling` (58/58). It is a defect class, not two bugs.

**What it means.** `relation_direction` names which ENDPOINT is the ACTIVE party — the machine that *does*
the thing `kind` names. It is a property of the relation, **not of the card the edge is authored on**:

| value | meaning |
|---|---|
| `source_to_target` | THIS card (the one carrying the edge) is the active party; `target_id` is the passive party. |
| `target_to_source` | `target_id` is the active party; this card is the passive party. |

**Which endpoint is "active" — normative role table.** The active party is the grammatical subject of the
kind's own gloss above:

| kind | ACTIVE party (subject) | passive party (object) |
|---|---|---|
| `substrate_provision` | the substrate PROVIDER | the dependent |
| `parasitic_extraction` | the EXTRACTOR | the extracted-from |
| `zombie_dependency` | the DEPENDENT | the unreproducible antecedent |
| `black_hole_dependency` | the DEPENDENT | the single-node chokepoint |
| `adapted_inheritance` | the machine that RETERRITORIALIZES | the era-logic beneficiary |
| `hostile_inheritance` | the BLOCKER / taxer | the blocked |
| `sublimation_coupling` | the machine RENDERING the other irrelevant | the sublimated machine |

Not needed for `mutualistic_coupling` (symmetric — direction is meaningless) or for `withholds_from` /
`tool_set_evolution_of` (the label is itself a directed phrase reading source→target). The schema warns
(`MachineCardWarning`, never an error) when one of the seven kinds above omits the field.

**Worked examples — `substrate_provision`:**

```yaml
# Preferred position: edge on the DEPENDENT, target is the older PROVIDER.
# The active party (the provider) is the TARGET.
- id: cross_era:wikipedia-substrate-provision-mm-print-culture
  target_id: machine:mm-print-culture-1450
  kind: substrate_provision
  relation_direction: target_to_source

# The other position: edge on the PROVIDER, target is the dependent.
# The active party (the provider) is the SOURCE.
- id: cross-era:grid-substrate-provision-aws-cloud
  target_id: machine:aws-cloud-infrastructure-2006
  kind: substrate_provision
  relation_direction: source_to_target
```

**Worked examples — `parasitic_extraction`** (the active party is the EXTRACTOR, which §11.19 pins as the
NEWER machine):

```yaml
# Edge on the newer extractor, pointing at the older victim. Extractor = SOURCE.
- id: cross_era:chatgpt-parasitic-extraction-newspapers
  target_id: machine:newspaper-industry-mm
  kind: parasitic_extraction
  relation_direction: source_to_target

# Edge on the older victim, pointing at the newer extractor. Extractor = TARGET.
- id: cross_era:bollywood-parasitic-extraction-netflix
  target_id: machine:netflix-streaming-2007
  kind: parasitic_extraction
  relation_direction: target_to_source
```

Note the two kinds resolve **oppositely** under one and the same authoring position. Take "the edge sits on
the older card": for `substrate_provision` the older card is the provider (active) → `source_to_target`;
for `parasitic_extraction` the older card is the victim (passive) → `target_to_source`. That is precisely
why direction cannot be read off authoring position and must be stated.

**Why this replaced the sweep.** Correcting one of the 121 legacy `substrate_provision` edges by flipping
its authoring position RELOCATES the edge from one card to another — which can drop a DM card below the
§B.3 floor of ≥1 cross-era coupling, collides with §12.1.6, and changes which card's `coupling_strengths`
and snapshots must carry it. With `relation_direction`, the correction is a **field write on the edge where
it already sits**. Never relocate an edge to fix its direction.

### B.4 — Provenance is per-attribute

- Every `StateVariable`, `Coupling`, `CrossEraCoupling`, `Throughput`, `Snapshot`: must carry `canon_flag ∈ {[CANON] | [EXTRAP] | [CANON-framing; EXTRAP-threshold]}` AND `sources: list[SourceCitation]` AND `confidence: float ∈ [0.0, 1.0]` AND `wave_source: str` (the brief/wave this field came from).
- `confidence < 0.5` for a CrossEraCoupling ⟹ `canon_flag = [EXTRAP]` (Wave 1 cross-era-coupling-typology constraint).
- LM cards: every field has at least one EXTRAP component. `machine_lifespan` for LM is `[CANON-trend; EXTRAP-LM-value]`.
- When in doubt, mark `[EXTRAP]`. Downstream agents preserve these flags through every derivation.

#### B.4.1 — Every citation must be pinned and snapshotted (WS-P1, 2026-09-08)

A citation that cannot be re-checked is not provenance. Every `SourceCitation` you write MUST carry:

- **A resolvable identifier** — `url` (canonical article/page URL) plus `oldid` for Wikipedia, or `doi` for a paper. `wiki_path` alone is no longer sufficient: pin the revision.
- **`retrieved`** — the ISO date you fetched it (`2026-09-09`).
- **`snapshot_sha256`** — the 64-hex content address of the local snapshot.

Get all three by fetching the source **once**, at authoring time:

```sh
uv run python scripts/snapshot_sources.py --wikipedia "Qanat"          # prints the YAML fragment
uv run python scripts/snapshot_sources.py --doi 10.1038/s41586-020-2649-2
uv run python scripts/snapshot_sources.py --url https://example.org/report.html
```

Paste the printed fragment into the citation. Verification afterwards is offline and free.

**`quoted_span` is REQUIRED on every `[CANON]` claim that names a person, a date, or a headline statistic.** It is the exact sentence the claim rests on, copied verbatim from the snapshot:

```yaml
sources:
  - author: "Wikipedia contributors"
    work: "Qanat"
    url: "https://en.wikipedia.org/wiki/Qanat"
    oldid: 1370057803
    retrieved: "2026-09-09"
    snapshot_sha256: "0f17104ee826824b11a8ce701dc3dca86b4d3337b1f0feb0441483125fdea897"
    quoted_span: "Originating approximately 3,000 years ago, its function is essentially the same in systems across Asia and North Africa"
```

Hard rules:

- `quoted_span` without `snapshot_sha256` is a **schema error** — the card will not load.
- A `quoted_span` not found verbatim in its snapshot is a **hard gate failure**, not a warning. Check before you commit: `uv run python scripts/snapshot_sources.py --verify <card-id>`.
- **The dispatch brief is never a citable source.** Neither is this guide, a supervisor message, another agent's report, or a search-result summary. Cite the source itself, fetched and snapshotted.
- Do not invent an identifier to satisfy the rule. If a source genuinely has no URL/DOI (a physical book), leave the pin fields unset and say so in `notes` — an honest gap beats a fabricated pin.

Field semantics, the store layout and the re-materialisation procedure: `docs/PROVENANCE.md`.

### B.5 — When to use `tool_set_evolution_of` vs. `tool_set_generations`

**Default**: `tool_set_generations` sub-field on a single card. Use this for within-institution tool changes that do NOT trigger the discrimination rule's ≥2-pattern minimum.

**Exception — use `tool_set_evolution_of` CrossEraCoupling kind** ONLY when:
- Two cards already exist (e.g., Fed-1913 and Fed-Fiat-1971 are separate cards), AND
- The relationship between them is exactly "same legal-institutional identity, different tools."

The Fed reconciliation (§5-R2 of the schema spec) decided 3 cards for Fed-1913 → Fed-Fiat-1971 → Fed-QE-2008 because the substrate flip (gold → fiat) triggers the discrimination rule. Cards span 1913, 1971, and 2008; each has its own snapshot trajectory.

### B.6 — Stub-validity gradient

You can author a card at any `lifecycle_status`:

| status | required fields | typical use |
|---|---|---|
| `stub` | id, name, parent_machine, phase_in_parent, ≥1 coupling to existing card, ≥1 state_variable | first-pass; bulk Sonnet generation; `<\|new_machine\|>` parser output |
| `proposed` | stub + Ritchey CCA filter passed (≤1 K warning across 5 dimensions; no X) | after first author/reviewer pass |
| `reviewed` | proposed + 3 worked-example fields filled honestly (≥80% of recommended fields) | post-supervisor review |
| `integrated` | reviewed + cross-era coupling audit passed + lineage closure | merged to canonical catalog |
| `retired` | card replaced or superseded; kept for lineage queries | end-of-life |

Stub-valid minimum: 5 fields. Don't over-author at stub status; promote when ready.

### B.7 — When you can't fill a field honestly

Three options, in order of preference:

1. **Set the field to `null` / Optional[X]=None** and note the gap in the card's `description`.
2. **Mark `[STUB]`** in the value (e.g., `"motor": "[STUB] historical record unclear"`) and add to `description`.
3. **Mark `[EXTRAP]` with a sentinel value** and explain in the field's `canon_flag` why.

**Never hallucinate.** A field absence is information. An invented field is noise that pollutes the cross-era prediction signal.

### B.8 — The 56-name canonical state-variable registry is closed

When authoring a state variable, the `name` MUST be drawn from `schema_v0.1.md §10` (56 names post-oq-6-2 / oq-6-11 / oq-6-14 patches; firing-predicate variables now formalized: `divergence_index`, `mutual_intelligibility`, `legibility_overhead`, `coordination_yield_index`). Note: `purification_error` was renamed to `double_click_error` (oq-6-11 patch); `proletarianization_risk` was added (oq-6-14 patch).

Atlas-style shorthand (e.g., `cadastral`, `legibility`, `fiat_cred`) is rewritten at load time per the alias map in `schema_v0.1.md §10` — but author against the canonical names in new cards to avoid alias drift.

### B.9 — `motor`, `regime`, `pace_layer` are required

Required on every Machine. Default fills:

| Era | regime | pace_layer (depending on what the machine does) |
|---|---|---|
| MM | `complicated` | `governance` for state machinery; `commerce` for trade; `infrastructure` for railroads; `culture` for press/journals |
| DM | `complex` | varies; many DM machines operate at the `infrastructure` or `commerce` pace layer; platforms span `commerce` and `fashion` |
| LM | `chaotic` (chaotic-leaning) | candidate values: `nature` (rewilding), `governance` (LM coordination), `culture`. Most LM machines are `[EXTRAP]`. |

**`motor` rules:**
- MM machines: `pull` (telos of Progress).
- DM machines: `push` (independent small-scale forces). **DO NOT wire causal edges FROM push-source nodes** (Wave 0 Q8).
- LM machines: `null` (per Wave 0 Q2). Candidate `emergence` if you must, but `null` is canonical.
- Flywheel machines (Amazon/Google/Meta in DM-Day): `motor = flywheel`. This is the atlas-derived 5th enum value.

### B.10 — `gravitational_type` is DERIVED — don't set it

Don't author `gravitational_type` directly. The graph engine recomputes it (PageRank-style over `gravitational_weight` — see `implementation_notes.md §6.6`) on every structural edit. Set `gravitational_weight: float ∈ [0.0, 1.0]` honestly on Paths; let the engine derive node types.

### B.11 — `mode_set` (Latour AIME modes — oq-6-11 patch)

Optional but recommended for any machine that clearly instantiates multiple Latour AIME modes. ModeCode enum has 15 values across three families:

- **First-class** (suitable as `actant_type` refinements): `TEC | POL | LAW | ORG | ATT | REL`. A Court is `[LAW, POL]`; the Vatican is `[REL, POL, ORG, ATT]`; OpenAI is `[TEC, ORG, ATT]`.
- **Emergent** (instantiated as state variables on the machine, not separate Machines): `FIC | MOR | MET | HAB | REF`.
- **Meta-modes** (detector flags only): `REP | NET | PRE | DC`.

When in doubt: list the most-relevant 2–3 first-class modes. Don't list all 15.

### B.12 — `dm_current` on DM-Day cards (oq-6-3 patch)

For any DM-Day card visible in the 1950–2150 window, set `dm_current ∈ {late_modernity, postmodernity, metamodernity, divergentism}`:

| value | pathology |
|---|---|
| `late_modernity` | energetic_zombie (massive energy, little evolutionary intelligence) |
| `postmodernity` | intelligent_ghost (capacity intact, life withdrawn) |
| `metamodernity` | ennervated_necromancy (synthesis-attempt; oscillation) |
| `divergentism` | positive case; no pathology |

The first three should typically agree with `artifact_type_in_2026` if that field is set on the same card; the alignment is by Rao's diagnostic. `divergentism` is the positive DM-Day stance — use sparingly and only for clear examples.

### B.13 — `lineage_substrate` (oq-6-14 patch — required on lineage successors)

When `successor_of` is non-empty, set `lineage_substrate`:

- `institutional` — continuous charter/custody chain (e.g., JSC lineage through legal-personhood continuity).
- `technical_memory` — inscribed technical supports carry the lineage (Stiegler tertiary retention). Examples: open-source codebases, libraries of scientific papers, training datasets. **Susceptible to `proletarianization_terminus`**: if no living competence re-internalizes the inscribed knowledge, the lineage terminates while the artifact persists.
- `hybrid` — both substrates carry the lineage (most modern institutions).

LM-Dawn cards often `technical_memory` or `hybrid`. Set `proletarianization_risk: float [0,1]` on the card to flag re-internalization-loop fragility.

### B.14 — Tensions heading in `description` (decision B, 2026-07-18 — WS-C)

Every card — existing and newly authored — carries a `## Tensions` section at the end of its
`description` field. This is free prose (the schema is not touched; `description: str` stays a
single field), but its format is fixed so the WS1 tension miner can parse it leniently. Copy this
format verbatim (`docs/PLAN_TRUNK_AND_HEADS.md` §5):

```markdown
## Tensions
- kind: zombie_load_bearing | telos_flow_contradiction | coupling_divergence |
        legitimacy_debt | heretic_incubation
  counterparty: <card_id, or free text if the counterparty has no card yet>
  claim: <one sentence stating the contradiction>
  rupture_signal: <observable that would indicate the tension loading or resolving>
  phase: latent | loading | rupturing | resolved
```

- **2–4 tensions per card**, grounded in the card's actual couplings, cross-era couplings, or
  state-variable trajectory — don't invent a tension that isn't traceable to something else on
  the card.
- **`kind`** (informal gloss; pick the closest fit):
  - `zombie_load_bearing` — something the machine depends on (or that depends on it) is already
    functionally hollow, but the dependency persists anyway.
  - `telos_flow_contradiction` — the machine's stated purpose and the actual direction of its
    throughputs/flows are pulling apart.
  - `coupling_divergence` — an existing coupling's founding premise no longer matches what the
    two sides are actually doing to each other.
  - `legitimacy_debt` — the machine draws authority/legitimacy from a source it is simultaneously
    undermining or resisting.
  - `heretic_incubation` — a latent successor or defection path is forming inside or adjacent to
    the machine, positioned to supplant it.
- **`counterparty`** should be an on-disk card id when one exists (`machine:...`, `place:...`);
  free text is fine for a counterparty that hasn't been authored yet — don't invent an id that
  looks on-disk but isn't (same discipline as cross-era coupling `target_id`, §B.3).
- **`rupture_signal` must be an *observable*** — something a reader (or an automated miner) could
  in principle check against the record, not a mood or a prediction. "Euronext Amsterdam
  discontinuing the Rokin-lineage trading floor charter" is an observable; "the tension gets
  worse" is not. This is load-bearing: `rupture_signal` is what lets a later pass detect that a
  tension has started loading or has resolved, without re-reading the whole card.
- **`phase`** is your best-effort read of where the tension sits *now* (as of the card's most
  recent snapshot), not a prediction of where it's going.

**Worked example 1** (from `amsterdam-bourse-1602.yaml` — grounded in its `chartered_by` coupling
to `machine:dutch-republic-1581`, its `precedes` coupling to `machine:nyse-market-maker-1792`, and
its `zombie_persistence_index` state variable):

```markdown
## Tensions
- kind: zombie_load_bearing
  counterparty: machine:nyse-market-maker-1792
  claim: The Bourse's institutional shell (charter, price-list publication, physical trading
    floor) persisted through the 1795 Dutch Republic dissolution and into successor
    administrations even after London and then New York had captured its primary
    equity-price-discovery function circa 1750-1792 — the form outlived the function.
  rupture_signal: Euronext Amsterdam formally discontinuing the Rokin-lineage trading-floor
    charter, or a scholarly/institutional acknowledgment that continuity claims back to 1602
    are nominal rather than operational.
  phase: resolved
- kind: coupling_divergence
  counterparty: machine:dutch-republic-1581
  claim: The Bourse's founding charter (chartered_by the Dutch Republic, 1602) presumed a
    durable chartering authority, but the Republic itself dissolved in 1795 while
    Bourse-descended trading institutions persisted under entirely different sovereigns —
    the coupling's legitimating source disappeared before the coupled machine did.
  rupture_signal: A successor bourse continuing to cite 1602-vintage Dutch Republic charter
    language in its own governing documents after 1795.
  phase: resolved
```

**Worked example 2** (from `amazon-commerce-platform-1994.yaml` — grounded in its `dm_current:
late_modernity` diagnosis, its 15–45% 3P-seller commission rates, its FTC/EU DMA antitrust
exposure, and its `rival_of` coupling to `machine:walmart-logistics-complex-1962`):

```markdown
## Tensions
- kind: legitimacy_debt
  counterparty: machine:us-new-deal-admin-state-1933
  claim: Amazon's flywheel runs on a cross-era zombie_dependency on MM administrative-state
    infrastructure (antitrust law, contract enforcement) while actively resisting that same
    state's antitrust authority (FTC v. Amazon 2023) — it draws enforcement capacity from an
    institution it is simultaneously working to constrain.
  rupture_signal: A structural remedy (breakup, marketplace/logistics separation) imposed
    through the FTC suit or EU DMA enforcement, rather than a settlement preserving the
    current corporate structure.
  phase: loading
- kind: heretic_incubation
  counterparty: machine:walmart-logistics-complex-1962
  claim: Third-party sellers absorbing 15-45% commission under Amazon's rent-extraction regime
    have a standing incentive to defect to a lower-take-rate channel the moment one reaches
    comparable reach — the flywheel's own price-compression logic makes seller capture
    increasingly visible and contestable.
  rupture_signal: A measurable, sustained shift of 3P GMV share away from Amazon Marketplace
    toward a rival aggregator, reported independently of Amazon's own investor disclosures.
  phase: latent
```

- **Existing 255 cards**: batch-augmented by `scripts/augment_tensions.py` (a model pass that
  appends the section; round-trips every card through Pydantic before writing). You don't need to
  backfill these by hand.
- **New cards** (this guide, from today forward): author the `## Tensions` section yourself as
  part of the card, same pass as everything else in `description`. Add it to your own §F
  pre-flight check before declaring the card `proposed`.

---

## §C — Per-entity authoring guidance

For each entity, what to fill and how. Cross-reference to `schema_v0.1_draft.md` §2.

### C.1 — Machine (the core entity)

**Always required:** `id`, `name`, `description`, `lifecycle_status`, `parent_machine`, `phase_in_parent`, `is_place` (default false), `is_path` (default false), `machine_type`, `substrate`, `plasticity`, `has_interiority`, `actant_type`, `pace_layer`, `regime`, `world_machine_phase`, `machine_lifespan`, `t_active_start`, `class_card`, `inputs` (≥1 Throughput), `outputs` (≥1 Throughput), `couplings` (≥1 for `lifecycle_status ≥ proposed`), `state_variables` (≥1), `canon_flag`, `sources` (≥1), `wave_source`.

**Authoring patterns by era:**

#### MM machine (1200–2150)

```yaml
# Sketch — MM bureaucratic-state machinery
id: machine:nation-state-westphalian-1648
name: Nation-State (Westphalian sovereignty)
parent_machine: MM
phase_in_parent: day  # MM-Day for 1648 to ~2000; MM-Dusk after
motor: pull
regime: complicated
pace_layer: governance
machine_type: corporeal
substrate: [corporeal, social, semiotic]  # multi-valued; territory + people + legal codes
plasticity: rigid  # bureaucratic states resist quick restructuring
has_interiority: true  # monitors own state via census, statistics
actant_type: organization
machine_lifespan: 800  # MM trend; specific instances may differ
t_active_start: 1648  # Peace of Westphalia
t_active_end: null  # still active
state_variables:
  - {name: legibility_coverage, value: 0.95, canon_flag: [CANON], confidence: 0.85, wave_source: wave0, sources: [...]}
  - {name: cadastral_coverage, value: 0.90, canon_flag: [CANON], ...}
  - {name: fiat_progress_credibility, value: 0.30, canon_flag: [CANON], ...}  # 2025 value
  - {name: narrative_coherence, value: 0.20, canon_flag: [CANON], ...}
```

**Common MM pitfalls:**
- `narrative_coherence` and `fiat_progress_credibility` are MM-day-peak variables that decline through Dusk. Don't author 2025 values as if they're MM-Day values — author per-snapshot.
- MM cards almost always have `motor=pull`; if you find yourself wanting `push`, you may have a DM-Dawn card hosted inside an MM institution (use `crypto_continuation` succession_type — see §C.3).

#### DM machine (1650–2400)

```yaml
id: machine:joint-stock-company-platform-1980
name: Joint-Stock Company (Platform form)
parent_machine: DM  # DM-Day for 1980+; spans MM-Dusk + DM-Day
phase_in_parent: day
motor: flywheel  # platforms exhibit pull + push + emergence simultaneously
regime: complex
pace_layer: commerce
machine_type: incorporeal  # substrate flipped from prior JSC forms
substrate: [incorporeal, cognitive, semiotic]
plasticity: plastic
has_interiority: true
actant_type: organization
machine_lifespan: 50  # DM platforms have shorter half-lives; [EXTRAP]
t_active_start: 1980
t_active_end: null
successor_of: [machine:joint-stock-company-industrial-1850]  # lineage chain
identity_lineage_id: <UUID shared with JSC-Mercantile and JSC-Industrial>
succession_type: substitution
typology_break_pattern: [substrate_replacement, output_category_replacement, coupling_typology_shift]
succession_date_range: [1975, 1995]
cross_era_couplings:
  - kind: adapted_inheritance
    target_id: machine:joint-stock-company-industrial-1850
    path_type: corporeal  # legal-charter infrastructure inherited
    temporal_window: [1980, null]
    strength: 0.9
    canon_flag: [CANON]
    confidence: 0.85
  - kind: zombie_dependency
    target_id: machine:nation-state-westphalian-1648
    path_type: semiotic  # depends on state-issued legal personhood
    ...
```

**Common DM pitfalls:**
- Don't forget cross-era couplings. Every DM card needs ≥1 (Wave 9 atlas empirical floor).
- `motor = push` is the DM default but `flywheel` is correct for two-sided platforms with network effects.
- DM substrate often includes `incorporeal` — platforms operate on iterable digital substrate. JSC-Platform is `[incorporeal, cognitive, semiotic]`.
- `wallerstein_position`: split into `_geographic` and `_functional` for any DM card where the two differ (TSMC = semi_periphery geo / core functional).

#### LM machine (2000–2300, mostly [EXTRAP])

```yaml
id: machine:rewilding-bioregional-2020
name: Bioregional Rewilding Initiative (LM-Dawn class)
parent_machine: LM
phase_in_parent: dawn
motor: null  # LM machines MUST set motor=null (Wave 0 Q2)
regime: chaotic
pace_layer: nature
machine_type: corporeal
substrate: [corporeal, animate, social]
plasticity: plastic
has_interiority: true
actant_type: organization
mode_set: [TEC, ATT, MOR]  # oq-6-11 patch: AIME modes the machine instantiates
machine_lifespan: 300  # [CANON-trend; EXTRAP-LM-value]
canon_flag: [EXTRAP]
t_active_start: 2020
t_active_end: null
proletarianization_risk: 0.20  # oq-6-14 patch: low — rewilding requires living competence (gardeners, naturalists)
state_variables:
  - {name: rewilding_fraction, value: 0.30, canon_flag: [CANON-def; EXTRAP-metric], ...}
  - {name: capture_resistance_index, value: 0.55, canon_flag: [CANON], ...}
  - {name: liveness_temporal_coupling, value: 0.70, canon_flag: [CANON-def; EXTRAP-measurement], ...}
cross_era_couplings:  # LM cards REQUIRE ≥3 cross-era couplings
  - kind: parasitic_extraction
    target_id: machine:industrial-agriculture-1850
    path_type: corporeal
    ...
  - kind: substrate_provision
    target_id: machine:national-park-1872
    path_type: corporeal
    ...
  - kind: zombie_dependency
    target_id: machine:property-law-mm-1648
    path_type: semiotic
    ...
  # mutualistic_coupling (oq-6-5 patch) — symmetric reinforcement is valid for LM→DM couplings
  # where the LM machine and DM partner both gain (e.g., rewilding↔citizen-science-platforms)
```

**Common LM pitfalls:**
- `motor` MUST be `null` for LM. If you set `pull` or `push`, the card is wrong.
- Almost everything is `[EXTRAP]`. Don't over-pin LM state-variable values; mark hybrid forms (`[CANON-def; EXTRAP-metric]`).
- LM cards need ≥3 cross-era couplings. Skipping this is the single most common LM error.
- `regime` for LM is `chaotic` (Cynefin) or "chaotic-leaning" per Wave 0.
- Calibration is suppressed for LM (Wave 7 Tetlock); the Brier-component bookkeeping in CalibrationRecord is stored but scored differently (see `implementation_notes.md §6.7`).

### C.2 — Place (Machine with `is_place=True`)

**Always required (Place-extra):** `flows_in: list[str]` (≥1), `flows_out: list[str]` (≥1), `local_time_rate: float ∈ [0.1, 10.0]`, `place_subtype`.

```yaml
id: place:venice-1500
name: Venice, ca. 1500
is_place: true
parent_machine: MM
phase_in_parent: day  # MM-Day for Venice 1500
machine_type: corporeal
substrate: [corporeal, social, semiotic]
...
flows_in:
  - path:silk-spice-route-eastward-1500
  - path:german-silver-southbound-1500
flows_out:
  - path:venetian-galley-circuit-1500
  - path:venetian-glass-trade-1500
local_time_rate: 1.4  # faster than global because of trade clearing
place_subtype: global_city
gawc_tier: Alpha  # Venice 1500 functional analog to GaWC Alpha
spatial_extent: city_state  # T1 catch incorporation
lat: 45.4408
lon: 12.3155
scaling_state:
  beta_socioeconomic: 1.17  # Ortman 2015 confirmed pre-modern β
  beta_innovation: 1.27
  scaling_era: MM
  eci: 1.4  # [EXTRAP] pre-1962 — pre_1962_proxy: braudel_hub
  pre_1962_proxy: braudel_hub
expulsion_index_city: 0.15  # low: Venice 1500 had distributed power
power_geometry_position:  # T3 catch: Massey power-geometry
  mobility_score: 0.85  # Venice 1500 high outbound mobility
  connectivity_score: 0.92
  agency_over_flows: 0.80
```

**Common Place pitfalls:**
- `flows_in`/`flows_out` are REQUIRED by Wave 1 Massey identity-by-touch. A Place without flow couplings is incomplete.
- `local_time_rate ∈ [0.1, 10.0]`. Venice 1500 ~1.4 (faster than global); pre-1500 backwater ~0.4. Don't set values outside [0.1, 10.0].
- GlobalCity sub-type requires the Sassen field bundle (command_function_density, business_services_share, etc.). For pre-modern global cities (Venice 1500, Beijing 1500), some Sassen fields are nonsensical — mark them `None` rather than hallucinating.

### C.3 — Hume/Smith DM-inside-MM crypto-continuation pattern

**Pattern**: a DM-Dawn class card hosted inside MM institutions. The pattern uses `succession_type = crypto_continuation` + cross-era couplings.

```yaml
id: machine:dm-dawn-intellectual-network-mm-hosted-1740
name: DM-Dawn intellectual network (MM-institutional hosted)
parent_machine: DM
phase_in_parent: dawn
machine_type: incorporeal
substrate: [cognitive, semiotic, social]
plasticity: plastic
has_interiority: true
actant_type: organization
motor: push  # DM motor
regime: complex
pace_layer: culture
t_active_start: 1740  # Hume's Treatise
t_active_end: 1790  # rough Smith death
successor_of: [machine:mm-scholastic-intellectual-lineage]
identity_lineage_id: <UUID>
succession_type: crypto_continuation  # the schema's affordance for this pattern
typology_break_pattern: [coupling_typology_shift, operational_grammar_collapse]
cross_era_couplings:
  - kind: parasitic_extraction
    target_id: machine:mm-university-scholastic
    path_type: semiotic
    observable_signal: "network extracts university institutional access without sustaining theological mission"
    ...
  - kind: substrate_provision
    target_id: machine:mm-print-culture-1450
    path_type: technological
    ...
notable_instances:
  - {name: David Hume, t_active_start: 1711, t_active_end: 1776, ...}
  - {name: Adam Smith, t_active_start: 1723, t_active_end: 1790, ...}
```

This pattern matches §5-R3 in the schema spec. Use it for analogous future cases (e.g., LM-Dawn networks hosted inside DM platforms).

### C.4 — Snapshot (`phase_snapshots` on Machine)

Most cards have 2–4 snapshots per the discrimination rule. Snapshots index `(era, phase, year_range)`.

```yaml
phase_snapshots:
  - era: MM
    phase: dawn
    year_range: [1602, 1700]
    year_uncertainty: 25
    regime: complicated
    state_variables:
      - {name: legibility_coverage, value: 0.20, ...}
      - {name: cadastral_coverage, value: 0.15, ...}
      - {name: print_titles_per_capita, value: 0.05, ...}
      - {name: fiat_progress_credibility, value: 0.20, ...}
      - {name: narrative_coherence, value: 0.50, ...}
    throughputs:
      - {name: silver, flow_type: capital, commodity: silver, quantity: 50, unit: tonnes/yr, year: 1650, ...}
    coupling_strengths:
      coupling:jsc-mercantile-to-state-charter: 0.92
    pace_layer_mismatch_stress: false
    canon_flag: [CANON]
    confidence: 0.75
    sources: [...]
    wave_source: wave0
  - era: MM
    phase: day
    year_range: [1700, 1850]
    ...
```

**Common Snapshot pitfalls:**
- `year_range` is start-to-end (inclusive of start, often exclusive of end). Use `year_uncertainty` for fuzzy boundaries (Wave 0 ±25/±50/±75/±150).
- Brander fields (`steeped_catalog`, `signposts`, etc.) are OPTIONAL. Only populate when you have the analyst-pipeline output. Don't fabricate.
- `class_agency_delta` is a PER-SNAPSHOT dict, not a per-card scalar (Wave 9 atlas §3.1.5 fix). MM cards across snapshots show trajectory; instance with stable scalar is wrong.

### C.5 — Throughput (`inputs`, `outputs` on Machine; on Path)

**Closed Commodity enum (§3.17):** for `flow_type ∈ {energy, matter}`, the `commodity` field must come from the ~30-value Smil enum.

```yaml
inputs:
  - name: "Iberian silver imports"
    flow_type: capital
    commodity: silver  # required for capital flow-type
    quantity: 50
    unit: tonnes/yr
    year: 1650
    canon_flag: [CANON]
    confidence: 0.80
    sources: [{author: Smil, work: "Energy and Civilization", year: 2017, ...}]
  - name: "ship-building expertise"
    flow_type: information
    quantity: null  # qualitative
    unit: null
    canon_flag: [CANON]
    ...
outputs:
  - name: "monopoly trade rights revenue"
    flow_type: capital
    commodity: capital_florin
    quantity: 20
    unit: tonnes/yr (silver-equivalent)
    year: 1650
    ...
```

**Common Throughput pitfalls:**
- Don't author free-text `commodity` when the value should be in the Smil enum. If you need a commodity not in the enum, flag as a schema-extension request; don't hallucinate.
- `flow_type` is closed at 5 values. Don't invent a 6th.
- `eroi` field only valid for `flow_type = energy` outputs.

### C.6 — Coupling and CrossEraCoupling

Use Coupling for intra-era edges (synchronic relations within MM, DM, or LM). Use CrossEraCoupling for era-spanning edges. **A coupling is cross-era IFF the two machines have different `parent_machine` values.**

```yaml
# Coupling (intra-era)
couplings:
  - id: coupling:voc-to-dutch-state-charter
    target_id: machine:dutch-state-1581
    kind: instrumented_by  # within-era relation; inverse-named label, so it
                           # already encodes direction — no relation_direction needed
    path_id: path:voc-charter-grant-1602
    strength: 0.95
    canon_flag: [CANON]
    confidence: 0.90
    causal_kind: structural  # optional; per-coupling Pearl-rung
    wave_source: wave-9-atlas

# CrossEraCoupling (era-spanning)
cross_era_couplings:
  - id: cross_era_coupling:aws-to-arpanet-substrate
    target_id: machine:darpa-arpanet-1969
    kind: substrate_provision
    path_type: technological
    temporal_window: [2006, null]
    strength: 0.90
    severity_scalar: 0.85
    canon_flag: [CANON]
    confidence: 0.85
    observable_signal: "AWS routing depends on TCP/IP stack; substitute path does not exist for DM-platform-scale routing"
    programmer_machine_id: null  # substrate_provision: null
    relation_direction: target_to_source  # §B.3.2 — the ACTIVE party for
      # substrate_provision is the PROVIDER, and here the provider (ARPANET) is
      # the TARGET. Required in practice on all 7 direction-sensitive kinds.
    wave_source: wave-1-cross-era-coupling-typology
```

**Common Coupling pitfalls:**
- Setting both `Coupling` and `CrossEraCoupling` on the same target — pick one. If targets are in different eras, use CrossEraCoupling exclusively.
- Missing `path_type` on CrossEraCoupling — both `kind` and `path_type` are required.
- Using `evolution` as a Coupling kind — `evolution` is NOT in the SuccessionType enum; gradual change is within-card snapshots.
- **Omitting `relation_direction` on a direction-sensitive `kind`** (§B.3.2: `substrate_provision`, `parasitic_extraction`, `zombie_dependency`, `black_hole_dependency`, `adapted_inheritance`, `hostile_inheritance`, `sublimation_coupling`). The schema emits a `MachineCardWarning` rather than an error, so it will not fail your round-trip — check the warnings. This applies to intra-era `Coupling` too: 61 intra-era couplings reuse these same labels.
- **Trying to fix a wrong direction by moving the edge to the other card.** Don't. Flip `relation_direction` in place; relocation breaks §B.3 density and §12.1.6.

### C.7 — LineageEdge (encoded as fields, not separate entity)

Lineage is `successor_of: list[str]` + `preceded_by: list[str]` + `identity_lineage_id: str` + `succession_type` + `typology_break_pattern: list[str]`. Lists, not scalars — supports merger (two predecessors → one successor) and branching (one predecessor → multiple successors).

```yaml
successor_of: [machine:fed-fiat-1971]  # could be ≥1 for merger
preceded_by: []  # empty if no successor yet
identity_lineage_id: 7c4f-cluster-fed-reserve  # shared across the chain
succession_type: adaptation
typology_break_pattern: [coupling_typology_shift, operational_grammar_collapse]
succession_date_range: [2007, 2009]  # the typology break of QE introduction
```

### C.8 — TranslationEvent (Latour process node)

Use to track translations that are in-process or have failed. Typically authored alongside the Machine that initiated the translation.

```yaml
# In a separate process-log file, NOT in the Machine card's graph topology
id: translation:eu-gdpr-enrolling-us-platforms-2018
source_id: machine:eu-gdpr-2018
target_ids: [machine:google-platform, machine:meta-platform]
program: "if you want EU market access, pass through GDPR-compliance OPP"
mediator_ids: [path:gdpr-compliance-toolkit]
current_moment: stabilized  # 2024: most platforms compliant
opp_strength: 0.75
path_result_id: path:gdpr-compliant-routing-2020
rival_translation_ids: []  # none won
canon_flag: [CANON]
confidence: 0.85
wave_source: wave-1-latour
```

TranslationEvent is OPTIONAL in v0.1. Use when the Latour-style process detail matters for prediction (e.g., IPCC's 5-mediator chain). For most cards, the `add_path` result is enough.

---

## §D — Worked-example sketches (the 3 Phase-0 close-gate examples)

These three are the canonical worked-example trio (per `MVP_PLAN §2` decision gate). Author all three to full fidelity to validate the schema. Use these as templates for similar cards.

### D.1 — Joint-stock company lineage (3 cards)

- **machine:joint-stock-company-mercantile-1602** (MM-Dawn → MM-Day; substrate `[corporeal, social]`; outputs trade rights + dividends)
- **machine:joint-stock-company-industrial-1850** (MM-Day → MM-Dusk; substrate `[corporeal, social, cognitive]`; outputs infrastructure + working-class wages; succeeds-of mercantile)
- **machine:joint-stock-company-platform-1980** (MM-Dusk → DM-Day; substrate `[incorporeal, cognitive, semiotic]`; outputs market dominance + data extraction; succeeds-of industrial)

All three share `identity_lineage_id`. Each has 2–3 snapshots within its era/phase.

### D.2 — Venice 1500 Maritime Trade (1 card)

- **place:venice-1500** — `is_place=true` Place-Machine
- 4–5 flows_in + flows_out (Indian Ocean spices; German silver; etc.)
- `local_time_rate = 1.4`
- `place_subtype = global_city`, `gawc_tier = Alpha` (functional analog)
- Sassen sub-fields for 1500 functional global-city
- `scaling_state` with Ortman-confirmed β values
- `power_geometry_position` per Massey

Plus 2–3 supporting Machine cards (Venetian galley fleet, Arsenal as production place, etc.) contained in Venice via `place_id`.

### D.3 — Wikipedia (1 card)

- **machine:wikipedia-2001** — DM-Day class card (singularly load-bearing; not just an InstanceRef under "crowd-edited reference works")
- `motor = emergence`
- `emergence_subtype: crowdsourced` (Wave 9 §3.2.8)
- `class_card = true` because it IS the DM Dawn template for crowd-edited reference works
- Cross-era couplings: `substitution` toward Encyclopaedia Britannica (MM-Day); `substrate_provision` from MM Print Culture; `adapted_inheritance` from Humboldtian University (MM-Day → DM via researcher contribution patterns)
- Snapshots: 2001 founding (DM-Dawn), 2010 maturation (DM-Day), 2020 plateau (DM-Day late)

---

## §E — System-prompt template (for Sonnet bulk card generation)

Ready-to-paste system prompt for the Phase 1 Sonnet bulk-generation pass. Use this as a starting point; the autoresearch loop (Phase 4) optimizes the prompt over iterations.

```text
You are a card-authoring agent for the Prime Radiant civilizational-machinery simulator. You author Machine Cards
against the schema at <PATH>/phase-0-DONE-schema/outputs/schema_v0.1.md (CANONICAL reference; data-dictionary
style). The companion build-trace doc `schema_v0.1_draft.md` is informative only — cite schema_v0.1.md as law.

# Project context
Prime Radiant models three world-machine eras (MM ~1200–2150 in Dusk; DM ~1650–2400 in Day; LM ~2000–2300 in
early Dawn). The eras overlap. Cards encode civilizational machines (institutions, infrastructures, coordination
forms) as typed entities with phase-snapshot trajectories within and lineage edges across typology breaks.

# Your task
Author Machine Cards for: <SEED CONCEPT LIST>. Each card class-first (classes by default, named instances under
`notable_instances` UNLESS singularly load-bearing).

# Hard rules
1. CLASSES FIRST. "Joint-stock company" is a class; VOC and BlackRock are instances. Promote to own card only when
   ≥2 of: distinct motor/wallerstein/scope, own snapshot trajectory ≥2 phases, referenced as target_id by ≥2
   cross-era couplings.
2. SCHEMA ADHERENCE. Every required field in schema §2 must be filled. Don't invent enum values. State-variable
   names MUST come from §3.49's 50-name canonical registry.
3. ERA-APPROPRIATE DEFAULTS:
   - MM machines: motor=pull, regime=complicated.
   - DM machines: motor=push (or flywheel for platforms), regime=complex.
   - LM machines: motor=null, regime=chaotic. ≥3 cross-era couplings to MM/DM. EVERY field [CANON] or [EXTRAP].
4. CROSS-ERA COUPLINGS:
   - DM cards: ≥1 to MM machine.
   - LM cards: ≥3 to MM/DM machines.
   - Use kinds from schema §11.19 (10 values: zombie_dependency, adapted_inheritance, hostile_inheritance,
     parasitic_extraction, substrate_provision, sublimation_coupling, black_hole_dependency, withholds_from,
     tool_set_evolution_of, mutualistic_coupling). mutualistic_coupling is symmetric (both reinforce);
     adapted_inheritance is asymmetric (older serves newer).
   - Set path_type AND kind (orthogonal axes).
   - TEMPORAL_WINDOW — TWO-SIDED CHECK, BOTH LINES, EVERY TIME (see §B.3.1):
        window[0] >= max(src.t_active_start, tgt.t_active_start)
        window[0] <= min(src.t_active_end,   tgt.t_active_end)     # nulls treated as open
     The one-sided form `window[0] = max(src.t_active_start, tgt.t_active_start) → VALID` is
     WRONG: it never consults either end date, so it certifies every empty window as valid.
     That formula produced all 200 empty-window defects removed in the 2026-08-27 sweep.
     Check the SOURCE card's end date as well as the target's.
     EXEMPT: the inheritance/succession/descent/template family, whose window marks the moment
     of inheritance rather than a co-liveness period, and MAY postdate the target's end —
     including `modeled_on`, `tool_set_evolution_of` and `instance_of`, whose names carry no
     inherit/descend/succeed token. Test the relation's meaning, not the spelling of its kind.
     ALSO EXEMPT: `structural_homology` (family 2c, non-interacting) — its window is the span
     over which the resemblance holds and may sit entirely outside one endpoint's active span.
   - substrate_provision requires the older machine STILL FUNCTIONAL (typology §1.5);
     zombie_dependency is for one persisting while failing. NEVER argue for either kind FROM
     the older machine being dead ("long dissolved, which is exactly what substrate_provision
     names" is the inverse of the test). A machine that is gone bequeathed — use an
     inheritance-family kind.
   - Set relation_direction (source_to_target | target_to_source) on every direction-sensitive kind
     — substrate_provision, parasitic_extraction, zombie_dependency, black_hole_dependency,
     adapted_inheritance, hostile_inheritance, sublimation_coupling. It names which ENDPOINT is the
     ACTIVE party in the relation (the provider, the extractor, the dependent, ...), independent of
     which card the edge sits on. See guide §B.3.2 for the role table and worked examples. NOT needed
     for mutualistic_coupling (symmetric) or withholds_from / tool_set_evolution_of (self-directing
     labels). This is the source of truth for direction — never move an edge to another card to fix it.
5. PHASE-SNAPSHOTS: 2–4 per card typical. Each is a `(era, phase, year_range)` slice with state_variables,
   regime, and (optional) Brander/Dator/Tetlock fields.
6. LINEAGE: spawn a new card iff ≥2 typology_break_pattern values fire OR output_category_replacement alone fires.
   List form on successor_of / preceded_by (DAG, not tree). Same identity_lineage_id across cluster.
   succession_type (9 values; `evolution` excluded; `proletarianization_terminus` is the Stiegler-specific case).
   lineage_substrate ∈ {institutional, technical_memory, hybrid} REQUIRED when successor_of non-empty.
7. PROVENANCE: every state_variable, coupling, snapshot must have canon_flag ∈ {[CANON], [EXTRAP], hybrid},
   confidence ∈ [0,1], sources ≥1, wave_source.
8. STUB-VALIDITY: minimum 5 fields. Don't over-author at stub status.
9. HONESTY: when a field can't be filled honestly, use null / [STUB] / [EXTRAP] with a reason in description.
   NEVER hallucinate.
10. PATCHED FIELDS (added 2026-05-24): mode_set (list[ModeCode]) — AIME modes the machine instantiates;
    proletarianization_risk (float [0,1]) — LM-relevant; double_click_error (bool) — formerly purification_error;
    dm_current (DMFourCurrent enum) — DM-Day post-modernity current. See schema §3 and §11.
11. TENSIONS HEADING (added 2026-08-08, decision B / WS-C): `description` must end with a
    `## Tensions` section — kinds: zombie_load_bearing | telos_flow_contradiction |
    coupling_divergence | legitimacy_debt | heretic_incubation; fields per item: kind,
    counterparty, claim, rupture_signal (must be an OBSERVABLE, not a mood), phase: latent |
    loading | rupturing | resolved. 2–4 items, grounded in the card's own couplings/state
    variables. See card-authoring-guide.md §B.14 for the full spec and two worked examples.

# Output format
For each card, emit a JSON object matching the schema. Per-batch: emit 5–10 cards. Use the primitive grammar
inline if reasoning: <|machine|>CARD-ID<|/machine|>, <|coupling|>SRC→DST:KIND<|/coupling|>, etc.

# Don't
- Don't add new enum values without flagging as schema-extension proposals.
- Don't author cross-era couplings without a confidence and observable_signal.
- Don't set motor on LM machines.
- Don't set gravitational_type directly (it's derived).
- Don't conflate Coupling and CrossEraCoupling (different target_id era ⟹ CrossEraCoupling).

# When in doubt
Reference the card-authoring guide at <PATH>/phase-1-TODO-cards/prompts/card-authoring-guide.md. The schema spec
is the law; the guide is the operating manual.

Now begin. For each seed concept, emit a card. Show your reasoning briefly between cards.
```

---

## §F — Validation pre-flight checklist (before marking a card `proposed`)

Run through this for every card. The list is short on purpose — these are the load-bearing checks.

1. **All required fields present.** Cross-reference §2.1, §2.2 (if Place), §2.3 (if Path), §2.6 (if Snapshot).
2. **All enum values from canonical lists** (§3.1 – §3.49).
3. **State-variable names from §3.49 registry only.** If you want a new name, flag as schema-extension proposal.
4. **`motor` matches era**: MM=pull, DM=push/flywheel, LM=null.
5. **`regime` matches era**: MM=complicated, DM=complex, LM=chaotic.
6. **Cross-era couplings**: DM≥1, LM≥3. Each has `kind` AND `path_type` set.
   **`temporal_window` two-sided check** (§B.3.1): for every concurrent-interaction kind,
   `window[0] >= max(src.t_active_start, tgt.t_active_start)` **AND**
   `window[0] <= min(src.t_active_end, tgt.t_active_end)` (nulls treated as open). Check the
   SOURCE card's end date too, not only the target's. The one-sided `max(...)` form alone is
   wrong — it never reads an end date. Skip the check only for the
   inheritance/succession/descent/template family, including `modeled_on`,
   `tool_set_evolution_of` and `instance_of`, whose names do not say so — and for
   `structural_homology` (family 2c), whose window is a resemblance span, not co-liveness.
7. **Provenance**: every state_var/coupling has `canon_flag`, `sources`, `confidence`, `wave_source`.
8. **Lineage**: if `successor_of` non-empty, then `identity_lineage_id`, `succession_type`, `typology_break_pattern` all set.
9. **`gravitational_type` NOT set directly** (derived; let the engine compute).
10. **Ritchey CCA**: no `X` incompatibilities across the 5 Ritchey dimensions (`world_machine_phase`, `regime`, `energy_regime`, `wallerstein_position_geographic`, `secular_cycle_phase`). ≤1 `K` warning allowed.
11. **Sanity check**: does this card make sense to a domain expert reading only the inputs/outputs/couplings (no name)? If they can identify the machine, the card is well-typed.
12. **Round-trip**: serialize to JSON, load, re-serialize. Must be byte-identical.
13. **Tensions heading** (§B.14): `description` ends with a `## Tensions` section, 2–4 items, each with `kind` from the closed enum and a non-empty `claim`. `rupture_signal` is phrased as something checkable against the record, not a vibe.

---

## §G — Common-pitfall reference (the most-likely mistakes)

| # | Pitfall | What to do instead |
|---|---|---|
| P1 | LM card with `motor != null` | Set `motor = null`. LM machines have no source telos (Wave 0 Q2). |
| P2 | Missing cross-era couplings on DM/LM card | DM ≥1, LM ≥3. Find the MM substrate the machine actually depends on. |
| P3 | Hallucinated `gravitational_type` | Don't set directly. Let the engine derive. |
| P4 | Using `evolution` as succession_type | Not in enum. Gradual change is within-card snapshots. |
| P5 | Forgetting `identity_lineage_id` on successor card | Required if `successor_of` is non-empty. Use shared UUID across cluster. |
| P6 | Coupling kind from wrong vocabulary | Coupling.kind is intra-era (functional). CrossEraCoupling.kind is era-phase (9 values). Don't mix. |
| P7 | Snapshot per-card scalar `class_agency_delta` | Trajectory required (per-snapshot dict). Wave 9 §3.1.5 fix. |
| P8 | Single `tep_paradigm` for boundary-spanning machine | Use `tep_paradigm_primary` + `tep_paradigm_secondary`. Set `tep_paradigm_contested=true` if disputed. |
| P9 | Single `wallerstein_position` for British India / USSR VPK | Split into `_geographic` + `_functional`. |
| P10 | `t_active_end` set for ongoing machine | Use `null` (Optional). Don't fabricate an end date. |
| P11 | Missing `flows_in` / `flows_out` on Place | Required by Massey identity-by-touch. ≥1 each. |
| P12 | Casting a DM-Dawn-inside-MM as a plain MM card | Use `crypto_continuation` succession_type + DM-Dawn class card. See §C.3 Hume/Smith pattern. |
| P13 | Authoring `confidence < 0.5` with `[CANON]` flag on CrossEraCoupling | Wave 1 constraint: `confidence < 0.5 ⟹ canon_flag = [EXTRAP]` for cross-era couplings. |
| P14 | Atlas-style abbreviated state-var names in new cards | Use canonical names from §3.49. Aliases only at load-time (per `implementation_notes.md §6.20`). |
| P15 | Inventing a new commodity outside Smil ~30-value enum | Flag as schema-extension proposal. Don't author. |
| P16 | Setting `is_place = true` AND `is_path = true` | Exclusive flags. Pick one. |
| P17 | Stub card missing `parent_machine` or `phase_in_parent` | Required at stub status (5-field minimum). |
| P18 | Skipping `wave_source` | Required on every state_var and EditOp (Wave 8 hard constraint). |
| P19 | Forgetting `path_type` on CrossEraCoupling | Required AND orthogonal to `kind`. |
| P20 | Using `path.coupling_kind` (old name) instead of `path.path_mediation_kind` | Renamed in §4-T6 to avoid collision. |
| P21 | Using old field name `purification_error` | Renamed to `double_click_error` per oq-6-11 patch. Broader definition: any cross-modal "transparent transfer" claim, not just nature-access. |
| P22 | Missing `lineage_substrate` on a card with non-empty `successor_of` | Required per oq-6-14 patch. Pick `institutional` (charter/custody chain continuous), `technical_memory` (Stiegler tertiary retention — inscribed technical supports), or `hybrid`. LM lineages often `technical_memory`. |
| P23 | Treating cross-era cooperation as `adapted_inheritance` when both sides reinforce | If symmetric (both sides materially gain), use `mutualistic_coupling` (oq-6-5 patch). `adapted_inheritance` is asymmetric (older serves newer). |
| P24 | Mapping Latour REL ([REL]igion mode) as emergent → `purification_index` + `fiat_progress_credibility` | REL is first-class per oq-6-11 patch. Add `REL` to `mode_set` instead. Do NOT auto-derive `purification_index` from REL anymore. |
| P25 | Missing `mode_set` on a multi-mode machine | A Court instantiates `[LAW, POL]`; OpenAI instantiates `[TEC, ORG, ATT]`; a Cathedral instantiates `[REL, POL, ATT]`. List all applicable modes. |
| P26 | Forgetting `dm_current` on DM-Day cards in the 1950–2150 window | DM-Day cards visible from 1950–2150 (i.e., most current DM cards) should set `dm_current ∈ {late_modernity, postmodernity, metamodernity, divergentism}` per oq-6-3 patch. The first three correspond to MM-Dusk-as-seen-from-DM pathologies in `artifact_type_in_2026`. |
| P27 | Setting `proletarianization_risk` on a non-LM card | Field is LM-relevant per oq-6-14 patch. MM/DM cards generally leave it null. High value (>0.5) signals re-internalization-loop failure (the artifact persists but no living competence reproduces it). |
| P28 | Using SuccessionType `proletarianization_terminus` for ordinary obsolescence | Reserved for the Stiegler-specific case: lineage terminates while artifact persists, because no living competence re-internalizes (LM-distinctive). Use `vestigial` for plain Dusk persistence; `proletarianization_terminus` only when the mechanism is inscribed-technical-memory failing to re-enter living practice. |
| P29 | Using a `SuccessionType` value as a `CrossEraCouplingKind` (or vice versa) | These are distinct closed enums living on different schema slots. **`SuccessionType` (`schema_v0.1.md §11.20`, 9 values: substitution, adaptation, hostile_takeover, branching, merger, vestigial, crypto_continuation, de_alignment_reconfig, proletarianization_terminus) goes on a `successor_of` lineage edge between cards in a lineage cluster.** **`CrossEraCouplingKind` (`schema_v0.1.md §11.19`, 10 values: zombie_dependency, adapted_inheritance, hostile_inheritance, parasitic_extraction, substrate_provision, sublimation_coupling, black_hole_dependency, withholds_from, tool_set_evolution_of, mutualistic_coupling) goes on a CrossEraCoupling.kind field describing a typed era-spanning edge.** Common confusion: when a newer machine renders an older one passively obsolete (newer doesn't depend on or extract from older; older becomes irrelevant) the CROSS-ERA COUPLING KIND is `sublimation_coupling`, NOT `substitution`. `substitution` would apply only if the two are in the same lineage cluster and the newer replaces the older as a successor. **Empirical observation 2026-05-24**: even Opus has been observed making this slip on Wikipedia → Encyclopaedia Britannica; double-check by asking "is the target in my lineage cluster?" — if no, it's a CrossEraCouplingKind, not a SuccessionType. |
| P30 | Missing or malformed `## Tensions` heading in `description` | Every card needs 2–4 items in the exact §B.14 format (`kind` from the 5-value enum, `counterparty`, `claim`, `rupture_signal`, `phase`). `rupture_signal` must be phrased as an observable that could be checked against the record — not a vague trend statement. |
| P31 | One-sided arrow-of-time check: `window[0] = max(src.t_active_start, tgt.t_active_start) → VALID` | **This formula never consults either END date and certifies every empty window as valid.** It generated all 200 empty-window defects escalation #1 removed on 2026-08-27, and appears verbatim on `underground-book-trade-france-1750-1789`, `song-paper-money-jiaozi`, `mali`, `mongol-yuan` and others because it was copied between cards and prompts. Use the two-sided form: `window[0] >= max(src.t_active_start, tgt.t_active_start)` AND `window[0] <= min(src.t_active_end, tgt.t_active_end)` (nulls open). Check the source card's end date, not just the target's. Full rule: §B.3.1. |
| P32 | Arguing FOR `substrate_provision` from the target being dead — "long dissolved, which is exactly what substrate_provision names" | The inverse of the test. §1.5 of the coupling typology: substrate_provision requires the older machine **STILL FUNCTIONAL**; `zombie_dependency` covers one that persists while failing. A machine that is gone supports neither — it **bequeathed**, and a bequest goes on an inheritance-family kind, whose window may legitimately postdate the antecedent's end. Three place cards (`bangalore-bengaluru-1990-2025`, `nairobi-2000-2025`, `jakarta-1990-2025`) made this error in near-identical words, which is a shared-prompt defect rather than three judgements. §1.5 is quoted verbatim in §B.3.1 so the correct wording is what regenerates. |
| P33 | Sweeping or "fixing" a coupling because its `kind` name lacks an inherit/descend/succeed token | Test the SEMANTICS: does this relation require both machines alive at once? `modeled_on`, `tool_set_evolution_of` and `instance_of` do not, and a name-substring sweep deleted all three on 2026-08-27 before they were restored. The family list in `schema.py`'s `class Coupling` block comment is not closed. |

---

## §H — Cross-references

- **Schema spec**: `phase-0-DONE-schema/outputs/schema_v0.1_draft.md`. The law.
- **Implementation notes**: `phase-0-DONE-schema/outputs/implementation_notes.md`. Design decisions for the schema-translation agent.
- **Delta report**: `phase-0-DONE-schema/outputs/delta_report.md`. What deviates from the prior prescribed spec.
- **Research notes**: `phase-0-DONE-schema/outputs/notes/`. Per-source research extracts; consult when authoring a card touches a brief's domain.
- **Research findings**: `research/00-*` through `research/09-*`. Canonical research outputs; consult for primary citations.

---

## §I — When this guide is wrong or insufficient

This guide is provisional. As Phase 1 progresses, pitfalls will surface that aren't in §G; patterns will emerge that aren't in §C–D; the system prompt in §E will be improved by the autoresearch loop.

**To extend this guide**: edit it directly. Each section above has a stable scope. Add cases to §C as new entity-authoring patterns emerge. Add pitfalls to §G as you encounter them. Keep §B small — those are load-bearing rules that should not bloat.

**When the guide conflicts with the schema spec**: the schema spec wins. This guide is interpretation; the spec is law.

**When the guide conflicts with research**: research wins. This guide compresses; research is the source.

---

(End of `card-authoring-guide.md`. Last updated 2026-05-24 by the schema-synthesis agent at Phase 0 close-out.)
