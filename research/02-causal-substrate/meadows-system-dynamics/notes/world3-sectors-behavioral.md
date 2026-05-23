# Notes: World3 Sectors and Behavioral Patterns

**Sources consulted**:
- Wikipedia: World3; World3 Nonrenewable Resource Sector; The Limits to Growth
- Meadows et al., *Limits to Growth: The 30-Year Update* — synopsis via donellameadows.org
- Turner (2008), "A Comparison of The Limits to Growth with Thirty Years of Reality," CSIRO
- Herrington (2021), *Journal of Industrial Ecology* 25:614–626
- Club of Rome blog: Herrington data check (clubofrome.org)
- pyworld3 README (github.com/cvanwynsberghe/pyworld3); OpenModelica World3 docs; MetaSD blog

---

## World3 Five-Sector Structure

World3 tracks 12 primary state variables (rising to 29th-order when internal delays are unrolled). The five sectors and their key stocks/flows are:

| Sector | Key Stocks | Key Inflows | Key Outflows | Dominant Loop Type |
|---|---|---|---|---|
| **Population** | Population (4 age cohorts: young, reproductive, working, older) | Births (fertility × reproductive cohort) | Deaths (mortality × age cohorts) | Reinforcing (population momentum) + Balancing (Malthusian limits via food/pollution/health) |
| **Industrial & Service Capital** | Industrial Capital; Service Capital; Agricultural Capital | Investment (fraction of output reinvested) | Depreciation | Reinforcing (capital → output → investment → more capital) |
| **Agriculture / Food** | Arable Land; Agricultural Capital; Land Yield | Land development; yield increase via fertilizer/technology | Land erosion; land loss to urban/industrial use | Reinforcing (capital → yield) + Balancing (diminishing returns on marginal land) |
| **Nonrenewable Resources** | NR Resource Stock (finite initial endowment ~110× 1990s annual consumption) | None (pre-existing stock) | Extraction (nonlinear function of per-capita industrial output) | Balancing (extraction cost rising as depletion advances) |
| **Persistent Pollution** | Persistent Pollution Index | Pollution generation (function of industrial output) | Pollution assimilation (natural sink, finite rate) | Balancing (pollution → mortality → population decline) |

**Note on Capital sector**: World3 separates capital into three state variables — industrial, service, and agricultural capital — not a single stock. Service capital routes through ~12 intermediate steps to health services, which affect life expectancy and death rates.

---

## Cross-Sector Coupling (key inter-sector flows)

The five sectors are densely coupled through information and material flows. Major coupling arrows:

| From Sector | To Sector | Coupling Mechanism | Flow Type |
|---|---|---|---|
| Industrial Capital | Nonrenewable Resources | Industrial output drives resource consumption; more output → faster extraction | Material (extraction rate) |
| Nonrenewable Resources | Industrial Capital | Rising depletion → rising `fcaor` (fraction of capital allocated to obtaining resources); `effective_output = industrial_capital × factors × (1 - fcaor)` | Information → constraint |
| Industrial Capital | Pollution | Industrial output generates persistent pollution at a rate proportional to output level | Material (pollution generation flow) |
| Persistent Pollution | Population | Pollution index applies a "health impact multiplier" to base death rates; elevated pollution reduces life expectancy and raises mortality | Information → mortality flow |
| Persistent Pollution | Agriculture | High pollution reduces land yield; ecological damage constrains food production | Information → yield multiplier |
| Industrial / Service Capital | Agriculture | Fertilizers, machinery, and irrigation equipment come from industrial output; service capital funds agricultural extension | Material (input supply) |
| Agriculture | Population | Food per capita determines a "food multiplier" on life expectancy; below-subsistence food → higher mortality | Information → mortality flow |
| Population | Agriculture | Population size sets total food demand; rising population reduces per-capita food unless yield rises in parallel | Information → demand pressure |
| Service Capital | Population | Health services path: service output → health services → life expectancy multiplier → death rate | Information (12-step chain) |

**Malthusian dynamics**: Population → food demand → per-capita food decline (diminishing land returns) → raised mortality → population check. This balancing loop is entangled with the industrial capital → fertilizer → yield reinforcing subloop.

---

## Behavioral Patterns and Scenarios

### Standard Run (Business As Usual — BAU)

The "standard run" assumes continuation of 1970s growth trends without policy intervention. Behavioral signature: **overshoot-and-collapse**.

Projected trajectory (from original model and 30-year update):
- **2000**: Population ~6 billion (matched actual data well)
- **2015**: Industrial output per capita and food per capita peak
- **2030**: Population peaks ~7–8 billion, then enters decline
- **2035**: Persistent pollution index peaks at ~11× 1970 levels
- **Post-2040**: Cascading collapse — industrial output falls, capital diverts to resource extraction, food and health services decline, death rates rise

**Causal chain of collapse**: Resource depletion → rising `fcaor` → industrial output squeeze → less investment in agriculture and services → food/health decline → rising mortality → population fall. In some scenario variants, pollution-driven collapse precedes resource depletion.

### Stabilization Scenarios

The 30-Year Update's **Scenario 9** (combined interventions from 2002) prevents collapse via: two-child family norm, capped per-capita industrial output, pollution abatement technology, resource conservation, land protection, and technology-driven yield increases applied simultaneously. Result: ~8 billion people at high welfare with declining ecological footprint. **No single intervention suffices** — multi-sector restructuring is required, and later adoption yields dramatically worse outcomes.

### Overshoot-Collapse Timing

The standard run projects civilizational stress beginning 2020–2030, with peak stress (resource squeeze + pollution peak + food per capita decline all coinciding) in the 2030–2050 window. The "collapse" is not instantaneous but a several-decade-long ratchet downward.

---

## Turner 2008 + Herrington 2021 Validation

### Turner 2008 (CSIRO)

First systematic comparison of World3 BAU against 30 years of data (1970–2000). Conclusion: strong correlation across nearly all variables — population, industrial output, food, and pollution all tracked the standard run within uncertainty bounds. Turner concluded that "preparing for a collapsing global system could be even more important than trying to avoid collapse."

### Herrington 2021 (KPMG / Journal of Industrial Ecology)

Updated comparison using 2019 empirical data. Key findings:
- **BAU2** and **CT (Comprehensive Technology)** scenarios now fit best — not the original BAU
- BAU2 and CT diverge only after 2020, so both remain plausible
- Both project growth halt (industrial, agricultural, welfare) in the 2020s–2030s
- BAU2 → pollution-driven collapse; CT → managed deceleration without sharp collapse
- Stabilized World (SW) fits worst — policy conditions for SW have not been met

**Deviation**: BAU standard run slightly overpredicts resource depletion speed; technology has partially buffered constraints (shifting best-fit toward CT). Qualitative trajectory (growth → plateau → decline) remains robust across all near-fitting scenarios.

---

## World3 → Bryant Mapping (preliminary)

Bryant: **Machines** (accumulations with interiority), **Places** (ecologies within which machines operate), **Paths** (coupling flows). Stocks = Machines; Flows = Paths; loops = cyclic Path patterns unrolled to DAGs over time.

### Sector-level mapping

| World3 Sector | Bryant Ontology | Rationale |
|---|---|---|
| Population | Machine (composite) | Interiority via age-structure/fertility; accumulates persons; emits labor/demand; responds to food, health, pollution inputs |
| Industrial Capital | Machine (composite) | Accumulates capital; takes resource+labor inputs; emits output to all sectors; investment loop is internal feedback |
| Service Capital | Machine (subordinate) | Sub-Machine of capital complex; routes to health/education; mediates industrial → population coupling |
| Agricultural Capital + Arable Land | Machine + Place | Arable Land = Place (finite, heterogeneous ecology); Agricultural Capital = Machine operating within it, converting inputs to food |
| Nonrenewable Resources | Place (resource geology) | No active processing — a stock being drawn down; model as a Place with Extraction Machines operating within it; `fcaor` is the depletion-feedback Path |
| Persistent Pollution | Place (degraded) | Not a productive Machine; a deteriorating shared environment — background Place whose carrying capacity is declining |

### Feedback loop → DAG mapping

World3 loops are cycles; the Prime Radiant simulator uses DAGs over time:
- **Reinforcing loops** unroll as: Capital(t) → Output(t) → Investment(t) → Capital(t+1)
- **Balancing loops** become cross-Machine negative-weight Paths (increase in one node dampens a downstream inflow)

### Recommendation: sector tags on a two-layer graph

1. World Machine era nodes (Modernity, Divergence, Liveness) = top-layer **Places** (broad civilizational arenas)
2. World3 sector sub-graphs sit inside each era — Machines and sub-Places composing era dynamics
3. Tag each Machine Card with `world3_sector` (population | industrial_capital | service_capital | agriculture | nonrenewable_resources | pollution) for sector-level retrieval without a separate graph layer
4. Inter-sector flows become typed **Paths** with `coupling_kind` (e.g., `resource_extraction`, `pollution_generation`, `food_to_mortality`, `health_services`)

---

## Source notes

- `fcaor` (fraction of capital allocated to obtaining resources) is the most important coupling variable — it is the mechanism by which resource depletion colonizes industrial output and triggers cross-sector cascade.
- Capital sector = three stocks (industrial, service, agricultural) — do not flatten to a single Machine Card.
- Population uses a 4th-order aging chain; demographic momentum means population grows 15–30 years after fertility peaks.
- pyworld3 (Python, open source) has the full World3-03 equations — best source for exact stock/flow math if needed for schema.
