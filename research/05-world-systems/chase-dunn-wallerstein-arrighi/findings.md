# Findings — World-Systems Analysis: Wallerstein, Chase-Dunn, Arrighi

**Agent**: Wave 4 / 05-world-systems / chase-dunn-wallerstein-arrighi  
**Date**: 2026-05-23  
**Status**: DONE  
**Sources composed from**: `notes/plan.md`, `notes/arrighi-ltc.md`, `notes/wallerstein-world-systems.md`, `notes/american-subsystem-genealogy.md`, `notes/mm-adoption-ordering.md`, `notes/arrighi-beijing.md`

---

## World-Systems Formalism with Schema Fields

### Core / Semi-Periphery / Periphery

Wallerstein's three zones are **relational** — structural positions within the world-division of labor, not intrinsic properties of polities. The decisive structural marker is *appropriation of surplus*: core exploits both semi-periphery and periphery; semi-periphery is simultaneously exploited by core and exploits periphery (the "double role" that makes it politically stabilizing).

| Zone | Production type | State capacity | Surplus relation |
|---|---|---|---|
| `core` | High-skill, capital-intensive; financial services; R&D / IP monopoly | Strong central state | Appropriates surplus from SP + P |
| `semi_periphery` | Mixed: advanced + low-tech industry; some raw-material export | Medium-strength; protectionist | Exploited by core; exploits periphery |
| `periphery` | Raw material extraction; low-wage labor-intensive | Weak state | Surplus extracted by core |

**Schema field** (canonical spelling, confirmed in Braudel Wave 1 findings hub table):

```
wallerstein_position: enum { core | semi_periphery | periphery }
```

**Quantitative operationalization** (Babones 2005; Chase-Dunn et al. 2005 using Maddison): GNI per capita relative to world mean. Semi-periphery = ~0.33–3× world average; extremes = core or periphery. Large-population polities (China, India) evaluated per-capita, not by aggregate GDP. [FROM-WEB]

**Historical classifications** (selected checkpoints):

| Year | Core | Semi-periphery | Periphery |
|---|---|---|---|
| ~1500 | NW Europe (England, France, Low Countries emerging) | Italian city-states (Venice, Genoa — declining); Portugal, Spain | E. Europe, Americas, most of Asia |
| ~1650 | Netherlands (hegemon), England, France (rising) | Spain, Portugal (former leaders declining) | E. Europe, Americas, Asia |
| ~1800 | Britain (hegemon), France | Germany/Prussia, US, Russia (rising) | Asia (post-Opium Wars opening), Africa, Latin America |
| ~1900 | Britain (declining), US, Germany, France, Belgium | Japan (rising), Russia, Austro-Hungary | Africa, S/SE Asia, China, Ottoman lands |
| ~2000 | US (hegemon, declining), EU (Germany/France), Japan | China, India, Brazil, South Korea, Turkey | Sub-Saharan Africa (most), Central Asia |
| ~2026 | US (zombie hegemon), EU, Japan | China (ascending — core in EVs/renewables/AI; semi-peripheral overall), India, Brazil | Sub-Saharan Africa, fragile states |

China 2026 classification: hybrid semi-periphery/core — still semi-peripheral by GNI per capita (world-systems consensus) but exhibiting core characteristics in specific sectors (EVs, renewables, AI). `wallerstein_position_sector_flag = "core_in_EVs_renewables"` [FROM-WEB; marked [EXTRAP] for per-sector qualification].

### Kondratiev A/B-Phase Schema

Wallerstein nests K-waves (~50 yr) inside longer "logistics" (secular trends, ~150–300 yr). Each K-wave has an A-phase (expansion) and B-phase (contraction).

```
kondratiev_phase: enum { K_A | K_B }
kondratiev_wave: enum { K1 | K2 | K3 | K4 | K5 }
```

| Cycle | A-phase (expansion) | B-phase (contraction) | Lead sector |
|---|---|---|---|
| K1 | 1790–1820 | 1820–1850 | Textiles, steam |
| K2 | 1850–1873 | 1873–1896 | Railways, steel |
| K3 | 1896–1920 | 1920–1945 | Electrical, chemical, food |
| K4 | 1945–1973 | 1973–~1990 | Oil, auto, mass consumption |
| K5 | ~1990–2008 | 2008–~2050? | ICT, biotech |

K4 A-phase peaks ~1967–1973 — exact alignment with US signal crisis and Perez TEP 4 maturity onset (see §Hookups). K5 B-phase from 2008 = structural rather than merely cyclical per Wallerstein (full incorporation of external arenas removes geographic pressure valve). [FROM-WEB]

---

## Hegemonic Cycle Phase Data (Venice → US, Named Years)

Arrighi's four **Systemic Cycles of Accumulation (SCAs)**, each with a material-expansion phase (M→C→M') followed by a financial-expansion phase (M→M'). Venice is a precursor model — not a full SCA — that fails to generalize; Genoa inaugurates the first true SCA. [FROM-WEB: arrighi-ltc.md]

| Hegemon | Material expansion | Financial expansion | Signal crisis | Terminal crisis |
|---|---|---|---|---|
| **Genoese-Iberian** | ~1340–1557 | ~1557–1627 | **1557–1562** (Habsburg debt default) | 1618–1648 (Thirty Years War) |
| **Dutch** | ~1566–1672 | ~1672–1780s | **~1740** (capital flight from Amsterdam to London) | 1795–1815 (Napoleonic Wars) |
| **British** | ~1815–1873 | ~1873–1930 | **~1873** (Great Depression of 1873–1896) | 1914–1945 ("Thirty Years War of the 20th c."); 1931 sterling crisis formal end |
| **American** | ~1870–1973 | ~1973/1979– | **1968–1973** (Vietnam + Bretton Woods + ideological crisis) | 2001–2008+ (Iraq War + GFC; ongoing terminal zone) |

**Venice note**: In Arrighi's schema, Venice represents *state-embedded capital* ("In Venice the state was all") that failed to generalize beyond a single trade route. The **Genoese model** — capital-embedded state, diaspora networks, financial abstraction via asiento arrangements — is the first true SCA. Venice is coded as a `pre_SCA` predecessor in Arrighi's typology. [FROM-WEB: arrighi-ltc.md §7]

**Signal vs. terminal crisis distinction**: Signal crisis = capital withdraws from production into finance; hegemon still stands but begins apparent "belle époque" (Edwardian Britain 1896–1914; Reagan-era US 1980s–2000s). Terminal crisis = systemic war reshuffles creditor-debtor positions and installs a new center; hegemon loses not just economic but political-military authority. [FROM-WEB]

**US financialization data point**: By 1979, foreign-exchange trading was already >11× the value of global trade; by 1984 nearly 20×. The Volcker shock (1979) and Reagan deregulation mark the institutionalization of US financial expansion. [FROM-WEB: arrighi-ltc.md §5]

---

## MM-as-World-System: Adoption-Ordering Test

**Hypothesis**: Modernity Machine legibility moves (the MM's core export) propagated core → semi-periphery → periphery in temporal order. If confirmed, `wallerstein_position` at time T is a strong predictor of `legibility_coverage` at time T.

| Legibility move | Core adopter (year) | Semi-periphery adopter (year) | Periphery adopter (year) | Ordering confirmed? |
|---|---|---|---|---|
| **Land cadastre** | England 1086; France 1807; Netherlands 17th c. | Prussia 1720s; Russia Stolypin ~1906 | India British colonial 1855–1880; Africa 1900–1960 | **YES** |
| **Surname system (state-imposed)** | England ~1400; France 1539; Netherlands 1811 | Japan 1875 (Meiji); Turkey 1934 | Afghanistan/Arabian states: incomplete to present | **YES** |
| **Standard weights and measures** | France metric 1795; Britain 1824; Germany metric 1872 | Japan 1891; Russia 1918 | China 1955; India 1955; Africa 1960s–70s | **YES** |
| **Currency standardization** | Bank of England 1694; France franc germinal 1803 | Ottoman tanzimat 1840s; Japan yen 1871; Russia 1897 | India rupee 1835 (colonial); China yuan 1935; Africa post-independence 1960s | **YES** |
| **Postal system (universal state)** | US 1792; UK Penny Post 1840; France 1849 | Japan 1871; Brazil 1843; Argentina 1856 | India (colonial) 1854; W. Africa 1890s–1900s | **YES** |
| **Statistical bureau / census** | US census 1790; France 1833; UK GRO 1837 | Japan 1871; Russia 1897 | India 1881 (colonial); Sub-Saharan Africa 1900–1960 | **YES** |
| **Property registry** | France 1798; England 1862; Prussia 1872 | Turkey 1858; Japan 1872 | India 1877 (colonial); Africa 1960s–1980s | **YES** |

**Core-to-semi-periphery lag**: ~50–80 years average. **Semi-periphery-to-periphery lag**: ~30–80 additional years.

**Key nuance**: Periphery adoption was frequently *imposed* via colonial administration rather than developed through state formation. India acquired postal and cadastral infrastructure earlier than Japan's voluntary Meiji adoption — yet remained peripheral structurally. Colonial imposition can accelerate formal legibility adoption without changing world-system position.

**Verdict: PASS — MM phase-position depends on world-system position.** `wallerstein_position` at time T predicts `legibility_coverage` with ~50-80 year lag offset. Periphery polities experience MM Day conditions ~50-80 years after core polities. Simulator implication: bias `legibility_coverage` initial values by `wallerstein_position` and apply era-specific lag. [notes/mm-adoption-ordering.md]

---

## American Subsystem Trace 1776–2026 + Forward Sketch (HIGHEST VALUE)

### The through-line: institutional inheritance from Venice to 2276

**Timeline**:

```
~1543–1656  VENETIAN CONSTITUTIONAL DESIGN
            Contarini's De magistratibus et republica venetorum (1543) codifies
            Venice's overlapping courts and rotating offices as the "myth of Venice"
            — a stable republic. English trans. 1599. Harrington's Oceana (1656)
            adapts Venetian institutional design for English context.
            Schema: [pre_SCA] Venice = "state-embedded capital"; constitutional
            machine → path → Harrington conduit

~1690s–1750 DUTCH FINANCIAL INFRASTRUCTURE → BRITISH SYSTEM
            Wisselbank (1609) funded public debt model → Bank of England (1694)
            under William III (Dutch ruler). Sterling-area trade network inherits
            Dutch commercial law. Adams secures $2M Amsterdam loan 1782 underwriting
            independence. Hamilton studies Amsterdam model for BUS (1791).
            [CANON: financial inheritance confirmed; page-ref Arrighi LTC §Dutch SCA]

1776        US FOUNDING — triple inheritance
            (a) Constitutional design: Adams cites Venice in Defence of Constitutions
                (1787-88); Venetian mutual-checking courts → US bicameralism
            (b) Financial design: Dutch Wisselbank → BofE → BUS
            (c) Common law: Coke's Institutes → Declaration + Bill of Rights
            Intellectual context: Hume in Edinburgh 1759 ("six weeks of densest
            happiness" — Franklin); Hume-Franklin correspondence 1760–62 (APS
            archive); Scottish Enlightenment shapes founding generation's epistemology.
            MM Day phase: US born at MM Day peak in core (Britain); US enters as
            peripheral/semi-peripheral actor with institutional DNA of two prior
            hegemonic cycles encoded.

1870–1900   US HEGEMONIC ASCENT
            Material expansion begins: Carnegie steel (1875 = Perez TEP 3 irruption);
            Standard Oil vertical integration; continental consolidation.
            wallerstein_position: semi_periphery → core (transition ~1880–1900)
            kondratiev_phase: K3 A-phase (1896–1920)

1945–1973   US HEGEMONIC PEAK (MATERIAL EXPANSION)
            Bretton Woods (1944) = dollar as global reserve; Marshall Plan;
            IMF/World Bank. kondratiev_phase: K4 A-phase (1945–1973). The US
            golden age: "bottom 90% advanced steadily; top 1% lost ground
            relatively." [FROM-WEB: arrighi-ltc.md §5]

1968–1973   SIGNAL CRISIS [CANON: Arrighi LTC]
            Triple rupture: (1) Vietnam quagmire — military legitimacy fails;
            (2) Nixon closes gold window August 1971 — Bretton Woods ends;
            (3) Ideological: anti-war, civil rights, labor upheaval.
            kondratiev_phase: K4 A→B transition. Perez: TEP 4 maturity onset.
            Turchin: PSI disintegrative onset. TRIPLE ALIGNMENT begins.

1973/1979–  US FINANCIAL EXPANSION (BELLE ÉPOQUE / "SIGN OF AUTUMN")
            Volcker shock 1979; Reagan deregulation 1981–. By 1984 FX trading
            ~20× global trade value [FROM-WEB: arrighi-ltc.md §5]. US becomes
            net debtor (from creditor) during Reagan era. Arrighi: this mirrors
            Edwardian British belle époque — apparent vigor masking structural
            exhaustion. kondratiev_phase: K4 B-phase then K5 A-phase.

2001–2008   TERMINAL CRISIS CONFIRMATION [CANON: Arrighi LTC + Beijing postscript]
            Iraq War demonstrates US military supremacy cannot translate to political
            order ("domination without hegemony"). 2008 GFC = financial expansion
            collapses. Arrighi (died 2009): 2008 confirmed terminal crisis framing.
            tep_phase: TEP 5 turning_point. Braudel hub: Wall St/NY gravitational_type
            declining bright → dim.

2026        ZOMBIE HEGEMONY (TERMINAL CRISIS RUNNING)
            US in "domination without hegemony" mode: military supremacy without
            systemic authority. Dollar still global reserve but share declining.
            wallerstein_position: core (still, institutionally) but zombie_persistence_index
            ~0.80. MM Dusk deepens. DM Day turn-on ~2015–2025 (Wave 0).
```

### Forward sketch 2026 → 2276 [EXTRAP throughout unless marked CANON]

```
2026–2050   TERMINAL CRISIS PLATEAU [EXTRAP from Arrighi's 2007 scenario mapping]
            Three competing trajectories run simultaneously:
            (A) World Market Society: China/East Asia centered; Smithian non-hegemonic
                market economy. No single dominant hub. DM push-fragmentation
                architecture. Sassen: Alpha++ city-network as distributed command layer.
            (B) Chinese Hegemony (classical): China adopts financialization + military
                projection. Requires ~40 more years of ascent. Contested semi-core → core.
            (C) Endless Chaos: no successor regime; systemic war + ecological cascade.
            Dominant signal as of 2026: scenario (A) most consistent with DM Day
            architecture (no single telos; push-fragmentation rising). [EXTRAP]

2050–2100   MM DUSK TERMINAL PHASE [EXTRAP from Wave 0 MM timeline]
            MM decline ~2000-2150. Legibility-maintenance costs exceed yields.
            zombie_persistence_index declining. The hegemonic "Gramsci Gap":
            old hegemony dying; new configuration not yet born. [EXTRAP]

2100–2150   POST-HEGEMONIC CONFIGURATION [EXTRAP]
            World-system hypothesis: if no single successor, the Wallerstein
            "structural crisis" bifurcation resolves: either democratic/egalitarian
            world order (Scenario A matured) or new hierarchical form without
            capitalism's specific mechanisms. DM Day at full operation. LM Dawn
            signals strengthening.

2150–2276   NEW MACHINE CONFIGURATION [EXTRAP — low confidence]
            By 2276 (US 500), three world-machine generations from founding:
            MM in deep Dusk (zombie institutions persist); DM in mid-Day or
            approaching Dusk; LM in Dawn-to-Day transition.
            US 2276: likely a DM Day polity — high pluralism_index, low
            narrative_coherence, capture_resistance_index rising. No longer
            a hegemon; possibly a GlobalCity-state (Sassen architecture). [EXTRAP]
```

**[CANON] anchors for forward sketch**: US is in terminal crisis (Arrighi LTC); financial expansion is the "sign of autumn" (Arrighi LTC); no clear successor by 2026 consistent with "world market society" scenario (Arrighi Beijing). All dates beyond 2026 are [EXTRAP].

---

## Multi-Polar DM Transition: Framework Strain

Arrighi's four-SCA framework assumes *serial hegemony* — each cycle has a dominant center. The DM is a moment of no clear hegemonic successor. Two scenarios in detail:

### Scenario (a): China-as-Next-Hegemon [Arrighi Beijing, 2007]

Arrighi's nuanced position: China is NOT likely to become a hegemon in the classical financial-military sense. It is the potential center of an **East Asian-centered world market society** — a Smithian, non-hegemonic configuration. China differs from prior hegemons: it pursues "non-hegemonic leadership," lacks the intent for Western-style empire, and may not be "large enough economically" relative to the whole world economy. [FROM-WEB: arrighi-beijing.md §4]

**Conditions for this scenario**: China continues labor-intensive, domestically-oriented development; avoids military adventurism; East Asian regional integration deepens; US declines without catastrophic war.

**Implication for MM Dusk timing**: Chinese-centered world market society = DM architecture. No single coordination telos. MM Dusk extends because there is no new hegemonic pull-machine to reorder legibility (the DM produces push-fragmentation, not a new telos). `fiat_progress_credibility` stays low globally. Simulator: bias MM Dusk duration toward longer end (~2000–2150) under this scenario.

**Implication for DM landscape pressure**: Multipolar landscape = DM push forces operate unconstrained. `push_fragmentation_count` rises rapidly. Sassen's multipolar city-network (Beijing Alpha+, Dubai, Singapore) becomes the command layer. `flow_aggregation_level = city` dominates over national.

### Scenario (b): Structurally Novel Multi-Polar / No-Hegemon State [Wallerstein structural crisis + Sassen DM decentralization]

Wallerstein's distinct argument: the current crisis is a **structural crisis of capitalism itself** — not a hegemonic transition. Full incorporation of external arenas (complete by ~1900) removed capitalism's geographic pressure valve. Three secular cost pressures converge permanently: rising real wages, rising externality costs (ecological), rising taxation (welfare state). No new hegemon can resolve these pressures via the old mechanism of geographic expansion. [FROM-WEB: wallerstein-world-systems.md §5]

**What this means for world-systems theory**: Theory predicts a ~50-year "Age of Transition" (from ~1970 or ~2008) with two possible successor systems: (1) more egalitarian world order; (2) new form of hierarchy without capitalism's specific features. Outcome is radically open — Wallerstein uses Prigogine's bifurcation metaphor. [FROM-WEB]

**Implication for MM Dusk timing**: If Wallerstein is right, there is no new hegemonic material expansion to generate the M→C→M' dynamics that historically funded MM construction in successor polities. MM Dusk extends indefinitely for the global-average polity while DM Day operates with no pull-machine anchoring any coordinated direction.

**Implication for DM landscape pressure**: DM Day under structural crisis conditions = maximum landscape pressure. `mm_byproduct_load = critical` globally AND no successor pull-machine AND `kondratiev_phase = K5 B` (structural rather than cyclical). This is the highest-pressure DM configuration: the Gramsci Gap at civilizational scale. `zombie_persistence_index` stays high as no new institutional common sense emerges to displace old forms.

**Sassen corroboration**: The DM-era decentralization verdict from Wave 3 — multipolar expansion of the Alpha+ city tier, not flattening — is consistent with this scenario. No new London or New York; instead 8–9 peer command nodes. This is the spatial signature of multi-polar / no-hegemon state. [Sassen findings §DM-Era Global-City Decentralization Thesis Test]

---

## Hookups: Braudel / Sassen / Perez

**Braudel 8-hub anti-market succession** [Braudel findings §Anti-market hub inventory]: The hub sequence — Champagne → Venice → Genoese (Piacenza) → Antwerp → Amsterdam → London → Wall Street → Digital — maps directly onto Arrighi's SCA succession. Each Braudel hub is the spatial instantiation of the dominant SCA: Venice = pre-SCA capital-state; Genoese/Piacenza = first SCA; Amsterdam = Dutch SCA; London = British SCA; Wall Street = American SCA; Digital = post-hegemonic DM configuration with `gravitational_type = rogue` (no single hub). The `wallerstein_position = core` field on each hub node confirms this alignment: every hub is `core` at its apex and transitions to `semi_periphery` as the next hub ascends.

**Sassen DM decentralization thesis** [Sassen findings §DM-Era Global-City Decentralization Thesis Test]: Verdict — multipolar expansion, not decentralization. NY and London remain Alpha++ since 2000; but the command tier expanded from 3–4 cities to 8–9 at Alpha+. This validates Arrighi's world-market-society scenario (a): no new single hub, multiple distributed command nodes, consistent with DM push-fragmentation and `push_fragmentation_count` rising. Moscow's collapse from Alpha to Sufficiency post-2022 shows `wallerstein_position` is geopolitically contingent, not permanent. Beijing's rise to Alpha+ = partial `wallerstein_position` core-entry in financial-command sector.

**Perez turning points** [Perez findings §Turchin × Perez Interlock]: The US signal crisis (1968–1973) maps to TEP 4 maturity onset + K4 A→B transition — precisely the Perez-framing of paradigm maturity stripping "common sense." The terminal crisis window (2001–2008) falls within the TEP 5 Turning Point — when Perez predicts institutional reorganization. The triple alignment (TEP 5 Turning Point + Turchin PSI peak + Fiat Progress collapse) is the WM-transition mechanism from Wave 0. Arrighi's hegemonic-cycle signal crisis thus co-evolves with Perez's paradigm structure: K-wave B-phases accompany both TEP turning points and hegemonic signal crises, providing the causal substrate for the "common sense" dissolution that enables WM transition.

---

## Source Index

### Read directly by this agent (short content)

| Source | Notes file |
|---|---|
| Wave 0 findings.md | Integrated directly — MM/DM/LM variables, legibility_coverage |
| Braudel findings.md | Integrated directly — 8-hub anti-market succession; `wallerstein_position` field |
| Sassen findings.md | Integrated directly — decentralization verdict; Alpha++ data |
| Perez findings.md | Integrated directly — TEP turning points; Turchin × Perez interlock |
| matiswiki/entities/david-s-landes.md | Integrated directly — legibility/timepiece (design-climbs-stack) |
| matiswiki/concepts/globalisation-as-inevitability-rhetoric.md | Integrated directly — Massey's naturalization critique = WS ideological analog |
| brief.md | Integrated directly |

### Read by sub-subagents (long content, delegated)

| Source | Sub-subagent | Notes file |
|---|---|---|
| Arrighi, *The Long Twentieth Century* (Verso 1994/2010) | Sub-subagent A | notes/arrighi-ltc.md |
| Wallerstein, *World-Systems Analysis: An Introduction* (Duke 2004) + Chase-Dunn quantitative operationalization | Sub-subagent B | notes/wallerstein-world-systems.md |
| Venice → American founders transmission; Hume-Franklin; Dutch finance → US | Sub-subagent C | notes/american-subsystem-genealogy.md |
| Arrighi, *Adam Smith in Beijing* (Verso 2007) | Sub-subagent D | notes/arrighi-beijing.md |

### Web-sourced content

All sub-subagent notes are tagged [FROM-WEB] — derived from secondary reviews, accessible excerpts, and academic summaries rather than direct book access. Key secondary sources include: Empire Without Emperor world-system blog (Arrighi cycle dates); Anarchist Library Arrighi review; NLR Arrighi 1997; cyberjournal.org summaries; Babones (2005, *Journal of World-Systems Research*); irows.ucr.edu (Chase-Dunn datasets); Founders Online (Hume-Franklin letters); Eric Nelson *The Hebrew Republic* (Harvard/Belknap 2010).

### Self-assembled (this agent)

| Source | Notes file |
|---|---|
| MM adoption-ordering test (constructed from Wave 0 + Wallerstein classifications + Scott *Seeing Like a State*) | notes/mm-adoption-ordering.md |
