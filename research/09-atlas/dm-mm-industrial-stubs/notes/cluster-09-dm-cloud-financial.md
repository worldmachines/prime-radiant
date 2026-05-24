# Cluster 09: DM Cloud/Semiconductor + Financial/Payment Rails — Research Notes

## Sources consulted

- Amazon Web Services — Wikipedia; GeekWire "AWS at 20"; FourWeekMBA revenue series; eSparkInfo AWS stats 2026
- TSMC — Britannica Money; SemiWiki wiki; FinancialContent history; substack "Advanced-Node Race"
- ASML — Wikipedia; StrangeVC "30-Year Monopoly"; Works in Progress Magazine; Motley Fool; 247wallst 2026 revenue
- SMIC — Wikipedia; GraniteFirm embargo analysis; PatentPC market share; SemiWiki Q2 2025 earnings
- Cloudflare — Flex complete history; DemandSage statistics 2026; SEC 8-K Q1 2026
- Foxconn — Britannica; Wikipedia; StartupTalky; Dealroom; SCMP 2024 hiring
- Visa/Mastercard — Quartr duopoly analysis; Senate Judiciary testimony 2024; FinancialContent 2026 regulatory piece
- SWIFT — Wikipedia; Johns Hopkins Hub; NPR 2022; CNBC; House of Lords Library
- Federal Reserve QE — American Deposits history; St. Louis Fed; CBO; Federal Reserve Board speech Bowman 2024
- BlackRock/Vanguard — SparkCo concentration analysis; US News ETF; Statista 2024
- Tether/Circle — DeFiLlama; CoinDesk; KuCoin May 2026; Bitrue stablecoin trends May 2026; Eco.com guides
- JPMorgan — Britannica Money; Statista total assets; SEC 4Q24 earnings release; JPMorgan investor day 2024

---

## Machine: AWS Cloud Infrastructure

motor: push
optimization_target: marginal cost of compute → 0; pay-as-you-go scale arbitrage; developer velocity
primary_inputs:
  - data center capital expenditure (servers, networking, cooling)
  - electricity (multi-gigawatt scale)
  - semiconductor chips (CPU, GPU, custom Trainium/Inferentia ASICs)
  - engineering talent (software, hardware, operations)
  - customer data and workloads
primary_outputs:
  - compute/storage/database-as-a-service (EC2, S3, RDS, etc.)
  - ML training and inference infrastructure
  - startup and enterprise cloud enablement
  - global CDN and edge compute
  - platform lock-in via proprietary APIs
representative_couplings:
  - {target_machine: tsmc-advanced-semiconductor-foundry, kind: depends_on}   # chips for AWS custom silicon
  - {target_machine: us-electrical-grid-mm, kind: depends_on}                 # power at scale; cross-era MM coupling
  - {target_machine: us-interstate-highway-system-mm, kind: analogizes}       # infra-as-commons; push motor parallel
  - {target_machine: microsoft-azure-cloud, kind: rival}
  - {target_machine: cloudflare-internet-middleware, kind: nests_in}           # Cloudflare runs on AWS regions
wave0_state_variable_signature:
  pluralism_index: 0.25                  # hyperconcentration (33% market share); AWS + Azure + GCP = oligopoly
  push_fragmentation_count: 107          # 107 price cuts since 2006 signal push-motor supply-side fragmentation
  zombie_persistence_index: 0.05         # high vitality; no zombification
  plasticity_demand: 0.90               # high; AI era forcing rapid architectural shifts (GPUs, custom silicon)
  regime: complex                        # DM-Day; constantly reconfiguring customer deployments
tep_paradigm: tep5_ict                   # internet+cloud is ICT paradigm; AI inference edges toward tep6_ai_biotech [EXTRAP]
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 2003                           # internal Amazon infrastructure development begins
t_active_start: 2006                     # S3 March 2006, EC2 August 2006 public launch
t_active_end: null                       # ongoing

---

## Machine: Microsoft Azure Cloud

motor: push
optimization_target: enterprise-grade reliability + AI integration; Windows/Office DNA ported to cloud
primary_inputs:
  - data center capex (global footprint; 60+ regions)
  - semiconductor chips (AMD, Nvidia GPUs; Azure Maia custom AI chips)
  - enterprise customer relationships (Office 365, Active Directory installed base)
  - OpenAI partnership ($13B+ investment, exclusive API access 2020-2025)
  - engineering talent
primary_outputs:
  - enterprise cloud services (compute, storage, identity, compliance)
  - Azure AI services (GPT-4o, Copilot integrations)
  - hybrid cloud (Azure Stack, Arc)
  - developer platform (GitHub Copilot on Azure backbone)
  - OpenAI inference at scale (OpenAI paid ~$12.4B in Azure inference 2024–Q3 2025)
representative_couplings:
  - {target_machine: openai-lab, kind: depends_on}                            # exclusive AI compute supplier 2020-2026
  - {target_machine: tsmc-advanced-semiconductor-foundry, kind: depends_on}
  - {target_machine: aws-cloud-infrastructure, kind: rival}
  - {target_machine: us-defense-industrial-complex-mm, kind: serves}          # JEDI/JWCC DoD cloud contracts
  - {target_machine: ms-dos-windows-monopoly-mm, kind: lineage_of}            # enterprise DNA inheritance
wave0_state_variable_signature:
  pluralism_index: 0.30                  # second in a three-player oligopoly (22% market share)
  push_fragmentation_count: 85           # [FROM-WEB] estimated; similar price-drop cadence to AWS
  zombie_persistence_index: 0.10         # Windows legacy components persist as technical debt
  plasticity_demand: 0.88               # AI pivot demanding rapid hardware + software reshaping
  regime: complex
tep_paradigm: tep5_ict                   # shifting toward tep6_ai_biotech via OpenAI [EXTRAP]
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 2008                           # Azure announced October 2008
t_active_start: 2010                     # Azure General Availability February 2010
t_active_end: null

---

## Machine: Cloudflare Internet Middleware

motor: emergence
optimization_target: network effect as protective layer; threat intelligence monetized as free-tier then upsell
primary_inputs:
  - peering agreements (200+ cities; anycast network)
  - data center colocation
  - threat telemetry (230 billion threats/day blocked = training signal)
  - customer DNS and API traffic
  - engineering talent (security, distributed systems)
primary_outputs:
  - DDoS mitigation (record 31.4 Tbps flood absorbed 2025)
  - CDN (21.3% of all websites as of Jan 2026)
  - Zero Trust security (SASE/SSE)
  - DNS resolver (1.1.1.1 — runs ~10% of global DNS queries)
  - Workers edge compute / R2 storage / AI inference at edge
representative_couplings:
  - {target_machine: aws-cloud-infrastructure, kind: nests_in}                # runs atop hyperscaler regions
  - {target_machine: internet-bgp-routing-infrastructure-dm, kind: depends_on}
  - {target_machine: visa-mastercard-payment-rails, kind: protects}           # payment fraud mitigation layer
  - {target_machine: global-dns-root-servers-mm, kind: depends_on}            # cross-era MM coupling
  - {target_machine: tsmc-advanced-semiconductor-foundry, kind: depends_on}   # edge server chips
wave0_state_variable_signature:
  pluralism_index: 0.55                  # middleware layer; many competitors (Akamai, Fastly) but Cloudflare emergent
  push_fragmentation_count: 30           # [FROM-WEB] many product launches but emergent not push motor
  zombie_persistence_index: 0.05
  plasticity_demand: 0.80               # continuously absorbing new attack vectors; edge AI is new demand
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: light
t_emerge: 2009                           # founded July 26, 2009
t_active_start: 2010                     # first paying customers
t_active_end: null

---

## Machine: TSMC Advanced Semiconductor Foundry

motor: push
optimization_target: leading-edge node advancement (Moore's Law continuation); yield maximization
primary_inputs:
  - ASML EUV lithography machines (~€200M each; ~12/year globally)
  - raw silicon wafers
  - ultra-pure chemicals (photoresists, etchants, dopants)
  - electricity (massive; Taiwan grid ~10% consumed by TSMC) [FROM-WEB estimate]
  - PhD engineers (process, materials, device physics)
primary_outputs:
  - semiconductor chips (leading-edge logic: 3nm, 2nm)
  - fabrication capacity (sold to Apple, Nvidia, AMD, Qualcomm, Arm-design customers)
  - >50% of world's advanced semiconductor supply (>90% at sub-7nm)
  - IP moat via process knowledge (not transferable)
  - Moore's Law continuation as a public good
representative_couplings:
  - {target_machine: asml-euv-lithography-monopoly, kind: depends_on}         # single-point dependency
  - {target_machine: apple-hardware-platform, kind: serves}
  - {target_machine: nvidia-gpu-platform, kind: serves}
  - {target_machine: taiwan-state-industrial-policy-mm, kind: lineage_of}     # Morris Chang + ITRI context; cross-era
  - {target_machine: smic-china-semiconductor-foundry, kind: competes_with}
wave0_state_variable_signature:
  pluralism_index: 0.05                  # extreme concentration; TSMC alone = majority of advanced capacity
  push_fragmentation_count: 12           # node generations since 1987; each is a discrete push fragmentation event
  zombie_persistence_index: 0.05
  plasticity_demand: 0.95               # AI chip demand (H100/B200 etc.) requiring unprecedented CapEx flexibility
  regime: complex
tep_paradigm: tep5_ict                   # chips are the substrate; shifting to tep6_ai_biotech [EXTRAP]
wallerstein_position: semi_periphery     # geographic: Taiwan; functional: CORE — schema stress flag below
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 1987                           # founded by Morris Chang
t_active_start: 1987
t_active_end: null

---

## Machine: ASML EUV Lithography Monopoly

motor: push
optimization_target: EUV source power and uptime; NA (numerical aperture) maximization per generation
primary_inputs:
  - Carl Zeiss SMT optics (Germany; exclusive supplier of EUV mirrors/lenses)
  - Cymer laser source (US subsidiary acquired 2013; produces 13.5nm laser plasma)
  - ~5,000 specialized suppliers (20,000 parts per machine)
  - R&D budget (15–20% of annual revenue; spent >€6B/year on R&D) [FROM-WEB]
  - PhD physicists, optics engineers
primary_outputs:
  - EUV lithography machines (~10–15/year; each ~€350M as of 2025) [FROM-WEB]
  - High-NA EUV machines (next-gen; TSMC, Samsung, Intel customers)
  - DUV immersion machines (ArFi; ~200/year for legacy nodes)
  - Process enablement: without ASML EUV, no chips below ~7nm possible
representative_couplings:
  - {target_machine: tsmc-advanced-semiconductor-foundry, kind: enables}      # single-node bottleneck
  - {target_machine: samsung-semiconductor, kind: enables}
  - {target_machine: intel-foundry, kind: enables}
  - {target_machine: smic-china-semiconductor-foundry, kind: withholds_from}  # US/EU export controls block EUV to SMIC
  - {target_machine: us-dutch-export-control-regime-dm, kind: governed_by}
wave0_state_variable_signature:
  pluralism_index: 0.00                  # absolute monopoly; no second supplier of EUV machines exists
  push_fragmentation_count: 3            # EUV generations: initial production EUV (2019), EUV v2 (2022), High-NA (2024+)
  zombie_persistence_index: 0.05
  plasticity_demand: 0.70               # demand is captive; technical roadmap dictates pace, not market
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 1984                           # ASML incorporated (spun from Philips/ASMI JV)
t_active_start: 2019                     # first commercial EUV production shipments to TSMC
t_active_end: null

---

## Machine: SMIC (China Semiconductor Foundry)

motor: push
optimization_target: domestic Chinese semiconductor self-sufficiency; advanced node approximation under sanction constraints
primary_inputs:
  - DUV immersion lithography machines (stockpiled ASML ArFi; no EUV access)
  - Chinese state subsidies (Big Fund I & II: ~$50B+) [FROM-WEB]
  - domestic chip design customers (Huawei HiSilicon, etc.)
  - Chinese raw material supply chain
  - engineering talent (returnees from TSMC, overseas)
primary_outputs:
  - 28nm–14nm chips (mature nodes; workhorse for consumer electronics, IoT, EV)
  - N+2 process (~5nm-equivalent performance using multi-patterning DUV) [FROM-WEB]
  - Chinese AI chip supply chain support (Huawei Ascend NPUs) [FROM-WEB]
  - legacy node capacity (causing global 28nm price pressure as of 2025)
representative_couplings:
  - {target_machine: tsmc-advanced-semiconductor-foundry, kind: rivals}
  - {target_machine: asml-euv-lithography-monopoly, kind: denied_by}          # EUV blocked by export controls
  - {target_machine: chinese-communist-party-industrial-policy, kind: depends_on}
  - {target_machine: huawei-platform, kind: serves}
  - {target_machine: us-bureau-of-industry-security-entity-list, kind: constrained_by}
wave0_state_variable_signature:
  pluralism_index: 0.60                  # positioned in contested semi-periphery; sanction-constrained pluralism
  push_fragmentation_count: 5            # forced innovation around DUV multi-patterning; workaround nodes
  zombie_persistence_index: 0.20         # mature nodes (28nm) are becoming legacy but SMIC expands them
  plasticity_demand: 0.85               # high adaptation demand due to constantly shifting export control landscape
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: semi_periphery
artifact_type_in_2026: live             # advanced nodes in DM-Dawn (experimental); legacy nodes in DM-Day
heavy_or_light: heavy
t_emerge: 2000                           # SMIC founded in Shanghai
t_active_start: 2000
t_active_end: null

---

## Machine: Foxconn Global Assembly Platform

motor: pull
optimization_target: just-in-time assembly throughput; labor arbitrage + precision yield
primary_inputs:
  - brand contracts (Apple ~50% of revenue; also HP, Dell, Sony, Microsoft)
  - component supply chain (screens: Samsung/LG/BOE; chips: TSMC; batteries: CATL)
  - semi-skilled labor (Zhengzhou "iPhone City": 350,000–500,000 workers at peak)
  - precision manufacturing tooling
  - global logistics infrastructure
primary_outputs:
  - assembled consumer electronics (iPhone, iPad, Mac, Xbox, etc.)
  - contract manufacturing capacity sold to brand owners
  - supply chain coordination as a service
  - India manufacturing capacity (25% of iPhone volume by 2023; expanding)
representative_couplings:
  - {target_machine: tsmc-advanced-semiconductor-foundry, kind: depends_on}   # chips assembled into final product
  - {target_machine: apple-hardware-platform, kind: serves}
  - {target_machine: china-special-economic-zone-system-mm, kind: lineage_of} # Deng-era SEZ as enabling condition; cross-era MM
  - {target_machine: taiwan-export-manufacturing-economy-mm, kind: lineage_of}
  - {target_machine: global-shipping-container-network-mm, kind: depends_on}  # cross-era MM coupling
wave0_state_variable_signature:
  pluralism_index: 0.40                  # semi-periphery position; competing with Pegatron, Luxshare
  push_fragmentation_count: 8           # geographic fragmentation (China → India → Vietnam → Mexico diversification)
  zombie_persistence_index: 0.15         # China labor arbitrage eroding; India buildout is partial replacement
  plasticity_demand: 0.75               # geopolitical diversification is forcing rapid capacity redeployment
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: semi_periphery
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 1974                           # Hon Hai Precision Industry founded by Terry Gou in Taiwan
t_active_start: 1988                     # major China operations begin in Shenzhen
t_active_end: null

---

## Machine: Visa / Mastercard Payment Rails

motor: pull
optimization_target: transaction volume × interchange rate; network effects (merchant acceptance × cardholder scale)
primary_inputs:
  - card network membership fees (issuing banks, acquiring banks)
  - merchant interchange fees (~2% avg US; ~0.30% EU regulated)
  - bank partnerships (Visa/MC are not banks; they process between banks)
  - telecom and internet infrastructure for authorization networks
  - regulatory access to domestic payment markets
primary_outputs:
  - payment authorization / clearing / settlement (1.6B Visa cards; 1.1B MC cards globally) [FROM-WEB estimate]
  - global acceptance infrastructure (85% of global card transactions)
  - fraud detection signals (network-wide pattern matching)
  - dollar-denominated global commerce rails
representative_couplings:
  - {target_machine: federal-reserve-1913-mm, kind: depends_on}               # dollar clearing system; cross-era MM
  - {target_machine: bretton-woods-dollar-system-mm, kind: depends_on}        # dollar hegemony is their oxygen; cross-era MM
  - {target_machine: swift-interbank-messaging-network, kind: complements}     # Visa/MC handle card; SWIFT handles wire
  - {target_machine: stablecoin-issuers-tether-circle, kind: threatened_by}   # DM-Dawn rails competing
  - {target_machine: jpmorgan-universal-bank, kind: partners_with}            # largest card issuer
wave0_state_variable_signature:
  pluralism_index: 0.10                  # near-duopoly (85% combined share); DOJ antitrust suit filed 2024
  push_fragmentation_count: 2           # Visa + Mastercard as two nodes of effective monoculture
  zombie_persistence_index: 0.15         # stablecoin/real-time-rails pressure growing but card rails durable
  plasticity_demand: 0.50               # regulatory pressure high; product evolution slow (incumbency advantage)
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 1958                           # BankAmericard (Visa predecessor) launched by Bank of America
t_active_start: 1966                     # Mastercard founded 1966; interoperability era begins
t_active_end: null

---

## Machine: SWIFT Interbank Messaging Network

motor: pull
optimization_target: secure, standardized cross-border payment messaging; member trust maintenance
primary_inputs:
  - member bank subscriptions (11,000+ banks in 200+ countries)
  - message fees (per-transaction)
  - data center infrastructure (two primary sites: Netherlands + US; disaster recovery in Switzerland)
  - international governance (cooperative; Belgian law; 25-member board)
primary_outputs:
  - secure financial messaging for international wire transfers (40M+ messages/day) [FROM-WEB estimate]
  - interbank settlement coordination
  - geopolitical financial weaponization capability (Russia exclusion 2022 demonstrated)
  - de facto global payment identity layer (BIC/IBAN system)
representative_couplings:
  - {target_machine: bretton-woods-dollar-system-mm, kind: depends_on}        # dollar-denominated trade requires SWIFT; cross-era MM
  - {target_machine: federal-reserve-1913-mm, kind: depends_on}               # cross-era MM coupling
  - {target_machine: visa-mastercard-payment-rails, kind: complements}         # wire vs card rails
  - {target_machine: jpmorgan-universal-bank, kind: serves}
  - {target_machine: stablecoin-issuers-tether-circle, kind: threatened_by}   # crypto rails bypassing SWIFT
wave0_state_variable_signature:
  pluralism_index: 0.08                  # near-monopoly on international bank messaging; Russia exclusion proved lock-in
  push_fragmentation_count: 1           # no fragmentation; single cooperative
  zombie_persistence_index: 0.20         # SWIFT becoming geopolitical weapon; Russia built SPFS alternative; China has CIPS
  plasticity_demand: 0.40               # slow-moving cooperative; ISO 20022 migration is decade-long project
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 1973                           # SWIFT founded Brussels, Belgium; first message 1977
t_active_start: 1977
t_active_end: null

---

## Machine: Federal Reserve QE-Era Operations

motor: push
optimization_target: financial system stabilization; asset price floor maintenance; dollar liquidity provision
primary_inputs:
  - congressional authorization (Federal Reserve Act 1913; emergency powers)
  - Treasury bonds and mortgage-backed securities (purchased on open market)
  - banking system reserve accounts
  - macroeconomic data (unemployment, inflation)
primary_outputs:
  - suppressed long-term interest rates (ZIRP: 0–0.25% Fed Funds 2008–2015, 2020–2022)
  - asset price inflation (equities, real estate, bonds)
  - dollar liquidity to global financial system
  - bank reserve expansion ($800B 2007 → $9T 2022 balance sheet peak)
  - zombie firm survival (near-zero borrowing costs sustain unprofitable firms)
representative_couplings:
  - {target_machine: federal-reserve-1913-mm, kind: lineage_of}               # CRITICAL: QE-era Fed IS the 1913 Fed; same institution, new tool set — schema stress flag
  - {target_machine: blackrock-vanguard-passive-asset-management, kind: enables} # low rates → passive flow dominance
  - {target_machine: visa-mastercard-payment-rails, kind: stabilizes}
  - {target_machine: jpmorgan-universal-bank, kind: rescues}                   # 2008: Bear Stearns acquisition facilitated by Fed
  - {target_machine: stablecoin-issuers-tether-circle, kind: inadvertently_spawns} # ZIRP → crypto speculation cycle
wave0_state_variable_signature:
  pluralism_index: 0.05                  # single actor (Fed); but outputs diffuse across entire economy
  push_fragmentation_count: 4           # four distinct QE rounds (QE1-4); each a discrete push event
  zombie_persistence_index: 0.45         # ZIRP-era created zombie firm ecosystem; QT (2022–) reversing
  plasticity_demand: 0.60               # reverting to pre-QE normal; balance sheet declining from $9T peak
  regime: complex
tep_paradigm: tep5_ict                   # financial plumbing for the ICT era; not itself a tech machine
wallerstein_position: core
artifact_type_in_2026: live             # in tightening/reversal phase; still operationally live
heavy_or_light: heavy
t_emerge: 1913                           # Federal Reserve Act; CROSS-ERA: MM founding, DM-Day tool set
t_active_start: 2008                     # QE-era operations begin November 2008 (QE1)
t_active_end: null                       # ongoing; QT phase since 2022

---

## Machine: BlackRock / Vanguard Passive Asset Management

motor: pull
optimization_target: AUM maximization via lowest-cost market exposure; fee compression as moat
primary_inputs:
  - investor capital flows (retail + institutional)
  - index composition decisions (S&P 500, MSCI World, etc.) — third-party but effectively gatekeeping
  - securities markets (must buy whatever the index holds)
  - regulatory framework (40 Act funds; ETF rule)
  - low interest rate environment (ZIRP made bonds uncompetitive → equity index boom)
primary_outputs:
  - passive market exposure (BlackRock $12.5T AUM; Vanguard $9T AUM; together ~$21T)
  - concentrated institutional voting power (largest shareholders of most S&P 500 companies)
  - systematic capital allocation (passive flows ignore fundamentals → price distortion at scale)
  - ETF market structure (BlackRock iShares + Vanguard ETFs = ~60% of equity ETF market)
representative_couplings:
  - {target_machine: federal-reserve-qe-era-operations, kind: enabled_by}     # ZIRP → passive boom
  - {target_machine: us-securities-exchange-commission-mm, kind: governed_by} # cross-era MM regulator
  - {target_machine: jpmorgan-universal-bank, kind: complements}              # JPM is active; BlackRock/Vanguard passive
  - {target_machine: aws-cloud-infrastructure, kind: largest_shareholder_of}  # owns largest stakes in AWS parent Amazon
  - {target_machine: visa-mastercard-payment-rails, kind: largest_shareholder_of}
wave0_state_variable_signature:
  pluralism_index: 0.12                  # three-firm concentration (BlackRock + Vanguard + State Street = 74% ETF market)
  push_fragmentation_count: 4           # index fund → ETF → factor ETF → active ETF product generations
  zombie_persistence_index: 0.10         # active management sector is slowly zombifying under passive pressure
  plasticity_demand: 0.55               # fee compression ongoing; AI/private markets creating new demand
  regime: complex
tep_paradigm: tep5_ict                   # financial infrastructure machine, not tech producer
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: light
t_emerge: 1976                           # Vanguard First Index Investment Trust (first index fund) 1976
t_active_start: 1993                     # iShares S&P 500 ETF (SPDR, State Street) 1993; ETF era starts
t_active_end: null

---

## Machine: Stablecoin Issuers (Tether / Circle)

motor: emergence
optimization_target: on-chain dollar peg maintenance; seigniorage from T-bill float; market share of stablecoin liquidity
primary_inputs:
  - dollar collateral (US Treasuries: Tether $113B in T-bills Q1 2026; Circle USDC cash + Treasuries)
  - crypto market demand (traders, DeFi protocols, remittance users)
  - blockchain infrastructure (Ethereum, Tron, Solana as settlement layers)
  - banking relationships (for fiat on/off ramps)
primary_outputs:
  - on-chain dollar equivalents (USDT $188B market cap; USDC $78B; total stablecoin market $320B+ May 2026)
  - crypto market liquidity and price discovery
  - remittance corridors (USDT widely used in EM countries)
  - parallel dollar system outside traditional banking
  - Treasury bill demand (Tether is among top 20 T-bill holders globally) [FROM-WEB]
representative_couplings:
  - {target_machine: us-treasury-mm, kind: depends_on}                        # T-bills as reserve; cross-era MM
  - {target_machine: federal-reserve-qe-era-operations, kind: spawned_by}     # ZIRP + crypto speculation cycle
  - {target_machine: swift-interbank-messaging-network, kind: bypasses}       # stablecoin settles without SWIFT
  - {target_machine: visa-mastercard-payment-rails, kind: competes_with}
  - {target_machine: ethereum-blockchain-dm, kind: depends_on}                # settlement layer
wave0_state_variable_signature:
  pluralism_index: 0.65                  # DM-Dawn: two dominant players (Tether 60%, USDC 25%) but many challengers
  push_fragmentation_count: 15          # [FROM-WEB] ~15 stablecoin issuers with >$100M market cap
  zombie_persistence_index: 0.10
  plasticity_demand: 0.90               # regulatory uncertainty (GENIUS Act 2026) creating rapid adaptation
  regime: complex
tep_paradigm: tep6_ai_biotech           # [EXTRAP] DM-Dawn; crypto/stablecoin as next-paradigm financial primitive
wallerstein_position: core              # dollar-denominated; US Treasury-backed; functionally core
artifact_type_in_2026: live             # DM-Dawn phase — active but not yet dominant
heavy_or_light: light
t_emerge: 2014                           # Tether (BitUSD predecessor / USDT) launched 2014
t_active_start: 2018                     # meaningful market cap scale (~$2B+) reached 2018
t_active_end: null

---

## Machine: JPMorgan Universal Bank Complex

motor: pull
optimization_target: return on equity across credit creation, capital markets, and fee income; systemic importance as moat
primary_inputs:
  - customer deposits (retail + corporate + institutional)
  - capital markets access (bond issuance, repo, Fed window)
  - Federal Reserve regulatory support (SIFI designation = implicit backstop)
  - corporate client relationships (investment banking mandates)
  - global correspondent banking network
primary_outputs:
  - credit creation (loans: mortgage, corporate, consumer)
  - capital markets services (M&A advisory, bond underwriting, equity issuance)
  - global dollar clearing (JPM processes ~$10T/day in payments) [FROM-WEB estimate]
  - investment banking (top-ranked globally)
  - $3.4T AUM in Asset & Wealth Management division
representative_couplings:
  - {target_machine: federal-reserve-1913-mm, kind: governed_by}              # cross-era MM coupling; Fed as regulator + lender
  - {target_machine: federal-reserve-qe-era-operations, kind: beneficiary_of} # 2008 bailout; cheap reserves
  - {target_machine: swift-interbank-messaging-network, kind: anchors}         # JPM is key SWIFT correspondent
  - {target_machine: visa-mastercard-payment-rails, kind: issues_cards_via}
  - {target_machine: bear-stearns-mm-ghost, kind: absorbed}                   # 2008 acquisition facilitated by Fed
wave0_state_variable_signature:
  pluralism_index: 0.15                  # "Big Four" US bank oligopoly; JPM largest ($4.0T assets 2024)
  push_fragmentation_count: 6           # six major acquisitions (Chemical, Manufacturers Hanover, Bear Stearns, WaMu, etc.)
  zombie_persistence_index: 0.10         # some legacy retail branches zombifying; digital banking migration ongoing
  plasticity_demand: 0.60               # AI integration in trading/risk; regulatory capital rules shifting
  regime: complex
tep_paradigm: tep5_ict
wallerstein_position: core
artifact_type_in_2026: live
heavy_or_light: heavy
t_emerge: 1799                           # Bank of the Manhattan Company (earliest lineage)
t_active_start: 2000                     # JP Morgan & Chase merger creates modern universal bank
t_active_end: null

---

## Schema stress flags

### 1. Federal Reserve QE-era — Lineage vs. successor machine question (CRITICAL)
The prompt treats "Federal Reserve QE-Era Operations" as a distinct card from "Federal Reserve 1913 (MM)." These are the same legal institution using new tools (Large Scale Asset Purchases, QE) that were not available or used in the MM era. The schema needs to handle this:
- Option A: Single card `federal-reserve` with a `tool_set_generation` field capturing MM-era (rate-setting only) vs. DM-era (QE + ZIRP + forward guidance).
- Option B: Two cards with explicit `lineage_of` coupling and a `[EXTRAP]` flag on the DM-era card marking it as a functional successor.
- Recommendation: Option B for now, since the DM-era operational profile (inputs, outputs, optimization target) is genuinely distinct. Flag `t_active_start: 2008` for the DM-era card.

### 2. TSMC — wallerstein_position capture failure
TSMC is geographically in Taiwan (semi-periphery by world-systems geography: not US/EU/Japan core) but functionally constitutes the single most critical chokepoint in global technology supply. The current binary field does not capture this. Proposed extension: `wallerstein_position_functional: core` alongside `wallerstein_position_geographic: semi_periphery`. This gap also applies to ASML (Netherlands is core geographically, but ASML's monopoly makes it hyper-core functionally).

### 3. ASML/TSMC — black_hole gravitational coupling
ASML → TSMC is a single-node dependency of extreme severity: if ASML stops shipping EUV machines (export control escalation, natural disaster, sabotage), TSMC cannot advance nodes, and the entire semiconductor supply chain (AWS, Azure, Nvidia, Apple, Qualcomm) stalls within 2–3 years. This meets the definition of a `black_hole` gravitational type. The `representative_couplings.kind` field should include a `black_hole_dependency` value or a severity scalar. Recommend flagging in SUPERVISOR_PROMPT schema notes.

### 4. Stablecoin issuers — class vs. instance + validity gradient
Tether (USDT) and Circle (USDC) have significantly different risk profiles, regulatory statuses, and reserve compositions. Treating them as a single `class` card loses important variation. Recommend:
- One class card `stablecoin-issuer-class` for schema template.
- Two instance stubs: `tether-usdt-instance` and `circle-usdc-instance` with divergent `wallerstein_position` entries (Tether = offshore/opaque; USDC = regulated/transparent).
- Both should carry `[STUB]` validity gradient markers indicating DM-Dawn instability.

### 5. Cross-era coupling density count (summary)
MM → DM cross-era couplings identified across the 13 machines:
- federal-reserve-1913-mm: 4 couplings (Visa/MC, SWIFT, JPM, QE-era lineage)
- bretton-woods-dollar-system-mm: 2 couplings (Visa/MC, SWIFT)
- us-electrical-grid-mm: 1 coupling (AWS)
- china-special-economic-zone-mm: 1 coupling (Foxconn)
- taiwan-state-industrial-policy-mm: 1 coupling (TSMC)
- us-securities-exchange-commission-mm: 1 coupling (BlackRock/Vanguard)
- global-dns-root-servers-mm: 1 coupling (Cloudflare)
- global-shipping-container-network-mm: 1 coupling (Foxconn)
- us-treasury-mm: 1 coupling (Stablecoins)
Total: 13 cross-era MM→DM couplings across 13 machines. Every machine in this cluster has at least one MM dependency — confirming the DM cluster's structural dependence on MM-era infrastructure.
