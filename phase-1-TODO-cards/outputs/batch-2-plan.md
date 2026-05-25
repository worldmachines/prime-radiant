# Phase 1 — Batch 2 plan (~120 cards, post-pilot)

**Author**: Phase 1 supervisor (2026-05-25)
**Spec**: `phase-1-TODO-cards/brief.md` §4 (Batch 2 = "Bulk middle" ~120 cards) + §5 (per-batch protocol) + Batch-1 v0.2 learnings.
**Position**: ENTERED 2026-05-25 after Batch-1 close (commit `8c5de44`). Cumulative on main: 36/360.
**Cumulative target after Batch 2**: ~152/360.

---

## 1. Composition (116 cards; ≈ ~120 per brief; absolute floor 100)

### 1.1 Remaining MM atlas stubs (29 cards)

Brief enumerates MM-02 / 03 / 05–08 / 11 / 13 / 15–40 minus the 8 Batch-1 cards. **2 deduplications**: MM-16 `bank-of-england-post-1844` is duplicated by Batch-1 lineage card `central-bank-boe-gold-1844`; MM-25 `mass-conscript-army` is duplicated by Batch-1 lineage card `military-conscript-levee-1793` (the canonical instance of the class). Skipping both.

| Source | Card id | Cluster |
|---|---|---|
| MM-02 | `machine:east-india-company-1600` | A British Empire |
| MM-03 | `machine:indian-colonial-railway-state-1853` | A |
| MM-05 | `machine:bismarckian-welfare-apparatus-1883` | B German |
| MM-06 | `machine:german-chemical-industry-1865` | B |
| MM-07 | `machine:krupp-armaments-1811` | B |
| MM-08 | `machine:manchester-cotton-mill-complex-1780` | B |
| MM-11 | `machine:general-motors-sloan-org-1920` | C US Industrial |
| MM-13 | `machine:soviet-gosplan-1921` | D Soviet+ND |
| MM-15 | `machine:ussr-military-industrial-complex-1930` | D |
| MM-17 | `machine:federal-reserve-system-1913` | E Financial |
| MM-18 | `machine:gold-standard-system-1870` | E |
| MM-19 | `machine:bretton-woods-system-1944` | E |
| MM-20 | `machine:world-bank-imf-complex-1944` | E |
| MM-21 | `machine:nyse-market-maker-1792` | E |
| MM-23 | `machine:us-interstate-highway-system-1956` | F Logistics |
| MM-24 | `machine:sears-roebuck-mail-order-1886` | F |
| MM-26 | `machine:us-interstate-era-trucking-1935` | F |
| MM-28 | `machine:national-gas-pipeline-network-1920s` | F |
| MM-29 | `machine:freshwater-sanitation-municipal-1840s` | F |
| MM-30 | `machine:urban-streetcar-systems-1888` | F |
| MM-32 | `machine:broadcast-media-bbc-rca-1922` | G Info |
| MM-33 | `machine:wire-service-journalism-ap-reuters-1846` | G |
| MM-34 | `machine:industrial-era-patent-system-1790` | G |
| MM-35 | `machine:encyclopaedia-britannica-1768` | G |
| MM-36 | `machine:meiji-japanese-state-1868` | G Non-Western |
| MM-37 | `machine:qing-republican-modernization-1861` | G |
| MM-38 | `machine:ottoman-tanzimat-1839` | G |
| MM-39 | `machine:japanese-zaibatsu-1880` | G |
| MM-40 | `machine:electronics-assembly-system-1966` | G |

### 1.2 Remaining DM atlas stubs (31 cards)

| Source | Card id | Cluster |
|---|---|---|
| DM-02 | `machine:google-search-advertising-1998` | H Platforms |
| DM-03 | `machine:apple-device-services-complex-1984` | H |
| DM-05 | `machine:bytedance-tiktok-algorithm-2012` | H |
| DM-06 | `machine:tencent-superapp-platform-1998` | H |
| DM-07 | `machine:alibaba-commerce-ecosystem-1999` | H |
| DM-08 | `machine:walmart-logistics-complex-1962` | H |
| DM-10 | `machine:airbnb-peer-marketplace-2008` | H |
| DM-12 | `machine:microsoft-azure-cloud-2010` | I Cloud/Fin |
| DM-13 | `machine:cloudflare-internet-middleware-2010` | I |
| DM-14 | `machine:tsmc-advanced-semiconductor-foundry-1987` | I |
| DM-15 | `machine:asml-euv-lithography-monopoly-2019` | I |
| DM-16 | `machine:smic-china-semiconductor-foundry-2000` | I |
| DM-17 | `machine:foxconn-global-assembly-platform-1988` | I |
| DM-18 | `machine:visa-mastercard-payment-rails` | I |
| DM-19 | `machine:swift-network-1973` | I |
| DM-20 | `machine:federal-reserve-qe-2008` | I |
| DM-21 | `machine:blackrock-vanguard-passive-asset-manager` | I |
| DM-22 | `machine:stablecoin-issuer-class` | I |
| DM-23 | `machine:jpmorgan-chase-fortress-balance-sheet-2000` | I |
| DM-26 | `machine:stack-overflow-developer-knowledge-2008` | J Knowledge |
| DM-27 | `machine:arxiv-preprint-infrastructure-1991` | J |
| DM-28 | `machine:youtube-video-platform-2005` | J |
| DM-29 | `machine:x-twitter-public-discourse-2006` | J |
| DM-32 | `machine:ipcc-climate-science-machine-1988` | J |
| DM-33 | `machine:eu-gdpr-regulatory-apparatus-2018` | J |
| DM-34 | `machine:climate-cop-coordination-system-1995` | J |
| DM-35 | `machine:brics-informal-coordination-2009` | J |
| DM-37 | `machine:google-deepmind-ai-lab-2014` | J |
| DM-38 | `machine:chinese-ai-labs-collective-2023` | J |
| DM-39 | `machine:belt-road-infrastructure-initiative-2013` | J |
| DM-40 | `machine:mrna-vaccine-platform-consortium-2020` | J |

### 1.3 6 lineage-chain extension cards (close 5 canonical chains)

Per brief §4 listing. Sequential dispatch within each chain (predecessor must land before successor sets `successor_of`).

| Card id | Chain | Role | Dependencies |
|---|---|---|---|
| `machine:central-bank-fiat-post-nixon-1971` | CentralBank | Successor of BoE-Gold-1844 (on disk Batch-1) | identity_lineage_id=`central-bank-lineage-cluster-1609` |
| `machine:military-mercantile-1300` | Military | Anchor (predecessor of Standing-Louis-XIV-1660 on disk Batch-1) | id=`military-lineage-cluster-1300` |
| `machine:military-drone-and-cyber-2000` | Military | DM-era successor of Conscript-Levée-1793 on disk Batch-1; **parent_machine=DM** | id=`military-lineage-cluster-1300` |
| `machine:info-substrate-scribal-pre-1450` | InfoSubstrate | Anchor (predecessor of Print-Gutenberg-1450 on disk Batch-1) | id=`info-substrate-lineage-cluster-pre1450` |
| `machine:info-substrate-social-platform-1995` | InfoSubstrate | DM-era successor of Newspaper-Broadcast-1830 on disk Batch-1; **parent_machine=DM** | id=`info-substrate-lineage-cluster-pre1450` |
| `machine:university-medieval-bologna-1088` | University | Anchor (predecessor of Post-Humboldtian-1810 on disk Batch-1 MM-31) | id=`university-lineage-cluster-1088` |

**Three lineage cards above (Drone-Cyber-2000, Social-Platform-1995, Fed-Fiat-1971) are MM→DM era-spanning successors** — they set `parent_machine=DM` and the lineage relation crosses eras. Per Wave-6 substitution-lineage rule, this is `succession_type=substitution` (substrate replacement is the canonical trigger). Such lineages span MM and DM eras yet remain in one `identity_lineage_id` cluster — the `successor_of` relation alone carries the chain; the `cross_era_couplings` block of the successor cards is for OTHER cross-era machines, not the chain predecessor (the lineage chain is captured by `successor_of` + `identity_lineage_id` exclusively per §12.1.11).

### 1.4 50 hand-curated MM-Dawn / MM-Day cards

Hand-curated by supervisor — `seeds/mm_dawn_day.txt` is empty (Batch-1 prep deferred per `MVP_PLAN.md` §6 wait-window). Selection criteria: load-bearing MM machines not in the atlas, classes-first, range MM-Dawn (1450–1750) to MM-Day-late (1750–2000).

**Political / state-formation (10)**:
1. `machine:westphalian-nation-state-1648`
2. `machine:dutch-republic-1581`
3. `machine:spanish-empire-1492`
4. `machine:holy-roman-empire-habsburg-1438`
5. `machine:roman-catholic-church-tridentine-1545`
6. `machine:french-revolutionary-state-1789`
7. `machine:napoleonic-code-1804`
8. `machine:congress-of-vienna-1815`
9. `machine:treaty-of-tordesillas-1494`
10. `machine:us-constitutional-convention-1787`

**Economic / commercial (10)**:
11. `machine:mercantilist-trade-policy-1664`
12. `machine:medieval-guilds-european-1100`
13. `machine:hanseatic-league-1356`
14. `machine:italian-city-state-banking-medici-1397`
15. `machine:bills-of-exchange-1300s`
16. `machine:double-entry-bookkeeping-1494`
17. `machine:amsterdam-bourse-1602`
18. `machine:cadastral-system-norman-1086`
19. `machine:manorial-system-carolingian-800`
20. `machine:three-field-crop-rotation-1000`

**Infrastructure / engineering (10)**:
21. `machine:royal-navy-british-1660`
22. `machine:suez-canal-1869`
23. `machine:panama-canal-1914`
24. `machine:trans-siberian-railway-1916`
25. `machine:us-railway-land-grants-1862`
26. `machine:us-postal-service-1775`
27. `machine:royal-mail-1660`
28. `machine:sewers-bazalgette-london-1859`
29. `machine:vaccination-compulsory-1853`
30. `machine:municipal-public-health-act-1848`

**Scientific / knowledge (10)**:
31. `machine:scientific-method-baconian-1620`
32. `machine:royal-society-1660`
33. `machine:french-academy-of-sciences-1666`
34. `machine:newtonian-mechanics-1687`
35. `machine:linnaean-taxonomy-1735`
36. `machine:periodic-table-mendeleev-1869`
37. `machine:statistical-public-health-farr-1840`
38. `machine:linnean-society-1788`
39. `machine:royal-geographic-society-1830`
40. `machine:smithsonian-institution-1846`

**Social / movement / religion (10)**:
41. `machine:lutheran-reformation-1517`
42. `machine:calvinist-geneva-1541`
43. `machine:quaker-society-1648`
44. `machine:methodism-wesleyan-1738`
45. `machine:owenite-cooperatives-1825`
46. `machine:socialist-international-second-1889`
47. `machine:pan-american-union-1890`
48. `machine:inquisition-spanish-1478`
49. `machine:income-tax-16th-amendment-1913`
50. `machine:underwood-tariff-1913`

### 1.5 Total

29 MM atlas + 31 DM atlas + 6 lineage + 50 hand-curated = **116 cards** (within the ~120 brief target; floor 100).

---

## 2. Batch-1 learnings integrated (card-authoring-guide.md §B.3 patch)

Two cross-card validator violations dominated Batch-1's gate-time sweep. Every Batch-2 dispatch prompt MUST flag these explicitly:

### 2.1 Lineage-relation classification (§12.1.6 fix)

If two cards share `parent_machine` (same era), their relation goes in `couplings` (intra-era), NOT `cross_era_couplings`. This includes:
- **lineage-chain successor / predecessor** relations within shared `identity_lineage_id` (e.g., JSC-Mercantile → JSC-Industrial — same MM era)
- **class → instance** relations when both cards are same era (e.g., rewilding-class LM → bioregional-2020 LM)
- **same-cluster `precedes` / `successor_of`** relations within one era

Cross-era couplings are ONLY for relations where `source.parent_machine ≠ target.parent_machine`. The cross-card validator (`validators.py _validate_cross_era_targets`) enforces this as a HARD error.

### 2.2 Pre-declared canonical card-ids (id-drift fix)

Every dispatch prompt embeds the **full canonical id list of all Batch-2 cards** so parallel-dispatched agents reference siblings with consistent ids. The Batch-1 sweep caught 5 id-drifts because agents guessed sibling ids while authoring in parallel.

### 2.3 emergence_subtype field-on-Machine v0.2 gap

The `EmergenceSubtype` enum exists (`schema.py` L386) but is NOT a field on Machine. For Batch 2: when authoring a card with motor=emergence (Linux, Wikipedia-class, GitHub, ICANN, etc.), store the subtype in `description` text per Batch-1 workaround pattern. Defer schema patch to v0.2.

### 2.4 Commodity enum gaps

Continue the Batch-1 workaround: `commodity: null` + `[STUB]` note in `sources.notes` when no Smil-enum value fits. Particularly: human-labour/manpower; byproducts/CO2/pollution; petroleum sub-types; financial-instrument sub-types; non-Smil commodities.

---

## 3. Dispatch order (waves of ≤6 parallel sub-subagents per brief §3.2)

Lineage chains require sequential dispatch within each chain. Other cards parallel-batched. The 116 cards organize into ~20 waves of ≤6 each.

### Wave Group F — 6 lineage extensions + filler (6 cards; some sequential)
- L7 `central-bank-fiat-post-nixon-1971` — successor_of: `[central-bank-boe-gold-1844]` ✓ on disk
- L8 `military-mercantile-1300` — chain anchor (Mercantile-1300 is the chain origin); preceded_by: `[military-standing-louis-xiv-1660, military-conscript-levee-1793, military-drone-and-cyber-2000]`
- L10 `info-substrate-scribal-pre-1450` — chain anchor (Scribal is pre-1450 origin); preceded_by: `[print-gutenberg-1450, newspaper-broadcast-1830, social-platform-1995, genai-EXTRAP]`
- L12 `university-medieval-bologna-1088` — chain anchor; preceded_by: `[post-humboldtian-research-university-1810, university-platform-bayh-dole-1980-EXTRAP]`
- Plus 2 standalone MM atlas (parallel cap ≤6): MM-02 east-india-company, MM-08 manchester-cotton-mill

### Wave Group G — 6 cards (parallel; depends on Group F predecessors landing for chain successors)
- L9 `military-drone-and-cyber-2000` — successor_of: `[military-conscript-levee-1793]` ✓ on disk; **parent_machine=DM**; identity_lineage_id=`military-lineage-cluster-1300` (chain crosses MM→DM)
- L11 `info-substrate-social-platform-1995` — successor_of: `[info-substrate-newspaper-broadcast-1830]` ✓ on disk; **parent_machine=DM**
- Plus 4 standalone MM atlas (parallel): MM-03 indian-colonial-railway, MM-05 bismarckian-welfare, MM-06 german-chemical-industry, MM-07 krupp-armaments

### Wave Groups H–Q (12 waves × ~6 cards = ~72 cards)
Parallel dispatch of MM atlas remainder + DM atlas + hand-curated MM. Group MM and DM cards approximately by cluster for cross-coupling coherence (avoid 6 DM cluster-J cards in one wave that all reference the same Batch-2-mid MM target — pre-declared canonical ids manage this).

### Wave Group ZZ — sweep + gate
After all 116 cards land:
- (a) Sweep id-drift + §12.1.6 violations (Batch-1 sweep pattern).
- (b) Full Pydantic round-trip on cumulative ~152 cards.
- (c) Cross-card validators on cumulative collection.
- (d) 10-card manual spot-check (scaled from Batch-1's 5).
- (e) 5-card Opus judge spot-check (scaled from Batch-1's 3) — 2 MM + 2 DM + 1 LM (if any LM-touching).
- (f) v0.2 surface aggregation; ≥3-cards-without-workaround triggers escalation.

---

## 4. Per-sub-subagent prompt shape (Batch-1 pattern, tightened)

Each Agent dispatch passes:
1. Card id + output file path + bucket + role.
2. Reading list (4-7 files): card-authoring-guide.md, schema.py, ≥1 closest Phase-0/Batch-1 exemplar on disk, atlas/Wave-6 seed lines.
3. Compact constraints block (≤300 words): era + motor + regime + substrate + cross-era requirements + P29 + state-var registry + provenance + word/line budget 650-900.
4. **Batch-1 learning patches**: lineage-vs-cross-era discrimination rule (§2.1); pre-declared canonical id list for Batch-2 siblings (§2.2); emergence_subtype workaround (§2.3); commodity workaround (§2.4).
5. Round-trip command + ≤200-word deliverable summary including v0.2 candidates surfaced.

Sub-subagent budget: ~70-90k tokens each × 116 cards ≈ ~8-10M tokens total. **Pacing**: ~6 in parallel; wait between waves.

---

## 5. Risk flags (carry-forward from Batch 1 §7-style)

- **Cost track**: ~$15-25 in Sonnet API costs at Batch 2 scale. Within MVP_PLAN.md §5 risk-9 budget (target ≤$60 cumulative).
- **DM-era lineage successors** (L9, L11): cards span MM→DM lineage; `successor_of` field carries the chain but the cross-card validator will reject DM card with `successor_of: [MM-card]` if it expects same-era successors. **Per `prime_radiant/schema.py` `_validate_lineage_temporal_order`**: predecessor `t_active_start` ≤ successor `t_active_start` — this is the actual check; era differs is allowed. Lineages explicitly span eras per Wave-6 substitution-lineage findings (substrate_jump succession_type is one mechanism).
- **`tool_set_evolution_of`** on lineage successors: per `validators.py _validate_tool_set_evolution_targets`, both source and target must share `identity_lineage_id`. Lineage extensions in §1.3 must set this consistently.
- **Cumulative cross-card validator pass**: with 152 cards including many cross-era couplings, the runtime cost of `validate_card_collection` rises; still O(n + edges) so should remain < 1 sec.

---

## 6. Gate criteria (brief §4 Batch-2 gate, scaled)

| # | Check | Threshold |
|---|---|---|
| 1 | Pydantic round-trip per card | 116/116 PASS (cumulative ~152/152) |
| 2 | Cross-card validators | 0 hard errors after sweep; soft warnings = [STUB-target] missing-references + LM-<3 (admissible) |
| 3 | Manual spot-check | 10 random cards PASS (no slop, sources cited, STUB/EXTRAP honesty) |
| 4 | Opus judge spot-check | 5 cards (2 MM + 2 DM + 1 LM) each ≥6/7 dims PASS, zero HF |
| 5 | v0.2 systematic-gap check | No ≥3-card gap without workaround → no operationally-blocking surface |

On PASS: commit cumulative `data/cards/` to main, append PROGRESS.md `batch-2 complete` row, check off STATUS.md Batch-2 boxes, proceed to Batch 3 planning.
On FAIL: pause, triage, escalate to user per brief §9 reserved check-ins.
