---
source: "Turchin, Peter & Nefedov, Sergey A. — *Secular Cycles* (Princeton University Press, 2009); supplemented by Turchin (2012) JPR; Turchin et al. (2020) PLOS ONE retrospective; PMC10621949 (industrialized-societies SDT test); arXiv 2405.01163 (PSI of Poland)"
date: 2026-05-23
retrieved_via: WebSearch + WebFetch (book Chapter 3 at book.uraic.ru; PMC; arXiv)
---

# Secular Cycles — Source Notes

## 1. The Political Stress Index (PSI) Formula

The Political Stress Indicator (symbol **Ψ**) is the central scalar output of the Structural-Demographic Theory (SDT) formalisation introduced in *Secular Cycles* and refined in subsequent papers. It is computed as a **multiplicative product** of three component indices:

> **Ψ = MMP · EMP · SFD**

The expanded single-equation form (Turchin et al. 2020, PMC7430736, Eq. 2) is:

> **Ψ_t = w⁻¹_{rel,t−1} · N_{urb,t} · N_{20–29,t} · ε⁻¹_{t−1} · e_t · D_t · (1 − T_t)**

| Symbol | Full name | Definition |
|--------|-----------|------------|
| w_{rel} | Relative wage | Median worker wage / GDP per capita (lagged 1 period) |
| N_{urb} | Urbanisation rate | Share of population living in cities |
| N_{20–29} | Youth cohort share | Proportion of total population aged 20–29 |
| ε | Relative elite income | Mean elite income / GDP per capita (lagged 1 period) |
| e | Elite fraction | E/N — elite numbers as share of total population |
| D | Debt-to-GDP ratio | Public/national debt / GDP |
| T | Institutional trust | Proportion of population expressing trust in state institutions |

Notes on structure:
- MMP uses **inverse** w_rel (wage distress rises as wages fall relative to GDP).
- EMP uses **inverse** ε (elite income distress rises as elite income falls relative to GDP) combined with the elite fraction e.
- SFD uses debt ratio and **(1 − T)** = distrust.
- All three components are dimensionless ratios; PSI is therefore also dimensionless and meaningful only in relative/comparative terms.
- Empirical tests (PMC10621949, 2023) found PSI model variables explained ~18% of variance in political instability in industrialised societies — significant but modest; the theory is stronger as a qualitative-directional tool than a precision predictor.

---

## 2. Mass Mobilisation Potential (MMP)

| Component | Operationalisation |
|-----------|--------------------|
| w⁻¹_{rel} | Inverse relative wage — rises when workers are immiserated relative to per-capita output |
| N_{urb} | Urbanisation fraction — cities concentrate and coordinate grievances |
| N_{20–29} | Youth bulge — 20–29 cohort share amplifies mobilisation capacity |

**Formula:** MMP = (N_{urb} · N_{20–29}) / w_{rel}

The youth-bulge term reflects the empirical regularity that revolutions and riots are disproportionately carried out by young men; urbanisation reflects the logistics of collective action. All three terms move together during the stagflation phase of a cycle.

---

## 3. Elite Mobilisation Potential (EMP)

| Component | Operationalisation |
|-----------|--------------------|
| ε⁻¹ | Inverse relative elite income — rises when elites experience relative income decline |
| e | Elite fraction (E/N) — "elite overproduction": elite numbers as share of population |

**Formula:** EMP = e / ε = ε⁻¹ · e

Elite overproduction is the key mechanism: elite numbers grow through biological reproduction and upward mobility faster than the number of remunerative elite positions, driving down average elite incomes and intensifying intra-elite competition for state rents, military commands, and church offices.

The elite fraction model: ė = μ₀(w₀ − w)/w, where μ₀ and w₀ are fitted parameters (μ₀ = 0.1, w₀ = 1 in arXiv 2405.01163). A logistic variant ė = e(1−e)μ₀(w₀−w)/w prevents biologically impossible results at high e values.

---

## 4. State Fiscal Stress (SFD — State Fiscal Distress)

| Component | Operationalisation |
|-----------|--------------------|
| D | Public debt / GDP ratio |
| (1 − T) | Population distrust in government institutions |

**Formula:** SFD = D · (1 − T)

Fiscal distress rises when the state accumulates debt (often from wars or elite tax-avoidance) while simultaneously losing legitimacy. The two terms are conceptually separable: a heavily-indebted but trusted state (e.g., wartime UK 1940s) differs from a distrusted but solvent one. In the crisis phase, both typically compound.

Note: some formulations label this component "SFS" (State Fiscal Stress) — the terms are interchangeable in the literature; "SFD" is used in the 2020 retrospective paper.

---

## 5. The England Tudor-Stuart Secular Cycle (1485–1730)

Source: *Secular Cycles* Chapter 3 (Nefedov/Turchin, text at book.uraic.ru/elib/authors/nefedov/Science/Secular/Chapter3.htm).

### Phase boundaries

| Phase | Dates | Duration |
|-------|-------|----------|
| Expansion | 1485–1580 | 95 years |
| Stagflation | 1580–1640 | 60 years |
| Crisis | 1640–1660 | 20 years |
| Depression | 1660–1730 | 70 years |
| **Full cycle** | **1485–1730** | **245 years** |

### Key events at phase boundaries

- **1485**: Tudor dynasty established (Henry VII). End of Plantagenet depression (Wars of the Roses). Population ~2.3M, real wages near cycle floor, elite numbers depleted.
- **1530**: Dissolution of the monasteries begins; ~£1.1M of church land transferred to gentry, initiating the elite-overproduction surge.
- **1580**: Population crosses ~4.0M; growth rate exceeds 1%/yr; price revolution accelerates (grain price had roughly doubled from 1500). Expansion → Stagflation transition.
- **1600**: Real rents outpacing general inflation; elite income divergence prominent; state revenues stagnating in real terms.
- **1640**: Population peaks ~5.1M (peak before Civil War); elite numbers ~18,500 (3× the 1500 figure of 6,300); per-capita taxation at half the late-15th-century level; fiscal crisis maximum. Stagflation → Crisis transition. Civil War begins 1642.
- **1660**: Restoration; elite numbers begin secular decline (3× → ~13,000 by 1700).
- **1730**: Depression ends; new expansion begins.

### Quantitative PSI-driver trajectory (Tudor-Stuart cycle)

| ~Year | Population (M) | Grain price (g Ag/quintal) | Elite numbers | Real wage index | Phase |
|-------|---------------|--------------------------|--------------|-----------------|-------|
| 1485 | 2.0–2.3 | low (baseline) | ~6,300 | recovering | Expansion starts |
| 1540 | 2.8 | ~20 | ~6,300 | adequate | Mid-expansion |
| 1580 | ~4.0 | rising fast | growing | declining | Stagflation starts |
| 1600 | ~4.5 | ~80 | accelerating | ~50% of 1500 | Mid-stagflation |
| 1640 | 5.1 | ~120 | ~18,500 | collapsed | Crisis onset |
| 1660 | declining | ~120 | ~13,000 | trough | Depression |
| 1700 | ~5.0 | falling | ~13,000 | recovering | Mid-depression |
| 1730 | 5.4 | lower | pruned | rising | Depression ends |

Note: No single PSI scalar series has been published for the Tudor-Stuart case in accessible sources. The table above reconstructs the direction of PSI-component movement from Chapter 3 data. The full PSI computation (including urbanisation and distrust terms) was applied formally by Turchin primarily to post-1780 US data (*Ages of Discord*, 2016) and to 21st-century states in the 2020 retrospective.

### Key qualitative PSI pattern

- PSI is **low** at cycle start (1485): low elite fraction, recovering wages, minimal debt.
- PSI rises **slowly** through expansion (1485–1580): population grows but wages hold, state revenues strong.
- PSI **accelerates sharply** in stagflation (1580–1640): wages crash, elite fraction triples, state fiscal stress mounts.
- PSI **peaks** at crisis onset (c. 1640): all three components (MMP, EMP, SFD) simultaneously elevated.
- PSI **collapses** through crisis and depression (1640–1730): population reduction, elite pruning, debt restructuring.

---

## 6. The Four-Phase Cycle — General Characteristics and Durations

*Secular Cycles* identifies 200–300-year cycles in complex agrarian societies. The four phases are:

| Phase | Typical duration | Defining dynamics |
|-------|-----------------|-------------------|
| **Expansion** | 50–100 years | Land expansion; stable/rising wages; low elite fraction; state revenues growing; PSI low and flat |
| **Stagflation** | 40–80 years | Population at carrying-capacity ceiling; real wages fall; land rents rise; elite overproduction begins; state revenues plateau; PSI rising |
| **Crisis** | 10–50 years | Political instability, civil war, famine, or pandemic; population contraction begins; PSI at peak then collapses |
| **Depression/Intercycle** | 30–80 years | Resources per capita recover but population remains depressed; elite numbers pruned; state rebuilt; PSI low |

Total cycle: **~200–300 years** (Tudor-Stuart case: 245 years, 1485–1730).

The two superimposed oscillations identified in US data (Turchin 2012, JPR): a 200–300-year secular cycle and a ~50-year intra-cycle instability oscillation (peaks c. 1870, 1920, 1970 in the US case).

---

## 7. PSI Values at Historical Inflection Points — Available Quantitative Data

Direct PSI scalar series are scarce in accessible sources. The best-documented series is the US post-1780 case:

- PSI series was formally computed for US 1780–2010 in *Ages of Discord* (2016) and the 2010 *Nature* commentary.
- General shape: low in early republic (c. 1820), peak during Gilded Age crisis (c. 1870s–1890s), trough mid-20th century (c. 1950), then sharp rise from c. 1970 to 2010 (the upswing that motivated the 2020 forecast).
- The 2010 retrospective (PMC7430736) confirmed that PSI continued rising post-2010 across US and UK, validating the instability-decade prediction.

For medieval/early modern England specifically, no published PSI time series is available in open-access sources. The *Secular Cycles* analysis presents the component variables (population, wages, elite numbers, state revenues) as separate series rather than a composited PSI scalar. The PSI formalism as a single computed index was developed more fully in *Ages of Discord* (2016) and the post-2010 papers.

**Key inflection points where PSI logic predicts transitions:**
- Expansion → Stagflation: when MMP begins rising (wages fall, youth bulge grows) faster than EMP and SFD can compensate — typically when population crosses ~80–90% of carrying capacity K.
- Stagflation → Crisis: when all three components (MMP, EMP, SFD) simultaneously reach upper range values — no single threshold published; qualitative identification in *Secular Cycles*.
- Crisis → Depression: PSI collapses as population falls, reducing MMP, and elite pruning reduces EMP, even before fiscal recovery.

---

## Source cross-references

- Book Chapter 3 (Tudor-Stuart): book.uraic.ru/elib/authors/nefedov/Science/Secular/Chapter3.htm
- PSI formula (expanded): PMC7430736 (2020 retrospective), PMC10621949 (industrialised societies test), arXiv 2405.01163 (Poland PSI)
- US instability data 1780–2010: Turchin (2012) *Journal of Peace Research* 49(4)
- Nature 2010 forecast: Turchin, "Political instability may be a contributor in the coming decade," *Nature* 463: 608
- Four-phase description: EH.net review of *Secular Cycles*; wiki.p2pfoundation.net/Secular_Cycles
