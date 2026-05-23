# Synthesis — Pre-Composition Notes

**Written**: 2026-05-23  
**Purpose**: Key facts to pull into findings.md, organized by output section  
**Sources**: perez-2002-book.md, perez-2010-cje.md, carlotaperez-web.md, tep6-web-commentary.md, turchin findings, wave0 findings, brief.md

---

## For Section 1: TEP Formalism

**Canonical 5 TEPs (Perez 2002, p.57; reproduced in working papers 2007/2009):**

| TEP# | Name | Irruption | Turning Point | Core installer |
|------|------|-----------|---------------|----------------|
| 1 | Industrial Revolution | 1771 (Arkwright mill) | 1793–97 | Britain |
| 2 | Steam and Railways | 1829 (Stephenson's Rocket) | 1848–50 | Britain → Continent/US |
| 3 | Steel, Electricity, Heavy Engineering | 1875 (Carnegie Bessemer steel) | 1893–95 | US + Germany |
| 4 | Oil, Auto, Mass Production | 1908 (Ford Model-T) | 1929–43 | US → Europe |
| 5 | ICT | 1971 (Intel microprocessor) | 2001–?? | US → Europe/Asia |

**6th (speculative, not Perez-canonical)**: TEP 6 AI/Biotech [EXTRAP], irruption ~2010–2016

**5 phases + Installation/Deployment periods:**
- **Irruption**: financial capital backs new entrepreneurs; real economy lags; "early new products"
- **Frenzy**: "irrational exuberance"; bubble; financial/real decoupling peaks; "full constellation of new industries assembled"
- **Turning Point**: "uncertain time between the two periods"; crash + state-led institutional reorganization; typically 2–15 years
- **Synergy**: "Golden Age"; production capital leads; broad-based prosperity; oligopolistic trends
- **Maturity**: "last new products"; saturation; migration to periphery; search for next paradigm
- Installation period = Irruption + Frenzy (~25 years)
- Deployment period = Synergy + Maturity (~25 years)
- "Common sense" = the TEP's mental model of best practice; takes 20–30 years for institutions to adopt

**Schema enums to propose:**
```
tep_paradigm: enum {
  pre_tep_commercial | pre_tep_printing | pre_tep_atlantic |
  tep1_industrial | tep2_steam_railways | tep3_steel_electricity |
  tep4_oil_auto | tep5_ict | tep6_ai_biotech
}
tep_phase: enum {irruption | frenzy | turning_point | synergy | maturity}
tep_period: enum {installation | deployment}
regional_installer_id: str  # new; formerly assumed single hegemon
tep_paradigm_contested: bool  # for TEP 5/6 boundary
```

Bryant Machine already has `tep_phase: str` stub (Wave 1 findings, p.51). Wave 3 expands to full typed enums + adds `tep_paradigm`, `tep_period`, `regional_installer_id`.

---

## For Section 2: Polity Phase Assignments

**Key patterns:**
- UK: core installer for TEP 1–2; semi-peripheral for TEP 3–5
- US: fast follower TEP 2; core installer TEP 3–5; contested with China on TEP 6
- India: TEP 3–4 arrive as colonial extraction tools; TEP 5 enables fast-following development
- China: bypasses TEP 1–2 (Qing isolation); TEP 3–4 via forced installation; TEP 5 fast-follower-to-core
- Brazil: TEP 3 as export boom; TEP 4 delayed (~25yr); TEP 5 commodity cycle + political disruption

**Key Perez principle**: "Propagation tends to go from core to near periphery and then, at maturity, to further and further peripheries." But: China/India/Argentina as exceptions — fast-following in Installation period when paradigm is "globalizing by nature."

---

## For Section 3: Turchin × Perez Interlock

**Carried over from Turchin findings:**
- **1848**: CONSTRUCTIVE (Railway mania frenzy + Turchin crisis) → failed transition (no Deployment)
- **1920–1929**: MAXIMUM CONSTRUCTIVE (TEP 4 frenzy + Turchin sub-cycle peak) → Depression + New Deal reset
- **1950–1970**: DESTRUCTIVE/stabilizing (TEP 4 golden age + Turchin integrative) → most stable period

**New cases to add:**
- **1893–1895**: TEP 3 turning point (Panic of 1893) + Turchin late expansion/stagflation (Gilded Age) → partially constructive; political reform movement follows (Progressive Era)
- **1971–1975**: TEP 5 irruption + TEP 4 maturity/turning point (Nixon shock, Oil shock) + Turchin disintegrative phase beginning → instability surge (Vietnam protests, urban riots, stagflation)
- **2001–2025**: TEP 5 turning point + Turchin PSI peak (~2020) → MM→DM transition zone; most important alignment for WM

**WM-cluster hypothesis verdict**: CONDITIONAL PASS.
- Strong evidence: MM→DM transition (~2000–2025) clusters exactly at TEP 5 turning point (2001–2025)
- Counter-evidence: MM Day turn-on (~1600) predates Perez framework entirely; TEP turning points 1793, 1848, 1893 produced institutional crises within the MM but not WM transitions
- **Mechanism**: Perez turning points create institutional vacuums (discredited incumbent institutions) + Turchin disintegrative phase creates counter-elite pressure → together force the hand of WM transition. Neither alone sufficient (1848: Turchin crisis without Deployment → failed revolution; 1950s: Perez Deployment without Turchin disintegrative → stability)

---

## For Section 4: Pre-1771 Proto-Paradigms

**Three candidates:**

1. **Commercial Revolution / Double-Entry Bookkeeping (~1290–1400)**
   - Irruption: ~1290 (Bardi/Peruzzi systematize bills of exchange; double-entry spreads from Genoa/Florence)
   - Frenzy: ~1330–1345 (Florentine banking houses extend massive sovereign loans; "irrational exuberance")
   - Turning Point / Crash: ~1345 (Bardi + Peruzzi fail; Edward III default — first major capitalist financial crash)
   - Synergy: ~1350–1400 (Medici reconstitution; tighter guild banking regulation)
   - Maturity: ~1400–1450 (credit instruments spread to Venice, Augsburg, Antwerp)
   - Key input: cheap credit instruments (bills of exchange replace costly physical coin)
   - Carrier branch: merchant banking houses (Bardi, Peruzzi, Medici)
   - Criteria met: ~55yr irruption-to-TP cycle; financial frenzy clear; institutional reorganization clear; [EXTRAP]

2. **Printing Press Revolution (~1450–1530)**
   - Irruption: 1450 (Gutenberg; rapid spread — 250+ cities with presses by 1500)
   - Frenzy: ~1470–1500 (speculative publishing investment; incunabula market overshoots demand)
   - Turning Point: ~1517–1530 (Lutheran Reformation = institutional reorganization of information control; Church authority shattered)
   - Synergy: ~1530–1600 (vernacular standardization; scientific networks; Protestant/Catholic publishing)
   - Maturity: ~1600+ (standardized grammars, dictionaries, encyclopedias; anchors MM Day turn-on)
   - Key input: cheap movable type + paper (replication cost collapses)
   - Carrier branch: bibles, pamphlets, legal codes
   - Criteria met: ~65yr irruption-to-TP; financial frenzy visible; institutional reorganization (Reformation) dramatic; directly produces MM Day markers; [EXTRAP]

3. **Atlantic Navigation Revolution (~1492–1570)**
   - Irruption: 1492 (Columbus) / 1498 (Vasco da Gama) — dual big-bang
   - Frenzy: ~1500–1550 (Portuguese spice speculation; Potosí silver rush; Antwerp and Seville boom)
   - Turning Point: ~1550–1570 (Antwerp crisis 1557; flotas system organized; Ottoman-Portuguese balance in Indian Ocean; Treaty of Tordesillas enforcement)
   - Synergy: ~1570–1620 (organized Atlantic trade; Dutch entry; maritime insurance; VOC 1602)
   - Maturity: ~1620–1660 (Dutch hegemony; trade institutionalized)
   - Key input: caravel/galleon design + navigational instruments (ocean travel cost collapses)
   - Carrier branch: treasure fleets, spice cargoes; leads to MM Day "Americas as modernity workroom"
   - Criteria met: ~60yr irruption-to-TP; financial frenzy (Potosí speculation) clear; institutional reorganization (flotas, VOC); hegemon shift (Portugal → Spain → Netherlands); [EXTRAP]

---

## For Section 5: TEP 6 Current-Phase Assessment (2026)

**Perez's own position (Project Syndicate, 2024)**: AI is within TEP 5 (ICT), not TEP 6.
**2010 CJE paper**: "Computer-aided biotechnology" is listed as an industry within TEP 5.

**But for Prime Radiant (EXTRAP framing)**:
- If TEP 5 paradigm: 2026 = turning_point/early_synergy (post-2001 crash through 2026)
- If TEP 6 paradigm [EXTRAP]: 2026 = frenzy (irruption ~2010–2016, frenzy 2022–)

**Diagnostic markers for FRENZY as of 2026:**
- Financial/real decoupling: AI valuations >> near-term revenue; Nvidia $600B single-day drop (Jan 2025 DeepSeek shock) = early turning-point signal
- Infrastructure over-investment: hyperscaler capex $250B+ combined 2025
- Income polarization: AI gains concentrated in capital/tech elite
- Fraud/moral breakdown: AI startup governance failures (Inflection, etc.)
- Political response beginning: EU AI Act (2024), US Executive Orders

**Turning point timing**: est. 2025–2032 [EXTRAP]; DeepSeek as possible leading indicator of collapse

---

## For Section 6: Multipolar Extension

**Perez assumes single hegemon**: Britain (TEP 1–2), US+Germany (TEP 3), US (TEP 4–5).
**TEP 5 late deployment**: US + China as co-installers from ~2000 (BAT + FAANG).
**TEP 6 [EXTRAP]**: Unprecedented bifurcation — US (OpenAI, Google, Anthropic) vs. China (DeepSeek, Baidu) with incompatible regulatory environments and export-controlled chip stacks.

**Schema extension**:
```
regional_installer_id: str  # e.g. "uk" | "us" | "us+germany" | "us+china"
```
This extends the (paradigm, phase) tuple to a (paradigm, phase, regional_installer_id) triplet.
