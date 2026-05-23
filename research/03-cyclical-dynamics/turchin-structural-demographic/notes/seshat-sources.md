# Seshat Sources Notes
*From: GitHub (Seshat org, Cliopatria), WebSearch (Science Advances 2022, codebook), Whitehouse/Slingerland retraction*
*Composed: 2026-05-23*

---

## Seshat Global History Databank — Overview

GitHub org: https://github.com/Seshat-Global-History-Databank  
Founded: 2011 (by Peter Turchin et al.)  
Coverage: 600+ polities, all world regions, from earliest states (~10,000 BCE) to present  
Current dataset: Equinox-2020 (latest open-access release)

**Purpose**: Quantify historical dynamics to test civilizational hypotheses statistically.

---

## Social Complexity Variables (Seshat Codebook)

Source: seshat-db.com/sc/scvars/ and PMC9232109 (Science Advances 2022)

### Categories and key variables

**Social Scale**
- Polity Territory (km²)
- Polity Population
- Population of the Largest Settlement (capital city proxy)

**Hierarchical Complexity**
- Settlement Hierarchy (number of levels)
- Administrative Level (number of levels in command chain)
- Military Level (number of levels in military command chain)
- Religious Level (number of levels in religious hierarchy)

**Horizontal Complexity (Specialized Roles)**
- Professional Military Officer
- Professional Soldier
- Professional Priesthood
- Full-Time Bureaucrat
- Examination System (yes/no)

**Rule of Law**
- Formal Legal Code (yes/no)
- Judges (yes/no)
- Courts (yes/no)

**Informational Complexity**
- Writing System (none / mnemonic / symbolic / alphabet / etc.)
- Texts (sacred / secular / administrative)
- Script (logographic / syllabic / alphabetic)
- Postal System (yes/no)
- Money (yes/no, type)

**Infrastructure**
- Roads (yes/no, extent)
- Bridges (yes/no)
- Canals (yes/no)
- City Walls (yes/no)
- Irrigation (yes/no)

### Compressed representation (nine Complexity Characteristics)
From PMC9232109: 51 variables → 9 characteristics:
1. Polity Population
2. Polity Territory
3. Capital Population
4. Hierarchy (political hierarchy levels)
5. Government (administrative/bureaucratic organization)
6. Infrastructure (roads, bridges, etc.)
7. Information (writing, texts, postal)
8. Money
9. Military (organization, professionalism)

---

## Variables Relevant to PSI Computation

To compute PSI (MMP × EMP × SFD) from Seshat, one needs:

**For MMP:**
| Variable | Seshat proxy | Availability |
|----------|-------------|-------------|
| Population | Polity Population | HIGH — core Seshat variable |
| Urbanisation | Capital/Polity population ratio | MEDIUM — settlement data incomplete pre-1500 |
| Youth bulge (20-29) | Age structure data | VERY LOW — Seshat lacks age structure |
| Real wages | NO DIRECT variable | NOT PRESENT — Seshat has no wage data |

**For EMP:**
| Variable | Seshat proxy | Availability |
|----------|-------------|-------------|
| Elite numbers (E/N) | Professional roles × hierarchy levels | MEDIUM — organizational depth captured |
| Elite income (ε) | NO DIRECT variable | NOT PRESENT — Seshat has no income distribution |
| Intra-elite competition | Warfare variables (internal conflict) | PARTIAL |

**For SFD:**
| Variable | Seshat proxy | Availability |
|----------|-------------|-------------|
| Debt/GDP | NO DIRECT variable | NOT PRESENT |
| Institutional trust | NO DIRECT variable | NOT PRESENT |
| State capacity | Administrative levels + bureaucracy | PARTIAL |

**Summary**: Seshat provides strong coverage of polity-level organizational complexity but is poorly suited for direct PSI computation. It lacks wage data, income distribution, age structure, and fiscal metrics. PSI computation requires supplementary datasets (historical prices, elite registers, fiscal accounts).

For Prime Radiant purposes: Seshat is useful for **structural baseline** (polity type, organizational depth, military capacity) rather than for dynamic PSI computation.

---

## Political Instability Data (newer Seshat expansion)

From Turchin Substack: the newer dataset expansion specifically codes political violence events (assassinations, riots, civil wars, revolutions) using Sorokin's methodology — dimensions: Social Area, Duration, Masses Involved, Intensity.

This is closer to INST (instability) in the PSI framework — the *output* variable rather than the structural inputs.

---

## Coverage Assessment

**Pre-1500 Old World (core Seshat strength)**:
- Strong: ancient civilizations (Mesopotamia, Egypt, China, India, Mediterranean)
- Social complexity variables: HIGH coverage
- Fiscal/wage/age-structure variables: ABSENT
- PSI computation: NOT POSSIBLE directly from Seshat alone

**Post-1500 Old World**:
- Organization variables: MEDIUM-HIGH
- Historical statistical datasets exist independently (wages via Allen/Clark, population via McEvedy/Jones, Maddison GDP)
- Can combine Seshat + external datasets for partial PSI
- PSI computation: PARTIAL — requires supplementary data

**Pre-Columbian Americas**:
- Social complexity variables: PARTIAL coverage
- Completely separate from Old World SDT cycles
- Low confidence on all variables

---

## Cliopatria (Geospatial Layer)

GitHub: https://github.com/Seshat-Global-History-Databank/cliopatria

- Comprehensive open-source geospatial dataset of worldwide polities, 3400 BCE – 2024 CE
- 1600+ political entities at varying timesteps and scales
- Key columns: Name, Geometry (EPSG:4326 polygon), Area (km²), Type (POLITY/RELATION), FromYear/ToYear, Wikipedia, Wikidata, SeshatID
- ~14,000 records total (multiple rows per entity for territorial changes)

**Prime Radiant use**: Polity identification layer. Links geospatial territory to Seshat polity IDs. Useful for mapping WM-era machine nodes to territorial extents.

---

## Whitehouse / Slingerland 2021 Retraction

Source: Nature retraction note https://www.nature.com/articles/s41586-021-03656-3; Retraction Watch; Turchin's response at peterturchin.com/cliodynamica/they-call-it-coding-errors/

**What was retracted**: Whitehouse et al. (2019), "Complex societies precede moralizing gods throughout world history," *Nature* 568: 226–229.

**The critique (Slingerland et al.)**: The Beheim/Slingerland critique identified systematic data coding errors in the Seshat dataset used for the paper:
- "Data pasting" — codes applied across time periods without independent verification
- "Data filling" — inferred values substituted for missing observations
- Periodization errors — some polities' data assigned to wrong time slices
- The critique was centered on how research assistants vs. domain experts contributed to data curation

**The response/retraction**: After reanalysis, Whitehouse et al. agreed findings were "not quite as robust as initially claimed" and published a retraction. The reanalysis found that correcting the coding errors did NOT significantly change the main qualitative finding (moralizing gods correlate with large-scale cooperation), but the timing relationship was weakened.

**Turchin's own response**: Wrote a post titled "They Call It 'Coding Errors'?" defending Seshat's methodology while acknowledging quality-control issues. Position: the retraction was overblown and politically motivated, but Seshat data quality needed improvement.

**Implication for Prime Radiant**:
- Seshat data for pre-1800 Old World should be treated as **noisy priors** — indicative, not precise
- Any PSI computation using Seshat variables should carry wide uncertainty bands (±50% or more for individual variables)
- The retraction specifically affected "ambiguous" Seshat variables — complex symbolic coding (moralizing gods, supernatural punishment) rather than core organizational variables (polity population, administrative levels), which are more reliable
- The PSI-relevant Seshat variables (population, organization, hierarchy) are in the more reliable category
