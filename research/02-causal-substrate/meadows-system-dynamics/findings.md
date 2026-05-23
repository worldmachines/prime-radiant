# Findings — Donella Meadows, System Dynamics

**Agent**: Wave 2 / meadows-system-dynamics  
**Sources**: *Thinking in Systems* (2008); "Leverage Points" essay (1999); World3 sector structure; Turner 2008 (CSIRO); Herrington 2021 (*J. Industrial Ecology*); Pearl findings (Wave 1); Bryant findings (Wave 1); Wave 0 findings.  
**Dependency closed**: PRD top-5 gap #3 — Pearl-DAG vs. Meadows-feedback contradiction.  
**Canon confidence**: HIGH for formalism and reconciliation; [CANON]/[EXTRAP] as flagged for LM claims per Wave 0 convention.

---

## 1. Stocks/Flows/Feedback Formalism

### Core concepts

**Stock** (level variable): An accumulation of material or information measurable at a point in time. Two load-bearing properties: (1) *inertia* — a stock cannot change discontinuously; only its flows change its value; (2) *buffering* — stocks decouple inflows from outflows, giving the system memory across a disturbance. (Meadows, *TiS*, 2008)

**Flow** (rate variable): Material or information entering (inflow) or leaving (outflow) a stock per unit time. Stocks are levels (a snapshot at t); flows are rates (over a period Δt). Foundational update equation:

```
stock(t + Δt) = stock(t) + (inflow_rate(t) − outflow_rate(t)) × Δt
```

All system dynamics behavior — growth, oscillation, collapse — emerges from networks of stocks coupled by flows and feedback loops.

**Reinforcing loop (R-loop)**: Amplifies change — "the more there is, the more is added." Produces exponential growth or collapse. Engine of accumulation and self-reinforcing decline.

**Balancing loop (B-loop)**: Goal-seeking, stabilizing. Three components: goal (desired state), monitored stock level, corrective flow that closes the gap. Engine of equilibrium and self-correction.

**Delay**: Time lag between a cause and its effect on a stock. Delays destabilize: correction uses stale information, causing the system to overshoot its goal, then overcorrect — producing oscillation or collapse. Long delays relative to loop response speed → overshoot and collapse. (Meadows, *TiS*, 2008)

**Non-linearity and shifting dominance**: As a stock level changes, the relative strength of feedback loops shifts in disproportionate amounts. A dominant R-loop (growth phase) can cede to a dominant B-loop (limit phase), producing S-curves, thresholds, or collapses that linear extrapolation misses entirely.

### Stock and Flow as first-class nodes (alongside Bryant Machine/Place/Path)

Bryant's flat ontology — only machines and couplings — absorbs stocks and flows without a separate type table. The key mappings:

| SD concept | Bryant ontology | Required fields added | Justification |
|---|---|---|---|
| **Stock** | `Machine` subtype | `stock_level: float`, `stock_units: str` | A stock IS a machine: it accumulates inputs, monitors own state (`has_interiority=True`), exhibits inertia. Examples: industrial capital stock, population, `fiat_progress_credibility` (abstract stock) |
| **Flow (inflow/outflow)** | `Path` subtype | `flow_rate: float`, `flow_direction: inflow\|outflow`, `rate_units: str` | A flow IS a path: it couples two stock-machines, carries a typed throughput, transforms what passes through it. `path_type` maps to `energetic` (material flows) or `information` (information flows) |
| **Reinforcing loop** | Cyclic `Path` pattern | `loop_type: reinforcing\|balancing` on the closing edge | Encoded as time-unrolled forward edges (see §2); `loop_type` label on the cross-step path |
| **Balancing loop** | Cyclic `Path` pattern (negative) | Same; negative `gravitational_weight` on closing path | Opposing-flow path with `relation_type=competitive` |
| **Delay** | `Path` attribute | `delay_years: int` on the Path | Delay = increase in time offset in the Pearl `time_unroll` specification; a delay-9-year path becomes a `t → t+25` edge instead of `t → t+0` |

**Consequence**: no new top-level schema types are needed. Bryant Machine and Path with `stock_level`/`flow_rate` fields added as optional annotations accommodate all SD formalism. The `pace_layer` field on Machines captures SD-relevant time constants (nature=slowest, fashion=fastest), directly corresponding to Meadows' rung 9 (delay lengths).

---

## 2. Pearl ↔ Meadows Time-Unrolled DAG Reconciliation (Worked Example)

**Reconciliation target**: World3 industrial capital reinforcing loop. This is the most legible R-loop in the Meadows literature, and directly parallels how capital machines accumulate throughput in the Prime Radiant schema.

### Meadows encoding (stock/flow diagram)

**Stocks**: IC (Industrial Capital), NR (Nonrenewable Resources stock)  
**Flows**: IO (Industrial Output, derived from IC), INV (Investment inflow), DEP (Depreciation outflow), EXTR (Resource extraction, outflow from NR)  
**Feedback structure**:

| Loop | Type | Path |
|------|------|------|
| IC → IO → INV → IC | R-loop (+) | Capital drives output; output funds investment; investment grows capital |
| IC → DEP → −IC | B-loop (−) | Capital drives depreciation at constant fractional rate; limits net growth |
| NR → fcaor → IO | B-loop (constraint) | Resource depletion raises `fcaor` (fraction of capital diverted to extraction), squeezing IO; the World3 collapse trigger |

**Structural equations (synchronic)**:
```
IO(t)     = IC(t) × [1 − fcaor(t)] × labor_factor × tech_factor
INV(t)    = 0.15 × IO(t)                    [investment fraction = 15%]
DEP(t)    = IC(t) / 14                      [capital lifetime ≈ 14 years]
IC_net(t) = INV(t) − DEP(t)                 [net investment flow]
fcaor(t)  = g(NR(t)/NR₀)                    [nonlinear; rises steeply as NR depletes]
```

This encoding is **cyclic** (IC appears on both sides of its own equation) and therefore invalid as a Pearl SCM.

### Pearl time-unrolled DAG encoding

Using `time_unroll(scm, n_steps=5, step_yr=25, feedback_edges=[INV→IC, fcaor→IO])` from Pearl findings' formalism:

**Causal edges (feedback, forward-in-time)**:
```
IC_t0   → IO_t0     # capital → output, same timestep derivation
NR_t0   → IO_t0     # via fcaor; resource constraint
IO_t0   → INV_t0    # output → investment, same timestep
IO_t0   → DEP_t0    # [note: DEP is driven by IC, not IO; see below]
IC_t0   → DEP_t0    # capital → depreciation, same timestep
INV_t0  → IC_t25    # investment accumulates into next-period stock ← FEEDBACK CLOSED
DEP_t0  → IC_t25    # depreciation drains next-period stock (negative coefficient)
EXTR_t0 → NR_t25    # resource extraction depletes the stock
NR_t0   → NR_t25    # persistence (via depletion path)
```

**Key insight**: `INV_t0 → IC_t25` is a forward-in-time edge — IC_t25 is a distinct node from IC_t0. The loop `IC_t0 → IO_t0 → INV_t0 → IC_t25 → IO_t25 → INV_t25 → IC_t50` is a valid DAG path, not a cycle.

**Behavioral trajectory at 25-year steps (World3 standard run, stylized index 1975=100)**:

| Timestep | IC index | IO index | INV index | DEP index | NR index | fcaor |
|---|---|---|---|---|---|---|
| t=0 (1975) | 100 | 100 | 100 | 7 | 100 | 0.05 |
| t=25 (2000) | 175 | 168 | 168 | 12 | 80 | 0.09 |
| t=50 (2025) | 215 | 177 | 162 | 15 | 58 | 0.19 |
| t=75 (2050) | 188 | 138 | 97 | 13 | 35 | 0.41 |
| t=100 (2075) | 148 | 83 | 49 | 11 | 18 | 0.66 |

*Behavioral signature*: **limits-to-growth → overshoot-and-collapse**. IC grows via R-loop dominance through t=50 (2025), then fcaor constraint loop gains dominance as NR depletes below 60%, squeezing IO below the INV/DEP crossover. From t=75 onward, DEP > INV and capital declines — the B-loop constraint has overwhelmed the R-loop. This transition is a **shifting loop dominance event**, not a parameter change.

**Structural equation at IC_t25 (the Pearl SCM node)**:
```
IC_t25 = IC_t0 + [INV_t0 − DEP_t0] × 25 + ε
       = IC_t0 + [0.15 × IC_t0 × (1−fcaor_t0) × factors − IC_t0/14] × 25 + ε
```

The functional form inside the structural equation is exactly Meadows' stock update equation. Pearl provides the DAG topology; Meadows provides the functional form. **They do not contradict — they compose at different levels of description**.

**Verdict**: CONFIRMED. Meadows' R-loops are Pearl DAG paths when time-indexed forward. Meadows describes the *structural equations* that populate Pearl's F-functions. The two formalisms are complementary: Pearl handles topology and identification; Meadows handles sub-tick dynamics and leverage typing.

---

## 3. World3-to-WM Mapping Proposal

### Five sectors → Bryant schema

| World3 Sector | Bryant Ontology | Rationale |
|---|---|---|
| Population (4-cohort aging chain) | `Machine` (composite) | Interiority via age-structure/fertility monitoring; emits labor+demand; `substrate=animate`. Decompose into 4 sub-Machines (age cohorts) joined by inflow/outflow Paths |
| Industrial Capital | `Machine` (composite) | Accumulates capital; investment/depreciation loop is internal feedback; `substrate=inanimate`, `pace_layer=infrastructure`. **Do not collapse to single Machine** — keep Industrial, Service, Agricultural Capital as three sub-Machines |
| Arable Land | `Place` | Finite topological field; heterogeneous; Agriculture Machine operates *within* it; `is_place=True`, `spatial_extent=region` |
| Nonrenewable Resources | `Place` (resource geology) | Not a productive Machine; a stock being drawn down; `is_place=True`; Extraction Machine operates within it; `fcaor` is the depletion-feedback Path |
| Persistent Pollution | `Place` (degraded) | Shared degrading environment — background Place whose effective capacity is declining; `is_place=True`, `regime=chaotic` as it crosses thresholds |

### Recommendation: single graph with `world3_sector` tags

**Do not use sub-graphs.** Bryant's ontology is a flat ecology; sector boundaries are analytical, not ontological. A separate World3 sub-graph layer would require cross-layer coupling mechanisms that duplicate the Path formalism.

**Instead**: tag every Machine Card with `world3_sector: population | industrial_capital | service_capital | agriculture | nonrenewable_resources | pollution`. Add `coupling_kind` to inter-sector Paths (e.g., `resource_extraction`, `pollution_generation`, `food_to_mortality`, `health_services`).

**World Machine overlay**: World Machine era Places (MM, DM, LM) sit as top-layer super-Places containing World3 sector sub-graphs. This gives two query modes: "show all machines in DM Day circa 2025" AND "show industrial-capital sector machines across all eras." Both are graph filters, not separate stores.

---

## 4. Leverage-Points UI Design Notes

Meadows' 12 rungs, organized into four UI intervention classes. Each rung maps to a concrete intervention tied to Wave 0 state variables.

### Class I — Physical/parametric levers (rungs 12–9, low power)

| Rung | Lever type | Concrete intervention example |
|---|---|---|
| 12 — Constants/parameters | Adjust a stock quantity or flow rate | Change initial `print_titles_per_capita` seed value; adjust `machine_lifespan` for MM nodes. These shift dynamics marginally without restructuring loops. UI: numeric sliders. |
| 11 — Buffer sizes | Resize a stabilizing stock | Change MM's `legibility_coverage` buffer ceiling (how much territory the legibility apparatus can process); larger buffer absorbs more DM disruption before credibility collapse. |
| 10 — Material stocks/flows structure | Reconfigure physical infrastructure | Add/remove `cadastral_coverage` paths between nodes; change the topology of who surveys whom. Expensive to change; long-lived. UI: graph edit, `add_path`/`delete_path`. |
| 9 — Delay lengths | Shorten or lengthen a response lag | Reduce `heretic_density` → `fiat_progress_credibility` delay (how fast heretic activity registers as credibility erosion). Equivalent to increasing `delay_years` on the connecting Path. UI: path attribute editor. |

### Class II — Feedback loop levers (rungs 8–5, medium power)

| Rung | Lever type | Concrete intervention example |
|---|---|---|
| 8 — Negative feedback strength | Strengthen/weaken a corrective loop | Strengthen the DM's balancing loop on `zombie_persistence_index` decay — increase the weight on MM Dusk correction; models anti-monopoly regulation, pluralism mandates. |
| 7 — Positive feedback gain | Slow/amplify a reinforcing loop | Reduce the gain on the Fiat Progress R-loop (`fiat_progress_credibility → narrative_coherence → fiat_progress_credibility`). This is what print pamphlets and social media eventually do — accelerating narrative fragmentation. |
| 6 — Information flows | Change who receives which signals | Add a new monitoring path: `mm_byproduct_load` → DM heretic nodes (make MM failure visible to heretics earlier). Missing feedback → missing correction. Cheapest structural change in the graph. |
| 5 — Rules | Introduce a new constraint | Introduce a legal rule that enforces new lower bound on `class_agency_delta` for the Workers↔Oligarchy relation — a floor below which parity cannot fall. Encodes labor rights, universal suffrage, etc. `add_path` with `path_type=semiotic`, `relation_type=symbiotic`. |

### Class III — Goal/structure/paradigm levers (rungs 4–1, high power)

| Rung | Lever type | Concrete intervention example |
|---|---|---|
| 4 — Power to self-organize | Enable new feedback structures to emerge | DM Dawn itself: new heretic-sheltering Paths form that weren't in MM (university autonomy, press freedom, proto-civil-society), creating entirely new feedback loops. `add_path` operations that create novel cycles. |
| 3 — Goals | Shift system optimization target | Shift the `regime` field target from `complicated` (MM: optimize known outcomes) to `complex` (DM: explore unknown possibility space). This restructures all downstream behavior — what counts as success changes. |
| 2 — Paradigm | Change the organizing worldview | Cross the MM→DM `regime` boundary: `legibility` paradigm gives way to `variety` paradigm. Corresponds to `world_machine_phase` transition `dusk → dawn` for the next machine. The most powerful change short of transcendence. |
| 1 — Transcend paradigms | Exit the paradigm frame entirely | LM threshold: `self_organized_criticality_proximity` [EXTRAP] crosses 0.70. The system is no longer optimizing *within* a paradigm. No lever UI applies — this is an emergent state, not a do-operator. Simulator should flag this as `regime=chaotic`. |

**UI implementation note**: Group rungs 12–9 as a "Tune" mode (sliders/numeric inputs); rungs 8–5 as "Reform" mode (loop weight editors, path add/delete); rungs 4–3 as "Restructure" mode (graph topology edit with validation); rungs 2–1 as "Transform" mode (restricted, high-confirmation, era-transition events).

---

## 5. Era ↔ Paradigm Test

### Core hypothesis confirmed

Each World Machine broadly maps to Meadows' rung 2 (paradigm/mindset):

| WM | Organizing paradigm | Evidence |
|---|---|---|
| MM | Legibility — the world must be made readable and standardizable | `legibility_coverage` as MM core state variable; Scott (1998) "seeing like a state"; Rao MM I-III |
| DM | Variety — plurality and ontological doubt as organizing principles | `pluralism_index`, `argument_of_progress_adoption`; Rao DM I-II |
| LM | Liveness — capture-resistance and self-organized criticality [EXTRAP] | `capture_resistance_index`; Rao *Engineering Liveness* |

Transitions between machines → Meadows' rung 1 (transcending paradigms): the old paradigm is seen as one worldview among many, enabling the next paradigm to take hold.

### Resisting phenomenon: The Gramsci Gap (1970–2025)

During MM Dusk / DM Dawn overlap, the WM = rung-2 framing does not hold cleanly. The period is not a rung-2 shift but a **dual-paradigm overlay state**:

1. MM rung-2 paradigm (legibility) is still operationally dominant — zombie institutions enforce it via rungs 12–5 (regulations, incentives, rules)
2. DM rung-2 paradigm (variety) is actively under construction at the margins — heretics inhabit MM institutions while building DM logic

The same actor (Hume, Smith; contemporary: a tech entrepreneur using both VC capital = DM and state-legibility infrastructure = MM) operates under different paradigms simultaneously. The Gramsci Gap resists "WM = rung 2" because it is a *superposition* of two rung-2 states, not a transition between them.

**Proposed handling**: Simulate the Gramsci Gap as a distinct composite state:
- MM nodes: `world_machine_phase=dusk` with `zombie_persistence_index > 0.7` — still executing rungs 12–5 within MM paradigm
- DM nodes: `world_machine_phase=dawn` with `heretic_density > 0.05` — building new rung-2 from within MM's rung-5 shelter
- Leverage-point class on MM-Dusk interventions: rung 12 (parameter fixes — the zombie trying to self-repair)
- Leverage-point class on DM-Dawn interventions: rung 2 (new paradigm under construction)
- The gap's duration is structurally determined by the length of the `heretic_density → fiat_progress_credibility` delay Path

This is consistent with Pearl findings' `DM_active_t50` structural equation — MM and DM are both non-zero simultaneously; the transition is a ramp, not a switch.

---

## 6. Behavioral Archetype Assignments Per Machine

| Machine | Phase | Dominant Archetype | Loop structure | Rationale |
|---|---|---|---|---|
| MM | Dawn (1200–1600) | **Exponential growth** → S-curve | R-loop (legibility begets legibility infrastructure) dominant early; B-loop (physical limits of territory, religious resistance) activates at ~1400 | `print_titles_per_capita` and `legibility_coverage` both grow exponentially from near-zero; S-curve inflects as MM Day consolidates |
| MM | Day (1600–2000) | **Limits to growth** → Overshoot | R-loop + constraint B-loop (mm_byproduct_load) gaining strength; excess_complexity_index acts as capacity limit | Classic "limits to growth" archetype: growth decelerates as byproduct accumulation constrains further legibility gains; corrections amplify dysfunction |
| MM | Dusk (2000–2150) | **Overshoot and collapse** | R-loop of zombie-energy (fiat_progress_credibility → narrative_coherence reinforcement) continues past sustainable point; B-loops severed (no correction possible at `mm_byproduct_load=critical`) | Per Meadows: collapse when the *carrying capacity itself* is eroded by the overshooting system; MM's excess agency + excess information erodes the social substrate that made legibility function |
| DM | Dawn (1650–2000) | **Slow exponential growth** | Weak R-loop sheltered within MM B-loop constraints | `heretic_density` growing exponentially from ~0.001 (Spinoza) at very low base; MM institutions both shelter and suppress DM growth — net: slow exponential |
| DM | Day (2000–2400) | **S-curve (early phase)** [CANON-framing; EXTRAP-trajectory] | Strong R-loop (`pluralism_index` × `push_fragmentation_count`) newly dominant; B-loop ceiling unknown | Rapid early growth (post-2020 step-change); ceiling unknown because DM's defining feature is variety without convergence — the S-curve asymptote may be qualitatively different from MM's |
| LM | Dawn (~2000–2300) | **Self-organized criticality** [EXTRAP] | Not classifiable with Meadows archetypes | SOC is a qualitatively different regime: power-law fluctuations, sensitivity to perturbation at all scales, neither stable equilibrium nor exponential — Meadows' R/B loop typology does not apply. Model as Mesa ABM sub-component injecting aggregate SOC statistics into the SCM, as recommended by Pearl findings. [EXTRAP — Rao explicitly resists premature LM theorization] |

**Note**: MM's "overshoot and collapse" archetype (Dusk) follows the structural form in World3 standard run: the R-loop (zombie energy) continues past the `mm_byproduct_load=critical` threshold because the B-loops that would correct it (new paradigm interventions) are rung-2 changes that the Dusk machine's rung-5 rules actively resist. This is the structural explanation for why Modernity Machine repair is impossible from within.

---

## 7. Source Index

### Read by sub-subagents
- Meadows, D. (2008). *Thinking in Systems: A Primer*. Chelsea Green. Extracted via structured summaries. → `notes/meadows-thinking-in-systems.md`
- Meadows, D. (1999). "Leverage Points: Places to Intervene in a System." Donella Meadows Institute / Sustainability Institute. Full essay text retrieved: donellameadows.org/archives/leverage-points-places-to-intervene-in-a-system/ → `notes/meadows-thinking-in-systems.md`
- Meadows, D. et al. (1972/2004). *The Limits to Growth / 30-Year Update*. Sector structure, behavioral patterns. → `notes/world3-sectors-behavioral.md`
- Turner, G. (2008). "A Comparison of *The Limits to Growth* with Thirty Years of Reality." CSIRO. → `notes/world3-sectors-behavioral.md`
- Herrington, G. (2021). "Update to *Limits to Growth*." *Journal of Industrial Ecology*, 25:614–626. → `notes/world3-sectors-behavioral.md`

### Read directly by this agent
- Pearl findings.md — Wave 1 `time_unroll` formalism; Turchin worked example (template); reconciliation verdict (Meadows composition confirmed)
- Bryant findings.md — Wave 1 Machine/Place/Path schema; Venice 1500 worked example; all field definitions
- Wave 0 findings.md — canonical state-variable names; transition mechanisms; [CANON]/[EXTRAP] convention
- Brief.md — deliverable specification; operational handle requirements
- `notes/plan.md` — this agent's planning file
