# Findings — Jim Dator, Four Futures Archetypes
*Wave 1. Concepts only — no runnable code. Composed from notes/ files, 2026-05-22.*

---

## Four archetypes — definitions + rubric

Dator (JFS 2009, p. 6): "I eventually decided that all of the many images of the future that exist in the world can be grouped into one of four generic piles." The claim is inductive/experiential — saturation across decades of foresight workshops — not a formal statistical study. The archetypes are **narrative attractors**, not causal dynamics; they describe where trajectories *converge in imagination space*. The Prime Radiant extends this: where state variables *converge in graph space*.

**Each generic form differs "fundamentally in cosmology, epistemology, and often deontology"** (Dator, p. 7) — they are not points on a shared axis but distinct logics.

---

### 1. Continuation (Continued Growth)

Dator: the "official view of all modern governments, educational systems, and organizations." Society extrapolates current growth drivers. In Wave 0 terms: MM Day operating phase — the MM's self-description of its own trajectory. `fiat_progress_credibility` is the primary signal carrier.

| Wave 0 signal | Direction | Threshold | Rationale |
|---|---|---|---|
| `fiat_progress_credibility` | ↑ | > 0.50 | Core narrative credible and institutionally backed |
| `narrative_coherence` | ↑ | > 0.40 | Shared story coordinates cross-class action |
| `mm_byproduct_load` | ≤ | moderate | Byproducts manageable; repair amplification not yet critical |
| `zombie_persistence_index` | ↓ | < 0.40 | MM still alive, not zombie-dominant |
| `argument_of_progress_adoption` | ↓ | < 0.35 | DM alternative not yet mainstream |

---

### 2. Collapse

Dator: catastrophic failure from unsustainability or external shocks. "In every disaster there are winners as well as losers" — not the worst-case scenario. Wave 0 term: MM Dusk dark scenario (Tainter-flavored — declining marginal returns to complexity, internal repair amplifies dysfunction).

| Wave 0 signal | Direction | Threshold | Rationale |
|---|---|---|---|
| `narrative_coherence` | ↓ | < 0.20 | Coordinating story has failed; coordination requires enforcement |
| `mm_byproduct_load` | = | critical | Internal repair is structurally impossible |
| `fiat_progress_credibility` | ↓ | < 0.15 | Fiat narrative fully discredited |
| `class_agency_delta` (trend) | ↓ | regressing | Agency being clawed back under crisis pressure |
| `zombie_persistence_index` | ↑ | > 0.80 | Near-total capture by undead institutions |

---

### 3. Disciplined Society

Dator: two strands — (a) preservationist (precious values threatened by growth) and (b) sustainability-science (resources finite; focus on distribution, not growth). Order imposed from above. Wave 0 term: MM-revival / MM-extension — **energetic zombie consolidation**, not genuine renewal. `zombie_persistence_index` and `class_agency_delta` reversal are the key signals.

| Wave 0 signal | Direction | Threshold | Rationale |
|---|---|---|---|
| `zombie_persistence_index` | ↑ | > 0.60 | MM forms dominant; institutional energy defending old logic |
| `class_agency_delta` (trend) | ↓ | falling | Agency withdrawal — previously empowered classes re-subordinated |
| `excess_complexity_index` | stable↑ | > 200 actors | Complexity compressed rather than reduced; enforcement substitutes for consensus |
| `narrative_coherence` | recovering | 0.30–0.55 | Rebuilt through enforcement, not organic consensus |
| `regime` | = | complicated | Risk-management mode — known outcomes, controlled variance |

---

### 4. Transformation

Dator: powerful technology vectors transforming human society or humanity itself. Anticipates posthuman, post-institutional forms. Wave 0 term: DM Day turning on + LM Dawn emergence, viewed from MM's perspective. The MM cannot see itself as transformable; Transformation is the heretic-DM-inside-MM view.

| Wave 0 signal | Direction | Threshold | Rationale |
|---|---|---|---|
| `pluralism_index` | ↑ | > 2.5 bits | Shannon entropy of identity/value formations exploding |
| `heretic_density` | ↑ | > 0.05 | High-status actors orienting toward Dawn Machine |
| `capture_resistance_index` | ↑ | > 0.15 | Agents resisting instrumentalization — zero-order LM property |
| `argument_of_progress_adoption` | ↑ | > 0.40 | DM logic (non-stationary progress) gaining mainstream ground |
| `ontological_doubt_prevalence` | ↑ | > 0.15 | Elites operating without premature ideological commitment |

---

## classify_trajectory function (pseudocode + LLM prompt template)

### Pseudocode

```
function classify_trajectory(graph_snapshot, era_anchor) → dict[archetype, probability]:
    v = extract_wave0_vars(graph_snapshot)

    # Rule-scored evidence per archetype (each 0.0–1.0)
    c_cont = score_continuation(v)   # fpc, nc, byproduct, zombie, aopa
    c_coll = score_collapse(v)       # nc, byproduct, fpc, agency_trend, zombie
    c_disc = score_disciplined(v)    # zombie, agency_trend, eci, nc_recovering, regime
    c_tran = score_transformation(v) # pi, hd, cri, aopa, odp

    raw = {"continuation": c_cont, "collapse": c_coll,
           "disciplined": c_disc, "transformation": c_tran}

    # If any single archetype dominates clearly, softmax is sufficient
    # If max < 0.40 or entropy(raw) > 1.8 bits, call LLM for refinement
    if max(raw.values()) < 0.40 or entropy(raw) > 1.8:
        return llm_classify(v, era_anchor, raw)
    else:
        return softmax(raw)
    # Returns dict summing to 1.0 ∈ ∆³
```

### LLM prompt template (≤300 words, verbatim)

```
You are a civilizational scenario classifier for the Prime Radiant simulator.
Given a snapshot of Wave 0 state variables, return a probability distribution over
Dator's Four Archetypes.

ARCHETYPES:
- Continuation: system extrapolates current growth drivers; progress narrative credible and shared
- Collapse: system is failing; coordinating narratives broken; repair amplifies dysfunction
- Disciplined: system enforcing constraint from above; old forms dominant; agency compressed
- Transformation: qualitative phase change; new actors gaining structural shelter; plurality rising

STATE SNAPSHOT:
- fiat_progress_credibility: {fpc}
- narrative_coherence: {nc}
- mm_byproduct_load: {byproduct}
- zombie_persistence_index: {zpi}
- pluralism_index (bits): {pi}
- heretic_density: {hd}
- capture_resistance_index: {cri}
- argument_of_progress_adoption: {aopa}
- class_agency_delta_trend: {cad_trend}
- excess_complexity_index: {eci}
- regime: {regime}
- era_anchor: {era_anchor}
- rule_scored_prior: {raw_scores}

CLASSIFICATION RULES (apply as Bayesian priors, not hard gates):
- fpc > 0.50 AND nc > 0.40 → bias Continuation
- nc < 0.20 AND byproduct = critical → bias Collapse
- zpi > 0.60 AND cad_trend = falling → bias Disciplined
- pi > 2.5 AND hd > 0.05 → bias Transformation
- Mixed signals → spread the distribution; do not force a dominant

OUTPUT (JSON only, no extra text):
{"continuation": 0.XX, "collapse": 0.XX, "disciplined": 0.XX,
 "transformation": 0.XX, "rationale": "One sentence."}
Probabilities must sum to 1.0.
```

### Worked invocation — hypothetical 2025 US snapshot

Input: `fpc=0.06, nc=0.15, byproduct=critical, zpi=0.78, pi=2.9, hd=0.11, cri=0.12, aopa=0.63, cad_trend=falling, eci=1800, regime=complex, era_anchor=DM-Day`

Expected output: `{"continuation": 0.18, "collapse": 0.18, "disciplined": 0.38, "transformation": 0.26, "rationale": "Zombie-dominant state with rising heretic density signals Disciplined consolidation competing with emergent Transformation."}`

---

## Worked US 1950–2026 classification trace

Brief hypothesis (from brief.md): Continuation 1950–2000, Continuation+Collapse 2000–2020, Continuation+Disciplined 2020–2026.

**Refined reading** — the 2000 row should include Transformation (dotcom/tech), and 2026 shows Transformation competing with Disciplined.

| Year | Dominant archetype | Second archetype | Rationale (Wave 0) |
|------|-------------------|------------------|---------------------|
| 1950 | Continuation 0.72 | Transformation 0.14 | `fpc ≈ 0.85` (peak); `nc ≈ 0.75` (peak MM Day); Marshall Plan, Bretton Woods, American century. MM fully operational; DM Dawn barely perceptible. `mm_byproduct_load = high` but not critical; `zpi ≈ 0.08`. Transformation trace: postwar techno-optimism (nuclear, space program ambitions) |
| 1980 | Continuation 0.52 | Disciplined 0.30 | `fpc ≈ 0.65` (declining from peak); `nc ≈ 0.55` (civil rights, counterculture have frayed consensus); `mm_byproduct_load = high`. Reagan = disciplined response to 1970s disorder (Volcker shock, deregulation framed as moral renewal). `class_agency_delta` starts reversing — union power declining. Transformation trace 0.12: personal computing, early internet |
| 2000 | Continuation 0.42 | Collapse 0.22 | `fpc ≈ 0.40` (Iraq, growing cynicism); `nc ≈ 0.35`; `byproduct` approaching critical. 9/11 = Collapse signal. Dotcom → Transformation 0.20: Silicon Valley transformationism enters public discourse; `hd ≈ 0.05`. Disciplined 0.16: post-9/11 security state. *Brief hypothesis refinement: 2000–2020 is Continuation+Collapse+Transformation, not just C+Collapse* |
| 2020 | Disciplined 0.35 | Continuation 0.28 | `fpc ≈ 0.15` (DM Day threshold crossed per Wave 0 canonical); `nc ≈ 0.15`; `byproduct = critical`; `zpi ≈ 0.75` (Trump = energetic zombie). COVID response = archetypal Disciplined Society (lockdowns, CARES Act, CDC mandate). Collapse 0.20: genuine systemic failure signals. Transformation 0.17: gen AI on horizon, `hd ≈ 0.08` |
| 2026 | Disciplined 0.35 | Transformation 0.26 | `fpc ≈ 0.05` (Wave 0 canonical); `nc ≈ 0.15`; `byproduct = critical`; `zpi ≈ 0.80` (Trumpism). But `pi > 3.0 bits`; `hd ≈ 0.12`; `aopa ≈ 0.65` (DM Day). Disciplined: populist authoritarian consolidation. Transformation: gen AI accelerating, DM Day officially on. Continuation 0.22 (institutional inertia). Collapse 0.17. *Brief hypothesis: confirmed for Disciplined dominance; refined to show Transformation now co-equal* |

---

## Ensemble-initialization strategy

### K and prior types

**Minimum viable K = 16**, organized into four initialization families of 4 members each:

| Family | Prior type | Description |
|---|---|---|
| One-hot (4 members) | Strong archetype prior | One member per archetype: `{target: 0.70, others: 0.10 each}`. Forces full scenario-space coverage regardless of current state. |
| Current-state soft (4 members) | Empirical distribution | All four members start from the current-period archetype distribution (e.g., 2026: D=0.35, T=0.26, C=0.22, Cl=0.17). Clusters exploration around the observed moment. |
| Era-biased (4 members) | WM era prior | MM-Dusk: boost Collapse+Disciplined. DM-Day: boost Transformation. LM-Dawn: strongly boost Transformation+Collapse. Encodes WM era expectations. |
| Noise-perturbed (4 members) | Dirichlet-noised soft prior | Current-state soft prior + ε ~ Dirichlet(0.5,0.5,0.5,0.5), renormalized. Generates diversity near the empirical distribution without forcing outliers. |

### Reading ensemble divergence

- **Shannon entropy < 0.5 bits** across members at step T → ensemble converging on single narrative → high-confidence scenario, low bifurcation risk.
- **Shannon entropy > 1.8 bits** → near-uniform distribution → genuine scenario-space uncertainty → mark as bifurcation point in UI (stratigraphic atlas fissure indicator).
- **Archetype-shift event**: any member's dominant archetype changes between steps T and T+1 → log as candidate WM transition signal; review against shift table below.

---

## Archetype-shift as WM-transition signal

| Archetype shift | Inferred WM signal | Example |
|---|---|---|
| Continuation → Transformation | Dawn-machine moment: DM/LM gaining structural dominance | `hd` crosses 0.10, `cri` rising, `aopa > 0.50`; gen AI displaces fiat-progress episteme |
| Continuation → Collapse | Dusk-machine acceleration: Tainter threshold crossed | `byproduct = critical`, `nc` drops below 0.20 within 25-yr window; fiscal stress + narrative exhaustion feedback fires |
| Continuation → Disciplined | Energetic zombie consolidation: MM-extension, not death | Authoritarian nationalists win; `zpi > 0.70`, `cad_trend = falling`; MM forms survive via enforcement not consensus |
| Disciplined → Transformation | Compression fails → phase transition forced | Authoritarian order generates backlash; `pi` and `hd` surge past thresholds; DM logic erupts |
| Disciplined → Collapse | Disciplined order loses coherence | Overextended state capacity implodes; `zpi` spikes then crashes; zombie institutions fail simultaneously |
| Transformation → Continuation | Dawn machine domesticated | LM/DM logic absorbed into MM institutional frame; `fpc` recovers; heretic density plateau |
| Collapse → Disciplined | Post-collapse reorganization | Standard pattern: Dator's "New Dark Ages → self-sufficient communities"; Tainter's retrenchment |
| Collapse → Transformation | Collapse opens phase space for radical new attractor | Rare; requires cusp technology available (gen AI + energy transition as 2020s candidate) |

**Cross-reference to WM transition mechanisms (Wave 0 findings):**
- Continuation → Transformation when `heretic_density > 0.05` AND `divergence_index > 0.20` (MM→DM Mechanism 2: Institutional Bifurcation)
- Continuation → Collapse when `mm_byproduct_load = critical` AND `nc < 0.35` (MM→DM Mechanism 1: Excess Load Threshold)
- Gramsci Gap signal composite (`nc < 0.15`, `fpc < 0.15`, `cri > 0.15` simultaneously) = Disciplined→Transformation inflection point for DM→LM transition

---

## Limits of human-imagination → system-trajectory transfer

**1. Direction of application is inverted.** Dator built the framework from human *imagination studies* — what people say when asked about futures. The Prime Radiant classifies *system-state trajectories*. Imagination attractors ≠ system-state basins. The transfer is structurally coherent (both map onto four attractor logics) but empirically unvalidated for state-variable inputs.

**2. No probability model.** Dator insists "all four have equal probabilities in the long run" (p. 7). This is a methodological commitment (prevent motivated dismissal of uncomfortable scenarios), not an empirical prior. The simulator must assign better-than-equal priors using Wave 0 state variables. Dator's framework gives the categories; Wave 0 gives the weights.

**3. Narrative attractors ≠ dynamic basins.** The archetypes describe trajectory *images* at one moment; they do not specify transition dynamics. Archetype-shift is a classifier event, not a causal mechanism. Do not wire causal edges from "archetype" to "next graph state" — archetype is a read-out, not a driver.

**4. Mixed states are the norm.** Dator acknowledges overlap; Smart emphasizes simultaneous multi-archetype reality: "parts of all of us are always growing via Continuation or Transformation—and other parts are always dying via Limits and Discipline or Collapse—at the same time." The ∆³ distribution representation is not optional — it is mandated by the framework's own logic.

**5. Scale mismatch.** Dator developed the framework for organization-level workshops with 1–20 year horizons. The Prime Radiant operates at civilizational scale with 25-year stepping. Threshold values in the rubric (e.g., `pluralism_index > 2.5`) are constructed from Wave 0 canonical data, not Dator's empirical base — treat as provisional and revisable against backward-simulation results.

**6. Self-reference risk.** Archetype classification feeding into future steps creates a self-fulfilling loop (partly a feature — narrative attractors work this way), but it must be tracked: log archetype-to-state-edit coupling in the provenance chain.

---

## Source index

### Read by sub-subagent
- **Dator, J.** "Alternative Futures at the Manoa School." *Journal of Futures Studies*, 14(2), November 2009, pp. 1–18. Notes: `notes/dator-jfs-2009.md`

### Read by this agent (web)
- **ForesightGuide.com** "Dator's Four Futures." https://foresightguide.com/dator-four-futures/ — includes Smart's lifecycle mapping adaptation. Notes: `notes/foresightguide-dator.md`
- **Schultz, W.** "Manoa: The future is not binary" (Academia.edu); "MANOA SCENARIO BUILDING" (PDF). Notes: `notes/schultz-inayatullah.md`
- **Hines, A.** "Evolution of Framework Foresight Part 5: Archetypes." andyhinesight.com. Notes: `notes/schultz-inayatullah.md`
- **Inayatullah, S.** Causal Layered Analysis literature (metafuture.org, Wikipedia). Notes: `notes/schultz-inayatullah.md`

### Background (context, not separately fetched)
- Wave 0 findings: `research/00-world-machines-eras/findings.md`
- PRD: `2026-04-27.md` §"Methodological Augmentations 2026-04-28"
- Brief: `research/07-foresight-methodology/dator-four-archetypes/brief.md`
