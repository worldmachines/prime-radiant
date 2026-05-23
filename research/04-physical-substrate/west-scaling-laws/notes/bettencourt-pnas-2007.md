# Notes — Bettencourt et al., PNAS 2007

**Full citation**: Bettencourt, L.M.A., Lobo, J., Helbing, D., Kühnert, C., & West, G.B. (2007). Growth, innovation, scaling, and the pace of life in cities. *Proceedings of the National Academy of Sciences*, 104(17), 7301–7306.
**DOI / URL**: https://doi.org/10.1073/pnas.0610172104 — full text recovered from mirror at pdodds.w3.uvm.edu (primary source; PDF extracted with pdftotext)
**Read by**: sub-subagent, 2026-05-23

---

## Per-indicator β values (Table 1, verbatim from paper)

| Indicator | β | 95% CI | Adj-R² | N cities | Country/dataset |
|---|---|---|---|---|---|
| New patents | 1.27 | [1.25, 1.29] | 0.72 | 331 | USA 2001 |
| Inventors | 1.25 | [1.22, 1.27] | 0.76 | 331 | USA 2001 |
| Private R&D employment | 1.34 | [1.29, 1.39] | 0.92 | 266 | USA 2002 |
| "Supercreative" employment | 1.15 | [1.11, 1.18] | 0.89 | 287 | USA 2003 |
| R&D establishments | 1.19 | [1.14, 1.22] | 0.77 | 287 | USA 1997 |
| R&D employment | 1.26 | [1.18, 1.43] | 0.93 | 295 | China 2002 |
| Total wages | 1.12 | [1.09, 1.13] | 0.96 | 361 | USA 2002 |
| Total bank deposits | 1.08 | [1.03, 1.11] | 0.91 | 267 | USA 1996 |
| GDP | 1.15 | [1.06, 1.23] | 0.96 | 295 | China 2002 |
| GDP | 1.26 | [1.09, 1.46] | 0.64 | 196 | EU 1999–2003 |
| GDP | 1.13 | [1.03, 1.23] | 0.94 | 37 | Germany 2003 |
| Total electrical consumption | 1.07 | [1.03, 1.11] | 0.88 | 392 | Germany 2002 |
| New AIDS cases | 1.23 | [1.18, 1.29] | 0.76 | 93 | USA 2002–2003 |
| Total housing | 1.00 | [0.99, 1.01] | 0.99 | 316 | USA 1990 |
| Total employment | 1.01 | [0.99, 1.02] | 0.98 | 331 | USA 2001 |
| Household electrical consumption | 1.00 | [0.94, 1.06] | 0.88 | 377 | Germany 2002 |
| Household electrical consumption | 1.05 | [0.89, 1.22] | 0.91 | 295 | China 2002 |
| Household water consumption | 1.01 | [0.89, 1.11] | 0.96 | 295 | China 2002 |
| Gasoline stations | 0.77 | [0.74, 0.81] | 0.93 | 318 | USA 2001 |
| Gasoline sales | 0.79 | [0.73, 0.80] | 0.94 | 318 | USA 2001 |
| Length of electrical cables | 0.87 | [0.82, 0.92] | 0.75 | 380 | Germany 2002 |
| Road surface | 0.83 | [0.74, 0.92] | 0.87 | 29 | Germany 2002 |

**Additional in-text values** (not in Table 1 but given in body):
- Walking speed vs. city population: β = 0.09 ± 0.02 (R² = 0.80) — note this is pace-of-life exponent for walking speed itself, not a city-output indicator
- Resistive losses in electrical grid: β = 1.11 ± 0.06 (R² = 0.79)
- New York City super-exponential growth fit: β = 1.09

**Summary taxonomy (Table 2)**:
- β ~ 0.8 < 1: infrastructure, economies of scale (sublinear)
- β ~ 1: individual needs (linear)
- β ~ 1.1–1.3 > 1: wealth, innovation, social currencies (superlinear)

---

## Dataset scope

- **USA**: Metropolitan Statistical Areas (MSAs). Most indicators drawn from here. Coverage spans 1980–2003 depending on indicator. Up to 392 MSAs for some series. Data sources: US Patent and Trademark Office; US Economic Census; Bureau of Economic Analysis Regional Economic Accounts; CDC; County and City Data Book.
- **China**: Urban Administrative Units (UAUs). N = 295 for most indicators; 2002 data. Source: National Bureau of Statistics China. Indicators: R&D employment, GDP, household electricity, household water.
- **EU / Germany**: Larger Urban Zones (LUZs) per Eurostat Urban Audit. EU GDP uses N = 196 cities, 1999–2003. Germany electricity and road data use VDEW (energy association) datasets, N = 29–392. German GDP uses N = 37 cities, 2003.
- **Walking speed (pace-of-life)**: International cities dataset (source: Bornstein & Bornstein 1976 Nature 259:557).
- **Pre-modern / non-Western**: No analysis of pre-modern or non-Western cities is presented. The paper explicitly frames its scope as "cities belonging to the same urban system" in contemporary data. The discussion notes that much remains to be explored "in generalizing the empirical observations made here to other urban systems." Pre-industrial or non-capitalist city regimes are not addressed; the scaling framework assumes integrated labor-market definitions (MSA/LUZ/UAU) that do not apply to historical cities.

---

## Statistical method

**OLS with heteroskedasticity correction** (Stata). The paper states: "Fits to data were performed using ordinary least squares (OLS) with a correction for heteroskedasticity using the Stata software package." Additional robustness checks used cumulative distribution fitting and logarithmic binning. No WLS. Confidence intervals are 95% CIs (reported per-row in Table 1). No p-values are reported in the paper; significance is inferred from the CIs not crossing 1.0 (for superlinear) or 0.0 (for sublinear).

---

## Y₀ normalization constant

Y₀ appears in the scaling law Y(t) = Y₀ · N(t)^β (Equation 1). The paper does **not** report specific numerical values for Y₀ and does not claim it is universal across countries. The text states: "We find robust and commensurate scaling exponents across different nations … This implies that cities … are in fact, on the average, scaled versions of one another, in a very specific but universal fashion prescribed by the scaling laws of Table 1." Universality claim applies to the **exponent** β, not to Y₀. Country-specific Y₀ values would differ due to differences in industrial structure, currency, and development level. The paper treats Y₀ as a normalization constant that is fit per dataset but whose value is not the primary finding.

---

## Theoretical mechanism (social interaction rate)

The paper presents a **semi-quantitative argument** (Supporting Information §B) rather than a full derivation:

1. Social output Y is proportional to the total number of effective contacts C between N individuals: C(N) = C₀ · N^β.
2. Maximum possible contacts = N(N−1)/2, bounding β ≤ 2.
3. Define P = ratio of productive contacts per capita between the largest city (N_max) and smallest city (N_min): P = (N_max/N_min)^(β−1), giving β = 1 + log(P)/log(N_max/N_min).
4. Assuming P = 10–100 (cognitive expansion factor from urban density) and N_max/N_min = 10^7 (empirical range), gives β ≈ 1.14–1.28 — consistent with observed superlinear exponents.

The underlying mechanism is that **cities enlarge the effective space of social opportunities** (more potential interaction partners per unit time), but individual cognitive limits constrain how much any person can expand their contact rate. The compression of social networks by proximity yields superlinear returns. This is explicitly linked to Milgram's concept of "information saturation" in large cities.

The paper does **not** derive β from a first-principles network optimization (unlike West et al.'s biological scaling work). A more complete derivation from infrastructure-network geometry appears in Bettencourt's 2013 *Science* paper.

---

## Temporal stability / time-varying exponents

The paper reports temporal stability for patents/inventors: "We studied the scaling relations for Patents and Inventors over the period 1980–2001, and have found systematic scaling with metropolitan size and exponents that are commensurate within 95% confidence intervals, over this time period." This is the only indicator for which multi-year stability is explicitly tested. No time-varying exponent models are estimated. Cross-sectional snapshots (single years) are used for all other indicators. The paper notes that exponents are "sustained across different nations and times" as a general claim, but the only longitudinal robustness test is the 1980–2001 patent series.

---

## Key quotes (verbatim)

1. "Many diverse properties of cities from patent production and personal income to electrical cable length are shown to be power-law functions of population size with scaling exponents, β, which fall into distinct universality classes. Quantities reflecting wealth creation and innovation have β~1.2>1 (increasing returns), whereas those accounting for infrastructure display β~0.8<1 (economies of scale)."

2. "Fits to data were performed using ordinary least squares (OLS) with a correction for heteroskedasticity using the Stata software package. We performed additional tests on the data, fitting its cumulative distribution and using logarithmic binning, to assess the robustness of the exponents β."

3. "We studied the scaling relations for Patents and Inventors over the period 1980–2001, and have found systematic scaling with metropolitan size and exponents that are commensurate within 95% confidence intervals, over this time period."
