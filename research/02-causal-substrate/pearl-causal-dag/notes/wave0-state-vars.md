# Wave 0 State Variable Inventory
*Extracted from: `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md`*
*Purpose: Authoritative spelling reference for DAG node naming. All names copied verbatim.*

---

## [CANON] / [EXTRAP] Flag Convention

The findings.md source uses these flags **only on LM variables** (§"Liveness Machine state variables"). The preamble states: "ALL LM variables: mark [CANON] for direct Rao position, [EXTRAP] for reasonable extrapolation from canon." MM and DM variables carry no inline flags — they are implicitly treated as HIGH confidence (canon confidence statement at document top: "Canon confidence: HIGH for MM and DM; SPECULATIVE (flagged) for LM."). Mixed flags appear as compound labels, e.g., `[CANON — framing; EXTRAP — threshold values]`.

---

## Modernity Machine (MM) State Variables

| Variable name (exact spelling) | Type | 1-sentence description |
|-------------------------------|------|------------------------|
| `legibility_coverage` | float [0,1] | Fraction of population/territory under standardized state measurement, rising ~0.05→0.95 over MM Day. |
| `cadastral_coverage` | float [0,1] | Fraction of land area under administrative land registry, a proxy for the MM's compression of complex ownership into bureaucratically readable form. |
| `print_titles_per_capita` | float (titles/1000 ppl/yr) | Annual print output per capita, tracking the exponential rise of the press as MM coordination infrastructure. |
| `fiat_progress_credibility` | float [0,1] | Fraction of elite discourse operating with a shared teleological progress narrative backed by state/religious authority. |
| `class_agency_delta` | time_series<float[6]> | Six bilateral class-relation scores (−1 to +1) measuring how far each weaker party has gained persistent new agency within the MM's structural logic. |
| `mm_byproduct_load` | enum {low, moderate, high, critical} | Composite severity of the MM's unavoidable excess outputs — excess agency, information, and scale — with `critical` marking the point where internal repair amplifies dysfunction. |
| `narrative_coherence` | float [0,1] | Degree to which a shared story coordinates cross-class action without requiring genuine value consensus, peaking ~0.75 in 1700–1850 and declining to ~0.15 by 2025. |
| `excess_complexity_index` | int | Count of distinct social actor types that cannot be narrated within a single coordinating framework, saturating in the thousands before the MM→DM transition. |

---

## Divergence Machine (DM) State Variables

| Variable name (exact spelling) | Type | 1-sentence description |
|-------------------------------|------|------------------------|
| `pluralism_index` | float (Shannon entropy, bits) | Shannon entropy of distinct identity/value formations visible in public discourse, rising explosively post-2000 as the DM's core optimization. |
| `argument_of_progress_adoption` | float [0,1] | Fraction of discourse treating progress as non-stationary pluralist exploration rather than a Fiat Progress optimism/pessimism debate. |
| `push_fragmentation_count` | int | Count of independent innovation centers (cities, labs, movements) operating without a shared coordinating telos. |
| `ontological_doubt_prevalence` | float [0,1] | Fraction of elite actors operating without premature commitment to an existing moral or ideological scheme — the "divergentist move." |
| `zombie_persistence_index` | float [0,1] | Fraction of institutional energy maintaining Modernity Machine forms in the DM Day era; ~0.99 at 2000 CE and declining. |
| `plasticity_demand` | float (normalized rate) | Required rate of identity-form change per individual per lifetime, distinguished from MM-era flexibility by demanding active form-giving not just adaptation. |
| `heretic_density` | float (fraction) | Fraction of high-status actors whose intellectual work is oriented toward the Dawn Machine (LM) rather than the Day Machine they nominally inhabit. |
| `regime` | enum {clear, complicated, complex, chaotic} | Epistemic regime of the machine: MM = complicated (risk), DM = complex (uncertainty), LM = chaotic-leaning; **required field on every machine node**. |

Note: Two variables appear in the transition mechanism prose but are not formally defined in the state-variable section headers: `legibility_overhead` and `coordination_yield_index` (cited as a crossing pair in Mechanism 1). `divergence_index` also appears in Mechanism 2 firing condition. These are mentioned as observable signals or composite proxies, not as named state variables with full type/range definitions.

---

## Liveness Machine (LM) State Variables

All LM variables carry explicit [CANON] / [EXTRAP] flags. Compound flags indicate mixed provenance.

| Variable name (exact spelling) | Flag | Type | 1-sentence description |
|-------------------------------|------|------|------------------------|
| `capture_resistance_index` | [CANON] | float [0,1] | Fraction of active agents exhibiting resistance to extrinsic instrumentalization; "capture resistance is the zero-order property of liveness." |
| `generative_ai_soc_proximity` | [CANON — framing; EXTRAP — threshold values] | float [0,1] | Proximity of generative AI systems to the self-organized criticality threshold, with 2025 estimated at ~0.25. |
| `new_nature_density` | [CANON — concept; EXTRAP — metric] | float (normalized index) | Count of technologically mediated regulatory systems per civilizational sector operating at near-natural-law durability. |
| `liveness_temporal_coupling` | [CANON — definition; EXTRAP — measurement] | float [0,1] | Degree to which time and memory exhibit bidirectional coupling ("time tells memory how to grow, and memory tells time which way to point"). |
| `rewilding_fraction` | [CANON — definition; EXTRAP — metric] | float [0,1] | Fraction of civilizational surface where liveness-death entanglement is permitted rather than sanitized to the periphery. |
| `self_organized_criticality_proximity` | [EXTRAP] | float [0,1] | Proximity to SOC threshold in key technology stacks, with AI training power-law emergence as the candidate observable signal. |
| `machine_lifespan` | [CANON — trend; EXTRAP — LM value] | int (years) | Expected total lifespan of the current Dawn machine; **required field for non-stationary cycle-time modeling**; LM est. ~300 ± 100 yr. |

---

## Exact-Spelling Resolution: Contested Names

The source document uses the following spellings **unambiguously**:

- **`capture_resistance_index`** — this is the exact name in the LM state-variable header (line: `**\`capture_resistance_index\`** [CANON]`). The term `capture_resistance_rate` does **not** appear anywhere in the document.
- **`generative_ai_soc_proximity`** — this is the exact name in the LM state-variable header. The term `generative_ai_integration_fraction` does **not** appear anywhere in the document.
- **`class_agency_delta`** — this is the exact name in the MM state-variable header and is used consistently in all transition mechanism firing conditions (e.g., "All six `class_agency_delta` relations stabilize at ≥ 0.0"). The term `class_agency_ratio` does **not** appear anywhere in the document.

---

## Complete Canonical Name List (grep-ready)

```
legibility_coverage
cadastral_coverage
print_titles_per_capita
fiat_progress_credibility
class_agency_delta
mm_byproduct_load
narrative_coherence
excess_complexity_index
pluralism_index
argument_of_progress_adoption
push_fragmentation_count
ontological_doubt_prevalence
zombie_persistence_index
plasticity_demand
heretic_density
regime
capture_resistance_index
generative_ai_soc_proximity
new_nature_density
liveness_temporal_coupling
rewilding_fraction
self_organized_criticality_proximity
machine_lifespan
```

Total: 23 formally defined state variables across MM (8), DM (8), and LM (7).
