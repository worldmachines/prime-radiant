# Notes — research/07-foresight-methodology/ritchey-morphological-analysis/findings.md

## Source

`research/07-foresight-methodology/ritchey-morphological-analysis/findings.md` (Wave 2) — composed 2026-05-23 from delegated sub-subagent reads of Ritchey's swemorph.com papers (gma.pdf 2002/2013, JORS 2006, AMG 2015 definitive CCA reference, AMG 2017 workshop facilitation, 2022 overview, MA/Carma manual), plus direct on-disk reads of Wave 0, Bryant, Pearl findings + Brander notes (scenario-planning, cross-impact-analysis). General Morphological Analysis (GMA) was originated by Zwicky (Caltech 1947) and formalized for policy/scenario analysis by Ritchey (Swedish Defence Research Agency, 1990s–). Provides the **pre-commit feasibility filter** for the Prime Radiant ensemble.

## Entities the schema must represent

- **MorphologicalDimension**: `{name: str, source: str, enum_values: list[str]}` — a parameter axis. 5 core dimensions; 3 extension dimensions added in later passes.
- **MorphologicalConfiguration**: a vector `dict[dimension_name → value]` — one cell in the Zwicky box; either accepted, K-flagged, or X-rejected.
- **CCAEntry** (cell in cross-consistency matrix): `(dim_a, val_a, dim_b, val_b) → (rating, rationale_str)` where `rating ∈ {"—", "K", "X", "?"}`. Symmetric.
- **CCA_MATRIX**: static lookup table of all CCAEntry cells. ~160 cells for 5-dim core; ~430 for 8-dim extended.
- **Violation**: `{dim_a, val_a, dim_b, val_b, severity: "X" | "K", rationale: str}` — emitted by `is_consistent()`.
- **ConsistencyResult**: `(passed: bool, violations: list[Violation])`.
- **ProposedEdit** (input to `is_consistent`): `{machine_id, new_values: dict[dimension_name → value_name]}`.
- **IncompatibilityType** label on each CCA entry: `formal | empirical | normative`.

## Relations the schema must encode

- **Dimension → enum_values** (1:N): each dimension owns a closed enum.
- **CCAEntry symmetric pair relation**: lookup must work for `(dim_a, val_a, dim_b, val_b)` and `(dim_b, val_b, dim_a, val_a)` identically.
- **ProposedEdit → Machine**: edit targets exactly one Machine; CCA checks all dimension pairs in the new_values dict.
- **Violation → CCAEntry**: every violation references the source CCA entry's rationale.
- **Bryant Machine ↔ Morphological dimensions**: all 5 core dimensions are existing enum-typed fields on Bryant Machine (`world_machine_phase`, `regime`, `energy_regime`, `wallerstein_position`, `secular_cycle_phase`) — CCA does NOT add new fields; it adds *cross-field constraints*.
- **K-violation → ensemble weight**: multiplicative penalty `(1 − 0.2 × k_count)` on vote weight; not on schema state directly.

## Attributes / state variables

5 core dimensions = required Bryant Machine enum fields (per findings):

| Dimension | Required | Enum values |
|---|---|---|
| `world_machine_phase` | yes | `MM-Dawn`, `MM-Day`, `MM-Dusk`, `DM-Dawn`, `DM-Day`, `LM-Dawn` |
| `regime` | yes | `clear`, `complicated`, `complex`, `chaotic` |
| `energy_regime` | yes (new, Smil substrate) | `pre-industrial`, `fossil-transition`, `fossil-dominant`, `renewable-shift`, `post-carbon` |
| `wallerstein_position` | yes | `core`, `semi_periphery`, `periphery` |
| `secular_cycle_phase` | yes (Turchin) | `integrative`, `disintegrative`, `gramsci-gap`, `null` |

3 extension dimensions (later passes):

| Dimension | Enum values |
|---|---|
| `tep_phase` (Perez) | `installation`, `deployment`, `turning-point`, `null` |
| `geels_level` (MLP) | `niche`, `regime`, `landscape` |
| `pace_layer` (Brand/Bryant) | `nature`, `culture`, `governance`, `infrastructure`, `commerce`, `fashion` |

Per-CCAEntry attributes:
- `rating`: enum.
- `rationale`: human-readable explanation (must be persisted; surfaced to LLM proposer on rejection).
- `incompatibility_type`: `formal | empirical | normative` (Ritchey three-type classification).
- `last_assessed`: timestamp/source — implies CCA is versioned data.

Per-ProposedEdit:
- `ensemble_weight: float` — modulated by K-count multiplicatively.
- `accepted_with_flags: bool` — set true when K-violations present but no X.

## Vocabularies / enums

- **CCA rating enum (4)**: `—` (consistent/optimal), `K` (consistent but suboptimal/borderline), `X` (incompatible), `?` (unsupported/unknown — NOT a violation).
- **Incompatibility-type enum (3, applied in this order)**: `formal` (logical/definitional), `empirical` (physically/historically implausible), `normative` (ethical/political; must be explicitly labelled and applied last).
- **All 5 core dimension enums** — as listed in "Attributes" section above.
- **Failure-mode enum** for `is_consistent` result handling: `hard_reject` (X present), `soft_penalty` (K only), `accept_logged` (only ? present).

## Constraints

- **CCA cell symmetry**: lookup of `(dim_a, val_a, dim_b, val_b)` must equal `(dim_b, val_b, dim_a, val_a)`. Schema must enforce or de-duplicate.
- **Pre-commit hard filter**: any X-rated pair in a proposed edit → **hard reject**; no ensemble vote occurs. Edit is returned to LLM with diagnostic rationale for reformulation.
- **K-violation soft penalty**: ensemble vote weight reduced multiplicatively `(1 − 0.2 × k_count)`. Edit can still pass if other members agree.
- **Unsupported (?) pairs**: logged in a `cca_extension_queue` for future research; NOT a violation. Schema must persist this queue.
- **Three-incompatibility-type order**: `formal` and `empirical` first; `normative` last and explicitly labelled. Schema must distinguish them; never silently conflate factual with normative rejection.
- **Field-size budget**: configuration space grows as `∏ M_i`; assessment cells grow as `O(N² × M²)` — polynomial. Practical ceiling: ≤10 dimensions for v1. CCA pre-commit lookup is O(cells) per edit, not O(configs) — essentially instantaneous at runtime.
- **Workshop-tractable first pass**: 5–7 dimensions for a 2-day first build (Ritchey 2017 guideline). Start 5-dim, add to 8-dim after validation.
- **No probability weights in CCA**: all surviving configurations are "equally possible" in the sense of not having been excluded. Probability modulation is **Cross-Impact Analysis (CIA)**, a different tool — composes with CCA but is not the same.
- **CIA is deferred** for Phase 1; CCA is the priority. The PRD's "wind-tunnel testing across quadrant scenarios" is CIA-adjacent thinking at the narrative level, sufficient for Phase 1.
- **Pipeline ordering**: Brander generates → **Ritchey filters** → Dator classifies → Tetlock scores. CCA runs *after* scenario generation (Stage 5 in Brander) and *before* ensemble vote.

## Tensions / deferred decisions

1. **Stub-validity / candidate-card structure (brief's question)**: Ritchey's morphological boxes provide the natural mechanism for **stub-card validity**: a Machine Card stub is a `MorphologicalConfiguration` — if any pair of its enum values is X-rated by CCA, the stub is invalid. Implication: stub-card schema must expose all 5 core dimensions as required enum fields so CCA can validate. Open question: what to do with K-flagged stubs — accept with `validity_warnings` array, or require resolution before promotion to full Card?
2. **CCA matrix versioning**: CCA entries are assessed by humans/LLMs; ratings can change as research deepens. Schema implies versioned CCA storage (`last_assessed`, `assessment_source`). Not specified in detail.
3. **6 anchor entries with `?` for `wallerstein_position=periphery` + `energy_regime=post-carbon`**: explicitly marked unsupported; requires Wave 5 Wallerstein/Chase-Dunn research before resolution. Schema must hold `?` durably.
4. **Extension dimension trigger**: when to expand from 5 to 8 dimensions? Findings say "after core CCA validated" — but no metric for "validated." Deferred.
5. **`pace_layer=fashion` + `world_machine_phase=MM-Dawn` incompatibility**: noted as a candidate X-rating but not yet entered into the matrix (Wave 3 stub). "Fashion as a pace layer is a DM concept."
6. **Pearl's-ladder placement**: CCA operates at *pre-Rung 1* (feasibility / structural constraint), distinct from CIA at Rung 1 (association). Schema should expose this distinction to downstream causal-reasoning machinery so the two tools compose without conflict.
7. **K-violation penalty constant (0.2)**: tunable; not anchored in research. Mark as hyperparameter.
8. **Stub-card vs full-Card**: Stubs may be M-incomplete (some dimensions empty) — does CCA run on partial vectors? Implied yes (only check pairs where both dims are populated) but not specified.

## Direct quotes worth preserving

> "CCA is NOT cross-impact analysis. CCA asks 'Can these two values coexist?' (feasibility). Cross-impact analysis asks 'Does A's occurrence change the probability of B?' (probability modulation). They operate at different epistemic levels and compose without conflict."

> "Typical reduction: 90–99% of raw field eliminated. Solution space quotient (survivors / total) = 1–10% for most constrained policy/social models."

> "A 100,000-configuration field requires 'no more than a few hundred pair-wise evaluations'" (Ritchey 2002/2013, p. 6).

> "X-rated violations → hard reject: the proposed edit is not accepted; no ensemble vote occurs. … allowing logically impossible states into the ensemble poisons downstream reasoning — even a minority vote for an incompatible state creates a biased prior."

> "K-rated violations → soft penalty: the edit is accepted but flagged. The ensemble vote weight for this edit is reduced (e.g., multiplied by (1 − 0.2 × k_count) where k_count is the number of K-violations)."

> "Three incompatibility types (assessed in this order — normative last, never conflated with factual): formal … empirical … normative."

> "MM Day is canonically complicated (risk regime); chaotic implies lost optimization capacity, which is Dusk/LM-Dawn territory." (worked CCA rationale.)

> "Implement GMA/CCA first; defer CIA. The Prime Radiant's primary need at this stage is removing impossible states before they enter the ensemble (a safety property)."

> "All five [core dimensions] are enum-typed fields on the Bryant `Machine` schema."
