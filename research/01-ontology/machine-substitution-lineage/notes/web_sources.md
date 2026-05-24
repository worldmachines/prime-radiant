# Web Sources Notes — Machine Lineage

## 1. Military Force Lineage Chain

**Sources**: Open Briefing, RUSI, historum.com, Salon, Human Security Centre

### Key typology breaks

**Military-Mercantile** (~1300–1650): Free Companies (Routiers, Condottieri). Inputs: contracts from city-states/princes; outputs: territorial control, plunder division, protection. Coupling: to individual paymaster. Identity: captain-brand. No standing infrastructure. Notable: White Company (John Hawkwood, 1360s Italy), Swiss cantons as contract suppliers.

**Military-Standing** (~1650–1793): Nation-state professional standing armies. Key break: Louis XIV's standing army institutionalized c.1660s; Frederick the Great's reforms 1740s. Inputs: state treasury, noble officer corps; outputs: territorial defense, power projection. Coupling: to sovereign/state directly. The break from Mercantile: permanent enrollment, state payroll, uniform, centralized supply. Substrate shifts from corporeal+social (captain's personal network) to corporeal+social+semiotic (state commission, uniform as identity). The Thirty Years War (1618-1648) + Peace of Westphalia as the transition event — mercenary companies created the chaos that motivated standing armies.

**Military-Conscript** (~1793–1945+): Nation-in-arms. Key break: Levée en masse 1793 (French Revolution). Inputs: conscript population, industrial-scale supply chains; outputs: mass battlefield operations, total war capacity. Coupling: to nation-state apparatus (universal military service = duty of citizenship). Substrate: corporeal+social+cognitive (military education, mass training). Typology break from Standing: scale change (100k → millions), citizen-identity coupling (military service as civic obligation), industrial logistics. The Crimean War (1854) and US Civil War (1861) as transition markers.

**Military-Professional-Complex** (~1945–2010): Post-WWII professional all-volunteer + nuclear + industrial-military complex. Inputs: defense budgets, military-industrial contracts, volunteer enlisted; outputs: deterrence, power projection, counter-insurgency. Not a clean typology break from Conscript — the US kept conscription until 1973; UK/France kept it later. A within-card evolution or soft typology shift.

**Military-Drone-Cyber** (~2000–present, DM-Day): Private military companies (Blackwater, Wagner), drone warfare, cyber operations. Key break: inputs now include private equity, NSO Group-style commercial tech, autonomous systems; outputs include remote precision strike, cyber degradation, information warfare. Coupling shifts from state exclusively to include private actors, intelligence contractors, adversarial states. Substrate: incorporeal+cognitive+semiotic. This IS a typology break — the "who fights" (state monopoly on violence) question is re-opened.

**Thread of identity**: The "organized coercive force" function persists. All cards produce organized coercive capacity as primary output. The lineage link is: each successor card explicitly positions itself as the "military" of its era, taking over the coercive-capacity function from the predecessor.

**succession_type for each edge**:
- Mercantile → Standing: `substitution` (standing armies explicitly replaced mercenary companies; Peace of Westphalia encoded the new norm)
- Standing → Conscript: `substitution` (the levée en masse was explicitly designed as replacement for the old professional-army logic)
- Conscript → Professional-Complex: `adaptation` (nuclear/industrial adaptation of conscript-era logic; both coexist for decades)
- Professional-Complex → Drone-Cyber: `branching` (PMCs + state armies coexist; no clean succession yet; DM-Day incomplete)

---

## 2. Information Substrate Lineage Chain

**Sources**: Web search synthesis; Nieman Journalism Lab; academic sources

**Note**: This chain is about the dominant information-production-and-distribution substrate, not about any specific media company. The Machine class is "dominant public information substrate."

**InfoSubstrate-Scribal** (~pre-1450): Manuscript culture. Inputs: skilled copyists, Church patronage, noble patronage; outputs: hand-copied texts, limited distribution. Coupling: to Church + aristocracy exclusively. Substrate: cognitive+semiotic+corporeal (physical books, scriptorium infrastructure).

**InfoSubstrate-Print** (~1450–1830): Gutenberg press + pamphlet culture. Inputs: type, printing press infrastructure, commercial booksellers; outputs: mass standardized texts, cheap pamphlets, books. Coupling: to commercial markets, state censorship apparatus (as constraint). Key break from Scribal: scale and cost collapse — texts become commodity rather than artifact. Substrate: corporeal+semiotic+commerce.

**InfoSubstrate-Newspaper-Broadcast** (~1830–1990): Industrial journalism + broadcast. Two sub-phases (newspaper 1830–1950, broadcast 1920–1990) but shared typology: professional editorial gatekeeping, push distribution to mass audience, advertising-funded. Inputs: professional journalists, distribution networks, advertising revenue; outputs: shared public information agenda, mass entertainment. Coupling: to advertisers, state licensing (broadcast). The 1830 "penny press" as the break from elite pamphlet culture (price collapse + advertising = new funding model).

**InfoSubstrate-Social-Platform** (~1995–2025): Web + social media. Inputs: user-generated content, algorithmic curation, data extraction for ad targeting; outputs: personalized information feed, engagement maximization. Coupling: network-effect platforms (Facebook, Twitter, YouTube). Substrate: incorporeal+cognitive+semiotic. Key break from Newspaper-Broadcast: user-generated replaces professional editorial; algorithms replace editor; engagement replaces information as output metric.

**InfoSubstrate-GenAI** (~2022–present, LM-Dawn [EXTRAP]): Generative AI as information substrate. Inputs: foundation model training data, user prompts; outputs: generated text/image/code, synthetic information. Coupling: hyperscaler infrastructure (OpenAI/Anthropic/Google). Substrate: incorporeal+cognitive. Key break from Social-Platform: generation replaces curation/distribution; the "medium" synthesizes rather than transmits. This is a candidate lineage break, but the new card is nascent.

**Thread of identity**: Each card is the era's dominant means by which information is produced and distributed at civilizational scale. The function (public information substrate) is constant; the typology (what inputs produce what outputs through what coupling) changes.

---

## 3. Pace Layering Applied to Institutional Identity

**Source**: Wikipedia "Pace layers"; Long Now Foundation seminars

**Stewart Brand's 6 layers** (fastest to slowest): Fashion → Commerce → Infrastructure → Governance → Culture → Nature

**Key insight for lineage**: Institutions that operate at the `governance` or `culture` pace layer have very long identity continuity — they change slowly and resist typology breaks. Institutions at the `commerce` pace layer change faster and are more prone to lineage breaks.

**Application**:
- The University operates at `governance/culture` pace layer → long identity continuity; the card-by-card lineage chain is measured in centuries
- The Joint-Stock Company operates at `commerce` pace layer → shorter identity continuity; more frequent typology breaks
- The Central Bank operates at `governance` pace layer → long continuity; typology breaks cluster at civilizational turning points
- Military forces operate at `governance` layer primarily → long continuity, but `infrastructure/commerce` substrate elements change faster

**Pace-layer mismatch as typology-break trigger**: When the infrastructure layer (technology) changes faster than the governance layer (institutional rules), the institution's `pace_layer_mismatch_stress = True`. This is the precursor condition for a lineage break. The university's current crisis: digital technology (commerce/infrastructure pace) is outrunning the degree-granting credential (governance pace) → mismatch stress → lineage break pending.

---

## 4. Ship of Theseus Variants Applied to Institutions

**Sources**: Stanford/Washington faculty article; philopedia.org; medium articles

**Gradual replacement version** (parts replaced one by one over time): Maps to within-card snapshot evolution. Each snapshot replaces some components while preserving overall schema. As long as no single snapshot's delta exceeds the discrimination threshold, this is within-card evolution.

**Simultaneous disassembly + reassembly from old parts**: A "new" institution that reassembles from the parts of a defunct one. This maps to the `resurrection` edge type (not in the current enum but worth considering): JSC-Platform did NOT resurrect JSC-Mercantile; it assembled from new inputs entirely. But what if a successor assembled from the defunct predecessor's parts?

**Historical-causal vs. functional continuity**: Two criteria:
- Historical-causal: same entity if causally continuous (each state caused by the prior). Maps to the lineage chain model.
- Functional continuity: same entity if it performs the same function. This is the WRONG criterion for Machine identity — many machines perform "the same function" without being the same Machine (the EU is not the Roman Empire even though both project territorial governance over Europe).

**Key resolution**: The Prime Radiant uses HISTORICAL-CAUSAL + STRUCTURAL TYPING as dual criteria. Functional continuity alone is insufficient; structural typing continuity is necessary but not sufficient. Both are needed.

---

## 5. Failure Mode Examples from Web Research

**"Crypto-continuation" failure mode** (from Hume/Smith example in DM matiswiki notes): Hume and Smith appeared to be MM-compatible Enlightenment philosophers operating inside MM institutions (Scottish universities, Church of Scotland). But their core couplings were to nascent DM logic (ontological doubt, markets as decentralized coordination). A naive analyst would put them on an MM card. This IS a crypto-continuation case — they denied (in social terms) their DM lineage while genealogically continuous with DM Dawn.

**Application to Machine discrimination**: A Machine can be crypto-continuing when: (a) its formal institutional shell (legal charter, name, building) is continuous with a predecessor; (b) its core coupling typology has shifted to a successor era's logic; but (c) the actor has not formally acknowledged the break. The Federal Reserve's behavior post-1971 might be crypto-continuing: the legal shell (Federal Reserve Act 1913) remained; the coupling typology (now fiat, floating exchange) changed fundamentally. Whether this is a typology break or within-card adaptation is the open empirical question.
