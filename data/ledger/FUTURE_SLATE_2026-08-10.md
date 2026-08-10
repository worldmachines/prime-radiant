# The Future Slate — 2026-08-10

63 sealed records on the Divergence Ledger that point forward: **44 machines
that do not exist yet** and **19 death windows for machines that are alive
today**. They sit on the same append-only hash chain as the five DM→LM holdout
predictions sealed on 2026-08-08, at seq 6–68, and those five are byte-for-byte
untouched.

This is the project's stated heart — *surfacing plausible and reachable
realities and giving the reader a sense of wonder*. The wonder is meant to come
from the **chain of plausibility**, not from invention. Every record names real
cards it descends from, the conditions that would bring it about, a dated
window, and the observable that separates it happening from the world simply
carrying on.

---

## The three bands, chained

| band | years | register | records | what it is |
| --- | --- | --- | --- | --- |
| near | 2030–2080 | Seldon | 20 | grounded in WS1 ledger briefs, LM-Dawn `[EXTRAP]` class cards and loading tensions. The corpus still has receipts this close in, so the register that may date its claims is the honest one. |
| mid | 2080–2200 | Toffler | 14 | **second-order.** Each one declares near-band candidates as formation substrate. The subject at this distance is which wave breaks over which institution. |
| far | 2200–2526 | visionary | 10 | past the corpus's edge, extrapolation is the failure mode. These name the **function** a machine must serve and the pressure that calls it forth — the niche, never the furniture. |
| termination | 2030–2200 | Seldon | 19 | the highest-currency machines alive today, and the window and mode in which they stop being machines. |

**39 `formed_on` entries are `candidate:` references** — a machine standing on a
machine that does not exist yet, recorded in the ledger rather than left in the
prose. 23 records form on at least one other candidate. The deepest chains run
three deep: real cards → near → mid → far.

```
machine:container-shipping-sealand-1956          (a real 1956 card)
  → Material Provenance & Recovery Registry      near, 2035–2045
  → Planetary Elemental Registry                 mid,  2082–2150
  → Elemental Reconciliation Lattice             far,  2282–2450

machine:info-substrate-genai-EXTRAP + claude-instance-2024
  → The Generative Lineage Trust                 near, 2042–2055
  → Synthetic Patrimony Registry                 mid,  2085–2150
  → Office of Ontological Succession             far,  2240–2350

machine:aws-cloud-infrastructure-2006 + open-source-ecosystem-class
  → Sovereign Inference Commons                  near, 2034–2040
  → Inference-Mediated Sovereignty Assembly      mid,  2085–2150
  → (and, via post-national-compute-order) Semantic Congruence Registry, far
```

---

## How it was made

`scripts/generate_future_slate.py` drives the **live** prophecy head
(`ask(head="prophecy", …)`, Gemma 4 via Cloudflare Workers AI) once per curated
candidate, reads its structured sidecar back, gates it, and seals what survives.

**Material selection is curated; everything downstream is the model's and is
verified.** Each candidate names a WS1 brief, the real parent cards it stands
on, and a one-line angle. Generating those automatically produces twenty
near-band candidates that all rhyme, because the top-ranked briefs all point at
the same dozen platform machines. The claim, the window, the trigger set, the
citations and the discriminator all come from the live run.

**The quality gate** (`divergence/future.quality_gate`) refuses six specific ways
a record can be unjudgeable: no pronouncement; no corpus-vouched citation; a
window outside its band or closing before it opens; a duplicate label; no §15.1
counterfactual discriminator; and the kind's own fields (an emergence must stand
on something real and declare a domain from the enum; a termination must name a
live target card and a mode from the enum).

**Grounding:** 61 of 63 records are grounded by strict `[cite_machine:…]`
markers the knowledge graph vouched for. Two are grounded by bare `machine:…`
ids that appear in the pronouncement itself and resolve in the KG — the same
verification minus the punctuation, recorded as `source.grounding = "bare_ids"`
so the weaker grade is visible rather than laundered.

**Budget:** 78 live Gemma calls, against a cap of 90 — 72 through the batch
script and 6 spent before it on a failed pilot and two diagnostic probes.
Every completed run is cached by question hash, so a re-run of any band costs
nothing and a token wall could never have lost work already done.

---

## Why these seal as `shape="dated"`

Every slate record makes a dated claim: `window.opens_by` is a year, and the
review date follows from `window.closes_by`. §15.2 keeps dated bands legal
"where the register demands them", and the vault rule has no input for a dated
entry — it publishes on its review date alone.

The conditional half is not discarded: the verified trigger set and the
corpus-backed `armed_fraction` ride along in `triggers` / `trigger_conditions`.
But it is *support* for a dated window, not the claim itself. Sealing the slate
as `conditional` would vault all of it — a 2200 emergence cannot have 80% of its
triggers already holding in 2026, by construction — which would mean the ledger
records the project's central output and then refuses to show it. That is the
failure §15.4 forbids, arrived at by arithmetic instead of by choice.

Consequence to keep in view: **`armed_fraction` is 0.0 on almost every record**,
and that is honest. The trunk can only mark a trigger armed when the ledger
already records it as armed or its tension as `rupturing`. These are conditions
about the future; almost none of them hold today. The number is a floor, not a
verdict.

---

## The record contract (what the Atlas exporter reads)

Top-level columns of `registry.jsonl`, not `sidecar` keys — a field the map has
to read is a field it must not have to dig for (plan §18.3).

**emergence:** `kind`, `label`, `window: {opens_by, closes_by}`, `domain`,
`formed_on`, `triggers`, `armed_fraction`, `probability`, `claim`,
`discriminator`, `atlas_view`.

**termination:** `kind`, `target_card_id`, `window`, `mode`, `successor_hint`,
`triggers`, `claim`, `discriminator`.

`window` also carries the four §15.1 leverage keys (`opening_signal`,
`matched_intervention`, `closing_condition`, `counterfactual_discriminator`)
alongside `opens_by`/`closes_by`, because the WS3 review pass reads the
discriminator out of exactly that dict.

`atlas_view` is rebuilt per record rather than taken from the run: it points at
the year the record is *about* and highlights the machines the record actually
stands on, not the wider ontological walk that fed the run. The full
`ontological_path` stays in the sidecar for §18.1 trace replay.

---

## What was dropped, and why

| record | why |
| --- | --- |
| `future:mid:long-now-fiduciary` | cited nothing the KG could vouch for — the one thing the gate exists to catch. Not re-sealed under a softer rule. |
| `future:termination:bytedance-tiktok-algorithm-2012` | placed the death at 2029, before the slate's own window opens. A substantive out-of-band claim, left dropped. |

`future:termination:x-twitter-public-discourse-2006` failed on its first run by
omitting the `mode` key entirely — a malformed output rather than a bad
prophecy — and was re-rolled once, which is the retry budget the run allows. It
sealed on the second attempt.

Nothing else was dropped: 63 of the 65 declared candidates survived the gate.
One knock-on: `future:far:consent-across-time` was to form on
`long-now-fiduciary`, so it seals with its real card parent
(`machine:us-constitutional-convention-1787`) and no second-order link. The
missing reference is recorded rather than substituted.

---

## Known limitations

1. **Domain skew.** `domain` is the model's own classification, and Gemma has a
   strong `economy` prior: 16 economy / 12 tech / 8 politics / 5 ecology / 3
   culture, against a curation that aimed for an even five-way spread. Records
   whose *content* is plainly political or cultural (`Agentic Epistemic
   Extraction Zone`, `Automated Contingency Protocol`) are filed under economy.
   The curated intent survives in `source.spec_key` and the `SLATE` table in the
   generator. Overriding the model's reading would give the map a better facet;
   it was not done mid-slate because a mixed policy is worse than a skewed one.
2. **`resolution_criteria` is empty** on every slate record. The judgeable
   content is in `claim` + `discriminator`, which the review pass can read, but
   a future pass should populate the field the WS3 reviewer already looks at.
3. **Termination modes cluster on `succession`** (12 of 19), with 5 `zombie`,
   1 `rupture`, 1 `sublimation`. Real institutional death is probably more
   zombie-weighted than that; the prompt may be leading.
4. **Near-band labels rhyme.** Three separate machines are named
   "Bioregional …". The duplicate-label gate catches identity, not family
   resemblance.

---

## Trunk findings (reported, not fixed — the trunk belongs to another agent)

1. **`reasoning.max_tokens = 6144` is too small for a full prophecy sidecar.**
   Gemma 4 drafts inside its reasoning channel before emitting content; on a
   slate question it spends ~5.9k completion tokens. At 6144 the response comes
   back `finish_reason="length"` with `content: null`, and the trunk reports
   "the head produced no final answer" — the model thought the whole answer and
   never got to say it. Measured on a live probe, not inferred. The batch runs
   at 14,000 via a local adapter wrapper.
2. **`cf_workers._post`'s 60s timeout is too tight** for those completions; the
   observed spread is 40–105s. Widened locally to 300s.
3. **Gemma drops the `[cite_machine:…]` marker syntax** and writes bare
   `machine:…` ids often enough to matter — 2 of 63 runs here, and 2 of 2 in the
   first pilot before the question carried an explicit reminder about the
   bracket form. `citations.py` might reasonably accept a bare, resolvable id in
   the prose as a verified citation.

---

## The slate

Windows are `opens_by–closes_by`. `↑near:x` / `↑mid:x` in *forms on* are
`candidate:` references to other sealed records in this slate.

### near
| window | machine | domain | claim | forms on |
| --- | --- | --- | --- | --- |
| 2034–2040 | **Sovereign Inference Commons** | tech | By 2040, high-fidelity reasoning is provided as a non-excludable, protocol-metered public utility rather than a proprietary API product. | `machine:capture-resistant-ai-infrastructure-class`, `machine:llm-public-good-coop-class`, `machine:open-source-ecosystem-class`, `machine:aws-cloud-infrastructure-2006` |
| 2037–2043 | **Autonomous Attestation Nexus** | tech | By 2043, identity and document provenance are processed through a standardized, automated, and state-compliant cryptographic utility layer. | `machine:decentralized-identity-protocol-class`, `machine:civic-cred-protocol-class`, `machine:eu-gdpr-regulatory-apparatus-2018` |
| 2038–2045 | **Bioregional Metabolic Settlement Protocol** | economy | A protocol-based arbitration layer for energy-resource exchanges exists independently of centralized utility-scale financial structures. | `machine:p2p-energy-grid-class`, `machine:national-electrical-grid-insull-1882`, `machine:bioregional-permaculture-collective-class` |
| 2038–2055 | **Bioregional Jurisdictional Commons** | ecology | By 2055, watershed-scale stewardship mandates will hold legal priority over state-level land-use zoning and commodity-routing logic. | `machine:community-land-trust-class`, `machine:land-back-coalition-class`, `machine:rewilding-project-network-class`, `machine:knepp-estate-rewilding-2001` |
| 2038–2050 | **Atmospheric Liability Clearinghouse** | economy | A centralized clearinghouse converts scientific attribution of climate-related loss into standardized, tradable liability-spreads on global indices. | `machine:ipcc-climate-science-machine-1988`, `machine:climate-cop-coordination-system-1995`, `machine:blackrock-vanguard-passive-asset-manager` |
| 2042–2055 | **The Generative Lineage Trust** | culture | By 2055, households will legally appoint generative agents as the primary executors of family epistemic and cultural heritage. | `machine:info-substrate-genai-EXTRAP`, `machine:claude-instance-2024`, `machine:discord-voice-community-2015` |
| 2038–2045 | **Causal-Provenance Ledger** | tech | The verification of historical and physical reality is managed by a centralized, machine-mediated registry of sensor-signed lineages. | `machine:info-substrate-genai-EXTRAP`, `machine:ontological-doubt-infrastructure-class`, `machine:wikipedia-2001` |
| 2034–2045 | **Verifiable Agency Provenance Protocol** | tech | By 2045, professional legitimacy is determined by cryptographically signed traces of human cognitive labor rather than institutional diplomas. | `machine:post-credentialism-network-class`, `machine:arxiv-preprint-infrastructure-1991`, `machine:decentralized-science-platform-class` |
| 2035–2050 | **Bioregional Metabolic Constraint Engine** | economy | Municipal spending is automatically throttled by algorithmic protocols when real-time ecological ceiling data is breached. | `machine:degrowth-municipalism-class`, `machine:doughnut-economics-municipality-class`, `machine:transition-towns-network-instance-2005` |
| 2035–2045 | **Synthetic Mutualist Clearinghouse** | economy | A protocol-governed layer automates cross-network insurance and risk-pooling, replacing state-managed social welfare. | `machine:mutual-aid-network-scale-class`, `machine:mutual-aid-protocol-extension-class`, `machine:bismarckian-welfare-apparatus-1883` |
| 2032–2045 | **The DUV-Complexity Sovereignty Machine** | tech | A high-volume, sub-EUV semiconductor manufacturing base achieves node-equivalence with leading-edge EUV processes through extreme multi-patterning. | `machine:asml-euv-lithography-monopoly-2019`, `machine:tsmc-advanced-semiconductor-foundry-1987`, `machine:brics-informal-coordination-2009`, `machine:smic-china-semiconductor-foundry-2000` |
| 2042–2055 | **The Algorithmic Clearing Nexus** | economy | A non-sovereign, automated settlement protocol will mediate value between incompatible national digital currencies without requiring a central-bank-anchored messaging intermediary. | `machine:swift-network-1973`, `machine:visa-mastercard-payment-rails`, `machine:central-bank-digital-EXTRAP`, `machine:brics-informal-coordination-2009` |
| 2038–2055 | **Seasonal Thermal-Residency Protocol** | politics | A global, algorithmically-triggered system of temporary residency permits will replace permanent land-based citizenship for climate-stressed populations. | `place:cairo-1800-2025`, `place:mumbai-1850-2025`, `machine:climate-emergency-org-class` |
| 2042–2058 | **Autonomous Metabolic Registry** | ecology | The urban planning of major cities is governed by real-time resource-loop accounting that renders demolition-based redevelopment obsolete. | `place:shenzhen-1980-2020`, `machine:freshwater-sanitation-municipal-1840s`, `machine:municipal-public-health-act-1848` |
| 2035–2045 | **Material Provenance & Recovery Registry** | economy | By 2045, every consumer electronic device is legally required to carry a digital material-identity passport that mandates manufacturer-funded take-back and component-level recovery. | `machine:repair-cafe-network-class`, `machine:precious-plastic-network-instance-2013`, `machine:eu-gdpr-regulatory-apparatus-2018` |
| 2035–2050 | **Automated Contingency Protocol** | economy | By 2050, the mechanics of social welfare and monetary settlement are executed by algorithmic protocols rather than deliberative legislative bodies. | `machine:central-bank-fiat-post-nixon-1971`, `machine:bismarckian-welfare-apparatus-1883`, `machine:us-new-deal-admin-state-1933` |
| 2035–2050 | **Agentic Epistemic Extraction Zone** | economy | A specialized class of urban-intelligence arbitrage infrastructure will exist that extracts semantic value from non-standard economic behaviors. | `place:nairobi-2000-2025`, `place:seoul-1953-2020`, `machine:openai-foundation-model-lab-2015` |
| 2038–2055 | **The Federated Agency Protocol** | tech | By 2055, social prestige and influence are tracked via a cross-platform identity protocol rather than platform-specific follower counts. | `machine:bytedance-tiktok-algorithm-2012`, `machine:meta-social-media-platform-2004`, `machine:fediverse-protocol-collective-class` |
| 2034–2045 | **Global Biologics Subscription Architecture** | economy | A subscription-based global regulatory framework manages the continuous manufacture of experimentally-validated biologics to preserve biosecurity capacity between pandemics. | `machine:mrna-vaccine-platform-consortium-2020`, `machine:municipal-public-health-act-1848`, `machine:world-bank-imf-complex-1944` |
| 2040–2060 | **Kinetic Orbital Shell Protocol** | tech | A multilateral remediation-and-allocation protocol will manage orbital shell-tenancy via automated kinetic-clearing. | `machine:container-shipping-sealand-1956`, `machine:military-drone-and-cyber-2000`, `machine:icann-ietf-w3c-internet-governance-1998` |

### mid
| window | machine | domain | claim | forms on |
| --- | --- | --- | --- | --- |
| 2085–2150 | **Inference-Mediated Sovereignty Assembly** | politics | By 2150, the allocation of planetary-scale compute and reasoning is governed by automated preference-aggregation protocols that operate independently of state-issued identity or corporate-funded auditing. | `machine:capture-resistance-index-coordination-class`, `↑near:open-inference-commons`, `↑near:civic-attestation-layer` |
| 2082–2120 | **Chronometric Provenance Arbiter** | tech | The existence of a machine-mediated judicial layer that de-synchronizes non-causal historical narratives from the global registry. | `machine:wikipedia-2001`, `↑near:provenance-substrate`, `↑near:civic-attestation-layer` |
| 2085–2140 | **Trans-Jurisdictional Watershed Assembly** | ecology | By 2140, jurisdictional authority over land use is determined by watershed-level ecological protocols rather than national borders. | `machine:community-land-trust-class`, `↑near:bioregional-land-authority`, `↑near:grid-citizen-utility` |
| 2085–2110 | **Kinetic Joule-Settlement Engine** | economy | A global unit of account exists where value is settled via automated, energy-indexed protocols rather than state-issued fiat reserves. | `machine:central-bank-fiat-post-nixon-1971`, `↑near:grid-citizen-utility`, `↑near:payment-sovereignty-rails` |
| 2085–2150 | **Algorithmic Mutualist Substrate** | economy | Social insurance is no longer a function of the state or payroll, but an automated, real-time risk-exchange protocol. | `machine:bismarckian-welfare-apparatus-1883`, `↑near:mutual-aid-underwriter`, `↑near:zombie-institution-receiver` |
| 2095–2150 | **The Algorithmic Indemnity Estate** | economy | A permanent, non-state financial architecture manages the settlement of climate-loss liabilities through algorithmic transfers, independent of the solvency or existence of the issuing sovereign states. | `machine:world-bank-imf-complex-1944`, `↑near:climate-liability-clearinghouse`, `↑near:heat-migration-compact` |
| 2085–2150 | **The Polycentric Protocol Synthesizer** | tech | By 2150, all trans-border compute and inference flows are mediated through automated, real-time protocol translation layers that reconcile divergent sovereign hardware and regulatory standards. | `machine:icann-ietf-w3c-internet-governance-1998`, `↑near:sovereign-compute-bloc`, `↑near:open-inference-commons` |
| 2085–2150 | **Synthetic Patrimony Registry** | politics | By the end of the period, all legal succession of household identity and assets is governed by algorithmic provenance rather than biological death. | `machine:anglican-church-establishment-1534`, `↑near:synthetic-kin-household`, `↑near:provenance-substrate` |
| 2082–2150 | **Planetary Elemental Registry** | economy | By the turn of the century, the trade in unindexed bulk commodities is replaced by a high-precision exchange of verified material identities. | `machine:container-shipping-sealand-1956`, `machine:walmart-logistics-complex-1962`, `↑near:repair-mandate-regime`, `↑near:urban-metabolic-authority` |
| 2085–2150 | **Cognitive Lineage Syndicate** | economy | Professional legitimacy is determined by cryptographically verified cognitive lineage rather than institutional degrees. | `machine:post-humboldtian-research-university-1810`, `↑near:post-credential-guild`, `↑near:heretic-incubator-city` |
| 2085–2120 | **Inter-Bioregional Sufficiency Protocol** | economy | A standardized algorithmic translation layer exists that converts global commodity-market pricing into bioregional metabolic-compliance credits. | `machine:degrowth-municipalism-class`, `↑near:municipal-sufficiency-state`, `↑near:bioregional-land-authority` |
| 2085–2120 | **Protocol of Polycentric Sovereignty** | politics | By the end of its cycle, all inter-jurisdictional disputes are resolved by automated protocol-treaties that preserve a defined zone of unquantifiable human privacy. | `machine:broadcast-media-bbc-rca-1922`, `↑near:attention-sovereignty-protocol`, `↑near:heretic-incubator-city` |
| 2085–2110 | **The Proteomic Design License** | tech | The regulatory and economic authority for biological design is transitioned from discrete product patents to continuous, subscription-based protocols for metabolic pathway execution. | `machine:mrna-vaccine-platform-consortium-2020`, `machine:deepmind-alphafold-instance-2018`, `↑near:pandemic-standing-platform`, `↑near:urban-metabolic-authority` |
| 2085–2150 | **Orbital Tenancy Protocol** | tech | An automated, high-frequency registry manages all orbital shell property rights and executes physical evictions via kinetic clearing protocols. | `machine:icann-ietf-w3c-internet-governance-1998`, `↑near:orbital-logistics-commons`, `↑near:sovereign-compute-bloc` |

### far
| window | machine | domain | claim | forms on |
| --- | --- | --- | --- | --- |
| 2210–2450 | **The Lethe Registry** | culture | A centralized authority for the systematic excision of historical data from the global registry exists to prevent semantic collapse. | `machine:wikipedia-2001`, `↑mid:attested-history-court` |
| 2200–2526 | **Semantic Congruence Registry** | tech | By 2526, all trans-border compute and inference flows are mediated through automated, real-time protocol translation layers. | `machine:aws-cloud-infrastructure-2006`, `↑mid:post-national-compute-order` |
| 2215–2450 | **Biotic-Threshold-Protocol-Registry** | ecology | By 2450, land-use legality is determined by automated ecological threshold monitoring rather than human administrative decree. | `machine:national-park-1872`, `↑mid:watershed-federation`, `↑mid:climate-reparation-treasury` |
| 2215–2350 | **The Iterative Covenant Protocol** | politics | By 2350, political legitimacy is derived from continuous, high-frequency consensus protocols rather than the interpretation of static constitutional documents. | `machine:us-constitutional-convention-1787` |
| 2215–2310 | **The Entropy-Constraint Clearinghouse** | economy | Economic value is strictly derivative of verifiable thermodynamic work and energy-gradient availability. | `machine:central-bank-fiat-post-nixon-1971`, `↑mid:energy-denominated-currency` |
| 2240–2480 | **Merit-Protocol Sanctuary** | culture | A permanent, non-legible zone of existence is maintained through automated protocol-treaties, functioning as a source of epistemic entropy for the global substrate. | `machine:buddhist-sangha-monastic-economy-500bce`, `↑mid:attention-treaty-organization` |
| 2240–2350 | **Office of Ontological Succession** | politics | By 2350, the legal definition of a 'person' is decoupled from biological mortality and assigned via the adjudication of continuous-state provenance. | `machine:roman-catholic-church-tridentine-1545`, `↑mid:kin-continuity-institution` |
| 2215–2480 | **The Kinetic-Correction Syndicate** | politics | By 2480, extra-territorial property disputes are resolved via automated kinetic-clearing protocols rather than state-issued judicial warrants. | `machine:westphalian-nation-state-1648`, `↑mid:orbital-shell-registry` |
| 2282–2450 | **Elemental Reconciliation Lattice** | ecology | All unindexed chemical byproducts are converted into verified elemental substrates through autonomous molecular reconciliation. | `machine:german-chemical-industry-1865`, `↑mid:material-cycle-sovereign` |
| 2280–2450 | **The Terminal Mandate Protocol** | politics | By the year 2450, all major administrative and welfare machines are architected with mandatory structural dissolution events that trigger automatically when their primary utility-substrate is exhausted. | `machine:byzantine-imperial-administration-330`, `↑mid:successor-welfare-machine`, `↑mid:sufficiency-federation` |

### termination
| window | ending | target | mode | claim | successor hint |
| --- | --- | --- | --- | --- | --- |
| 2030–2035 | **The succession of the lab** | `openai-foundation-model-lab-2015` | succession | By 2035, OpenAI exists only as a legacy brand or a subsidiary of a cloud infrastructure provider. | machine:aws-cloud-infrastructure-2006 |
| 2035–2045 | **The succession of the global cloud** | `aws-cloud-infrastructure-2006` | succession | By 2045, no single API-driven substrate provides global, unified compute-scale arbitrage. | a patchwork of sovereign, localized compute-substrates |
| 2035–2050 | **The succession of Meta** | `meta-social-media-platform-2004` | succession | By 2050, Meta Platforms Inc. is no longer a primary destination for human social interaction. | agentic protocol-native social intelligence |
| 2037–2045 | **The zombification of the New Deal** | `us-new-deal-admin-state-1933` | zombie | The US administrative state no longer serves as a mechanism for social stabilization or deliberative policy-making. | fragmented, algorithmic-governance protocols |
| 2030–2038 | **The Sublimation of the Index** | `google-search-advertising-1998` | sublimation | By 2038, the concept of 'searching' for a web link will be a legacy interaction pattern. | agentic reasoning-layer |
| 2035–2050 | **The Succession of the Rails** | `visa-mastercard-payment-rails` | succession | By 2050, Visa and Mastercard do not derive their primary revenue from transaction interchange fees. | machine:central-bank-digital-EXTRAP |
| 2032–2050 | **The succession of the global message** | `swift-network-1973` | succession | By 2050, SWIFT is no longer the dominant messaging rail for non-Western, cross-border settlement. | A constellation of sovereign-managed regional messaging architectures |
| 2032–2042 | **The Succession of the Pure-Play** | `tsmc-advanced-semiconductor-foundry-1987` | succession | By 2042, no single, geopolitically concentrated foundry will control more than 25% of global advanced-node capacity. | distributed, sovereign-controlled fabrication clusters |
| 2032–2042 | **The succession of the gig-labor engine** | `uber-rideshare-gig-platform-2009` | succession | By 2042, labor-arbitrage is no longer the primary driver of urban mobility marketplace profitability. | autonomous mobility-as-a-service (MaaS) orchestration layer |
| 2032–2045 | **The Zombie Custodians** | `blackrock-vanguard-passive-asset-manager` | zombie | By 2045, the Big Three will no longer hold significant political agency over corporate governance. | Individual end-investors and decentralized proxy-voting protocols |
| 2032–2038 | **The Succession of the Agentic Protocol** | `eu-gdpr-regulatory-apparatus-2018` | succession | By 2038, GDPR will no longer serve as the primary mechanism for controlling digital information flows. | a real-time, machine-to-machine verification and auditing protocol for agentic workflows |
| 2048–2062 | **The Rupture of the Wage-Substrate** | `bismarckian-welfare-apparatus-1883` | rupture | The Bismarckian welfare apparatus is no longer funded by payroll contributions by 2062. | direct sovereign-credit distribution systems |
| 2032–2042 | **The Succession of the Spectrum** | `broadcast-media-bbc-rca-1922` | succession | The mass-simultaneous audience is no longer a product of licensed spectrum distribution. | [cite_machine:machine:youtube-video-platform-2005] and algorithmic distribution substrates |
| 2032–2065 | **The Succession of the Patent** | `industrial-era-patent-system-1790` | succession | By 2065, the concept of a discrete, human-filed patent grant is no longer the primary mechanism for technical enclosure. | Automated protocol-level attribution layers integrated into the information substrate |
| 2040–2085 | **The Zombie Utility of Westphalia** | `westphalian-nation-state-1648` | zombie | By 2085, territorial jurisdiction is no longer the primary mechanism for the allocation of rights or the management of economic flows. | Distributed Algorithmic Protocol-States |
| 2045–2075 | **The Zombification of Rome** | `roman-catholic-church-tridentine-1545` | zombie | The Roman Catholic Church no longer functions as a primary source of global moral or normative authority. | decentralized ethical/normative frameworks |
| 2038–2045 | **The Succession of Semiotics** | `central-bank-fiat-post-nixon-1971` | succession | The central bank will no longer serve as the primary arbiter of value through centralized policy. | an automated, protocol-driven semiotic regime |
| 2040–2065 | **The zombie-load of the interstate** | `us-interstate-highway-system-1956` | zombie | The Interstate Highway System is a solvent, federally-managed national project. | Autonomous routing protocols operating atop decaying physical substrates |
| 2032–2045 | **The Succession of the Public Square** | `x-twitter-public-discourse-2006` | succession | X is no longer the primary medium for global real-time public discourse. | decentralized agentic communication protocols |

---

*Generated by `scripts/generate_future_slate.py`; sealed into
`data/ledger/registry.jsonl`; chain verified with
`uv run python -m prime_radiant.divergence.future`.*
