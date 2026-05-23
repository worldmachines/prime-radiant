# Web Sources: IEA / BP / EROI Papers

*Direct web searches conducted 2026-05-22.*

---

## A. Historical per-capita energy (IEA + Smil synthesis, post-1800)

Source: Encyclopédie de l'énergie + Our World in Data (based on Smil + Energy Institute Statistical Review):

| Year | World per-capita energy | Notes |
|---|---|---|
| ~1800 | ~0.34 toe/yr ≈ 14 GJ/yr | 889M world population; biomass dominant |
| ~1900 | ~22,400 kWh/capita = ~81 GJ/yr | World avg; coal-era; IEA/Smil |
| ~2000 | ~75,000+ kWh/capita ≈ 270 GJ/yr | OECD; global mean ~70 GJ |
| ~2020 | ~75–77 GJ/yr global mean | Fossil 82%, renewables 18%; Energy Institute 2023 |

*For pre-1800 data, Smil's own estimates (in E&C) are the primary source; no IEA time series extends before 1800.*

Rate of change (IEA 1900–2020 chart): global primary energy demand increased ~5–6× from 1900 to 2020. Growth rate averaged ~2.2%/yr over the 20th century but has been decelerating post-2000.

---

## B. EROI Trajectory — Hall/Lambert/Murphy lineage

**Key papers**:
- Hall & Murphy (2011), "A New Long Term Assessment of EROI for US Oil and Gas Discovery and Production," *Resources* 1(1):41–67
- Lambert et al. (2012), "EROI of Global Energy Resources," DFID report (Stanford/SUNY)
- Hall & Lambert (2014), "EROI of Different Fuels and the Implications for Society," *Energy Policy* 64:141–52

**EROI trajectory for US/global crude oil (synthesis)**:
| Year | EROI | Basis |
|---|---|---|
| 1919 | ~1,000:1 (discovery) | Hall/Murphy: US exploration EROI at discovery |
| 1950 | ~30:1 | US oil & gas production; Hall & Murphy (2011) |
| 1970 | ~20:1 | US production; Hall & Murphy |
| 1986–2002 | ~17:1 | Recovery after 1982 trough; Hall & Murphy |
| 2005–2010 | ~11–18:1 | Tight oil entering mix; US weighted average |
| 2020 | ~6–10:1 | Global weighted; SPE/JPT 2024 |
| 2081 (modeled) | <1:1 | arXiv 2025 long-run EROI model |

**Net Energy Cliff**: The exponential relationship between EROI and net energy available. At EROI = 10:1, ~90% of energy returned is net; at EROI = 5:1, ~80% net; at EROI = 2:1, ~50% net; at EROI = 1.1:1, barely 9% net. The "cliff" refers to the rapid loss of net energy as EROI falls below ~5–7.

**Hall's civilizational thresholds** (from Hall/Lambert/Murphy papers, confirmed via energyskeptic.com and deepresource.wordpress.com):
- EROI < 5:1 → society probably cannot function (Hall's lower bound)
- EROI 12–14:1 → minimum to maintain current civilization level (Hall's working estimate)
- EROI < 3:1 → only bare resource extraction possible

**Brockway et al. (2019) useful-stage correction** (from eroi-thresholds.md):
- Fossil fuels useful-stage: ~3.5:1 (already below Hall's 5:1 minimum)
- Road transport: 1.6:1
- Solar PV useful-stage: ~25–30:1 (no combustion loss = already useful-stage)

---

## C. Solar PV and Wind EROI (2020+)

| Technology | EROI (primary stage) | EROI (useful stage) | Year | Trend |
|---|---|---|---|---|
| Solar PV | ~9–10:1 | ~25–30:1 | ~2020 | Rising (Swanson's Law) |
| Solar PV (optimistic) | ~15–34:1 | higher | ~2024 | Continues rising |
| Wind (onshore) | ~16–20:1 | similar (already electrical) | 2010–2020 | Rising with larger turbines |
| Wind (onshore, 2024) | ~35–45:1 | similar | ~2024 | Rising |
| Wind (with storage) | ~4:1 | — | current | Storage penalty removes benefit |

**Swanson's Law**: PV cost per watt fallen from ~$106/W (1976) to under $0.10/W (2024) — 1300× decline. Cumulative installed capacity doubles → costs fall ~23%. This is the "increasing returns to scale" that distinguishes flows from stocks.

---

## D. BP Statistical Review / Energy Institute data (2023)

Key figures for 2022 (Energy Institute Statistical Review 2023):
- World total primary energy consumption: ~595 EJ/yr
- Fossil fuels share: ~82% (oil 31%, coal 27%, gas 24%)
- Renewables (incl. hydro): ~18%
- Global per capita: ~77 GJ/yr (world average)
- OECD per capita: ~140–200 GJ/yr
- China per capita: ~100 GJ/yr (surpassed OECD average around 2020)

---

## E. Smil's "50-year transition" argument (web synthesis)

Smil's central empirical claim on energy transitions (from E&C, *Energy Transitions* 2010, HWRW 2022):
- Wood → coal: ~55–75 years to go from ~5% to ~40% market share (1840–1915)
- Coal → oil: ~55 years (1900–1955)  
- Oil → natural gas: ~55 years to reach 25% share
- Current base: ~20× larger than 1890s → transition takes proportionally longer regardless of policy
- As of 2022: fossil fuels still ~82% of primary energy; renewables have not yet crossed the 5%→40% transition zone for primary energy (electricity is different — solar/wind ~10–12% of electricity by 2022)
- Smil explicitly argues this doesn't mean transition won't happen — only that it will take longer than optimistic projections

**Implication for simulator**: Any 25-year simulation step from 2025 onward should NOT assume complete energy transition. A more conservative model: fossil share declines by ~5–10% per 25-year step under base scenario; only high-solar scenario achieves rapid transition (40%+ renewable primary by 2075).

---

## F. EROI 2100 Scenarios (synthesized from multiple sources)

Three scenarios for global weighted-average EROI by 2100:

| Scenario | Description | EROI (global avg) | Net energy impact |
|---|---|---|---|
| Low-fossil (high solar transition) | Solar at ~50%+ primary; fossil at <30% | ~15–20:1 (solar-dominated) | Above Hall's 10:1 threshold; complexity maintained |
| Base (current trajectory) | Fossil ~60%, renewables ~40%; continued efficiency gains | ~8–12:1 weighted | Near Hall threshold; civilization functional but stressed |
| High-fossil depletion | Rapid tight-oil/tar-sands dependence; slow solar | ~3–5:1 weighted | Below useful-stage minimum; significant complexity shedding |

Note: these are scenario constructs, not direct Smil projections. Smil would likely say: all three are possible; the timeline makes the 2100 date within his "50-year transition" window for solar, so the low-fossil scenario is physically achievable but politically improbable without major policy coordination.

---

## G. Notes on Venice-specific energy scholarship

The Encyclopédie de l'énergie and Our World in Data both use Smil as their pre-1900 source; neither has Venice-specific data.

For Medieval/Renaissance Italian energy history, the key academic work is in Italian-language economic history journals (not web-accessible in English). The primary English-language source is:
- Cipolla, Carlo M., *Before the Industrial Revolution: European Economy and Society 1000–1700* (Routledge, 1976/2014) — gives approximate energy use for pre-industrial European cities but not Venice specifically.
- Unger, Richard W., *Ships and Shipping in the North Sea and Atlantic, 1400–1800* (Variorum, 1997) — relevant for timber/ship materials.

Best available proxy for Venice throughput: use Smil's "richest late-medieval European" range (~25–35 GJ/yr per capita) and adjust upward by ~10–20% for Venice's exceptional maritime-industrial intensity.
