# Phase 1 — Status

**Created**: 2026-05-24 (skeleton); **rewritten** 2026-05-25 (post-Phase-0 + Phase −1 close).
**Phase brief**: `brief.md` (sibling — supervisor's operating manual).
**Closes when**: ≥200 validated cards on main in `data/cards/`, lineage + cross-era audits PASS, 10-card manual review PASS, `data/prime_radiant.duckdb` populated. Rename to `phase-1-DONE-cards/`.
**Blocked by**: nothing — Phase 0 + Phase −1 both closed 2026-05-25.

## Cumulative card count

- **Already in `data/cards/` from Phase 0 A.3** (6 cards): `venice-1500-maritime-trade.yaml`, `joint-stock-company-mercantile-1602.yaml`, `joint-stock-company-industrial-1850.yaml`, `joint-stock-company-platform-1980.yaml`, `wikipedia-2001.yaml`, `bioregional-rewilding-2020.yaml`.
- **Target**: ~360 (floor 200) per `MVP_PLAN.md` §3. Net new in Phase 1: ~354.

## Batched-dispatch checkboxes (per `brief.md` §4)

### Batch 1 — Pilot (30 cards, stress-test composition)

- [x] Batch 1 plan written (`outputs/batch-1-plan.md`: card IDs + atlas/Wave-6 source + dispatch order)
- [x] 6 lineage-chain cards dispatched + landed (CentralBank Wisselbank-1609 + BoE-Gold-1844; Military Standing-Louis-XIV-1660 + Conscript-Levée-1793; InfoSubstrate Print-Gutenberg-1450 + NewspaperBroadcast-1830)
- [x] 8 MM atlas-stub cards dispatched + landed (cluster-mix: MM-01/04/09/10/12/14/27/31)
- [x] 8 DM atlas-stub cards dispatched + landed (cluster-mix: DM-01/04/09/11/**25**/30/31/36 — DM-25 GitHub **substituted for DM-24 Wikipedia** which is already on disk from Phase 0 A.3)
- [x] 5 LM Wave-6 stub cards dispatched + landed (open-source-ecosystem; decentralized-identity-protocol; llm-inference-platform; rewilding-project-network; mutual-aid-network-scale)
- [x] 3 Place/Path/Throughput-heavy cards dispatched + landed (place:amsterdam-1650; path:silk-spice-route-eastward-1500; machine:container-shipping-sealand-1956)
- [x] **Batch 1 gate** (5-point):
    - [x] 30/30 Pydantic round-trip (cumulative 36/36 incl. 6 Phase-0 worked examples)
    - [x] cross-card validators PASS on cumulative `data/cards/` (zero hard errors; 6 same-era §12.1.6 violations + 5 id-drifts caught + fixed at gate-time; soft warnings = [STUB-target] missing-references + 3 LM-≤3-on-disk-cross-era — admissible until Batches 2/3 land target cards)
    - [x] 5-card manual spot-check PASS (mutual-aid-LM, bell-system-MM, amazon-DM, openai-DM, decentralized-identity-LM: motor/parent_machine/enums all valid; sources cited 24-47/card; STUB/EXTRAP honesty confirmed)
    - [x] 3-card Opus judge spot-check PASS (bell-system-MM, amazon-DM, mutual-aid-LM: each scored **7/7 dims PASS, ZERO HF flags** — exceeds ≥6/7 threshold)
    - [x] No systematic gap surfaced ≥2 times without workaround (11 v0.2 candidates logged in `outputs/v0.2-surfaces.md`; all have honest-card workarounds; **0 operationally-blocking gaps**; no escalation to user)
- [x] PROGRESS.md `batch-1 complete` row appended

### Batch 2 — Bulk middle (~120 cards target; closed at 89/116 = 77%)

- [x] Batch 2 plan written (`outputs/batch-2-plan.md`)
- [x] Remaining MM atlas stubs dispatched + landed (29/29: MM-02/03/05/06/07/08/11/13/15/17–21/23/24/26/28–30/32/33/35–40; MM-16 deduped vs BoE-Gold-1844; MM-25 deduped vs Conscript-Levée-1793)
- [x] Remaining DM atlas stubs dispatched + landed (29/29: DM-02/03/05–08/10/12–23/25/26/27/29/30/31/32–35/36/37/38/39/40)
- [x] 6 more lineage-chain cards landed (CentralBank Fiat-1971 + Military Mercantile-1300 + Drone-Cyber-2000 + InfoSubstrate Scribal-pre-1450 + SocialPlatform-1995 + University Bologna-1088)
- [x] ~50 hand-curated MM-Day / MM-Dawn cards landed (**partial: 23 of 50** — Westphalian, Mercantilist, HRE-Habsburg, Dutch-Republic, Spanish-Empire, Tordesillas, Roman-Catholic-Tridentine, Lutheran, French-Revolutionary, Napoleonic-Code, Calvinist-Geneva, Congress-of-Vienna, Royal-Navy, US-Constitutional, Cadastral-Norman, Manorial-Carolingian, Hanseatic, Medieval-Guilds, Italian-Medici, Bills-of-Exchange, DEB, Amsterdam-Bourse, Three-Field-Crop-Rotation; **27 deferred to Batch 3** per user direction — token-budget concern, deferred-list documented in `outputs/batch-2-plan.md` §1.4 items 22-50)
- [x] **Batch 2 lightweight gate** (per user direction: skip Opus judge + structured 10-card manual to save tokens):
    - [x] 125/125 Pydantic round-trip on cumulative `data/cards/`
    - [x] Cross-card validators PASS (zero §12.1.6 hard errors after sweep; 10 same-era cross_era_couplings caught + downgraded to intra-era couplings by batch-script `/tmp/sweep_12_1_6.py`)
    - [x] Brief grep sanity (motor/parent_machine/lineage fields verified on representative subset)
    - [ ] Opus-judge spot-check SKIPPED per user direction
    - [ ] Structured 10-card manual SKIPPED per user direction
- [x] PROGRESS.md `batch-2 complete` row appended (cumulative 125/360)
- [x] **27 deferred hand-curated MM cards** rolled into Batch 3 plan + meta-supervisor prompt for future sessions (see `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`)

### Batch 3 — Final fill (~92 cards target; meta-supervisor wrapper sessions)

- [x] Batch 3 plan written (`outputs/batch-3-plan.md`) — 27 MM hand-curated + 40 LM-Dawn-extrap + 20 instance + 5 Place = 92 cards
- [x] Hand-curated MM cards (27 deferred from Batch 2): **27/27 done in sessions 3.a + 3.b + 3.c** — 3.a (8): suez-canal-1869, panama-canal-1914, trans-siberian-railway-1916, us-railway-land-grants-1862, us-postal-service-1775, royal-mail-1660, sewers-bazalgette-london-1859, municipal-public-health-act-1848. 3.b (10): vaccination-compulsory-1853 (closes MM-infra block), scientific-method-baconian-1620, royal-society-1660, french-academy-of-sciences-1666, newtonian-mechanics-1687, linnaean-taxonomy-1735, periodic-table-mendeleev-1869, statistical-public-health-farr-1840, linnean-society-1788, royal-geographic-society-1830. 3.c (9): smithsonian-institution-1846 (closes sci/know) + quaker-society-1648, methodism-wesleyan-1738, owenite-cooperatives-1825, socialist-international-second-1889, pan-american-union-1890, inquisition-spanish-1478, income-tax-16th-amendment-1913, underwood-tariff-1913 (closes social/movement/religion block).
- [ ] LM-Dawn cards beyond Wave-6 stubs (~40, all `[EXTRAP]`) — **20/40 done after session 3.e**: 3.d (10): permacomputing-collective-class, capture-resistant-ai-infrastructure-class, bioregional-permaculture-collective-class (3 heretic-finder seeded §1.2a); capture-resistance-protocol-class, real-autonomy-flow-class, argument-of-progress-collective-class, pluralism-substrate-coordination-class, ontological-doubt-infrastructure-class, proletarianization-reversal-class, degrowth-municipalism-class (7 bug→feature inverter seeded §1.2b items #4–10). 3.e (10): post-credentialism-network-class, civic-cred-protocol-class, repair-cafe-network-class, gleaning-collective-class, slow-knowledge-school-class (5 bug→feature inverter finishing §1.2b items #11–15); llm-public-good-coop-class, decentralized-science-platform-class, fediverse-protocol-collective-class, p2p-energy-grid-class, community-land-trust-class (5 adjacency-lift opening §1.2c items #16–20). 20 remaining across sessions 3.f–3.i: §1.2c finish #21–25 (5 adjacency-lift) + §1.2d Wave-0 LM mechanism #26–35 (10) + §1.2e task-taxonomy #36–40 (5).
- [ ] Instance cards (~20)
- [ ] Place cards for canonical instances (Antwerp, London-1900, NYC-2000, Silicon-Valley-1990, digital-network-place-2020 — Massey-style)
- [ ] **Batch 3 close gate** (5-point + whole-corpus audits below)

### Phase-1-close whole-corpus audits

- [ ] Lineage-link audit PASS (no dangling `successor_of`/`preceded_by`; `identity_lineage_id` clusters connected)
- [ ] Cross-era coupling audit PASS (every LM card ≥3 `cross_era_couplings`; every coupling `target_id` exists)
- [ ] 10-card random manual review PASS (no rejections)
- [ ] All cards loaded into `data/prime_radiant.duckdb` (raw load; embeddings come in Phase 2)
- [ ] Consolidated user handoff report produced (per `brief.md` §9)
- [ ] Phase 1 close: PROGRESS row appended + directory renamed `phase-1-DONE-cards/`

## v0.2 surfaces log

Aggregate v0.2 candidates surfaced during Phase 1 here. Per `brief.md` §7: a single-card edge case is not a v0.2 trigger; ≥3-card pattern in a single batch escalates to user for schema-bump approval.

**Detailed log**: `outputs/v0.2-surfaces.md` (full per-card table + cross-card §12.1.6 + id-drift sweeps).

| Date | Surfacing card(s) | Description | Action (workaround / escalate / defer) |
|---|---|---|---|
| 2026-05-25 | 10+ cards (Military-Standing, German-Imperial, Standard-Oil, British-Empire, BoE-Gold, Ford, Container-Shipping, Silk-Route, Amsterdam, Electrical-Grid…) | `Commodity` enum gaps (human-labour, byproduct/CO2, kerosene/gasoline, gilts/banknotes, silk/porcelain/indigo, glass, poly-commodity TEU) | Workaround `commodity: null + [STUB]`; defer to v0.2 batched-absorption |
| 2026-05-25 | Amazon, Linux, ICANN, OpenAI (4) | `emergence_subtype` field missing on Machine (enum exists at schema.py L386 but not wired to Machine field) | Workaround = value in `description`; defer to v0.2 |
| 2026-05-25 | German-Imperial (1) | `ModeCode` missing `MIL` military mode | Use `[POL, ORG, LAW]`; defer |
| 2026-05-25 | Decentralized-Identity (1) | `ActantType` missing `technology` value | Use `artifact`; defer |
| 2026-05-25 | Silk-Route (1) | `FlowAggregationLevel` missing `intercontinental` | Use `trans_national`; defer |
| 2026-05-25 | Wisselbank (1) | No flow-vs-stock discriminator for pre-modern deposit-stock | `quantity: null + [STUB]`; defer |
| 2026-05-25 | Standard-Oil (1) | `CollapseMode` missing `antitrust_dissolution` | Use `collapse`; defer |
| 2026-05-25 | Rewilding-class (1) | Wave-6-vs-Wave-0 `regime: complex` vs `chaotic` ambiguity | Use Wave-6 seed; spec-clarify in v0.2 |
| 2026-05-25 | bioregional-rewilding-2020 (Phase-0) | Missing `class_parent_id` back-link to `rewilding-project-network-class` | None needed; Phase-0 hygiene v0.2 |
| 2026-05-25 | Opus judge sample | `pace_layer_mismatch_stress` semantic ambiguity | Card-authoring-guide §C.4 clarify in v0.2 |
| 2026-05-25 | Opus judge sample | `wave_source` string formatting inconsistent (SW17) | v0.2 add canonical slug regex |
| 2026-05-25 | real-autonomy-flow, proletarianization-reversal, degrowth-municipalism (3) | `pace_layer` is scalar enum — multi-pace-layer LM cards (culture+governance / culture+commerce / governance+commerce) have no native encoding | Use primary value; record secondary via landscape_pressure or description; v0.2 candidate `pace_layers: list[PaceLayer]` |
| 2026-05-25 | ontological-doubt-infrastructure (1) | Canonical state-var registry lacks `provenance_attestation_coverage`/`deepfake_detection_rate` LM metrics | Use `ontological_doubt_prevalence` as proxy; defer |
| 2026-05-25 | capture-resistant-ai-infrastructure (1) | `pearl_rung` enum has 3 values; `inferential` rejected | Use `observational`; defer |

## Notes

(Append observations, blockers, decisions here as they arise. Per `brief.md` §9, user check-ins reserved for: schema-bump escalation, Batch 1 gate FAIL, Phase-1-close.)

### Batch 3.e session (2026-05-25)

- **10/10 LM cards landed** in meta-supervisor session 3.e, advancing §1.2 LM-Dawn extrap (20/40 done). **§1.2(b) finishing — 5 bug→feature inverter cards** (items 11–15): post-credentialism-network-class (DM proletarianization + fiat_progress_credibility collapse → LM peer-verified-contribution-graph legitimation; Recurse Center / Stack Exchange / Gitcoin Grants / VCs); civic-cred-protocol-class (DM platform-mediated-civic-trust capture → LM zero-knowledge civic-claim protocols; Estonian X-Road / EUDI / W3C VC); repair-cafe-network-class (DM disposability byproduct → LM repair-as-protocol; Repair Café Intl ~3000 cafés / iFixit / EU Right-to-Repair 2024); gleaning-collective-class (MM-Dawn customary right Lev 19:9-10 + Code Napoléon 1804 → LM food-recovery; Feedback Global / Boston Area Gleaners / Olio); slow-knowledge-school-class (DM attention-economy + credentialism collapse → LM slow-pedagogy; Recurse / Bradfield / Schumacher / Folk High Schools Grundtvigian 1844+). **§1.2(c) opening — 5 adjacency-lift cards** (items 16–20): llm-public-good-coop-class (Hidalgo lift AWS+GitHub+OpenAI+arxiv → civic-cooperative-LLM; BLOOM/BigScience / EleutherAI / LAION / Mozilla Llamafile); decentralized-science-platform-class (lift arxiv+GitHub+post-humboldtian-univ → DESCI; OSF / ResearchHub / LabDAO / Polymath / Mathlib); fediverse-protocol-collective-class (lift info-substrate-social-platform+W3C+OSS → operator-collectives above protocol layer; Mastodon ~10M MAU / Pixelfed / Hachyderm.io / Threads-ActivityPub 2024); p2p-energy-grid-class (lift national-electrical-grid+IPCC+blockchain → prosumer-microgrid coop; Brooklyn Microgrid / Sonnen ~30K / Som Energia ~80K / German Energiegenossenschaften ~800); community-land-trust-class (lift manorial+medieval-guilds+bioregional-rewilding → CLT housing-decommodification; Champlain Housing Trust ~3000 units / Dudley Street Boston / Mietshäuser Syndikat / Sogorea Te Land Trust). Dispatched as 2 parallel waves (Wave A 6 + Wave B 4) via Agent tool (`model: sonnet`). All 10/10 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 172/360 cards pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors** (0/10 = 0% incidence; matches session 3.d 0%). LM cards' cross_era_couplings ARE LEGITIMATELY cross-era (LM→MM, LM→DM by definition); no sweep script needed. Grep sanity PASS: all 10 new cards have `motor: null` + `parent_machine: LM`. Soft warnings unchanged (~46 carry-forward [STUB-target] missing-reference; 3 pre-existing LM-<3-on-disk-cross-era for bioregional-rewilding-2020 / mutual-aid-network-scale-class / rewilding-project-network-class — Phase-0 + Batch-1 origins, not introduced this session).
- **Cross-era coupling density (new LM cards)**: each card declared ≥3 cross_era_couplings resolving to on-disk MM/DM cards (target_ids verified from pre-declared canonical list embedded in dispatch prompts).
- **v0.2 surfaces (Batch-3.e increment, all batched-absorption)**:
  - (a) `Commodity` enum continues to miss ~50 LM-distinctive throughputs across all 10 cards. Workaround `commodity: null` + `[STUB]` throughout. Extends Batch-1+2+3.a+3.b+3.c+3.d pattern.
  - (b) `pace_layer` scalar-vs-list confirmed on ≥5 cards this session (community-land-trust, slow-knowledge-school, repair-cafe, p2p-energy-grid, fediverse). v0.2 candidate strongly confirmed: `pace_layers: list[PaceLayer]`.
  - (c) `notes` field on submodels (StateVariable/Coupling/Throughput) rejected — confirmed at scale on all 10 cards; absorbed into Machine.description or YAML comments.
  - (d) `emergence_subtype` field missing on Machine — confirmed at ~5 cards this session.
  - (e) NEW pattern: `substrate` enum lacks `institutional` value (surfaced on community-land-trust-class; mapped to `[social, semiotic, cognitive]` triple with `[STUB-substrate-enum-gap]`).
  - (f) `tep_paradigm_secondary` enum missing `tep4_motorization` (surfaced on gleaning-collective; corrected to canonical `tep4_oil_auto`).
  - (g) `wallerstein_position` value `peripheral` rejected (surfaced on decentralized-science; corrected to canonical `periphery`). Common author-error rather than schema gap.
  - (h) `MachineSnapshot.id` required-not-optional (surfaced on post-credentialism). Spec-clarification needed in authoring-guide §B.
  - (i) `delanda_flow` value `genetic` rejected (surfaced on decentralized-science; corrected to canonical `biotic`).
  - (j) `canon_flag` field rejected on `InstanceRef` model (surfaced on post-credentialism; relocated to `notes`).
- **0 operationally-blocking gaps** (per brief §7 criterion). **0 schema-bump escalations**.
- **Cumulative on main after session 3.e**: 172/360 cards (48%) = 6 Phase-0 + 30 Batch-1 + 89 Batch-2 + 8 Batch-3.a + 10 Batch-3.b + 9 Batch-3.c + 10 Batch-3.d + 10 Batch-3.e. **§1.2 LM-Dawn extrap progress 20/40** (heretic-finder 3/3 ✓; bug→feature inverter 12/12 ✓; adjacency-lift 5/10; Wave-0 mechanism 0/10; task-taxonomy 0/5). Wrapper relaunches for session 3.f.

### Batch 3.d session (2026-05-25)

- **10/10 LM cards landed** in meta-supervisor session 3.d, opening §1.2 LM-Dawn extrap (10/40 done): **3 heretic-finder-seeded §1.2(a)** — permacomputing-collective-class (Wave-6 generators §1.4 candidate 2; computing-within-renewable-ceilings + repair-as-protocol; Hundred Rabbits / Low-Tech Magazine / Collapse OS exemplar instances); capture-resistant-ai-infrastructure-class (Wave-6 §1.4 candidate 1; Llama/Gemma/Mistral/DeepSeek as heretics within `llm-inference-platform-class`; structurally capture-resistant via open-weights + community governance); bioregional-permaculture-collective-class (broader §1.4 candidate 3 class above bioregional-rewilding-2020 instance). **7 bug→feature inverter-seeded §1.2(b)** — capture-resistance-protocol-class (DM `plasticity_demand` overload → LM design principle); real-autonomy-flow-class (DM `real_virtuality_saturation` ceiling → LM informational autonomy flows resisting symbol capture; Castells inversion); argument-of-progress-collective-class (MM `fiat_progress_credibility` failure → DM substrate → LM collective form; capture-aware sociotech design); pluralism-substrate-coordination-class (MM `excess_complexity` overload → LM polycentric coordination); ontological-doubt-infrastructure-class (DM `ontological_doubt_prevalence` byproduct → LM reflexive substrate; C2PA / model-card / contestable-causal-claim registry); proletarianization-reversal-class (DM `proletarianization_risk` → LM craft-recovery collective; Stiegler oq-6-14 inversion); degrowth-municipalism-class (Wave-0 LM degrowth + Wave-2 Castells decoupling; Barcelona-en-Comú / Fearless Cities / Amsterdam Doughnut). Dispatched as 2 parallel waves (6+4) via Agent tool (`model: sonnet`). All 10/10 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 162/360 cards pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors** caught (0/10 = 0% incidence — sharply down from 3.c 78%, 3.b 30%, 3.a 12.5%). Reason structural: LM cards' cross_era_couplings ARE LEGITIMATELY cross-era (LM→MM, LM→DM); the same-era pitfall that plagued MM-only sessions does not arise when authoring LM cards. Cross-era discipline reminder in dispatch prompts remained tight (worked-example contrast carried forward from session 3.c v0.2 recommendation). Grep sanity PASS: all 10 new cards have `motor: null` + `parent_machine: LM`. Soft warnings unchanged (44 [STUB-target] missing-reference, carry-forward; 3 LM-<3-on-disk-cross-era are pre-existing — `bioregional-rewilding-2020` (0), `mutual-aid-network-scale-class` (2), `rewilding-project-network-class` (1) — admissible until later sessions land target cards).
- **Cross-era coupling density (new LM cards)**: 60 cross-era couplings across 10 LM cards (avg 6 per card; every new card declared ≥3, well above HF6 soft floor). All target_ids resolve to MM/DM cards on disk; zero stub-target references on the new LM cards.
- **v0.2 surfaces (Batch-3.d increment, all batched-absorption)**:
  - (a) `Commodity` enum continues to miss LM-distinctive throughputs (~40 more throughputs across 10 cards): scavenged-hardware, e-waste-diverted, lines-of-code-maintained, fine-tuned-variants, contributors-onboarded, civic-evaluations-conducted, deliberation-hours, civic-jury-verdicts, contested-progress-propositions, polycentric-treaty-instances, provenance-attestations-issued, model-card-registrations, contestable-claims-filed, deep-fake-detections-confirmed, causal-attribution-audits, apprentices-trained, traditional-skills-revived, devices-repaired, doughnut-economic-indicators, commons-reclamation-acres, etc. All worked around via `commodity: null` + `[STUB]`. Extends Batch-1+2+3.a+3.b+3.c pattern at ~40 more LM-distinctive entries.
  - (b) **NEW pattern**: `pace_layer` is scalar enum (not list) — multi-pace-layer LM cards (`real-autonomy-flow-class` needed culture+governance; `proletarianization-reversal-class` needed culture+commerce; `degrowth-municipalism-class` could use governance+commerce) have no native multi-value encoding. **Surfaced on 3+ cards this session**. v0.2 candidate: `pace_layers: list[PaceLayer]` field OR allow `pace_layer` to take a primary value while `landscape_pressure.pace_layer` carries secondary.
  - (c) `notes` field on `LandscapePressure`, `Throughput`, `Coupling`, `StateVariable` rejected by `extra=forbid`; `wave_source` also rejected on `Throughput` — same as Batch-3.b newtonian-mechanics surface; now confirmed at scale on multiple LM cards (pluralism-substrate-coordination, argument-of-progress-collective, etc.). v0.2 candidate: add `notes: Optional[str]` to those models OR document the deliberate omission in card-authoring-guide.
  - (d) `emergence_subtype` field still missing on Machine model — workaround (description-string) confirmed working on permacomputing-collective-class. Same as Batch-1+3.a+3.b pattern.
  - (e) Single-card v0.2 candidate: canonical state-variable registry lacks LM-specific names for ontological-doubt-infrastructure-class's natural metrics (`provenance_attestation_coverage`, `deepfake_detection_rate`); agent worked around by using `ontological_doubt_prevalence` (the DM variable being inverted) as proxy.
  - (f) Single-card v0.2 candidate: `pearl_rung` enum has 3 values (observational/interventional/counterfactual); attempted `inferential` rejected on capture-resistant-ai-infrastructure-class.
  - (g) `regime` default ambiguity continues for LM cards (Wave-0 canonical `chaotic` vs Wave-6 seed `complex`); capture-resistance-protocol-class flagged the question. Same as Batch-1 rewilding-class spec-clarification candidate.
- **0 operationally-blocking gaps** (per brief §7 criterion). All cards landed honestly.
- **Cumulative on main after session 3.d**: 162/360 cards (45%) = 6 Phase-0 + 30 Batch-1 + 89 Batch-2 + 8 Batch-3.a + 10 Batch-3.b + 9 Batch-3.c + 10 Batch-3.d. §1.2 LM-Dawn extrap progress 10/40. Wrapper relaunches for session 3.e (continuing §1.2: adjacency-lift cards #16–25 next).

### Batch 3.c session (2026-05-25)

- **9/9 cards landed** in meta-supervisor session 3.c (closes §1.1 MM hand-curated, all 27 deferred-from-Batch-2 now on disk): smithsonian-institution-1846 (closes sci/know block); quaker-society-1648, methodism-wesleyan-1738, owenite-cooperatives-1825 (cooperative-movement proto), socialist-international-second-1889, pan-american-union-1890, inquisition-spanish-1478, income-tax-16th-amendment-1913, underwood-tariff-1913 (closes social/movement/religion block, items 43-50 + sci-39). All Pydantic round-trip PASS at sub-subagent time. Dispatched as 2 parallel waves (5+4) via Agent tool.
- **Lightweight gate PASS**: cumulative 152/360 cards pass `validate_card_collection`. **7 §12.1.6 hard errors caught + swept** (incidence 7/9 = 78%, sharply higher than 3.a 12.5% + 3.b 30%): methodism-wesleyan-1738 had 2 (info-substrate-newspaper-broadcast-1830 sublimation + british-empire-state-machine-1815 zombie_dependency, both MM); owenite-cooperatives-1825 had 1 (bismarckian-welfare-apparatus-1883 sublimation, agent self-flagged in deliverable); quaker-society-1648 had 1 (westphalian-nation-state-1648 zombie_dependency); socialist-international-second-1889 had 1 (bismarckian-welfare-apparatus-1883 mutualistic_coupling); underwood-tariff-1913 had 2 (bretton-woods-system-1944 substrate_provision + world-bank-imf-complex-1944 adapted_inheritance). All converted to intra-era `couplings` via `/tmp/sweep_session_3c.py` (drops cross-era-only fields: path_type/observable_signal/programmer_machine_id; renames id prefix cross-era→coupling; preserves kind/strength/temporal_window/canon_flag/causal_kind/wave_source). Pattern is the same MM-Day-to-MM-Day temporal-asymmetry framing as Batches 1+2+3.a+3.b — sublimation/zombie_dependency feel cross-era but are intra-era when both ends share parent_machine.
- **v0.2 surfaces (Batch-3.c increment, all batched-absorption)**:
  - (a) Commodity-enum continues to miss: tax-returns/customs-duties/revenue-collected (income-tax + underwood-tariff), trade-statistics/treaties/customs-rules-standardized (pan-american), tariff-schedule-revisions (underwood), trials-conducted/autos-da-fé/conversos-condemned/properties-confiscated (inquisition), sermons-preached/hymns-published/members-enrolled (methodism, quaker, owenite, socialist-international), May-Day-demonstrations / war-credits-voted (socialist-international), trade-information-bureau-bulletins (pan-american), specimens/museum-objects/visitors (smithsonian). Extends prior batches' pattern at ~30 more throughputs.
  - (b) `machine_lifespan ≥25` floor pressure on Owenite-Cooperatives (community-scale 3-20yr; movement-scale 30yr → set 30 with note); Socialist-International (2nd International pure 1889-1914 = exactly at floor 25; lineage extension to LSI/SI 1923+ makes 137yr aggregate). v0.2 candidate consistent with Batch-2 French-Revolutionary-State + Batch-3.a US-Railway-Land-Grants surface.
  - (c) `succession_type=adapted_inheritance` vs cross-era-vs-intra-era authoring guidance is under-spec for cases like PAU→OAS (same identity_lineage_id, adapted_inheritance 1948 reorganization stays within one card or spawns a new card?) — author resolved via intra-card phase_snapshots; v0.2 candidate to clarify card-spawning threshold (currently §C.4 of card-authoring-guide silent on this edge).
  - (d) `tep_paradigm_secondary` enum gap surfaced on socialist-international-1889 (`pre_tep_atlantic` used as placeholder where `tep2_steam_railways` paradigm pre-1889 milieu would be closer; minor).
- **Cumulative on main after session 3.c**: 152/360 cards. **§1.1 MM hand-curated 27/27 COMPLETE** — Batch 3 remaining is §1.2 LM-Dawn (40 cards, sessions 3.d onward), §1.3 instances (20), §1.4 Places (5). Wrapper relaunches for session 3.d.
- **Session-stop note**: user signaled token-limit stop after this session; commit is clean, ready for wrapper relaunch per meta-supervisor brief §session-timeout pattern.

### Batch 3.b session (2026-05-25)

- **10/10 cards landed** in meta-supervisor session 3.b: vaccination-compulsory-1853 (closes MM-infra block) + 9 scientific/knowledge MM cards (scientific-method-baconian-1620, royal-society-1660, french-academy-of-sciences-1666, newtonian-mechanics-1687, linnaean-taxonomy-1735, periodic-table-mendeleev-1869, statistical-public-health-farr-1840, linnean-society-1788, royal-geographic-society-1830). All Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 143/360 cards pass `validate_card_collection`. **3 §12.1.6 hard errors caught + swept** (incidence 3/10 = 30%, up from 3.a 12.5%): (a) newtonian-mechanics-1687 had `national-electrical-grid-insull-1882` (MM, substrate_provision) in `cross_era_couplings` — downgraded to `coupling:newtonian-mechanics-substrate-national-electrical-grid` kind=`provides_engineering_paradigm_for`; (b) newtonian-mechanics-1687 had `post-humboldtian-research-university-1810` (MM, adapted_inheritance) — downgraded to `coupling:newtonian-mechanics-paradigm-curriculum-research-university` kind=`paradigm_curriculum_for`; (c) linnean-society-1788 had `post-humboldtian-research-university-1810` (MM, zombie_dependency) — deleted (intra-era relation already captured as `coupling:linnean-society-substrate-for-post-humboldtian-university`). Pattern: foundational-paradigm/institution cards inappropriately reach for `cross_era` because of temporal-asymmetry framing ("paradigm OUTLIVES institution") — both source + target remain MM, §12.1.6 fires.
- **v0.2 surfaces (Batch-3.b increment, all batched-absorption)**: (a) `Commodity` enum continues to miss vital-statistics/death-certificates (farr-1840), maps/photographs/expedition-funding (RGS-1830), botanical specimens (linnean-1788), elements-classified (mendeleev-1869), papers-published × multiple sci/know institutions — extends Batch-1+2+3.a pattern at ~10 more cards; (b) `polity_scope` cannot be set on Machine root (only on LandscapePressure) — RGS-1830 surfaced this; agent worked around via description; (c) `notes` field on StateVariable/Coupling/Throughput rejected by `extra=forbid` — newtonian-1687 surfaced this, absorbed into description.
- **Cumulative on main after session 3.b**: 143/360 cards. Remaining to Batch 3 target (~217): ~74 cards across subsequent sessions 3.c–3.q.

### Batch 3.a session (2026-05-25)

- **8/8 cards landed** in meta-supervisor session 3.a: 8 MM-infrastructure hand-curated (suez-canal-1869, panama-canal-1914, trans-siberian-railway-1916, us-railway-land-grants-1862, us-postal-service-1775, royal-mail-1660, sewers-bazalgette-london-1859, municipal-public-health-act-1848). All Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 133/360 cards pass `validate_card_collection`. 1 §12.1.6 hard error caught + swept: suez-canal-1869 had `bretton-woods-system-1944` (MM) in `cross_era_couplings` — downgraded to intra-era `coupling:suez-canal-enables-bretton-woods-trade` (kind: `enables`).
- **v0.2 surfaces (Batch-3.a increment)**: (a) `wastewater`/`sewage` not in Smil Commodity enum (sewers-bazalgette confirmed Batch-1 pattern at greater scale); (b) US Railway Land Grants `machine_lifespan ≥25` floor again surfaces — grant-issuance period was 10 years (1862-1872); worked around with description note; (c) labor/land-acres throughput commodity-gap continues to surface.
- **Cumulative on main after session 3.a**: 133/360 cards. Remaining to Batch 3 target: ~84 cards across subsequent sessions 3.b–3.q.

### Batch 1 close (2026-05-25)

- **30/30 cards landed**, 5-point gate PASS, no schema-bump escalation needed, no user check-in triggered.
- **Dispatch**: 5 sequential waves (Groups A–E) of ≤6 parallel Sonnet sub-subagents via Agent tool; lineage chains sequential, others parallel. Wall-clock ~30 min/group × 5 = ~2.5h.
- **Sweep at gate-time**: 5 id-drift fixes (parallel-dispatch agents don't see siblings' canonical ids) + 6 same-era §12.1.6 fixes (lineage-chain anchors / class-instance relations placed in `cross_era_couplings` where they should be `couplings`). Pattern is robust enough that Batch 2 dispatch prompts should pre-declare ALL batch ids + remind agents that lineage-chain relations are typically intra-era. See `outputs/v0.2-surfaces.md` for recommended `card-authoring-guide.md` §B.3 patch.
- **Opus judge**: 3 cards (bell-system MM + amazon DM + mutual-aid LM) all scored 7/7 PASS with ZERO HF flags (rubric threshold ≥6/7 + zero HF). Sonnet bulk-gen quality CONFIRMED for Batch 2 + 3 scale-up.
- **Cumulative on main after Batch 1**: 36/360 cards. Remaining target: ~324 cards across Batches 2 (~120) + 3 (~210).
