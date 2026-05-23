# Findings — Tom Ritchey, General Morphological Analysis (GMA)
**Wave 2 / 07-foresight-methodology / ritchey-morphological-analysis**  
**Agent branch**: `agent/ritchey-morphological-analysis`  
**Composed**: 2026-05-23  
**Sources**: See §Source Index. Composed by reading notes/ files — NOT from context memory.

---

## GMA Formalism

General Morphological Analysis (GMA) was originated by Fritz Zwicky (Caltech, 1947) and formalized for policy/scenario analysis by Tom Ritchey (Swedish Defence Research Agency, 1990s–). It addresses complex problem spaces that resist quantitative treatment by replacing causal modeling with a systematic feasibility filter over a Cartesian state space.

**Five-step procedure:**

1. **Identify N parameters (dimensions)** — discrete, heterogeneous factors characterizing the problem. Parameters can mix technical, financial, political, and ethical issue types with no formal constraint.
2. **For each parameter, enumerate M_i mutually exclusive conditions (states/values)** — named, discrete, qualitatively defined. All conditions are treated as nominal; GMA imposes no metric distance.
3. **Build the morphological field**: formal configuration count = ∏ M_i (exponential growth). This is the Zwicky box.
4. **Cross-Consistency Assessment (CCA)**: for each cross-parameter pair of conditions, judge coexistence. Three-symbol rating (Ritchey 2015, p. 13):
   - **—** (hyphen): consistent/optimal — the pair fits as expected
   - **K**: consistent but suboptimal or borderline — viable, not preferred
   - **X**: incompatible — the pair cannot coexist; any configuration containing it is eliminated
   
   Pre-computer GMA used binary (possible / not possible). Three-level grading is a 1995 computer-aided innovation. Assessment cells grow as O(N² × M²) — polynomial, not exponential. A 100,000-configuration field requires "no more than a few hundred pair-wise evaluations" (Ritchey 2002/2013, p. 6).

5. **Reduced solution space**: all configurations containing no X-marked pair survive. Typical reduction: **90–99%** of raw field eliminated. Solution space quotient (survivors / total) = **1–10%** for most constrained policy/social models (Ritchey 2015, p. 16). The surviving space is a feasibility space — no probability weights; all retained configurations are equally "possible" in the sense of not having been excluded.

**Three incompatibility types** (assessed in this order — normative last, never conflated with factual):
- **Formal**: logical/definitional contradiction (rare but decisive when present)
- **Empirical**: physically or historically implausible given known constraints
- **Normative**: ethical/political grounds (must be explicitly labelled; applied after formal+empirical sweep)

**CCA is NOT cross-impact analysis.** CCA asks "Can these two values coexist?" (feasibility). Cross-impact analysis asks "Does A's occurrence change the probability of B?" (probability modulation). They operate at different epistemic levels and compose without conflict. See §Cross-Impact Analysis Recommendation.

---

## Dimension Selection for the Simulator

**Recommended 5 core dimensions** for the morphological field (within Ritchey's workshop ceiling of 5–7 for a 2-day first pass). All five are enum-typed fields on the Bryant `Machine` schema (Bryant findings §Schema).

| Dimension | Source | Enum values | Rationale |
|---|---|---|---|
| `world_machine_phase` | Wave 0 findings; Bryant | `MM-Dawn`, `MM-Day`, `MM-Dusk`, `DM-Dawn`, `DM-Day`, `LM-Dawn` | Master anchor dimension; all other pairs derive from it |
| `regime` | Wave 0 findings; Bryant (required field) | `clear`, `complicated`, `complex`, `chaotic` | Required on every machine node per Wave 0 spec; canonical MM=complicated, DM=complex, LM=chaotic |
| `energy_regime` | Smil substrate (Wave 4 stub); PRD | `pre-industrial`, `fossil-transition`, `fossil-dominant`, `renewable-shift`, `post-carbon` | Physical conservation-law anchor; prevents narrative drift from Smil throughput constraints |
| `wallerstein_position` | Bryant (field); PRD world-systems | `core`, `semi_periphery`, `periphery` | World-system position constrains which regimes and phases are accessible from a given node |
| `secular_cycle_phase` | Turchin Wave 2 | `integrative`, `disintegrative`, `gramsci-gap`, `null` | Turchin SDT cyclical position; `gramsci-gap` = interregnum state added to Turchin's binary |

**3 extension dimensions** (add in Wave 3/4 passes once core CCA is validated; increases field to 8 dims):

| Dimension | Source | Enum values |
|---|---|---|
| `tep_phase` | Perez (Wave 3 stub) | `installation`, `deployment`, `turning-point`, `null` |
| `geels_level` | MLP (Wave 4 stub) | `niche`, `regime`, `landscape` |
| `pace_layer` | Stewart Brand; Bryant | `nature`, `culture`, `governance`, `infrastructure`, `commerce`, `fashion` |

---

## Partial CCA Matrix (5 dimensions × representative states)

**Key matrix 1 — `world_machine_phase` × `energy_regime`** (most constrained pairing)

|  | `pre-industrial` | `fossil-transition` | `fossil-dominant` | `renewable-shift` | `post-carbon` |
|---|---|---|---|---|---|
| `MM-Dawn` | ✓ | ? | ✗ | ✗ | ✗ |
| `MM-Day` | ✗ | ✓ | ✓ | ? | ✗ |
| `MM-Dusk` | ✗ | ? | ✓ | ✓ | ? |
| `DM-Dawn` | ✗ | ? | ✓ | ✓ | ? |
| `DM-Day` | ✗ | ✗ | ? | ✓ | ✓ |
| `LM-Dawn` | ✗ | ✗ | ? | ✓ | ✓ |

**Key matrix 2 — `world_machine_phase` × `regime`** (Wave 0 canonical constraints)

|  | `clear` | `complicated` | `complex` | `chaotic` |
|---|---|---|---|---|
| `MM-Dawn` | ✓ | ✓ | ? | ? |
| `MM-Day` | ? | ✓ | ? | ✗ |
| `MM-Dusk` | ✗ | ? | ✓ | ✓ |
| `DM-Dawn` | ✗ | ? | ✓ | ? |
| `DM-Day` | ✗ | ✗ | ✓ | ? |
| `LM-Dawn` | ✗ | ✗ | ? | ✓ |

**Key matrix 3 — `world_machine_phase` × `secular_cycle_phase`** (Turchin-WM cross)

|  | `integrative` | `disintegrative` | `gramsci-gap` | `null` |
|---|---|---|---|---|
| `MM-Dawn` | ✓ | ? | ✗ | ? |
| `MM-Day` | ✓ | ? | ✗ | ? |
| `MM-Dusk` | ? | ✓ | ✓ | ? |
| `DM-Dawn` | ? | ✓ | ✓ | ? |
| `DM-Day` | ✓ | ? | ? | ? |
| `LM-Dawn` | ? | ? | ? | ✓ |

**Rationale for 6 anchor entries** (minimum per brief spec; in-text as worked examples):

1. `MM-Day` + `energy_regime=pre-industrial` → **✗** (empirical): MM Day turn-on (~1600 CE) presupposes print revolution and early industrial proto-forms; pre-industrial energy regime is the *prior* state that MM Dawn inhabits, not MM Day. Any proposed graph state placing a Day-phase machine in pre-industrial energy is temporally incoherent. (Wave 0 findings; Smil throughput conventions)

2. `LM-Dawn` + `energy_regime=pre-industrial` → **✗** (empirical): LM Dawn's cusp technology is generative AI, which requires computing infrastructure that is physically impossible on pre-industrial energy budgets. Direct physical incompatibility. (Wave 0 findings; Smil substrate constraint)

3. `MM-Day` + `regime=chaotic` → **✗** (formal): Wave 0 canonically specifies MM=`complicated` (risk regime; known outcomes, assignable probabilities). Chaotic regime implies unknown possible outcomes requiring robustness across multiple futures — this is the DM Day/LM Dawn posture, not the MM Day posture. (Wave 0 findings.md §State variables; Bryant findings §Schema)

4. `MM-Dawn` + `energy_regime=post-carbon` → **✗** (temporal/empirical): MM Dawn = ~1200–1600 CE. Post-carbon energy regime is prospective (~2100+ CE). Temporal impossibility. (Wave 0 findings §Machine phase table)

5. `MM-Dusk` + `regime=clear` → **✗** (empirical): Dusk phase is characterized by `mm_byproduct_load=critical`, `narrative_coherence < 0.25`, and `fiat_progress_credibility` declining. These produce complex or chaotic regime characteristics by the Cynefin definitions — "clear" requires known outcomes and best-practice responses, which Dusk has lost. (Wave 0 findings §State variables; Bryant findings §Schema)

6. `wallerstein_position=periphery` + `energy_regime=post-carbon` → **?** (unsupported): Empirically ambiguous. Periphery nodes could leapfrog fossil infrastructure to renewable/post-carbon (as some Global South regions have done with mobile networks). Cannot declare incompatible without Wallerstein/Chase-Dunn-specific research (Wave 5). Mark unsupported until resolved.

---

## `is_consistent(proposed_state) → (bool, list[Violation])` Predicate

```
# Pseudocode — CCA pre-commit consistency check
# Runs before every LLM-proposed graph edit is accepted by the ensemble

TYPE Violation:
    dim_a:    str        # dimension name (e.g., "world_machine_phase")
    val_a:    str        # value in dim_a (e.g., "MM-Day")
    dim_b:    str        # dimension name (e.g., "regime")
    val_b:    str        # value in dim_b (e.g., "chaotic")
    severity: str        # "X" = hard incompatible, "K" = soft borderline
    rationale: str       # human-readable rationale string from CCA_MATRIX

# CCA_MATRIX is a static lookup:
#   (dim_a, val_a, dim_b, val_b) -> ("—", "K", or "X", rationale_str)
#   Symmetric: lookup order of dims does not matter

FUNCTION is_consistent(
    proposed_state: dict[str, str]  # {dimension_name -> value_name}
) -> tuple[bool, list[Violation]]:

    violations = []

    # Generate all cross-parameter pairs (upper-triangular only; symmetric)
    dim_names = list(proposed_state.keys())
    FOR i IN range(len(dim_names)):
        FOR j IN range(i+1, len(dim_names)):
            dim_a = dim_names[i]
            val_a = proposed_state[dim_a]
            dim_b = dim_names[j]
            val_b = proposed_state[dim_b]

            rating, rationale = CCA_MATRIX.lookup(dim_a, val_a, dim_b, val_b)
            # Note: unknown pairs return ("?", "unsupported") — not a violation

            IF rating == "X":
                violations.append(Violation(
                    dim_a=dim_a, val_a=val_a,
                    dim_b=dim_b, val_b=val_b,
                    severity="X",
                    rationale=rationale
                ))
            ELIF rating == "K":
                # K-violations are soft: record but do not disqualify
                violations.append(Violation(
                    dim_a=dim_a, val_a=val_a,
                    dim_b=dim_b, val_b=val_b,
                    severity="K",
                    rationale=rationale
                ))

    hard_violations = [v for v in violations if v.severity == "X"]
    RETURN (len(hard_violations) == 0, violations)
```

**Failure mode decision — hard reject vs. ensemble penalty:**
- **X-rated violations** → **hard reject**: the proposed edit is not accepted; no ensemble vote occurs. This is the Ritchey feasibility filter functioning as intended. Rationale: allowing logically impossible states into the ensemble poisons downstream reasoning — even a minority vote for an incompatible state creates a biased prior.
- **K-rated violations** → **soft penalty**: the edit is accepted but flagged. The ensemble vote weight for this edit is reduced (e.g., multiplied by (1 − 0.2 × k_count) where k_count is the number of K-violations). The edit can still pass if other ensemble members agree it is the best available option.
- **Unsupported (?) pairs** → **logged, not penalized**. Accumulated ?-pairs become a queue for future CCA extension work.

**Worked example — hard reject:**

```
proposed_edit = update_state_variable(
    machine_id = "place:venice-lagoon-1500",
    new_values = {
        "world_machine_phase": "MM-Day",
        "regime":              "chaotic",
        "energy_regime":       "pre-industrial",
        "wallerstein_position": "core",
        "secular_cycle_phase": "integrative"
    }
)

is_consistent(proposed_edit.new_values)

→ Checking pair (world_machine_phase=MM-Day, regime=chaotic):
    CCA rating: X — "MM Day is canonically complicated (risk regime); chaotic
    implies lost optimization capacity, which is Dusk/LM-Dawn territory."
  → Hard violation found.

→ Checking pair (world_machine_phase=MM-Day, energy_regime=pre-industrial):
    CCA rating: X — "MM Day turn-on presupposes proto-industrial energy;
    pre-industrial is the prior state that MM Dawn inhabits."
  → Hard violation found.

→ Result: False, [
    Violation("world_machine_phase", "MM-Day", "regime", "chaotic",       severity="X", ...),
    Violation("world_machine_phase", "MM-Day", "energy_regime", "pre-industrial", severity="X", ...)
  ]

→ Edit REJECTED. Diagnostic message surfaced to LLM edit agent for reformulation.
```

---

## Cross-Impact Analysis Recommendation

**Gordon/Helmer Cross-Impact Analysis (CIA)** asks: "If factor A occurs, by how much does that change the probability of factor B?" It operates via an N×N pairwise influence matrix, color-coded by direction and strength. Origins: Theodore Gordon and Olaf Helmer, RAND Corp, 1966. (Brander, notes/brander-cross-impact.md)

**GMA/CCA vs. CIA comparison:**

| Dimension | GMA / CCA | Cross-Impact Analysis |
|---|---|---|
| Core question | Can these two state values coexist? | Does A raise/lower probability of B? |
| Output | Feasibility space (valid configs) | Probability modulation matrix |
| Scale | Symbolic (—, K, X) | Directional strength (continuous) |
| Pearl's ladder rung | Feasibility (pre-Rung 1) | Rung 1 (association) |
| Computation | O(pairs) assess; O(field) propagate | O(N²) assess; simulation for cascade |
| For Prime Radiant | Pre-commit hard filter | Optional ensemble probability-weighting |

**Recommendation: Implement GMA/CCA first; defer CIA.** The Prime Radiant's primary need at this stage is removing impossible states before they enter the ensemble (a safety property). CIA adds a probability-weighting layer over feasible states — useful for the ensemble debate phase (which viable configuration is *likely*, given current evidence?) but not required for the pre-commit filter. CIA can be added as an enrichment to the ensemble vote weighting once the CCA matrix is fully calibrated. Do not block Phase 1 on CIA.

The PRD (2026-04-27.md §Methodological Augmentations) already describes Brander's "wind-tunnel testing across quadrant scenarios" as the ensemble uncertainty mechanism — this is CIA-adjacent thinking applied at the narrative level, which is sufficient for Phase 1 without formalizing a probability matrix.

---

## Field-Size Budget

Raw field size = ∏ M_i. Assessment cells = C(N,2) × avg(M_i²) ≈ O(N² × M²). CCA cells are the binding practical constraint, not the configuration count.

| Configuration | Raw field | CCA cells | Post-CCA (1–10%) | Verdict |
|---|---|---|---|---|
| 5-dim core × avg 4.4 states | ~1,400 | ~160 | 14–140 | Workshop-tractable (2 days) |
| 8-dim extended × avg 4.3 states | ~88,000 | ~430 | 880–8,800 | Software-tractable |
| 10-dim × avg 5 states | ~10,000,000 | ~720 | 100k–1M | Assess tractable; config huge but CCA compresses |

(Cell-count formula follows Ritchey 2015, Table 1; config counts are products of actual enum sizes.)

**Practical ceiling for the Prime Radiant simulator:**
- **CCA pre-commit lookup** is O(cells) per proposed edit, not O(configs). With 5–8 dimensions, this is 160–430 cells — essentially instantaneous at runtime.
- **Ritchey's workshop guideline**: 5–7 parameters for a 2-day first-pass CCA build (Ritchey 2017). Start with the 5 core dimensions; add Wave 3/4 stubs after validating the core matrix.
- **Discrimination vs. tractability tradeoff**: adding `pace_layer` (6 states) multiplies the raw field by 6 and the assessment cells by ~5. Net benefit is high if pace-layer creates genuine incompatibilities (e.g., `pace_layer=fashion` + `world_machine_phase=MM-Dawn` is incompatible — fashion as a pace layer is a DM concept). Add it in the 8-dimension pass.
- **Ceiling recommendation**: do not exceed 10 dimensions for v1. Beyond 10 × 5 = 50M configs, even the 1% survival rate yields 500k viable states — large enough that full enumeration is optional; query-mode inference suffices.

---

## Source Index

### Read by this agent (directly)
- Wave 0 findings.md (`research/00-world-machines-eras/findings.md`)
- Bryant findings.md (`research/01-ontology/bryant-onto-cartography/findings.md`)
- Pearl findings.md (`research/02-causal-substrate/pearl-causal-dag/findings.md`)
- `Prime Radiant.md`
- `2026-04-27.md` (§Methodological Augmentations, §Gap Analysis)
- `research/README.md`
- `brief.md` (this brief)
- notes/brander-cross-impact.md (from gordonbrander.com/notes/cross-impact-analysis/)
- notes/brander-scenario-planning.md (from gordonbrander.com/notes/scenario-planning/)

### Read by sub-subagents (delegated)
Ritchey papers via swemorph.com: gma.pdf (2002/2013), psm-gma.pdf (JORS 2006), amg-4-2-2015.pdf (CCA principles — definitive reference), amg-6-2-2017.pdf (workshop facilitation), gma-overview.pdf (2022), MA/Carma manual → notes/ritchey-gma-paper.md + notes/ritchey-wicked-problems.md

### Not read (deferred)
- Ritchey, *Wicked Problems* (Springer, 2011) — not accessible; 2015 AMG paper is the definitive CCA reference
- Zwicky (1969) — originator; operational content covered by Ritchey's papers
