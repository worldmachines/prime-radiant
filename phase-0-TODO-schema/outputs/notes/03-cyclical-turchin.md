# Notes — research/03-cyclical-dynamics/turchin-structural-demographic/findings.md

## Source

- `research/03-cyclical-dynamics/turchin-structural-demographic/findings.md`
- Sub-source notes: `notes/secular-cycles-book.md`, `notes/ages-of-discord.md`, `notes/perez-superposition.md`, `notes/matiswiki-concepts.md`
- Wave 2; HIGH canon for SDT formalism (Secular Cycles 2009; Ages of Discord 2016); MEDIUM for Perez superposition and WM-clustering; MEDIUM-HIGH for Seshat operationalization.

## Entities the schema must represent

- **Polity (Machine)** as the carrier of three SDT compartments:
  - **Mass / popular** (population, urbanization, youth cohort, wages)
  - **Elite** (elite fraction, elite income)
  - **State fiscal** (debt, institutional trust)
- **Time-unrolled DAG nodes** — each PSI component at each 25-yr step is a distinct node (e.g., `POP_t1485`, `EOVR_t1510`, ...).
- **Secular cycle** as a ~200–300-year arc (expansion → stagflation → crisis → depression) — encoded as polity-level trajectory of PSI.
- **~50-year instability sub-cycle** within disintegrative phases (epidemiological contagion model).
- **Triple-alignment composite** (Turchin PSI peak + Perez TP + Wave 0 Fiat Progress collapse).
- **Counter-elites** as a sub-class of elite (overproduced aspirants exiting / undermining incumbent institutions).

## Relations the schema must encode

- **Synchronic SDT cycle (INVALID in DAG; CYCLIC)**: `POP → EOVR → FSCL → INST → POP`. Must be time-unrolled.
- **Time-unrolled forward edges** (the canonical cyclic-→-acyclic resolution):
  - `POP_t → EOVR_{t+25}` (pop growth → more elite aspirants, 25yr socialization lag)
  - `EOVR_t → FSCL_{t+25}` (elite competition depletes tax base, raises spending demands)
  - `FSCL_t → INST_{t+25}` (fiscal strain enables political disorder)
  - `INST_t → POP_{t+25}` (instability reduces pop growth via mortality, disruption) — FEEDBACK CLOSED forward in time
- **Persistence edges** auto-generated per variable: `VAR_t → VAR_{t+25}` for all four compartments.
- **Structural equation at POP** (feedback closing node): `POP_{t+25} = POP_t × (1 − α · INST_t) + ε_pop` (α ≈ 0.02–0.05 pre-modern; ε_pop = exogenous shock).
- **Perez × Turchin superposition** (constructive in-phase amplifies; destructive out-of-phase stabilizes).
- **Turchin × Wave 0 mapping**: `POP ← MMP numerator`; `EOVR ← e`; `FSCL ← SFD`; `INST ← Ψ output`, inversely correlated with `fiat_progress_credibility`.

## Attributes / state variables

### PSI formula (LOAD-BEARING)

```
Ψ = MMP · EMP · SFD          # multiplicative — any low component suppresses Ψ
Ψ_t = w⁻¹_{rel,t-1} · N_{urb,t} · N_{20-29,t} · ε⁻¹_{t-1} · e_t · D_t · (1 − T_t)
```

### Variable definitions

| Symbol | Name | Definition |
|--------|------|------------|
| `w_rel` | Relative wage | median worker wage ÷ GDP per capita (lagged 1) |
| `N_urb` | Urbanisation rate | share of population in cities |
| `N_{20-29}` | Youth cohort share | proportion aged 20–29 |
| `ε` | Relative elite income | mean elite income ÷ GDP per capita (lagged 1) |
| `e` | Elite fraction | E/N — elite numbers ÷ total population |
| `D` | Debt-to-GDP | public debt ÷ GDP |
| `T` | Institutional trust | proportion trusting state institutions |

### Component formulas

- `MMP = (N_urb · N_{20-29}) / w_rel`
- `EMP = e / ε = ε⁻¹ · e`; elite dynamics ODE: `ė = μ₀(w₀ − w)/w` with `μ₀=0.1`, `w₀=1`; logistic variant `ė = e(1−e)μ₀(w₀−w)/w`
- `SFD = D · (1 − T)`

### Schema state variables on `polity`-type Machine (REQUIRED)

- `MMP: float ∈ [0, ∞)`
- `EMP: float ∈ [0, ∞)`
- `SFS` (or `SFD`): `float ∈ [0, 1]` (capped at 1)
- `PSI: float` — meaningful as ratio, not absolute
- `secular_cycle_phase: enum {integrative, disintegrative}` — DERIVED:
  - `integrative` when PSI < rolling 100-yr median AND declining
  - `disintegrative` when PSI > rolling 100-yr median AND rising

### Wave 0 alias names (used in Pearl `time_unroll` example)

- `POP` ← `MMP` numerator (N_urb, N_{20-29}) and `EMP` denominator
- `EOVR` ← `e` (elite fraction, elite overproduction) = `EMP` numerator
- `FSCL` ← `D · (1 − T)` = `SFD`
- `INST` ← `Ψ` output

## Vocabularies / enums

### `secular_cycle_phase` enum

`integrative | disintegrative`

### Stress kinds (feeding into composite Stress signal)

- **Elite overproduction** (`EOVR↑`) — surplus aspirants compressing elite incomes; key Turchin signal.
- **Mass immiseration** (`MMP↑`) — wage suppression + urban concentration + youth bulge.
- **State fiscal distress** (`SFD↑`) — debt accumulation + legitimacy erosion (BOTH required; neither alone sufficient).
- **Accumulated resentment** (Poland case) — re-interpretation of `e` when literal elite-fraction is mathematically degenerate (e.g., Soviet-era 93% "elite").

### Phase-superposition outcomes (Perez × Turchin)

- **CONSTRUCTIVE IN-PHASE** = max combined instability (e.g., 1848, 1929, 2001–2025).
- **DESTRUCTIVE (stabilising)** = mutual damping (e.g., 1950–1970 golden age).
- **PARTIALLY CONSTRUCTIVE** = moderate alignment → reform wave, not revolution (e.g., 1890s Progressive Era).

### Seshat coverage tags

`HIGH | MEDIUM | LOW | VERY LOW | ABSENT | PARTIAL` per variable per epoch.

## Constraints

- **Multiplicative PSI structure**: if ANY of MMP/EMP/SFD is low, PSI remains low. All three MUST converge for crisis peak.
- **All components dimensionless ratios**; PSI is unitless and ONLY MEANINGFUL COMPARATIVELY. (US: Ψ rose from ~7 in 2000 to ~37 in 2012 — 5× jump in 12 yr.)
- **Time-unrolling REQUIRED** for SCM/DAG validity: the synchronic 4-node cycle is invalid as Pearl SCM. Every edge must point lower-t → higher-t. `POP_t1635` is a DISTINCT NODE from `POP_t1485`.
- **WM-transition trigger amplifier (MM→DM)**: fires when `PSI > polity_peak × 0.75` AND `fiat_progress_credibility < 0.30` AND `heretic_density > 0.05`.
- **Integrative recovery trigger**: PSI < `polity_mean × 0.50` for >25 yr → fire DM consolidation signal.
- **Pre-1500 PSI cannot be computed from Seshat alone** — Seshat covers structural complexity well (HIGH for population, territory, hierarchy, legal code) but dynamic variables (wages, elite income, debt, trust, age structure) are absent. Requires Allen/Clark wages, Maddison GDP, prosopography registers.
- **Post-1500 PSI is partially computable**: ~13–15 of 20 variables achievable via Seshat + Maddison + Allen/Clark + inequality databases. Still missing: institutional trust (post-1960s survey era only) and complete youth-cohort data.
- **Whitehouse/Slingerland 2021 retraction**: affected symbolic/interpretive Seshat variables, NOT structural complexity. Treat pre-1800 Seshat structural equations as high-uncertainty priors; widen ensemble tolerance bands (±50%+).

## Tensions / deferred decisions

- **Post-industrial SDT failure mode** (2023 PMC10621949 study): US 1940–2020 — automation explains 63% wage variance vs. labor supply's 11%; elite incomes ROSE alongside FALLING relative wages (OPPOSITE of SDT prediction); empirically-grounded PSI variables explained only ~18% of instability variance.
  - **Mechanism**: SDT assumes population pressure on fixed resource base (agrarian assumption); industrial/post-industrial polities have rapidly-expanding tech/capital base. Demographic-fiscal feedback dominated by tech displacement, not pop-to-land ratio.
  - **Implication**: For post-1900, use SDT as QUALITATIVE-DIRECTIONAL only (PSI↑ = instability risk↑), NOT precise predictive.
- **Micro-states / city-states fail SDT assumption** — no rural hinterland → no pop-to-land feedback. Elite overproduction manifests as emigration, not intra-elite conflict. SFD also different. Schema needs `psi_applicability_flag` or `polity_type_for_psi` qualifier.
- **Multi-ethnic empires** (Ottoman, Mughal, Qing): single EMP formula `e/ε` cannot capture inter-ethnic elite competition with parallel hierarchies and different institutional rules. Open: per-ethnic-group EMP sub-components?
- **2020 paradox** (partial failure): crisis produced state CONSOLIDATION + surveillance expansion, not collapse. SFD's institutional-trust component may INVERT — declining trust can paradoxically strengthen state coercive capacity. Schema must allow this inversion path.
- **Climate/disease as exogenous confounders** in pre-industrial agrarian economies: feedback runs both ways (INST disrupts agriculture; POP density amplifies epidemic mortality). Pearl: treat pre-1800 structural equations as high-uncertainty priors with wide tolerance bands. Black Death + Turchin expansion-end synchrony is both causal AND confounded.
- **WM-cluster necessity question** unresolved: MM→DM (~2000–2025) clusters at TEP5 TP + Turchin PSI peak — strong evidence. But all three frameworks operate on ~50yr timescales with partially overlapping variables (inequality, displacement, trust); high correlation is mathematically expected. Clean test requires Turchin crisis WITHOUT Perez TP (structurally rare counterfactual).
- **No published Tudor-Stuart PSI time series** — Turchin computed Ψ primarily for post-1780 US data. Pre-modern PSI reconstructions are component-trajectory-based, not scalar.

## Direct quotes worth preserving

- PSI formula: **Ψ = MMP · EMP · SFD** (multiplicative — load-bearing).
- Expanded: **Ψ_t = w⁻¹_{rel,t-1} · N_{urb,t} · N_{20-29,t} · ε⁻¹_{t-1} · e_t · D_t · (1 − T_t)**.
- Elite ODE: **ė = μ₀(w₀ − w)/w**, with **μ₀ = 0.1**, **w₀ = 1**; logistic variant **ė = e(1−e)μ₀(w₀−w)/w**.
- "Elite overproduction is the key signal." — EMP rises when elite numbers grow faster than positions available, compressing elite incomes.
- "State fiscal distress rises when debt accumulates AND legitimacy simultaneously erodes. Neither alone is sufficient."
- US data: "Ψ rose from ~7 (2000) to ~37 (2012) — a fivefold jump in 12 years that drove the 2020 forecast."
- WM transition trigger: "PSI > polity_peak × 0.75 AND fiat_progress_credibility < 0.30 AND heretic_density > 0.05."
- 2023 PMC critique: "For US data 1940–2020, automation explained 63% of wage variance (vs. labor supply's 11%); elite incomes rose alongside falling relative wages (opposite of SDT predictions); empirically-grounded PSI variables explained only ~18% of variance in political instability."
- "1848 = Turchin crisis without Perez Deployment → abortive revolution. **Perez Deployment is necessary condition for transition success.**"
- "1950–1970: Turchin integrative + Perez Deployment = maximum mutual stabilization; most stable period in Western history."
- Confound warning: "All three frameworks operate on ~50-year timescales driven by partially overlapping variables (inequality, technology displacement, institutional trust). High correlation is mathematically expected."
