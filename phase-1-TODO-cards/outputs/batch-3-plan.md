# Phase 1 — Batch 3 plan (final fill, ~92 cards)

**Author**: Phase 1 supervisor (2026-05-25; meta-supervisor session 1)
**Spec**: `phase-1-TODO-cards/brief.md` §4 (Batch 3 = "Final fill" ~210 cards target, scoped down per session-by-session dispatch).
**Position**: ENTERED 2026-05-25 after Batch-2 close at commit `9489852` (cumulative 125/360). 27 MM hand-curated cards deferred from Batch 2 + remaining LM/instance/Place coverage.
**Cumulative target after Batch 3**: originally ~217/360 (floor 200 satisfied); **revised 2026-05-27 to ~485/500** per user direction; **cap raise of 2026-09-10 reversed the same evening** — user decision: stop at 500; §1.7.n–§1.7.r stay out of scope; sessions through 3.am land at 498; **one explicit exception (user, 2026-09-10 ~22:30): §1.7.s popular-imagination frontier machines, 16 cards above the cap → 514 (extended from 9 at ~22:50)** — (lateral expansion for knowledge-graph substrate depth — §1.7 18-cluster expansion). MVP_PLAN.md §1.6 range 200-500.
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

## 1.7 Batch 3 lateral expansion (~250 cards → cumulative ~485; ≤500 per MVP_PLAN.md §1.6)

Per user direction 2026-05-27 (revised 2026-05-27 mid-Batch-3): Phase 1's seed corpus is the knowledge-graph substrate for the Prime Radiant. Cluster coverage breadth matters more than hitting brief §1's nominal ~360 number. Expansion authorized to ≤500 cards. Clusters below were composed via lateral-lens enumeration: geography (non-Western coverage), cultural-cosmological-ritual machinery, care-reproduction, biophysical-agronomic, criminal-shadow, subaltern-resistance, ecclesiastical-detail, knowledge-epistemic-infrastructure, surveillance-security, gift-reciprocity, trader-diasporas, space-substrate, Paths-as-corridors, cartel-think-tank-foundation.

**MANDATORY PRE-FLIGHT ERA-VERIFICATION (root-cause fix for iter 3.m supervisor-side mislabeling)**: every cross-era target id named in this file is suffixed with its on-disk era tag `[MM]` / `[DM]` / `[LM]`. **Per-session supervisors composing dispatch prompts MUST**:

1. For every on-disk target referenced as cross-era in a dispatch prompt, run `grep -h "^parent_machine:" data/cards/<id>.yaml` to confirm the actual era; do NOT trust the era hint from prose framing or this file's tag alone.
2. Or run inline `uv run python -c "import yaml; print(yaml.safe_load(open('data/cards/<id>.yaml'))['parent_machine'])"` as a one-shot check per target.
3. Pre-declare every cross-era target with explicit era-tag inline in the dispatch prompt's C2 block.

Iter 3.m surfaced 4 §12.1.6 HARD-FAILs (21% incidence) because the supervisor mis-labeled 3 MM targets (`bretton-woods-system-1944` MM, `post-humboldtian-research-university-1810` MM, `us-new-deal-admin-state-1933` MM) as DM in dispatch prompts. The pre-flight check above closes that failure mode.

**Cluster-order sequencing**: §1.7.a → §1.7.b → ... → §1.7.r in alphabetical order. Per-session supervisor picks next 5-10 unfilled cards from the next-incomplete cluster. Cards listed are **exemplar seeds** — the supervisor may substitute close-equivalents when research surfaces a better-fit anchor. Era-tags reflect intended era at authoring time (will be the `parent_machine` field value).

Target distribution to reach cumulative ~485 from current 234:
- Additional MM cards (§1.7.a): ~50
- Additional DM cards (§1.7.b): ~32
- Additional Instance cards (§1.7.c): ~40
- Additional Place cards (§1.7.d): ~22
- Additional LM-Day mid-stage cards (§1.7.e): ~25
- Cultural-cosmological-ritual (§1.7.f): ~25
- Care-reproduction-household (§1.7.g): ~15
- Biophysical-agronomic-material (§1.7.h): ~22
- Criminal-shadow-economy (§1.7.i): ~12
- Subaltern-resistance-liberation (§1.7.j): ~22
- Ecclesiastical-spiritual-detail (§1.7.k): ~15
- Knowledge-epistemic-infrastructure (§1.7.l): ~15
- Surveillance-security-private-military (§1.7.m): ~14
- Gift-reciprocity-non-market (§1.7.n): ~12
- Trader-diaspora-networks (§1.7.o): ~8
- Space-extra-terrestrial-substrate (§1.7.p): ~10
- Paths-as-corridors (§1.7.q): ~45
- Cartel-coordination-think-tank-foundation (§1.7.r): ~15
- **Total**: ~252 → cumulative ~486, just inside MVP_PLAN.md §1.6 500 cap.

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

### §1.7.a-e geographic expansion (~95 cards added across existing clusters per 2026-05-27 user direction)

The original §1.7.a-e clusters above are Euro/Western-anchored. Adding the following to each, with explicit non-Western coverage. Era-tags inline.

**§1.7.a MM expansion (+20)** — pre-modern non-European empires + religious orders missed:

- `machine:mali-empire-mansa-musa-1312` [MM] (Mali apogee Hajj 1324; gold-Sahel-trade)
- `machine:songhai-empire-askia-1493` [MM] (Songhai successor of Mali; Timbuktu-scholarship apex)
- `machine:aksum-solomonic-ethiopia-1270` [MM] (Solomonic dynasty + Ethiopian-Orthodox-Christianity Tewahedo)
- `machine:kingdom-of-kongo-1390` [MM] (Manikongo + Atlantic-slave-trade entanglement)
- `machine:zulu-impi-mfecane-1816` [MM] (Shaka Zulu impi military reform; Mfecane diaspora)
- `machine:aztec-mexica-tribute-1428` [MM] (Aztec Triple Alliance; tribute-extraction-motor)
- `machine:inca-mit-a-ayllu-1438` [MM] (Inca empire mit'a labor-tax + ayllu kin-economy; Qhapaq-Ñan road)
- `machine:vijayanagara-empire-1336` [MM] (South Indian Hindu empire pre-Mughal counterweight)
- `machine:khmer-angkor-temple-state-802` [MM] (Khmer hydraulic temple-state; Angkor Wat)
- `machine:srivijaya-maritime-thalassocracy-650` [MM] (Sumatran maritime trade empire; Buddhist Nalanda link)
- `machine:majapahit-maritime-1293` [MM] (Javanese maritime empire; successor to Srivijaya thalassocracy)
- `machine:mongol-yuan-pax-mongolica-1206` [MM] (Mongol empire trans-Eurasian-trade-pacification)
- `machine:mamluk-egypt-bahri-1250` [MM] (Mamluk-Sultanate Egypt + Levant; slave-soldier-elite system)
- `machine:safavid-persia-twelver-1501` [MM] (Safavid empire; Twelver-Shia state-religion fusion)
- `machine:cossack-hetmanate-zaporozhian-1649` [MM] (Cossack military-democratic frontier polity)
- `machine:tibetan-ganden-phodrang-1642` [MM] (Tibetan Buddhist-theocratic government under Dalai Lama)
- `machine:korean-joseon-yangban-1392` [MM] (Joseon Korea yangban aristocracy + Confucian-bureaucratic exam)
- `machine:mongol-yam-relay-postal-1226` [MM] (Mongol Yam postal-relay; pre-modern info-substrate; could also be Path)
- `machine:potosi-silver-mountain-1545` [MM] (Cerro Rico silver extraction + mit'a-labor-conscription; financed Habsburg + Asian-silver flow)
- `machine:bantu-iron-age-expansion-1000bce` [MM] (Bantu agricultural-iron-working expansion across sub-Saharan Africa; demographic-substrate)

**§1.7.b DM expansion (+15)** — non-Western DM firms:

- `machine:naspers-prosus-media-holding-1915` [DM] (South African media; Tencent $32M→$200B stake; Prosus 2019 split)
- `machine:mtn-pan-african-telco-1994` [DM] (MTN South African pan-African mobile leapfrog)
- `machine:safaricom-mpesa-platform-2007` [DM] (Kenya M-Pesa mobile-money substrate; ~50M users)
- `machine:tata-group-conglomerate-1868` [DM] (Tata Indian conglomerate; salt-to-software diversified)
- `machine:reliance-industries-jio-2016` [DM] (Reliance Jio 4G mobile-data revolution India)
- `machine:petrobras-brazil-deepwater-1953` [DM] (Petrobras state-energy-firm; pre-salt-deepwater)
- `machine:vale-iron-mining-1942` [DM] (Vale Brazil iron-ore export; commodity-supercycle exposure)
- `machine:embraer-brazil-aviation-1969` [DM] (Embraer regional-jet aviation; state-firm-to-private)
- `machine:aramco-saudi-oil-1933` [DM] (Saudi Aramco state-oil-firm; geopolitical-energy-anchor)
- `machine:saudi-pif-sovereign-wealth-1971` [DM] (Saudi Public Investment Fund; Vision-2030 capital)
- `machine:temasek-singapore-sovereign-1974` [DM] (Singapore Temasek + GIC sovereign-wealth model)
- `machine:khazanah-malaysia-sovereign-1993` [DM] (Khazanah Malaysian sovereign-wealth)
- `machine:byd-ev-automotive-1995` [DM] (BYD China EV + battery; Tesla rival at scale)
- `machine:xiaomi-iot-ecosystem-2010` [DM] (Xiaomi Chinese IoT + smartphone affordable-tech)
- `machine:nubank-brazil-digital-bank-2013` [DM] (Nubank Brazil DM challenger-bank; LatAm fintech apex)

**§1.7.c Instances expansion (+10)** — non-Western DM/LM named instances:

- `machine:grameen-bank-yunus-1983` [DM] (Grameen Bank Bangladesh; microcredit instance of cooperative-platform-class-precursor)
- `machine:sewa-self-employed-women-1972` [DM] (SEWA India Ela Bhatt; informal-women-workers-union)
- `machine:shofco-kibera-2004` [DM] (Shining Hope for Communities Kenya; Kennedy Odede)
- `machine:bolsa-familia-brazil-2003` [DM] (Bolsa Família conditional-cash-transfer; Lula PT)
- `machine:nrega-india-rural-2005` [DM] (National Rural Employment Guarantee Act India)
- `machine:khan-academy-instance-2008` [DM] (Khan Academy free-online-education instance)
- `machine:bandung-conference-instance-1955` [MM] (Bandung Asian-African Conference; Non-Aligned-Movement origin)
- `machine:wangari-maathai-greenbelt-1977` [DM] (Green Belt Movement Kenya; tree-planting + women-empowerment)
- `machine:zapatista-caracoles-instance-1994` [LM] (Zapatista EZLN autonomous-municipalities Chiapas)
- `machine:standing-rock-nodapl-2016` [LM] (Standing Rock Sioux NoDAPL indigenous-pipeline-resistance)

**§1.7.d Places expansion (+15)** — non-Western Places + missing Euro-pre-modern hubs:

- `place:genoa-1300-1500` [MM] (Braudel hub-1; Mediterranean banking-galley pre-Venice)
- `place:bruges-1350-1500` [MM] (Braudel hub-2; Hanseatic-Flemish cloth-wool fairs)
- `place:florence-1300-1500` [MM] (Medici banking + Renaissance Place)
- `place:lisbon-1500-1580` [MM] (Portuguese entrepôt pre-Antwerp; cape-route)
- `place:paris-1850-1930` [MM] (Haussmann Paris MM-Day continental apex)
- `place:berlin-1871-1914` [MM] (Wilhelmine Berlin German-Empire industrial + military)
- `place:istanbul-constantinople-330-1453` [MM] (Byzantine + Ottoman dual-era capital)
- `place:lagos-2000-2025` [DM] (Lagos megacity; Nollywood + fintech + petro-state)
- `place:cairo-1800-2025` [MM-to-DM] (Cairo Levantine apex + DM regional-financial-MENA; parent_machine=DM)
- `place:nairobi-2000-2025` [DM] (Nairobi M-Pesa origin + East-African tech hub; Silicon-Savannah)
- `place:johannesburg-1886-2025` [MM-to-DM] (Witwatersrand-gold + post-apartheid financial; parent_machine=DM)
- `place:mumbai-1850-2025` [MM-to-DM] (Bombay-cotton-textile + Bollywood + financial; parent_machine=DM)
- `place:bangalore-bengaluru-1990-2025` [DM] (Bangalore IT-outsourcing + Tata + Infosys hub)
- `place:jakarta-1990-2025` [DM] (Jakarta megacity SEA-hub; Indonesia-archipelago capital)
- `place:mexico-city-1500-2025` [MM-to-DM] (Mexico-City Tenochtitlan → colonial-viceroyalty → DM-megacity; parent_machine=DM)

**§1.7.e LM-Day expansion (+12)** — non-Western LM coordination:

- `machine:ubuntu-cooperatives-southern-africa-class` [LM] (Ubuntu philosophy operationalized in southern-African cooperatives)
- `machine:buen-vivir-andean-coordination-class` [LM] (Andean Buen-Vivir Bolivia/Ecuador Plurinational; post-extractivism)
- `machine:swadeshi-postdevelopment-india-class` [LM] (Indian post-development village-economy revival; Schumacher inheritance)
- `machine:community-radio-india-class` [LM] (Community-radio LM info-substrate India + Latin-America)
- `machine:african-feminist-collective-class` [LM] (AWDF + Solidaridad Mujeres; pan-African feminist coordination)
- `machine:indigenous-data-sovereignty-class` [LM] (CARE-principles + GIDA + Maori-data-sovereignty)
- `machine:pacific-climate-resilience-network-class` [LM] (PIF-Pacific-Islands-Forum climate-resilience coordination)
- `machine:agroforestry-cooperative-class` [LM] (Agroforestry-collectives; LM-Day distributed-ag)
- `machine:land-back-coalition-class` [LM] (Indigenous land-return coordination; LandBack movement)
- `machine:degrowth-policy-collective-class` [LM] (LM-Day post-growth policy coordination)
- `machine:climate-emergency-org-class` [LM] (Climate-emergency-coordination LM-Day)
- `machine:extinction-rebellion-network-class` [LM] (LM-Day direct-action climate-coordination)

---

### §1.7.f — Cultural / cosmological / ritual / festival machines (~25)

Civilizational machines we currently ignore by treating "machine = formal institution". These coordinate massive throughputs, persist across centuries, and modulate other machines.

**Calendar systems (8)**:
- `machine:gregorian-calendar-1582` [MM] (Gregorian; Catholic-reform replacing Julian; global hegemonic)
- `machine:hijri-islamic-calendar-622` [MM] (Hijri lunar; Mecca-Medina pilgrimage timing)
- `machine:hindu-vedic-panchanga-calendar-class` [MM] (Hindu panchanga; lunisolar; ritual + agricultural)
- `machine:mayan-long-count-calendar-class` [MM] (Mayan Long Count; cyclical-cosmological)
- `machine:chinese-lunisolar-calendar-class` [MM] (Chinese lunar; New-Year + 24-solar-terms)
- `machine:persian-jalali-calendar-1079` [MM] (Persian Jalali; Khayyam-era astronomical precision)
- `machine:ethiopian-coptic-calendar-class` [MM] (Ethiopian + Coptic; 13-month year)
- `machine:hebrew-jewish-calendar-class` [MM] (Hebrew lunisolar; Talmudic-fixed)

**Festival / ritual-event machines (8)**:
- `machine:olympic-games-modern-1896` [MM] (IOC modern Olympics; 4-year-cycle; geopolitical-soft-power)
- `machine:fifa-world-cup-1930` [MM] (FIFA quadrennial; football-global-stage)
- `machine:kumbh-mela-12-yearly-class` [MM] (Hindu Kumbh Mela; ~120M pilgrims; largest periodic human gathering)
- `machine:hajj-saudi-administration-class` [MM] (Hajj Saudi-administration of Mecca; ~2-3M annual pilgrims)
- `machine:lunar-new-year-coordination-class` [MM] (Chinese New Year global-diaspora-coordination; world's largest annual migration)
- `machine:carnival-rio-trinidad-class` [MM] (Carnival Brazil + Trinidad; samba-schools + steel-bands)
- `machine:day-of-the-dead-dia-de-muertos-class` [MM] (Mexican Día de Muertos; pre-Columbian + Catholic syncretism)
- `machine:eid-al-fitr-coordination-class` [MM] (Eid al-Fitr global-Muslim-coordination)

**Storytelling / film-industry pipelines (5)**:
- `machine:hollywood-studio-system-1920` [MM] (Hollywood studio system; mass-cultural-narrative-export)
- `machine:bollywood-mumbai-cinema-1913` [MM] (Bollywood Hindi-film-industry; world's largest film-output)
- `machine:nollywood-nigerian-cinema-1992` [DM] (Nollywood Nigeria; direct-to-video-then-streaming; ~2500/yr)
- `machine:hong-kong-cinema-shaw-1958` [MM] (Hong Kong cinema Shaw Brothers + Golden Harvest; kung-fu + noir export)
- `machine:k-pop-trainee-system-sm-1995` [DM] (K-pop SM/YG/JYP trainee-pipeline; Korean-soft-power)

**Cuisine substrates (4)** — cuisines as machines (coordinating ingredient supply chains + restaurant networks + culinary-school pipelines):
- `machine:italian-cuisine-substrate-class` [MM] (Italian cuisine as systemic export; pasta-pizza global)
- `machine:chinese-cuisine-eight-regional-substrate-class` [MM] (Chinese 8-regional cuisines; diaspora-pipelines)
- `machine:indian-mughlai-cuisine-substrate-class` [MM] (Indian + Mughlai cuisine; diaspora-export)
- `machine:japanese-washoku-substrate-class` [MM] (Japanese washoku; UNESCO-inscribed; sushi-global)

### §1.7.g — Care / reproduction / household machines (~15)

Long-ignored substrate that does most of the actual reproductive labor of civilizational machines.

- `machine:gaokao-chinese-college-exam-1952` [MM] (Chinese Gaokao; 12M annual takers; meritocratic-pressure-cooker)
- `machine:jee-iit-indian-engineering-exam-1961` [MM] (Indian IIT-JEE; tech-meritocracy-funnel)
- `machine:hagwon-korean-cram-school-class` [DM] (Korean Hagwon private-tutoring; structural after-school)
- `machine:juku-japanese-cram-school-class` [DM] (Japanese juku/yobikō; ~80% middle-school participation)
- `machine:grandes-ecoles-concours-france-1794` [MM] (French Grandes-Écoles concours; technocratic-elite-selection)
- `machine:filipina-ofw-domestic-worker-network-1974` [DM] (Filipina-OFW global-domestic-labor; Bagong-Bayani export)
- `machine:dowry-system-south-asia-class` [MM] (Dowry as institutional substrate India + Pakistan + Nepal)
- `machine:hindu-marriage-act-india-1955` [DM] (Hindu Marriage Act India; codification + reform)
- `machine:gay-marriage-legalization-2015-class` [DM] (LGBT marriage-equality movement → state-recognition)
- `machine:bismarckian-pflegeversicherung-1995` [DM] (German long-term-care-insurance Pflegeversicherung)
- `machine:nhs-uk-national-health-service-1948` [MM] (British NHS post-WWII universal healthcare)
- `machine:cuban-medical-internationalism-class` [DM] (Cuba medical-doctor-export + medical-internationalism)
- `machine:singaporean-medisave-1984` [DM] (Singapore Medisave compulsory-medical-savings)
- `machine:indian-aanganwadi-childcare-1975` [DM] (Indian Aanganwadi child-nutrition + early-care system)
- `machine:ivf-clinic-reproductive-economy-class` [DM] (IVF + surrogacy + cross-border-reproductive-tourism)

### §1.7.h — Biophysical / agronomic / material machines (~22)

Crops, livestock, water, mining systems treated as civilizational machines.

**Crops as machines (8)**:
- `machine:rice-paddy-east-asia-class` [MM] (East-Asian rice-paddy; wet-rice-civilizational-substrate)
- `machine:maize-mesoamerica-class` [MM] (Mesoamerican maize triad; columbian-exchange-spread)
- `machine:potato-andean-then-irish-class` [MM] (Potato Andean origin + Irish-famine-1845 + global-spread)
- `machine:wheat-mediterranean-class` [MM] (Wheat Mediterranean + temperate-agricultural-staple)
- `machine:sugar-cane-caribbean-plantation-class` [MM] (Caribbean sugar plantation; slavery-substrate; triangular-trade)
- `machine:cotton-american-south-plantation-1793` [MM] (American-South cotton plantation post-Eli-Whitney-gin)
- `machine:opium-bengal-china-trade-class` [MM] (Bengal-grown opium + Chinese market; Opium-Wars)
- `machine:coffee-ethiopian-then-brazilian-colombian-class` [MM] (Coffee Ethiopian-origin + Brazilian/Colombian plantation)

**Livestock systems (3)**:
- `machine:cattle-american-great-plains-class` [MM] (American-Great-Plains cattle + barbed-wire-enclosure)
- `machine:tyson-broiler-chicken-system-1935` [DM] (Tyson Foods broiler-chicken vertical-integration)
- `machine:factory-fishing-fleet-class` [DM] (Industrial-factory-fishing; ocean-extraction-collapse)

**Water systems (5)**:
- `machine:mesopotamian-canal-irrigation-class` [MM] (Mesopotamian Tigris-Euphrates canal-irrigation; first hydraulic-civilization)
- `machine:aztec-chinampas-floating-gardens-class` [MM] (Aztec chinampas Lake Texcoco; high-density floating-agriculture)
- `machine:persian-qanat-underground-class` [MM] (Persian qanat underground water-conduit; arid-region-substrate)
- `machine:tang-grand-canal-china-605` [MM] (Tang Grand Canal Beijing-Hangzhou; longest pre-modern canal)
- `machine:california-water-project-1960` [MM] (California State Water Project; Owens-Valley + Colorado-River appropriation)

**Mining / extraction (4)**:
- `machine:witwatersrand-gold-mining-1886` [MM] (South African gold; Anglo American Corp + apartheid-labor-system)
- `machine:congolese-cobalt-mining-class` [DM] (DRC Congo cobalt; battery-supply-chain; artisanal-mining)
- `machine:australian-iron-ore-pilbara-class` [DM] (Australian iron-ore Pilbara; China-export-dependency)
- `machine:chilean-copper-chuquicamata-class` [MM] (Chilean copper Chuquicamata + Codelco; resource-nationalism)

**Land / forest (2)**:
- `machine:enclosure-acts-uk-1604-1914` [MM] (UK Enclosure Acts; commons-to-private-property primitive-accumulation)
- `machine:brazilian-amazon-cattle-frontier-class` [DM] (Brazilian Amazon cattle + soy + deforestation frontier)

### §1.7.i — Criminal / shadow-economy machines (~12)

Load-bearing for many DM-era stories; ignoring them produces a sanitized corpus.

- `machine:sinaloa-cartel-narcotraffic-1989` [DM] (Sinaloa Cartel Mexico; cocaine + fentanyl + heroin trafficking)
- `machine:medellin-cartel-pablo-escobar-1976` [DM] (Medellín Cartel Colombia 1970s-80s; cocaine origin-flow)
- `machine:italian-mafia-cosa-nostra-class` [MM] (Italian-American Cosa Nostra; commission-structure; labor-racketeering)
- `machine:yakuza-japanese-bōryokudan-class` [MM] (Japanese yakuza; Kumicho-syndicate-tradition)
- `machine:triads-hong-kong-chinese-class` [MM] (Triads Hong Kong + diaspora; 14K + Sun-Yee-On + Wo-Shing-Wo)
- `machine:russian-bratva-organized-crime-1991` [DM] (Russian Bratva post-USSR-collapse; vor-v-zakone)
- `machine:hawala-islamic-financial-network-class` [MM] (Hawala trust-based-money-transfer; pre-modern + persistent)
- `machine:offshore-tax-haven-cayman-bvi-class` [DM] (Cayman + BVI + Panama offshore-finance; secrecy-jurisdictions)
- `machine:russian-laundromat-money-laundering-2008` [DM] (Russian Laundromat $20B Moldovan-scheme; instance machine)
- `machine:conti-ransomware-collective-2020` [DM] (Conti ransomware-as-a-service; Russian-state-aligned)
- `machine:lazarus-group-north-korean-apt-class` [DM] (Lazarus DPRK state-cyber; cryptocurrency-theft funding)
- `machine:wildlife-trafficking-network-class` [DM] (Wildlife trafficking; ivory + rhino-horn + pangolin)

### §1.7.j — Subaltern / resistance / liberation machines (~22)

Movements that altered the trajectory of state machines. Currently we have a handful (Quakers, Owenites, Socialist International, Mutual-Aid LM) — adding the substrate.

**Slave / Maroon resistance (4)**:
- `machine:palmares-quilombo-brazil-1605` [MM] (Quilombo dos Palmares Brazil; ~100 years autonomous-Maroon-republic)
- `machine:jamaica-maroons-windward-leeward-class` [MM] (Jamaica Maroons + Leeward + Windward Treaty 1740)
- `machine:saramaccan-suriname-maroons-class` [MM] (Suriname Saramaccan Bush-Negroes treaty 1762)
- `machine:underground-railroad-1830` [MM] (US Underground Railroad anti-slavery escape-network)

**Anti-colonial / independence (5)**:
- `machine:indian-national-congress-inc-1885` [MM] (INC; pre-independence + post-independence ruling party)
- `machine:vietnamese-viet-minh-1941` [MM] (Viet Minh Ho Chi Minh; anti-French → anti-American)
- `machine:algerian-fln-1954` [MM] (Algerian FLN war-of-independence 1954-1962)
- `machine:cuban-26-of-july-movement-1953` [DM] (Cuban M-26-7 Castro; barbudos guerrilla-to-state)
- `machine:african-national-congress-anc-1912` [MM] (South African ANC; founding-to-Mandela-presidency 1994)

**Civil-rights infrastructure (3)**:
- `machine:naacp-civil-rights-1909` [MM] (NAACP; W.E.B. Du Bois; legal-strategy)
- `machine:sncc-snic-1960` [MM] (Student Nonviolent Coordinating Committee + SCLC)
- `machine:black-panther-party-1966` [MM] (Black Panthers; armed self-defense + survival programs)

**Indigenous rights / land-back (3)**:
- `machine:american-indian-movement-aim-1968` [MM] (AIM US; Wounded-Knee 1973 + Trail-of-Broken-Treaties)
- `machine:idle-no-more-canada-2012` [LM] (Idle No More Canada; Indigenous-led; Theresa Spence hunger strike)
- `machine:un-drips-indigenous-2007` [DM] (UN Declaration on Rights of Indigenous Peoples 2007)

**Feminist / LGBT / disability (4)**:
- `machine:wspu-suffragettes-uk-1903` [MM] (Women's Social and Political Union UK; militant suffragette)
- `machine:ni-una-menos-argentina-2015` [LM] (Ni Una Menos Argentine feminist-coordination; spread Latin-America)
- `machine:stonewall-act-up-lgbt-1969` [DM] (Stonewall + ACT-UP; LGBT-rights infrastructure)
- `machine:ada-uncrpd-disability-rights-1990` [DM] (ADA 1990 + UNCRPD 2006; disability-rights legal frame)

**Trade unions / class-struggle (3)**:
- `machine:iww-wobblies-1905` [MM] (Industrial Workers of the World; one-big-union)
- `machine:south-african-cosatu-1985` [DM] (COSATU South Africa; anti-apartheid + post-apartheid labor)
- `machine:indian-aituc-citu-trade-union-class` [MM] (Indian AITUC + CITU + INTUC; pluralized labor)

### §1.7.k — Ecclesiastical / spiritual-administration machines (~15)

Religious-institutional administration beyond what we have. Each is a working machine with throughputs, lineage, and cross-era couplings.

- `machine:talmud-yeshiva-system-class` [MM] (Talmud-Yeshiva system; rabbinic-scholarly-economy)
- `machine:shariah-madrasah-system-class` [MM] (Shari'a + Madrasah Islamic legal-pedagogical)
- `machine:hindu-brahmin-vedic-system-class` [MM] (Hindu Brahmin-Vedic scholarly + ritual)
- `machine:tibetan-monastic-geluk-1409` [MM] (Tibetan Geluk + Sakya + Nyingma + Karma orders)
- `machine:daoist-temples-zhengyi-quanzhen-class` [MM] (Daoist Zhengyi + Quanzhen orders; Chinese folk-religion)
- `machine:sufi-tariqas-naqshbandi-class` [MM] (Sufi Naqshbandi + Qadiri + Chishti + Mevlevi orders)
- `machine:lds-mormon-salt-lake-1830` [MM] (LDS Church Salt Lake organization; missionary-system)
- `machine:jehovahs-witnesses-watch-tower-1879` [MM] (Watch Tower Bible & Tract Society; door-to-door)
- `machine:bahai-administrative-order-1844` [MM] (Bahá'í Universal House of Justice Haifa; global-unity)
- `machine:soka-gakkai-japan-1930` [DM] (Soka Gakkai Japanese-Buddhist + Komeito political-coordination)
- `machine:iskcon-hare-krishna-1966` [DM] (ISKCON Bhaktivedanta Hare Krishna; global-distribution)
- `machine:falun-gong-1992` [DM] (Falun Gong qigong + Chinese-state-suppression + global-diaspora)
- `machine:vatican-holy-year-jubilee-administration-class` [MM] (Vatican Jubilee + pilgrimage-administration)
- `machine:sikh-khalsa-panth-1699` [MM] (Sikh Khalsa Guru Gobind Singh; military-spiritual-order)
- `machine:cao-dai-vietnamese-syncretism-1926` [MM] (Cao Đài Vietnamese syncretic-religion; Tay Ninh-Holy-See)

### §1.7.l — Knowledge / epistemic-infrastructure machines (~15)

Beyond universities/sciences already covered. Translation networks, libraries, archives, standards.

- `machine:bayt-al-hikma-abbasid-translation-832` [MM] (Bayt al-Hikma Baghdad; Greek-to-Arabic + Persian-Indian)
- `machine:toledo-school-of-translators-1085` [MM] (Toledo Christian + Muslim + Jewish translation 12thC)
- `machine:lxx-septuagint-jewish-greek-3bc` [MM] (Septuagint LXX; Hebrew-to-Greek; Alexandrian-Jewish)
- `machine:library-of-alexandria-3bc` [MM] (Library of Alexandria; Mouseion; ancient knowledge-cluster)
- `machine:cairo-geniza-1000` [MM] (Cairo Geniza repository; medieval-Mediterranean-Jewish documents)
- `machine:dunhuang-mogao-cave-manuscripts-class` [MM] (Dunhuang Mogao Caves; Tang-era Silk-Road manuscripts)
- `machine:timbuktu-manuscripts-mali-class` [MM] (Timbuktu Sankore + private library manuscripts; Mali-Songhai scholarship)
- `machine:nalanda-buddhist-university-427` [MM] (Nalanda Mahavihara India; Buddhist + secular-scholarship)
- `machine:bletchley-park-cryptanalysis-1939` [MM] (Bletchley Park WWII cryptanalysis; Enigma; Turing)
- `machine:diffie-hellman-rsa-public-key-1976` [DM] (Diffie-Hellman + RSA public-key cryptography)
- `machine:iso-international-standards-1947` [MM] (ISO; international-standards-coordination)
- `machine:ieee-electrical-electronics-standards-1963` [MM] (IEEE; electrical-electronics-standards)
- `machine:bipm-weights-measures-paris-1875` [MM] (BIPM Bureau International des Poids et Mesures)
- `machine:panini-sanskrit-grammar-class` [MM] (Pāṇini Aṣṭādhyāyī Sanskrit-grammar; ~500BCE)
- `machine:oed-oxford-english-dictionary-1857` [MM] (OED descriptive-lexicography; reading-program)

### §1.7.m — Surveillance / security / private-military machines (~14)

- `machine:chinese-social-credit-system-2014` [DM] (Chinese Social Credit; local-pilot-then-national)
- `machine:indian-aadhaar-biometric-id-2009` [DM] (Aadhaar UIDAI biometric-ID; ~1.3B enrollees)
- `machine:us-nsa-section-702-surveillance-2008` [DM] (NSA Section-702 + Five-Eyes signals-intelligence)
- `machine:five-eyes-anglo-intelligence-1946` [MM] (UKUSA Five Eyes; UK + US + CA + AU + NZ)
- `machine:kgb-fsb-svr-russian-intelligence-class` [MM] (KGB→FSB+SVR Russian intelligence)
- `machine:mossad-aman-shin-bet-israeli-intelligence-class` [MM] (Mossad + Aman + Shin Bet)
- `machine:isi-pakistani-intelligence-1948` [MM] (ISI Inter-Services Intelligence Pakistan)
- `machine:raw-india-research-analysis-1968` [MM] (RAW India external intelligence)
- `machine:mss-china-state-security-1983` [DM] (MSS Ministry of State Security PRC)
- `machine:blackwater-academi-pmc-1997` [DM] (Blackwater→Academi private-military-contractor)
- `machine:wagner-group-russian-pmc-2014` [DM] (Wagner Group Russian-state-aligned PMC; Prigozhin)
- `machine:executive-outcomes-south-africa-pmc-1989` [DM] (Executive Outcomes South African 1990s PMC)
- `machine:nnsa-us-nuclear-arsenal-stewardship-2000` [DM] (NNSA US-nuclear-arsenal management)
- `machine:khan-network-pakistan-proliferation-1987` [DM] (AQ Khan Network; nuclear-proliferation Pakistan-Iran-Libya-NK)

### §1.7.n — Gift / reciprocity / non-market machines (~12)

- `machine:andean-ayni-reciprocity-class` [MM] (Andean Ayni labor-reciprocity; Inca + persisting)
- `machine:indian-jajmani-caste-occupation-class` [MM] (Indian Jajmani pre-modern caste-occupation reciprocity)
- `machine:potlatch-pacific-northwest-class` [MM] (Potlatch ceremonial-gift-giving; PNW indigenous)
- `machine:kula-ring-trobriand-class` [MM] (Kula Ring Trobriand; Malinowski; shell-necklace + armband exchange)
- `machine:sikh-langar-community-kitchen-class` [MM] (Sikh Langar; free-community-kitchen at Gurudwaras)
- `machine:shtetl-pre-ww2-mutual-aid-class` [MM] (Polish-Jewish shtetl pre-WW2; chevra-kadisha + tzedakah)
- `machine:time-bank-lets-class` [DM] (Time-banks + Local-Exchange-Trading-Systems; non-market exchange)
- `machine:grameen-microfinance-yunus-class` [DM] (Grameen + Bank-of-Poor microfinance; female-borrower-collective)
- `machine:brac-bangladesh-class` [DM] (BRAC Bangladesh; largest-NGO global)
- `machine:m-pesa-mobile-money-coordination-class` [DM] (M-Pesa mobile-money substrate; Safaricom Kenya 2007)
- `machine:wechat-alipay-china-mobile-pay-class` [DM] (WeChat Pay + Alipay China; QR-code-economy)
- `machine:bkash-bangladesh-mobile-money-2011` [DM] (bKash Bangladesh mobile-money + remittance)

### §1.7.o — Trader-diaspora networks (~8)

Long-distance commerce machines persisting across centuries.

- `machine:marwari-gujarati-merchants-class` [MM] (Marwari + Gujarati Indian-merchant-diaspora; Hundi-credit)
- `machine:armenian-trade-diaspora-class` [MM] (Armenian merchant-diaspora Julfan; New Julfa-Iran-network)
- `machine:greek-levantine-trade-diaspora-class` [MM] (Greek Levantine + Pontic + diaspora-merchant-network)
- `machine:hokkien-teochew-overseas-chinese-class` [MM] (Overseas Chinese Hokkien + Teochew + Cantonese-diaspora)
- `machine:lebanese-west-africa-diaspora-class` [MM] (Lebanese-diaspora West Africa; 1860s-present)
- `machine:sephardic-jewish-trade-diaspora-class` [MM] (Sephardic Jews post-1492 expulsion; Amsterdam + Salonika)
- `machine:parsi-zoroastrian-trade-network-class` [MM] (Parsi Zoroastrian-Indian merchant-class; Tata-origin)
- `machine:chinese-hokkien-southeast-asia-class` [MM] (Hokkien Southeast-Asia-network; pre-and-post-colonial)

### §1.7.p — Space / extra-terrestrial substrate machines (~10)

- `machine:nasa-us-space-administration-1958` [MM] (NASA; Apollo-to-Artemis; Space-Shuttle)
- `machine:roscosmos-russian-space-1992` [DM] (Roscosmos; post-Soviet; Soyuz + ISS-partnership)
- `machine:isro-indian-space-research-1969` [DM] (ISRO; Mars Orbiter 2014 + Chandrayaan-3-2023)
- `machine:cnsa-china-space-1993` [DM] (CNSA; Chang'e + Tiangong-station + Mars-Tianwen)
- `machine:esa-european-space-1975` [DM] (ESA; Ariane + Galileo-GNSS + Rosetta)
- `machine:jaxa-japanese-space-2003` [DM] (JAXA; Hayabusa + Akatsuki)
- `machine:iter-international-fusion-2007` [DM] (ITER international-fusion-reactor; Cadarache France)
- `machine:ligo-gravity-wave-detection-2002` [DM] (LIGO; gravity-wave detection 2015-first-detection)
- `machine:cern-particle-physics-1954` [MM] (CERN; LHC; Higgs-boson 2012)
- `machine:square-kilometre-array-ska-2020` [DM] (SKA Africa + Australia; radio-astronomy)

### §1.7.q — Paths-as-corridors cluster (~45)

Path cards are critically thin in the corpus (1 currently). Adding canonical trade/migration/communication/ecological corridors at scale. Every Path requires `is_path: true`, `is_place: false`, `source_id` + `target_id` + `path_type`; `flows_in`/`flows_out` are NOT applicable (those are Place fields per §12.1.12-ext).

**Pre-modern overland / maritime trade corridors (12)**:
- `path:trans-saharan-gold-salt-route-700-1500` [MM] (Trans-Saharan; Ghana/Mali/Songhai → Mediterranean)
- `path:indian-ocean-monsoon-network-100-1500` [MM] (Indian Ocean monsoon; Swahili → Arabia → Gujarat → Malabar → Spice Islands)
- `path:manila-galleon-acapulco-route-1565-1815` [MM] (Manila Galleon; Acapulco ↔ Manila ↔ Fujian)
- `path:hajj-pilgrimage-mecca-medina-630-present` [MM] (Hajj corridor; cross-era persistent)
- `path:trans-atlantic-triangular-trade-1500-1850` [MM] (Triangular Trade; Europe → W-Africa → Americas → Europe)
- `path:bantu-expansion-corridor-1000bce-1500` [MM] (Bantu agricultural-iron-working expansion; demographic)
- `path:trans-pacific-polynesian-wayfinding-1000bce-1300` [MM] (Polynesian Lapita expansion; Hawaii/Aotearoa/Rapa-Nui)
- `path:silk-road-mongol-overland-1206-1368` [MM] (Mongol overland Silk Road; Pax Mongolica)
- `path:mongol-yam-relay-postal-network-1226` [MM] (Mongol Yam postal-relay; pre-modern info-substrate)
- `path:roman-via-system-class` [MM] (Roman Via Appia + Egnatia + Aurelia + Augusta network)
- `path:inca-qhapaq-nan-road-network-class` [MM] (Inca Qhapaq Ñan ~40000km road-network)
- `path:trans-saharan-slave-route-700-1900` [MM] (Trans-Saharan slave trade; distinct from gold-salt)

**MM-Day rail / canal / sea corridors (10)**:
- `path:hanseatic-baltic-north-sea-trade-1356-1669` [MM] (Hanseatic League routes; Lübeck-Hamburg-Bergen-Novgorod)
- `path:suez-canal-corridor-1869-as-path` [MM] (Suez Canal corridor; Mediterranean-Red-Sea)
- `path:panama-canal-corridor-1914-as-path` [MM] (Panama Canal corridor; Atlantic-Pacific)
- `path:cape-of-good-hope-route-1488-present` [MM] (Cape Route; Portuguese around southern-Africa; persistent)
- `path:potosi-seville-silver-flow-1545-1700` [MM] (Potosí silver via Lima/Cartagena to Seville; Atlantic-silver)
- `path:berlin-baghdad-railway-1903-1940` [MM] (Berlin-Baghdad Railway; geopolitical-pre-WWI)
- `path:cape-cairo-rhodes-railway-class` [MM] (Cecil Rhodes Cape-Cairo railway vision; partial-build)
- `path:trans-american-transcontinental-railroad-1869` [MM] (US Trans-Continental Railroad; Promontory Point)
- `path:trans-siberian-railway-corridor-1916-as-path` [MM] (Trans-Siberian; Moscow-Vladivostok ridable corridor)
- `path:underground-railroad-anti-slavery-network-1830` [MM] (Underground Railroad; escape-corridor)

**DM physical-infrastructure Paths (10)**:
- `path:internet-undersea-cable-system-1858-present` [DM] (Undersea-cable trans-Atlantic + trans-Pacific + Indian-Ocean trunks)
- `path:global-container-shipping-routes-1956-present` [DM] (Container-shipping Suez + Panama + Cape circuits)
- `path:airline-hub-spoke-network-class` [DM] (Hub-spoke airline network; ATL + DXB + HKG + LHR + ORD nodes)
- `path:air-cargo-fedex-dhl-network-1971` [DM] (FedEx + DHL air-cargo networks; overnight-global-delivery)
- `path:high-speed-rail-shinkansen-tgv-crh-1964` [DM] (High-speed rail Shinkansen→TGV→CRH; passenger-rail-renaissance)
- `path:global-pipeline-oil-gas-network-class` [DM] (Global pipeline network; Nord-Stream + Druzhba + TAPI + Keystone)
- `path:trans-atlantic-fiber-backbone-class` [DM] (Trans-Atlantic fiber backbone; replaces Cable-Atlantic-1858)
- `path:ten-t-eu-trans-european-network-1996` [DM] (TEN-T EU trans-European transport network)
- `path:belt-road-corridor-2013-as-path` [DM] (BRI corridors; six-Silk-Road-Economic-Belt segments)
- `path:trans-pacific-trans-shipping-route-class` [DM] (Trans-Pacific shipping; China → US-West-Coast)

**Pilgrimage / migration / information corridors (6)**:
- `path:camino-de-santiago-9thC` [MM] (Camino de Santiago Galicia-pilgrimage; 9thC-present)
- `path:char-dham-india-pilgrimage-class` [MM] (Char Dham Hindu pilgrimage; Yamunotri-Gangotri-Kedarnath-Badrinath)
- `path:shikoku-88-temple-japan-class` [MM] (Shikoku 88-Temple Buddhist pilgrimage; Kūkai)
- `path:trans-atlantic-cable-1858-information` [MM] (Trans-Atlantic Cable 1858/1866; first-instant-Atlantic-news)
- `path:pony-express-1860-1861` [MM] (Pony Express; St-Joseph-to-Sacramento; 18-month-history)
- `path:central-america-us-climate-migration-corridor-class` [LM] (Central America → US climate-and-violence migration)

**LM-Dawn flow-substrate Paths (4)**:
- `path:federated-fediverse-server-topology-class` [LM] (Fediverse ActivityPub server-federation topology)
- `path:open-source-code-mirror-network-class` [LM] (Open-source code-mirror federation; GitHub + GitLab + Codeberg + Gitea)
- `path:mutual-aid-distribution-pop-up-corridors-class` [LM] (Mutual-aid pop-up distribution corridors; post-disaster)
- `path:yellowstone-to-yukon-ecological-corridor-y2y-1993` [DM] (Y2Y Yellowstone-to-Yukon ecological-connectivity-corridor)

**Submerged / under-acknowledged Paths (3)**:
- `path:zanzibar-east-african-slave-route-700-1900` [MM] (Zanzibar Indian-Ocean slave trade route; distinct from trans-Atlantic)
- `path:hajj-overland-sahel-route-class` [MM] (West African Hajj-overland sub-Saharan-to-Mecca route)
- `path:saharan-uranium-niger-france-class` [DM] (Niger uranium → France-EDF reactor-fuel; post-colonial Françafrique)

### §1.7.r — Cartel / coordination / think-tank / foundation machines (~15)

Soft-coordination machines that operate across formal-institutional lines.

- `machine:debeers-diamond-cartel-1888` [MM] (De Beers; Oppenheimer-family; diamond-supply-control + marketing-machine)
- `machine:opec-petroleum-cartel-1960` [MM] (OPEC; oil-supply-coordination + Saudi/Iran/Iraq/Venezuela axis)
- `machine:basel-bcbs-banking-supervision-1974` [DM] (Basel Committee on Banking Supervision; capital-adequacy-norms)
- `machine:big-four-accounting-cartel-class` [DM] (Deloitte + EY + KPMG + PwC; audit + consulting market-share)
- `machine:k-street-washington-lobbying-class` [MM] (K Street DC corporate-lobbying infrastructure)
- `machine:rand-corporation-1948` [MM] (RAND Corporation; nuclear-doctrine + systems-analysis origin)
- `machine:brookings-institution-1916` [MM] (Brookings Institution; centrist policy)
- `machine:heritage-foundation-1973` [MM] (Heritage Foundation; conservative Project-2025)
- `machine:chatham-house-royal-institute-1920` [MM] (Chatham House Royal Institute International Affairs UK)
- `machine:orf-india-observer-research-foundation-1990` [DM] (ORF India; Mukesh-Ambani-funded Indian policy)
- `machine:saiia-south-african-institute-1934` [MM] (SAIIA South African Institute of International Affairs)
- `machine:gates-foundation-2000` [DM] (Gates Foundation; global-health + agriculture grant-flow)
- `machine:ford-foundation-1936` [MM] (Ford Foundation; democracy + economic-fairness grantmaking)
- `machine:tata-trusts-class` [MM] (Tata Trusts India; oldest-philanthropy-Asia; ~66% of Tata Sons holding)
- `machine:aga-khan-development-network-1967` [DM] (Aga Khan Development Network; Ismaili-led; Central + South Asia + East Africa)

---


### §1.7.s — Popular-imagination frontier machines (16) — **IN SCOPE, above the 500 cap (user, 2026-09-10)**

Added after a 2026-09-10 coverage survey: zero cards mentioned Mars, Artemis, Starship, ITER,
tokamaks, quantum computing, CRISPR, humanoid robots or CERN-as-a-machine, and Bitcoin existed only
as prose in exchange/stablecoin cards. Briefs: `docs/briefs/2026-09-10/AUTHOR-cards-3an.md` (5),
`AUTHOR-cards-3ao.md` (4), `AUTHOR-cards-3ap.md` (4), `AUTHOR-cards-3aq.md` (3); run after 3.am so nuclear banners against NNSA and quantum against
Diffie-Hellman/RSA (3.aj).

- `machine:nasa-us-space-administration-1958` [MM] (NASA; Apollo → Shuttle → ISS → Artemis; commercial crew)
- `machine:cern-particle-physics-1954` [MM] (CERN; LHC + Higgs 2012; WWW by-product)
- `machine:civil-nuclear-power-fleet-class` [MM] (Obninsk 1954–; EDF/Rosatom/CNNC/TVA; TMI/Chernobyl/Fukushima; SMRs as EXTRAP)
- `machine:fusion-energy-programme-class` [DM] (ITER + NIF ignition 2022 + CFS/Helion/TAE)
- `machine:mars-settlement-programme-class` [LM] (Starship + Moon-to-Mars + Tianwen-3; all settlement claims EXTRAP)
- `machine:quantum-computing-lab-class` [DM] (IBM/Google/IonQ/PsiQuantum/USTC; NIST PQC 2024 coupling)
- `machine:crispr-gene-editing-platform-2012` [DM] (Doudna/Charpentier 2012 → Casgevy 2023; Broad-vs-UC; He Jiankui)
- `machine:bitcoin-proof-of-work-network-2009` [DM] (genesis 2009; hashrate/halvings/mining geography)
- `machine:humanoid-robotics-platform-class` [DM] (DRC 2013–; Atlas/Optimus/Figure/Unitree; deployments EXTRAP)

Added by the user at ~22:50 (the topics first skipped):
- `machine:ethereum-smart-contract-network-2015` [DM] (Frontier 2015; DAO fork 2016; the Merge 2022; DeFi)
- `machine:glp-1-obesity-drug-complex-2017` [DM] (Ozempic → Wegovy → Mounjaro/Zepbound; Novo/Lilly; shortages)
- `machine:cultivated-meat-platform-class` [DM] (Post 2013; Singapore 2020; USDA/FDA 2023; state bans 2024)
- `machine:brain-computer-interface-platform-class` [DM] (BrainGate 2004; Neuralink 2024; Synchron; implant counts)
- `machine:flagship-observatory-class` [DM] (Hubble 1990; LIGO 2015; JWST 2021; EHT; Rubin)
- `machine:geoengineering-carbon-removal-class` [LM] (Climeworks Orca 2021; SRM research; no deployment — EXTRAP)
- `machine:longevity-biotech-programme-class` [DM] (Calico 2013; Altos 2022; Hevolution; no approved therapy — EXTRAP)

Still skipped: SKA, lab-grown-organ/xenotransplant, metaverse/VR.

## 1.8 Updated totals & sequencing (revised 2026-05-27 mid-Batch 3.m)

**Updated Batch 3 total**: 92 (original §1.1-§1.4 closed at 3.j) + 6 new (§1.6.a closed at 3.k) + 0 new (§1.6.b edits at 3.l) + 10 new (§1.7.a partial at 3.m: encyclopedie + pre-modern empires + religious orders) + remaining ~242 (§1.7.a-r) = **~350 cards in Batch 3**, cumulative ~485 from current 234.

Phase 1 floor (200 per brief §10) cleared long ago at +285; Phase 1 target (~360 per brief §1) cleared at iter 3.m + ~10 more sessions; Phase 1 ceiling (500 per MVP_PLAN.md §1.6) approached but not crossed.

**Per-session-supervisor sequencing (from 234/360 forward)** — picks next 5-10 from the next-incomplete §1.7.{a..r} cluster in alphabetical order:

- Sessions **3.n / 3.o / 3.p** (~25 cards): continue §1.7.a MM cluster fill (20 non-Western pre-modern + 8 industrial + 4 stock-exchange + 4 atlas-backfill + 6 religious; some overlap allowed where 3.m authored already) → cumulative ~259.
- Sessions **3.q / 3.r / 3.s** (~30 cards): §1.7.b DM cluster (8 social/media + 6 SaaS + 6 fintech + 6 APAC + 4 AI/data + 15 non-Western DM) → cumulative ~289.
- Sessions **3.t / 3.u / 3.v / 3.w** (~40 cards): §1.7.c Instance cluster (15 DM platform + 8 LM + 7 MM-Day + 10 non-Western) → cumulative ~329.
- Sessions **3.x / 3.y** (~22 cards): §1.7.d Place cluster (10 original + 15 non-Western) → cumulative ~351.
- Sessions **3.z / 3.aa** (~25 cards): §1.7.e LM-Day mid-stage cluster (18 original + 12 non-Western LM coordination) → cumulative ~376.
- Sessions **3.ab / 3.ac / 3.ad** (~25 cards): §1.7.f Cultural/cosmological/ritual cluster → cumulative ~401.
- Sessions **3.ae / 3.af** (~15 cards): §1.7.g Care/reproduction/household cluster → cumulative ~416.
- Sessions **3.ag / 3.ah** (~22 cards): §1.7.h Biophysical/agronomic/material cluster → cumulative ~438.
- Session **3.ai** (~12 cards): §1.7.i Criminal/shadow-economy cluster → cumulative ~450.
- Sessions **3.aj / 3.ak** (~22 cards): §1.7.j Subaltern/resistance/liberation cluster → cumulative ~472.
- Session **3.al** (~15 cards): §1.7.k Ecclesiastical/spiritual-administration cluster → cumulative ~487.
- Session **3.am** (~15 cards): §1.7.l Knowledge/epistemic-infrastructure cluster → cumulative ~502 (HALT condition; see §1.8.2 below).
- Session **3.an** (~14 cards): §1.7.m Surveillance/security/private-military cluster — may need re-budget if §1.7.l overshoots 500.
- Session **3.ao** (~12 cards): §1.7.n Gift/reciprocity/non-market cluster.
- Session **3.ap** (~8 cards): §1.7.o Trader-diaspora networks cluster.
- Session **3.aq** (~10 cards): §1.7.p Space-extra-terrestrial cluster.
- Sessions **3.ar / 3.as / 3.at / 3.au / 3.av** (~45 cards): §1.7.q Paths-as-corridors cluster.
- Session **3.aw** (~15 cards): §1.7.r Cartel/think-tank/foundation cluster.
- **Session 3.ax (Batch-3 final close gate)**: full 5-point + whole-corpus audits on cumulative ~485-500 cards. Run the DuckDB raw load per brief §10 item 6 + produce HANDOFF_REPORT.md + rename to `phase-1-DONE-cards/`.

### 1.8.1 Cluster sequencing rules (FIRM)

- **Alphabetical order**: §1.7.a → §1.7.b → ... → §1.7.r. Each cluster fully closed before the next opens. Reason: cluster cohesion + cross-cluster references can assume earlier clusters are on disk.
- **5-10 cards per session**: never more, regardless of how attractive the cluster is. Token-budget guard.
- **No skipping clusters**: even if a cluster looks less load-bearing, walk through it. The user explicitly directed broad coverage.
- **Substitution OK within cluster**: per-session supervisor may swap a listed card id for a close-equivalent if research surfaces a better-fit anchor. Do NOT swap across clusters.

### 1.8.2 HALT condition (500-card ceiling)

If at any point cumulative on-disk ≥ 500, the **next per-session supervisor MUST halt** and write a `USER ESCALATION` row in `research/PROGRESS.md` reporting the cumulative count + the unfilled cluster remainder. Do NOT exceed 500 without user re-authorization (MVP_PLAN.md §1.6 hard ceiling).

### 1.8.3 Cost estimate (revised)

~25-30 more meta-supervisor sessions to close Phase 1 at ~485. Per `prompts/meta-supervisor-prompt.md` cost notes (~$8-15 Sonnet/session + Opus context), total ~$200-450 Sonnet + ~25-30k Opus/session cumulative. Inside MVP_PLAN.md §5 risk-9 ($500 cap).

### 1.8.4 Live patches load-bearing across all §1.7 dispatches

The per-session prompt's embedded constraints block MUST carry every patch listed in `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` §6 ("Live patches"). Confirmed load-bearing after Batch 3.m: Substrate.animate (not biotic) / InstanceRef.instance_id (not id) / PolityScope.planetary (not global) / pace_layer scalar / Substrate.institutional missing → triple-substrate workaround / notes/wave_source rejected on submodels → absorb to description / EmergenceSubtype narrow → describe in prose / Commodity null + [STUB] / liveness_fluctuation_tolerance missing → proxy via coordination_yield_index + self_organized_criticality_proximity / class_parent_id ≠ successor_of (class membership ≠ lineage predecessor) / cross-class-era instances admissible (DM-instance + MM class_parent) / framing-distinct duplicates admissible / multi-coupling on same target_id admissible / Motor enum `appropriative`/`productive` missing → use `pull` for tribute-extraction.

**Post-3.m era-verification mandate (NEW; root-cause fix)**: before composing dispatch prompts, supervisor MUST `grep -h "^parent_machine:" data/cards/<target>.yaml` for every on-disk target referenced as cross-era. Iter 3.m failed because supervisor mis-labeled 3 MM-on-disk cards (bretton-woods-1944, post-humboldtian-1810, us-new-deal-1933) as DM in dispatch prompts → 4 §12.1.6 HARD-FAILs caught + swept at gate. The grep is fast (<1s for 6-8 targets per session); skipping it costs a sweep + commit-message-narrative inflation.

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
