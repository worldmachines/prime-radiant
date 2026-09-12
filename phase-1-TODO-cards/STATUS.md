# Phase 1 — Status

**Created**: 2026-05-24 (skeleton); **rewritten** 2026-05-25 (post-Phase-0 + Phase −1 close).
**Phase brief**: `brief.md` (sibling — supervisor's operating manual).
**Closes when**: ≥200 validated cards on main in `data/01_raw/cards/`, lineage + cross-era audits PASS, 10-card manual review PASS, `data/08_reporting/prime_radiant.duckdb` populated. Rename to `phase-1-DONE-cards/`.
**Blocked by**: nothing — Phase 0 + Phase −1 both closed 2026-05-25.

## Cumulative card count

- **Already in `data/01_raw/cards/` from Phase 0 A.3** (6 cards): `venice-1500-maritime-trade.yaml`, `joint-stock-company-mercantile-1602.yaml`, `joint-stock-company-industrial-1850.yaml`, `joint-stock-company-platform-1980.yaml`, `wikipedia-2001.yaml`, `bioregional-rewilding-2020.yaml`.
- **Target**: ~485 (floor 200, ceiling 500) per `MVP_PLAN.md` §1.6 — revised 2026-05-27 from ~360 by user direction (lateral expansion for knowledge-graph substrate depth; see `outputs/batch-3-plan.md` §1.7 18-cluster expansion). Net new in Phase 1: ~479.
- **Current cumulative**: **400/500 (80%)** post-session-3.u (2026-08-11): 15 §1.7.g
  care/reproduction/household cards, **closing the §1.7.g cluster at 15/15**. Era split
  **MM 199 / DM 115 / LM 86**. Gates at close: `validate_card_collection` PASS 400; Pydantic
  round-trip 15/15; §8.1 arrow-of-time 0; §12.1.6 0; Tensions heading 400/400 corpus-wide,
  15/15 new cards × 4 entries, all 15 carry `heretic_incubation`; DISTINCT FROM banner 15/15.
  The final sub-batch gated with **zero soft warnings as well as zero hard** — every
  session-sibling reference authored across the four sub-batches resolves on disk, so the batch
  contributes no new dangling `[STUB-target]`s. **Opus judge 4/4 PASS** (≥6/7 dims, zero
  hard-fails; **215 source entries checked → 58 distinct tuples, zero fabrications, zero
  misattributions, zero wrong years** — a second consecutive clean session); 9 judge defects
  fixed in-session. Prior: **385/500** post-session-3.t (2026-08-10): 14 §1.7.f cultural/ritual
  cards, **closing the §1.7.f cluster at 25/25**. Era split MM 193 / DM 106 / LM 86. Gates at close:
  `validate_card_collection` PASS 385; Pydantic round-trip 14/14; §8.1 arrow-of-time 0; §12.1.6 0;
  Tensions parse 14/14 cards × 4 rows, 0 error-severity failures, all 14 carry `heretic_incubation`;
  Opus judge 4/4 PASS (≥6/7 dims, zero hard-fails, **zero fabricated citations found** across 48
  checked source entries — materially better than 3.s). Prior: **371/500** post-session-3.s: 19 §1.7.e LM-Day cards (5 adopted from orphaned drafts + 14 authored), **completing the LM-Day mid-stage cluster**. Gates at close: `validate_card_collection` PASS 371; `ingest_cards` 0 errors (§8.1 = 0, §12.1.6 = 0) after `rm -f` + fresh run; Tensions parse 371/371 cards, 1,270 entries, 0 zero-parse, 0 hard failures; `uv run pytest` 1,484 passed / 1 skipped / 1 xfailed. Earlier: 352/500 post-3.r-final (2026-08-09); 255/500 post-3.n (2026-06-02), plus Phase 0 §8.1 remediation (357→0 across 155 cards).
- **3.s merge hazard — stale draft copies**: while 3.s was running, main banked the five raw orphaned drafts at `phase-1-TODO-cards/salvage/drafts-3s/` (commit `2b9f499`). Those are the **pre-adoption** versions and still contain the two factual defects 3.s found and fixed (Common Ground Collective founder "King" — not a founder; and Dr Catherine Day mis-listed as a chair of the 2016-2018 Irish Citizens' Assembly rather than of its 2020-2021 successor). The adopted, **repaired** versions are the ones in `data/01_raw/cards/` (see commit `abd560d`). After merging 3.s, either delete `phase-1-TODO-cards/salvage/drafts-3s/` or mark it superseded — otherwise a later session may "recover" the stale drafts and reintroduce the defects. Paths do not collide, so the merge itself is clean.
- **Two things a merging agent must do** (unchanged from 3.r-final, and they apply again to 3.s): (1) run `uv run python scripts/bootstrap_aliases.py` — `canonicalize` fails CLOSED on unknown authors and this session added ~321 author + ~183 tool aliases; without it 7 `test_ingest_e2e.py` tests error out. **3.s deliberately did NOT commit `conf/base/aliases/`** (reverted before each commit) so the alias files stay conflict-free on main; regenerating them is a one-command, idempotent, merge-safe step. (2) `rm -f data/08_reporting/prime_radiant.duckdb` before re-running `ingest_cards` — the pipeline is NOT idempotent against a populated DuckDB and dies with a foreign-key constraint error on re-write.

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
    - [x] cross-card validators PASS on cumulative `data/01_raw/cards/` (zero hard errors; 6 same-era §12.1.6 violations + 5 id-drifts caught + fixed at gate-time; soft warnings = [STUB-target] missing-references + 3 LM-≤3-on-disk-cross-era — admissible until Batches 2/3 land target cards)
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
    - [x] 125/125 Pydantic round-trip on cumulative `data/01_raw/cards/`
    - [x] Cross-card validators PASS (zero §12.1.6 hard errors after sweep; 10 same-era cross_era_couplings caught + downgraded to intra-era couplings by batch-script `/tmp/sweep_12_1_6.py`)
    - [x] Brief grep sanity (motor/parent_machine/lineage fields verified on representative subset)
    - [ ] Opus-judge spot-check SKIPPED per user direction
    - [ ] Structured 10-card manual SKIPPED per user direction
- [x] PROGRESS.md `batch-2 complete` row appended (cumulative 125/360)
- [x] **27 deferred hand-curated MM cards** rolled into Batch 3 plan + meta-supervisor prompt for future sessions (see `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`)

### Batch 3 — Final fill (~92 cards target; meta-supervisor wrapper sessions)

- [x] Batch 3 plan written (`outputs/batch-3-plan.md`) — 27 MM hand-curated + 40 LM-Dawn-extrap + 20 instance + 5 Place = 92 cards
- [x] Hand-curated MM cards (27 deferred from Batch 2): **27/27 done in sessions 3.a + 3.b + 3.c** — 3.a (8): suez-canal-1869, panama-canal-1914, trans-siberian-railway-1916, us-railway-land-grants-1862, us-postal-service-1775, royal-mail-1660, sewers-bazalgette-london-1859, municipal-public-health-act-1848. 3.b (10): vaccination-compulsory-1853 (closes MM-infra block), scientific-method-baconian-1620, royal-society-1660, french-academy-of-sciences-1666, newtonian-mechanics-1687, linnaean-taxonomy-1735, periodic-table-mendeleev-1869, statistical-public-health-farr-1840, linnean-society-1788, royal-geographic-society-1830. 3.c (9): smithsonian-institution-1846 (closes sci/know) + quaker-society-1648, methodism-wesleyan-1738, owenite-cooperatives-1825, socialist-international-second-1889, pan-american-union-1890, inquisition-spanish-1478, income-tax-16th-amendment-1913, underwood-tariff-1913 (closes social/movement/religion block).
- [x] LM-Dawn cards beyond Wave-6 stubs (~40, all `[EXTRAP]`) — **40/40 done after session 3.g** (§1.2 LM-Dawn extrap bucket CLOSED): 3.d (10): permacomputing-collective-class, capture-resistant-ai-infrastructure-class, bioregional-permaculture-collective-class (3 heretic-finder seeded §1.2a); capture-resistance-protocol-class, real-autonomy-flow-class, argument-of-progress-collective-class, pluralism-substrate-coordination-class, ontological-doubt-infrastructure-class, proletarianization-reversal-class, degrowth-municipalism-class (7 bug→feature inverter seeded §1.2b items #4–10). 3.e (10): post-credentialism-network-class, civic-cred-protocol-class, repair-cafe-network-class, gleaning-collective-class, slow-knowledge-school-class (5 bug→feature inverter finishing §1.2b items #11–15); llm-public-good-coop-class, decentralized-science-platform-class, fediverse-protocol-collective-class, p2p-energy-grid-class, community-land-trust-class (5 adjacency-lift opening §1.2c items #16–20). 3.f (10): cooperative-platform-class, public-interest-tech-collective-class, water-stewardship-watershed-class, open-hardware-fab-collective-class, seed-saving-network-class (5 adjacency-lift finishing §1.2c items #21–25); self-organized-criticality-flow-class, rewilding-fraction-state-monitor-class, liveness-temporal-coupling-collective-class, argument-of-progress-public-class, capture-resistance-index-coordination-class (5 Wave-0 LM mechanism opening §1.2d items #26–30). 3.g (10): liveness-fluctuation-tolerance-class, new-nature-density-collective-class, pluralism-substrate-infrastructure-class, gramsci-gap-bridging-collective-class, dawn-machine-substrate-knowledge-class (5 Wave-0 LM mechanism finishing §1.2d items #31–35); cross-era-prediction-collective-class, transition-foresight-network-class, edit-language-collective-class, retrieval-knowledge-commons-class, mutual-aid-protocol-extension-class (5 task-taxonomy §1.2e items #36–40).
- [x] Instance cards (~20) — **20/20 done after session 3.i (§1.3 instance bucket CLOSED ✓)**: 3.h (10): east-india-company-instance-1709, hudsons-bay-company-1670, bank-of-amsterdam-1609, massachusetts-bay-company-1629, london-times-1785, reuters-1851, standard-oil-instance-1882, singer-sewing-machine-co-1851 (8 MM instances) + facebook-instance-2004, instagram-instance-2010 (2 DM instances). 3.i (10): github-actions-instance-2018, aws-s3-instance-2006, tesla-energy-platform-instance-2015 (DM instance of MM grid class — intentional cross-class-era pattern), chatgpt-instance-2022, claude-instance-2024, gemini-instance-2023 (6 DM instances Wave A) + knepp-estate-rewilding-2001, linux-as-lm-heretic-instance-1991 (distinct LM-framing of same Linux phenomenon as existing DM-classed `linux-open-source-ecosystem-1991`), low-tech-magazine-instance-2007, mutual-aid-disaster-relief-instance-2017 (4 LM instances Wave B).
- [x] Place cards for canonical instances — **5/5 done in session 3.j (§1.4 Place CLOSED ✓)**: antwerp-1500-1568 (Braudel 4th-hub MM-Day apogee), london-1900 (Sassen MM-Day apex), new-york-city-2000 (Sassen DM apex), silicon-valley-1990 (DM platform-cluster region; place_subtype=region not city), digital-network-place-2020 (LM Massey non-bounded; motor=null; Castells space-of-flows).
- [x] **Batch 3 close gate** (4-of-5 PASS; whole-corpus audits PARTIAL — see escalation):
    - [x] 217/217 Pydantic round-trip PASS (cumulative)
    - [x] Cross-card validators PASS after §12.1.6 sweep (3 entries swept: antwerp×2 + sv×1; root cause = dispatch-prompt-text-framing overriding era-tag info)
    - [x] 5-card manual spot-check PASS (motor/parent_machine/is_place/flows blocks verified; london 9 canonical sources; digital-network LM-EXTRAP + canonical 51-name state-vars; sv 49/49 EXTRAP/CANON balance)
    - [ ] Opus-judge spot-check SKIPPED per Batch-2 user-direction precedent (token-budget); deferred to dedicated invocation if user requests
    - [x] No new operationally-blocking v0.2 gap (5 surfaces: 4 batched-absorption continuations + 3 NEW Place-specific single-card v0.2 candidates — SpatialExtent.non_bounded / GaWCTier.Alpha++ / TransitionPathway.collapse)

### Phase-1-close whole-corpus audits

**2026-05-27 user direction**: "follow the original plan; disregard past supervisor token-budget recommendations". Audit criteria NOT relaxed; Phase 1 continues toward brief §1 + MVP_PLAN.md §3 target ~360. See `outputs/batch-3-plan.md` §1.6 + §1.7 for the extended composition.

- [ ] Lineage-link audit PASS — **resolution plan**: populate 6 unique missing predecessor cards per `outputs/batch-3-plan.md` §1.6.a (national-park-1872 MM, conservation-ngo-1960 MM→DM, university-platform-bayh-dole-1980 DM, central-bank-digital-EXTRAP LM, info-substrate-genai-EXTRAP LM, university-open-knowledge-LM-EXTRAP LM). After these land, all 11 dangling `successor_of`/`preceded_by` pointers resolve.
- [x] Cross-era coupling audit PASS — **RESOLVED 2026-05-27 in session 3.l**: 3 LM cards backfilled per §1.6.b. After edits: bioregional-rewilding-2020 7 couplings (4 on-disk: national-park-1872 + conservation-ngo-1960 + three-field-crop-rotation-1000 + wikipedia-2001 — all ≥4 on-disk target met); rewilding-project-network-class 7 couplings (4 on-disk: post-humboldtian-1810 + national-park-1872 + conservation-ngo-1960 + arxiv-preprint-infrastructure-1991); mutual-aid-network-scale-class 6 couplings (4 on-disk: meta-social-media-platform-2004 + us-new-deal-admin-state-1933 + quaker-society-1648 + owenite-cooperatives-1825). All 3 cards now ≥3-on-disk-cross-era; HF6 hard PASS at Phase-1-close criterion satisfied.
- [ ] 10-card random manual review PASS — deferred to final batch-3-close session (session 3.y per `outputs/batch-3-plan.md` §1.8)
- [ ] All cards loaded into `data/08_reporting/prime_radiant.duckdb` (raw load; embeddings come in Phase 2) — final batch-3-close item
- [ ] Consolidated user handoff report produced (per `brief.md` §9) — final batch-3-close session
- [ ] Phase 1 close: PROGRESS row appended + directory renamed `phase-1-DONE-cards/` — at cumulative ~344 (post-§1.6 + §1.7) per `outputs/batch-3-plan.md` §1.8 sequencing

### §1.6 + §1.7 extended composition (added 2026-05-27 per user direction)

- [x] **§1.6.a** — 6 missing predecessor cards landed (audit resolution) in session 3.k (2026-05-27): `national-park-1872`, `conservation-ngo-1960`, `university-platform-bayh-dole-1980`, `central-bank-digital-EXTRAP`, `info-substrate-genai-EXTRAP`, `university-open-knowledge-LM-EXTRAP`
- [x] **§1.6.b** — 3 LM card cross-era backfill edits committed in session 3.l (2026-05-27): `bioregional-rewilding-2020` (+3 entries: conservation-ngo-1960 adapted_inheritance / three-field-crop-rotation-1000 zombie_dependency / wikipedia-2001 substrate_provision; on-disk 1→4), `rewilding-project-network-class` (+3 entries: national-park-1872 adapted_inheritance / conservation-ngo-1960 adapted_inheritance / arxiv-preprint-infrastructure-1991 substrate_provision; on-disk 1→4), `mutual-aid-network-scale-class` (+2 entries: quaker-society-1648 adapted_inheritance / owenite-cooperatives-1825 adapted_inheritance; on-disk 2→4)
- [x] **§1.7.a** — MM cluster fill (**CORE COMPLETE post-3.n**; 21 authored in 3.n on top of 11 prior; the 3 plan candidates NOT authored — krupp-thyssen-industrial-1811 / mm-34-bbc-1922 / nyse-1817 — are already-on-disk duplicates of krupp-armaments-1811 / broadcast-media-bbc-rca-1922 / nyse-market-maker-1792). Authored in 3.m (10 cards 2026-05-27): 6 pre-modern empires (`roman-republic-public-administration-509bce`, `byzantine-imperial-administration-330`, `caliphate-abbasid-administration-750`, `ottoman-millet-system-1453`, `mughal-revenue-jagir-system-1556`, `qing-imperial-examination-1644`) + 4 religious institutions (`papal-states-administration-756`, `jesuit-society-of-jesus-1540`, `anglican-church-establishment-1534`, `eastern-orthodox-patriarchate-1054`). Plus `encyclopedie-diderot-1751` [DONE in 3.k as scope-expansion fold-in]. **Authored in 3.n (21, all PASS; cumulative 255)**: tokugawa-bakuhan-shogunate-1603, song-paper-money-jiaozi-1023, buddhist-sangha-monastic-economy-500bce, second-temple-judaism-rabbinic-70, us-steel-corporation-1901, general-electric-edison-1892, westinghouse-electric-1886, siemens-halske-1847, dupont-chemicals-corporation-1802, imperial-chemical-industries-1926, ig-farben-chemical-cartel-1925 (successor_of german-chemical-industry-1865), london-stock-exchange-1801, tokyo-stock-exchange-1878, paris-bourse-1724, mm-16-german-imperial-railway-1871, mm-22-progressive-era-trust-busting-1890, mm-25-trade-union-act-1871, underground-book-trade-france-1750-1789 + 3 non-Western §1.7.a-expansion substitutes (mali-empire-mansa-musa-1312, inca-mit-a-ayllu-1438, mongol-yuan-pax-mongolica-1206).
- [ ] **§1.7.a expansion** — MM non-Western (+20). **3/20 DONE in 3.n** (mali-empire-mansa-musa-1312, inca-mit-a-ayllu-1438, mongol-yuan-pax-mongolica-1206). **~17 remaining**: songhai / aksum-solomonic / kingdom-of-kongo / zulu-impi / aztec-mexica / vijayanagara / khmer-angkor / srivijaya-thalassocracy / majapahit / mamluk-egypt / safavid-persia / cossack-hetmanate / tibetan-ganden-phodrang / korean-joseon-yangban / mongol-yam-postal / potosi-silver / bantu-iron-age
- [ ] **§1.7.b** — DM cluster fill (~32: 8 social/media + 6 SaaS/productivity + 6 fintech + 6 APAC + 4 AI/data infra + 15 non-Western DM = naspers / mtn / safaricom-m-pesa / tata / reliance-jio / petrobras / vale / embraer / aramco / saudi-pif / temasek / khazanah / byd / xiaomi / nubank)
- [ ] **§1.7.c** — Instance cluster fill (~40: 15 DM platform + 8 LM + 7 MM-Day + 10 non-Western = grameen-yunus / sewa / shofco / bolsa-família / nrega / khan-academy / bandung-conference / wangari-maathai-greenbelt / zapatista-caracoles / standing-rock-nodapl)
- [x] **§1.7.d** — Place cluster fill **COMPLETE** (sessions 3.r + 3.r-final). Every id on the plan's combined seed list (10 original + 15 non-Western) is now on disk. Landed in 3.r (10, commit 85ad2d0): genoa / bruges / florence / lisbon / paris / berlin / istanbul / shanghai / singapore / tokyo. Landed in 3.r-final (14 = 6 adopted + 8 authored, commits 49fcb08 / 66437aa / this one): **adopted from orphaned drafts** — cairo-1800-2025, dubai-2000-2020, hong-kong-1980-2020, johannesburg-1886-2025, lagos-2000-2025, nairobi-2000-2025; **authored, closing the plan seed list** — mumbai-1850-2025, bangalore-bengaluru-1990-2025, jakarta-1990-2025, mexico-city-1500-2025; **authored as supervisor-selected geographic expansion** (plan §1.7 explicitly licenses close-equivalent substitution; these fill real gaps — Latin American industrial-financial apex, the Korean directive-credit developmental state distinct from Tokyo's keiretsu form, the specified-not-accreted SEZ, and the apparel chain's terminus) — sao-paulo-1890-2025, seoul-1953-2020, shenzhen-1980-2020, dhaka-1971-2025. Place cards on disk: 31.
- [x] **§1.7.e** — LM-Day mid-stage cluster fill **COMPLETE** (sessions 3.s-dead + 3.s). Every id on the plan's combined seed list (18 original + 12 non-Western, of which 5 non-Western entries duplicate the original list) is now on disk or deliberately deduped.
    - **Landed by the earlier, aborted 3.s attempt** (already on main at session start, 5): `climate-emergency-org-class`, `extinction-rebellion-network-class`, `agroforestry-cooperative-class`, `land-back-coalition-class`, `doughnut-economics-municipality-class`.
    - **Adopted in 3.s from orphaned drafts** (5, commit ae9511a; 2 later repaired in abd560d): `citizens-assembly-deliberation-class`, `disaster-collectivism-network-class`, `participatory-budgeting-municipality-class`, `relocalization-currency-class`, `wellbeing-economy-government-class`.
    - **Authored in 3.s, closing the original seed list** (7): `ecological-grief-collective-class`, `civic-data-trust-class`, `public-interest-internet-archive-class`, `ecological-debt-coordination-class`, `platform-cooperative-federation-class`, `fab-city-municipality-class`, `open-source-pharma-collective-class`.
    - **Authored in 3.s, closing the non-Western expansion** (7): `ubuntu-cooperatives-southern-africa-class`, `buen-vivir-andean-coordination-class`, `swadeshi-postdevelopment-india-class`, `community-radio-india-class`, `african-feminist-collective-class`, `indigenous-data-sovereignty-class`, `pacific-climate-resilience-network-class`.
    - **Deduped, not authored (1)**: `degrowth-policy-collective-class` — covered by the on-disk pair `degrowth-municipalism-class` (municipal post-growth programme) + `wellbeing-economy-government-class` (national/transnational post-growth government coordination, adopted this session). Authoring it would have produced a third card sitting between two existing ones with no distinct mechanism. Recorded here so a later session does not re-dispatch it.
    - LM cards on disk after 3.s: **86**. Cluster total: 5 + 5 + 14 = 24 cards across the two 3.s attempts.
    - Every 3.s card carries an explicit "DISTINCT FROM &lt;nearest on-disk neighbour&gt;" banner paragraph — the cluster is dense and near-duplication was the main authoring risk.
- [x] **§1.7.f** — Cultural/cosmological/ritual/festival **COMPLETE at 25/25** (two sessions, both
    labelled 3.t). Every id on the plan's seed list is on disk; nothing deferred, nothing deduped.
    - **3.t-partial (11, merged as `bf55a3b`)**: all 8 calendar systems — `gregorian-calendar-1582`,
      `hijri-islamic-calendar-622`, `hindu-vedic-panchanga-calendar-class`,
      `mayan-long-count-calendar-class`, `chinese-lunisolar-calendar-class`,
      `persian-jalali-calendar-1079`, `ethiopian-coptic-calendar-class`,
      `hebrew-jewish-calendar-class` — plus the first 3 festival machines
      (`olympic-games-modern-1896`, `fifa-world-cup-1930`, `kumbh-mela-12-yearly-class`).
      **Note for future sessions: this STATUS file's §1.7.f checkbox was still unticked when 3.t
      resumed, and the count line still read 371.** The resuming supervisor found the 11 on disk
      only by grepping `data/01_raw/cards/`. Tick the checkbox in the same commit as the cards.
    - **3.t continuation (14)**: festival/ritual block closed — `hajj-saudi-administration-class`,
      `eid-al-fitr-coordination-class`, `lunar-new-year-coordination-class`,
      `carnival-rio-trinidad-class`, `day-of-the-dead-dia-de-muertos-class`; storytelling block
      closed — `hollywood-studio-system-1920`, `bollywood-mumbai-cinema-1913`,
      `nollywood-nigerian-cinema-1992` [DM], `hong-kong-cinema-shaw-1958`,
      `k-pop-trainee-system-sm-1995` [DM]; cuisine block closed —
      `italian-cuisine-substrate-class`, `chinese-cuisine-eight-regional-substrate-class`,
      `indian-mughlai-cuisine-substrate-class`, `japanese-washoku-substrate-class`.
    - Every 3.t-continuation card carries the "DISTINCT FROM &lt;nearest on-disk neighbour&gt;" banner
      (the 3.s rule). The Opus judge checked this specifically and found **none of the sampled
      cards mergeable** — differentiation is mechanism-level throughout, and it is the batch's
      strongest property. The four cuisine cards were deliberately authored as a *spectrum of
      authenticity-enforcement mechanisms* (Italian statutory-IP consortia → Japanese state
      certification → Indian single contested GI → Chinese no enforcement organ at all), which is
      what keeps four "cuisine" cards from collapsing into one.
- [x] **§1.7.g** — Care/reproduction/household **COMPLETE at 15/15** (session 3.u, 2026-08-11).
    Every id on the plan's seed list (`outputs/batch-3-plan.md` lines 521–539) is on disk; nothing
    deferred, nothing deduped, no near-duplicate found on the pre-flight disk grep.
    - **Exam/credential block (5)**: `gaokao-chinese-college-exam-1952` [MM],
      `jee-iit-indian-engineering-exam-1961` [MM], `grandes-ecoles-concours-france-1794` [MM],
      `hagwon-korean-cram-school-class` [DM], `juku-japanese-cram-school-class` [DM].
    - **Kinship/marriage block (3)**: `dowry-system-south-asia-class` [MM],
      `hindu-marriage-act-india-1955` [MM], `gay-marriage-legalization-2015-class` [DM].
    - **Health-financing/delivery block (4)**: `nhs-uk-national-health-service-1948` [MM],
      `bismarckian-pflegeversicherung-1995` [DM], `cuban-medical-internationalism-class` [DM],
      `singaporean-medisave-1984` [DM].
    - **Care-labour/reproduction block (3)**: `filipina-ofw-domestic-worker-network-1974` [DM],
      `indian-aanganwadi-childcare-1975` [DM], `ivf-clinic-reproductive-economy-class` [DM].
    - Every card carries the "DISTINCT FROM &lt;nearest on-disk neighbour&gt;" banner (the 3.s rule).
      The exam sub-cluster was the dense-near-duplication risk and each of its five cards
      differentiates against the other four **and** against `qing-imperial-examination-1644`.
- [ ] **§1.7.h** — Biophysical/agronomic/material (~22: 8 crops + 3 livestock + 5 water + 4 mining + 2 land/forest)
- [x] **§1.7.i** — Criminal/shadow-economy (~12: cartels + mafias + hawala + offshore + cybercrime + trafficking)
    - **12/12 landed — CLUSTER COMPLETE** (4 in session 3.w + 4 in 3.x + 4 in 3.y, all 2026-09-10).
      Corpus 424 -> 428 -> **432/500**. Every id on the `batch-3-plan.md` §1.7.i seed list is on disk.
    - **Session 3.y — sub-batch 2 of 2, the cluster's close-out** (`docs/briefs/2026-09-10/AUTHOR-cards-3y.md`):
      `russian-laundromat-money-laundering-2008` [DM instance, 2010-2014, lifespan 4],
      `conti-ransomware-collective-2020` [DM instance, 2020-2022, lifespan 2],
      `lazarus-group-north-korean-apt-class` [DM class, 2009-live],
      `wildlife-trafficking-network-class` [DM class, 1975-live]. Four DM cards, authored in the
      brief's order (laundromat + conti concurrent, then lazarus, then wildlife last).
      **The cluster's through-line, made explicit across three of the four cards**: each is a
      *conversion machine* whose distinctive step is the manufacture of a legitimating document —
      a Moldovan court order on a fabricated debt, a forged SWIFT payment instruction, a CITES
      captive-breeding certificate. The laundering is not the smuggling; it is the paperwork.
      Authored as two intra-era `parallel_class` edges from the wildlife card to the laundromat
      and lazarus cards.
      **ID-DATE deviation**: `russian-laundromat-money-laundering-2008` carries a 2008 suffix but
      the sourced operating window is 2010-2014; recorded as an ID-DATE NOTE in the card's
      `description`, id string left unchanged (the 3.x ASCII-id precedent — record the deviation,
      do not rename).
    - Gates at close (session 3.y): `gate_cards.py` 4/4 PASS (0 hard, 0 soft) and `--all` PASS at
      432 (0 hard, 397 waived — the legacy baseline, unchanged and not grown; 233 soft);
      `validate_card_collection` PASS at 432; Pydantic round-trip 4/4; Tensions heading 4/4;
      `DISTINCT FROM` banner 4/4 (5 / 5 / 4 / 5 banner paragraphs); `snapshot_sources.py --verify`
      **65/65 quoted spans** (one matched after typographic folding, still a pass);
      `bootstrap_aliases.py` +6 authors, no drift; all four pre-commit hooks Passed on every card
      commit; `tests/pipelines/test_ingest_e2e.py` 7 passed; full suite with credentials blanked
      **1850 passed / 3 skipped / 1 xfailed in 187 s** — exactly the pre-session baseline.
    - **Pin discipline**: 44 top-level sources, **41 pinned**, 3 honestly unpinned with the exact
      command and error in `notes` and no figure asserted from any of them (UN Security Council
      DPRK Panel of Experts S/2024/215 — HTTP 202 async placeholder, then a 55-char language stub;
      the DOJ Park Jin Hyok complaint / 2021 indictment — HTTP 200 with zero extractable text; the
      UNODC World Wildlife Crime Report — two candidate URLs, both 404). One PNAS DOI pinned
      through the automatic Wayback fallback after an HTTP 403. **Zero fabricated `oldid`s, DOIs,
      URLs or hashes.**
    - **Couplings**: 15 intra-era + 9 cross-era authored; 21 declined in prose with the reason on
      the card. `parasitic_extraction` (RESTRICTED per R2) authored exactly once —
      `russian-laundromat -> westphalian-nation-state-1648`, newer-extracts-older,
      `relation_direction: source_to_target` — and not used at all on the other three.
      `structural_homology` used once (`wildlife -> opium-bengal-china-trade-class`, MM, DEAD
      1793-1917, family-2c, exempt from the co-liveness gate) — the R1 kind earning its keep on a
      DEAD target that would otherwise have been a decline. Both `substrate_provision` edges on
      the wildlife card follow the Castells rule (`programmer_machine_id: null`).
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.y section): the `Commodity` narcotics/
      contraband gap recurred as predicted and widened to wildlife products (3 STUBs on the
      wildlife card, 1 on the laundromat card) — **third consecutive session**; and a real prompt
      defect, `snapshot_sources.py` has **no `--wayback` flag** although the 3.y brief and the Live
      patches both instruct authors to retry with one.
    - **Session 3.x — 4 cards, the first real cluster push at §1.7.i** (`docs/briefs/2026-09-10/AUTHOR-cards-3x.md`):
      `italian-mafia-cosa-nostra-class` [MM, 1865-live], `yakuza-japanese-boryokudan-class`
      [MM, 1700-live], `triads-hong-kong-chinese-class` [MM, 1845-live],
      `russian-bratva-organized-crime-1991` [DM instance, 1991-live, authored last].
      Three MM classes + one DM instance; the three classes are each other's nearest neighbours
      and each differentiates against the other two **and** against `hawala-islamic-financial-network-class`.
      **ASCII-id deviation**: the seed list writes `bōryokudan`; ids are ASCII on disk, so the
      card is `yakuza-japanese-boryokudan-class`.
    - Gates at close (session 3.x): `gate_cards.py` 4/4 PASS (0 hard, 0 soft);
      `validate_card_collection` PASS at 428; Pydantic round-trip 4/4; Tensions heading 4/4;
      `DISTINCT FROM` banner 4/4 (3 / 4 / 4 / 5 banners); `snapshot_sources.py --verify`
      **58/58 quoted spans**; `bootstrap_aliases.py` no drift; all four pre-commit hooks Passed
      on every card commit (3.w's dead `core.hooksPath` is fixed — hooks fire on this worktree);
      `tests/pipelines/test_ingest_e2e.py` 7 passed; full suite with credentials blanked
      **1850 passed / 3 skipped / 1 xfailed in 190 s** — exactly the pre-session baseline.
    - **Pin discipline**: 20 top-level sources, **19 pinned**, 1 honestly unpinned with a `notes`
      reason (a print book with no URL). Zero fabricated `oldid`s, DOIs or hashes.
    - **Couplings**: 17 intra-era + 11 cross-era authored; 10 declined in prose with the reason on
      the card. `parasitic_extraction` (RESTRICTED per R2) authored exactly once — `bratva ->
      westphalian-nation-state-1648`, newer-extracts-from-older, `relation_direction:
      source_to_target`; one older-extracts-newer mechanism (yakuza -> `coinbase-crypto-exchange-2012`)
      refused by the restriction and recorded as prose only.
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.x section): the `Commodity` enum has
      no value for narcotics/precursors (3 flows across 2 cards) or for diverted military
      materiel (1 flow); `capital_florin` is the enum's only capital member and is carrying
      1992 voucher-privatisation equity; and the Live patches' "2-3 banners is typical" line reads
      as a cap, which cost the bratva author a near-trim of load-bearing banners before it died.
    - **Session incident**: the 3.x supervisor and its 4th Sonnet author both died at a
      session-limit 429 with the bratva card uncommitted. A successor supervisor resumed from
      `AGENT_STATE.md` on the same worktree, reviewed the card, declined the dead author's
      intended trim on corpus evidence, and committed it with hooks. **The AGENT_STATE.md
      protocol worked as designed** — nothing was re-authored.
    - Remaining 4 §1.7.i ids (cybercrime / trafficking / the rest of the seed list) are untouched
      and still on the seed list in `outputs/batch-3-plan.md` §1.7.i. *(As of 3.x. All four landed
      in session 3.y above; the cluster is closed.)*
    - **4/12 landed (session 3.w, 2026-09-09)** — a deliberately small *provenance-tooling smoke
      test*, not a cluster push: `hawala-islamic-financial-network-class` [MM],
      `offshore-tax-haven-cayman-bvi-class` [DM], `medellin-cartel-pablo-escobar-1976` [DM],
      `sinaloa-cartel-narcotraffic-1989` [DM]. Corpus 420 -> **424/500**. Gates at close:
      `gate_cards.py` 4/4 PASS (0 hard, 0 soft); `validate_card_collection` PASS 424; Pydantic
      round-trip 4/4; Tensions heading 4/4; DISTINCT FROM banner 4/4 (one added by the supervisor
      — see below); `snapshot_sources.py --verify` **80/80 quoted spans**, every one matched first
      try; all four pre-commit hooks Passed in 5.0 s; `test_ingest_e2e` 7 passed.
    - **First cards in the corpus authored under the WS-P1 pin rule end to end.** 21 top-level
      sources: 17 pinned, 4 honestly unpinned with a `notes` reason (a print book, a paywalled
      DOI, an OECD page and an FATF report that the fetcher could not reach). Zero fabricated
      identifiers. 25 new snapshots (store 111 -> 136, 2.9 -> 3.9 MB).
    - **Tooling report — the session's primary deliverable**: `docs/briefs/2026-09-10/SMOKE-REPORT-3w.md`.
      Three blockers: `core.hooksPath` points at a dead pre-move path so the pre-commit hook has
      never fired on a real commit; the `DISTINCT FROM` banner is gate-enforced but documented
      nowhere an author reads; `snapshot_sources.py --url` cannot fetch PDFs and is 403-blocked by
      the agency sites `docs/PROVENANCE.md` §7 tells authors to pin. Remaining 8 §1.7.i ids are
      untouched and still on the seed list in `outputs/batch-3-plan.md` §1.7.i. *(As of 3.w. Four
      of those eight landed in session 3.x above; four remain.)*
- [x] **§1.7.j** — Subaltern/resistance/liberation (~22: 4 maroon/slave-resistance + 5 anti-colonial + 3 civil-rights + 3 indigenous + 4 feminist/LGBT/disability + 3 trade-union) — **CLOSED 22/22**
    - **22/22 landed — CLUSTER COMPLETE** (sessions 3.z + 3.aa + 3.ab + 3.ac + 3.ad, 2026-09-10).
      Corpus 432 -> 437 -> 442 -> 447 -> 451 -> **454/500**. Every one of the six sub-lists is on
      disk: "Slave / Maroon resistance (4)", "Anti-colonial / independence (5)", "Civil-rights
      infrastructure (3)", "Indigenous rights / land-back (3)", "Feminist / LGBT / disability (4)"
      and "Trade unions / class-struggle (3)". **0 §1.7.j seeds remain** in
      `outputs/batch-3-plan.md` §1.7.j.
    - **Session 3.ad — sub-batch 5 of 5, the closer** (`docs/briefs/2026-09-10/AUTHOR-cards-3ad.md`):
      `iww-wobblies-1905` [MM instance, 1905-live, lifespan 160, 1440 lines],
      `indian-aituc-citu-trade-union-class` [MM **class**, 1920-live, 1120 lines],
      `south-african-cosatu-1985` [**DM** instance, 1985-live, lifespan 60, 1093 lines].
      Two MM + one DM, closing the "Trade unions / class-struggle (3)" sub-list and the cluster.
      Authored in the brief's order (iww + aituc-citu concurrent, then cosatu last), never more
      than two Sonnet authors at a time.
    - **The through-line for this sub-batch: three answers to the question of what a union should
      be attached to.** (1) `iww` is the **attached-to-nothing** pole: one big union, no party
      affiliation, no contracts, direct action at the point of production — a machine that
      survived its own near-extermination (Bisbee, Everett, Centralia, the Criminal Syndicalism
      prosecutions, the 1924 schism) as a membership collapse rather than a death, and is
      therefore authored alive with `t_active_end: null` and `collapse_mode` unset.
      (2) `indian-aituc-citu` is the **attached-to-many** pole: political pluralisation as the
      machine's defining structural property — one workforce, many rival federations, each a
      party's labour arm, competing for recognition at the same plant. (3) `cosatu` is the
      **attached-to-one** pole and the DM terminus: a single federation, one union per industry,
      embedded in a governing alliance — the case where the attachment becomes the contradiction,
      since the strike weapon now points at a government the machine helped elect.
    - **Provenance**: 35 top-level sources across the three cards, **32 pinned, 1 honestly
      unpinned, 2 print-monograph exceptions**. **78/78 quoted spans verify** (35 / 22 / 21).
      `gate_cards.py` 3/3 PASS (0 hard, 0 soft); `validate_card_collection` PASS at 454;
      `bootstrap_aliases.py` clean; `tests/pipelines/test_ingest_e2e.py` 7 passed after every
      card; all four pre-commit hooks Passed on every card commit, **none bypassed**. Zero
      §12.1.6 hard errors, zero id-drift, zero fabricated identifiers. `DISTINCT FROM` banners
      9 / 8 / 8 = **25**. Couplings **7 intra + 6 cross**. Full suite at close: **1850 passed /
      3 skipped / 1 xfailed** — identical to the pre-session baseline, so no frozen-count test
      needed relaxing and **no card was edited to satisfy a census**.
    - **Two sources were dropped or left unpinned rather than approximated**: "Trade Unions Act,
      1926" has no dedicated Wikipedia article under either the comma or no-comma title (the
      statute's detail was sourced through "Trade unions in India" instead), and "South African
      Railway and Harbour Workers Union" does not resolve as a standalone article title. Both
      attempts are recorded in the card headers and the source `notes`; neither produced an
      invented `oldid`.
    - **The destructive-interference gap fired on all three cards** — the Palmer-raid/Criminal-
      Syndicalism suppression of the IWW, the 1975-77 Emergency's MISA detention of Indian union
      officials, and the 1985-90 States of Emergency plus the 2012 Marikana shooting. Four more
      lost edges, exactly the shape 3.ac predicted the trade-union seeds would want. Every author
      declined the coupling, wrote the mechanism into DECLINED COUPLINGS prose, and carried it
      into a Tension. See `outputs/v0.2-surfaces.md` batch-3.ad.
    - **Session 3.ac — sub-batch 4 of 5** (`docs/briefs/2026-09-10/AUTHOR-cards-3ac.md`):
      `wspu-suffragettes-uk-1903` [MM instance, 1903-1917, DEAD, lifespan 14, 1425 lines],
      `stonewall-act-up-lgbt-1969` [**DM** instance-of-lineage, 1969-live, lifespan 80, 1405 lines],
      `ada-uncrpd-disability-rights-1990` [**DM** instance, 1990-live, lifespan 150, 1211 lines],
      `ni-una-menos-argentina-2015` [**LM** instance, 2015-live, lifespan 50, 1117 lines].
      One MM + two DM + one LM, closing the "Feminist / LGBT / disability (4)" sub-list. Authored
      in the brief's order (wspu + stonewall concurrent, then ada, then ni-una-menos last), never
      more than two Sonnet authors at a time.
    - **The through-line for this sub-batch: what a rights claim does when it has no war to fight
      and no franchise to win — four ways of converting a grievance into an obligation.**
      (1) `wspu` is the **organisation** pole: a family-governed, subscription-funded,
      single-issue machine that manufactured political salience out of deliberate illegality and
      died at 14 years, its `collapse_mode` argued to `reorganization` (the Women's Party) rather
      than claimed as the corpus's missing success-termination member — partial enfranchisement
      arrived in **1918, after the machine was already gone**. (2) `stonewall-act-up` is the
      **repertoire** pole: one machine across a lineage break, where what reproduces is not an
      organisation but a way of staging confrontation for media capture, and whose most durable
      output is a *procedural* one — the expert-patient apparatus that reshaped drug approval.
      (3) `ada-uncrpd` is the **instrument** pole: the same claim written once as a template and
      run through litigation and ratification, and the batch's direct answer to the brief's
      declaration-vs-statute question — UNDRIP aspires, the ADA sues, and the card encodes that
      asymmetry structurally (`heavy_or_light: heavy_light_asymmetric`) rather than only in prose.
      (4) `ni-una-menos` is the **network** pole and the LM terminus: no membership, no treasury,
      no leadership, spreading by copying a name and a repertoire, able to convene a country-scale
      strike without a permanent body — and it is authored with an explicit `structural_homology`
      back to the WSPU a century earlier, network against organisation, the pairing the brief
      predicted.
    - **Provenance**: 24 top-level sources across the four cards, **24 pinned, 0 unpinned** — the
      third consecutive §1.7.j sub-batch needing no print-monograph exception. **117/117 quoted
      spans verify** (33 / 32 / 32 / 20). `gate_cards.py` 4/4 PASS (0 hard, 0 soft);
      `validate_card_collection` PASS at 451; `bootstrap_aliases.py` clean;
      `tests/pipelines/test_ingest_e2e.py` 7 passed after every card; all four pre-commit hooks
      Passed on every card commit, **none bypassed**. Zero §12.1.6 hard errors, zero id-drift,
      zero fabricated identifiers. `DISTINCT FROM` banners 4 / 5 / 5 / 5 = **19**. Couplings
      **7 intra + 11 cross**.
    - **One source was dropped because it does not exist, rather than approximated**: both the
      English and Spanish Wikipedia articles titled *Lucia Perez* resolve to a Spanish Eurovision
      singer, not the 2016 femicide victim whose case triggered the first #NiUnaMenos strike, and
      the hatnote's redirect loops back to the `Ni una menos` article already cited. The author
      recorded the attempt in the card header and sourced the victim facts through the main
      article instead of inventing an identifier for an article that is not there.
    - **Three cross-source discrepancies recorded rather than reconciled**: Chiara Paez's
      body-discovery date (11 May EN vs 10 May ES), the first march's city count (70 EN vs
      "ochenta" ES), and ACT UP's own article eliding a 20-month gap before the January 1992 TAG
      split that TAG's dedicated article dates precisely. The WSPU author additionally flagged the
      infobox's loose "1917/1918" against a consistent November-1917 body text as a resolved
      ambiguity, not a conflict.
    - **Session 3.ab — sub-batch 3 of 5** (`docs/briefs/2026-09-10/AUTHOR-cards-3ab.md`):
      `sncc-snic-1960` [MM instance, 1960-1970, DEAD, lifespan 10, 1464 lines],
      `black-panther-party-1966` [MM instance, 1966-1982, DEAD, lifespan 16, 1561 lines],
      `american-indian-movement-aim-1968` [MM instance, 1968-live, lifespan 100, 1544 lines],
      `un-drips-indigenous-2007` [**DM** instance, 2007-live, lifespan 120, 1062 lines],
      `idle-no-more-canada-2012` [**LM** instance, 2012-live, lifespan 35, 1052 lines].
      Three MM + one DM + one LM — **the first §1.7.j sub-batch spanning all three eras**, and the
      batch that closes both the civil-rights and the indigenous sub-lists. Authored in the brief's
      order (sncc + panthers concurrent, then aim + undrip, then idle-no-more last).
    - **The cluster's through-line for this sub-batch: four forms a rights claim can take once it
      stops being a war, arranged as a descending ladder of organisational density.**
      (1) `sncc` is a **direct-action / local-organising** machine set against the NAACP's
      litigation docket — and it is the corpus's cleanest counter-example to 3.z's
      success-termination gap: it did NOT end in victory, it eroded (finance, COINTELPRO, the
      failed 1968 Panther merger), so `collapse_mode: gradual` is SET and argued explicitly
      against `underground-railroad-1830`'s deliberately-unset field. (2) `black-panther-party`
      keeps the armed frame but makes **the survival programmes the throughput** — breakfast,
      clinics, the Oakland Community School are what the machine produced at volume, which is why
      COINTELPRO's campaign against the breakfast programme (not against its politics) is the
      card's sharpest evidence. (3) `aim` is the same decade and the same tactic family with a
      **different sovereignty claim**: treaty-based nation-to-nation standing rather than equal
      citizenship, with Wounded Knee 1973 load-bearing. (4) `un-drips` moves the same claim into a
      **declaration machine** whose outputs are legal-normative text and its uptake, with all
      causal power running through states that have armies and budgets — and records New Zealand's
      **2023 re-reversal** of its own 2010 endorsement, i.e. uptake is not a one-way ratchet.
      (5) `idle-no-more` is the LM terminus: a **network with no membership roll, no central
      command and no headquarters**, propagating by teach-in, round dance and hashtag rather than
      by continuous organisational operation — authored expressly as the structural contrast to
      AIM, which has chapters, a Legal Rights Center and a 1993 split into two named successor
      bodies.
    - **Provenance**: 44 top-level sources across the five cards, **44 pinned, 0 unpinned** — the
      second consecutive §1.7.j sub-batch needing no print-monograph exception. **175/175 quoted
      spans verify** (43 / 44 / 43 / 29 / 16). `gate_cards.py` 5/5 PASS; `validate_card_collection`
      PASS at 447; `bootstrap_aliases.py` clean; `tests/pipelines/test_ingest_e2e.py` 7 passed;
      all four pre-commit hooks Passed on every card commit, **none bypassed**. Zero §12.1.6 hard
      errors, zero id-drift, zero fabricated identifiers. `DISTINCT FROM` banners 11 / 7 / 4 / 3 / 4.
    - **Seven cross-source discrepancies recorded rather than reconciled**, the most of any §1.7.j
      sub-batch: AIM's dedicated Alcatraz article flatly denying AIM involvement in the 1969-71
      occupation (the card follows it and **drops Alcatraz as a throughput**), the Wounded Knee
      paralysis-victim identity, an internal date conflict inside the Wounded Knee article, the
      Hampton/Clark raid shot count (80 vs 100+), *The Black Panther*'s peak circulation
      (250,000 vs 300,000+), SNCC's COFO founding attribution, and Idle No More's own article
      contradicting itself on November vs December 2012.
    - **The 3.aa USER ESCALATION was fixed on main before this session dispatched** (`09a1bf8`,
      `throughput_intensity_index` census relaxed to `>= 35`). Full suite credentials-blanked is
      back at the 1850/3/1 baseline, green. **No card was edited to satisfy a census, and this
      session edited no test.**
    - **Run as a SUCCESSOR session for the second consecutive time.** The first 3.ab supervisor
      died at a session-limit 429 with four cards committed and card 5 on disk; the orchestrator
      checkpointed it as a `--no-verify` WIP commit and the successor `reset --soft`-ed that
      commit away and re-committed card 5 **through the hooks**, so nothing entered history
      unhooked. 3.aa's successor pattern therefore now has a second, different failure point
      (mid-batch rather than post-orientation) and it held both times.
    - **Session 3.aa — sub-batch 2 of 5** (`docs/briefs/2026-09-10/AUTHOR-cards-3aa.md`):
      `african-national-congress-anc-1912` [MM instance, 1912-live, lifespan 180, 1448 lines],
      `vietnamese-viet-minh-1941` [MM instance, 1941-1951, DEAD, lifespan 10, 1057 lines],
      `algerian-fln-1954` [MM instance, 1954-live, lifespan 130, 1508 lines],
      `cuban-26-of-july-movement-1953` [**DM** instance, 1955-1961, DEAD, lifespan 6, 1177 lines],
      `naacp-civil-rights-1909` [MM instance, 1909-live, lifespan 220, 1342 lines].
      Four MM + one DM — the first mixed-era §1.7.j batch. Authored in the brief's order
      (anc + viet-minh concurrent, then fln + m-26-7, then naacp last).
    - **The cluster's through-line for this sub-batch: four ways a liberation machine relates to
      the state it produces, plus one machine that never wants to be a state.**
      (1) `viet-minh` **dissolves into it** — merged into Mat tran Lien Viet on 7 March 1951 and
      stops existing as a machine; the anti-American war belongs to the successor state, not to
      this card. (2) `cuban-26-of-july-movement` does the same thing one era later and far faster
      — merged into the ORI in July 1961, `machine_lifespan` 6 — and is the sub-batch's DM control:
      same guerrilla-to-state shape, but with broadcast/press amplification as a weapon (Radio
      Rebelde, the Matthews NYT interview that resurrected a movement reported dead). (3) `anc`
      and (4) `fln` both **become the ruling party and keep their own name**, the INC sublimation
      shape — but `fln` is the sharpest case in the corpus of a machine that **outlives its own
      founding purpose**: the war ended in 1962, the machine did not, and it has run on banked
      legitimacy and hydrocarbon rent for sixty years since. (5) `naacp` is the deliberate
      contrast that closes the sub-batch: a **legal-strategy machine whose throughput is CASES**,
      not fighters, territory or a state — a docket selected, sequenced and appealed to build
      precedent, which changes a polity by accumulating rulings and never becomes the government.
      Its two required banners (vs `underground-railroad-1830`: moving people out of reach of the
      law vs moving the law itself; vs `anc`: rights litigation vs liberation movement) are the
      sub-batch's organising contrast.
    - **`collapse_mode` gap fired twice more.** `viet-minh` and `m-26-7` both end by **merging at
      strength** into the organisation they created — neither gradual decay, nor catastrophe, nor
      reorganization-into-a-rival. Both left the field UNSET with the reason in prose rather than
      picking a least-wrong member (3.z's `underground-railroad-1830` was the first). That is now
      **three cards in two sessions** wanting one enum member that does not exist.
    - **Provenance**: 36 top-level sources across the five cards, **36 pinned, 0 unpinned** (the
      first §1.7.j sub-batch with no honestly-unpinned print monographs — this cluster's
      historiography was reachable online where 3.z's was not). **129/129 quoted spans verify.**
      `gate_cards.py` 5/5 PASS (0 hard, 1 justified soft on `viet-minh`'s deliberately-empty
      cross-era list) and `--all` PASS at 442 with the baseline ratchet unchanged at **397**
      waived. `validate_card_collection` PASS at 442. Zero §12.1.6 hard errors, zero id-drift,
      zero fabricated identifiers.
    - **KNOWN-RED at hand-off (one test, not a card defect — see the USER ESCALATION row in
      `research/PROGRESS.md` and the batch-3.aa surfaces table).**
      `tests/test_state_variable_domains.py::test_the_energy_rate_density_split_held` fails
      `assert len(index) == 35` with 36, because `naacp-civil-rights-1909` correctly authored a
      `throughput_intensity_index` state variable exactly as the Live patches instruct. The
      assertion is a frozen census of the 2026-09-10 §9.4 migration, not an invariant; it makes
      the corpus un-growable on that variable and will break **every** future session that follows
      the Live patches. This supervisor deliberately did **not** patch the guard (a Tier-1
      authoring session does not edit corpus-wide tooling to make its own data pass) and did
      **not** degrade the card. Suite otherwise exactly at baseline: **1849 passed, 1 failed,
      3 skipped, 1 xfailed** vs the 1850/3/1 baseline — the single delta is this census.
    - **Session 3.z — sub-batch 1 of ~5** (`docs/briefs/2026-09-10/AUTHOR-cards-3z.md`):
      `palmares-quilombo-brazil-1605` [MM instance, 1605-1694, DEAD, lifespan 89],
      `jamaica-maroons-windward-leeward-class` [MM class, 1655-live],
      `saramaccan-suriname-maroons-class` [MM class, 1690-live],
      `underground-railroad-1830` [MM instance, 1830-1865, DEAD, lifespan 35],
      `indian-national-congress-inc-1885` [MM instance, 1885-live]. Five MM cards, authored in
      the brief's order (palmares + jamaica concurrent, then saramaccan + underground-railroad,
      then INC last). **All five are MM** — the first all-single-era batch since 3.m.
    - **The cluster's through-line, made explicit across all five cards — three different
      terminal conditions for a resistance machine.** (1) `palmares` is *destroyed*: its one
      negotiation, the 1678 Ganga Zumba pardon, fractured the confederation instead of
      chartering it, and the machine ends totally in 1694. (2) The two Maroon **treaty classes**
      *persist beside the state*, having bought recognition, land and jurisdiction with a
      standing obligation to return future runaways — both cards carry that clause as their
      named legitimacy debt, and both outlive the plantation machine that produced them.
      (3) `underground-railroad` *succeeds and therefore ends*: abolition removed the condition
      it existed to route around, so its own goal state made it unnecessary — a card whose
      `collapse_mode` the enum cannot name. (4) `indian-national-congress` *becomes the state it
      opposed*, carrying the committee hierarchy and subscription roll into government and
      inheriting the Raj's administrative machinery rather than dismantling it — authored as a
      `sublimation_coupling` to `swadeshi-postdevelopment-india-class` [LM]. Each card's banners
      argue its own case against the other three.
    - **Gates**: `gate_cards.py` 5/5 PASS (0 hard; 2 soft, both the justified-empty-cross-era
      shape on the two dead MM instances, each answered per-candidate in a `DECLINED CROSS-ERA
      COUPLINGS` paragraph); `validate_card_collection` PASS at 437; Pydantic 5/5; Tensions 5/5;
      `DISTINCT FROM` 5/5 (4/4/5/5/5 banner paragraphs; no author trimmed one);
      `snapshot_sources.py --verify` **86/86 quoted spans**; `gate_cards.py --all` PASS at 437
      (0 hard, **397 waived — the legacy baseline unchanged, the ratchet did not grow**, 235
      soft, up 2 on the justified-empty-cross-era shape above); `bootstrap_aliases.py` clean
      (2205 canonical author slugs, only `authors.yaml` drifted); `tests/pipelines/test_ingest_e2e.py`
      7 passed; all four pre-commit hooks Passed on every card commit; full suite with
      credentials blanked **1850 passed / 3 skipped / 1 xfailed** — exactly the 3.y baseline.
    - **Pin discipline**: 63 top-level sources, **49 pinned**, 14 honestly unpinned print
      monographs (Schwartz, Freitas, Campbell, Kopytoff, Price, Hoogbergen, Gara, Foner,
      Bordewich, Larson, Sarkar, Chandra, Guha, Brown) each with a `notes` reason. **Zero
      fabricated identifiers.** The IACtHR *Saramaka v. Suriname* judgment PDF pinned live.
    - **Two brief-vs-source corrections, both made by the author against the brief**: the 3.z
      brief's Jamaica acreage attribution ("1,000 acres to Quao's people") matches no source —
      Quao's treaty fixed no acreage — and its "Matawai 1767" treaty date is 1769 in two
      independent citations. Both authors followed the sources and flagged the discrepancy on
      the card. The "a brief is not a citable source" rule is now demonstrably being applied to
      *facts*, not only to the `sources` list.
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.z section): the `Commodity` enum
      gap recurs for a **fourth consecutive session** and changes shape — the missing member is
      now a *person*, which a `contraband` member would not fix; plus a new `collapse_mode` gap
      (no member for success-termination) and a line-budget/dense-class-card mismatch.
- [x] **§1.7.k** — Ecclesiastical/spiritual-administration (~15: talmud-yeshiva / shari'a-madrasah / brahmin-vedic / tibetan-monastic / daoist / sufi-tariqas / LDS / JW / Bahá'í / Soka-Gakkai / ISKCON / Falun-Gong / Vatican-Jubilee / Sikh-Khalsa / Cao-Đài) — **CLOSED 15/15**
    - **15/15 landed** (sessions 3.ae + 3.af + 3.ag, 2026-09-11). Corpus 454 -> 459 -> 464 ->
      **469/500 (94%)**. **0 §1.7.k seeds remain** in `outputs/batch-3-plan.md` §1.7.k.
    - **Session 3.ag — sub-batch 3 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3ag.md`), the
      cluster's **mixed-era closer** — the first §1.7.k sub-batch to cross the MM/DM boundary, and
      the first in which the corpus's *newest* religious machines appear:
      `vatican-holy-year-jubilee-administration-class` [MM class, 1300-live, 1159 lines],
      `cao-dai-vietnamese-syncretism-1926` [MM instance, 1926-live, 950 lines],
      `soka-gakkai-japan-1930` [DM instance, 1930-live, 1012 lines],
      `iskcon-hare-krishna-1966` [DM instance, 1966-live, 945 lines],
      `falun-gong-1992` [DM instance, 1992-live, 1148 lines].
      Authored in the brief's order (vatican + cao-dai concurrent, then soka + iskcon, then
      falun-gong last), never more than two Sonnet authors at a time; the four instances all carry
      `class_card: false` + `class_parent_id: null` under the relaxed §12.1.12 and no stub class
      card was authored to give any of them a parent.
    - **The through-line, argued in every card's banners: five answers to what a state does with a
      religious machine, and what the machine does back.** The Jubilee apparatus is the only one of
      the five whose doctrinal authority *is* a sovereign and which time-boxes its own throughput —
      it opens a door, meters arrivals for a year, and closes it, with the host state paying for the
      surge; Cao Đài is syncretism *promulgated by an administration* that acquired an army
      contingently, lost it, was confiscated in 1975 and re-recognised in 1997 as a reorganised
      body whose legitimacy is still disputed by unrecognised and overseas groups; Sōka Gakkai
      converts households into votes through a legally separated party that has been a governing
      coalition partner since 1999 — the state-allied pole; ISKCON exports a lineage by making its
      recruitment gate an *initiation open to anyone*, and built a Governing Body Commission in 1970
      precisely to survive its founder, which it then had to; and Falun Gong is authored as **three
      successive machines, not one** — a qigong mass-practice machine inside a sanctioned field
      (1992-99), the 1999 rupture, and a diaspora media-and-performance apparatus run largely
      outside the state that banned it. The Sōka Gakkai / Falun Gong pair is the cluster's sharpest
      contrast and both cards banner against the other.
    - **Provenance**: 72 top-level works, **57 pinned, 15 honestly unpinned** (all print monographs
      with edition + page in `notes`, plus one USCIRF page that 404'd with the attempt recorded);
      **85/85 quoted spans verify** (15/24/16/14/16); zero fabricated identifiers. Two Wayback
      fallbacks fired correctly on 403s; two Wikipedia titles that would not resolve were left
      unpinned and their facts taken from already-pinned articles instead.
    - **12 intra-era + 8 cross-era couplings; 23 `DISTINCT FROM` banner paragraphs; 20 Tension
      items (4 per card).** `gate_cards.py` 5/5 PASS (0 hard, 0 soft at close — the one soft, a
      dangling `soka-gakkai -> falun-gong` target, cleared when the last card landed) and `--all`
      PASS at 469 with the ratchet unchanged at **397 waived / 0 hard**; `validate_card_collection`
      PASS at 469; `test_ingest_e2e` 7 passed after every card; all four pre-commit hooks Passed on
      every card commit, **none bypassed**. Full suite credentials-blanked at close **1850 passed /
      3 skipped / 1 xfailed**, identical to the pre-session baseline measured on this worktree at
      464 cards, so no frozen-count test needed relaxing and no test was edited.
    - **The sourcing discipline this session was the self-interested source**, and it held five for
      five: every denominational and movement figure named as self-reported and paired with an
      independent estimate where one exists; the Falun Gong card citing Epoch Times, Shen Yun, NTD
      and Minghui explicitly as movement media about the movement and never as corroboration, the
      PRC state's characterisations attributed rather than adopted, and the practitioner counts,
      death tolls and organ-harvesting allegations carried as disputes with named claimants and
      named rebuttals, none adjudicated. Two authors refused to assert a figure or a finding at all
      (the Cao Đài Sacerdotal-Council suspension status; an ISKCON litigation finding sourced only
      to movement-affiliated outlets).
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.ag section): the
      **destructive-interference** gap recurs for a **seventh** consecutive session with **nine**
      declined edges and **seven** missing endpoint cards, the Falun Gong suppression edge being the
      corpus's clearest single instance; `Commodity` for an **eleventh** session at **30** STUBs;
      and **two corrections to 3.af's type-signature finding** — the DM half of §1.7.k is
      (`push`, `complex`), not (`pull`, `complicated`), and cross-era kinds are now split
      4 `adapted_inheritance` / 4 `structural_homology` rather than homology-only.
    - **Session 3.af — sub-batch 2 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3af.md`), the
      cluster's *dated instance* half, **all five MM instances, all alive**:
      `tibetan-monastic-geluk-1409` [MM instance, 1409-live, 1112 lines],
      `sikh-khalsa-panth-1699` [MM instance, 1699-live, 872 lines],
      `lds-mormon-salt-lake-1830` [MM instance, 1830-live, 1029 lines],
      `jehovahs-witnesses-watch-tower-1879` [MM instance, 1879-live, 1045 lines],
      `bahai-administrative-order-1844` [MM instance, 1844-live, 1125 lines].
      Authored in the brief's order (tibetan + sikh concurrent, then lds + jehovahs, then bahai
      last), never more than two Sonnet authors at a time, `class_card: false` and
      `class_parent_id: null` on all five under the relaxed §12.1.12.
    - **The through-line: five answers to how a religious machine holds authority once its
      founder is gone.** The Geluk order invented a *recognised-reincarnation* device (tulku) and
      so can lose its state — it did, in 1959 — without losing its succession; the Khalsa closed
      the personal guruship in 1708 onto a *scripture plus a collectivity* and so has no living
      head to capture at all; the LDS machine kept a *hierarchically-appointed* living presidency
      and gates temple access by a tithing worthiness interview; the Watch Tower machine vests
      doctrine in a small *self-perpetuating* Governing Body and meters every member's field
      service monthly; and the Bahá'í order *elects* all three of its tiers by secret ballot with
      nomination and campaigning forbidden, has no clergy at all, and survived the 1957 death of
      the Guardian with no successor by reorganising around the 1963 House of Justice.
    - **Provenance**: ~108 top-level works, **96 pinned, 12 honestly unpinned** (all print
      monographs with edition + page in `notes`); **88/88 quoted spans verify** (18/12/22/14/22);
      zero fabricated identifiers. One Wayback fallback fired (a Pew report, HTTP 403) and two
      titles resolved on a single retry; two authors caught their own misattributed spans with
      `--verify` and corrected them rather than re-quoting from memory.
    - **16 intra-era + 3 cross-era couplings; 22 `DISTINCT FROM` banner paragraphs; 20 Tension
      items (4 per card).** Two cards authored a justified-EMPTY cross-era list answered
      per-candidate in prose (tibetan, bahai) and took the gate SOFT, which is the correct
      outcome. `gate_cards.py` 5/5 PASS (0 hard, 2 soft) and `--all` PASS at 464 with the ratchet
      unchanged at **397 waived / 0 hard**; `validate_card_collection` PASS at 464;
      `test_ingest_e2e` 7 passed after every card; all four pre-commit hooks Passed on every card
      commit, **none bypassed**. Full suite credentials-blanked at close **1850 passed / 3 skipped
      / 1 xfailed**, identical to the pre-session baseline, so no frozen-count test needed
      relaxing and no test was edited.
    - **The session's headline surface: 16 edges lost to the missing destructive-interference
      coupling kind — more than any previous session, and 3.ae predicted exactly this.** But the
      shape has changed and it matters: **only 3 of the 16 have both endpoints on disk**
      (`mughal-revenue-jagir-system-1556`, `indian-national-congress-inc-1885`,
      `ottoman-tanzimat-1839`). The other 13 name a suppressing polity the corpus has **no card
      for at all** — Qajar Persia, the PRC, the post-1979 Islamic Republic, Nazi Germany, Malawi,
      19th-century Missouri and the 19th-century US federal government. Shipping the kind alone
      would recover 3 of 16; the rest need target cards as well.
    - **Session 3.ae — sub-batch 1 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3ae.md`):
      `talmud-yeshiva-system-class` [MM class, 225-live, 1140 lines],
      `shariah-madrasah-system-class` [MM class, 859-live, 1299 lines],
      `hindu-brahmin-vedic-system-class` [MM class, -900-live, 1422 lines],
      `sufi-tariqas-naqshbandi-class` [MM class, 1166-live, 1405 lines],
      `daoist-temples-zhengyi-quanzhen-class` [MM class, 215-live, 1402 lines].
      Authored in the brief's order (talmud + shariah concurrent, then brahmin + sufi, then daoist
      last), never more than two Sonnet authors at a time.
    - **The through-line: five answers to how a scholarly-religious machine decides who may
      transmit.** The yeshiva certifies by *demonstrated textual mastery* (semikha, open to any
      student, no state office to place him in); the madrasa certifies by *ijaza* and places its
      graduates in a state judiciary, funded by a waqf that outlives the dynasty that founded it;
      the Brahmanical system certifies by *birth* and cannot be entered at all, which is why it is
      the only card of the five whose recruitment is not a curriculum; the tariqa certifies by
      *personal bay'a* to a shaykh in a silsila and needs neither a text nor a building; and the
      Daoist machine runs *two* incompatible certification systems at once — Zhengyi's hereditary
      Longhu Shan registry and Quanzhen's celibate monastic ordination — inside one tradition.
      Every card banners against at least two of the others, and `parallel_class` is used nine
      times across the five to wire the mesh.
    - **Provenance**: 121 top-level works, **101 pinned, 20 honestly unpinned** (18 print
      monographs with edition + page in `notes`, 2 titles that do not resolve, recorded with the
      attempt); **112/112 quoted spans verify**; zero fabricated identifiers. Two of the five cards
      needed no Wayback fallback and no blocked host was hit; the UNESCO ICH Vedic-chanting listing
      pinned live.
    - **Gates**: `gate_cards.py` 5/5 PASS (0 hard; 1 soft — the brahmin card's justified-empty
      cross-era list, answered per-candidate in prose) and `--all` PASS at 459 with the ratchet
      unchanged at **397 waived, 0 hard**; `validate_card_collection` PASS at 459;
      `test_ingest_e2e` 7 passed after every card; all four pre-commit hooks Passed on every card
      commit, **none bypassed**; 30 intra-era + 4 cross-era couplings, 22 `DISTINCT FROM` banner
      paragraphs.
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.ae section): the
      destructive-interference kind gap for a **fifth** consecutive session (8 more lost edges, and
      a new shape — a patron that flips to destroyer, the Yuan court 1223 -> 1258/1281); the
      `Commodity` gap for a **ninth**, with three new shapes (transmitted authority, a certified
      person, a ritual performance); the line budget over nominal for a **seventh**; and a new
      corpus-shape finding — all five cards carry the identical (`motor: pull`,
      `regime: complicated`, `pace_layer: culture`) triple, so those three fields discriminate
      nothing inside this cluster.
- [x] **§1.7.l** — Knowledge/epistemic-infrastructure (~15: bayt-al-hikma / toledo-translators / LXX / alexandria-library / cairo-geniza / dunhuang / timbuktu / nalanda / bletchley / RSA / ISO / IEEE / BIPM / Pāṇini / OED) — **CLOSED 15/15**
    - **Session 3.ah — sub-batch 1 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3ah.md`), the
      cluster's **ancient-and-medieval opener** and the corpus's **first all-DEAD sub-batch** —
      five MM instances, every one of them a machine that has stopped:
      `library-of-alexandria-3bc` [MM instance, -285 to 297, DEAD, 1223 lines],
      `lxx-septuagint-jewish-greek-3bc` [MM instance, -250 to -132, DEAD, 923 lines],
      `nalanda-buddhist-university-427` [MM instance, 427-1200, DEAD, 1253 lines],
      `bayt-al-hikma-abbasid-translation-832` [MM instance, 750-950, DEAD, 1261 lines],
      `toledo-school-of-translators-1085` [MM instance, 1085-1284, DEAD, 1394 lines]. All five
      carry `class_card: false` + `class_parent_id: null` under the relaxed §12.1.12; no stub class
      cards were authored. Corpus 469 -> **474/500 (95%)**. **10 §1.7.l seeds remain** in
      `outputs/batch-3-plan.md` §1.7.l.
    - **Gate**: `gate_cards.py` 5/5 PASS (0 hard, **0 soft**) and `--all` PASS at 474 with the
      ratchet unchanged at **397 waived / 0 hard**; `validate_card_collection` PASS at 474;
      `snapshot_sources.py --verify` **83/83** quoted spans (18/10/24/16/15); 54 top-level works,
      **42 pinned, 12 not** (all print monographs and book chapters, each with edition + page in
      `notes` and no figure resting on any of them); 16 intra-era + 1 cross-era couplings; 25
      `DISTINCT FROM` banner paragraphs; 20 Tension items (4 per card); zero fabricated
      identifiers; `test_ingest_e2e` 7 passed after every card; all four pre-commit hooks Passed on
      every card commit, **none bypassed**. Full suite credentials-blanked **1850 passed / 3
      skipped / 1 xfailed in 207 s**, identical to the pre-session baseline, so no frozen-count
      test needed relaxing and no test was edited.
    - **Supervisor death — and the state-file protocol held.** The first supervisor and its card-5
      author both died at an API session limit with 4 of 5 cards committed. A successor supervisor
      resumed from the branch's `AGENT_STATE.md` plus an orchestrator `wip` checkpoint holding the
      dead author's 12 Toledo source snapshots, re-dispatched card 5 against those snapshots as a
      head start, and re-verified every span. Nothing was lost but the fifth card's prose.
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.ah section): the
      destructive-interference kind gap for an **eighth** consecutive session; `Commodity` for a
      **twelfth**; `Substrate.institutional` on all five cards; the `collapse_mode`
      success/task-termination gap, which this session both **widened** (bayt al-Hikma left
      `pressure_response` and `transition_pathway` unset too) and **bounded** (Toledo set all three
      honestly, because its end is a patron-succession rupture rather than a completed task); the
      line budget over nominal for a **ninth**; the corpus's first **arithmetically** empty
      cross-era lists; and a self-contradictory `structural_homology` window rule.
    - **Session 3.ai — sub-batch 2 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3ai.md`), the
      cluster's **repositories-and-rule-systems batch** and the first §1.7.l sub-batch to mix
      living machines with dead ones — three MM classes and two MM instances, three of them dead,
      two still running: `panini-sanskrit-grammar-class` [MM class, -500-live, 1045 lines],
      `cairo-geniza-1000` [MM instance, 1000-1897, DEAD, 1291 lines],
      `dunhuang-mogao-cave-manuscripts-class` [MM class, 400-1002, DEAD, 1341 lines],
      `timbuktu-manuscripts-mali-class` [MM class, 1300-live, 1344 lines],
      `oed-oxford-english-dictionary-1857` [MM instance, 1857-live, 1686 lines]. The two instances
      carry `class_card: false` + `class_parent_id: null` under the relaxed §12.1.12; no stub class
      cards were authored. Corpus 474 -> **479/500 (96%)**. **5 §1.7.l seeds remain** in
      `outputs/batch-3-plan.md` §1.7.l.
    - **The through-line, argued in every card's banners: five answers to what a knowledge machine
      does with the evidence it cannot read.** Pāṇini closes the rule-set and makes the commentary
      the living part; the Geniza refuses to select at all and becomes valuable *because* nothing
      was curated; Mogao curates, then seals the result shut in one act; Timbuktu makes the unit of
      custody the family, so the collection survives four states and an occupation by dispersing
      rather than concentrating; the OED puts unpaid strangers on the evidence side of a
      centralised editorial gate and keeps the pen. Two of the five were emptied by Western
      scholarship within four years of each other (1896-97, 1900-08) and carry a reciprocal
      `parallel_class` edge at the single-year overlap their sourced spans allow.
    - **Gate**: `gate_cards.py` 5/5 PASS (0 hard, **0 soft**) and `--all` PASS at 479 with the
      ratchet unchanged at **397 waived / 0 hard**; `validate_card_collection` PASS at 479;
      `snapshot_sources.py --verify` **104/104** quoted spans (23/15/21/21/24); 49 top-level works,
      **42 pinned, 7 not** (all print monographs, each with edition + page in `notes` and no figure
      resting on any of them); 16 intra-era + 6 cross-era couplings; 34 `DISTINCT FROM` banner
      paragraphs; 20 Tension items (4 per card); 20 phase-snapshots; zero fabricated identifiers;
      `test_ingest_e2e` 7 passed; all four pre-commit hooks Passed on every card commit, **none
      bypassed**. Full suite credentials-blanked **1850 passed / 3 skipped / 1 xfailed in 217 s**,
      identical to the pre-session baseline, so no frozen-count test needed relaxing and no test
      was edited.
    - **The `structural_homology` fix landed and immediately paid.** Commit `829979d` (pre-session)
      made the kind exempt from the two-sided window check in all three guide passages. All five
      cards then reached for it and **four wrote one** — Pāṇini to `icann-ietf-w3c-internet-governance-1998`
      (the Pāṇini-Backus Form lineage, sourced to Ingerman 1967), the Geniza and Mogao to
      `public-interest-internet-archive-class` on deliberately different arguments, and Timbuktu to
      `indigenous-data-sovereignty-class`. **Not one homology was declined on window grounds**,
      which is exactly the failure 3.ah predicted and the fix was made to prevent. Cross-era degree
      for this sub-batch is 6 against 3.ah's 1.
    - **Host kill, and the state-file protocol held a second time.** The Claude Code host process
      exited at ~19:30 PT and killed the supervisor plus both wave-2 Sonnet authors before either
      had written a card file. A successor resumed from the branch's `AGENT_STATE.md` and
      `git log`, left the dead authors' content-addressed snapshots in place (re-pinning reuses
      them), re-dispatched wave 2 fresh and lost **nothing but two in-flight drafts**. Distinct
      from 3.ah's API-session-limit death: here nothing had been written, so there was no WIP
      checkpoint to reset.
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.ai section): the
      destructive-interference kind gap for a **ninth** consecutive session (3 cards, 7 tags, and
      three more suppressing-machine names for the missing-endpoint cohort); `Commodity` for a
      **thirteenth** (17 tags, all five cards); `Substrate.institutional` on four of five; the
      `collapse_mode` success/task-termination gap **bounded again** from the other side (the OED
      set all three honestly because it reforms rather than ends, Mogao left all three unset
      because forcing one would pick a winner in the sealing dispute); the `phase_snapshots` 2-4
      soft ceiling hit twice; a **new positive** — the OED author settling the brief's open
      `structural_homology`-vs-`adapted_inheritance` question against the stronger claim for want
      of sourced transmission; and a **new cross-card defect note**: the on-disk
      `machine:mali-empire-mansa-musa-1312` repeats the al-Sahili-as-architect story as fact where
      this session's pinned sources call it a myth (not fixed — existing cards are immutable here).
    - **Session 3.aj — sub-batch 3 of 3, CLUSTER CLOSED** (`docs/briefs/2026-09-10/AUTHOR-cards-3aj.md`),
      the cluster's **standards-and-cryptography closer** and the first §1.7.l sub-batch that is
      entirely modern — four MM instances and the cluster's only DM instance, four live and one
      dead: `bipm-weights-measures-paris-1875` [MM instance, 1875–live, 1523 lines],
      `iso-international-standards-1947` [MM instance, 1947–live, 1629 lines],
      `ieee-electrical-electronics-standards-1963` [MM instance, 1963–live, 1408 lines],
      `bletchley-park-cryptanalysis-1939` [MM instance, 1939–1946, DEAD, lifespan **7**, 1544 lines],
      `diffie-hellman-rsa-public-key-1976` [DM instance, 1976–live, 1446 lines]. All five carry
      `class_card: false` + `class_parent_id: null` under the relaxed §12.1.12; no stub class cards
      were authored. Corpus 479 -> **484/500 (97%)**. **0 §1.7.l seeds remain** in
      `outputs/batch-3-plan.md` §1.7.l — **§1.7.l CLOSED 15/15.**
    - **The through-line: five machines that manufacture agreement, and five different franchises
      for who gets to agree.** The BIPM's franchise is the *artefact* — it realises the units
      physically and disseminates them down a calibration chain, so its authority is traceability
      and not a vote. ISO's is the *national member body*: one country one vote, a document voted
      into existence and made mandatory by reference. The IEEE's is the *individual credentialled
      engineer* in an open working group, which is why it can standardise a bus protocol that no
      delegation would have tabled. Bletchley's franchise is the opposite of all three — a state
      monopoly on the mathematics, where the agreement is that nobody may be told — and it is the
      card that shows the cost: the same public-key insight was reached first inside it (Ellis
      1970, Cocks 1973, Williamson 1974) and could do nothing, because a secret machine cannot
      deploy a protocol that only works when everybody has it. Public-key cryptography's franchise
      is *everyone*, Kerckhoffs's principle and a published algorithm, and it remade the world in
      twenty years. The cluster that began with sealed repositories ends with the question of who
      is allowed to hold the key.
    - **Gate**: `gate_cards.py` 5/5 PASS (0 hard, **0 soft**) and `--all` PASS at 484 with the
      ratchet unchanged at **397 waived / 0 hard** and the corpus soft count unchanged at 240 — the
      five new cards contributed **zero** soft findings; `validate_card_collection` PASS at 484;
      `snapshot_sources.py --verify` **94/94** quoted spans (25/20/12/16/21); **61 distinct works,
      57 pinned, 4 honestly unpinned** (all four print monographs — Alder 2002, Quinn 2011, Kuert
      1997, Yates & Murphy — each with edition or chapter in `notes` and no figure resting on any
      of them); **13 intra-era + 15 cross-era couplings** — the highest cross-era degree of any
      §1.7.l sub-batch by a factor of two; 19 `DISTINCT FROM` banner paragraphs; 20 Tension items
      (4 per card); 24 phase-snapshots; zero fabricated identifiers; `test_ingest_e2e` +
      `test_slugify_properties` 19 passed after every card; all four pre-commit hooks Passed on
      every card commit, **none bypassed**. Full suite credentials-blanked **1867 passed / 3
      skipped / 1 xfailed in 268 s**, identical to the pre-session baseline measured in the same
      worktree, so no frozen-count test needed relaxing and no test was edited.
    - **Three authors reached one target and were made to argue three different things.** ISO, the
      IEEE and public-key cryptography all couple to `icann-ietf-w3c-internet-governance-1998`, and
      each dispatch after the first was told the prior edge existed and asked to differentiate or
      redirect — the practice 3.ai recommended, applied deliberately for the first time. ISO's is
      `sublimation_coupling` (the OSI stack rendered irrelevant by TCP/IP in the Protocol Wars);
      the IEEE's is `substrate_provision` (802.3 and 802.11 sit *below* IP, and the TCP/IP model's
      own layering leaves the link layer assumed rather than defined); Diffie–Hellman's is an
      intra-era `specified_by` (TLS and the PKI are where the primitives get told what to do). One
      node, three non-redundant claims.
    - **The brief's open question settled with the mechanism, not the resemblance.** Asked whether
      IEEE→ICANN is `structural_homology` or `substrate_provision`, the author found a documented
      layering *dependency* rather than a documented standards-war defeat, took
      `substrate_provision`, and named in the card what would flip the verdict — the second
      consecutive session to answer a brief question in the card rather than in a report.
    - **Host kill, and the state-file protocol held a third time.** The Claude Code host exited at
      ~22:30 PT and killed the supervisor and the wave-3 author before either wrote anything. The
      tree was clean at `b5e8796` with four cards committed; a successor read `AGENT_STATE.md` and
      `git log`, trusted no memory of the dead attempt, re-dispatched card 5 fresh and lost only
      the in-flight draft. Same shape as 3.ai's kill, one wave later and cheaper.
    - **v0.2 surfaces** (`outputs/v0.2-surfaces.md`, batch-3.aj section): the
      destructive-interference gap **did not recur** — the session's one suppression-shaped edge
      (the NSA against academic cryptography) fit `hostile_inheritance` honestly, breaking a
      nine-session streak and **bounding the ask**; `Commodity` for a **fourteenth** (11 tags on
      four of five; the DM card hit none); `Substrate.institutional` six times on four cards; the
      `collapse_mode` success-termination gap hit again and in its **purest** form yet (Bletchley
      completed its task and was dissolved *while fully functional*); the `phase_snapshots` 2–4
      ceiling tripped **four more times** (seven cards in two sessions); a **new** gate-vs-guide
      gap (§8.1's floor binds `structural_homology` even though the empty-window check exempts it);
      and the **MM `regime` split** — ISO and the IEEE both took `complex` over the `complicated`
      default, following the OED, which qualifies 3.ag's "MM = (pull, complicated)" type signature
      for consensus-document machines.
- [ ] **§1.7.m** — Surveillance/security/private-military (~14: chinese-social-credit / aadhaar / NSA-702 / Five-Eyes / KGB-FSB-SVR / Mossad / ISI / RAW / MSS / Blackwater / Wagner / Executive-Outcomes / NNSA / Khan-Network) — **9/14**
    - **Session 3.ak — sub-batch 1 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3ak.md`), the
      cluster's **state-intelligence opener** — five MM machines, all live, two instances and
      three classes, and the first sub-batch in the corpus whose five cards are all the *same
      kind of organ in five different states*: `five-eyes-anglo-intelligence-1946` [MM instance,
      1946–live, 1723 lines], `kgb-fsb-svr-russian-intelligence-class` [MM class, 1917–live,
      1363 lines], `mossad-aman-shin-bet-israeli-intelligence-class` [MM class, 1948–live,
      1462 lines], `isi-pakistani-intelligence-1948` [MM instance, 1948–live, 1311 lines],
      `raw-india-research-analysis-1968` [MM instance, 1968–live, 1358 lines]. The two instances
      carry `class_card: false` + `class_parent_id: null` under the relaxed §12.1.12; no stub
      class cards were authored. Corpus 484 -> **489/500 (98%)**. **9 §1.7.m seeds remain** in
      `outputs/batch-3-plan.md` §1.7.m.
    - **The through-line, argued in every card's banners: five different answers to who is allowed
      to know, and each answer is a different shape of machine.** Five Eyes is an *alliance* — five
      sovereign agencies with a written second-party/third-party sharing convention and no power to
      task each other by order, which is why its distinctive throughput is product crossing a
      sovereignty boundary rather than collection as such. The Russian class is *fusion*: foreign
      intelligence, counter-intelligence and internal political policing in one organ under one
      chain of command, which is exactly what lets it treat a church, a party or an archive as a
      target. The Israeli class is *separation*: the same three functions split across Mossad, Aman
      and Shin Bet under one prime-ministerial apex — five reform commissions recommended splitting
      Aman out of the IDF chain and none implemented it. The ISI is the *inter-services* middle
      position, a military directorate with a combined foreign-and-internal mandate whose relation
      to the civilian executive is documented, by Pakistan's own commission, as periodically
      inverted. And RAW is *authorised invisibility*: a civilian, foreign-only wing with **no
      statutory charter at all**, RTI-exempt and unaudited in public — the machine whose defining
      feature is the absence of the document that would define it. The cluster that will end in
      private military contractors begins with the state organs they are contracted to replace.
    - **`machine:westphalian-nation-state-1648` took four distinct claims in one session**, which
      is the sharpest demonstration yet of 3.aj's differentiation practice: Mossad
      `constituted_and_commanded_by` (plain constitutional subordination), the ISI
      `constituted_by_civilian_state_yet_documented_to_periodically_supersede_it` (sourced to the
      Hamoodur Rahman Commission's own language), RAW
      `constituted_by_executive_order_and_held_exempt_from_parliamentary_oversight_by`, and Five
      Eyes a `mutualistic_coupling`. One node, four non-redundant relations to the same abstraction.
      `machine:military-drone-and-cyber-2000` took four differentiated edges the same way
      (`substrate_provision` ×2 on different mechanisms, `adapted_inheritance`,
      `mutualistic_coupling`) and the fifth author **declined it rather than write a redundant
      edge** — the first time a session has produced a deliberate non-edge on differentiation
      grounds.
    - **The mirror-image pair was authored from identical pins.** The brief required
      `isi-pakistani-intelligence-1948` and `raw-india-research-analysis-1968` to rest on the same
      sources wherever they exist. The ISI author went first and handed over five shared
      content-addressed pins (1965 war, Bangladesh Liberation War, Kashmir conflict, Kargil,
      Soviet–Afghan War); the RAW author **reused four of them by `snapshot_sha256` without
      re-fetching**, checked the fifth and honestly reported it carried nothing usable on India.
      The two cards narrate 1965, 1971, Kashmir and Kargil from the same revisions, each telling
      its own machine's role without adjudicating the other's. This is the first adversary pair in
      the corpus built this way and the pattern should be reused for every future one.
    - **Gate**: `gate_cards.py` 5/5 PASS (**0 hard, 1 soft** — the RAW card's deliberately empty
      `cross_era_couplings`); `--all` PASS at 489, 0 hard, corpus soft 240 -> **241**;
      `validate_card_collection` PASS at 489; `snapshot_sources.py --verify` **105/105** quoted
      spans (18/19/24/17/27); **62 distinct works, 62 PINNED, 0 unpinned — the first sub-batch in
      Phase 1 with a 100% pin rate**; **21 intra-era + 12 cross-era couplings**; 19 `DISTINCT FROM`
      banner paragraphs; 20 Tension items (4 per card); 24 phase-snapshots; zero fabricated
      identifiers surviving to commit; `test_ingest_e2e` + `test_slugify_properties` 19 passed
      after every card; all pre-commit hooks Passed on every card commit, **none bypassed**. Full
      suite credentials-blanked **1867 passed / 3 skipped / 1 xfailed in 240 s**, identical to the
      pre-session worktree baseline; no test was edited and no card was edited to satisfy a test.
    - **The pin gate caught a fabrication for the third consecutive session, and this time it was
      unambiguous.** The Israeli card's author wrote an Eli Cohen `quoted_span` from general
      knowledge rather than copying it from the snapshot; `--verify` failed it, and the author
      fetched the actual article, pinned it, and rewrote the claim. Seven spans failed on that card
      in total before it came clean. This is the strongest evidence yet that `quoted_span` +
      `--verify` is doing the job it was built for — it is catching invention, not formatting.
    - **Two supervisor interventions the gate could not have made.** (1) The KGB card shipped a
      `parasitic_extraction` edge to `machine:meta-social-media-platform-2004` at 0 hard / 0 soft
      that violated the older-extracts-newer polarity rule *and* whose own `observable_signal`
      admitted the sources did not distinguish the FSB/SVR from the GRU or the Internet Research
      Agency; it was withdrawn into DECLINED prose. (2) The ISI card first shipped with **2
      couplings** against its siblings' 5–6 and was sent back; three more were found and sourced
      (the [1979,1989] madrasah recruitment channel, `opposes` the KGB over the Soviet–Afghan war,
      and the Hamoodur-Rahman-sourced supersession relation). Neither defect is machine-detectable,
      and both were the difference between a passing card and a good one.
    - **Session 3.al — sub-batch 2 of 3** (`docs/briefs/2026-09-10/AUTHOR-cards-3al.md`), the
      cluster's **state-security-and-population-surveillance half** — four **DM** machines against
      3.ak's five MM ones, all four instances, and the first §1.7.m sub-batch in which the era split
      runs the other way (the five 3.ak intelligence cards are cross-era targets here, while GDPR,
      the platforms and the `place:` cards are intra-era):
      `us-nsa-section-702-surveillance-2008` [DM instance, 2008–**2026, DEAD**, 1303 lines],
      `mss-china-state-security-1983` [DM instance, 1983–live, 1015 lines],
      `indian-aadhaar-biometric-id-2009` [DM instance, 2009–live, 1501 lines],
      `chinese-social-credit-system-2014` [DM instance, 2014–live, 1720 lines]. All four carry
      `class_card: false` + `class_parent_id: null` under the relaxed §12.1.12; no stub class cards
      were authored. Corpus 489 -> **493/500 (99%)**. **5 §1.7.m seeds remain** (Blackwater, Wagner,
      Executive Outcomes, NNSA, Khan Network — the private-military half, for 3.am).
    - **The through-line, argued in every card's banners: four answers to what a state is allowed to
      know about a person, and each answer is a different shape of machine.** §702 is a *statute* —
      a collection authority with a secret court, a certification cycle and a sunset, whose
      legitimacy is renewed or not by a legislature; it is the only card of the four that could die
      on a calendar, and it did. The MSS is a *ministry* — foreign intelligence, counter-intelligence
      and domestic political security fused in one organ under a party committee, with no sunset and
      no external certification. Aadhaar is a *rail* — it answers "is this person who they claim to
      be?" and nothing else: it assigns no score, publishes no list, and its coercion is exclusion by
      authentication failure rather than sanction. Social credit is a *register* — it answers "should
      this person or firm be allowed to do this?", and its characteristic artefact is a published
      blacklist with a joint-sanction consequence. The identity-rail-vs-scoring-apparatus line
      between the last two is the session's load-bearing distinction and both cards argue it from
      their own side without adjudicating the other's.
    - **The §702 card overruled its own brief on the evidence.** The brief pre-flighted the window as
      2008–live. The author's pinned FAA-2008 snapshot reads *"June 12, 2026: Section 702 expired
      without being reauthorized."*, corroborated independently in the EU–US Data Privacy Framework
      snapshot, so the card carries `t_active_end: 2026`, `machine_lifespan: 18` (the honest number,
      not rounded) and `artifact_type_in_2026: historical`, and records the ~7-week gap between the
      strict "two years from 20 April 2024" reading and the sourced date as an open discrepancy
      rather than resolving it. The author explicitly refused to bend the sourced date to the brief.
      **This is the first time in the run that a brief's pre-flighted window has been contradicted by
      a pinned source, and it is the correct outcome** — but see the surfaces log: every remaining
      brief that asserts a machine is "live" is asserting it as of 2026-09-10, and machines with
      sunset clauses need re-checking rather than trusting.
    - **Gate**: `gate_cards.py` 4/4 PASS (**0 hard, 0 soft**); `--all` PASS at 493, 0 hard, **corpus
      soft unchanged at 241** (all four cards contributed zero); `validate_card_collection` PASS at
      493; `snapshot_sources.py --verify` **75/75** quoted spans (7/23/19/26); **44 distinct works,
      44 PINNED, 0 unpinned — the second consecutive 100%-pinned sub-batch**, though three works
      needed a fallback after a 403 (NBER w26744 for the Muralidharan/Niehaus/Sukhtankar paper; QUB
      and FU Berlin repository copies for Mac Síthigh & Siems and Kostka), each recorded on the
      citation; **11 intra-era + 11 cross-era couplings**; 19 `DISTINCT FROM` banner paragraphs;
      `test_ingest_e2e` + `test_slugify_properties` 19 passed after every card; all pre-commit hooks
      Passed on every card commit, **none bypassed**. Full suite credentials-blanked **1867 passed /
      3 skipped / 1 xfailed in 240 s**, identical to the pre-session worktree baseline measured
      before the first card landed; no test was edited and no card was edited to satisfy a test.
    - **Two supervisor interventions, and they are the same defect in two disguises: an edge whose
      own annotation disclaims the relation it encodes.** (1) The Aadhaar card shipped a `modeled_on`
      edge to `machine:eu-gdpr-regulatory-apparatus-2018` whose comment said in terms that the
      sourced claim is about India's DPDP Act 2023 and that "Aadhaar itself predates GDPR by nine
      years and was not designed against it" — the comment does not travel into the KG, the triple
      does. (2) The MSS card shipped an `alleged_seed_investment_in_surveillance_infrastructure_of`
      edge to `machine:tencent-superapp-platform-1998` resting on one unnamed former CIA official,
      relayed by Foreign Policy, relayed again by a Wikipedia page, denied by the subject and
      uncorroborated — while the same card declined ByteDance and Alibaba for weaker reasons. Both
      passed the gate at 0 hard / 0 soft. Both were withdrawn into DECLINED COUPLINGS prose with
      their sourcing and reasoning preserved. The MSS card was separately sent back for shipping at
      4 couplings (two of them to `place:` cards) against its siblings' 5–6, and for carrying
      `artifact_type_in_2026: energetic_zombie` against all five 3.ak siblings' `live` — it returned
      with 6 couplings, `live`, and a corrected banner.
    - **Differentiation produced three deliberate non-edges, one of which is the session's most
      informative finding.** The social-credit card declined a coupling to `mss-china-state-security-1983`
      because a security ministry and a civil compliance apparatus share no register — *mirroring the
      MSS card's own decline of the platform companies on the same ground*. Two cards independently
      reaching the same non-edge from opposite directions is a stronger claim about the graph than
      any edge either could have written. It also declined `indian-aadhaar-biometric-id-2009`
      (`parallel_class` fails: not built the same way) and a **seventh** claim on
      `machine:westphalian-nation-state-1648`, which took a sixth this session from Aadhaar
      (population legibility) after 3.ak's four and §702's territorial-predicate fifth.
    - **The mirror-pin pattern generalised from adversary pairs to a comparative cohort.** 3.ak
      established it for ISI/RAW. Here the MSS author handed six China pins forward and the Aadhaar
      author handed six India pins forward; the social-credit author reused four of them by sha256
      without re-fetching. The pattern now covers any set of cards that must be mutually consistent,
      not only counterparties.
    - **Process failure worth recording so it is not repeated.** The supervisor dispatched wave 1 as
      background agents and then ended its turn, which killed both mid-flight — 33 snapshots fetched,
      no card file written, because neither author had yet written its skeleton to disk. Both were
      re-dispatched blocking. **Both the killed pair and the re-dispatched pair then completed**, and
      each pair wrote to the same two paths: a genuine same-file collision, in which the surviving
      MSS card was the weaker of the two versions and needed the send-back described above. A Tier-1
      supervisor must not end its turn while authors are in flight, and the "write the card file
      early and refine in place" instruction is what would have made the kill survivable.
- [ ] **§1.7.n** — Gift/reciprocity/non-market (~12: ayni / jajmani / potlatch / kula-ring / sikh-langar / shtetl-mutual-aid / time-banks / grameen / BRAC / M-Pesa / WeChat-Alipay / bKash)
- [ ] **§1.7.o** — Trader-diaspora networks (~8: marwari-gujarati / armenian-julfan / greek-levantine / hokkien-overseas-chinese / lebanese-west-africa / sephardic / parsi-zoroastrian / hokkien-SEA)
- [ ] **§1.7.p** — Space/extra-terrestrial substrate (~10: NASA / Roscosmos / ISRO / CNSA / ESA / JAXA / ITER / LIGO / CERN / SKA)
- [ ] **§1.7.q** — Paths-as-corridors (~45: 12 pre-modern + 10 MM-Day rail/canal + 10 DM physical infra + 6 pilgrimage/migration/info + 4 LM-Dawn + 3 under-acknowledged)
- [ ] **§1.7.r** — Cartel/coordination/think-tank/foundation (~15: De-Beers / OPEC / BCBS / Big-Four / K-Street / RAND / Brookings / Heritage / Chatham-House / ORF-India / SAIIA / Gates / Ford / Tata-Trusts / Aga-Khan-Development-Network)

**Note (2026-05-27)**: target raised from ~344 to ~485 per user direction "we can go to 500 no problem; rich coverage + connections matter for the knowledge-graph substrate". MVP_PLAN.md §1.6 ceiling = 500. Updated cluster sequencing in `outputs/batch-3-plan.md` §1.8.

## v0.2 surfaces log

Aggregate v0.2 candidates surfaced during Phase 1 here. Per `brief.md` §7: a single-card edge case is not a v0.2 trigger; ≥3-card pattern in a single batch escalates to user for schema-bump approval.

**Detailed log**: `outputs/v0.2-surfaces.md` (full per-card table + cross-card §12.1.6 + id-drift sweeps).

### Corpus-wide findings from session 3.v (2026-08-27) — ESCALATE, not fixed here

**1. Escalation #1 (empty-window couplings) is now QUANTIFIED and ready for the spec decision.**
It has been blocked since 3.t on "needs a SPEC DECISION first"; the blocker was that nobody knew
the shape of the 202. A full corpus scan (all 420 cards, both `couplings` and
`cross_era_couplings`, both directions) gives **343 empty-window couplings**, not 202 — the
earlier figure counted only the target-dead side, and 3.v's mirror check adds the source-dead
side:

| side | count |
|---|---|
| window start after TARGET's `t_active_end` | 201 |
| window start after the SOURCE card's own `t_active_end` | 142 |

By coupling kind: `adapted_inheritance` 121, `substrate_provision` 65, `sublimation_coupling` 36,
`zombie_dependency` 31, `precedes` 21, `hostile_inheritance` 16, `parasitic_extraction` 10,
`parallel_class` 8, then a long tail.

**That splits the decision cleanly.** 141 of 343 are inheritance-flavoured
(`adapted_inheritance` + `hostile_inheritance` + successor/descent kinds) — exactly the class the
3.t judge said a blind sweep would destroy, because inheriting from a dead antecedent is
legitimate. The other **202 are not inheritance** and many are visibly wrong on inspection:

- `reuters-1851 -> info-substrate-print-gutenberg-1450` [`content_supplier_to`] window 1851,
  target died 1830 — supplying content to a dead substrate.
- `tsmc-advanced-semiconductor-foundry-1987 -> bell-system-att-1876` [`substrate_provision`]
  window 1987, target died 1984.
- `trans-siberian-railway-1916 -> ottoman-tanzimat-1839` [`parallel_class`] window 1891, target
  died 1876 — and `parallel_class` is symmetric, so it cannot be an inheritance claim.
- `caliphate-abbasid-administration-750` carries three source-dead edges (to 1453, 1998 and 2020
  targets) from a machine that ended in 1258.

**Recommended shape for the user's decision**: treat inheritance-kind empty windows as LEGAL and
document them as such (an inheritance edge's window marks when the inheriting happened, not an
overlap); treat non-inheritance empty windows as DEFECTS and sweep them, converting real
relations to DECLINED COUPLINGS prose the way 3.v cards do. That is ~202 edges to review, and it
no longer needs a card-by-card judgement call about semantics.

**1b. `substrate_provision` direction is split 199 / 121 across 320 cross-era edges in 98 source cards
— NEEDS A USER DECISION, do not sweep.** Surfaced by the 3.v Opus judge and confirmed by orchestrator
audit. The authoring guide's definition ("older's outputs are foundational substrate") plus its §B.3
worked example (`substrate_provision -> machine:mm-print-culture-1450`, authored on the newer card) and
its Castells rule (`programmer_machine_id = null`) together fix the normative direction: **the edge sits
on the DEPENDENT and points at the older PROVIDER**. 199 edges follow it. **121 follow the exact opposite
convention** — the provider pointing at the dependent, e.g.
`national-electrical-grid-insull-1882 -> aws-cloud-infrastructure-2006`,
`double-entry-bookkeeping-1494 -> jpmorgan-chase-fortress-balance-sheet-2000`,
`california-water-project-1960 -> place:silicon-valley-1990`. The rule is now pinned in the guide so new
cards stop diverging.

**Why this is NOT a mechanical sweep.** Unlike a wrong date, correcting one of the 121 does not edit a
field — it RELOCATES the edge from the provider's card to the dependent's card. That can drop a DM card
below the §B.3 floor of ≥1 cross-era coupling, can collide with §12.1.6 parent-machine rules, and changes
which card's `coupling_strengths` and snapshots must carry the edge. This is the same shape as escalation
#1, where a judge warned that a blind sweep would destroy real semantics.

**The decision to make:** (a) flip all 121, accepting the relocation work and the density re-checks; or
(b) accept both readings as legitimate and add an explicit direction/role field in v0.2 so the KG stops
receiving one label with two meanings — which also fixes the identical `parasitic_extraction` inversion
(~⅓ of uses, already on this list) with one schema change instead of two sweeps. **(b) is the stronger
option**: it treats the root cause, since a `kind` label that encodes a relation but not its direction
will keep producing this defect in every future batch.

**2. The standing Irish Citizens' Assembly trap regenerated a THIRD time** (3.s, 3.u, now found
in back-corpus `citizens-assembly-deliberation-class`). Fixed. It survived earlier passes because
it lived in a `notable_instances` notes field and a YAML comment, not in `description` — prose
review does not look there, and the notes field IS ingested. Future greps must cover instance
notes, not just description.

**3. Empty `cross_era_couplings` with eligible targets is a new detectable defect class.** The
3.v gate gained a check for it after `tang-grand-canal-china-605` passed while asserting in prose
that no eligible target existed (six did). The check found two more: `cotton-american-south-
plantation-1793` (9 eligible) and `opium-bengal-china-trade-class` (7 eligible), both emptied
earlier in 3.v when invalid edges were correctly removed and no valid replacements were sought.
Worth a corpus-wide sweep at Phase-1 close — the check makes it a one-command query.

**4. `machine_lifespan` ge=25 floor bit twice in one session** (cattle at a genuine 24, cobalt at
2026-2002=24). Reinforces the standing v0.2 candidate.

### Corpus-wide findings from session 3.u (2026-08-11) — ESCALATE, not fixed here

All four came out of the 3.u Opus judge pass. They are outside §1.7.g scope and were deliberately
NOT patched, to avoid corpus-wide edits colliding with concurrent sessions.

1. **`parasitic_extraction` direction is ambiguous corpus-wide, and roughly a third of its uses
   invert the definition.** §11.19 defines it as "newer extracts older's value flows without
   sustaining", with the signal "older's throughput declines; newer's grows in same niche". The
   judge surveyed every cross-era `parasitic_extraction` edge in the corpus and found a consistent
   split: a majority follow the definition (`bollywood-mumbai-cinema-1913` → Netflix,
   `chatgpt-instance-2022` → newspapers) while a minority describe the **older** party as the
   extractor (`african-feminist-collective-class` → Meta, `community-land-trust-class` →
   BlackRock, and now the 3.u NHS ↔ Filipina-OFW pair, where the NHS is the older party recruiting
   clinicians trained elsewhere). **The 3.u pair is reciprocally consistent and its relation is
   real — do not patch this batch in isolation.** Fix: either §11.19 gains a sentence saying the
   kind names the extractor in prose rather than by era position, or a corpus-wide repair pass is
   owed. Until one or the other happens, any query that assumes direction from the edge alone is
   wrong about a third of the time.
2. **Same-named state variables carry divergent semantics AND divergent normalization ranges.**
   `push_fragmentation_count` is 51 with `normalization_range: [1, 100000]` on
   `cuban-medical-internationalism-class` (counting *deployment destinations*) and 7 with
   `[0, 20]` on `ivf-clinic-reproductive-economy-class` (counting *competing institutional
   pathways*). Both pass HF2 because the registry closes the **name** set and says nothing about
   semantics or scale. If this variable feeds `state_emb`, the two cards are not comparable along
   that axis. Registry-level fix (pin a definition and a range per variable), not a card fix.
3. **Source-string variants fragment the citation graph within single cards.** The same work
   appears under two or three different strings inside one card: Klein short/full (13+1), Timmins
   short/full (6+1), Beveridge (1+1), Bloch & Rao (3+1), Rao (6+1), the GoI Dowry Prohibition Act
   (9+1+1), *Donum vitae* (1+1), ICMART (3+1). Post-shred each variant becomes a distinct source
   node, so provenance queries under-count. Worth a normalization pass over the whole 400 before
   the next ingest — mechanical and high-value.
4. **Process: the WebSearch budget was exhausted on arrival for the THIRD consecutive session.**
   Authors fell back to direct Wikipedia, OpenLibrary, DuckDuckGo Lite and CrossRef, and the
   fabrication hunt came back clean, so the instruction held again. But the standing escalation
   from 3.s and 3.t is now three sessions old: **raise the budget before any session that depends
   on search-verified citations.** Note the judge itself needed the same fallbacks to verify 58
   distinct source tuples.

### Corpus-wide findings from session 3.t (2026-08-10) — ESCALATE, not fixed here

Two are new and mechanical (a validator can catch both today); two are judge findings.

1. **202 couplings corpus-wide have an EMPTY temporal window** — `temporal_window[0]` is greater
   than the target's `t_active_end`, so there is no year in which source and target are jointly
   active. §8.1 enforces the lower bound (`t_from >= both endpoints' t_active_start`) and nothing
   enforces the upper one, so a coupling to a machine that died centuries earlier passes clean.
   Root cause is a dispatch convention several sessions have used verbatim:
   `temporal_window[0] = max(own_start, target_start)`, which is correct for live targets and
   silently wrong for dead ones. Session 3.t fixed 3 of its own 4 instances
   (`hajj-saudi-administration-class`: two `succeeds` couplings to
   `caliphate-abbasid-administration-750` (ended 1258) and `ottoman-millet-system-1453` (ended
   1839), plus a `parallel_class` to the latter — all removed, the genealogy kept in prose).
   **Suggested fix**: add `t_from <= target.t_active_end` to `validators.py` as a HARD check, then
   sweep. Scanner used: a 30-line script comparing each coupling's `temporal_window[0]` against the
   target's `t_active_end`; trivially re-derivable.
2. **`adapted_inheritance` to a dead antecedent needs a spec decision before that sweep runs.**
   The one empty-window coupling 3.t deliberately did NOT fix is
   `k-pop-trainee-system-sm-1995` → `korean-joseon-yangban-1392` (ended 1897), because
   `place:seoul-1953-2020` already encodes the *identical* relation the same way
   (`cross-era:seoul-adapted-inheritance-yangban-credential-order`). Inheritance-from-a-dead-
   predecessor is arguably what the kind is *for*, so a blind sweep would delete legitimate
   semantics. Decide whether `adapted_inheritance` / `zombie_dependency` are exempt from the
   overlap rule before sweeping — this is the same shape as 3.s finding #2.
3. **Wrong-vintage sources are indistinguishable from fabrication at the tool layer** (Opus judge,
   highest-value recommendation). Authors repeatedly attach a source published years before the
   event it is cited for, with an honest prose note ("corpus source predates this event; cited for
   context only"). Instances found in a 4-card sample: Onishi 2002 → a 2018 event; Anderson 1988 →
   a 2016 programme; Long 1979 → a 2006 rebuild; Gomery 2005 → a 2022 acquisition. **The note is
   not in the citation tuple** — `cite_*`, the KG edge, and every provenance query see a clean
   `(author, work, year, confidence)` that looks exactly like a real citation. Given the open
   fabricated-citation escalation, this manufactures artifacts that *look* fabricated while every
   author involved was being scrupulous. **Suggested fix**: authoring-guide §B.7 should mandate
   `sources: []` + `[STUB]` in the field name + `confidence <= 0.35` when no right-vintage source
   exists, never a wrong-vintage source with an apology. Then sweep for `source.year > claim.year`
   — a one-line check.
4. **`machine_lifespan` has drifted to mean two different things** (Opus judge). The schema and
   guide mean a *class lifespan estimate* (Westphalian state 800 at 378 elapsed; JSC-platform 50).
   But many cards now set it to *elapsed years to 2026*: kumbh 1383, eid 1400, italian 135,
   bollywood 113, hong-kong-cinema 68, hollywood 106, chinese-cuisine 177. Hajj (300) and nollywood
   (60) in the same batch use the correct semantics. Hollywood's 106 implies the machine expires
   this year, on a card that says its classical form ended in 1968. Not fixed per-card because the
   drift predates this session (the cluster exemplar established it); needs a corpus-wide decision.
5. **Proxy-targeting is systemic and invisible to the KG** (Opus judge). Where the right target has
   no card, authors couple to the nearest available one and disclose it in a YAML comment — which
   the shredder discards. Found in the sample: hajj → `ottoman-millet-system-1453` standing in for
   Ottoman Haramayn custodianship (removed this session); hollywood →
   `mm-25-trade-union-act-1871`, a *British* statute, standing in for the NLRA as the substrate for
   the 1933 Screen Actors Guild, at strength 0.58; hollywood → `general-electric-edison-1892`
   standing in for RCA. The graph will assert "Hollywood constrained_by UK Trade Union Act 1871".
   Left in place (they are judgment calls, not schema errors) but they need either a real target
   card or a machine-readable `is_proxy_for` field.
6. **Process**: the WebSearch budget was **already exhausted (200/200) on arrival again** — the
   second consecutive session. Nine of fourteen authors confirmed it independently. Every one
   downgraded rather than fabricated, and the judge's fabrication hunt across 48 source entries
   came back clean, so the instruction held. But 3.s's escalation stands unaddressed: **raise the
   budget before any session that depends on search-verified citations.**

### Corpus-wide findings from session 3.s (2026-08-10) — ESCALATE, not fixed here

These came out of a whole-corpus audit run during 3.s. They are **outside the §1.7.e
cluster scope and were deliberately NOT fixed**, to avoid corpus-wide edits colliding
with concurrent sessions. A dedicated remediation session should take them.

1. **~28 dangling coupling `target_id`s are id-drift, not honest `[STUB-target]`s** (~44
   refs). The validator emits the same soft warning for "target card not authored yet"
   and "target id typo'd", so real breakage hides in admissible noise. Unambiguous cases
   include wrong prefix — `machine:silk-spice-route-eastward-1500` (x7) should be
   `path:...`, `place:venice-1500-maritime-trade` should be `machine:...` — and dropped
   date suffixes: `machine:microsoft-azure-cloud` (x4) → `-2010`,
   `machine:foxconn-global-assembly-platform` (x2) → `-1988`,
   `machine:bytedance-tiktok-algorithm` (x2) → `-2012`, `machine:krupp-armaments` (x2) →
   `-1811`, `machine:google-deepmind-ai-lab` (x2) → `-2014`,
   `machine:cloudflare-internet-middleware` → `-2010`, `machine:east-india-company` →
   `-1600`, `machine:brics-informal-coordination` → `-2009`. Plus word-order drift:
   `machine:nation-state-westphalian-1648` (x7) → `machine:westphalian-nation-state-1648`,
   and `machine:royal-navy-mm` → `machine:royal-navy-british-1660`. Total dangling refs
   corpus-wide: 166 across 137 distinct ids, so roughly a quarter are recoverable typos.
   **Suggested fix**: add a fuzzy-match check to `validators.py` that HARD-fails when a
   dangling target is within a small edit distance of an on-disk id, so drift stops
   being indistinguishable from an intentional stub.
2. **30 cross-era relations are sitting in intra-era `couplings`.** §12.1.6 is enforced
   in one direction only (same-era-in-`cross_era_couplings` = 0 corpus-wide, clean), but
   nothing catches the inverse, so those 30 relations carry no `CrossEraCouplingKind` and
   are invisible to cross-era analysis. Note this is a **judgment call, not 30 bugs** —
   several are lineage `precedes`/`successor` links inside a shared `identity_lineage_id`
   (e.g. `joint-stock-company-mercantile-1602` [MM] ↔ `-industrial-1850` [DM]) where the
   intra-era field is arguably right. Needs a spec decision before any sweep.
3. **`heretic_incubation` is materially under-used**: 111 corpus-wide vs 247–295 for each
   of the other four tension kinds. Consistent with authors treating it as exotic. The
   3.s dispatch prompts exemplified it explicitly and 3.s cards use it heavily; earlier
   clusters likely under-report latent-successor tensions and would repay a re-pass.
4. **4 tension entries parse with `phase: null`** (`bantu-iron-age-expansion-1000bce`,
   `debian-foundation-lm-instance-1993`, `joint-stock-company-mercantile-1602`,
   `mutual-aid-network-scale-class`). Parser-tolerated (`phase` is optional), so this is
   hygiene rather than breakage.
5. **Process**: this session's **WebSearch budget was already exhausted (200/200) on
   arrival**, so the mandated citation-verification pass was knowledge-based rather than
   search-verified. It still caught two real fabrications (see 3.s commit `abd560d`), but
   a future session that depends on search-verified citations needs the budget raised
   before it starts.

| Date | Surfacing card(s) | Description | Action (workaround / escalate / defer) |
|---|---|---|---|
| 2026-08-11 | 7 of 15 §1.7.g cards in 3.u (gaokao, juku, nhs, pflegeversicherung, cuban-medical, medisave, aanganwadi) | **`CrossEraCouplingKind` has no value for a relation of STRUCTURAL HOMOLOGY / TYPOLOGICAL CONTRAST between machines that do not interact.** The intra-era `CouplingKind` vocabulary has `parallel_class` for exactly this and it has no cross-era twin. Seen from both sides in one session: two cards forced `parasitic_extraction` onto a cross-national analogy (removed at the gate — the kind asserts a value flow that does not exist, and the honest prose caveat does not survive shredding), and five authors independently DECLINED a coupling rather than force a kind, losing the relation from the graph entirely. Both outcomes are bad: one manufactures a false edge, the other drops a true one. | Workaround this session: force nothing — carry the relation in DISTINCT FROM prose (and, in one case, as a `telos_flow_contradiction` tension). **7-card pattern in a single session, arising in both directions. Escalate: add `parallel_class` (or `structural_homologue`) to `CrossEraCouplingKind`.** Strongest NEW v0.2 candidate this session; `Substrate.institutional` remains the strongest overall. |
| 2026-08-11 | `gay-marriage-legalization-2015-class` (3.u) | **`Coupling.temporal_window` is OPTIONAL and its absence passes Pydantic silently.** Two intra-era couplings were authored with no `temporal_window` at all; the round-trip printed OK and only the session's own gate script caught it. §8.1 cannot be evaluated on a coupling with no window, so a missing window is an arrow-of-time check that never runs — strictly worse than a wrong one, because nothing reports it. | Fixed in-session (windows added: meta 2004, x-twitter 2006). **Escalate: make `temporal_window` required on `Coupling`/`CrossEraCoupling`, or add a validator that HARD-fails a coupling without one.** Cheap, mechanical, and it closes a silent hole in the §8.1 guarantee — worth pairing with the standing 3.t proposal to add the `t_from <= target.t_active_end` upper-bound check. |
| 2026-08-11 | All 15 §1.7.g cards in 3.u | `Substrate.institutional` still absent — now the dominant recurring gap across **four** consecutive clusters (14 in 3.s, 14 in 3.t, 15 here). | Workaround `[social, semiotic, cognitive]` / `[corporeal, social, semiotic]` (the corporeal variant used where bodies are central — care work, medicine, reproduction) + `[STUB-substrate-enum-gap]`. **~43 cards across three sessions. This has been the top v0.2 candidate for three sessions running and should simply be adopted.** |
| 2026-08-11 | All 15 §1.7.g cards in 3.u | `Commodity` enum has no value for care/education/reproduction throughputs: exam sittings, tutoring-hours, care-hours, remittances, doctor-years exported, IVF cycles, hospital episodes, supplementary-nutrition meals, marriage registrations, dowry transfers. | Workaround `commodity: null` + quantity/unit set honestly + `[STUB-commodity-enum-gap]`. Defer to v0.2 batched absorption — the enum needs a service/care family, not ten more values. |
| 2026-08-10 | 3 of 14 §1.7.f cards in 3.t (nollywood, hong-kong-cinema, italian-cuisine) | **`canon_flag` rejects a bare `[STUB]`** on `phase_snapshots[].throughputs[]`. Three independent authors hit it in one session; each self-caught at round-trip. Valid values are `[CANON]`, `[EXTRAP]`, and the hybrid `[CANON-…]`/`[EXTRAP-…]` forms. | Workaround: `canon_flag: '[EXTRAP]'` + move the `[STUB]` language into the throughput `name`. **3-card pattern in one session — add an explicit line to authoring-guide §B.6/§G.** |
| 2026-08-10 | chinese-cuisine-eight-regional-substrate-class (3.t) | `InstanceRef` has **no `motor_secondary` field** (only `Machine` does). Caught at round-trip. Same family as the standing `instance_id`-not-`id` slip. | Stripped the field; fold into the §B.4 `InstanceRef` reminder alongside `instance_id`. |
| 2026-08-10 | All 14 §1.7.f cards in 3.t | `Substrate.institutional` still absent — now the dominant recurring gap across three consecutive clusters (14 cards in 3.s, 14 more here). | Workaround `[social, semiotic, cognitive]` / `[corporeal, social, semiotic]` + `[STUB-substrate-enum-gap]`. **Strongest v0.2 candidate in the log; ~28 cards in two sessions.** |
| 2026-08-10 | All 14 §1.7.f cards in 3.t | `Commodity` enum has no value for ritual/cultural/culinary throughputs: pilgrims-transported, festival-attendances, films-released, box-office, trainee-years, restaurant-covers, certified-product tonnage, marketer capital advances, blank-media stock, bluefin tuna, dairy, cured meat, soy, tea. | Workaround `commodity: null` + `[STUB-commodity-enum-gap]`; `grain` and `spice` used where the enum genuinely covers it. Defer to v0.2 batched absorption. |
| 2026-08-10 | k-pop-trainee-system-sm-1995, hajj-saudi-administration-class (3.t) | **Empty temporal windows** — `temporal_window[0] > target.t_active_end`. 202 instances corpus-wide; §8.1 checks only the lower bound. | 3 of 4 fixed in-session; see "Corpus-wide findings from session 3.t" items 1–2. **Escalated: needs a validator check plus a spec decision on `adapted_inheritance` to dead antecedents.** |
| 2026-08-10 | All 14 §1.7.e cards authored in 3.s | `Substrate.institutional` still absent; every LM coordination-body card needs it | Workaround `[social, semiotic, cognitive]` + `[STUB-substrate-enum-gap]`; **14-card pattern in one session — strongest v0.2 candidate to date** |
| 2026-08-10 | Most §1.7.e cards | `Commodity` enum has no value for grant/donor capital, aid finance, cooperative dividends, pledge units, or ritual/facilitation labour | Workaround `commodity: null` + `[STUB]`; defer to v0.2 batched-absorption |
| 2026-08-10 | open-source-pharma-collective-class | `WallersteinPosition` has no value for a multilateral body (WHO/C-TAP) | Used `contested` + inline note; single-card, defer |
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
| 2026-05-25 | water-stewardship, seed-saving, rewilding-fraction-monitor, liveness-temporal-coupling, argument-of-progress-public, capture-resistance-index (6) | `Substrate.biotic` NOT a valid enum value; canonical `animate` for living-organism substrate (distinct from `delanda_flow.biotic` which IS valid). Common author-error / dispatch-prompt confusion. | Use `animate`; spec-clarification v0.2 |
| 2026-05-25 | seed-saving + multi-session pattern | `InstanceRef` field name is `instance_id`, NOT `id` (round-trip catches + repairs). | Use `instance_id`; authoring-guide §B.4 reinforcement |
| 2026-05-25 | argument-of-progress-public (1) | `PolityScope` enum lacks `global`; canonical `planetary` | Use `planetary`; defer |
| 2026-05-25 | self-organized-criticality-flow, capture-resistance-index-coordination (2+) | `EmergenceSubtype` enum only has 2 values (`crowdsourced`, `meritocratic_hierarchy`); LM-distinctive subtypes (`self_organized_criticality`, `meritocratic_aggregation`) missing | Value in description; v0.2 candidate |
| 2026-05-26 | standard-oil-instance-1882 (1) | `machine_lifespan ≥25` floor pressure on short-lived instance (Standard Oil Trust 1882-92 = 10y); set to schema-minimum 25 with `[STUB-schema-floor-gap]` note. Recurrence of Batch-2 French-Revolutionary + Batch-3.a US-Railway + Batch-3.c Socialist-International pattern. | Set to 25 + description note; v0.2 candidate |
| 2026-05-26 | facebook-instance-2004 (1) | Two `cross_era_couplings` entries on the SAME `target_id` (info-substrate-newspaper-broadcast-1830 → both `sublimation_coupling` + `parasitic_extraction`). Schema permits multiple entries; cross-card validator does not conflate. Documentation surface: spec-clarify that intentional multi-coupling pairs are admissible. | None needed; document in v0.2 |
| 2026-05-26 | reuters-1851 (1) | Cross-era target `machine:bloomberg-financial-data-1981` not on disk; load-bearing DM successor for wire-service financial-data substrate. New [STUB-target] missing-reference soft warning added (1 of 50+ in carry-forward total). | `[STUB-target]` + `[EXTRAP]`; admissible until Bloomberg card lands |
| 2026-05-26 | mutual-aid-disaster-relief-instance-2017 (1) | **NEW (class-as-lineage-root mistake; v0.2 spec-clarify)**: agent encoded class-membership via `successor_of: [<class>]` rather than `class_parent_id: <class>`. Caught at gate by `_validate_lineage_temporal_order` HARD-FAIL (class authored later than instance). Class membership ≠ lineage predecessor. | Cleared `successor_of: []`; kept Common Ground 2005 → Occupy Sandy 2012 → MADR 2017 lineage in description prose. Authoring-guide §B.4 should explicitly state these are DIFFERENT relations. |
| 2026-05-26 | linux-as-lm-heretic-instance-1991 (1) | **NEW (framing-distinct duplicate; load-bearing pattern)**: same historical anchor as on-disk `linux-open-source-ecosystem-1991`; distinct LM-vs-DM era framings under different ids. Both valid; loadbearing for cross-era retrieval. | None; v0.2 spec-clarify in authoring-guide §B.1 that the same historical phenomenon CAN have multiple Machine cards under distinct era-framings. |
| 2026-05-26 | tesla-energy-platform-instance-2015 (1) | **NEW (intentional cross-class-era pattern)**: DM instance with MM class_parent_id (national-electrical-grid-insull-1882). Schema §12.1.12 enforces class_parent_id required but does NOT require era-match. Cross-era encoded via `cross_era_couplings` with kind=`adapted_inheritance`. | Class_parent_id back-references MM class; instance↔class era-spanning coupling in cross_era_couplings. v0.2 spec-clarify §B.4 that cross-class-era instances are load-bearing. |
| 2026-05-26 | low-tech-magazine-instance-2007 + mutual-aid-disaster-relief-instance-2017 (2; cumulative ≥3 with 3.g liveness-fluctuation-tolerance-class) | `liveness_fluctuation_tolerance` state-variable name MISSING from canonical 51-name registry (3rd recurrence). Both LM cards naturally use this Wave-0 LM signature. | Proxy via `coordination_yield_index` + `self_organized_criticality_proximity` + `capture_resistance_index` + `liveness_temporal_coupling` ensemble + description prose. v0.2 candidate: extend registry to 52 names. |
| 2026-05-26 | digital-network-place-2020 (1; Batch 3.j Place) | **NEW (single-card v0.2)**: `SpatialExtent` enum lacks `non_bounded` / `planetary` value. Used `continent` as least-dishonest proxy for Massey non-bounded place-as-flow-bundle. Structurally distinct from continent (bounded extent). | `spatial_extent: continent` + description note. v0.2 candidate: add `non_bounded` (Massey) or `planetary` (Castells space-of-flows). |
| 2026-05-26 | london-1900 + new-york-city-2000 (2; Batch 3.j Places) | **NEW (cumulative v0.2)**: `GaWCTier` enum tops out at `Alpha+`; empirical GaWC apex pair (London + NYC) classified `Alpha++` historically. Both set `Alpha+`/`Alpha` with apex-documented in description. | Use `Alpha+`/`Alpha` + description. v0.2 candidate: extend enum with `Alpha++` for empirical-apex-pair. |
| 2026-05-26 | antwerp-1500-1568 (1; Batch 3.j Place) | **NEW (single-card v0.2)**: `TransitionPathway` enum lacks `collapse` value. Antwerp's catastrophic external-collapse (Sack of Antwerp 1576 + Fall 1585 + Beeldenstorm 1566 + Eighty Years' War) reduced to `de_alignment_re_alignment` — semantic distinction violent-external vs endogenous-de-alignment lost. Bryant Place cards ending via external violence (Antwerp 1576, Venice 1797 Napoleon, etc.) all need this. | Use `de_alignment_re_alignment` + description. v0.2 candidate: add `collapse` / `external_collapse` value. |
| 2026-05-26 | all 5 Batch 3.j Places (NYC + SV + antwerp swept + digital-network 9 cross-era each) | **NEW (documentation pattern; not schema gap)**: `CrossEraCoupling` §12.2.3 soft cap ≤8 too LOW for Place cards spanning multiple eras with both-direction couplings. Advisory `MachineCardWarning` only, admissible. | Accept advisories; preserve cross-era density. v0.2 doc-clarify: Place cards canonically have 6–12 cross-era couplings; raise cap to 12 OR Place-aware (16 if `is_place=true`) OR remove. |
| 2026-05-26 | antwerp + silicon-valley (3 entries swept; Batch 3.j) | **NEW (author-error pattern; dispatch-prompt patch recommended)**: 3 §12.1.6 same-era cross-era violations caught + swept (antwerp→amsterdam-bourse-1602 MM-MM + antwerp→jsc-mercantile-1602 MM-MM + sv→jsc-industrial-1850 DM-DM). Root cause: dispatch-prompt prose-framing called JSC-Industrial "MM joint-stock corporate form" overriding inline era-tag info. Place cards encoding institutional-lineage-across-centuries especially vulnerable. | Sweep via Python script; downgrade to intra-era. v0.2 dispatch-template patch: era-tag inline with each target id (`[DM]` / `[MM]` / `[LM]` suffix) AND prose-framing must never use era words except inline; agent MUST fill "Era-verification checklist" before authoring `cross_era_couplings:`. |

## Notes

(Append observations, blockers, decisions here as they arise. Per `brief.md` §9, user check-ins reserved for: schema-bump escalation, Batch 1 gate FAIL, Phase-1-close.)

### Batch 3.v session (2026-08-11 → 2026-08-27) — §1.7.h biophysical/agronomic/material CLOSED at 20/20

- **20/20 cards landed**, corpus 400 → **420/500 (84%)**, closing the §1.7.h planned dispatch.
  The two remaining §1.7.h seeds (`enclosure-acts-uk-1604-1914`,
  `brazilian-amazon-cattle-frontier-class`) roll forward per the plan's own session cap.
- Sub-batches: SB1 crops (rice, maize, potato, wheat) · SB2 plantation (sugar, cotton, opium,
  coffee) · SB3 livestock/fisheries/irrigation (cattle, tyson broiler, factory fishing,
  Mesopotamian canals) · SB4 water (chinampas, qanat, Grand Canal, California SWP) · SB5 mining
  (Witwatersrand, Congolese cobalt, Pilbara iron ore, Chilean copper).
- **Session close gate: HARD 0 across all 20 cards**, `validate_card_collection` PASS at 420.

**The session ran in two regimes, and the second is the one to keep.** SB1–SB3 used the
historical pattern of ≤4 parallel Sonnet authors per sub-batch. The session was then paused for
16 days mid-SB3, and on resumption the user directed **one subagent at a time**. SB4 and SB5 were
authored serially. Serial dispatch cost wall-clock but produced three things parallel dispatch
had not:

1. **Deliberate inversion pairs.** Because each author read the committed siblings before
   writing, cards came out as structural opposites on a shared axis rather than as independent
   entries: qanat (physically CANNOT over-extract — no pump, flow capped by recharge) vs.
   California SWP (defined by over-allocation — entitlements fixed by statute independent of
   hydrology, rights allocated at ~5x mean runoff); Witwatersrand (coercion built and enforced BY
   the state as codified law) vs. cobalt (coercion via informality, weak enforcement, supply-chain
   distance). SB5 went further and produced a four-way typology of state-and-extraction across
   its four cards: the state that BUILT the coercion, the state too WEAK to govern it, the state
   that TAXES what it does not own (Pilbara), and the state that TOOK the machine and still holds
   it (Chile). The Pilbara/cobalt pair also couple to the SAME target
   (`climate-cop-coordination-system-1995`) with OPPOSITE signs — decarbonisation raises demand
   for one and threatens the other. **The divergence is in the data, not just the prose**:
   `labour_polarization_index` 0.80 / 0.72 / 0.20 and `artifact_type_in_2026` energetic_zombie /
   energetic_zombie / intelligent_ghost across Witwatersrand / cobalt / Pilbara.
2. **Authors auditing the brief and each other.** The chinampas author found a real error in the
   session brief (it said "UNESCO GIAHS"; GIAHS is an **FAO** programme) — fixed before the
   remaining authors inherited it. The Witwatersrand author found a straight **corpus
   contradiction**: its own source dated the Chamber of Mines to 21 Oct 1887, while
   `place:johannesburg-1886-2025` dated it 1889, both `[CANON]` at 0.72. Orchestrator verification
   showed **both are real** — first meeting 1887, reconstitution as the Witwatersrand Chamber of
   Mines 1889 — and both cards now carry the two-stage lineage instead of a false disagreement.
3. **Refusals as a positive outcome.** The cobalt author found and REFUSED a quotable secondary
   compound claim ("255,000 miners, of whom 40,000 children") as precisely the laundering its
   brief warned against, quoting instead the exact Amnesty/Afrewatch sentence attributed to
   UNICEF, dated 2014, scoped to ALL southern DRC mining rather than cobalt.

**Defects the gate caught that self-validation did not.** A missing `## Tensions` heading on the
Witwatersrand card (drafted in the author's reasoning, never written to the file). And
`tang-grand-canal-china-605` passed the gate while asserting a FALSE reason for its empty
`cross_era_couplings` — the gate checks edges that exist, not the stated reason for edges that do
not. That gap is now closed by a new gate check (see the v0.2 section above), which immediately
found two more cards with the same shape.

**Process notes.** Reset-window model corrected mid-session: a token reset GRANTS budget and does
not kill in-flight agents, so dispatch is continuous and sentinels are recovery-only. Brief was
rebuilt on-branch as `BRIEF_3V_AUTHOR.md` after the original was lost with a deleted session
scratchpad — never keep the dispatch brief outside git again. Four cards exceeded the 700–1100
line band on a citation-density exemption (qanat 1200, canal 1364, cobalt 1114, Witwatersrand
1104); the last two cards hit the band by trimming instead, which is the better discipline.

### Batch 3.u session (2026-08-11) — §1.7.g care/reproduction/household cluster CLOSED at 15/15

- **15/15 cards landed**, taking the corpus 385 → **400/500 (80%)** and closing §1.7.g. Dispatched
  as four sub-batches of ≤4 Sonnet sub-agents (one card each) via the Agent tool, gated and
  committed per sub-batch: `5ebb082` (4 exam/credential), `e322560` (3 cram-school/marriage),
  `d2a0b47` (dowry + 3 health-system), `448ec8d` (4 care/reproduction, cluster close).
- **Session-open finding: the disk was clean.** Unlike 3.t, the pre-flight grep over
  `data/01_raw/cards/` found **none** of the 15 seed ids and no near-duplicate under a different
  id. The grep is still worth doing every time — it cost two minutes and 3.t's version of it saved
  eleven cards of duplicate work.
- **The session was killed mid-flight by the 5-hour usage wall** partway through sub-batch 2 and
  resumed from `AGENT_STATE.md` + the branch. The state file did its job: three sub-agent-written
  cards were sitting uncommitted on disk and were recovered, gated, and committed intact. **One
  card was lost** — `dowry-system-south-asia-class`, whose sub-agent died before writing its file —
  and was simply re-dispatched into sub-batch 3. Net cost of the wall: one card re-authored.
  Commit-per-sub-batch plus the state file kept the blast radius to that.
- **Gates**: Pydantic round-trip 15/15. §8.1 arrow-of-time **0**. §12.1.6 **0
  same-era-in-`cross_era_couplings`** across 9 DM cards and 6 MM cards. Tensions 15/15 cards × 4
  entries, 0 error-severity failures, **all 15 carry `heretic_incubation`** (the 3.s under-use
  finding stays fixed when the dispatch prompt exemplifies the kind). DISTINCT FROM banner 15/15.
  `validate_card_collection` PASS 400. Sub-batch 4 gated with **zero soft warnings too**.
- **Process hazard caught late — file existence is NOT a completion signal.** The supervisor
  waited on sub-batches by polling for the card files to appear on disk, then gated. For the last
  sub-batch two agents were **still writing** when the poll fired: `indian-aanganwadi-childcare-1975`
  was 721 lines and `ivf-clinic-reproductive-economy-class` was 1324 lines mid-revision. Both
  **passed the gate anyway** — a partially written card is still valid YAML that round-trips — and
  were committed, then rewritten underneath the commit (final: 1107 and 1005 lines). Caught only
  because `git status` showed the two files dirty afterwards; both final versions were re-gated
  (PASS, 0 hard, 0 soft) and committed. **A future session must wait on the sub-agent's own
  completion notification, not on the output file appearing**, or it will silently commit
  half-written cards that validate. Poll-on-file is fine as a *backstop*, never as the trigger.

- **The gate script is worth keeping.** This session ran a single reusable checker over each
  sub-batch covering round-trip, §8.1 in both directions, the empty-window scan, §12.1.6 in both
  directions, cross-era `kind`+`path_type` presence, the §B.3 DM/LM cross-era density rules, the
  Tensions grammar, and the DISTINCT FROM banner — then `validate_card_collection` over the whole
  corpus. It caught every defect in the batch and it is ~150 lines. A future session should
  re-derive it rather than eyeballing cards; the shape is described in the 3.u dispatch brief.
- **Opus judge spot-check: 4/4 PASS** (nhs 7/7, dowry 7/7, ivf 7/7, cuban 6/7 — the one dimension
  miss is `provenance_honesty` on *adequacy*, not truth: 42 of the Cuban card's 47 source entries
  resolve to a single tertiary source. Threshold ≥6/7, **zero hard-fails**, HF1–HF13 all checked
  explicitly). **Fabrication hunt: 215 source entries checked, resolving to 58 distinct
  (author, work, year) tuples, every one verified against Wikipedia / OpenLibrary / CrossRef /
  DuckDuckGo. Zero fabrications, zero misattributions, zero wrong years on real works.** That is
  now two consecutive clean sessions; hedge-first authoring plus naming the two failure modes in
  the dispatch brief is a reliable recipe and should be kept verbatim.
  - The judge singled out three things as batch strengths: **named-person discipline was followed
    to the letter** (zero role errors across four cards; the Cuban card declines even to name the
    physician who led the 1963 Algeria brigade, and the IVF card states it will name only three
    people and holds to it); **statistics vintage is clean on all four** (zero bare numbers
    presented as current fact); and the **declined couplings are the batch's strongest feature**.
  - The Cuban card's numbers were re-fetched and **matched verbatim, all of them** — brigade
    composition, the 2006 US$2,312M export figure, the Mais Médicos wage split, the parole-programme
    dates, the 2017 WHO Dr Lee Jong-wook Memorial Prize citation. Its weakness is source *thinness*,
    not accuracy: it wants a scholarly-source pass, not a correctness pass.
- **9 judge defects fixed in-session** (all in commit `fbb0e9f`), of which four were genuine
  factual errors worth recording: Louise Brown was born at **Oldham General Hospital**, not
  Dr Kershaw's Cottage Hospital (Dr Kershaw's is where the procedure was performed); Cuba
  **withdrew** from the World Bank (1960) and IMF (1964) rather than being excluded, and the
  medical-export programme began in 1963, *before* the withdrawal completed, so non-membership
  reinforced the strategy rather than originating it; coparcenary equality came via the **Hindu
  Succession (Amendment) Act 2005**, not the Hindu Marriage Act, and the dowry card contradicted
  its own reciprocal partner on this; and the Care Act 2014 care-cost cap was **formally cancelled
  in July 2024**, not merely deferred again, which made an NHS rupture_signal unreachable via the
  route it named. The other five were structural: two composite multi-work source tuples split
  into their component years (the wrong-vintage failure mode escalated from 3.t — four UK statutes
  spanning 1946–2022 had been folded into one tuple stamped 2022), a duplicate `dm_current` key,
  a `substrate_provision` edge whose kind failed the no-substitute-path test (see below), and one
  broken reciprocity claim.
- **Two coupling corrections at the judge pass, both instructive:**
  - The dowry↔Anganwadi pair was authored on both sides as `substrate_provision`, which requires
    the older machine's outputs to be a foundational substrate whose disruption *halts* the newer
    machine. Dissolving the dowry equilibrium would make ICDS's job **easier**, not stop it. Both
    sides re-kinded to `hostile_inheritance` (the older equilibrium taxes the newer machine's
    effective throughput at the household allocation step) and the unsupported design-intent claim
    — that ICDS's targeting was "calibrated against" dowry-driven daughter-discounting — was struck
    from both signals. **A reciprocal pair authored from a shared brief can be wrong in the same
    way on both sides; reciprocity is not corroboration.**
  - The IVF card's prose asserted that no coupling existed with the Anganwadi card while that card
    already carried a `parallel_class` edge into it — the 3.t one-way-hub defect, in-session.
    Reciprocated rather than dropped (both are DM, so the intra-era `parallel_class` kind is
    available and honest — precisely the option the cross-era vocabulary lacks).
- **The batch's one real defect class was coupling honesty, and it showed up twice from opposite
  directions** — this is the session's most useful finding:
  1. At the sub-batch-1 gate the supervisor **removed two cross-era `parasitic_extraction`
     couplings** from `gaokao-chinese-college-exam-1952` (→ `hagwon-korean-cram-school-class`,
     → `juku-japanese-cram-school-class`). Both had been authored scrupulously — low strength,
     `[EXTRAP]`, and an explicit "this is a class-level structural parallel, not a documented
     causal link" disclosure in `observable_signal`. They were still wrong: `parasitic_extraction`
     asserts a **value flow**, and no value flows between the Chinese state examination and the
     Korean or Japanese private-tutoring markets, which extract from their own national exams. The
     edge reaches the graph; the caveat does not. Root cause was **supervisor-side**: the dispatch
     prompt suggested those targets as "parallel_class-flavoured cross-era relations".
  2. Independently, **five authors across sub-batches 3 and 4 declined couplings** on exactly the
     mirror-image ground — NHS↔Pflegeversicherung, Cuban↔NHS, Cuban↔Medisave, Medisave↔NHS,
     Medisave↔Hong-Kong — each reporting that no `CrossEraCouplingKind` fits a *same-generation
     typological contrast between non-interacting systems*, and putting the relation in DISTINCT
     FROM prose (in one case as a `telos_flow_contradiction` tension) instead of forcing a kind.
  Together these are one gap seen from two sides, and it is this session's strongest v0.2
  candidate — see the surfaces table.
- **The 3.t "one-way hub" weakness was addressed.** The brief required a *coupling*, not just
  prose, to any neighbour a card differentiates itself from, and the cluster's hub card
  `filipina-ofw-domestic-worker-network-1974` now carries reciprocal edges to the Cuban
  `structural_inverse_of`, the Pflegeversicherung `parallel_class`, and the NHS
  `parasitic_extraction`. The global care chain is a connected subgraph rather than a set of
  parallel prose assertions. The exam sub-cluster likewise carries reciprocal `parallel_class`
  edges (juku↔hagwon, grandes-écoles↔gaokao/JEE).
- **Citation discipline held.** The dispatch brief led with hedge-first authoring, named the two
  failure modes (named people/roles, undated statistics), and pre-authorised downgrading. Authors
  reported omitting a contribution rate entirely rather than dating it wrong, describing the NCRB
  and NFHS series by name without asserting a figure, refusing to name the domestic worker whose
  1995 execution preceded RA 8042, and leaving a Northern Ireland founding statute unpinned.
  WebSearch was quota-exhausted on arrival for the **third consecutive session**.
- **Next**: §1.7.h biophysical/agronomic/material (~22; seed list at
  `outputs/batch-3-plan.md` §1.7.h, starting the 8 crop machines).

### Batch 3.t session (2026-08-10) — §1.7.f cultural/ritual cluster CLOSED at 25/25

- **14/14 cards landed**, taking the corpus 371 → **385/500 (77%)** and closing §1.7.f. Dispatched
  as four sub-batches of ≤4 Sonnet sub-agents (one card each) via the Agent tool, gated and
  committed per sub-batch: `1db69ad` (4 festival), `b44dcf3` (1 festival + 3 cinema), `e22b80f`
  (2 cinema + 2 cuisine), plus the close commit (2 cuisine + judge fixes + this entry).
- **Session-open finding**: 11 §1.7.f cards were **already on disk** from an earlier 3.t attempt
  (`4626cbd` + `d33f623`, merged `bf55a3b`) that STATUS.md never recorded — the checkbox was
  unticked and the count line still read 371. Found by grepping `data/01_raw/cards/` before
  dispatching, which is why nothing was double-authored. **Tick the checkbox in the same commit as
  the cards** so the next resumer does not have to rediscover this.
- **Gates**: Pydantic round-trip 14/14 PASS. §8.1 arrow-of-time **0 violations**. §12.1.6 **0
  same-era-in-`cross_era_couplings`** — notable because two cards are DM
  (`nollywood-nigerian-cinema-1992`, `k-pop-trainee-system-sm-1995`) and both correctly routed
  their Netflix/YouTube/Spotify/TikTok/place relations to intra-era `couplings` while reserving
  cross-era for MM antecedents. That split was called out as the #1 gate check in both dispatch
  prompts and it held. Tensions parse 14/14 cards × 4 rows, 0 error-severity failures; **all 14
  carry `heretic_incubation`** (3.s finding #3 said the kind was corpus-wide under-used; exemplifying
  it in the dispatch prompt fixes that reliably). `validate_card_collection` PASS 385.
- **Opus judge spot-check: 4/4 PASS** (hajj 6/7, hollywood 7/7, nollywood 6/7, chinese-cuisine 6/7;
  threshold ≥6/7, **zero hard-fails**, no HF1–HF13 triggered). **Fabrication hunt clean**: all 48
  source entries in the sample checked against the literature — every author, title, and legal
  citation real and correctly attributed, including *334 U.S. 131* (1948), *De Havilland v. Warner
  Bros.* (Cal. Ct. App. 1944) + Labor Code §2855, Kwok's 1968 NEJM letter, and
  Helbing/Johansson/Al-Abideen (*Phys. Rev. E* 2007). No invented works, no misattributed authors.
  Residual: two probable year errors on real works (McCall *Nollywood Confidential* dated 2007,
  likely *Transition* 95, 2004; Haynes & Okome *Cinema and Social Change in West Africa* dated
  1998, likely 1995) — **verify at the citation-audit pass, do not guess**.
- **Judge defects fixed in-session**: (D1) three empty-window couplings removed from
  `hajj-saudi-administration-class`, two of which were also proxy-target errors (millet system
  standing in for Ottoman Haramayn custodianship); (D2) `chinese-cuisine-eight-regional-substrate-class`
  conflated General Tso's chicken *invention* (Peng Chang-kuei, Taiwan, 1950s) with its *New York
  popularization* (1973) and dated the throughput to the latter — throughput renamed to name both
  events and their separation. Everything else the judge raised is corpus-wide and escalated above
  rather than patched per-card.
- **Authoring behaviour worth propagating**: three authors independently **declined** a coupling
  the dispatch prompt suggested, because the target's `t_active_end` predated this card's
  `t_active_start`, and put the relation in DISTINCT FROM / genealogy prose instead
  (`italian-cuisine` → medieval-guilds and medici; `chinese-cuisine` → medieval-guilds, silk road,
  mongol-yuan; `nollywood` → british-empire and info-substrate-newspaper). One author corrected a
  factual error in its own dispatch brief (the Sambadrome (1984) is the Niemeyer design, not the
  Cidade do Samba (2006)). Both behaviours were explicitly licensed by the shared brief's
  "don't force it, don't fabricate" framing and both improved the cards.
- **Known weak spot the judge flagged and this session did not fix**: the cluster's cards
  differentiate themselves from their neighbours in *prose* but mostly did not author a *coupling*
  to the neighbour they named. `hollywood-studio-system-1920` in particular now has inbound
  `parallel_class` edges from `hong-kong-cinema-shaw-1958` but no outbound edges to any sibling
  cinema card, so the sub-cluster is a hub with one-way traffic. A cheap, high-value follow-up:
  a small edit pass adding reciprocal intra-era `parallel_class` couplings across the four cinema
  cards and the four cuisine cards.
- **Next**: §1.7.g care/reproduction/household (~15; seed list at
  `outputs/batch-3-plan.md` §1.7.g, starting `gaokao-chinese-college-exam-1952`).

### Batch 3.m session (2026-05-27) — §1.7.a MM cluster fill start (10 pre-modern empires + religious institutions)

- **10/10 cards landed** in meta-supervisor session 3.m, opening §1.7.a MM cluster fill (11/32 ≈ 34% done; remainder ≈ 21 cards across 4 future sub-sessions). Composition: 6 pre-modern empires (roman-republic-509bce, byzantine-imperial-330, caliphate-abbasid-750, ottoman-millet-1453, mughal-revenue-jagir-1556, qing-imperial-examination-1644) + 4 religious institutions (papal-states-756, jesuit-society-of-jesus-1540, anglican-church-1534, eastern-orthodox-patriarchate-1054). Dispatched as 2 parallel waves (Wave A 6, Wave B 4) via Agent tool with `model: sonnet`. All 10/10 Pydantic round-trip PASS at sub-subagent time. Thematic coherence: pre-1700 MM institutional substrates with natural mutual cross-references (Caliphate→Ottoman millet via Islamic-administrative substrate; Byzantine→Eastern-Orthodox via caesaropapism; Roman-Catholic Counter-Reformation → Jesuit + Papal States + Anglican via 16th-c. Reformation; Roman Republic → Byzantine via late-antique Roman continuation).
- **Lightweight gate PASS** after sweep: cumulative 234/360 cards (65%) pass `validate_card_collection`. **§12.1.6 SWEEP: 4 hard errors caught + swept** (4/19 cross_era entries across new cards = 21% incidence; sharply higher than 3.k 0%, comparable to 3.j Place-cards 20%). Root cause: supervisor's dispatch-prompt era hints incorrectly labeled 3 MM-on-disk targets as DM (`bretton-woods-system-1944` MM; `post-humboldtian-research-university-1810` MM atlas stub MM-31; `us-new-deal-admin-state-1933` MM atlas stub MM-14). Agents trusted the supervisor era-hints over verifying on-disk parent_machine, so 4 of those targets ended up in cross_era_couplings (byzantine→bretton-woods; jesuit→post-humboldtian; mughal→bretton-woods; roman-republic→us-new-deal). All 4 swept via inline `Edit` tool downgrading to intra-era `couplings:` entries (or deleting entirely where redundant with on-disk intra-era equivalents). Pre-declared canonical-sibling-id defense worked for in-batch references (zero id-drift between this session's 10 cards); failure mode this time was the supervisor-side era-labeling, not the agent-side. Cumulative §12.1.6 sweep total across all Phase-1: 6 (Batch 1) + 10 (Batch 2) + 0 (3.a–3.g LM-only) + 0 (3.h) + 0 (3.i) + 3 (3.j) + 0 (3.k) + 0 (3.l) + 4 (3.m) = **23 sweeps total across 234 cards**. Grep sanity PASS: motor + parent_machine set on all 10 new cards.
- **Supervisor-side era-verification lesson**: when constructing dispatch prompts for new sessions, the supervisor MUST `grep -l "^parent_machine: MM" data/01_raw/cards/<target>.yaml` BEFORE labeling any on-disk target as DM/LM in the dispatch-prompt hints. The atlas-stub naming convention (MM-NN prefix used to identify atlas-source) is reliable, but date-suffix conventions (e.g. `-1944` for bretton-woods, `-1933` for new-deal) are NOT reliable era markers — many MM cards have 20th-c. dates (Soviet-Gosplan-1921, US-New-Deal-1933, Bretton-Woods-1944, USSR-Military-Industrial-1930, US-Interstate-Highway-1956) because MM-Day-Dusk extends to ~1970. Plan-completeness v0.2 lesson logged below.
- **v0.2 surfaces (Batch-3.m increment)**: 4 batched-absorption continuations (Substrate.institutional; Commodity-enum; submodel-notes-rejected; PathType-financial) + 1 NEW PATTERN (Motor enum has only `pull`/`push`/`emergence`/`flywheel` — `appropriative` and `productive` are Wave-0 conceptual sub-types not in enum; agents self-corrected to `pull` for MM tribute-extraction-motor cards, consistent with prior session interpretation; v0.2 doc-clarify candidate to map Wave-0 motor sub-types onto enum values) + 1 NEW PATTERN (supervisor-side era-mislabeling in dispatch-prompts as the 3.m §12.1.6 root cause; mitigation = pre-flight `grep -l "^parent_machine:"` check before drafting any cross-era target hint). **0 operationally-blocking gaps**. **0 schema-bump escalations**.
- **Next**: session 3.n = continue §1.7.a MM cluster fill (~10 cards from remaining 21: pick from 2 pre-modern empires + 2 religious institutions + 6 MM-Day industrial firms — e.g. tokugawa-bakuhan-1603, song-paper-money-jiaozi-1023, buddhist-sangha-monastic-500bce, second-temple-judaism-rabbinic-70, us-steel-1901, ge-edison-1892, westinghouse-electric-1886, siemens-halske-1847, krupp-essen-1811, ici-1926).

### Batch 3.l session (2026-05-27) — §1.6.b LM cross-era backfill EDITS

- **3 LM cards edited** (0 new cards) in meta-supervisor session 3.l: `bioregional-rewilding-2020`, `rewilding-project-network-class`, `mutual-aid-network-scale-class`. First session in Phase 1 to dispatch supervisor-driven EDIT tasks (not new-card authoring) to Sonnet sub-subagents (`model: sonnet`). 8 new cross_era_couplings entries added across 3 cards (3 + 3 + 2). All 3/3 Pydantic round-trip PASS at sub-subagent time, first attempt.
- **Edits**: `bioregional-rewilding-2020` 4→7 couplings (added conservation-ngo-1960 adapted_inheritance + three-field-crop-rotation-1000 zombie_dependency + wikipedia-2001 substrate_provision). `rewilding-project-network-class` 4→7 couplings (added national-park-1872 adapted_inheritance + conservation-ngo-1960 adapted_inheritance + arxiv-preprint-infrastructure-1991 substrate_provision). `mutual-aid-network-scale-class` 4→6 couplings (added quaker-society-1648 adapted_inheritance + owenite-cooperatives-1825 adapted_inheritance).
- **Lightweight gate PASS**: cumulative 224/360 cards (62%) pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors** (all 8 new entries LM → MM/DM cross-era valid). No id-drift (all 8 target_ids point to verified on-disk MM/DM cards). Grep sanity PASS: motor=null + parent_machine=LM + class_card=true on all 3 cards preserved exactly.
- **Audit-resolution effect**: **Cross-era coupling audit RESOLVED**. All 3 prior-flagged-<3-on-disk LM cards now have 4 on-disk cross-era couplings. HF6 ≥3-on-disk-cross-era hard criterion met across full corpus. Whole-corpus audit gating Phase-1-close pivots from PARTIAL→PASS for the cross-era criterion (lineage-link still has ~4-5 dangling pointers post-§1.6.a; planned for resolution during §1.7 cluster fill via additional EXTRAP companion cards, or accepted as forward-looking `[STUB-target]` per existing soft-warning rule).
- **v0.2 surfaces (Batch-3.l increment)**: 1 NEW single-card v0.2 candidate from bioregional-rewilding-2020 sub-subagent: **`PathType` enum lacks `financial`** — the conservation-ngo-1960 adapted_inheritance coupling's primary mechanism (donor networks + grant pipelines + Birdlife/WWF endowments) is financially mediated; forced to `semiotic` as closest valid value. Single-card surface (not ≥3 incidence); log to v0.2-surfaces.md for batched absorption, no escalation. **0 operationally-blocking gaps**. **0 schema-bump escalations**.
- **Per-session-supervisor edit-task pattern validated**: edit dispatches with constrained scope (add ≥N entries, preserve all other fields exactly, round-trip) work cleanly via Sonnet sub-subagents. Pattern reusable for any future schema-extension or bulk-correction work that doesn't require new card authoring.
- **Next**: session 3.m = §1.7.a MM cluster fill start (~10 cards; pick from 8 pre-modern empires + 6 religious institutions + 8 MM-Day industrial + 4 stock exchanges + 4 atlas backfill + the deferred `underground-book-trade-france-1750-1789` Darnton companion).

### Batch 3.k session (2026-05-27) — §1.6.a audit-resolution authoring + Encyclopédie scope expansion

- **7/7 cards landed** in meta-supervisor session 3.k: 6 §1.6.a missing-predecessor cards (lineage-link audit resolution) + 1 user-direction scope expansion (Diderot's Encyclopédie). All 7 dispatched as parallel Sonnet sub-subagents via Agent tool (`model: sonnet`). All 7/7 Pydantic round-trip PASS at sub-subagent time.
- **Composition**: §1.6.a — `national-park-1872` (MM, conservation predecessor); `conservation-ngo-1960` (DM-Dawn membership-NGO substrate); `university-platform-bayh-dole-1980` (DM IP-extracting platform-university); `central-bank-digital-EXTRAP` (LM holder-controlled-programmable money; motor=null); `info-substrate-genai-EXTRAP` (LM hybrid human-machine info-production; motor=null); `university-open-knowledge-LM-EXTRAP` (LM open-knowledge-commons; motor=null). Scope expansion (per user direction 2026-05-27): `encyclopedie-diderot-1751` (MM-Day Enlightenment epistemic substrate; Diderot + d'Alembert 1751-1772 as a SYSTEM machine per Darnton 1979 "The Business of Enlightenment"; sits in info_substrate_lineage between print-gutenberg-1450 and newspaper-broadcast-1830).
- **Lightweight gate PASS**: cumulative 224/360 cards (62%) pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors (0/7 = 0% incidence)**. Pre-declared canonical-sibling-ids worked; no id-drift. Grep sanity PASS: all 7 new cards have `motor:` + `parent_machine:` present. LM cards (3 of the 4 LM in §1.6.a) include `motor: null` per §12.1.2; canon_flag includes EXTRAP per §12.1.7; confidence ≤ 0.45.
- **Audit-resolution effects**: §1.6.a-1 (`national-park-1872`) + §1.6.a-2 (`conservation-ngo-1960`) now on-disk → resolves 2 of the 11 dangling successor_of pointers (`bioregional-rewilding-2020` predecessors). §1.6.a-3 (`university-platform-bayh-dole-1980`) on-disk → resolves 1 of the preceded_by-to-EXTRAP dangling pointers. §1.6.a-4/5/6 (LM-EXTRAP cards) on-disk → resolves 4 of the forward-looking preceded_by-to-EXTRAP pointers from on-disk MM/DM cards. **Lineage-link audit dangling-pointer count reduced from 11 → ~4** (full re-audit deferred to next session). §1.6.b remains pending: 3 LM cards still <3-on-disk-cross-era until §1.6.b edits land.
- **v0.2 surfaces (Batch-3.k increment)**: (a) `Substrate.institutional` MISSING continues at scale (used `[social, semiotic, cognitive]` + `[STUB-substrate-enum-gap]` on ALL 7 cards); (b) `Commodity` enum gap continues (~6 throughputs across 7 cards used `commodity: null` + `[STUB]`); (c) **P29 anti-pitfall re-surfaced 4 times** — 4 of 7 sub-subagents initially used `succession_type: substrate_jump` (which is `TransitionPathway` not `SuccessionType`); all 4 self-caught at Pydantic round-trip and fixed to `de_alignment_reconfig` / `adaptation`. Suggests `card-authoring-guide.md` §C P29 reminder is load-bearing — agents read it but the `substrate_jump` framing is so natural that the slip recurs. v0.2 doc-clarify candidate: add a `SuccessionType` enum REJECT list with "do NOT use: substrate_jump (that is TransitionPathway), …".
- **0 operationally-blocking gaps**. **0 schema-bump escalations**.
- **Encyclopédie scope-expansion follow-up**: a sibling card `machine:underground-book-trade-france-1750-1789` (Darnton 1995 "Forbidden Best-Sellers of Pre-Revolutionary France" coverage) was added to `outputs/batch-3-plan.md` §1.7.a MM-Day-Enlightenment-knowledge-substrate sub-block but DEFERRED to a later §1.7.a session.

### Batch 3.j session (2026-05-26) — FINAL Phase-1 dispatch; Batch 3 CLOSED at 217/360

- **5/5 Place cards landed** in meta-supervisor session 3.j, **CLOSING §1.4 Place bucket (5/5 ✓) AND CLOSING Batch 3 (92/92 plan items)**. Composition: **2 MM Places** (antwerp-1500-1568 = Braudel 4th-hub apogee 1500–1568, Bourse 1531 + factor-house clearinghouse + diamond-trade origin, ended Sack-of-Antwerp 1576 + Fall-of-Antwerp 1585; london-1900 = Sassen GlobalCity MM-Day apex 1815–1914 sterling-gold-standard apex, Royal-Navy + JSC + BoE-Gold + Lloyd's + Times-Reuters + Empire admin; spatial_extent=empire) + **2 DM Places** (new-york-city-2000 = Sassen canonical DM apex 1975–2008, FIRE-sector + UN HQ + Madison Avenue + 9/11 inside apogee; silicon-valley-1990 = DM platform-cluster region 1971–2020, Stanford + Sand-Hill + Cisco + Apple + Intel + Google + Saxenian Regional Advantage; place_subtype=region not city per Sassen distinction) + **1 LM Place** (digital-network-place-2020 = Massey non-bounded place-as-flow-bundle + Castells space-of-flows, fediverse + mutual-aid + retrieval-commons, LM-Dawn liminal 2017–2150[EXTRAP]; motor=null per §12.1.2 HF1; 9 cross-era couplings to MM+DM = above HF6 floor by 6). Dispatched as 5 parallel Sonnet sub-subagents via Agent tool (model: sonnet). All 5/5 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 217/360 cards (60%) pass `validate_card_collection`. **§12.1.6 SWEEP: 3 hard errors caught + swept (3/15 cross_era entries across new cards = 20% incidence)** — first non-zero §12.1.6 incidence since Batch 3.c (78%) after 6 consecutive 0% sessions (3.d–3.i). Pattern: Place cards encoding institutional-lineage relations across hub-succession (Antwerp Bourse → Amsterdam Bourse 1531→1602; Antwerp diamond-trade → JSC-mercantile-as-proxy) are structurally vulnerable to same-era-encoded-as-cross-era because the agent reasons "inheritance across centuries feels cross-era" even when both source + target are MM-classed. Plus silicon-valley → joint-stock-company-industrial-1850 where agent assumed JSC-Industrial was MM per dispatch-prompt prose-framing but on-disk is DM. All 3 swept via Python script downgrading to intra-era couplings with preserved kind/strength/confidence/temporal_window. Cumulative §12.1.6 sweep total across all Phase-1: 6 (Batch 1) + 10 (Batch 2) + 0 (3.a–3.g LM-only structurally trivial) + 0 (3.h) + 0 (3.i) + 3 (3.j) = **19 sweeps total across 217 cards**. Zero id-drift this session (pre-declared canonical sibling-ids worked). Grep sanity PASS: all 5 new cards have `is_place: true`, `is_path: false`, `place_subtype` set (global_city × 3 / region × 1 / generic × 1), `local_time_rate` set in [0.1, 10.0] (1.45 / 1.85 / 3.0 / 3.2 / 6.0), non-empty `flows_in` + `flows_out` (§12.1.9 Massey identity-by-touch). LM card digital-network-place-2020: motor=null ✓, parent_machine=LM ✓, class_card=true ✓, ≥3 cross_era_couplings to MM/DM cards on disk (9 total = above HF6 floor by 6).
- **Full Batch-3 close gate** (5-point + whole-corpus audits per brief §4 / batch-3-plan §6): (1) 217/217 Pydantic round-trip PASS. (2) Cross-card validators PASS post-sweep. (3) 5-card manual spot-check PASS — verified motor / parent_machine / is_place / flows / sources blocks; london-1900 has 9 high-quality canonical sources (Sassen + Braudel + Ferguson + Cannadine + Mackinder + Booth + Massey + West + Kindleberger); digital-network-place properly LM-flagged with `[CANON-definition; EXTRAP-2020-metric]` + canonical 51-name state-vars `capture_resistance_index` + `coordination_yield_index`; silicon-valley balanced 49 EXTRAP + 49 CANON mentions; antwerp 13 intra-era + 2 cross-era couplings after sweep; nyc 10 cross-era couplings advisory. (4) Opus-judge spot-check SKIPPED per Batch-2 user-direction precedent (token-budget); deferred to dedicated batch-close invocation via `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md` if user requests. (5) No new operationally-blocking v0.2 gap.
- **Whole-corpus audits** (per brief §"Phase-1-close whole-corpus audits"): (a) **Lineage-link audit PARTIAL** — 11 dangling pointers (2 successor_of in bioregional-rewilding-2020 to MM predecessors not on disk; 9 preceded_by to forward-EXTRAP cards: central-bank-digital-EXTRAP × 2; info-substrate-genai-EXTRAP × 4; university-platform-bayh-dole-1980; university-open-knowledge-LM-EXTRAP × 1 each). All 11 pre-existing Phase-0/Batch-1 carry-forward; NOT introduced this session. 7 identity_lineage_id clusters internally connected. **HARD audit criterion failure** per brief line 58 ("no dangling pointers"). User decision required: relax criterion (treat dangling preceded_by as admissible forward-looking [STUB-target]) OR populate 11 missing forward-EXTRAP cards. (b) **Cross-era coupling audit PARTIAL** — 3 LM cards with <3 on-disk cross-era couplings (bioregional-rewilding-2020 0/4 on-disk; mutual-aid-network-scale-class 2/4; rewilding-project-network-class 1/4). All 3 pre-existing Phase-0/Batch-1 carry-forward. 48/51 LM cards (94%) satisfy HF6 ≥3-cross-era PASS at on-disk-target level. 48 cross-era target_ids missing from collection (admissible [STUB-target] soft warnings).
- **Era distribution**: MM=111 + DM=55 + LM=51 = 217 ✓ (floor 200 cleared with +17 margin). class_card=true: 195; class_card=false (instances): 22. is_place: 7 (venice + amsterdam + 5 new). is_path: 1 (silk-spice-route).
- **v0.2 surfaces (Batch-3.j increment, all batched-absorption or single-card)**: 4 batched-absorption continuations at Place-card scale (Commodity / Substrate.institutional / notes-on-submodels / EmergenceSubtype) + **3 NEW Place-specific v0.2 candidates**: (i) `SpatialExtent.non_bounded` MISSING (digital-network-place; used `continent` proxy); (ii) `GaWCTier.Alpha++` MISSING (london+NYC are empirically apex; enum maxes at `Alpha+`); (iii) `TransitionPathway.collapse` MISSING (antwerp had catastrophic external-collapse via Sack 1576; closest is `de_alignment_re_alignment` which loses violent-external vs endogenous-de-alignment distinction); + 1 documentation pattern (`CrossEraCoupling` §12.2.3 soft cap ≤8 too low for Place cards spanning multiple eras — all 5 cards approached or exceeded; advisory `MachineCardWarning` only) + 1 author-error pattern (era-verification dispatch-prompt patch recommended; the 3 §12.1.6 sweeps share root-cause of dispatch-prompt-text-framing overriding era-tag).
- **0 operationally-blocking gaps**. **0 schema-bump escalations**.
- **§1.4 Place CLOSED (5/5 ✓). Batch 3 CLOSED (92/92 ✓). Phase 1 substantially complete at 217/360 (60%) with floor 200 cleared with +17 margin.**
- **143-card gap surfaced to user via PROGRESS.md USER ESCALATION row** (brief §4 intent ~360 vs composed plan 92 = cumulative 217 not 360). 3 user decisions pending: (a) compose Batch 4 plan, (b) declare Phase 1 substantially complete at 217 + move to Phase 2 (supervisor recommendation), (c) extend Batch 3 with 143-card balance. Plus 2 audit-relaxation decisions (lineage-link 11 dangling + cross-era 3 LM <3-on-disk).
- **Wrapper should NOT relaunch automatically** — meta-supervisor wrapper should detect cumulative ≥217 + Batch 3 plan exhausted and exit pending user decision.

### Batch 3.i session (2026-05-26)

- **10/10 instance cards landed** in meta-supervisor session 3.i, **CLOSING §1.3 instance bucket (20/20 done)**. Composition: **6 DM named instances Wave A** (github-actions-instance-2018, aws-s3-instance-2006, tesla-energy-platform-instance-2015 — DM instance with MM class_parent national-electrical-grid-insull-1882 capturing "Tesla evolved within MM grid substrate but is DM platform-style energy company"; chatgpt-instance-2022, claude-instance-2024, gemini-instance-2023). **4 LM named instances Wave B** (knepp-estate-rewilding-2001 with class_parent rewilding-project-network-class; linux-as-lm-heretic-instance-1991 with class_parent open-source-ecosystem-class — DISTINCT framing from existing DM-classed `linux-open-source-ecosystem-1991`; low-tech-magazine-instance-2007 with class_parent permacomputing-collective-class; mutual-aid-disaster-relief-instance-2017 with class_parent mutual-aid-network-scale-class). Dispatched as 2 sequential parallel waves (Wave A 6 + Wave B 4) via Agent tool (`model: sonnet`). All 10/10 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 212/360 cards (59%) pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors (0/10 = 0% incidence)** — second consecutive mixed-era session (after 3.h) holding at 0% via pre-declared canonical sibling-ids + explicit §12.1.6 reminders + era-discriminated target lists in dispatch prompts. **§12.1.13 lineage temporal-order: 1 hard-fail caught + swept** — `mutual-aid-disaster-relief-instance-2017.yaml` declared `successor_of: [machine:mutual-aid-network-scale-class]` (class card t_active_start=2020 > instance t_active_start=2017 → temporal-order violation). Root cause: agent conflated class-as-lineage-root (which is wrong) with class-membership-via-class_parent_id (which is correct per §B.4). Fixed via Edit: cleared successor_of to `[]`, kept lineage commentary in description (Common Ground 2005 → Occupy Sandy 2012 → MADR 2017; predecessors not on disk so successor_of legitimately empty per §12.1.11 — 5 lineage fields only required when successor_of non-empty). Zero id-drift. Grep sanity PASS: all 10 new cards have motor (flywheel × 5, push × 1, null × 4) + parent_machine (DM × 6, LM × 4) + class_card: false + class_parent_id.
- **Class-parent-id resolution**: all 10 instance cards back-reference EXISTING class cards on disk (github-code-collaboration-2008 DM, aws-cloud-infrastructure-2006 DM, national-electrical-grid-insull-1882 MM-class-for-DM-instance, openai-foundation-model-lab-2015 DM × 2 for ChatGPT+Claude, google-deepmind-ai-lab-2014 DM, rewilding-project-network-class LM, open-source-ecosystem-class LM, permacomputing-collective-class LM, mutual-aid-network-scale-class LM). Zero V2.7 violations.
- **Cross-era coupling density**: DM instances 1-4 cross-era couplings each (instance cards do NOT need ≥3 — HF6 soft is LM-specific). LM instances each declared ≥3 cross-era couplings to on-disk MM/DM cards. tesla-energy-platform-instance-2015 explicitly couples to its MM class parent national-electrical-grid-insull-1882 as cross-era `adapted_inheritance` (cross-era because instance source DM ≠ class parent MM).
- **v0.2 surfaces (Batch-3.i increment, all batched-absorption)**:
  - (a) `Commodity` enum continues to miss DM-platform + LM-instance throughputs (~40 across 10 cards): workflow-runs / actions-marketplace-downloads (github-actions); petabytes-stored / GET-requests-served / data-egress-bytes (aws-s3); MWh-battery-deployed / autobidder-dispatch-events / Powerwall-units (tesla); prompts-processed / tokens-generated / RLHF-feedback-events (chatgpt/claude/gemini); hectares-rewilded / longhorn-cattle / wild-range-beef-tonnes / stork-pairs-bred / safari-visitors (knepp); commits-merged / kernel-releases / GPL-derivatives-published (linux-as-lm); essays-published / solar-kWh-consumed / Patreon-supporters (low-tech; note `Commodity.electricity` used where applicable); meals-distributed / training-circulators / pods-coordinated / care-actions (madr). Workaround `commodity: null` + `[STUB]` throughout. Extends Batch-1+2+3.a/b/c/d/e/f/g/h pattern.
  - (b) `Substrate.institutional` MISSING — applied workaround across all 10 cards via `[social, semiotic, cognitive]` or sibling triples + `[STUB-substrate-enum-gap]` note. Most acute on mutual-aid-disaster-relief (affinity-group chapter substrate is institutional-via-coordination), claude-instance (Anthropic PBC legal form), gemini-instance (Google institutional-distribution moat). Cumulative ≥45 cards across 3.e/f/g/h/i.
  - (c) `notes` / `wave_source` REJECTED on submodels (LandscapePressure/Throughput/Coupling/StateVariable/InstanceRef) confirmed at scale across all 10 cards. Cumulative ≥55 cards 3.b/d/e/f/g/h/i. knepp-estate explicitly surfaced wave_source on Throughput rejected — first cumulative-confirmed surface of that specific field on Throughput.
  - (d) `EmergenceSubtype` enum narrow (2 values); instance-distinctive subtypes (ci-cd-marketplace, object-storage-utility, platform-energy-flywheel, conversational-rlhf-flywheel, safety-research-led-foundation-lab, multimodal-search-integration, estate-naturalistic-grazing, copyleft-commons-defense, solar-web-publication, disaster-pod-federation) all rendered into description string. Cumulative ≥25 cards.
  - (e) `liveness_fluctuation_tolerance` NOT in canonical 51-name state-variable registry (per 3.g surface) — proxied via `self_organized_criticality_proximity` + `coordination_yield_index` + `capture_resistance_index` on low-tech-magazine + mutual-aid-disaster-relief; semantics described in prose. v0.2 candidate confirmed at 3 LM cards now (3.g + 3.i × 2).
  - (f) **NEW (class-as-lineage-root mistake; spec-clarification recommended for v0.2)**: mutual-aid-disaster-relief-instance-2017 used `successor_of: [<class>]` confusing class-membership with lineage-succession. Caught + fixed at gate-time. Sub-subagents may benefit from explicit clarification in card-authoring-guide §B.4 that `class_parent_id` and `successor_of` are DIFFERENT relations (class membership ≠ lineage predecessor; the class is not necessarily older than its instances — knepp 2001 instance of class authored 2020s). v0.2 doc patch + dispatch-prompt template clarification.
  - (g) **NEW (single-card framing-distinct duplicate)**: linux-as-lm-heretic-instance-1991 and pre-existing linux-open-source-ecosystem-1991 share historical anchor but distinct LM-vs-DM framings (the latter is DM-classed, the former is LM-heretic-instance via copyleft-commons-defense reading). Two DIFFERENT machine ids, both valid. Spec-clarification candidate: document explicitly that the same historical phenomenon CAN have multiple Machine cards under distinct era-framings when load-bearing; not a schema gap.
  - (h) **NEW (intentional cross-class-era pattern)**: tesla-energy-platform-instance-2015 (DM instance) ↔ national-electrical-grid-insull-1882 (MM class). Schema §12.1.12 enforces class_parent_id required when class_card=false but does NOT require era-match between instance + class. Pattern: instance evolved within an MM substrate but is structurally DM-platform-era. Documentation surface: this is a load-bearing pattern (also: blackrock-vanguard-passive-asset-manager could re-frame as DM-instance-of-MM-nyse-class). v0.2 spec-clarify in authoring-guide §B.4.
- **0 operationally-blocking gaps** (per brief §7 criterion). **0 schema-bump escalations** to user.
- **Cumulative on main after session 3.i**: 212/360 cards (59%) = 6 Phase-0 + 30 Batch-1 + 89 Batch-2 + 8 Batch-3.a + 10 Batch-3.b + 9 Batch-3.c + 10 Batch-3.d + 10 Batch-3.e + 10 Batch-3.f + 10 Batch-3.g + 10 Batch-3.h + 10 Batch-3.i. **§1.3 instance bucket CLOSED (20/20 ✓)**. **Remaining Batch 3**: §1.4 Place cards (5: antwerp-1500-1568, london-1900, new-york-city-2000, silicon-valley-1990, digital-network-place-2020) → Batch 3 close at 217/360. **Single session 3.j expected to close Batch 3**.
- **Wrapper relaunches for session 3.j** (Places — single session, 5 cards). After 3.j: full Batch-3 close gate (per brief §4 / batch-3-plan §6) including whole-corpus lineage-link audit + cross-era coupling audit + 10-card random review + Opus-judge spot-check. NOTE for 3.j: Place cards require `is_place: true`, non-empty `flows_in` + `flows_out` (§12.1.9), `local_time_rate` ([0.1, 10.0]) set, `place_subtype` set; Path-extra fields MUST be null (§12.1.12-ext). Reference exemplar: `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/data/01_raw/cards/venice-1500-maritime-trade.yaml` + `amsterdam-1650.yaml`.

### Batch 3.h session (2026-05-26)

- **10/10 instance cards landed** in meta-supervisor session 3.h, **OPENING §1.3 instance bucket (10/20 done)**. Composition: **8 MM named instances** (east-india-company-instance-1709 = United Company of Merchants of England Trading to East Indies, post-1709 unification; hudsons-bay-company-1670 = Royal Charter 1670 Rupert's Land monopoly, world's oldest extant JSC; bank-of-amsterdam-1609 = Wisselbank deposit-and-exchange bank, City-of-Amsterdam-guarantee, 1819 liquidation; massachusetts-bay-company-1629 = settler-colonial JSC sub-form, Cambridge Agreement → de facto colonial government; london-times-1785 = "Daily Universal Register" → "The Times" 1788, 1814 Koenig steam-press adoption, Crimean War correspondence template; reuters-1851 = Paul Julius Reuter telegraph wire-service, Calais-Dover cable subscriber, Thomson-Reuters successor; standard-oil-instance-1882 = Trust-form by S.C.T. Dodd, 1892 Ohio dissolution; singer-sewing-machine-co-1851 = proto-mass-production with patent-pool + installment-credit + global-retail) + **2 DM named instances** (facebook-instance-2004 = Harvard 2004 origin → 3B MAUs peak 2023, Meta rebrand 2021; instagram-instance-2010 = Systrom/Krieger iOS-first photo-platform, Facebook acquisition 2012 → 2B MAUs 2024). Dispatched as 2 sequential parallel waves (Wave A 6 + Wave B 4) via Agent tool (`model: sonnet`). All 10/10 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 202/360 cards (56%) pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors (0/10 = 0% incidence)** — re-armed §12.1.6 vigilance held cleanly despite this being a MIXED MM+DM session (the first non-LM-only session since 3.c which saw 78% incidence). Dispatch-prompt §B.3.1 worked-example contrast (sublimation-coupling vs successor-of) plus explicit canonical sibling-id pre-declaration carried §12.1.6 cleanliness through 8 MM-instance + 2 DM-instance authoring. Zero id-drift (canonical sibling-id pre-declaration for JSC instances + meta-platform instances + central-bank class kept all class_parent_id and cross-references on-disk-canonical). Grep sanity PASS: all 10 new cards have `motor` (flywheel/pull) + `parent_machine` (MM or DM) + `class_card: false` + `class_parent_id: <on-disk-class-id>`.
- **Class-parent-id resolution**: all 10 instance cards back-reference EXISTING class cards on disk (joint-stock-company-mercantile-1602 × 3 for east-india, hudsons-bay, massachusetts-bay; central-bank-wisselbank-merchant-1609; info-substrate-newspaper-broadcast-1830; wire-service-journalism-ap-reuters-1846; standard-oil-1870; ford-motor-system-1908 for singer-sewing proto-form; meta-social-media-platform-2004 × 2 for facebook + instagram). Zero V2.7 violations (`class_card=false ⟹ class_parent_id` enforced).
- **v0.2 surfaces (Batch-3.h increment, all batched-absorption)**:
  - (a) `Commodity` enum continues to miss MM-instance + DM-instance throughputs (~30 across 10 cards): opium-chests / sepoys-recruited (east-india); beaver-pelts / pemmican / country-produce (hudsons-bay); bank-guilders / agio / deposit-balances (bank-of-amsterdam); codfish / lumber / freeman-status-grants / settlers-transported (massachusetts-bay); newspaper-issues / stamp-duty-revenue (london-times); news-dispatches-transmitted / telegram-words / financial-quotations (reuters); kerosene / lubricants / paraffin-wax (standard-oil; petroleum aggregate used for crude only); sewing-machines-produced / installment-contracts-issued (singer-sewing); MAUs / ad-impressions-served / user-data-records (facebook + instagram). `commodity: null` + `[STUB]` throughout. Extends Batch-1+2+3.a/b/c/d/e/f/g pattern.
  - (b) `Substrate.institutional` MISSING surfaced on multiple MM-instance cards (chartered-monopoly / quasi-state-frontier / settler-government / press-of-record substrate types). Triple-substrate workaround applied: `[social, semiotic, cognitive]` or `[corporeal, social, semiotic]` + `[STUB-substrate-enum-gap]`. Cumulative ≥35 cards across 3.e/f/g/h. v0.2 candidate STRONGLY CONFIRMED.
  - (c) `notes` / `wave_source` REJECTED on submodels confirmed at scale across all 10 instance cards (cumulative ≥45 cards). Absorbed into Machine.description or YAML comments.
  - (d) `EmergenceSubtype` enum narrow (only 2 values); instance-distinctive subtypes (chartered-monopoly, quasi-state-frontier, settler-government, press-of-record, trust-form-combination, patent-pool-with-installment-credit, algorithmic-feed-platform, visual-first-influencer-economy) all rendered into description string. Cumulative ≥15 cards.
  - (e) **NEW (single-card)**: `machine_lifespan ≥25` floor pressure on `standard-oil-instance-1882` (Standard Oil Trust ran 1882-92 = exactly 10 years). Set to schema-minimum 25 with `[STUB-schema-floor-gap]` note. Recurrence of Batch-2 French-Revolutionary + Batch-3.a US-Railway-Land-Grants + Batch-3.c Socialist-International pattern; v0.2 candidate confirmed at scale.
  - (f) **NEW (documentation surface)**: `facebook-instance-2004` has TWO `cross_era_couplings` entries on the SAME `target_id` (`machine:info-substrate-newspaper-broadcast-1830` — once as `sublimation_coupling` for passive OPP displacement, once as `parasitic_extraction` for deliberate content extraction). Schema does not reject multi-coupling on same target; cross-card validator does not conflate. Spec-clarification needed in v0.2: document that intentional multi-coupling pairs on the same target are admissible when distinct coupling-kinds capture distinct mechanisms.
  - (g) **NEW (carry-forward [STUB-target])**: `reuters-1851` declares `machine:bloomberg-financial-data-1981` as cross-era `substrate_provision` target; Bloomberg card not yet on disk. Added 1 new `[STUB-target]` missing-reference soft warning to the ~46 carry-forward total (now ~47). Admissible per Batch-1+2+3 pattern; if Bloomberg DM card lands later, the soft warning auto-resolves.
- **Cross-era coupling density (new instance cards)**: instance cards do NOT need ≥3 cross-era (HF6 soft is LM-specific). 8 MM instances declared 0-1 cross-era couplings (mostly intra-MM legacy); 2 DM instances declared 2-3 cross-era couplings each (Facebook → MM-newspaper + MM-grid + LM-fediverse; Instagram → MM-newspaper + MM-grid + LM-fediverse + LM-cooperative-platform). Soft warnings unchanged for the 3 pre-existing LM cards (bioregional-rewilding-2020, mutual-aid-network-scale-class, rewilding-project-network-class) with <3 cross-era — Phase-0 + Batch-1 origins; not introduced this session.
- **0 operationally-blocking gaps** (per brief §7 criterion). **0 schema-bump escalations**.
- **Cumulative on main after session 3.h**: 202/360 cards (56%) = 6 Phase-0 + 30 Batch-1 + 89 Batch-2 + 8 Batch-3.a + 10 Batch-3.b + 9 Batch-3.c + 10 Batch-3.d + 10 Batch-3.e + 10 Batch-3.f + 10 Batch-3.g + 10 Batch-3.h. **§1.3 instance progress 10/20** (MM instances 8/8 ✓; DM instances 2/8; LM instances 0/4). **Floor 200 cleared with margin (+2)**. **Remaining Batch 3**: §1.3 instances (10 cards = 6 DM + 4 LM) → §1.4 Places (5 cards) → Batch 3 close at ~217/360. Wrapper relaunches for session 3.i (continuing §1.3: DM instances #11-16 next: github-actions-instance-2018, aws-s3-instance-2006, tesla-energy-platform-instance-2015, chatgpt-instance-2022, claude-instance-2024, gemini-instance-2023).

### Batch 3.g session (2026-05-26)

- **10/10 LM cards landed** in meta-supervisor session 3.g, **CLOSING §1.2 LM-Dawn extrap bucket (40/40 done)**. Composition: **5 Wave-0 LM mechanism cards** (§1.2(d) items #31–35) — liveness-fluctuation-tolerance-class (Taleb-Antifragile / Wave-0 LM signature; Wikipedia rollback-resume, distributed-grid black-start, Indigenous fire-management; primary state-var `liveness_fluctuation_tolerance` not in 51-name registry → workaround via `coordination_yield_index`/`self_organized_criticality_proximity` proxies + description prose); new-nature-density-collective-class (Wave-0 "moss/mussel" reclamation; High Line NYC / Cheonggyecheon Seoul / urban-rewilding networks; substrate `[animate, corporeal, social]` triple); pluralism-substrate-infrastructure-class (DISTINCT from sibling pluralism-substrate-coordination-class — INFRASTRUCTURE form via Ostrom polycentric stacks; ActivityPub/Matrix/XMPP, IPv4+IPv6 dual-stack, LETS+JAK+WIR triple-currency); gramsci-gap-bridging-collective-class (Gramsci interregnum / Wright Real Utopias / Stiegler PCC; Platform Cooperativism Consortium, Doughnut Economics Action Lab, Transitions Initiative ~1500 communities); dawn-machine-substrate-knowledge-class (LM-Dawn epistemic substrate; Prime Radiant itself as meta-instance; Long Now Foundation, Santa Fe Institute, Edge.org, Resilience Alliance). **5 task-taxonomy cards** (§1.2(e) items #36–40) — cross-era-prediction-collective-class (task (a); Prime Radiant + Metaculus + Foresight Institute + RAND Pardee; pearl_rung=counterfactual); transition-foresight-network-class (task (b); Dator four-archetypes practice as distributed network; WFSF, APF, IFTF, Singapore CSF, NESTA); edit-language-collective-class (task (c); Prime Radiant primitive-grammar emitters + Wikipedia editors + Rust RFC team + IETF schema-design); retrieval-knowledge-commons-class (task (d); Internet Archive, Wikidata, Sci-Hub, Common Crawl, Zenodo, Prime Radiant retrieval layer); mutual-aid-protocol-extension-class (extension of mutual-aid-network-scale-class; Big Door Brigade protocol templates, Open Source Care Network, MEND Project ~40 communities). Dispatched as 2 parallel waves (Wave A 6 + Wave B 4) via Agent tool (`model: sonnet`). All 10/10 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 192/360 cards pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors** (0/10 = 0% incidence; matches sessions 3.d/3.e/3.f LM-only structural cleanliness — 4 consecutive LM-only sessions at 0%). 1 id-drift caught + fixed: transition-foresight-network-class used `machine:imf-world-bank-bretton-woods-1944` (on-disk canonical is `machine:world-bank-imf-complex-1944`); corrected via Edit. Grep sanity PASS: all 10 new cards have `motor: null`, `parent_machine: LM`, `class_card: true`. Soft warnings unchanged (~46 carry-forward [STUB-target] missing-reference; 3 pre-existing LM-<3-on-disk-cross-era for bioregional-rewilding-2020 / mutual-aid-network-scale-class / rewilding-project-network-class — Phase-0 + Batch-1 origins, not introduced this session).
- **Cross-era coupling density (new LM cards)**: each card declared ≥3 cross-era couplings to on-disk MM/DM cards (5–7 typical per card; 50+ total cross-era new). All target_ids resolve to MM/DM cards on disk after the single id-drift fix.
- **v0.2 surfaces (Batch-3.g increment, all batched-absorption)**:
  - (a) `Commodity` enum continues to miss ~40 LM-distinctive throughputs across all 10 cards (perturbation-events, reconfiguration-capacity, biotic-density-units, green-roofs-installed, mycelium-bricks-produced, parallel-stacks-deployed, jurisdiction-arbitrage-events, plural-currency-volume, members-mobilized, communities-bridged, transition-events-organized, real-utopia-experiments, platform-coops-launched, civilizational-frames-published, era-aware-coordination-protocols, machine-cards-authored, predictions-issued, brier-scores-tracked, era-scenarios-published, scenarios-published, foresight-workshops-facilitated, dator-archetype-distributions, brier-calibrated-forecasts, edits-proposed, primitive-tokens-emitted, RFC-comments, proposals-validated, indexed-documents, queries-served, embeddings-computed, commons-curators-active, papers-indexed, protocols-published, federation-events, care-actions-coordinated, capability-discoveries, mutual-aid-pods-onboarded). Workaround `commodity: null` + `[STUB]` throughout. Extends Batch-1+2+3.a/b/c/d/e/f pattern.
  - (b) `pace_layer` scalar-vs-list confirmed at scale across 5+ cards this session (community-land-trust pattern persists into pluralism-substrate-infrastructure-class needing infrastructure+governance; new-nature-density needing nature+infrastructure; retrieval-knowledge-commons needing infrastructure+culture). Cumulative ≥20+ LM cards across 3.d/e/f/g. v0.2 candidate `pace_layers: list[PaceLayer]` field strongly load-bearing.
  - (c) `notes`/`wave_source` rejected on submodels confirmed at scale across all 10 cards.
  - (d) `Substrate.institutional` MISSING — applied workaround on all 10 cards via `[social, semiotic, cognitive]` or sibling triples (`[corporeal, semiotic, cognitive]` for pluralism-substrate-infrastructure; `[animate, corporeal, social]` for new-nature-density) + `[STUB-substrate-enum-gap]` note. Cumulative ≥25 cards across 3.e/f/g.
  - (e) `Substrate.animate` NOT `biotic` clarification from 3.f folded into all dispatch prompts; only new-nature-density-collective-class triggered animate-substrate use case this session, and used it correctly first-pass (no round-trip-repair needed). Dispatch-prompt patch effective.
  - (f) `InstanceRef.instance_id` (NOT `id`) clarification from 3.f folded into dispatch prompts; all 10 cards used `instance_id` correctly first-pass. Dispatch-prompt patch effective.
  - (g) **NEW (single-card v0.2)**: `liveness_fluctuation_tolerance` MISSING from canonical 51-name state-variable registry — surfaced on liveness-fluctuation-tolerance-class. Workaround: use closest registered proxies (`coordination_yield_index`, `self_organized_criticality_proximity`, `capture_resistance_index`, `divergence_index`, `liveness_temporal_coupling`) + describe `liveness_fluctuation_tolerance` semantics in description prose. v0.2 candidate: extend registry to 52 names.
  - (h) **NEW (cumulative)**: `pearl_rung: counterfactual` USE-CASE confirmed for cross-era-prediction-collective-class + transition-foresight-network-class (scenario archetypes ARE counterfactual reasoning). Not a schema gap — `counterfactual` IS valid (3 of 3 enum values); just noting that LM cross-era-prediction / foresight cards canonically use it.
  - (i) **Continuation of dispatch-prompt-confusion surface**: `EmergenceSubtype` enum has only 2 values (`crowdsourced`, `meritocratic_hierarchy`); LM-distinctive subtypes (`fluctuation_tolerance_pattern`, `polycentric_protocol_stack`, `interregnum_bridging`, `era_reflexive_knowledge`, `cross_era_structural_prediction_practice`, `dator_four_archetype_practice`, `edit_grammar_practice`, `commons_retrieval_governance`, `mutual_aid_protocol_extension`) all rendered into `description` string. Cumulative ≥10 cards. v0.2 candidate to expand enum.
- **0 operationally-blocking gaps** (per brief §7 criterion). **0 schema-bump escalations**.
- **Cumulative on main after session 3.g**: 192/360 cards (53%) = 6 Phase-0 + 30 Batch-1 + 89 Batch-2 + 8 Batch-3.a + 10 Batch-3.b + 9 Batch-3.c + 10 Batch-3.d + 10 Batch-3.e + 10 Batch-3.f + 10 Batch-3.g. **§1.2 LM-Dawn extrap CLOSED (40/40 ✓)** = heretic-finder 3/3 ✓; bug→feature inverter 12/12 ✓; adjacency-lift 10/10 ✓; Wave-0 mechanism 10/10 ✓; task-taxonomy 5/5 ✓. **Remaining Batch 3**: §1.3 instances (20 cards) → §1.4 Places (5 cards) → Batch 3 close at 217/360. Wrapper relaunches for session 3.h (opening §1.3 instance cards).

### Batch 3.f session (2026-05-25)

- **10/10 LM cards landed** in meta-supervisor session 3.f, advancing §1.2 LM-Dawn extrap (30/40 done). **§1.2(c) finishing — 5 adjacency-lift cards** (items 21–25): cooperative-platform-class (Hidalgo lift from uber+owenite+medieval-guilds → worker-owned platform coop; Stocksy ~1000 owners / Drivers Cooperative NYC ~3000 / Up&Go / Eva Quebec / Resonate); public-interest-tech-collective-class (lift aws+github+us-new-deal → civic-tech-as-public-good; Code for America ~1500 fellows / 18F / GDS UK ~800 / Mozilla PIT); water-stewardship-watershed-class (lift freshwater-sanitation+ipcc+sewers → bioregional water-LM; Wabanaki Reach / Mary River Catchment / Sognefjord / Yarra Riverkeeper); open-hardware-fab-collective-class (lift foxconn+github+ford → FOSH local manufacturing; Open Source Ecology / RepRap ~50K printers / Precious Plastic ~1000 setups / FabLab network ~1750 / Wikifactory); seed-saving-network-class (lift three-field+industrial-patent+amazon → agricultural-commons; Seed Savers Exchange ~13K varieties / Navdanya ~150 banks / OSSI ~600 pledges / Native Seeds/SEARCH / Heritage Seed Library). **§1.2(d) opening — 5 Wave-0 LM mechanism cards** (items 26–30): self-organized-criticality-flow-class (Wave-0 SOC signature; Bak-Tang-Wiesenfeld 1987; Wikipedia edit-storms / Linux commit-cascades / Twitter trending / Polymarket / Beggs-Plenz neural-avalanches); rewilding-fraction-state-monitor-class (Wave-0 DM→LM Mechanism 4 `rewilding_fraction` state-var; Half-Earth / 30x30 CBD COP15 / IPBES 2019 / Rewilding Europe ~30 landscapes / ICCA ~1300); liveness-temporal-coupling-collective-class (Wave-0 LM signature `liveness_temporal_coupling`; Wikipedia recent-changes / Twitch ~7M streamers / OpenStreetMap disaster-response / Replit-multiplayer); argument-of-progress-public-class (Wave-0 MM Fiat-Progress substitute, PUBLIC RITUAL form distinct from on-disk collective form; Ireland Citizens' Assemblies 2016-23 / Climate Assembly UK 2020 / Convention Citoyenne Climat / Iceland constitutional-crowdsourcing / Wikipedia talk / Polis vTaiwan); capture-resistance-index-coordination-class (Wave-0 LM state-var `capture_resistance_index` operational COORDINATION form distinct from on-disk protocol-PRINCIPLE form; Transparency-International CPI ~180 countries / Open Government Partnership ~75 / Internet Health Report Mozilla / RWB Press Freedom Index ~180 / Article 19). Dispatched as 2 parallel waves (Wave A 6 + Wave B 4) via Agent tool (`model: sonnet`). All 10/10 Pydantic round-trip PASS at sub-subagent time.
- **Lightweight gate PASS**: cumulative 182/360 cards pass `validate_card_collection`. **§12.1.6 SWEEP: ZERO hard errors** (0/10 = 0% incidence; matches sessions 3.d + 3.e LM-only structural cleanliness). Grep sanity PASS: all 10 new cards have `motor: null` + `parent_machine: LM`. Soft warnings unchanged (~46 carry-forward [STUB-target] missing-reference; 3 pre-existing LM-<3-on-disk-cross-era for bioregional-rewilding-2020 / mutual-aid-network-scale-class / rewilding-project-network-class — Phase-0 + Batch-1 origins, not introduced this session).
- **Cross-era coupling density (new LM cards)**: each card declared ≥3 cross_era_couplings (5+ typical) resolving to on-disk MM/DM cards. Adjacency-lift cards average 5/card; Wave-0 mechanism cards average 5/card. Some intra-LM relations correctly placed in `couplings` (rewilding-fraction-monitor → rewilding-project-network-class; argument-of-progress-public → argument-of-progress-collective-class; capture-resistance-index → capture-resistance-protocol-class).
- **v0.2 surfaces (Batch-3.f increment, all batched-absorption)**:
  - (a) `Commodity` enum continues to miss ~40 LM-distinctive throughputs across all 10 cards (rides-shared, patronage-refunds, apps-deployed, fellows-placed, hectares-rewilded, fish-runs-monitored, devices-replicated, fablab-hours, varieties-cataloged, OSSI-pledges, deliberation-hours, citizens-deliberated, cascade-events, criticality-distance, transparency-scores, decentralization-metrics, live-attention-hours, simultaneous-participants, etc.). Workaround `commodity: null` + `[STUB]` throughout. Extends Batch-1+2+3.a+3.b+3.c+3.d+3.e pattern.
  - (b) `pace_layer` scalar-vs-list confirmed on multiple cards this session (water-stewardship nature+infrastructure; cooperative-platform commerce+governance; open-hardware-fab infrastructure+commerce; rewilding-fraction-monitor nature+governance; liveness-temporal-coupling culture+governance). v0.2 candidate strongly confirmed at scale: `pace_layers: list[PaceLayer]`.
  - (c) `notes`/`wave_source` rejected on submodels confirmed at scale across all 10 cards.
  - (d) `Substrate.institutional` MISSING — applied workaround `[social, semiotic, cognitive]` (or sibling triples) + `[STUB-substrate-enum-gap]` on all 10 cards.
  - (e) **NEW (dispatch-prompt-confusion surface)**: `Substrate.biotic` is NOT a valid enum value (canonical is `animate` for living-organism substrate). Distinct from `delanda_flow.biotic` which IS valid. Surfaced when 6 cards mentioned ecological/biological substrate; sub-subagents correctly resolved to `animate` during round-trip. **Recommendation**: future dispatch prompts should explicitly say "`Substrate.animate` for living-organism (NOT `biotic` — that's a delanda_flow value)".
  - (f) **NEW (spec-clarification)**: `InstanceRef` field name is `instance_id`, NOT `id` — sub-subagents repeatedly mistake this (seed-saving + several others); round-trip catches + repairs. Authoring-guide §B.4 reinforcement recommended in v0.2.
  - (g) **NEW (single-card)**: `PolityScope` enum lacks `global`; canonical `planetary` (surfaced on argument-of-progress-public; corrected during round-trip).
  - (h) **NEW (cumulative pattern)**: `EmergenceSubtype` enum has only 2 values (`crowdsourced`, `meritocratic_hierarchy`); LM-distinctive subtypes (`self_organized_criticality`, `meritocratic_aggregation`, `sortition_assembly`, `wiki_procedure`, etc.) missing. Surfaced on self-organized-criticality + capture-resistance-index + argument-of-progress-public. v0.2 candidate to expand enum.
- **0 operationally-blocking gaps** (per brief §7 criterion). **0 schema-bump escalations**.
- **Cumulative on main after session 3.f**: 182/360 cards (51%) = 6 Phase-0 + 30 Batch-1 + 89 Batch-2 + 8 Batch-3.a + 10 Batch-3.b + 9 Batch-3.c + 10 Batch-3.d + 10 Batch-3.e + 10 Batch-3.f. **§1.2 LM-Dawn extrap progress 30/40** (heretic-finder 3/3 ✓; bug→feature inverter 12/12 ✓; adjacency-lift 10/10 ✓; Wave-0 mechanism 5/10; task-taxonomy 0/5). Wrapper relaunches for session 3.g (continuing §1.2: Wave-0 LM mechanism #31-35 next).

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
