# Notes — research/09-atlas/dm-mm-industrial-stubs/findings.md

## Source
Wave 6 (filed under Wave 9 in synthesis) atlas: 80 Machine-Card stubs (40 MM-industrial 1750–1970 + 40 DM 1980–2026) plus a §3 schema-stress report. THE load-bearing brief for schema pinning — every stress test came from trying to author real cards.

## Entities the schema must represent
- **MachineCard** (core entity, 80 stubs validate the type).
- **Coupling** (directed link with `kind`, target id, with severity/withholding semantics).
- **TimeBound** (`t_emerge`, `t_active_start`, `t_active_end` — needs Optional and proof-of-concept slot).
- **TEPRange** (multi-value tep band, not single).
- **WallersteinPosition** with separable geographic + functional sub-axes.
- **ToolSetGeneration** (sub-record on a card to capture intra-machine tool-evolution, e.g., Fed 1913 → Fed QE).
- **OrganizationalForm history** (record of legal-form mutations within one card, e.g., OpenAI nonprofit → capped-profit LP → PBC).
- **JurisdictionSplit** sub-record (e.g., ByteDance Douyin vs. TikTok — same algorithm, different regulatory contexts).
- **W0 indicator block** (cadastral, legibility, fiat_cred, byproduct, narrative, class_agency_delta, pluralism, fragmentation, plasticity, zombie, heretic, capture_resistance, argument_of_progress, ontological_doubt, complexity).
- **ClassCard vs. InstanceCard** distinction (Bell Labs inside Bell System; Tether/Circle inside Stablecoins; ICANN/IETF/W3C; DeepSeek/Qwen/Kimi).
- **SchemaStressFlag** entity-like annotation — multiple stubs carry inline "SCHEMA TENSION" / "SCHEMA STRESS" markers (DM-01, DM-02, DM-03, DM-14, DM-20, DM-31, DM-36, DM-38, DM-40).

## Relations the schema must encode
- `owns`, `owned-by`, `instruments`, `instrument-of`, `anchors`, `regulates`, `regulated-by`, `governed-by`
- `precedes`, `successor-to`, `predecessor-of`, `successor-displaces`, `successor-of`, `cross-era-lineage`, `lineage-of`
- `depends_on`, `substrate-provision`, `enables`, `complements`
- `parasitic-extraction-of` (OpenAI→arXiv, StackOverflow; Wikipedia→Humboldtian U)
- `competes-with`, `rival`, `competitor-forcing-X` (e.g., TikTok forces Reels)
- `threatened-by`, `displaces`, `displaced-by`
- `withholds_from` (ASML→SMIC export-control denial — explicitly missing from current schema)
- `black_hole_dependency` (ASML→TSMC single-node existential) — explicitly missing
- `tool_set_evolution_of` (Fed 1913 → Fed QE) — explicitly missing
- `nests-in` (Cloudflare nests in AWS; Bell Labs nests in Bell System)
- `ideological-export`, `model-imported`, `template-for`, `model-exported`, `parallel-class`
- `geopolitically-aligned`, `geopolitically-resistance-from`, `geopolitical-asset-of`, `alternative-to`
- `single-source-X` (Apple→TSMC chip; Apple→Foxconn manufacturing)
- `single-point-dependency` (TSMC→ASML EUV)
- `procurement-from`, `supplies`, `serves`
- `regulatory-target`, `regulatory-ancestor`, `regulatory-partner`, `regulatory-adversary`
- `seeds`, `seeded-by`, `spawned-by`, `inadvertently-spawned`
- `structural-DNA-of`, `structural-predecessor`
- `extracts-from`, `extraction-coupling`
- `contrast-case-YEAR-event`
- `talent-extraction`, `talent-absorption`
- `misinformation-amplified-through` (mRNA→YouTube)

## Attributes / state variables
Every stub uses an identical attribute grammar (this IS the canonical card schema in stub form):
- `id` (kebab-case slug, era-clustered)
- `t_active_start`, `t_active_end` (often `ongoing`; sometimes spanning year like `1815–1914`)
- `motor` ∈ {push, pull, emergence} — **FAILS for flywheel platforms**, see §3.1.3
- `heavy_or_light` ∈ {heavy, light} — **FAILS for asymmetric platforms**, see §3.1.4
- `wallerstein_position` ∈ {core, semi_periphery, periphery} — **FAILS multi-axially**, see §3.1.2
- `artifact_type_in_2026` ∈ {live, energetic_zombie, intelligent_ghost, ennervated_necromancy, historical} — `historical` flagged as ADDED enum value, see §3.2.6
- `tep_paradigm` ∈ {tep1, tep2, tep3, tep4, tep5, tep6[EXTRAP]} — **FAILS, spans needed**, see §3.1.1
- `target` (`tgt:` line) — optimization telos string; sometimes "no single telos" (BRICS, Linux)
- `inputs` (`in:` line) — capital/labor/material/political ingredients
- `outputs` (`out:` line)
- `couplings` (`→:` line) — list of `target_id[kind]`
- `w0` block — heterogeneous indicators with values and directional arrows (↑↑, MEDIUM, HIGH→collapse, NEGATIVE→Chartism, etc.)
- `[CANON]` / `[EXTRAP]` flag on speculative regime assignments
- `regime` ∈ {dusk, day, dawn} (sometimes transition like `dawn→day`)
- `phase_in_parent_seeded` — needs `periphery_irruption` sub-type added, see §3.2.7
- `emergence_subtype` (proposed addition) ∈ {crowdsourced, meritocratic_hierarchy}
- `class_agency_delta` — currently scalar, needs trajectory array, see §3.1.5
- `dormancy_period_years` / `proof_of_concept_year` (proposed addition) for tech with t_emerge ≪ t_active_start (mRNA: 33-yr gap)

## Vocabularies / enums
**Existing enums used in atlas:**
- motor: `push | pull | emergence` (+ proposed `flywheel`)
- heavy_or_light: `heavy | light` (+ proposed `heavy_light_asymmetric`)
- wallerstein_position: `core | semi_periphery | periphery` (+ proposed split into `_geographic` and `_functional`)
- artifact_type_in_2026: `live | energetic_zombie | intelligent_ghost | ennervated_necromancy` (+ added `historical`)
- tep_paradigm: `tep1 | tep2 | tep3 | tep4 | tep5 | tep6[EXTRAP]`
- regime: `dusk | day | dawn` (plus transitions like `dawn→day`)

**Coupling.kind vocabulary** (extracted across all 80 stubs — non-exhaustive):
owns, owned-by, instruments, instrument-of, instrument-of, parent, depends_on, anchors, anchored-by, enables, regulates, regulated-by, precedes, predecessor-of, successor-to, successor-of, successor-displaces, ideological-export, lineage-of, model-for, model-imported, model-exported, parallel-class, parallel, parasitic-extraction, parasitic-extraction-of, substrate-provision, indexes+funds, supplies, serves, single-source-chip, single-source-manufacturing, single-point-dependency, rivals, rival, competitor, competitor-to, competitor-successor, competitor-forcing-X, threatened-by, complements, complementary, talent-extraction, talent-absorption, fuel-supplier, procurement-from, procures-from, owned-by, geopolitically-aligned, geopolitical-resistance-from, geopolitical-asset-of, geopolitically-complicated-by, alternative-to, regulatory-target, regulatory-ancestor, regulatory-partner, regulatory-adversary, ideologically-aligned, tension-with, payment-rail-competitor, payment-competitor, capital-source, cross-era-dollar-dependency, cross-era-dollar-hegemony, cross-era-lineage, cross-era-regulatory-ancestor, cross-era, beneficiary-of-YEAR, enabled-by, governed-by, governed-by-cross-era, anchors, contrast-case-YEAR-event, content-supplier, enabling-infra, raw-material-supply, extraction-coupling, structural-DNA-of, structural-predecessor, nests-in, technological-sibling, investor-in, displaced-by, alleged-buyer-out, scale-up-via, primary-news-subject, attempted-compliance-with, ideological-template, exclusive-AI-compute, training-data-source, misinformation-amplified-through, COVID-misinformation-amplified-through, scientific-mandate-for, hosts.

**MISSING-ENUM gaps the brief explicitly identifies:**
- §3.2.6: add `historical` as fifth `artifact_type_in_2026` value.
- §3.2.7: add `periphery_irruption` to `phase_in_parent_seeded` enum.
- §3.2.8: add `emergence_subtype: {crowdsourced | meritocratic_hierarchy}`.
- §3.3.9: add `black_hole_dependency` to Coupling.kind, OR add `severity_scalar: float` to Coupling.
- §3.3.10: add `tool_set_evolution_of` to Coupling.kind.
- §3.3.11: add `withholds_from` to Coupling.kind.
- §3.1.3: add `flywheel` to motor enum OR add `motor_secondary`.
- §3.1.4: add `heavy_light_asymmetric` to heavy_or_light enum.

## Constraints
- **Cross-era coupling minimum confirmed:** "49 total across 80 stubs (≥1 per DM stub confirmed; average 1.2 per DM stub)" — so DM cards meet ≥1 MM coupling; brief does not separately enforce LM≥3 (LM not yet in stub corpus).
- **Cluster-level minima implied:** DM-18–23 financial cluster shows 13 MM→DM couplings across 6 cards (avg ~2); DM-24–40 knowledge/governance shows 10 across 17.
- **Wallerstein distribution:** 53 core / 14 semi_periphery / 2 periphery / 11 contested.
- **Non-Western coverage threshold:** "11 [non-Western] — exceeds ≥6 target" — so the schema's coverage gate is ≥6 non-Western cards.
- **artifact_type_in_2026 distribution:** 30 live / 18 energetic_zombie / 8 intelligent_ghost / 7 ennervated_necromancy / 7 historical — implies all 5 enum values are populated (so all 5 must exist in the pinned enum).
- **TEP coverage:** every tep1–tep5 band populated; tep6 [EXTRAP] for 5 cards — the schema's [EXTRAP] flag must be load-bearing for any tep6 assignment.
- `t_active_end` Optional/nullable (40 DM + ~15 MM open-ended).
- `t_emerge` may be ≪ `t_active_start` (mRNA: 1987 vs. 2020).

## Schema-stress report extracts

### §3.1 Field-level failures (single-value fields requiring multi-value)
1. **`tep_paradigm` single-value FAILS.** EIC tep1→tep2 (258 yrs); British Empire tep2→tep3; Gosplan tep3→tep4; Electronics Assembly tep4→tep5; Bell Labs is tep5 irruption inside tep4 Bell System. **Fix:** `tep_paradigm_primary` + `tep_paradigm_secondary`, or list type.
2. **`wallerstein_position` single-axis FAILS.** British India = periphery (territory) + core-power instrument. USSR VPK = semi_periphery (GNI) + core (military). TSMC = semi_periphery (geo) + core (functional). **Fix:** split into `wallerstein_position_geographic` and `wallerstein_position_functional`.
3. **`motor` cannot encode flywheel.** Amazon, Google, Meta exhibit pull + push + emergence simultaneously. **Fix:** add `flywheel` value OR `motor_secondary`.
4. **`heavy_or_light` binary FAILS for asymmetric platforms.** Apple device=heavy/services=light; Amazon fulfillment=heavy/marketplace=light. **Fix:** add `heavy_light_asymmetric` enum value.
5. **`class_agency_delta` scalar FAILS.** Manchester cotton mills: rising-then-falling, sign flips. **Fix:** time-indexed array `[{era, delta}]` or trajectory enum `{rising|stable|falling|inverted}`.

### §3.2 Enum gaps
6. **`artifact_type_in_2026` missing `historical`** for EIC, Gosplan, Gold Standard, Meiji, Tanzimat — entities with `t_active_end < 2026`. **Fix:** add `historical` value.
7. **`phase_in_parent_seeded` missing `periphery_irruption`** for Meiji/Qing/Ottoman tep3 installation (15–25 yrs behind core, under colonial pressure). **Fix:** add `periphery_irruption` alongside dawn/day/dusk.
8. **`motor = emergence` is overloaded.** Wikipedia (crowdsourced NPOV) vs. Linux (Torvalds meritocratic hierarchy). **Fix:** `emergence_subtype: {crowdsourced | meritocratic_hierarchy}`.

### §3.3 Coupling topology gaps
9. **`black_hole_dependency` missing.** ASML→TSMC: single-node failure collapses semiconductor supply chain in 2–3 yrs. **Fix:** add coupling kind OR add `severity_scalar: float` to Coupling.
10. **`lineage_of` vs. `tool_set_evolution_of` confusion.** Fed 1913 vs. Fed QE = same legal institution, different tool set. **Fix:** add `tool_set_evolution_of` coupling kind OR single-card-with-`tool_set_generations` sub-field.
11. **`withholds_from` missing.** ASML denies EUV to SMIC via export controls — neither `competes_with` nor `governed_by` fits. **Fix:** add `withholds_from`.

### §3.4 Class-vs-instance disagreements
12. **Gold Standard should be 3 cards** (classical emergence 1870–1914; interwar push/fragile 1925–1931; Bretton Woods push/hegemonic 1944–1971) — distinct motors and collapse mechanisms forced into one card.
13. **ICANN/IETF/W3C are 3 bodies in 1 card** (1986/1994/1998, different scope/authority). Recommend: 1 class card + 3 instance stubs.
14. **Broadcast Media conflates BBC (public-service/license-fee/Reithian) and US commercial (advertising/FCC)** — opposed optimization targets in one card.
15. **Stablecoin issuers class vs. Tether/Circle instances** — divergent risk profiles; class OK for MVP, instances needed for financial-stability modeling.
16. **Chinese AI Labs Collective** (DeepSeek/Moonshot/Qwen/ERNIE) — distinct legal entities; instances would diverge on motor + optimization_target.
17. **Bell Labs (light, tep5 irruption) inside Bell System (heavy, tep4)** — recommend separate Bell Labs card + coupling.
18. **GM M-form template vs. GM-as-firm** — template is energetic_zombie (widely used); GM-as-firm has different trajectory. Currently conflated.

### §3.5 Granularity issues
19. **`t_active_end` Optional** — 40 DM + ~15 MM machines open-ended; type as `Optional[int]`, document semantics.
20. **`t_emerge` vs. `t_active_start` dormancy gap** — mRNA: 1987 → 2020 (33 yrs); internet governance similar. **Fix:** `dormancy_period_years` or `proof_of_concept_year` field.
21. **`organizational_history` for legal-form mutations** — OpenAI nonprofit(2015) → capped-profit LP(2019) → PBC w/ 26% nonprofit ownership(2025). No mechanism currently to record without sub-field or self-coupling.
22. **Jurisdiction split** — ByteDance Douyin vs. TikTok: same algorithm, different regulatory contexts. **Fix:** `wallerstein_position_domestic` / `wallerstein_position_global` sub-fields.

### §3.6 Cross-era density
- 49 MM→DM couplings across 80 stubs; avg 1.2 per DM card.
- DM-18–23 financial: 13 couplings; every machine depends on Fed-1913, Bretton Woods, or both.
- DM-11–17 cloud/semi: 7 couplings; AWS↔MM electrical grid; TSMC←MM Taiwan industrial policy; Foxconn←MM China SEZ.
- DM-01–10 platforms: 10 couplings; Walmart↔MM container+trucking; Amazon inherits Sears mail-order topology.
- DM-24–40 knowledge/gov: 10 couplings; Wikipedia succeeds Britannica; IPCC depends on Humboldtian U; BRI templates colonial railway [EXTRAP].

## Cross-era coupling examples (typology)
1. **`cross-era-lineage`** (institutional ancestry across era boundary): Foxconn → `china-SEZ-system-mm`; TSMC → `taiwan-industrial-policy-mm`; Federal Reserve QE → `federal-reserve-1913-mm` (flagged as CRITICAL SCHEMA STRESS).
2. **`cross-era-dollar-dependency`** (DM machine depends on MM monetary infrastructure): Visa/Mastercard, SWIFT, Stablecoin issuers → `federal-reserve-1913-mm` and `bretton-woods-mm`.
3. **`cross-era-regulatory-ancestor`**: EU GDPR → `us-new-deal-admin-mm` (regulated-capitalism template ancestry).
4. **`cross-era` substrate**: AWS → `national-electrical-grid-mm[power-dependency]`; Cloudflare → `global-dns-root-servers-mm[cross-era-dependency]`.
5. **`competitor-successor`**: Meta/X/YouTube → `broadcast-media-mm[competitor-successor]`; Amazon → `sears-roebuck-mail-order-mm[successor-displaces]`.
6. **`ideological-template` [EXTRAP]**: Belt-and-Road → `indian-colonial-railway-mm[ideological-template-EXTRAP]`.
7. **`competitor-cross-era`**: BRICS → `bretton-woods-imf-world-bank-mm[competitor-cross-era]`.

## Notable instances vs class cards
**Atlas's discrimination rule in practice:**
- **Class card** when the entity has a class-level template that outlives or generalizes the specific firm/state (e.g., M-form, Fordism, Bismarckian welfare, mass conscript army, electronics assembly system, Chinese AI labs collective, Stablecoin issuers).
- **Instance card** when the entity is singularly load-bearing for a specific historical event/topology (e.g., EIC, Standard Oil, Bell System, AWS, TSMC, ASML, OpenAI, JPMorgan).
- **Recommended split pattern** (the brief flags but defers): one class card + N instance stubs when class averages opposed sub-machines (Broadcast Media = BBC + US commercial), or when sub-bodies have distinct founding dates/scope (ICANN/IETF/W3C).
- **Conflation flagged for fix:** Gold Standard (3 cards), Broadcast Media (2 cards), Bell System+Bell Labs (separate cards), GM-template vs. GM-firm (separate cards).

## Tensions / deferred decisions
- **Whether to fix `motor` via new enum value (`flywheel`) OR via `motor_secondary` field** — brief lists both options without picking (§3.1.3).
- **Whether `wallerstein_position` split is two fields or a single record sub-structure** (§3.1.2).
- **Whether `tool_set_evolution` is a coupling kind between two cards OR a sub-field on a single card** — explicit deferral (§3.3.10): "add coupling kind OR treat as single card with `tool_set_generations: [{era, tools}]` sub-field."
- **Whether `black_hole_dependency` is a new kind OR a `severity_scalar` on Coupling** (§3.3.9).
- **Whether class-card-with-instances pattern is enforced now or in V2** — Stablecoins flagged as "class card acceptable for MVP; instance cards needed for financial stability modeling" (§3.4.15).
- **`historical` enum value for `artifact_type_in_2026` OR null-check on `t_active_end < 2026`** (§3.2.6).
- **`organizational_history` as sub-field vs. self-coupling** for OpenAI legal-form mutation (§3.5.21).
- **Whether `dormancy_period_years` is computed (`t_active_start − t_emerge`) or a separate `proof_of_concept_year` slot** (§3.5.20).
- **Whether `[EXTRAP]` is a per-field flag or a card-level flag** — tep6 stubs use it as a tep_paradigm-level marker but the convention is not pinned.

## Direct quotes worth preserving

> "All claims sourced from notes/*.md. No fabrication. [UNKNOWN] where unconfirmed." (header)

> "Final stubs composed exclusively by re-reading those notes — no fabrication from context memory." (§5.1)

> "Amazon, Google, and Meta exhibit all three [motors] simultaneously (flywheel: user pull generates data that enables ad push via emergent network effects)." (§3.1.3)

> "All two-sided platforms are structurally asymmetric — infrastructure layer is heavy, marginal replication is light." (§3.1.4)

> "British India is simultaneously periphery(territory) and core-power instrument. USSR VPK is semi_periphery by GNI/capita, core by military capacity. TSMC is semi_periphery geographically, core functionally." (§3.1.2)

> "ASML→TSMC is a single-node chokepoint where failure collapses the entire semiconductor supply chain within 2–3 years. No existing `Coupling.kind` captures severity of single-node existential dependency." (§3.3.9)

> "Federal Reserve QE-era operations and Federal Reserve 1913 are the same legal institution using fundamentally different tool sets (rate-setting vs. large-scale asset purchases). The `lineage_of` coupling kind is structurally misleading — it implies institutional succession, not tool-set evolution within a single institution." (§3.3.10)

> "ASML withholds EUV machines from SMIC via export controls — neither `competes_with` nor `governed_by` captures this directed denial relationship." (§3.3.11)

> "Classical gold standard (1870–1914, motor=emergence), interwar gold standard (1925–1931, motor=push/fragile reconstruction), and Bretton Woods gold-dollar standard (1944–1971, motor=push/US hegemonic) have distinct motors, collapse mechanisms, and coupling topologies. Currently forced into one card." (§3.4.12)

> "mRNA vaccine platform: t_emerge 1987 (Robert Malone lipid transfection work), t_active_start 2020 (COVID deployment) — 33-year gap." (§3.5.20)

> "OpenAI: nonprofit(2015) → capped-profit LP(2019) → PBC subsidiary with nonprofit 26% ownership(2025). The schema has no mechanism to record legal-form mutation within a single machine card without either a sub-field or self-coupling." (§3.5.21)

> "MM→DM cross-era couplings confirmed: 49 total across 80 stubs (≥1 per DM stub confirmed; average 1.2 per DM stub)." (§3.6)

> "Meiji, Qing, and Ottoman installations of tep3 occurred ~15–25 years behind the Western core surge and under external colonial pressure rather than internal accumulation. Fix: add `periphery_irruption` sub-type alongside dawn/day/dusk." (§3.2.7)

> "Wikipedia emerges from distributed NPOV norm-enforcement (crowdsourced); Linux emerges from GPL-constrained meritocratic hierarchy (Torvalds retains merge authority). Treat as same value but behave very differently." (§3.2.8)

> "[CANON] / [EXTRAP] flags on speculative regime assignments, clearly flagged per SYNTHESIS.md convention." (§5.4)

> Inline tension markers on stubs themselves: "DM-01: push[flywheel SCHEMA TENSION]"; "DM-14: semi_periphery(geo)/core(functional) SCHEMA TENSION"; "DM-20: federal-reserve-1913-mm[lineage-of CRITICAL SCHEMA STRESS]"; "DM-31: [SCHEMA STRESS: 3 bodies in 1 card]"; "DM-36: [SCHEMA STRESS: nonprofit→capped-profit LP→PBC legal mutation]"; "DM-40: [SCHEMA STRESS: 33-yr t_emerge/t_active_start gap]".
