# A.3 — Card Authoring Guide (compressed for schema-translation agent)

**Source**: `phase-1-TODO-cards/prompts/card-authoring-guide.md` (last updated 2026-05-24)
**Audience here**: Pydantic v2 schema-translation agent constraining Sonnet sub-subagent card-authoring prompts.
**Status of source vs. spec**: `schema_v0.1.md` is canonical; this guide is the operating manual. Spec wins on conflict.

---

## §A — Project frame (verbatim, condensed)

Prime Radiant is a civilizational-machinery simulator for cross-era prediction (institutions of 2050/2080/2150). Three world-machine eras OVERLAP: **MM** (~1200–2150 in Dusk), **DM** (~1650–2400 in Day), **LM** (~2000–2300 in early Dawn). A **Machine Card** is the unit — a *class* by default ("joint-stock company") with `notable_instances` (VOC, Federal Reserve). Cards carry **phase-snapshot trajectories** within and **lineage edges** across when typology breaks. Every era-spanning card carries **cross-era couplings** to still-active prior-era machines. Authoring rule: fill every required field; flag every speculative claim `[CANON]` or `[EXTRAP]`; "**A card with `[STUB]` placeholders is better than a card with hallucinated values.**"

---

## §B — Cross-cutting authoring rules (essence per subsection)

- **B.1 Classes-first granularity** — Default to class cards; promote instance to its own card only when ≥2 of {distinct motor/wallerstein/scope, own ≥2-phase trajectory, referenced as target_id by ≥2 cross-era couplings}; specific singular load-bearing exceptions: Wikipedia, ICANN/IETF/W3C, TSMC, ASML, OpenAI, Bell Labs.
- **B.2 Phase-snapshots vs. lineage breaks** — Discrimination rule based on 5 dimensions (input categories, substrate set, machine_type, coupling typology, DeLanda coding); see §B.2 verbatim block below.
- **B.3 Cross-era couplings REQUIRED for DM and LM cards** — DM ≥1 to MM; LM ≥3 to MM/DM; 10 CrossEraCouplingKind values; **both `path_type` AND `kind` required** (orthogonal axes); Castells programmer_machine_id rule for technological path_type.
- **B.4 Per-attribute provenance** — Every StateVariable/Coupling/CrossEraCoupling/Throughput/Snapshot carries `canon_flag` + `sources` + `confidence ∈ [0,1]` + `wave_source`; `confidence < 0.5` on CrossEraCoupling ⟹ `canon_flag = [EXTRAP]`; LM cards always have at least one `[EXTRAP]` component.
- **B.5 `tool_set_evolution_of` vs. `tool_set_generations`** — Default to `tool_set_generations` sub-field within one card; use the cross-era coupling kind only when two cards already exist for same legal-institutional identity with different tools (Fed-1913 → Fed-Fiat-1971 → Fed-QE-2008 is THREE cards because gold→fiat triggers discrimination rule).
- **B.6 Stub-validity gradient** — 5 lifecycle states (stub/proposed/reviewed/integrated/retired); stub minimum = 5 fields; don't over-author before promotion.
- **B.7 When you can't fill a field honestly** — Three options in order: `null`, `[STUB]` value with description gap-note, or `[EXTRAP]` sentinel with reason. NEVER hallucinate.
- **B.8 51-name canonical state-variable registry is closed** — Names must come from `schema_v0.1.md §10` (51 names post-oq-6-2; `purification_error → double_click_error` per oq-6-11; `proletarianization_risk` added per oq-6-14); atlas shorthand aliased at load-time only.
- **B.9 `motor`, `regime`, `pace_layer` are required** — MM=pull/complicated, DM=push|flywheel/complex, LM=null/chaotic; do NOT wire causal edges from push-source DM nodes; flywheel is the 5th motor enum value for two-sided platforms.
- **B.10 `gravitational_type` is DERIVED** — Don't author; engine recomputes from `gravitational_weight` via PageRank.
- **B.11 `mode_set` (Latour AIME, oq-6-11 patch)** — 15 ModeCode values across {first-class: TEC|POL|LAW|ORG|ATT|REL; emergent: FIC|MOR|MET|HAB|REF; meta: REP|NET|PRE|DC}; list 2–3 first-class modes per machine.
- **B.12 `dm_current` on DM-Day cards (oq-6-3 patch)** — For DM-Day cards in 1950–2150 window, set ∈ {late_modernity, postmodernity, metamodernity, divergentism}; first three correspond to pathologies (energetic_zombie, intelligent_ghost, ennervated_necromancy); divergentism is the only positive case.
- **B.13 `lineage_substrate` (oq-6-14 patch — REQUIRED on lineage successors)** — When `successor_of` non-empty, set ∈ {institutional, technical_memory, hybrid}; LM-Dawn often technical_memory/hybrid; pair with `proletarianization_risk: float [0,1]`.

---

## §B.2 — Typology-break discrimination rule (VERBATIM)

> **Same card across snapshots IFF all of the following remain identifiable through human reading across the trajectory:**
>
> 1. input categories (e.g., "state charter" vs. "statutory registration" — different category, possible break),
> 2. substrate set (e.g., `{corporeal}` vs. `{corporeal, cognitive}` — different set, possible break),
> 3. `machine_type` (corporeal vs. incorporeal — different, definite break candidate),
> 4. coupling typology (e.g., state-constitutive → market-regulatory — different, possible break),
> 5. DeLanda `coding` (the rule-set generating outputs — recognizable across the trajectory?).
>
> **If ≥2 of these break, OR `output_category_replacement` fires alone, spawn a new card with:**
> - `successor_of = [<predecessor card id>]`
> - `identity_lineage_id = <shared UUID across the lineage cluster>`
> - `succession_type` from `schema_v0.1.md §11.20` (**9 values** post-oq-6-14 patch; `evolution` is NOT one of them — gradual change is within-card)
> - `lineage_substrate ∈ {institutional, technical_memory, hybrid}` (required when `successor_of` non-empty; per Stiegler oq-6-14 patch). LM cards often `technical_memory` or `hybrid`.
> - `typology_break_pattern: list[str]` from §3.21 (6 patterns; multi-valued because real breaks combine patterns)
> - `succession_date_range: tuple[int, int]` (typology breaks span 5–20 years)

---

## §C / §D / §E — Era-specific authoring patterns

### §C — MM machine (1200–2150) — top 3 gotchas
1. `narrative_coherence` and `fiat_progress_credibility` are MM-day-peak variables that decline through Dusk — author them **per-snapshot**, not as a single card-level 2025 value.
2. MM cards almost always have `motor=pull`; wanting `push` usually signals a DM-Dawn card hosted inside an MM institution → use `crypto_continuation` succession_type (§C.3 Hume/Smith pattern).
3. Required fill defaults: `regime=complicated`, multi-valued substrate often `[corporeal, social, semiotic]`, `plasticity=rigid` for bureaucratic forms, `has_interiority=true` when machine monitors itself via census/statistics.

### §C — DM machine (1650–2400) — top 3 gotchas
1. **Cross-era couplings are non-negotiable**: every DM card needs ≥1 (Wave 9 atlas empirical floor); skipping is the most common DM error.
2. `motor=push` is the DM default but `motor=flywheel` is correct for two-sided platforms with network effects (Amazon/Google/Meta).
3. Split `wallerstein_position` into `_geographic` + `_functional` whenever they differ (TSMC = semi_periphery geo / core functional); DM substrate often flips to `incorporeal` (JSC-Platform: `[incorporeal, cognitive, semiotic]`).

### §C — LM machine (2000–2300, mostly [EXTRAP]) — top 3 gotchas
1. **`motor` MUST be `null`** per Wave 0 Q2; setting `pull` or `push` makes the card categorically wrong.
2. **≥3 cross-era couplings to MM/DM machines required** — the single most common LM error is shipping fewer.
3. Almost everything is `[EXTRAP]`; use hybrid flags like `[CANON-def; EXTRAP-metric]`; `regime=chaotic` (chaotic-leaning); calibration is suppressed for LM (Tetlock — Brier components stored but scored differently).

### §D — Worked-example trio (Phase-0 close-gate)
1. **D.1 JSC lineage (3 cards)**: Mercantile-1602 → Industrial-1850 → Platform-1980, shared `identity_lineage_id`, each with 2–3 snapshots.
2. **D.2 Venice 1500 Maritime Trade (1 card)**: `is_place=true`, ≥4 flows_in/out, `local_time_rate=1.4`, `place_subtype=global_city`, gawc_tier=Alpha, Sassen + Ortman scaling + Massey power-geometry blocks.
3. **D.3 Wikipedia (1 card)**: DM-Day class card (singularly load-bearing), `motor=emergence`, `emergence_subtype=crowdsourced`, snapshots 2001/2010/2020.

---

## §B.3 / §G — P29 PITFALL CALLOUT (VERBATIM)

> **P29** | Using a `SuccessionType` value as a `CrossEraCouplingKind` (or vice versa) | These are distinct closed enums living on different schema slots. **`SuccessionType` (`schema_v0.1.md §11.20`, 9 values: substitution, adaptation, hostile_takeover, branching, merger, vestigial, crypto_continuation, de_alignment_reconfig, proletarianization_terminus) goes on a `successor_of` lineage edge between cards in a lineage cluster.** **`CrossEraCouplingKind` (`schema_v0.1.md §11.19`, 10 values: zombie_dependency, adapted_inheritance, hostile_inheritance, parasitic_extraction, substrate_provision, sublimation_coupling, black_hole_dependency, withholds_from, tool_set_evolution_of, mutualistic_coupling) goes on a CrossEraCoupling.kind field describing a typed era-spanning edge.** Common confusion: when a newer machine renders an older one passively obsolete (newer doesn't depend on or extract from older; older becomes irrelevant) the CROSS-ERA COUPLING KIND is `sublimation_coupling`, NOT `substitution`. `substitution` would apply only if the two are in the same lineage cluster and the newer replaces the older as a successor. **Empirical observation 2026-05-24**: even Opus has been observed making this slip on Wikipedia → Encyclopaedia Britannica; double-check by asking "is the target in my lineage cluster?" — if no, it's a CrossEraCouplingKind, not a SuccessionType.

---

## §G — Other top pitfalls (enum/motor/lineage/place/STUB-EXTRAP discipline)

- **P1** — LM card with `motor != null` → set `motor=null` (Wave 0 Q2).
- **P2** — Missing cross-era couplings on DM/LM → DM ≥1, LM ≥3.
- **P3** — Hallucinated `gravitational_type` → don't set; engine derives.
- **P4** — Using `evolution` as succession_type → not in enum; gradual change is within-card snapshots.
- **P5** — Forgetting `identity_lineage_id` on successor card → required when `successor_of` non-empty; shared UUID across cluster.
- **P6** — Coupling kind from wrong vocabulary → intra-era Coupling.kind ≠ era-phase CrossEraCoupling.kind; don't mix.
- **P11** — Missing `flows_in`/`flows_out` on Place → required by Massey identity-by-touch (≥1 each).
- **P12** — Casting DM-Dawn-inside-MM as plain MM card → use `crypto_continuation` succession_type + DM-Dawn class card (Hume/Smith pattern §C.3).
- **P13** — `confidence < 0.5` with `[CANON]` on CrossEraCoupling → must be `[EXTRAP]`.
- **P14** — Atlas-style abbreviated state-var names in new cards → use canonical names from §3.49 / §10; aliases only at load-time.
- **P17** — Stub card missing `parent_machine` or `phase_in_parent` → required at 5-field stub minimum.
- **P18** — Skipping `wave_source` → required on every state_var and EditOp (Wave 8 hard constraint).
- **P19** — Forgetting `path_type` on CrossEraCoupling → required AND orthogonal to `kind`.
- **P21** — Old `purification_error` name → renamed to `double_click_error` (oq-6-11).
- **P22** — Missing `lineage_substrate` on lineage successor → required per oq-6-14.
- **P23** — Cross-era cooperation tagged `adapted_inheritance` when symmetric → use `mutualistic_coupling` (oq-6-5); adapted_inheritance is asymmetric.
- **P25** — Missing `mode_set` on multi-mode machine → list applicable first-class AIME modes.
- **P26** — Forgetting `dm_current` on DM-Day cards in 1950–2150 → required per oq-6-3.
- **P28** — Using `proletarianization_terminus` for ordinary obsolescence → reserved for Stiegler-specific lineage-terminates-while-artifact-persists case; use `vestigial` for plain Dusk persistence.

---

## §E — Sonnet system-prompt template for bulk generation

**Location**: `phase-1-TODO-cards/prompts/card-authoring-guide.md` §E (lines 574–641 in source).

**Scaffolding** (10 hard rules + output-format + don't-list + when-in-doubt pointer):
1. CLASSES FIRST (with ≥2-of-3 promotion criteria).
2. SCHEMA ADHERENCE — every required §2 field; no invented enum values; state-var names from §3.49 closed 50-name registry.
3. ERA-APPROPRIATE DEFAULTS (motor/regime per era; LM = motor=null/regime=chaotic with ≥3 cross-era couplings, every field [CANON] or [EXTRAP]).
4. CROSS-ERA COUPLINGS — DM ≥1 to MM; LM ≥3 to MM/DM; 10 kinds enumerated; `mutualistic_coupling` symmetric vs. `adapted_inheritance` asymmetric; `path_type` AND `kind` both required.
5. PHASE-SNAPSHOTS — 2–4 per card typical; `(era, phase, year_range)` slices.
6. LINEAGE — spawn new card when ≥2 typology_break_pattern values fire OR `output_category_replacement` alone fires; lists not scalars (DAG); shared `identity_lineage_id`; 9 succession types (no `evolution`); `lineage_substrate` REQUIRED.
7. PROVENANCE — every state_var/coupling/snapshot needs canon_flag + confidence + sources(≥1) + wave_source.
8. STUB-VALIDITY — 5-field minimum; don't over-author at stub.
9. HONESTY — null / [STUB] / [EXTRAP] over hallucination.
10. PATCHED FIELDS (2026-05-24): `mode_set`, `proletarianization_risk`, `double_click_error` (rename), `dm_current`.

**Output format**: per-card JSON; batches of 5–10; primitive grammar inline (`<|machine|>`, `<|coupling|>`).
**Don't list**: no new enum values without flagging; no cross-era coupling without confidence + observable_signal; no `motor` on LM; no direct `gravitational_type`; don't conflate Coupling and CrossEraCoupling.

---

## §F — Validation pre-flight checklist (VERBATIM, before marking card `proposed`)

> 1. **All required fields present.** Cross-reference §2.1, §2.2 (if Place), §2.3 (if Path), §2.6 (if Snapshot).
> 2. **All enum values from canonical lists** (§3.1 – §3.49).
> 3. **State-variable names from §3.49 registry only.** If you want a new name, flag as schema-extension proposal.
> 4. **`motor` matches era**: MM=pull, DM=push/flywheel, LM=null.
> 5. **`regime` matches era**: MM=complicated, DM=complex, LM=chaotic.
> 6. **Cross-era couplings**: DM≥1, LM≥3. Each has `kind` AND `path_type` set.
> 7. **Provenance**: every state_var/coupling has `canon_flag`, `sources`, `confidence`, `wave_source`.
> 8. **Lineage**: if `successor_of` non-empty, then `identity_lineage_id`, `succession_type`, `typology_break_pattern` all set.
> 9. **`gravitational_type` NOT set directly** (derived; let the engine compute).
> 10. **Ritchey CCA**: no `X` incompatibilities across the 5 Ritchey dimensions (`world_machine_phase`, `regime`, `energy_regime`, `wallerstein_position_geographic`, `secular_cycle_phase`). ≤1 `K` warning allowed.
> 11. **Sanity check**: does this card make sense to a domain expert reading only the inputs/outputs/couplings (no name)? If they can identify the machine, the card is well-typed.
> 12. **Round-trip**: serialize to JSON, load, re-serialize. Must be byte-identical.
