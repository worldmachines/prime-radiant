# Findings — Carlota Perez, Techno-Economic Paradigms

**Agent**: Wave 3 / 03-cyclical-dynamics / perez-techno-economic  
**Branch**: `agent/perez-techno-economic`  
**Sources**: Perez (2002) via working papers; Perez (2010 CJE); carlotaperez.org; web commentary (2024–26); Turchin Wave 2 findings; Wave 0 findings; Bryant Wave 1 findings  
**Canon confidence**: HIGH for TEP 1–5 formalism; MEDIUM for Turchin × Perez interlock (structural argument); MEDIUM for polity phase assignments (pre-1900 periphery); [EXTRAP] for TEP 6, proto-paradigms, and all LM-adjacent claims

---

## TEP Formalism with Phase Typology

### Five Techno-Economic Paradigms Since 1771

Each "great surge of development" consists of a ~50-60 year diffusion arc with a single big-bang irruption event and an explicit Turning Point separating Installation from Deployment. Dates from Perez (2007, Figure 4; 2009, Table 1), both explicitly citing Perez (2002, p.57).

| TEP# | Paradigm | Irruption (big-bang) | Turning Point | Deployment begins | Core installer |
|------|----------|---------------------|---------------|-------------------|----------------|
| 1 | Industrial Revolution | **1771** (Arkwright's Cromford mill) | **1793–97** | ~1797 | Britain |
| 2 | Age of Steam and Railways | **1829** (Stephenson's Rocket) | **1848–50** | ~1850 | Britain → Continent/US |
| 3 | Age of Steel, Electricity, Heavy Engineering | **1875** (Carnegie Bessemer steel, Pittsburgh) | **1893–95** | ~1895 | US + Germany (overtaking Britain) |
| 4 | Age of Oil, Automobile, Mass Production | **1908** (Ford Model-T, Detroit) | **1929–43** | ~1945 | US → Europe |
| 5 | Age of Information and Telecommunications | **1971** (Intel microprocessor, Santa Clara) | **2001–??** | Post-2001 | US → Europe/Asia |
| 6 [EXTRAP] | Age of AI / Biotech | ~**2010–2016** (deep learning + AlphaGo + CRISPR) | ~**2025–2032** (est.) | TBD | US + China (bifurcated) |

**Note on maturity**: Perez explicitly does not assign ending dates — "The spread of each revolution continues after maturity in a process of decline and migration to further and further peripheries." (Perez 2007, fn.3) TEP 6 is not Perez-canonical; she argues (Project Syndicate, 2024) that AI is "a key development within the still-evolving ICT revolution," not a new paradigm. TEP 6 is included here as [EXTRAP] for the simulator's DM-Day and LM-Dawn range.

### Five-Phase Definitions

- **Irruption**: New tech cluster bursts into the economy; "explosive growth and fast innovations." Financial capital breaks routine, backing new entrepreneurs against production capital incumbents. Real economy lags — the new industries are small relative to speculative claims. (Perez 2007, p.4; Perez 2002, p.30)
- **Frenzy**: "Irrational exuberance" — capital floods into the new infrastructure far beyond near-term demand. Full constellation of new industries assembled. Financial capital dominates production capital. "Tension between paper wealth and real wealth" peaks. Income polarization: top 0.1% US taxpayers received >10% of declared income during 1920s and 1990s frenzy peaks, declining to ~6% in Deployment periods. (Perez 2007, p.10; Figure 5, Piketty/Saez data)
- **Turning Point**: "The uncertain time between the two periods, when control of the economy tends to pass from financial to production capital." Achieved through crash + government regulation + market-expanding policies. Duration: 2–15 years (shortest: TEP 1, ~2 years; longest: TEP 4, ~14 years including WWII). (Perez 2007, p.10)
- **Synergy**: "Golden Age" — production capital leads; broad-based prosperity; rising employment + productivity; oligopolistic trends develop. Examples: Victorian Boom (TEP 2), Belle Époque (TEP 3), Post-WWII prosperity (TEP 4). (Perez 2007, p.10–11)
- **Maturity**: Products and industries approach saturation; productivity growth slows; "migration of markets and production activities to peripheries"; new technologies that will seed the next irruption are being quietly backed. (Perez 2007, Figure 2 caption, p.11)

**Installation period** = Irruption + Frenzy (~20-30 years): financial capital dominant, inequality rises, old/new paradigm battle. **Deployment period** = Synergy + Maturity (~20-30 years): production capital leads, broad prosperity, institutional "common sense" stabilized.

### Schema — Proposed Fields (extending Bryant Wave 1 stub)

Bryant Wave 1 already stubs `tep_phase: str` on Machine/Polity (Wave 1 findings, Table Machine, row 51). Wave 3 expands to full typed enums and adds four additional fields:

```
tep_paradigm: enum {
  pre_tep_commercial | pre_tep_printing | pre_tep_atlantic |  # [EXTRAP] proto-paradigms
  tep1_industrial | tep2_steam_railways | tep3_steel_electricity |
  tep4_oil_auto | tep5_ict |
  tep6_ai_biotech  # [EXTRAP]
}

tep_phase: enum { irruption | frenzy | turning_point | synergy | maturity }

tep_period: enum { installation | deployment }
# derived: installation if phase ∈ {irruption, frenzy}; deployment if phase ∈ {synergy, maturity}

regional_installer_id: str
# formerly assumed single hegemon; now required for multipolar era
# examples: "uk" | "us" | "us+germany" | "us+china" | "us|china" (bifurcated)

tep_paradigm_contested: bool
# True when paradigm boundary is analytically disputed (e.g., TEP 5/6 boundary circa 2026)
```

All four fields attach to `Machine` (polity-type nodes). `wave_source = "wave3_perez"`. TEP 6 and proto-paradigm fields carry `canon_flag = "[EXTRAP]"`.

---

## Worked Phase Assignments 1700–2026 (≥5 Polities)

**Reading convention**: `paradigm / phase`. Lag/lead relative to the paradigm's core installer noted in brackets. "forced" = TEP arrives as colonial extraction infrastructure, not development tool. Cells marked `—` = no applicable TEP active.

| Polity | ~1700–1770 | ~1771–1848 | ~1848–1908 | ~1908–1970 | ~1971–2001 | ~2001–2026 |
|--------|-----------|-----------|-----------|-----------|-----------|-----------|
| **UK** | pre_tep / maturity (proto-Atlantic peak) | tep1 / irruption→frenzy; tep2 / irruption [core installer both] | tep2 / synergy; tep3 / irruption→frenzy [semi-core; US+Germany leading by 1880] | tep4 / irruption→turning_point [semi-peripheral; US core] | tep5 / irruption→frenzy [City of London financial frenzy; early follower] | tep5 / turning_point→synergy [Brexit disrupts institutional adaptation] |
| **US** | pre_tep / pre-paradigm [colonial; TEP 1 arrives ~1790 as fast follower] | tep1 / synergy [follower]; tep2 / irruption [core from 1840s] | tep2 / synergy [Reconstruction boom]; tep3 / irruption→frenzy [core installer: Carnegie steel, Edison electricity] | tep3 / synergy; tep4 / irruption→frenzy→turning_point [New Deal]; tep4 / synergy [golden age] [core installer throughout] | tep5 / irruption→frenzy [core installer; dot-com bubble] | tep5 / turning_point→synergy [mobile/cloud; + tep6 speculative irruption] |
| **India** | pre_tep / — [Mughal late decline; no TEP contact] | pre_tep / — [East India Company extraction; TEP 1 bypassed] | tep3 / forced_installation [British railways/telegraph for colonial control; ~15yr lag; not development-led] | tep4 / forced_installation then delayed_synergy [independence 1947; ISI model begins TEP 4 deployment on own terms] | tep5 / irruption [IT boom; Infosys/Wipro/TCS as fast-followers from ~1991; ~20yr lag from US irruption] | tep5 / synergy [Aadhaar, UPI, digital India; + tep6 rapid adoption] |
| **China** | pre_tep / — [Qing plateau; actively limits external contact] | pre_tep / — [TEP 1–2 almost entirely bypassed; Opium War 1839 = forced opening] | tep2/3 / forced_installation [treaty port railways; colonial semi-periphery] | tep4 / disrupted_installation [warlord era + WWII + Mao; state heavy industry without capitalist frenzy dynamics; ~40yr lag] | tep4_late + tep5 / transition_irruption [Reform era 1978+: late TEP 4 manufacturing + early TEP 5 ICT; fast-follower-to-core by 2000] | tep5 / frenzy→synergy [BAT platform economy; AI co-installer by 2020; + tep6 contested co-irruption] |
| **Brazil** | pre_tep / — [colonial extraction; sugar/gold] | pre_tep / — [TEP 1–2 bypassed; no industrial irruption; export-dependent] | tep3 / peripheral_irruption [coffee-rubber export boom; railways built for extraction; ~20yr lag; Argentine comparison: brief co-core then exclusion] | tep4 / delayed_installation [ISI under Vargas from 1930; steel/auto/Petrobras; ~25yr lag from US turning_point]; tep4 / synergy+debt [Miracle 1968–80; debt crisis 1982 = peripheral turning_point] | tep4_late + tep5 / maturity_transition [democratization + ICT irruption; commodity supercycle + digital economy] | tep5 / contested_turning_point [political crisis 2015+ disrupts institutional adaptation; DM Day weak] |

**Lag pattern summary**: Core installers (Britain TEP 1–2; US TEP 3–5) experience paradigms ~5–10 years before near-periphery (France, Germany). Semi-periphery (India, Brazil, Argentina) lags ~20–40 years, with colonial-extraction distortion: the paradigm's *physical infrastructure* arrives early (railways, telegraph) but its *developmental logic* arrives only with independence or political rupture. China is the exceptional case: bypassed TEP 1–2 entirely, telescoped TEP 3–5 via state-directed installation, became a co-core installer by TEP 5 late/TEP 6 irruption.

---

## Turchin × Perez Interlock Historical Record

**Format**: `PSI direction` uses Turchin SDT notation (POP, EOVR, FSCL, INST from Wave 2 findings). `Aligned` = Turchin disintegrative phase + Perez Installation/Turning Point; `counter` = Turchin integrative + Perez Deployment.

| Decade | Turchin PSI direction (key components) | Perez phase | Aligned? | WM transition? | Mechanism |
|--------|----------------------------------------|-------------|----------|----------------|-----------|
| 1840s | Rising fast: MMP+EOVR+FSCL elevated across Europe | TEP 2 Turning Point (1848–50): railway mania crash | **CONSTRUCTIVE** | No — failed revolution | Railway mania displaced agricultural labor → MMP ↑; new industrial-financial elite → EMP ↑. Turchin crisis without Perez Deployment reset → abortive revolution; incumbents suppressed it. **Perez Deployment is necessary condition for transition success.** |
| 1890s | Late expansion/early stagflation: POP+EOVR rising; FSCL not yet critical (Gilded Age) | TEP 3 Turning Point (1893–95): Panic of 1893 | **PARTIALLY CONSTRUCTIVE** | No; reform wave only | Financial collapse amplified FSCL (deflation + silver debate). Moderate alignment → Progressive Era institutional reform (anti-trust, central banking), not revolution. |
| 1920s | Turchin ~50yr sub-cycle peak: Mine Wars, Red Scare; EOVR+MMP+FSCL all elevated | TEP 4 frenzy → Turning Point 1929 | **MAXIMUM CONSTRUCTIVE** | No WM; Depression + New Deal reset | Maximum combined signal. 1929 crash reset both cycles simultaneously: Depression = Turchin POP+EOVR collapse; New Deal = Perez Turning Point institutional reorganization. Enabled post-WWII golden age. |
| 1950–1970 | Integrative trough: PSI at 20th-century low ~1955–65 | TEP 4 Deployment golden age | **DESTRUCTIVE** (stabilizing) | No; MM Day stable | Turchin integrative + Perez Deployment = maximum mutual stabilization; most stable period in Western history. Alignment broke ~1970 (Turchin disintegrative + TEP 5 irruption) → rapid instability. |
| 1971–1975 | Disintegrative onset: PSI rising; labor unrest, anti-war mobilization | TEP 4 maturity + TEP 5 irruption (Nixon shock; oil shock 1973) | **CONSTRUCTIVE** | No WM; institutional crisis | Paradigm maturity strips incumbent "common sense" exactly as Turchin disintegrative strips institutional trust → 1970s stagflation, Keynesian legitimacy crisis. |
| 2001–2025 | PSI peak: ~7 (2000) → ~37 (2012), 5× rise; EOVR+MMP+FSCL all critical | TEP 5 Turning Point (dot-com 2001; GFC 2008; ongoing) | **MAXIMUM CONSTRUCTIVE** | **YES — MM→DM WM transition** | Triple alignment: Turchin PSI peak + Perez TEP 5 Turning Point (GFC discredits financial capitalism's "common sense") + Wave 0 Fiat Progress credibility collapse (Covid + GenAI). **Dominant evidence for WM-cluster hypothesis.** |

### WM-Cluster Hypothesis Test — Verdict

**Hypothesis**: World-machine transitions cluster at Perez Turning Points.

**Verdict**: **CONDITIONAL PASS** (medium confidence).

*Evidence for*: MM→DM transition (~2000–2025) clusters exactly at TEP 5 Turning Point window. Triple alignment (Turchin PSI peak + Perez TP + Fiat Progress collapse) is the most parsimonious explanation for DM Day turn-on timing.

*Evidence against*: MM Day turn-on (~1600) predates TEP 1 by 171 years. TEPs 1–4 turning points (1797, 1848, 1893, 1929) produced institutional crises within MM but NOT WM transitions. The relationship is not universal.

*Mechanism*: Both cycles operate through inequality, elite overproduction, and institutional trust erosion. When they converge AND Wave 0's mm_byproduct_load = critical AND narrative_coherence < 0.25, WM transition becomes irreversible. Neither alone suffices: 1848 = Turchin crisis without Perez Deployment → failed revolution; 1950s = Perez Deployment without Turchin disintegrative → stability.

*Simulator implication*: Bias WM-transition proposals when tep_phase = turning_point AND PSI > polity_peak × 0.60. Add `triple_alignment_flag: bool` composite signal.

---

## Pre-1771 Proto-Paradigm Candidates (≥3)

The MM construction phase (1200–1600) precedes Perez's framework entirely. Proto-paradigms are identified by applying Perez's criteria: (1) general-purpose technology or infrastructure; (2) ~50-year irruption-to-turning-point cycle; (3) financial/real decoupling diagnostic marker; (4) institutional reorganization at the Turning Point. All three are [EXTRAP].

### 1. Commercial Revolution / Double-Entry Bookkeeping (~1290–1400) [EXTRAP]

| Phase | Date | Event |
|-------|------|-------|
| Irruption | ~1290 | Bardi/Peruzzi merchant banking houses systematize bills of exchange and letters of credit; double-entry bookkeeping spreads from Genoa/Florence |
| Frenzy | ~1330–1345 | Florentine banking houses extend massive sovereign loans to Edward III; speculative over-lending; paper claims dwarf actual coin reserves |
| Turning Point | **~1345** | **Bardi and Peruzzi banking collapse** — Edward III defaults; first major capitalist financial crash in European history |
| Synergy | ~1350–1400 | Florentine banking reconstituted under tighter guild regulation; Medici family rises with conservative fractional-reserve practices |
| Maturity | ~1400–1450 | Credit instruments spread to Venice, Augsburg, Antwerp; "common sense" of merchant finance standardized |

**Criteria met**: ~55yr irruption-to-TP; financial/real decoupling (paper loans >> real coin); institutional reorganization (Florentine guild banking law reform post-crash). MM timing: anchors the MM's Monarch↔Oligarchy restructuring (Magna Carta, Philip IV vs. Templars).

### 2. Printing Press Revolution (~1450–1530) [EXTRAP]

| Phase | Date | Event |
|-------|------|-------|
| Irruption | 1450 | Gutenberg's press (Mainz); rapid diffusion — 250+ European cities with presses by 1500 |
| Frenzy | ~1470–1500 | Speculative investment in printing workshops; incunabula market overshoots demand; Venice emerges as publishing capital |
| Turning Point | **~1517–1530** | **Lutheran Reformation** — Church authority over information shattered; Augsburg Peace mechanisms emerge = institutional reorganization of information control |
| Synergy | ~1530–1600 | Vernacular standardization; scientific correspondence networks; Protestant/Catholic publishing regularized |
| Maturity | ~1600+ | Standardized grammars, dictionaries; print revolution fully absorbed; directly enables MM Day turn-on (`print_titles_per_capita` Wave 0 signal) |

**Criteria met**: ~65yr irruption-to-TP; incunabula frenzy visible; Reformation = institutional reorganization; directly anchors four of Wave 0's MM Day "moving parts turned on" (matured print revolution, scientific sensibility, legalistic religious pluralism, Don Quixote as narrative-exhaustion signal).

### 3. Atlantic Navigation Revolution (~1492–1570) [EXTRAP]

| Phase | Date | Event |
|-------|------|-------|
| Irruption | 1492 / 1498 | Columbus (1492) + Vasco da Gama (1498) — dual big-bang |
| Frenzy | ~1500–1550 | Portuguese spice trade speculation; Potosí silver rush; Antwerp and Seville financial boom; treasure speculation drives global price revolution |
| Turning Point | **~1550–1570** | **Antwerp crisis (1557)**; Spanish Empire organizes flotas system; Ottoman-Portuguese Indian Ocean stalemate; Treaty of Tordesillas enforcement |
| Synergy | ~1570–1620 | Organized Atlantic trade systems; Dutch entry; maritime insurance; VOC founded 1602 |
| Maturity | ~1620–1660 | Dutch hegemony; trade institutionalized; merges into MM Day's Americas-as-modernity-workroom |

**Criteria met**: ~60yr irruption-to-TP; Potosí speculation = financial/real decoupling marker; flotas + VOC = institutional reorganization; hegemon shift (Portugal → Spain → Netherlands) is Perez-style propagation. Directly enables Wave 0's MM Day "Americas as modernity workroom" and "first full world mapping."

**Overlap note**: All three proto-paradigms run from ~1290–1660, overlapping substantially. This mirrors Perez's observation that paradigms overlap at irruption (each new one bursts while the previous is still at maturity). The MM construction phase thus had three concurrent/overlapping proto-paradigms rather than strictly sequential ones.

---

## TEP 6 (AI/Biotech) Current-Phase Assessment

**As of 2026, by the Perez diagnostic framework, AI is in frenzy phase (TEP 5 late-frenzy or TEP 6 irruption-frenzy — paradigm boundary contested).**

**Perez's own position** (Project Syndicate, March 2024): AI is NOT a new TEP 6. It is "a key development within the still-evolving ICT revolution." The 2010 CJE paper lists "computer-aided biotechnology and new materials" as an industry within TEP 5, not a separate paradigm. This is the Perez-canonical position.

**Prime Radiant dual-frame** (simulator must support both):

- **Frame A — TEP 5 turning_point**: 2026 is within the TEP 5 Turning Point window (post-2001). AI = productive deployment of ICT infrastructure (cloud → AI killer apps). `tep_paradigm = tep5_ict`, `tep_phase = turning_point | synergy`.

- **Frame B — TEP 6 frenzy [EXTRAP]**: AI's cognitive automation discontinuity constitutes a new general-purpose tech cluster. Irruption ~2010–2016 (deep learning, AlphaGo, CRISPR); frenzy 2022+ (ChatGPT, hyperscaler capex race). `tep_paradigm = tep6_ai_biotech`, `tep_phase = frenzy`.

**Diagnostic markers confirming frenzy (whichever frame) as of 2026**:

| Marker | Status 2026 |
|--------|-------------|
| Financial/real decoupling | HIGH: AI valuations >> near-term revenue; Nvidia market cap >> global semiconductor revenue |
| Infrastructure speculation | HIGH: hyperscaler combined capex $250B+ for 2025; datacenter buildout racing capacity demand |
| Speculative bubble signal | PRESENT: Nvidia $600B single-day drop (Jan 2025 DeepSeek shock) = early TP signal |
| Income polarization | RISING: AI gains concentrated in capital/tech elite; knowledge-worker wage suppression beginning |
| Political/institutional response | BEGINNING: EU AI Act (2024); US Executive Orders; bipartisan concerns |

**Turning point timing**: 2025–2032 est. [EXTRAP]. DeepSeek disruption (Jan 2025) = possible leading indicator. Set `tep_paradigm_contested = True` for all polity nodes in this period.

---

## Multipolar TEP Rollout Adaptation

**Original Perez assumption**: Single hegemonic core installer per TEP. Britain (TEP 1–2); US+Germany joint (TEP 3); US (TEP 4–5). Core→near-periphery→far-periphery propagation sequence. "Common sense" is unified globally after Turning Point.

**TEP 5 already strained this model**: US as primary core installer, but China and India as fast-followers who reached co-core status within the Installation period itself (not at maturity lag, as Perez's model predicts for periphery). China's BAT platform economy and India's IT services sector became globally competitive during TEP 5 frenzy, not after deployment.

**TEP 6 breaks the model [EXTRAP]**: Two simultaneous, competing, institutionally incompatible installers:
- **US-installer**: OpenAI/Microsoft, Google/DeepMind, Anthropic, Meta. Regulated under EU AI Act and US Executive Orders. Export-controlled chips (TSMC/ASML supply chain). "Safety-first" common sense emerging.
- **China-installer**: DeepSeek (Jan 2025: matched GPT-4 performance at ~10% compute cost), Baidu ERNIE, Alibaba Qwen, Huawei chips. Distinct regulatory environment. "Efficiency-first" common sense. Closed from US supply chain.

**Key implication**: The TEP's "common sense" — the shared mental model of best practice — is not unified. Two incompatible common senses are being installed simultaneously for the first time in Perez's five-paradigm history. This parallels the DM's pluralist push character (Wave 0): no single coordinating telos.

**Proposed schema extension** (one additional field):

```
regional_installer_id: str
# type: pipe-separated string for simultaneous co-installers
# examples:
#   "uk"               → TEP 1–2 (single hegemon)
#   "us|germany"       → TEP 3 (joint core)
#   "us"               → TEP 4–5 (hegemonic)
#   "us|china"         → TEP 6 [EXTRAP] (bifurcated; incompatible stacks)
#   "us;china"         → TEP 5 late (co-installers; still somewhat compatible)
```

Convention: `|` = bifurcated (incompatible), `;` = co-installing (compatible). The (paradigm, phase, regional_installer_id) triplet replaces the simple (paradigm, phase) tuple for post-2000 nodes.

---

## tep_phase_to_wm_transition_probability Lookup

**Usage**: Prior probability bias for the LLM-edit proposal agent. When the agent proposes edits to a polity's state variables, it consults this table to bias proposals toward transition-flavored edits (adding DM-Dawn machines, rerouting paths away from MM-core nodes) when the TEP phase is conducive. Values: `—` < 0.05 (not applicable); `L` 0.05–0.20; `M` 0.20–0.45; `H` 0.45–0.70; `VH` > 0.70.

| Paradigm | Phase | MM-Dawn active | MM-Day stable | MM-Dusk onset | DM-Dawn building | DM-Day active | LM-Dawn signal |
|----------|-------|:--------------:|:-------------:|:-------------:|:----------------:|:-------------:|:--------------:|
| pre_tep_* [EXTRAP] | any | VH | — | — | — | — | — |
| tep1_industrial | irruption | — | VH | — | L | — | — |
| tep1_industrial | frenzy | — | H | L | M | — | — |
| tep1_industrial | turning_point | — | M | M | M | — | — |
| tep1_industrial | synergy | — | VH | — | L | — | — |
| tep1_industrial | maturity | — | H | L | M | — | — |
| tep2_steam_railways | turning_point (1848) | — | M | M | M | — | — |
| tep3_steel_electricity | turning_point (1893) | — | M | M | M | — | — |
| tep4_oil_auto | turning_point (1929–43) | — | L | H | H | — | — |
| tep4_oil_auto | synergy | — | H | L | M | — | — |
| tep4_oil_auto | maturity | — | M | H | H | M | — |
| tep5_ict | irruption (1971) | — | — | M | H | L | — |
| tep5_ict | frenzy (1985–2001) | — | — | H | H | M | — |
| tep5_ict | turning_point (2001–) | — | — | VH | H | H | L |
| tep5_ict | synergy | — | — | H | M | VH | M |
| tep6_ai_biotech [EXTRAP] | irruption | — | — | VH | L | H | M |
| tep6_ai_biotech [EXTRAP] | frenzy | — | — | VH | — | H | H |
| tep6_ai_biotech [EXTRAP] | turning_point | — | — | VH | — | M | VH |

**Notes**: (1) `triple_alignment_flag` (tep_phase = turning_point AND Turchin PSI > polity_peak × 0.60) should boost any `H` cell to `VH` in the MM-Dusk / DM-Day columns. (2) All TEP 6 rows carry [EXTRAP]; do not use for deterministic computation. (3) MM-Dawn and DM-Dawn columns are not mutually exclusive — both can be active simultaneously in the overlap zone (~1650–1800 for DM-Dawn within MM-Day).

---

## Source Index

### Read directly (this agent)

- Wave 0 findings.md — MM/DM/LM canonical state variables; machine phase table; transition mechanisms
- Bryant Wave 1 findings.md — Machine schema; `tep_phase: str` stub; StateVariable format
- Turchin Wave 2 findings.md — PSI formula (POP/EOVR/FSCL/INST); three superposition cases; WM-cluster structural argument
- brief.md — research targets and output spec
- `matiswiki/essays/concepts/argument-of-progress.md` — DM's AoP framing
- `matiswiki/essays/concepts/fiat-progress.md` — MM Fiat Progress; optimism/pessimism tell
- carlotaperez.org (WebFetch) — TEP 5 current-phase question posed by Perez herself; AI within ICT revolution
- Project Syndicate, Carlota Perez, "What Is AI's Place in History?" Mar 2024 (WebFetch) — Perez's own TEP 6 position
- "Carlota Pérez and the AI boom" (Political Economy of Development blog, Nov 2025, WebFetch) — frenzy phase evidence; institutional failure argument
- jam.dev, "Carlota Perez and the AI revolution" (WebFetch) — current-phase summary
- WebSearch: "Carlota Perez TEP 6 AI biotech paradigm 2024 2025" — supplemental

### Read by sub-subagents

- **Perez (2002), *Technological Revolutions and Financial Capital*** — via sub-subagent; accessed through Perez (2007) Working Paper no. 15 and Perez (2009) Working Paper no. 20 (Tallinn UT open repository), both of which reproduce the 2002 book's core tables with explicit page citations. Key pp.: 9, 14, 18, 20–21, 30, 37, 57, 87. Notes: `notes/perez-2002-book.md`
- **Perez (2010), "Technological revolutions and techno-economic paradigms," *Cambridge Journal of Economics*** — via sub-subagent; accessed as TOC/TUT Working Paper No. 20 (pre-publication ms). Key contribution: TEP = meta-paradigm; three-level hierarchy (technical paradigm / technology system / TEP); four-branch taxonomy (motive/carrier/infrastructure/induced); no TEP 6 hint. Notes: `notes/perez-2010-cje.md`
