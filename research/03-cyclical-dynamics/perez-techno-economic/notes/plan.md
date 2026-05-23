# Plan — perez-techno-economic research

**Date**: 2026-05-23  
**Branch**: agent/perez-techno-economic  
**Agent**: Wave 3, perez-techno-economic concept layer

---

## Context loaded

Read before writing this plan:
- `Prime Radiant.md` — model not prediction; revisable
- `research/README.md` — operational handles emphasis; 2000–4000 word budget
- `research/00-world-machines-eras/findings.md` — canonical state variables (POP/EOVR/FSCL/INST); MM Day 1600–2000; DM Day ~2015+; LM Dawn ~2000+
- `research/01-ontology/bryant-onto-cartography/findings.md` — Machine schema; `tep_phase` already stubbed as Wave 3 field on Machine
- `research/03-cyclical-dynamics/turchin-structural-demographic/findings.md` — PSI formula; phase superposition analysis; 1848, 1920s, 1950–70 worked cases
- `research/03-cyclical-dynamics/perez-techno-economic/brief.md` — 5 questions + outputs
- `matiswiki/essays/concepts/argument-of-progress.md` — AoP = DM's alternative to Fiat Progress
- `matiswiki/essays/concepts/fiat-progress.md` — Fiat Progress = MM legitimating narrative

Key dependency from Turchin findings already resolved: PSI structure, phase-superposition with Perez (1848, 1920s, 1950–70 cases), WM-cluster hypothesis (structural argument, MEDIUM confidence). This brief needs to go deeper on the Perez side and extend to more decades.

---

## Five load-bearing outputs

1. **TEP formalism + phase typology** — 5 (or 6) TEPs since 1771, canonical dates, 5 phases, schema enums
2. **Worked phase assignments 1700–2026 ≥5 polities** — UK, US, India, China, Brazil
3. **Turchin × Perez interlock** — extend Turchin findings' 3 cases to more decades; test WM-cluster hypothesis
4. **Pre-1771 proto-paradigms ≥3** — MM construction phase 1200–1600
5. **TEP 6 (AI/biotech) + multipolar adaptation** — as of 2026; China/US asymmetry; schema extension

---

## Source selection (top 4, cost-disciplined)

### Delegate via sub-subagent (long texts)

**Sub-subagent A: Perez 2002 book**
- Target: Carlota Perez, *Technological Revolutions and Financial Capital* (Edward Elgar, 2002)
- Likely on-disk or accessible via web
- Extraction targets: TEP-by-TEP canonical dates (irruption, turning point, maturity); 5-phase definitions; financial/real decoupling mechanism; page refs; Installation vs. Deployment periods; bubble typology
- Deliverable: `notes/perez-2002-book.md`, 800–1200 words
- Return: 1-paragraph summary + file path

**Sub-subagent B: Perez 2010 CJE paper**
- Target: Carlota Perez, "Technological revolutions and techno-economic paradigms," *Cambridge Journal of Economics*, 34(1), 2010
- Web accessible (doi:10.1093/cje/bep051 or ResearchGate)
- Extraction targets: refined TEP dates post-2002; paradigm-vs-regime distinction; schema operationalization language; any discussion of pre-1770 extensibility
- Deliverable: `notes/perez-2010-cje.md`, 600–900 words
- Return: 1-paragraph summary + file path

### Fetch directly (web, short content)

**Direct fetch C: carlotaperez.org**
- URL: https://www.carlotaperez.org/
- Look for latest talks/papers index; TEP 5→6 commentary; multipolar discussion
- Deliverable: `notes/carlotaperez-web.md`

**Direct fetch D: TEP 6 AI/biotech web commentary (2024–26)**
- Search: "Carlota Perez TEP 6 AI biotech paradigm 2024 2025"
- Also: "techno-economic paradigm 6 artificial intelligence frenzy turning point"
- Deliverable: `notes/tep6-web-commentary.md`

### Already read (done)

- `matiswiki/essays/concepts/argument-of-progress.md` → relevant for DM/LM framing
- `matiswiki/essays/concepts/fiat-progress.md` → MM narrative context
- Turchin findings → PSI data, 3 superposition cases

---

## Execution sequence

1. [DONE] Write this plan
2. Spawn sub-subagent A (Perez 2002) — parallel with B, C, D
3. Spawn sub-subagent B (Perez 2010 CJE) — parallel
4. Fetch carlotaperez.org directly — parallel
5. Web search TEP 6 commentary — parallel
6. Read notes files after all sub-subagents complete
7. Write `notes/synthesis-pre-composition.md` — key facts extracted per output requirement
8. Write `findings.md` from notes files
9. Write `STATUS.md`
10. Commit

---

## Pre-knowledge from Turchin findings (to integrate)

The Turchin findings already contain a Perez × Turchin section. I will extend it:

| Decade | Already in Turchin findings? |
|--------|------------------------------|
| 1848 | YES (Event 2) |
| 1920–1929 | YES (Event 1) |
| 1950–1970 (out-of-phase) | YES |
| 1893 turning point (Panic of 1893) | NOT explicitly |
| 1971 turning point (Nixon shock) | NOT explicitly |
| 2007–2025 | Mentioned briefly |

I need to extend the table to include ≥3 named decades with Perez turning point alignment data + WM transition verdicts.

---

## Pre-knowledge synthesis (from Perez brief + Turchin findings)

**Canonical TEP list (from brief):**

| # | Paradigm | Irruption | Turning Point | Maturity |
|---|----------|-----------|---------------|---------|
| 1 | Industrial Revolution (factory/canals) | 1771 | ~1797 | ~1820s |
| 2 | Age of Steam and Railways | 1829 | ~1848–1851 | ~1870s |
| 3 | Age of Steel, Electricity, Heavy Engg | 1875 | ~1893–1895 | ~1910s |
| 4 | Age of Oil, Auto, Mass Production | 1908 | ~1929–1943 | ~1960s |
| 5 | Age of ICT | 1971 | ~2001–2008 | ~2010s–2020s |
| 6 | Age of AI/Biotech (speculative) | ~2010–2016 | ~2028–2035? | TBD |

**5 phases:**
- Irruption: new tech cluster emerges; financial capital floods in; real economy lags
- Frenzy: speculative bubble; financial/real decoupling peaks; inequality spikes
- Turning Point: crash + institutional reorganization (state-led)
- Synergy: productive deployment; broadly shared gains; "golden age"
- Maturity: diminishing returns; incumbents resist; search for next paradigm

**Schema enums (to propose in findings.md):**
```
tep_paradigm: enum = {
  tep0_proto_medieval | tep0_proto_printing | tep0_proto_atlantic |
  tep1_industrial | tep2_steam_railways | tep3_steel_electricity |
  tep4_oil_auto | tep5_ict | tep6_ai_biotech
}

tep_phase: enum = {
  irruption | frenzy | turning_point | synergy | maturity | pre_paradigm
}
```

**Bryant stub already exists**: `tep_phase: str` on Machine/Polity — Wave 3 can expand to full typed enum.

---

## Risk flags

- Perez 2002 may not be locally available — sub-subagent must web-fetch/search
- TEP 6 is speculative; mark [EXTRAP] per Wave 0 convention
- Polity phase assignments for India/China/Brazil before TEP 3 are extrapolation territory — flag uncertainty
- DeLong 2022 is lower priority; skip unless time permits (word budget: 3800 ceiling)
- Do NOT write any .py/.ts files
