# Notes — research/07-foresight-methodology/dator-four-archetypes/findings.md

## Source

`research/07-foresight-methodology/dator-four-archetypes/findings.md` — composed 2026-05-22 from delegated sub-subagent read of Dator JFS 2009 paper, plus agent-direct web reads (ForesightGuide, Schultz/Inayatullah CLA, Andy Hines, Wikipedia). Dator's claim is **inductive/experiential** (saturation across decades of foresight workshops), not a formal statistical study. The framework is repurposed in Prime Radiant: where state variables converge in *graph space*, classified into one of four narrative attractor logics.

## Entities the schema must represent

- **TrajectoryArchetype** classification (read-out, not a stored attribute on Machine): `{continuation: float, collapse: float, disciplined: float, transformation: float}` — a ∆³ probability distribution per Snapshot.
- **ClassifyTrajectoryResult**: `{distribution: dict[archetype, prob], rationale: str, source: rule_scored | llm_refined}` — emitted by `classify_trajectory(graph_snapshot, era_anchor)`.
- **EnsembleMember** with archetype prior: each of K members holds a starting archetype distribution; ensemble of K=16 minimum.
- **ArchetypeShiftEvent**: cross-step record `{member_id, t0_dominant, t1_dominant, candidate_wm_transition: enum}` — emitted when any member's dominant archetype changes between T and T+1.
- **EraAnchor**: the WM-era at which classification is grounded (MM-Day, DM-Dawn, etc.) — input to the classifier.

## Relations the schema must encode

- **Snapshot → TrajectoryArchetype distribution** (one classification per Snapshot, NOT per Machine). The archetype is a *read-out of system state*, not a per-machine attribute.
- **ArchetypeShift → WM-transition mechanism**: cross-reference table maps archetype-shift patterns to Wave 0 transition mechanisms (e.g., Continuation→Transformation when `heretic_density > 0.05` AND `divergence_index > 0.20` = MM→DM Mechanism 2 Institutional Bifurcation).
- **Provenance edge — archetype → state_edit**: when archetype classification feeds future steps it creates a self-fulfilling loop; must be logged in provenance chain as `archetype_to_state_edit_coupling`.
- **EnsembleMember → archetype_prior_family**: each member tagged with one of four families (one-hot / current-state-soft / era-biased / noise-perturbed).

## Attributes / state variables

Per-Snapshot variables read by `classify_trajectory()`:
- `fiat_progress_credibility` (fpc) — primary Continuation signal.
- `narrative_coherence` (nc) — Continuation positive, Collapse negative.
- `mm_byproduct_load` — Collapse signal at `critical`.
- `zombie_persistence_index` (zpi) — Disciplined signal.
- `pluralism_index` (pi, bits) — Transformation signal.
- `heretic_density` (hd) — Transformation signal.
- `capture_resistance_index` (cri) — Transformation signal (zero-order LM property).
- `argument_of_progress_adoption` (aopa) — Transformation positive, Continuation negative.
- `class_agency_delta_trend` (`falling | stable | rising | regressing`) — Disciplined/Collapse signal.
- `excess_complexity_index` (eci) — Disciplined signal.
- `ontological_doubt_prevalence` (odp) — Transformation signal.
- `regime` (Cynefin) — Disciplined-Society maps to `complicated`.
- `era_anchor` (WM-era enum).
- `divergence_index` — used in cross-reference to Wave 0 transition mechanisms.

Per-EnsembleMember calibration metadata:
- `prior_family: one_hot | current_state_soft | era_biased | noise_perturbed`.
- `prior_distribution: dict[archetype, float]` (sums to 1.0).

Per-cross-snapshot diagnostic:
- **Shannon entropy** over ensemble's per-member dominant archetype: < 0.5 bits = converged (low bifurcation risk); > 1.8 bits = near-uniform (mark bifurcation point in UI / stratigraphic atlas fissure).

## Vocabularies / enums

- **Dator archetype enum (4 values)**: `continuation`, `collapse`, `disciplined`, `transformation`.
- **Card-game Arc enum (4 values, = archetypes)**: `Grow | Collapse | Discipline | Transform`.
- **Archetype-shift inferred-signal enum**:
  - `Continuation→Transformation` → Dawn-machine moment (DM/LM gaining dominance).
  - `Continuation→Collapse` → Dusk-machine acceleration (Tainter threshold).
  - `Continuation→Disciplined` → Energetic zombie consolidation.
  - `Disciplined→Transformation` → Compression-fails phase transition.
  - `Disciplined→Collapse` → Disciplined order loses coherence.
  - `Transformation→Continuation` → Dawn machine domesticated.
  - `Collapse→Disciplined` → Post-collapse reorganization (Dator "New Dark Ages → self-sufficient communities").
  - `Collapse→Transformation` → Rare; requires cusp tech.
- **Ensemble prior-family enum (4)**: `one_hot | current_state_soft | era_biased | noise_perturbed`.
- **Mood enum (UI Calvino layer)**: `Excitement | Dread | Ambivalence | Nostalgia | Hope` (derived from `nc + mm_byproduct_load`).
- **Threshold rubrics** (per archetype, used as Bayesian priors not hard gates):
  - Continuation: fpc > 0.50, nc > 0.40, byproduct ≤ moderate, zpi < 0.40, aopa < 0.35.
  - Collapse: nc < 0.20, byproduct = critical, fpc < 0.15, cad_trend regressing, zpi > 0.80.
  - Disciplined: zpi > 0.60, cad_trend falling, eci > 200 actors, nc recovering 0.30–0.55, regime = complicated.
  - Transformation: pi > 2.5 bits, hd > 0.05, cri > 0.15, aopa > 0.40, odp > 0.15.

## Constraints

- **∆³ representation mandatory**: classification must output a probability distribution summing to 1.0, not a single archetype label. "Mixed states are the norm" (Smart/Dator).
- **Archetype is read-out, not driver**: do not wire causal edges from `archetype` → next graph state. "Archetype is a read-out, not a driver." Implication: schema should NOT make archetype a generator-side input to the Bryant edit-agent; it is consumed by the narrative layer + ensemble selection.
- **No archetype as Machine-level attribute**: archetype is computed at the *snapshot* level, not the *machine* level. (A specific machine doesn't have an archetype; the whole graph state does.)
- **K ≥ 16 ensemble minimum** (4 prior-family × 4 members each).
- **Refinement gate**: rule-scored softmax is sufficient if max(score) ≥ 0.40 and entropy ≤ 1.8 bits; else call LLM for refinement.
- **Equal prior probability mandate (Dator's methodological commitment)**: "all four have equal probabilities in the long run" — used as motivation for forced-spread ensemble initialization (one-hot family) to prevent dismissing uncomfortable scenarios. NOT an empirical claim.
- **Threshold-value provisionality**: rubric thresholds (e.g., `pi > 2.5`) are constructed from Wave 0 canonical data, NOT Dator's empirical base. Treat as provisional and revisable against backward-simulation results.
- **Provenance logging**: archetype classification feeding future steps creates self-fulfilling loop — must be tracked in provenance chain as `archetype_to_state_edit_coupling`.

## Tensions / deferred decisions

1. **Archetype as field vs derived view**: the brief asks whether Dator affects era/phase enum or becomes a separate `trajectory_archetype` field. **Findings explicitly resolve: archetype is a READ-OUT, not a stored Machine attribute** — it is computed per Snapshot. Implication for schema: do NOT add `trajectory_archetype` to Machine; possibly add `archetype_distribution: dict[str,float]` to Snapshot, or compute on-demand and persist only with classification provenance.
2. **Snapshot-level vs ensemble-level archetype**: each ensemble member also carries its own classification trajectory; the schema must support both *the consensus archetype distribution* and *per-member classification* at each Snapshot.
3. **Cross-reference to Wave 0 transition mechanisms**: the archetype-shift table maps to specific Wave 0 mechanisms (e.g., `divergence_index > 0.20`). This implies a `transition_mechanism` enum elsewhere in the schema that must be linkable.
4. **Calibration suppression at era boundaries**: classification confidence collapses across MM→DM and DM→LM (cross-references Tetlock); schema needs a Snapshot flag for `classification_reliability_suppressed: bool`.
5. **"Energetic zombie consolidation" semantics for Disciplined**: Disciplined-Society in Prime Radiant context is **not** genuine renewal but MM-revival/extension via enforcement. The Disciplined-Continuation distinction is fragile; both can show recovering nc. Disambiguation rule: Disciplined requires `zpi > 0.60` AND `cad_trend = falling`.
6. **Direction-of-application inversion (deferred)**: Dator built the framework from human imagination studies. Prime Radiant classifies system-state trajectories. Transfer is structurally coherent but empirically unvalidated — flag as risk in schema-extraction confidence.
7. **Self-reference risk**: archetype classification can self-fulfill via narrative attractor effects. Schema must log archetype-to-edit coupling, but the *decision* of whether to dampen self-fulfilling loops is deferred to ensemble logic.
8. **Scale mismatch (deferred)**: Dator developed for 1–20yr horizons; Prime Radiant uses 25-yr steps at civilizational scale. Threshold values are provisional.

## Direct quotes worth preserving

> "I eventually decided that all of the many images of the future that exist in the world can be grouped into one of four generic piles." (Dator JFS 2009, p. 6)

> "Each generic form differs 'fundamentally in cosmology, epistemology, and often deontology'" (Dator, p. 7) — they are not points on a shared axis but distinct logics.

> "In every disaster there are winners as well as losers" (Dator on Collapse) — not the worst-case scenario.

> "parts of all of us are always growing via Continuation or Transformation—and other parts are always dying via Limits and Discipline or Collapse—at the same time." (Smart) — mandates ∆³ distribution representation.

> "Narrative attractors ≠ dynamic basins. The archetypes describe trajectory *images* at one moment; they do not specify transition dynamics. Archetype-shift is a classifier event, not a causal mechanism. Do not wire causal edges from 'archetype' to 'next graph state' — archetype is a read-out, not a driver."

> "Imagination attractors ≠ system-state basins. The transfer is structurally coherent (both map onto four attractor logics) but empirically unvalidated for state-variable inputs."

> "Dator's framework gives the categories; Wave 0 gives the weights."

> "Shannon entropy < 0.5 bits across members at step T → ensemble converging on single narrative → high-confidence scenario, low bifurcation risk. … > 1.8 bits → near-uniform distribution → genuine scenario-space uncertainty → mark as bifurcation point in UI (stratigraphic atlas fissure indicator)."

> "Archetype classification feeding into future steps creates a self-fulfilling loop (partly a feature — narrative attractors work this way), but it must be tracked: log archetype-to-state-edit coupling in the provenance chain."
