# Notes — research/03-cyclical-dynamics/tainter-collapse/findings.md

## Source

- `research/03-cyclical-dynamics/tainter-collapse/findings.md`
- Sub-source notes: `notes/tainter-collapse-of-complex-societies.md`, `notes/tainter-patzek-drilling-down.md`, `notes/tainter-2006-ecological-complexity.md`, `notes/soviet-collapse-data.md`, `notes/matiswiki-collapse-concepts.md`
- Wave 2; HIGH confidence for formalism + Roman/Soviet cases; MEDIUM for MM Dusk proxies; LOW [EXTRAP] for DM/LM extension.

## Entities the schema must represent

- **Polity (Bryant Place / Machine)** carrying complexity + energy-surplus state.
- **Energy-producing machines** with `eroi` field — directly couple to polity-level marginal-benefit computation.
- **Collapse event** as a phase transition: `marginal_benefit_of_complexity < 0` sustained AND energy_surplus insufficient to absorb.
- **Successor configuration** (post-collapse machine) — may be lower-complexity OR differently-complex; reorganization pathway requires the latter.
- **Complexity components**:
  - `hierarchy_depth`
  - `role_count`
  - `infrastructure_density`
  - `specialist_fraction`
  - `information_volume`

## Relations the schema must encode

- **Energy → Complexity** (positive feedback loop, "Energy-Complexity Spiral"): higher complexity requires more energy; lower energy surplus caps maximum sustainable complexity. Inverts when `EROI < threshold`.
- **MBOC → collapse_mode** transition: when `marginal_benefit_of_complexity < 0` sustained → collapse_mode set; mode determined by whether a Dawn Machine exists to absorb defectors (heretic_density-gated).
- **Rational defection** mechanism: individuals exit complex society when overhead exceeds personal return → state loses tax base and legitimacy.
- **Curve-type shift** (reorganization-only): the Industrial Revolution example — shift to a NEW higher-return complexity curve, NOT just more points along existing curve. Tainter's own acknowledgment.
- **DM/LM successor machines** operate on different optimization axes (pluralism, capture-resistance, SOC) and Tainter's MBOC does NOT apply to them.

## Attributes / state variables

- `complexity: float` (composite) — sum/index of hierarchy_depth + role_count + infrastructure_density + specialist_fraction + information_volume.
- `marginal_benefit_of_complexity: float` — `d(societal_output) / d(complexity)`. Expected shape: Π-curve peaking then turning negative.
  - **Recommended proxy**: `energy_throughput_gj_per_capita / complexity_index`. Positive = returns still positive; negative = collapse-probable zone. Linked to `eroi` on energy-producing machines in same polity.
- `collapse_threshold_crossed: bool` — `True` when `marginal_benefit_of_complexity < 0` sustained AND `energy_surplus_ratio < threshold`.
- `collapse_mode: enum {gradual, catastrophic, reorganization}` — `reorganization` is the WM-framework addition (not native Tainter).
- `energy_surplus_ratio: float` — EROI of primary energy source.
- `eroi: float` — on energy-producing machines (Smil Wave 1 schema integration).
- `excess_complexity_index: float` (Wave 0; count of distinct social-actor types that cannot be narrated within one framework) — operationalization of regulatory overhead.
- `mm_byproduct_load: enum {low, moderate, high, critical}` (Wave 0).
- `fiat_progress_credibility: float [0,1]` (Wave 0; narrative-legitimation channel for complexity cost).
- `heretic_density: float` (Wave 0) — gates availability of `reorganization` mode (Dawn machine absorbs defectors).

## Vocabularies / enums

### `collapse_mode` enum (VERBATIM)

- `gradual` — Tainter: managed complexity reduction (rare; e.g., Spanish Empire 1600–1700, ~80-year slow contraction).
- `catastrophic` — Tainter: rapid simplification (most cases; e.g., Bronze Age 1200 BCE, Classic Maya 800 CE, USSR 1991 state-dissolution component).
- `reorganization` — WM-framework addition: transition to differently-complex configuration (not just lower). Available ONLY when sufficient Dawn Machine exists (`heretic_density` threshold).

### EROI thresholds (from Hall 2009 / Brockway 2019)

- Full institutional complexity (primary stage): ~10:1 minimum.
- Useful-stage correction (Brockway 2019): ~5:1.
- Useful-stage modern fossil fuels: ~3.5:1 (already below threshold).

### Failure-mode / Dusk-phase signature checklist (4 markers; Wave 0 integration)

1. Regulatory complexity overhead (`excess_complexity_index` rising).
2. Infrastructure maintenance deficit (`mm_byproduct_load` critical).
3. EROI below Hall threshold (`energy_surplus_ratio` < 5:1 useful-stage).
4. Fiat Progress narrative failure (`fiat_progress_credibility` collapsed).

## Constraints

- **Energy axiom**: sociopolitical systems require energy for maintenance; complexity and energy throughput co-evolve. (Tainter 1988 fourth foundational premise; Tainter & Patzek 2012 Energy-Complexity Spiral.)
- **EROI = computable bound on sustainable complexity**: when `EROI < threshold`, the energy system can no longer fund the complexity it is embedded in. `marginal_benefit_of_complexity ∝ EROI − threshold`.
- **MBOC proxy is computable**: `energy_throughput_gj_per_capita / complexity_index`. Validates backward: Late Roman MBOC crosses zero ~340–378 CE, ~100 yr before 476 CE political collapse; USSR MBOC crosses zero ~1986, 5 yr before 1991 dissolution.
- **Reorganization mode is gated**: only available when DM Dawn / LM Dawn is sufficiently constructed to absorb defectors. Otherwise catastrophic collapse is the only exit.
- **Tainter MBOC curve does NOT apply to successor configuration** after `collapse_mode=reorganization`. The new machine operates on a DIFFERENT optimization target:
  - DM successors: `pluralism_index`, `push_fragmentation_count`
  - LM successors: `capture_resistance_index`, `self_organized_criticality_proximity`
- **Pre-modern collapse case-script library** (8 cases) provides expected trajectories: Bronze Age, Late Roman West, Classic Maya, Khmer Empire, Ming→Qing, Ottoman Late, Spanish Empire Late, USSR.

## Tensions / deferred decisions

- **Tainter's framework allows only two directions** (more aggregative complexity vs. collapse to simpler). The WM framework REQUIRES a third — `reorganization` to differently-complex — which is an extension, not native Tainter. Defended via Tainter's own Industrial Revolution acknowledgment, but explicit framework-bridge needed.
- **"Differently-complex" vs "lower-complex" semantics**:
  - Designed complexity (complicated regime) → diminishing returns curve.
  - Emergent/generative complexity (complex regime) → potentially non-diminishing curve.
  - Schema must support BOTH curve types per Machine, indexed by `cynefin_regime`.
- **EROI data quality**: no peer-reviewed Soviet oil EROI time series exists; $15 extraction cost vs. $14 world price (1986) is the closest proxy. Treat EROI estimates as order-of-magnitude only.
- **2026 MM Dusk signature**: All 4 signatures (excess_complexity, mm_byproduct_load, EROI<threshold, fiat_progress_credibility collapse) fire simultaneously → textbook Tainter Dusk society. Rational defection in progress.
- **MBOC for symbolic/cognitive machines**: Tainter's framework is primarily material-energetic. DM/LM machines may operate primarily on information / coordination yield, where MBOC proxy needs replacement. Open.
- **Multi-modal collapse**: some cases combine modes (Ottoman = `catastrophic` Anatolia core + `reorganization` Turkish Republic; USSR = `catastrophic` state dissolution + partial `reorganization` CIS states). Schema must allow per-region or per-component `collapse_mode` assignment, not single-polity-level.
- **Climate/disease as exogenous confounders**: pre-1800 structural equations should carry high-uncertainty priors (±50% tolerance bands or wider).

## Direct quotes worth preserving

- "In the evolution of a society, continued investment in complexity as a problem-solving strategy yields a declining marginal return." (Tainter 1988, p. 93)
- "Collapse is fundamentally a sudden, pronounced loss of an established level of sociopolitical complexity." (Tainter 1988, p. 4)
- "Collapse then is not intrinsically a catastrophe. It is a rational, economizing process that may well benefit much of the population." (Tainter 1988)
- "Sociopolitical systems require energy for their maintenance." (Tainter 1988, fourth foundational premise)
- Tainter & Patzek (2012) Energy-Complexity Spiral: positive feedback between energy throughput and complexity; inverts when EROI crosses below funding threshold.
- Hall et al. 2009 civilizational minimum EROI: ~10:1 primary; Brockway 2019 useful-stage ~5:1.
- WM extension rationale (Tainter's own acknowledgment): "The Industrial Revolution constituted a shift to a new higher-return complexity curve (not just more complexity of the same type)." — historical precedent for `reorganization` mode.
- "Reorganization is only available when a sufficient Dawn Machine has been constructed to absorb defectors from the Dusk Machine. `heretic_density` (Wave 0) is the indicator variable."
