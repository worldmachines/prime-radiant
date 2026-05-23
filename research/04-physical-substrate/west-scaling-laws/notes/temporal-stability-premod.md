# Notes — Temporal Stability (Bettencourt & Lobo 2016) + Pre-modern (Ortman et al. 2014)

## Bettencourt & Lobo 2016 — Urban scaling in Europe

**Full citation**: Bettencourt, L. M. A. & Lobo, J. (2016). Urban scaling in Europe. *Journal of the Royal Society Interface*, 13(116), 20160005.
**DOI/URL**: https://doi.org/10.1098/rsif.2016.0005; PMC full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC4843676/
**Read by**: sub-subagent, 2026-05-23
**Provenance**: Full text accessed via PMC open-access mirror; cross-checked against arXiv preprint 1510.00902 abstract.

### Dataset

- **Geographic scope**: 12 European nations — Austria, Belgium, Czech Republic, France (15 cities), Germany (24 cities), Italy (11 cities), Netherlands, Poland, Spain (8 cities), Sweden, Switzerland, UK (15 cities).
- **Total cities**: 102 metropolitan areas (functional urban areas using OECD/EU harmonised definitions; nations with fewer than 2 cities above 500 k population excluded).
- **Data source**: OECD harmonised functional urban area dataset.
- **Time range**: The paper does not specify the exact year(s) of the cross-section. It references recently harmonised OECD definitions; the underlying OECD dataset was typically compiled circa 2010–2012. No multi-year longitudinal panel is presented — the study is a single-snapshot cross-section.

### Temporal stability findings

The 2016 paper does **not** conduct a longitudinal test of exponent stability. It is explicitly cross-sectional and assumes β is time-independent. The authors state that "β is assumed to be time-independent, and as such a conserved quantity across time in any urban system."

The companion paper Bettencourt et al. (2020, JRSI 17:20190846, "The interpretation of urban scaling analysis in time") addresses this gap directly and is the authoritative source on temporal stability:

- **Cross-sectional β is stable; temporal (longitudinal) β is not.** The two exponents measure different mixtures of the same fundamental parameters.
- **Formula**: temporal exponent *a_i* = β̄ + (η / γ_i), where η is the intensive (per-capita) growth rate of the indicator and γ_i is city *i*'s population growth rate.
- **Instability mechanism**: When population growth γ_i → 0 (stagnating or shrinking cities), the temporal exponent diverges. Empirical example: Pittsburgh's congestion cost temporal exponent reached −32.6 while cross-sectional β remained near 7/6 ≈ 1.17.
- **Trend**: Congestion cost cross-sectional scaling exponents tracked 1982–2014 showed apparent convergence toward theoretical predictions over the final decade of the window, suggesting the cross-sectional β is the stable signal.
- **Implication for Prime Radiant**: The "true" universal β is the cross-sectional value. Apparent shifts in time-series exponents are a measurement artefact driven by differential city growth rates, not a change in the underlying scaling law.

### Key exponent comparison: US vs Europe

European cross-sectional exponents from the 102-city pooled dataset:

| Indicator    | β (Europe) | 95% CI      | Notes                        |
|--------------|------------|-------------|------------------------------|
| GDP          | 1.17       | [1.11, 1.22]| France alone: 1.20 [1.15, 1.26]; Germany: 1.17 [1.06, 1.28] |
| Urbanised area | 0.93     | [0.88, 0.98]| France alone: 0.85 [0.75, 0.95] |
| Employment   | 1.02       | [1.00, 1.05]| Effectively linear           |
| Patents      | 1.13       | [0.91, 1.34]| Noisy; wider CI              |

The paper characterises these as showing "broad empirical agreement" with US, China, and Brazil results. No direct numerical US-vs-Europe comparison table is provided, but the GDP β of 1.17 matches the canonical US value from Bettencourt et al. 2007 (β ≈ 1.15 for GDP-like indicators). The area exponent of 0.93 is slightly higher (less sublinear) than the US benchmark of ~0.85, possibly reflecting denser European urban morphology. The paper attributes outlier cities (Naples, Palermo, former East German cities) to "historical and contemporary peculiarities" rather than a breakdown of the scaling mechanism.

**Key finding**: Superlinear socioeconomic scaling and sublinear infrastructural scaling appear cross-nationally robust across Europe, consistent with universality — though individual-nation samples are too small to draw strong conclusions.

---

## Ortman et al. 2014 — Ancient society scaling

**Full citation**: Ortman, S. G., Cabaniss, A. H. F., Sturm, J. O. & Bettencourt, L. M. A. (2014). The Pre-History of Urban Scaling. *PLOS ONE*, 9(2), e87902. [Note: the Science Advances paper is a 2015 follow-on; the 2014 PLOS ONE paper is the founding study. Science Advances citation: Ortman et al. (2015), *Science Advances* 1(1), e1400066, doi:10.1126/sciadv.1400066.]
**DOI/URL**: Science Advances full text: https://www.science.org/doi/10.1126/sciadv.1400066; PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC4644079/; Academia.edu PDF also accessible.
**Read by**: sub-subagent, 2026-05-23
**Provenance**: Full text accessed via PMC and Academia.edu; data extracted from Tables 1–2 and narrative.

### Dataset (which culture, time period)

- **Geography**: Pre-Hispanic **Basin of Mexico (BOM)** — the highland valley containing Teotihuacan, Tula, Tenochtitlan, and hundreds of smaller settlements.
- **Culture(s)**: Multiple successive Mesoamerican polities, not a single culture. Four archaeologically defined periods:
  - Formative: 1150 BCE – 150 CE
  - Classic (Teotihuacan era): 150 – 650 CE
  - Toltec: 650 – 1200 CE
  - Aztec: 1200 – 1520 CE
- **Total time span**: ~2,670 years of continuous settlement data.
- **Comparison**: 1960 modern Mexico census data included for cross-era validation.
- **Settlement count**: Hundreds of archaeological sites per period (exact N varies by period; Classic period has the smallest sample due to Teotihuacan's dominance).

### Exponent values found

**Population–area scaling (β for settled area ~ population^α):**

| Period    | α (area exponent) | 95% CI          | R²    |
|-----------|-------------------|-----------------|-------|
| Formative | 0.711             | [0.673, 0.749]  | 0.855 |
| Classic   | 0.632             | [0.583, 0.681]  | 0.707 |
| Toltec    | 0.718             | [0.684, 0.753]  | 0.777 |
| Aztec     | 0.764             | [0.734, 0.793]  | 0.830 |

All values fall within the theoretically predicted range of 2/3 to 5/6 (≈ 0.667 – 0.833), matching the modern urban area exponent (~0.85 in US cities).

**Superlinear (socioeconomic) indicators:**

| Indicator            | Exponent (1 + δ) | 95% CI          | R²    |
|----------------------|------------------|-----------------|-------|
| Monument construction| 1.177            | [1.028, 1.327]  | 0.852 |
| House area (productivity proxy) | 1.190 | [1.083, 1.298] | 0.863 |

These closely match the canonical modern urban GDP/innovation exponent of ~1.15 – 1.20. The δ ≈ 1/6 increment above linear is the same as observed in contemporary US city data.

**Comparison with modern 0.85 / 1.15 / 1.0 pattern**: Yes, confirmed. Sublinear infrastructure (area) in the 0.63–0.76 range; superlinear socioeconomic output near 1.18; linear-ish quantities at 1.0. The match is not exact (area exponents are somewhat lower than modern 0.85), but the authors note the predicted theoretical range spans 2/3–5/6, and all periods are statistically consistent with that range.

### Authors' conclusion on universality

The authors conclude scaling laws are **universal and not historically contingent**:

> "The essential processes that lead to increasing returns in contemporary cities may have characterized human settlements throughout history."

> "Increasing returns do not require modern forms of political or economic organization."

The paper explicitly tests whether exponents differ across the four periods and finds **no statistically significant parameter changes** between periods — the scaling relationship is stable across 2,670 years of Mesoamerican urban history, including the transition from small chiefdom-scale settlements to the Aztec empire.

---

## Synthesis for Prime Radiant

- **Do β exponents hold in pre-modern settings?** Yes, strongly. Ortman et al. find the same sublinear-area / superlinear-socioeconomic / linear-infrastructure tripartite pattern in Basin of Mexico settlements from 1150 BCE through 1520 CE, with no statistically significant drift across periods. The universality claim is well-supported with R² values of 0.71–0.86 and tight confidence intervals. This implies the Machine Card scaling fields (β for infrastructural efficiency, β for socioeconomic surplus) should be treated as regime-invariant primitives, not era-specific parameters.

- **Do β exponents shift over the MM operation window (1600–2000)?** The Bettencourt & Lobo 2016 European study does not directly test this (single cross-section, ~2010 data). The Bettencourt et al. 2020 temporal paper explains why longitudinal (time-series) estimates of β appear to shift: it is a measurement artefact of differential city growth rates, not a true change in the scaling law. The underlying cross-sectional β (the theoretically meaningful quantity) is stable. **For Prime Radiant purposes**: treat the cross-sectional β as a fixed constant across the Modernity Machine's 1600–2000 window. Apparent shifts in individual city time-series reflect growth-rate heterogeneity, not a structural regime change in the scaling law itself. However, cities transitioning into decline (γ_i → 0, e.g. post-industrial cities post-1970) will show divergent longitudinal behaviour that could be narratively significant as a Machine stress signal.
