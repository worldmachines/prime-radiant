# Brief — DM and MM-Industrial Machine-Card Stub Atlas

**Wave**: 6 (post-reframe). **Category**: 09-atlas (new). **Status**: open.

## Why this brief exists

The supervisor's prior audits found two structural gaps in the 23 merged research findings:

1. **Industrial-MM hole (1750–1970).** Schema predicates have never been instantiated on Manchester 1850 / NYC 1900 / Bell System / Standard Oil / Soviet Gosplan. Most worked examples are pre-modern (Venice 1500, England 1485–1640, Western Rome) OR present-day, jumping over the bulk of MM-Day.
2. **DM atlas thin.** Per the cross-era-coverage audit, the corpus is rich at the *signal* level for the contemporary moment (Castells RVSI, Sassen expulsion, Hidalgo China ascent) but contains no Machine Cards for the load-bearing DM machines themselves. Walmart logistics, AWS, TSMC, Visa/Mastercard, ICANN are unnamed at card resolution.

`RESEARCH_AUDIT_BRIEF.md` §6.1 commits the project to **classes-first card granularity** (200–500 cards target). The atlas you produce is the seed list for that catalog — it's not the final filled cards (Phase 1 of MVP_PLAN does Sonnet-bulk-generation), but it **IS the schema stress test**: if the schema can't represent these 80 machines cleanly, the schema is wrong before any bulk generation.

This brief is **load-bearing for two reasons**:
- It is the seed list for the future Machine Card catalog
- It is the **schema stress test** — when you find fields that don't fit, enums that fail, or couplings that the schema can't represent, that's the report the Phase 0 schema-pinning team needs.

## What you're producing

1. **40 MM-industrial-era Machine-Card stubs (1750–1970).** Stubs, not full cards. Each stub populates the **stub-required** subset of the schema (per `RESEARCH_AUDIT_BRIEF.md` §6.5 — minimum-required fields for stub validity). For this brief use the following stub-required field set:
   - `id` (slug, kebab-case)
   - `name`
   - `class_or_instance` (`class` by default per §6.1; `instance` only if singularly load-bearing)
   - `parent_machine` ∈ {modernity, divergence, liveness}
   - `phase_in_parent_seeded` ∈ {dawn, day, dusk}
   - `t_emerge`, `t_active_start`, `t_active_end` (years; null if still active)
   - `motor` ∈ {pull, push, emergence}
   - `optimization_target` (free-text string drawn from canonical Wave 0 vocabulary)
   - `heavy_or_light` ∈ {heavy, light}
   - `artifact_type_in_2026` ∈ {live, energetic_zombie, intelligent_ghost, ennervated_necromancy} (per MVP_PLAN.md schema)
   - `notable_instances` (list of 2–4 named instances if `class_or_instance = class`)
   - `primary_inputs` (3–5 items, short)
   - `primary_outputs` (3–5 items, short)
   - `representative_couplings` (3–5 couplings: `{target_card_id_or_name, kind}`; intra-era couplings are fine here)
   - `wave0_state_variable_signature` (which Wave 0 state variables would be observable on this Machine; ≥3 named with canonical names)
   - `tep_paradigm` (Perez TEP 1–5 if applicable; null otherwise)
   - `wallerstein_position` ∈ {core, semi-periphery, periphery} if applicable
   - `confidence` ∈ [0,1]
   - `notes` (≤30 words; any flag for the schema stress report)

   Required slate (use these AT LEAST — add up to 40 total; recommend additions covering ≥3 non-European examples):
   - State / political: British Empire (incl. EIC complex), German nation-state (post-1871), Bismarckian welfare apparatus, Soviet Gosplan, US New Deal administrative state, Meiji Japanese state, Qing→Republican China state-modernization, Ottoman Tanzimat reforms
   - Industrial / corporate: Manchester cotton mill complex, German chemical industry (BASF/Bayer/Hoechst), Bell System (AT&T 1880–1984), Standard Oil 1870–1911, Ford Motor System (1908–1980), General Motors peak (Sloan organization 1923–1980), Foxconn-predecessor electronics-assembly system, Krupp armaments, USSR military-industrial complex
   - Financial / monetary: Bank of England (post-1844), Federal Reserve System (1913), Gold Standard system, Bretton Woods system, World Bank/IMF, NYSE-as-market-maker
   - Information / knowledge: research university (post-Humboldtian 1810→), broadcast media (BBC / RCA / network-TV era), wire-service journalism (AP / Reuters), patent system as Machine, Encyclopædia Britannica as canonical reference Machine
   - Distribution / logistics: container shipping (Sea-Land 1956→), interstate highway system, Sears Roebuck mail-order, mass-conscript army, US Interstate-era trucking
   - Infrastructure: national electrical grid (post-Insull), national gas pipeline network, freshwater-sanitation municipal Machine, urban-streetcar systems

2. **40 DM-era Machine-Card stubs (1980–2026).** Same schema as above. Required slate:
   - Platform corporations: Amazon (commerce + AWS as compound or split?), Google (search + advertising + Android as compound or split?), Apple (devices + App Store + services), Facebook/Meta, ByteDance/TikTok, Tencent, Alibaba, Walmart logistics, Uber/Lyft, Airbnb
   - Cloud / infra: AWS, Microsoft Azure, Google Cloud, Cloudflare, Akamai, TSMC, ASML, SMIC, Foxconn, container-port-automation
   - Financial: Visa/Mastercard payment rails, SWIFT, Federal Reserve QE-era operations, BlackRock, Vanguard, central-bank-digital-currency pilots (CBDC), stablecoin issuers (Tether/Circle), JPMorgan + universal-bank complex
   - Knowledge / information: Wikipedia (instance, singularly load-bearing), Stack Overflow, GitHub, arXiv, X/Twitter, YouTube, Substack, Linux kernel community, the open-source ecosystem as Machine
   - Governance / coordination: ICANN, IETF, W3C, IPCC, WTO + WTO dispute system, EU regulatory apparatus (GDPR era), the OECD, the climate-COP system, BRICS+ informal coordination
   - AI / model labs: OpenAI, Anthropic, Google DeepMind, Meta AI, xAI, Mistral, Chinese AI labs (DeepSeek / Moonshot / Alibaba)
   - Movement-shaped: Belt-and-Road, mRNA-vaccine platform consortium, climate-adaptation NGO network
   - Cultural: streaming-music (Spotify), streaming-video (Netflix as Machine), influencer-economy as Machine, podcast-network as Machine

   Recommend including 5+ non-Western DM examples.

3. **Schema-stress report.** As you fill the 80 stubs, you will discover the schema's failure points. Document them. Required sub-sections:
   - **Field-level failures** — fields that couldn't be filled without lying or stretching (e.g., `motor` doesn't cleanly classify network-effect platforms — they're not pull or push in the Rao sense). For each, propose a fix.
   - **Enum gaps** — enum values that are needed but not present (e.g., `artifact_type` may need a 5th value for "live-but-stressed"; `heavy_or_light` may need a third "asymmetric" value for platforms that are heavy-on-one-side / light-on-the-other).
   - **Coupling typology gaps** — Machine pairs whose relationship doesn't fit any existing `Coupling.kind`. Cross-reference the sibling brief `01-ontology/cross-era-coupling-typology/` and flag couplings that need the new cross-era kinds.
   - **Class-vs-instance disagreements** — machines you're unsure whether to card as class or instance. Document the cases and the reasoning.
   - **Granularity issues** — machines that "want" to be one card but split into many (e.g., should "Federal Reserve" be one card across 1913–2026 with snapshots, or four cards with lineage?). Cross-reference the sibling brief `01-ontology/machine-substitution-lineage/`.
   - **Cross-era coupling density** — count: across all 80 stubs, how many `representative_couplings` are cross-era? Is the count adequate to train a cross-era generator? Flag if not.

4. **Validation methodology applied.** For each stub, spot-check the claims with primary or canonical secondary sources. Cite inline. Do NOT generate stubs from memory — every field's content must trace to a source.

5. **Coverage report.** Tabulate:
   - Stubs by `parent_machine` (40 MM expected, 40 DM expected)
   - Stubs by `tep_paradigm` (TEP 1–5 distribution across MM stubs)
   - Stubs by `wallerstein_position` (core / semi-periphery / periphery distribution)
   - Non-Western stub count (target ≥3 in each set; ≥6 total)
   - `artifact_type_in_2026` distribution

## Output structure (follow exactly)

```
## 1. MM-industrial-era Machine-Card stubs (1750–1970)
   [a single large markdown table or sequence of compact stub blocks for 40 machines]

## 2. DM-era Machine-Card stubs (1980–2026)
   [a single large markdown table or sequence of compact stub blocks for 40 machines]

## 3. Schema-stress report
   ### 3.1 Field-level failures
   ### 3.2 Enum gaps
   ### 3.3 Coupling typology gaps (cross-ref cross-era-coupling-typology brief)
   ### 3.4 Class-vs-instance disagreements
   ### 3.5 Granularity issues (cross-ref machine-substitution-lineage brief)
   ### 3.6 Cross-era coupling density assessment

## 4. Coverage report (tabulated)

## 5. Methodology notes
   [how stubs were sourced, where you used sub-subagents, citation precision]

## Source index
   [list of sources you read directly vs delegated to sub-subagents]
```

## Word budget

Target 5000 words. Hard ceiling 6000.

The stubs are large numerically but each is compact (20–30 words per filled stub if you use a tight tabular format; ~50 words if structured as a stub block). At 80 stubs × 35 words avg = 2800 words for the stubs. The remaining ~2200 words go to the stress report + coverage + methodology.

## Sources to investigate

**Required reading (read directly — short, on-disk):**

- `/Users/aneeshsathe/Code/prime-radiant/RESEARCH_AUDIT_BRIEF.md` (the reframe; §6.1 classes-first, §6.5 stub-validity gradient)
- `/Users/aneeshsathe/Code/prime-radiant/WHAT_THIS_IS.md` (project framing; 200–500 cards target)
- `/Users/aneeshsathe/Code/prime-radiant/MVP_PLAN.md` §0 + Phase 0 schema sketch (the schema you're stress-testing)
- `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` (Wave 0 — state variables you'll cite under `wave0_state_variable_signature`)
- `/Users/aneeshsathe/Code/prime-radiant/research/01-ontology/bryant-onto-cartography/findings.md` (Bryant schema you're filling)
- `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/perez-techno-economic/findings.md` (TEP 1–5 paradigm assignment for `tep_paradigm`)
- `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/chase-dunn-wallerstein-arrighi/findings.md` (`wallerstein_position` for MM-industrial stubs)
- `/Users/aneeshsathe/Code/prime-radiant/research/05-world-systems/sassen-global-cities/findings.md` (DM-city instances; GlobalCity sub-type for some DM stubs)
- `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md` (DM `Flow` sub-class; RVSI for `artifact_type_in_2026` calibration)
- `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/smil-energy-materials/findings.md` (energy throughputs for industrial-era stubs)
- `/Users/aneeshsathe/Code/prime-radiant/research/04-physical-substrate/hidalgo-economic-complexity/findings.md` (DM economic-complexity context)
- `/Users/aneeshsathe/Code/prime-radiant/research/SYNTHESIS.md` (current schema baseline; this is what you're stress-testing)

**Delegate via sub-subagent (you'll need many — this is a research-bulk brief):**

- **British Empire / EIC** — Niall Ferguson *Empire*, Maya Jasanoff, P. J. Cain & A. G. Hopkins *British Imperialism*. Sub-subagent → 800-word notes on stub-relevant fields (inputs/outputs/couplings/byproducts).
- **German chemical industry** — Aftalion *A History of the International Chemical Industry*, BASF corporate history. Sub-subagent → 800-word notes.
- **Bell System** — Coll *The Deal of the Century*, Wu *The Master Switch*. Sub-subagent.
- **Standard Oil / Ford / GM** — Chandler *The Visible Hand*, Hounshell *From the American System to Mass Production*. Sub-subagent — 1000-word notes covering all three.
- **Soviet Gosplan** — Gregory & Stuart, Allen *Farm to Factory*. Sub-subagent.
- **Federal Reserve / Bretton Woods / World Bank** — Eichengreen *Globalizing Capital*, Conway *The Summit*. Sub-subagent.
- **Container shipping** — Levinson *The Box*. Sub-subagent.
- **Platform corporations (Amazon / Google / Apple / Meta)** — Stone *The Everything Store*, Galloway *The Four*, Doctorow recent essays on enshittification. Sub-subagent.
- **Cloud infrastructure (AWS / Azure / GCP / TSMC)** — Schmidt *Trillion Dollar Coach* + Cusumano + TSMC corporate filings. Sub-subagent.
- **Payment rails (Visa / Mastercard / SWIFT)** — Stearns *Electronic Value Exchange*, Eaglesham *The Power and the Money*. Sub-subagent.
- **Wikipedia / open-source as Machine** — Reagle *Good Faith Collaboration*, Coleman *Coding Freedom*. Sub-subagent.
- **AI labs (OpenAI / Anthropic / Google DeepMind)** — recent reporting (NYT, Bloomberg, Stratechery), company blog histories. Sub-subagent.
- **Non-Western DM (Tencent / Alibaba / ByteDance / TSMC / Foxconn)** — McGregor *The Party*, Yu *Chinese Capitalism*, sub-subagent web-search for recent Stratechery + South China Morning Post analyses.

You will likely need 8–12 sub-subagents for this brief — it's the heaviest research-load Wave 6 brief. Cost-discipline: each sub-subagent gets a TIGHT extraction brief (stub-relevant fields only; do not request "everything about Standard Oil"), and a STRICT 800–1000 word notes budget.

**Web search aggressively** for: ICANN governance, Federal Reserve history, EU GDPR-era machinery, BRICS+ coordination, BlackRock corporate analysis, IPCC institutional history. Use WebFetch/WebSearch — not sparingly.

## Constraints

- **No runnable code.** All stubs as markdown tables or tight stub blocks. No `.py`, `.ts`, or `.json` files.
- **Do not modify any other brief or finding.**
- **Cite inline.** Every claim on every stub needs a source.
- **Use canonical Wave 0 state variable names** under `wave0_state_variable_signature`.
- **Do not generate stubs from memory.** Every field's content must trace to a source. If you cannot source a field, mark it `[UNKNOWN]` rather than guessing.
- **Mark LM-relevant or speculative claims with [CANON] / [EXTRAP]** per Wave 0 convention.

## Acceptance

Supervisor §3.5 gate applies. Structure (5 sections + source index), 80 stubs delivered (40 MM-industrial + 40 DM), each stub with stub-required fields populated, schema-stress report with concrete field/enum/coupling failure cases, cross-era coupling density assessed, ≥6 non-Western examples, no slop, no fabrication (every claim sourced).
