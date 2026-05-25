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

### 1.5 Totals

27 MM hand-curated + 40 LM-Dawn extrap + 20 instance + 5 Place = **92 cards**.
Cumulative on main after Batch 3 = 125 + 92 = **217/360**, floor 200 cleared with margin.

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
