# Notes — research/03-cyclical-dynamics/perez-techno-economic/findings.md

## Source

- `research/03-cyclical-dynamics/perez-techno-economic/findings.md`
- Sub-source notes: `notes/perez-2002-book.md`, `notes/perez-2010-cje.md`
- Wave 3; HIGH canon confidence for TEP 1–5 formalism; [EXTRAP] for TEP 6, proto-paradigms, and LM-adjacent claims.

## Entities the schema must represent

- **Polity (Machine)** carrying TEP state — paradigm, phase, period, regional installer.
- **TEP (techno-economic paradigm)** as a named cycle entity with irruption date, turning-point window, deployment-start date, and core installer(s).
- **Phase-windowed events** (irruption, frenzy, turning point, synergy, maturity) — each tagged with paradigm.
- **Pre-TEP proto-paradigms** (3 candidates, [EXTRAP]):
  - Commercial Revolution / Double-Entry Bookkeeping (~1290–1400; TP = Bardi/Peruzzi collapse ~1345)
  - Printing Press Revolution (~1450–1530; TP = Lutheran Reformation ~1517–1530)
  - Atlantic Navigation Revolution (~1492–1570; TP = Antwerp crisis 1557 / flotas / Treaty of Tordesillas)
- **Regional installers** (potentially bifurcated): UK / US / US+Germany / US+China / US|China (incompatible).
- **Triple-alignment composite** (Perez TP + Turchin PSI peak + Wave 0 Fiat Progress collapse).

## Relations the schema must encode

- **Paradigm sequencing**: pre_tep_* → tep1 → tep2 → ... → tep6; paradigms OVERLAP at irruption (each new one bursts while previous still in maturity).
- **Phase transitions** within a paradigm: irruption → frenzy → turning_point → synergy → maturity.
- **Core installer → near-periphery → far-periphery propagation** (single-hegemon model; strained TEP5, broken TEP6).
- **Lag pattern**: near-periphery lags 5–10 yr; semi-periphery 20–40 yr; colonial-extraction distortion (physical infrastructure arrives early via forced installation, developmental logic arrives only with independence/political rupture).
- **Turchin × Perez interlock** (constructive vs. destructive superposition; alignment table) — feeds `triple_alignment_flag`.
- **WM transition probability bias**: lookup table `(paradigm, phase) → probability bin (—/L/M/H/VH)` per WM-phase column.

## Attributes / state variables

- `tep_paradigm: enum` (full enum below) — on Machine (polity).
- `tep_phase: enum {irruption, frenzy, turning_point, synergy, maturity}` — on Machine.
- `tep_period: enum {installation, deployment}` — DERIVED: `installation` if phase ∈ {irruption, frenzy}; `deployment` if phase ∈ {synergy, maturity}. (turning_point is the boundary.)
- `regional_installer_id: str` — pipe-separated for simultaneous co-installers (e.g., `"us"`, `"us;china"` for compatible co-installers, `"us|china"` for bifurcated/incompatible).
- `tep_paradigm_contested: bool` — `True` when paradigm boundary is analytically disputed (e.g., TEP 5/6 boundary ~2026).
- `triple_alignment_flag: bool` — composite: `tep_phase=turning_point AND PSI > polity_peak × 0.60`.
- `canon_flag: enum {CANON, EXTRAP}` — TEP 6 and proto-paradigm fields carry `EXTRAP`.
- `wave_source: str` — set to `"wave3_perez"` for these fields.

## Vocabularies / enums

### `tep_paradigm` enum (VERBATIM)

```
pre_tep_commercial      # [EXTRAP] ~1290–1400, double-entry bookkeeping
pre_tep_printing        # [EXTRAP] ~1450–1530, printing press
pre_tep_atlantic        # [EXTRAP] ~1492–1570, Atlantic navigation
tep1_industrial         # 1771 irruption, Britain
tep2_steam_railways     # 1829 irruption, Britain → Continent/US
tep3_steel_electricity  # 1875 irruption, US + Germany
tep4_oil_auto           # 1908 irruption, US → Europe
tep5_ict                # 1971 irruption, US → Europe/Asia
tep6_ai_biotech         # [EXTRAP] ~2010–2016 irruption, US + China bifurcated
```

### `tep_phase` enum (VERBATIM)

`irruption | frenzy | turning_point | synergy | maturity`

### `tep_period` derived enum

`installation | deployment`

### TEP canonical dates table

| TEP | Irruption | Turning Point | Deployment begins | Core installer |
|-----|-----------|---------------|-------------------|----------------|
| 1 | 1771 (Arkwright Cromford) | 1793–97 | ~1797 | UK |
| 2 | 1829 (Stephenson Rocket) | 1848–50 | ~1850 | UK → Continent/US |
| 3 | 1875 (Carnegie Bessemer) | 1893–95 | ~1895 | US + Germany |
| 4 | 1908 (Ford Model T) | 1929–43 | ~1945 | US → Europe |
| 5 | 1971 (Intel microprocessor) | 2001–?? | post-2001 | US → Europe/Asia |
| 6 [EXTRAP] | ~2010–2016 | ~2025–2032 est. | TBD | US + China bifurcated |

### Multipolar installer notation

- `|` separator = bifurcated/incompatible stacks (e.g., `"us|china"` for TEP 6)
- `;` separator = co-installing/compatible (e.g., `"us;china"` for TEP 5 late)
- Single token = hegemonic (e.g., `"us"` for TEP 4–5)

## Constraints

- **Period derivation rule**: `installation` if `tep_phase ∈ {irruption, frenzy}`; `deployment` if `tep_phase ∈ {synergy, maturity}`; `turning_point` is the boundary phase.
- **Overlap requirement**: paradigms overlap — a polity can carry TWO active `tep_paradigm` entries simultaneously in late-maturity-of-N + irruption-of-N+1 windows. Schema must allow list/multi-value or two-row representation.
- **TEP 6 is [EXTRAP]**: Perez's own canonical position (Project Syndicate, March 2024) is that AI is "a key development within the still-evolving ICT revolution," not a new paradigm. Prime Radiant must support DUAL-FRAME: Frame A = TEP 5 turning_point/synergy; Frame B = TEP 6 frenzy. Set `tep_paradigm_contested=True` for all polity nodes 2010–2032.
- **Triple-alignment boost**: when `triple_alignment_flag=True`, WM-transition probability table boosts any H cell to VH in MM-Dusk / DM-Day columns.
- **WM-Cluster Hypothesis verdict = CONDITIONAL PASS** (medium confidence):
  - MM→DM (~2000–2025) clusters exactly at TEP 5 TP — strongest evidence.
  - But MM Day turn-on (~1600) predates TEP 1 by 171 yr; TEPs 1–4 TPs produced sub-WM crises, not WM transitions.
  - Necessary conjunction: Perez TP + Turchin PSI peak + `mm_byproduct_load=critical` + `narrative_coherence<0.25`. Neither cycle alone suffices.
- **Forced-installation distortion** (semi-periphery): TEP infrastructure arrives early as colonial extraction (railways, telegraph) BEFORE developmental logic — schema needs a `forced_installation` flag or `acquisition_mode` field to distinguish from organic adoption.
- **Single hegemon model is broken from TEP 5 onward** — `regional_installer_id` is REQUIRED, not just optional.

## Tensions / deferred decisions

- **TEP 5 vs. TEP 6 paradigm boundary 2010–2032**: schema must support both frames simultaneously via `tep_paradigm_contested=True` — but downstream computation (e.g., transition-probability lookups) must pick one. Tiebreaker rule deferred.
- **No ending dates in Perez**: "The spread of each revolution continues after maturity in a process of decline and migration to further and further peripheries." (Perez 2007, fn.3) — so paradigms don't strictly terminate; `tep_paradigm` field may need a `paradigm_state: {active, declining, residual}` modifier.
- **Bifurcated common-sense**: first time in 5-paradigm history that two incompatible "common senses" install simultaneously (US safety-first vs. China efficiency-first AI). Schema must NOT collapse this to a single global paradigm state.
- **Proto-paradigm overlap** (~1290–1660): three concurrent/overlapping proto-paradigms rather than strictly sequential. Schema must support multi-active proto-paradigms in MM construction phase.
- **Turchin × Perez interlock confound**: both cycles operate on ~50-yr timescales driven by partially overlapping variables (inequality, displacement, trust). High correlation is mathematically expected → clean causal test would need Turchin crisis WITHOUT Perez TP (structurally rare).
- **Failed-transition mechanism**: 1848 = Turchin crisis WITHOUT Perez Deployment reset → abortive revolution. Perez Deployment is treated as NECESSARY for transition success — but unclear whether schema encodes this as a hard constraint or soft prior.

## Direct quotes worth preserving

- TEP definition: each "great surge of development" consists of a ~50–60 year diffusion arc with a single big-bang irruption event and an explicit Turning Point separating Installation from Deployment.
- Irruption: "explosive growth and fast innovations" — financial capital breaks routine, backing entrepreneurs against incumbents (Perez 2007, p. 4).
- Frenzy: "irrational exuberance"; "tension between paper wealth and real wealth" peaks (Perez 2007, p. 10).
- Turning Point: "the uncertain time between the two periods, when control of the economy tends to pass from financial to production capital" (Perez 2007, p. 10). Duration 2–15 years.
- Synergy: "Golden Age" — production capital leads; broad-based prosperity; oligopolistic trends develop.
- Maturity: "migration of markets and production activities to peripheries" (Perez 2007, Fig. 2 caption, p. 11).
- Perez (Project Syndicate, March 2024): AI is "a key development within the still-evolving ICT revolution," NOT a new paradigm. (Perez-canonical position; Prime Radiant treats TEP 6 as [EXTRAP].)
- Income polarization signal: "top 0.1% US taxpayers received >10% of declared income during 1920s and 1990s frenzy peaks, declining to ~6% in Deployment periods."
- 2001–2025 TEP 5 TP is **MAXIMUM CONSTRUCTIVE** triple alignment with Turchin PSI peak + Fiat Progress collapse → dominant evidence for WM-cluster hypothesis.
- Simulator implication: "Bias WM-transition proposals when tep_phase = turning_point AND PSI > polity_peak × 0.60."
