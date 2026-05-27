# Phase 1 — Batch 3 plan (final fill, ~92 cards)

**Author**: Phase 1 supervisor (2026-05-25; meta-supervisor session 1)
**Spec**: `phase-1-TODO-cards/brief.md` §4 (Batch 3 = "Final fill" ~210 cards target, scoped down per session-by-session dispatch).
**Position**: ENTERED 2026-05-25 after Batch-2 close at commit `9489852` (cumulative 125/360). 27 MM hand-curated cards deferred from Batch 2 + remaining LM/instance/Place coverage.
**Cumulative target after Batch 3**: ~217/360 (floor 200 satisfied).
**Dispatch mode**: meta-supervisor sessions per `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` — each session authors ≤10 cards then commits + exits; wrapper relaunches until the batch is exhausted. Alpha-suffix commits (batch 3.a, 3.b, …).

---

## 1. Composition (~92 cards = 27 + 40 + 20 + 5)

Brief §4 calls for ~210 cards but reframes via cumulative target ≥200. The 92-card composition closes the floor with cluster coverage in every category. Subsequent fill-up (if appetite remains) draws from the same buckets.

### 1.1 27 deferred MM hand-curated cards (Batch-2 carry-forward)

Numbered per Batch-2 plan §1.4 items 22–30, 31–40, 43–50. None of these 27 are on disk; the other 23 items in §1.4 (1–21, 41, 42) landed in Batch 2 and need no re-author.

**Infrastructure / engineering (9)**:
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

**Social / movement / religion (8)**:
43. `machine:quaker-society-1648`
44. `machine:methodism-wesleyan-1738`
45. `machine:owenite-cooperatives-1825`
46. `machine:socialist-international-second-1889`
47. `machine:pan-american-union-1890`
48. `machine:inquisition-spanish-1478`
49. `machine:income-tax-16th-amendment-1913`
50. `machine:underwood-tariff-1913`

### 1.2 40 LM-Dawn extrap cards (Wave-6 forward-applications + speculative seeds)

All `parent_machine=LM`, `motor=null` (§12.1.2), body `[EXTRAP]`, every card carries ≥3 `cross_era_couplings` targeting MM/DM cards already on disk (Phase-1-close hard criterion per brief §4 Batch-3 gate). `confidence < 0.5 ⇒ canon_flag` includes `EXTRAP` (§12.1.7). `lineage_substrate ∈ {technical_memory, hybrid}` per Wave-6 oq-6-14 absorbance. `class_card=true` for the generic class form; named-instance LM cards (Linux-as-LM-heretic, etc.) handled in 1.3 if promoted.

Source mapping: 3 from Wave-6 framework-native-generators §1.4 forward-applications + 32 from generators §2 inverter forward-applications + Wave-0 LM mechanism enumeration + 5 from RESEARCH_AUDIT_BRIEF.md §6.4 task taxonomy. All `[EXTRAP]`.

**(a) Heretic-finder-seeded LM cards (3)**:
1. `machine:permacomputing-collective-class` (Wave-6 generators §1.4 candidate 2)
2. `machine:capture-resistant-ai-infrastructure-class` (Wave-6 generators §1.4 candidate 1; Llama/Gemma open-weight heretics → LM target)
3. `machine:bioregional-permaculture-collective-class` (Wave-6 generators §1.4 candidate 3 extension; rewilding instance was Batch 1 — this is the broader BPC class)

**(b) Bug→feature inverter-seeded LM cards (12)**:
4. `machine:capture-resistance-protocol-class` (DM `plasticity_demand` overload → LM design principle; Wave-6 generators §2.4 cand. 1)
5. `machine:real-autonomy-flow-class` (DM `real_virtuality_saturation` ceiling → LM informational flows resisting symbol capture)
6. `machine:argument-of-progress-collective-class` (MM `fiat_progress_credibility` failure → DM substrate → LM operational form)
7. `machine:pluralism-substrate-coordination-class` (MM `excess_complexity` overload → DM `pluralism_index` substrate → LM coordination mechanism)
8. `machine:ontological-doubt-infrastructure-class` (DM `ontological_doubt_prevalence` byproduct → LM reflexive substrate)
9. `machine:proletarianization-reversal-class` (DM `proletarianization_risk` → LM craft-recovery collective)
10. `machine:degrowth-municipalism-class` (Wave-0 LM degrowth + Wave-2 Castells decoupling)
11. `machine:post-credentialism-network-class` (brief §4 named seed — credentialism collapse → LM peer-verified knowledge)
12. `machine:civic-cred-protocol-class` (brief §4 named seed — protocol-mediated civic trust)
13. `machine:repair-cafe-network-class` (DM disposability bug → LM repair-as-protocol; Right-to-Repair-2023 movement extension)
14. `machine:gleaning-collective-class` (MM/DM food-waste byproduct → LM collective recovery)
15. `machine:slow-knowledge-school-class` (DM attention-economy bug → LM slow-pedagogy)

**(c) Adjacency-lift LM cards (Hidalgo lift from MM/DM): 10**:
16. `machine:llm-public-good-coop-class` (AWS-2006 + GitHub-2008 + OpenAI-2015 adjacency lift; civic-LLM coop)
17. `machine:decentralized-science-platform-class` (DESCI/research-coordination; arxiv-1991 + GitHub adjacency)
18. `machine:fediverse-protocol-collective-class` (Mastodon-style; ActivityPub adjacency from social-platform-1995)
19. `machine:p2p-energy-grid-class` (national-electrical-grid-1882 + IPCC adjacency lift; local prosumer microgrid)
20. `machine:community-land-trust-class` (manorial-carolingian + medieval-guilds + bioregional adjacency)
21. `machine:cooperative-platform-class` (uber-2009 bug → LM worker-owned platform coop)
22. `machine:public-interest-tech-collective-class` (Code-for-America-style civic-tech LM)
23. `machine:water-stewardship-watershed-class` (freshwater-sanitation-1840s + IPCC adjacency; bioregional water-LM)
24. `machine:open-hardware-fab-collective-class` (foxconn-1988 + GitHub adjacency lift; FOSH local manufacturing)
25. `machine:seed-saving-network-class` (three-field-1000 + bioregional adjacency; agricultural commons LM)

**(d) Wave-0 LM mechanism enumeration cards (10)**:
26. `machine:self-organized-criticality-flow-class` (Wave-0 LM signature)
27. `machine:rewilding-fraction-state-monitor-class` (Wave-0 DM→LM Mechanism 4)
28. `machine:liveness-temporal-coupling-collective-class` (Wave-0 LM signature)
29. `machine:argument-of-progress-public-class` (Wave-0 LM substitute for Fiat Progress; distinct from #6 which is collective form)
30. `machine:capture-resistance-index-coordination-class` (Wave-0 LM state-var operational form)
31. `machine:liveness-fluctuation-tolerance-class` (Wave-0 LM signature)
32. `machine:new-nature-density-collective-class` (Wave-0 LM signature; built-environment "moss/mussel" reclamation)
33. `machine:pluralism-substrate-infrastructure-class` (Wave-0; distinct from #7 which is coordination form)
34. `machine:gramsci-gap-bridging-collective-class` (Wave-0 transition mechanism enacted as LM)
35. `machine:dawn-machine-substrate-knowledge-class` (Wave-0 epistemic-LM)

**(e) Task-taxonomy-seeded LM cards (5)** — from RESEARCH_AUDIT_BRIEF.md §6.4 (a) / (b) / (c) / (d):
36. `machine:cross-era-prediction-collective-class` (task (a) operational form; speculative LM coordination)
37. `machine:transition-foresight-network-class` (task (b))
38. `machine:edit-language-collective-class` (task (c) — collective `<|new_machine|>`-emitting)
39. `machine:retrieval-knowledge-commons-class` (task (d))
40. `machine:mutual-aid-protocol-extension-class` (extension of mutual-aid-network-scale-class already on disk)

### 1.3 20 instance cards

Instance cards are named single-instance Machines that satisfy ≥2 of `card-authoring-guide.md §B.1` criteria (load-bearing in cross-era couplings, ≥2 era spanning, named in worked examples). All carry `class_card=false` + `class_parent_id` back-link to their class on disk.

**MM-era named instances (8)**:
1. `machine:east-india-company-instance-1709` (instance of joint-stock-company-mercantile-1602 class)
2. `machine:hudsons-bay-company-1670` (instance of JSC-mercantile-1602)
3. `machine:bank-of-amsterdam-1609` (instance of central-bank-wisselbank-merchant-1609)
4. `machine:massachusetts-bay-company-1629` (instance of JSC-mercantile-1602; settler-colonial sub-form)
5. `machine:london-times-1785` (instance of info-substrate-newspaper-broadcast-1830 — earlier form)
6. `machine:reuters-1851` (instance of wire-service-journalism-ap-reuters-1846)
7. `machine:standard-oil-instance-1882` (instance of standard-oil-1870; trust-form)
8. `machine:singer-sewing-machine-co-1851` (instance of ford-motor-system-1908 — mass-prod proto-form)

**DM-era named instances (8)**:
9. `machine:facebook-instance-2004` (instance of meta-social-media-platform-2004 class)
10. `machine:instagram-instance-2010` (instance of meta-social-media-platform-2004)
11. `machine:github-actions-instance-2018` (instance of github-code-collaboration-2008)
12. `machine:aws-s3-instance-2006` (instance of aws-cloud-infrastructure-2006)
13. `machine:tesla-energy-platform-instance-2015` (instance of national-electrical-grid + EV substrate)
14. `machine:chatgpt-instance-2022` (instance of openai-foundation-model-lab-2015 / llm-inference-platform-class)
15. `machine:claude-instance-2024` (instance of llm-inference-platform-class)
16. `machine:gemini-instance-2023` (instance of llm-inference-platform-class)

**LM-era named instances (4)** — `motor=null`, `[EXTRAP]`, `class_parent_id` set:
17. `machine:knepp-estate-rewilding-2001` (instance of rewilding-project-network-class on disk)
18. `machine:linux-as-lm-heretic-instance-1991` (named LM-heretic — instance of open-source-ecosystem-class on disk; distinct framing from `linux-open-source-ecosystem-1991` which is DM-classed)
19. `machine:low-tech-magazine-instance-2007` (instance of permacomputing-collective-class from 1.2 #1)
20. `machine:mutual-aid-disaster-relief-instance-2017` (instance of mutual-aid-network-scale-class on disk)

### 1.4 5 Place cards (Massey-style)

Place cards for canonical instances per `brief.md` §4 Batch-3 line "Amsterdam already on disk; Amsterdam, Antwerp, London, NYC, digital-network as Massey-style Place attachments per the Braudel 8-hub anti-market succession from Wave 1". Amsterdam already on disk; 5 new Place cards (substituting one for completeness — see §1.4 cluster note):

1. `place:antwerp-1500-1568` (Bryant Place + Braudel 8-hub anti-market predecessor of Amsterdam)
2. `place:london-1900` (Sassen GlobalCity MM-Day apex; Royal-Navy + JSC + BoE intersection)
3. `place:new-york-city-2000` (Sassen GlobalCity DM apex; Wall-Street + media-substrate)
4. `place:silicon-valley-1990` (Sassen extension; DM platform-cluster Place)
5. `place:digital-network-place-2020` (Massey-style non-bounded Place; Castells space-of-flows; LM-Day liminal)

### 1.5 Totals (original Batch 3 composition)

27 MM hand-curated + 40 LM-Dawn extrap + 20 instance + 5 Place = **92 cards**.
Cumulative on main after Batch 3 closed at 3.j = 125 + 92 = **217/360**.

**STATUS 2026-05-27**: original Batch 3 composition (92 cards) CLOSED at 217/360. Brief §4 calls for Batch 3 = "Final fill (~210 cards)" and §1 calls for ~360 total — composed plan was undersized by ~118. Per user direction 2026-05-27 ("follow the original plan; disregard past supervisor token-budget recommendations"), Batch 3 continues under the SAME batch-close umbrella with §1.6–§1.8 below. The 5-point + whole-corpus gates remain final at the actual Batch 3 close (now expected at cumulative ~360).

---

## 1.6 Audit-resolution work (BLOCKING for Batch 3 close per brief §"Phase-1-close whole-corpus audits")

Per the gate enumerated in this file §6 + brief §10, Batch 3 only closes cleanly when (a) **no dangling `successor_of`/`preceded_by` pointers**, (b) **every LM card has ≥3 cross_era_couplings to active on-disk MM/DM**. As of 217/360 the audits surfaced 11 dangling pointers (6 unique missing predecessor card ids) + 3 LM cards <3 on-disk cross-era. **User direction 2026-05-27**: do NOT relax the criteria — populate the 6 missing predecessor cards and backfill the 3 LM cards.

### §1.6.a — 6 missing predecessor cards (authored via Sonnet sub-subagents per standard pattern)

Concrete inventory derived 2026-05-27 from `validate_card_collection` lineage audit on 217/217:

1. `machine:national-park-1872` (**MM, parent_machine=MM**) — Yellowstone Act 1872 + Yosemite + the MM Progressive-era national-park system. Successor_of target from `machine:bioregional-rewilding-2020`. Cluster: MM-Day conservation. Exemplars: any MM-Day infra card (`machine:smithsonian-institution-1846`, `machine:royal-geographic-society-1830`). 700–900 lines.
2. `machine:conservation-ngo-1960` (**MM→DM transitional; parent_machine=DM**) — mid-20thC conservation NGO substrate (Sierra Club post-1960 transformation, WWF founded 1961, Friends of the Earth 1969, Greenpeace 1971, Nature Conservancy modernization). Successor_of target from `machine:bioregional-rewilding-2020`. Cluster: DM-Dawn environmental movement. Exemplars: `machine:owenite-cooperatives-1825` (movement form), `machine:socialist-international-second-1889` (international NGO form). 700–900 lines.
3. `machine:university-platform-bayh-dole-1980` (**DM, parent_machine=DM**) — DM university-as-platform consequent on the 1980 Bayh-Dole Act (US Public Law 96-517) enabling university IP commercialization → tech-transfer-offices → biotech/SV-spinoffs (Genentech 1976, Cisco 1984, Google 1998 Stanford-licensed). Preceded_by target from `machine:post-humboldtian-research-university-1810` + `machine:university-medieval-bologna-1088`. Cluster: DM-Dawn knowledge institution. Exemplars: `machine:joint-stock-company-platform-1980` (DM platform form), `machine:post-humboldtian-research-university-1810` (MM predecessor on disk). class_parent_id back to `university` lineage cluster. 700–900 lines.
4. `machine:central-bank-digital-EXTRAP` (**LM, parent_machine=LM, motor=null**) — LM-EXTRAP forward central-bank-digital-currency (CBDC) substrate consequent on programmable-money + privacy-preserving cryptography. Preceded_by target from `machine:central-bank-boe-gold-1844` + `machine:central-bank-fiat-post-nixon-1971`. Cluster: LM-Dawn fiscal substrate. `confidence ≤ 0.45`, `canon_flag` includes `EXTRAP`. ≥3 cross-era couplings to on-disk MM/DM (BoE-Gold-1844 + Fiat-post-Nixon-1971 + bills-of-exchange-1300s + amazon-commerce-platform-1994 as DM payment infrastructure). lineage_substrate=hybrid. 500–700 lines (narrow-form LM-EXTRAP).
5. `machine:info-substrate-genai-EXTRAP` (**LM, parent_machine=LM, motor=null**) — LM-EXTRAP forward info-substrate succeeding social-platform-1995, where generative AI displaces broadcast/social attention regimes with hybrid human-machine info-production. Preceded_by target from 4 cards (info-substrate-scribal-pre-1450 + print-gutenberg-1450 + newspaper-broadcast-1830 + social-platform-1995). Cluster: LM-Dawn epistemic substrate. ≥3 cross-era couplings to on-disk MM/DM (newspaper-broadcast-1830 + social-platform-1995 + chatgpt-instance-2022 + claude-instance-2024 + gemini-instance-2023). class_parent_id back to `info_substrate` lineage. 500–700 lines.
6. `machine:university-open-knowledge-LM-EXTRAP` (**LM, parent_machine=LM, motor=null**) — LM-EXTRAP forward university succeeding post-humboldtian + Bayh-Dole platform-university with open-knowledge-commons coordination (post-credentialism + p2p-credentials + open-pedagogy). Preceded_by target from `machine:university-medieval-bologna-1088`. Cluster: LM-Dawn knowledge institution. ≥3 cross-era couplings to on-disk MM/DM (post-humboldtian-1810 + university-platform-bayh-dole-1980 once §1.6.a-3 lands + decentralized-science-platform-class + post-credentialism-network-class + slow-knowledge-school-class). class_parent_id back to `university` lineage. 500–700 lines.

**Authoring dispatch order (§1.6.a)**: parallel-batch all 6 in a single session (no inter-dependencies among them). Use the standard Sonnet sub-subagent pattern with the canonical-sibling-id pre-declaration including all 6 of §1.6.a + the 3 LM-backfill-edit targets in §1.6.b + every existing 217/217 card relevant to cross-era couplings.

### §1.6.b — 3 LM card cross-era backfill edits (dispatched as Sonnet sub-subagent **edit** tasks)

For each LM card below: load the YAML, add ≥3 (target 4-5) cross_era_couplings entries pointing to on-disk MM/DM cards, preserve all other fields exactly, round-trip via the standard Pydantic check, return diff. NOT new-card authoring — these are constrained edits.

1. `machine:bioregional-rewilding-2020` (0 on-disk / 4 stub → target 4+ on-disk after edit). Suggested cross-era targets now on disk: `machine:national-park-1872` (once §1.6.a-1 lands; `adapted_inheritance`), `machine:conservation-ngo-1960` (once §1.6.a-2 lands; `adapted_inheritance`), `machine:three-field-crop-rotation-1000s`-like agriculture root (`zombie_dependency` on MM ag substrate), `machine:standard-oil-1870` or `machine:ford-motor-system-1908` (`parasitic_extraction` on DM extractive base), `machine:wikipedia-2001` or `machine:arxiv-preprint-infrastructure-1991` (`mutualistic_coupling` with DM citizen-science). Existing 4 stub targets should be reviewed: keep if semantically load-bearing as forward-EXTRAP-targets (admissible per `[STUB-target]` soft warning) or remove if replaceable by on-disk. Edit goal: cumulative on-disk ≥4 + ≤4 stubs.
2. `machine:rewilding-project-network-class` (1 on-disk / 3 stub → target 3+ on-disk). Suggested targets: `machine:national-park-1872` (`adapted_inheritance`), `machine:conservation-ngo-1960` (`adapted_inheritance`), `machine:standard-oil-1870` or `machine:bell-system-att-1876` (`parasitic_extraction`), `machine:wikipedia-2001` or `machine:arxiv-preprint-infrastructure-1991` (`mutualistic_coupling`).
3. `machine:mutual-aid-network-scale-class` (2 on-disk / 2 stub → target 3+ on-disk). Suggested targets: `machine:quaker-society-1648` (`adapted_inheritance` — mutual-aid friendly-society root), `machine:owenite-cooperatives-1825` (`adapted_inheritance` — cooperative-coordination predecessor), `machine:facebook-instance-2004` or `machine:meta-social-media-platform-2004` (`parasitic_extraction` — coordination platform that mutual-aid bypasses), `machine:wikipedia-2001` or `machine:reddit-2005`-style commons (`mutualistic_coupling`).

**Edit dispatch order (§1.6.b)**: dispatch sequentially AFTER §1.6.a lands (so the §1.6.a-1 + §1.6.a-2 + §1.6.a-3 cards are on-disk for back-references). Or dispatch in parallel with §1.6.a if the per-session supervisor explicitly stages the §1.6.b edits to land in the SECOND commit after §1.6.a's commit.

---

## 1.7 Batch 3 continuation fill (~118 cards to reach brief §1 / MVP_PLAN.md §3 target ~360)

Per user direction 2026-05-27, Batch 3 extends beyond the original 92-card composition with ~118 more cards drawn from the clusters below. The clusters are structured so any meta-supervisor session can pick the next 5-10 cards from the next-incomplete cluster. **Clusters land in numbered order** (§1.7.a before §1.7.b, etc.) so cross-references arrive in semantically-sensible succession. Card ids enumerated are exemplar seeds — the per-session supervisor may substitute close-equivalents if research surfaces a better-fit anchor.

Target distribution to reach ~360 from current 217+9 (§1.6 = 6 new cards + 3 edits) = 226:
- Additional MM cards: ~30 (yields cumulative MM ~141)
- Additional DM cards: ~30 (yields cumulative DM ~85)
- Additional instance cards: ~30 (yields cumulative instances ~52)
- Additional Place cards: ~10 (yields cumulative Place ~17)
- Additional LM-EXTRAP cards: ~18 (yields cumulative LM ~72; LM-Day mid-stage forms beyond LM-Dawn-extrap)
- **Total**: ~118 → cumulative ~344, leaving slight margin under 360 cap (per MVP_PLAN.md §1.6 range 200–500). Acceptable per brief floor (200) + target (~360).

### §1.7.a — MM cluster fill (~30 cards)

Pre-modern empires + religious institutions + MM-Day industrial firms not yet covered.

**Pre-modern empires (8)**:
- `machine:roman-republic-public-administration-509bce` (Roman institutional substrate)
- `machine:byzantine-imperial-administration-330` (Byzantine bureaucratic continuity)
- `machine:caliphate-abbasid-administration-750` (Islamic-empire fiscal-judicial system)
- `machine:mughal-revenue-jagir-system-1556` (Mughal land-revenue + zabt + jagir grant assignment)
- `machine:ottoman-millet-system-1453` (Ottoman religious-administrative pluralism)
- `machine:qing-imperial-examination-1644` (Qing scholar-bureaucrat state)
- `machine:tokugawa-bakuhan-shogunate-1603` (Tokugawa Japan han-bakuhan dual sovereignty)
- `machine:song-paper-money-jiaozi-1023` (Song-dynasty paper-currency substrate; MM proto-fiat)

**Religious institutions (6)**:
- `machine:papal-states-administration-756` (Papal-States temporal power until 1870)
- `machine:anglican-church-establishment-1534` (Act of Supremacy → established Church of England)
- `machine:eastern-orthodox-patriarchate-1054` (Great Schism + Orthodox autocephaly)
- `machine:buddhist-sangha-monastic-economy-500bce` (Buddhist monastic economy as pre-modern institutional form)
- `machine:jesuit-society-of-jesus-1540` (Counter-Reformation educational + missionary order)
- `machine:second-temple-judaism-rabbinic-70` (Rabbinic-Judaism diaspora institutional form)

**MM-Day industrial firms (8)**:
- `machine:us-steel-corporation-1901` (Carnegie + Morgan 1901 mega-merger; vertical integration)
- `machine:general-electric-edison-1892` (GE post-Edison-Westinghouse merger; industrial R&D lab)
- `machine:westinghouse-electric-1886` (AC-power industrial complex)
- `machine:siemens-halske-1847` (Siemens telegraph + electrical industrial conglomerate)
- `machine:krupp-thyssen-industrial-1811` (Krupp Essen steel + arms; German MM-Day apex)
- `machine:imperial-chemical-industries-1926` (ICI; UK chemical industrial coalition)
- `machine:dupont-chemicals-corporation-1802` (DuPont gunpowder → chemical industrial)
- `machine:ig-farben-chemical-cartel-1925` (German chemical cartel; tragic MM-Day apex)

**MM-Day stock exchanges + financial venues (4)**:
- `machine:london-stock-exchange-1801` (LSE institutional form pre-Big-Bang)
- `machine:nyse-1817` (NYSE pre-electronification; classical floor-traded form)
- `machine:tokyo-stock-exchange-1878` (TSE Meiji-era founding through post-WWII)
- `machine:paris-bourse-1724` (Paris Bourse Compagnie des Agents de Change)

**MM atlas backfill (4)** — atlas stubs not picked in Batches 1/2:
- `machine:mm-16-german-imperial-railway-1871` (if not already covered; check)
- `machine:mm-22-progressive-era-trust-busting-1890` (Sherman Antitrust)
- `machine:mm-25-trade-union-act-1871` (UK Trade Union Act 1871)
- `machine:mm-34-british-broadcasting-corporation-1922` (BBC institutional form)

**MM-Day Enlightenment knowledge-substrate (1-2 cards)** — added 2026-05-27 per user direction: Diderot's Encyclopédie is a critical MM-Day hinge in the InfoSubstrate lineage (between print-gutenberg-1450 and newspaper-broadcast-1830) where state-religious epistemic monopoly is first systematically displaced by a commercial-print-Enlightenment epistemic substrate. Darnton's "The Business of Enlightenment" (1979) is the load-bearing scholarly source:
- `machine:encyclopedie-diderot-1751` — **AUTHORED in session 3.k (2026-05-27)**. Diderot + d'Alembert's 28-vol Encyclopédie (1751-1772) as a SYSTEM MACHINE: philosophical-editorial project + multi-publisher syndicate + subscription-financing + censorship-evasion infrastructure. STN-Neuchâtel + Panckoucke + Le Breton enumerated as notable_instances. Sits in `info_substrate_lineage` cluster.
- `machine:underground-book-trade-france-1750-1789` (1 card, **DEFERRED to a later §1.7.a session**) — the broader Darnton-covered "Forbidden Best-Sellers of Pre-Revolutionary France" (1995) underground-clandestine-book-trade substrate that the Encyclopédie's quarto/octavo expansion rode within. Distinct machine: parallel philosophical-pornographic + libelles + clandestine-publishing-network feeding pre-Revolutionary public-sphere. parent_machine=MM. Exemplars: Encyclopédie itself + STN archive as Darnton's empirical base. tep_paradigm pre-steam. Cluster: `info_substrate_lineage` companion (NOT direct successor; parallel substrate).

### §1.7.b — DM cluster fill (~30 cards)

DM platforms + DM firms not yet covered. Focus on the 2010s-2020s tech platform layer + DM financial / media firms.

**DM social/media platforms (8)**:
- `machine:twitter-x-platform-2006` (Twitter→X; microblogging substrate)
- `machine:youtube-video-platform-2005` (YouTube; user-generated video)
- `machine:tiktok-bytedance-platform-2016` (TikTok; algorithmic short-video)
- `machine:netflix-streaming-platform-2007` (Netflix; subscription-streaming)
- `machine:spotify-music-platform-2008` (Spotify; subscription-music; rights-licensing model)
- `machine:reddit-community-platform-2005` (Reddit; community-moderated forum aggregation)
- `machine:discord-voice-community-2015` (Discord; voice + text gaming/community substrate)
- `machine:snapchat-ephemeral-messaging-2011` (Snapchat; ephemeral-messaging UX origin)

**DM SaaS / productivity platforms (6)**:
- `machine:salesforce-crm-platform-1999` (Salesforce; SaaS pioneer + cloud-CRM)
- `machine:slack-workplace-messaging-2013` (Slack; workplace-messaging)
- `machine:zoom-video-conferencing-2011` (Zoom; pandemic-era videoconferencing apex)
- `machine:notion-knowledge-workspace-2016` (Notion; modular-workspace)
- `machine:figma-design-collaboration-2016` (Figma; browser-native design platform)
- `machine:shopify-merchant-platform-2006` (Shopify; SMB e-commerce platform)

**DM fintech / commerce (6)**:
- `machine:stripe-payments-infrastructure-2010` (Stripe; developer-first payments API)
- `machine:square-block-merchant-payments-2009` (Square→Block; merchant + cash app)
- `machine:robinhood-retail-brokerage-2013` (Robinhood; gamified-retail-brokerage)
- `machine:coinbase-crypto-exchange-2012` (Coinbase; crypto exchange + custodian)
- `machine:plaid-financial-data-aggregator-2013` (Plaid; bank-account-data aggregation)
- `machine:adyen-merchant-payments-2006` (Adyen; merchant-payments at scale)

**DM Asia-Pacific platforms (6)**:
- `machine:alibaba-commerce-ecosystem-1999` (already on disk — verify, otherwise add)
- `machine:tencent-superapp-ecosystem-1998` (Tencent; WeChat + game + payment substrate)
- `machine:bytedance-content-platform-2012` (ByteDance umbrella; Douyin + TikTok + Toutiao)
- `machine:grab-southeast-asia-superapp-2012` (Grab; SE-Asia super-app)
- `machine:sea-shopee-platform-2009` (Sea; Shopee + Garena; SE-Asia commerce-gaming)
- `machine:mercado-libre-latin-america-1999` (Mercado Libre; LatAm e-commerce)

**DM AI/data infra (4)**:
- `machine:microsoft-azure-cloud-2010` (Azure; second-place cloud + AI infrastructure)
- `machine:google-cloud-platform-2008` (GCP; data + ML platform)
- `machine:nvidia-cuda-compute-platform-2006` (NVIDIA CUDA; AI-acceleration substrate)
- `machine:hugging-face-model-hub-2016` (HuggingFace; open-model commons)

### §1.7.c — Instance cluster fill (~30 cards)

Concrete named DM/LM instances beyond the original 20.

**DM platform instances (15)** — class_parent_id back to existing DM class cards:
- `machine:youtube-creator-instance-2005` (instance of youtube-video-platform-2005; named-creator economy detail)
- `machine:tiktok-creator-economy-instance-2019` (instance of tiktok-bytedance-platform-2016)
- `machine:netflix-original-content-instance-2013` (instance of netflix-streaming-platform-2007; original-content vertical)
- `machine:spotify-podcast-instance-2019` (instance of spotify-music-platform-2008; podcast acquisition era)
- `machine:reddit-wsb-meme-stock-instance-2021` (instance of reddit-community-platform-2005; GameStop saga)
- `machine:openai-gpt4-instance-2023` (instance of openai-foundation-model-lab-2015)
- `machine:anthropic-claude-foundation-2021` (Anthropic founding instance/class)
- `machine:deepmind-alphafold-instance-2018` (instance of google-deepmind-ai-lab-2014)
- `machine:nvidia-h100-gpu-instance-2022` (instance of nvidia-cuda-compute-platform-2006)
- `machine:tesla-fsd-instance-2020` (instance of tesla-energy-platform-instance-2015 OR new tesla-vehicles class)
- `machine:spacex-falcon-9-instance-2010` (SpaceX named-firm DM instance)
- `machine:starlink-leo-satellite-instance-2020` (Starlink; LEO-satellite-internet)
- `machine:uber-ride-hailing-instance-2009` (instance of cooperative-platform-class antithesis)
- `machine:airbnb-host-economy-instance-2008` (already on disk as airbnb-peer-marketplace-2008 — verify, otherwise add)
- `machine:cloudflare-edge-network-instance-2009` (instance of internet-infrastructure DM)

**LM instances (8)** — class_parent_id back to LM class cards from §1.2:
- `machine:debian-foundation-lm-instance-1993` (instance of open-source-ecosystem-class; LM framing of FOSS-governance)
- `machine:wikipedia-as-lm-commons-instance-2001` (LM-framing of wikipedia-2001 distinct from existing DM-class framing)
- `machine:platform-coop-stocksy-instance-2014` (instance of cooperative-platform-class)
- `machine:mondragon-cooperative-corporation-1956` (instance of cooperative-platform-class; older lineage exemplar)
- `machine:wikihouse-open-build-instance-2011` (instance of open-hardware-fab-collective-class)
- `machine:precious-plastic-network-instance-2013` (instance of open-hardware-fab-collective-class)
- `machine:transition-towns-network-instance-2005` (instance of bioregional-permaculture-collective-class)
- `machine:diem-fediverse-instance-2017` (instance of fediverse-protocol-collective-class)

**MM-Day instances (7)** — class_parent_id back to existing MM class cards:
- `machine:rothschild-banking-house-instance-1798` (instance of central-bank lineage or independent banking-house class)
- `machine:lloyds-of-london-insurance-instance-1688` (instance of joint-stock-company-mercantile-1602 cluster; insurance market)
- `machine:du-pont-de-nemours-instance-1802` (already covered if MM-Day industrial firm above)
- `machine:carnegie-steel-company-instance-1892` (predecessor of US Steel; instance of standard-oil-1870 cluster as industrial trust)
- `machine:morgan-house-banking-instance-1871` (J.P. Morgan house banking; instance of central-bank-related class)
- `machine:rockefeller-foundation-instance-1913` (instance of standard-oil-1870 wealth-philanthropy continuation)
- `machine:imperial-tobacco-company-instance-1901` (instance of MM-Day consolidation pattern)

### §1.7.d — Place cluster fill (~10 cards)

Additional canonical Places per Braudel 8-hub + Sassen GlobalCity + Castells space-of-flows + Massey topology.

- `place:genoa-1300-1500` (Braudel hub-1; Mediterranean banking/galley pre-Venice apex)
- `place:bruges-1350-1500` (Braudel hub-2; Hanseatic-Flemish wool/cloth fair-system)
- `place:florence-1300-1500` (Medici banking + Renaissance Place)
- `place:lisbon-1500-1580` (Portuguese-empire entrepôt; predecessor of Antwerp)
- `place:paris-1850-1930` (Haussmann Paris; MM-Day continental apex)
- `place:berlin-1871-1914` (Wilhelmine Berlin; German MM-Day industrial + military apex)
- `place:shanghai-1990-2020` (Shanghai-Pudong DM rise)
- `place:tokyo-1960-1990` (Tokyo MM-Day → DM transition; Keiretsu apex)
- `place:singapore-1965-2020` (Lee-Kuan-Yew Singapore; DM city-state)
- `place:dubai-2000-2020` (Dubai; DM petro-finance + trade-zone)

### §1.7.e — LM-Day mid-stage cards (~18)

Beyond LM-Dawn-extrap (already at 40 from §1.2 + 11 originals = 51), additional LM-Day mid-stage forms that are NOT obvious LM-Dawn-EXTRAP candidates but rather distinctive operational forms. All `motor=null`, `[EXTRAP]`, ≥3 cross-era couplings.

- `machine:climate-emergency-org-class` (Greta-style climate emergency coordination LM-Day)
- `machine:extinction-rebellion-network-class` (LM-Day direct-action climate)
- `machine:agroforestry-cooperative-class` (LM-Day distributed-ag form)
- `machine:land-back-coalition-class` (indigenous-sovereignty LM-Day coordination)
- `machine:degrowth-policy-collective-class` (LM-Day post-growth policy form)
- `machine:doughnut-economics-municipality-class` (LM-Day Raworth-municipality)
- `machine:wellbeing-economy-government-class` (WEAll government coordination)
- `machine:ecological-grief-collective-class` (LM-Day psychospiritual-substrate; cognitive-substrate distinctive)
- `machine:disaster-collectivism-network-class` (Solnit "Paradise Built in Hell"-style)
- `machine:relocalization-currency-class` (LM-Day local-currency / Bristol-Pound forward)
- `machine:participatory-budgeting-municipality-class` (Porto-Alegre forward LM-Day)
- `machine:citizens-assembly-deliberation-class` (sortition / mini-publics LM-Day)
- `machine:platform-cooperative-federation-class` (federated platform-coops at scale)
- `machine:fab-city-municipality-class` (Barcelona fab-city forward-applied)
- `machine:civic-data-trust-class` (data-trust civic-control LM-Day)
- `machine:public-interest-internet-archive-class` (Internet-Archive-style LM commons)
- `machine:open-source-pharma-collective-class` (drug-discovery as LM commons)
- `machine:ecological-debt-coordination-class` (LM-Day ecological-debt accounting)

---

## 1.8 Updated totals & sequencing

**Updated batch 3 total**: 92 (original) + 9 (§1.6 = 6 new + 3 edits) + ~118 (§1.7) = **~219 cards in Batch 3**, cumulative ~344 (post-§1.6+§1.7), inside MVP_PLAN.md §1.6 200–500 range and approaching brief §1 ~360 target.

**Per-session-supervisor sequencing (from 217/360 forward)**:
- Session **3.k** (audit-resolution authoring): 6 cards from §1.6.a in parallel → cumulative 223.
- Session **3.l** (audit-resolution edits): 3 LM cards from §1.6.b (Sonnet-dispatched edit tasks) → cumulative still 223 (edits, not new cards).
- Sessions **3.m / 3.n / 3.o** (MM cluster): 10 cards/session × 3 from §1.7.a → cumulative 253.
- Sessions **3.p / 3.q / 3.r** (DM cluster): 10 cards/session × 3 from §1.7.b → cumulative 283.
- Sessions **3.s / 3.t / 3.u** (Instance cluster): 10 cards/session × 3 from §1.7.c → cumulative 313.
- Session **3.v** (Place cluster): 10 cards from §1.7.d → cumulative 323.
- Sessions **3.w / 3.x** (LM-Day mid-stage cluster): ~10 cards/session × 2 from §1.7.e → cumulative ~341–344.
- Session **3.y** (Batch-3 final close gate): full 5-point + whole-corpus audits on cumulative ~344. If audits PASS, append `Phase 1 complete` row, rename to `phase-1-DONE-cards/`. If audits surface NEW dangling pointers, queue an additional audit-resolution mini-batch before final close.

Approximate session count: **~14 more meta-supervisor sessions** to close Phase 1 at ~344. Per `prompts/meta-supervisor-prompt.md` cost notes (~$8-15 Sonnet/session + Opus context), total ~$110–210 Sonnet + ~14k Opus/session cumulative.

**Carry-forward patches** (already in `prompts/meta-supervisor-prompt.md` §6) remain load-bearing for every dispatch in §1.6 + §1.7 sessions: Substrate.animate / InstanceRef.instance_id / PolityScope.planetary / pace_layer-scalar / Substrate.institutional-missing / notes-on-submodels rejected / EmergenceSubtype narrow / Commodity-null / liveness_fluctuation_tolerance-missing / pre-declared-canonical-sibling-ids / class-vs-lineage distinction / cross-class-era instance pattern / framing-distinct duplicates / multi-coupling on same target / Place-card invariants. Plus the 3.j-surfaced Place-specific v0.2 candidates (SpatialExtent.non_bounded / GaWCTier.Alpha++ / TransitionPathway.collapse).

---

## 2. Batch-1 + Batch-2 learnings integrated (carry-forward)

All Batch-3 dispatch prompts MUST include the embedded constraints block carrying:

### 2.1 Lineage-vs-cross-era discrimination (§12.1.6)
Same-era relations live in `couplings`, NOT `cross_era_couplings`. Lineage-chain `successor_of` / `preceded_by` and class→instance relations are typically intra-era (Batch-1 caught 6 violations; Batch-2 caught 10). Cross-era couplings ONLY when `source.parent_machine ≠ target.parent_machine`.

### 2.2 Pre-declared canonical card-ids (id-drift fix)
Each dispatch prompt enumerates the canonical id list for every Batch-3 card so parallel-dispatched siblings reference each other consistently. Batch-1+2 caught a combined 11 id-drift fixes.

### 2.3 emergence_subtype field workaround
Field is missing on Machine model (Phase-0 oversight; v0.2 candidate). For cards with `motor=emergence`: place the subtype value in `description` string, NOT as a structured field.

### 2.4 Commodity-null workaround
When no Smil-enum value fits the throughput commodity: use `commodity: null` + `[STUB]` note in `sources.notes`. Particularly for: human-labour/manpower; petroleum sub-types; financial-instrument sub-types; CO2/byproducts; non-Smil agricultural; poly-commodity aggregates.

### 2.5 LM-card structural reminders (new emphasis for §1.2 cards)
- `motor: null` is mandatory (§12.1.2 HF1 — schema rejects otherwise).
- `parent_machine: LM`.
- ≥3 `cross_era_couplings` targeting MM/DM cards on disk (§12.2.2 — at Phase-1-close becomes hard PASS criterion). Use the canonical-id-list to pick targets that already exist on disk.
- `confidence: 0.30–0.45` typical for LM-Dawn-extrap; `canon_flag` MUST include `EXTRAP` (§12.1.7).
- `lineage_substrate ∈ {technical_memory, hybrid}` per Wave-6 absorbance; rarely `institutional` for pure-LM.
- LM-specific state variables: `capture_resistance_index`, `rewilding_fraction`, `liveness_temporal_coupling`, `self_organized_criticality_proximity`, `new_nature_density` (Wave-0).

### 2.6 Instance-card structural reminders (new emphasis for §1.3 cards)
- `class_card: false`.
- `class_parent_id`: must reference an EXISTING class card id on disk (§12.1.12 / V2.7).
- Instance card should NOT duplicate the class's full state-variable trajectory — focus on what makes THIS instance distinct (named-actor history, unique throughputs, instance-specific couplings).
- Per `card-authoring-guide.md §B.1`: instance promotion requires ≥2 of (load-bearing in cross-era; ≥2 eras spanned; canonical worked-example named in research).

### 2.7 Place-card structural reminders (new emphasis for §1.4 cards)
- `is_place: true` (mutually exclusive with `is_path`; §12.1.1).
- `flows_in` AND `flows_out` MUST be non-empty (§12.1.9 — Massey identity-by-touch).
- `local_time_rate` set (range [0.1, 10.0]).
- `place_subtype` set (closest enum value).
- Sassen GlobalCity / Massey power-geometry / GaWC-tier fields populated where applicable.
- Path-extra fields (`source_id`/`target_id`/`path_type`) MUST be null (§12.1.12-ext).

---

## 3. Dispatch order (per-session waves of ≤6; this is the canonical batch-wide ordering)

Lineage chains are not in Batch 3 (already closed in Batches 1+2). Class-instance dependencies require the class card to be on disk before its instance card dispatches. Some classes are on disk already (joint-stock-company-mercantile-1602, llm-inference-platform-class, etc.); others are §1.2 LM-class cards that must land before their §1.3 LM-instance cards dispatch.

**Session 3.a (THIS session, 8 cards)** — MM-infrastructure block (no inter-dependencies; pure parallel):
- B3.a-1 `suez-canal-1869` (MM-infra)
- B3.a-2 `panama-canal-1914` (MM-infra)
- B3.a-3 `trans-siberian-railway-1916` (MM-infra)
- B3.a-4 `us-railway-land-grants-1862` (MM-infra)
- B3.a-5 `us-postal-service-1775` (MM-infra)
- B3.a-6 `royal-mail-1660` (MM-infra)
- B3.a-7 `sewers-bazalgette-london-1859` (MM-infra)
- B3.a-8 `municipal-public-health-act-1848` (MM-infra)

Dispatch as 2 parallel waves of 4 (Anthropic API rate limits + per-sub-subagent token budget per `brief.md` §3.2). All §1.1 MM-infrastructure cards.

**Session 3.b** (next wrapper-launched session): remaining §1.1 — `vaccination-compulsory-1853` + 10 scientific/knowledge MM cards (sci/know block partial).

**Session 3.c–3.g**: §1.1 finish + §1.4 Place cards in parallel.

**Session 3.h–3.l**: §1.2 LM-Dawn class cards (no instance-blocking dependencies among themselves; can be parallel-batched 6/wave; ~7 waves).

**Session 3.m–3.q**: §1.3 instance cards (some require §1.2 LM classes to have landed; queue ordering matters).

**Final session (sweep + gate)**: cross-card validators on cumulative 217 cards; whole-corpus audits (brief §4 Batch-3 gate); commit `batch-3 complete`; rename directory.

---

## 4. Per-sub-subagent prompt shape (Batch-1+2 pattern, tightened for Batch 3)

Each Agent dispatch passes:

1. **Identity**: card id + output file path + bucket (e.g., "MM-infrastructure / canal" / "LM-Dawn class / heretic-seeded" / "Instance of [class-id]").
2. **Reading list (4 items, focused)**: card-authoring-guide.md (system prompt verbatim), schema.py §12.1 invariants, 1 closest exemplar on disk, atlas/Wave-6 seed location.
3. **Constraints block (≤350 words)**: §2.1–§2.7 above as applicable; canonical sibling id list for cross-references.
4. **Round-trip command**: `uv run python -c "import yaml; from prime_radiant.schema import Machine; m = Machine(**yaml.safe_load(open('<path>'))); print('OK', m.id)"`.
5. **Deliverable**: ≤150-word reply (file path, PASS+id, v0.2 gap surfaced, forced-[STUB] flag).
6. **Word/line budget**: 650–900 (or 500–700 for narrow LM/instance cards).

---

## 5. Risk flags (carry-forward Batch-1+2)

- **Cost track**: ~$10-20 Sonnet API per Batch-3 session × ~10 sessions = ~$100-200 cumulative (per MVP_PLAN.md §5 risk 9; well under $500 risk cap; switch to Haiku ONLY if billing balloons unexpectedly).
- **§12.1.6 same-era cross_era_couplings**: Batches 1+2 sweep caught 16 total despite card-authoring-guide §B.3 patch. Batch 3 expected to surface fewer (Batches 1+2 cards now on disk as exemplars), but session-time sweep remains mandatory.
- **`machine_lifespan ≥25` floor** (Batch-2 surface): short-lived MM-Dawn cards (French Revolutionary State 10y, possibly Owenite Cooperatives ~30y, etc.) may hit this floor. Workaround: set 25 + description note OR mark `lifecycle_status=historical`. v0.2 candidate.
- **LM cross-era target resolution**: §1.2 LM cards must cross-reference MM/DM cards on disk. With 125 cards on disk, target coverage is dense, but verify per-card.
- **Class→instance ordering**: §1.3 instance cards #17–#20 depend on §1.2 class cards landing first. Wrapper sessions must respect this ordering.

---

## 6. Gate criteria (brief §4 Batch-3 gate + whole-corpus audits)

**Per-session lightweight gate** (per `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` §gate):
- Pydantic round-trip every new card (pre-dispatch sub-subagent already verified).
- Cross-card validators on cumulative collection (`uv run python -c "…validate_card_collection(cards)…"`).
- Sweep §12.1.6 hard errors + id-drift if any.
- Brief grep sanity (`motor:` + `parent_machine:` present on new cards).
- Append PROGRESS.md row + tick STATUS.md boxes.

**Batch-close 5-point gate** (final session only — when cumulative ≥217):
1. 217/217 Pydantic round-trip.
2. Cross-card validators PASS (zero hard errors).
3. 10-card random manual spot-check PASS.
4. 5-card Opus judge spot-check (1 MM + 1 DM + 2 LM + 1 instance) ≥6/7 dims, zero HF.
5. No systematic v0.2 gap ≥3 cards without workaround.

**Whole-corpus audits** (brief §4 Batch-3 gate exclusives):
- **Lineage-link audit PASS**: every `successor_of`/`preceded_by` closes (no dangling pointers); every `identity_lineage_id` cluster is internally connected.
- **Cross-era coupling audit PASS**: every LM card has ≥3 `cross_era_couplings` to active MM/DM machines (HF6 soft → Phase-1-close hard); every cross-era coupling `target_id` exists on main.
- **`data/prime_radiant.duckdb` populated** with all cards (raw load).
- **10-card random review by supervisor**: no rejections.
- **Consolidated handoff report** (per brief §9) produced as `phase-1-DONE-cards/HANDOFF_REPORT.md`.

On PASS: append PROGRESS.md `Phase 1 complete` row, rename `phase-1-TODO-cards/ → phase-1-DONE-cards/`, hand off to Phase 2 (DuckDB + VSS + multi-view embeddings per MVP_PLAN.md §3).
