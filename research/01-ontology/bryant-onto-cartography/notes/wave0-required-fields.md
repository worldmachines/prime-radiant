# Wave 0 Required Fields — Extracted for Bryant Schema Integration

Source: `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md`

## Required fields (must appear on every Machine node)

| Field | Type | Required by | Notes |
|---|---|---|---|
| `regime` | `enum{clear,complicated,complex,chaotic}` | Wave 0 | MM=complicated, DM=complex, LM=chaotic-leaning; from Cynefin/Brander |
| `pace_layer` | `enum{nature,culture,governance,infrastructure,commerce,fashion}` | Wave 0 | Stewart Brand layers |
| `machine_lifespan` | `int` (years) | Wave 0 | Expected total lifespan of the machine; trend: Paleolithic ~100k → LM ~300 |
| `world_machine_phase` | `enum{dawn,day,dusk}` | Wave 0 | Which world-machine era this node belongs to |

Note: `regime` and `cynefin_regime` are the same field — Wave 0 uses `regime` as the field name. The pilot schema used `cynefin_regime`. Reconcile to `regime` per Wave 0 spec. Both are `enum{clear,complicated,complex,chaotic}`.

## MM State Variables (8 total)

| Field name | Type | Range | Source |
|---|---|---|---|
| `legibility_coverage` | float | [0.0, 1.0] | fraction of pop/territory under standardized measurement |
| `cadastral_coverage` | float | [0.0, 1.0] | fraction of land under admin land registry |
| `print_titles_per_capita` | float | titles/1000ppl/yr | ~0.0001 at 1200 CE → ~50 at 1900 CE |
| `fiat_progress_credibility` | float | [0.0, 1.0] | fraction of elite discourse under shared teleological narrative |
| `class_agency_delta` | time_series<float[6]> | [-1.0, +1.0] per relation | 6 bilateral relations: Monarch↔Oligarchy, Monarch↔Techno, Monarch↔Workers, Olig↔Techno, Olig↔Workers, Techno↔Workers |
| `mm_byproduct_load` | enum{low,moderate,high,critical} | categorical | composite of excess agency + info + scale |
| `narrative_coherence` | float | [0.0, 1.0] | shared story coordination; MM peak ~0.75; Dusk decline to 0.15 |
| `excess_complexity_index` | int | count | distinct social actor types; ~4 at 1200 CE → ~1000s at 2000 CE |

## DM State Variables (8 total)

| Field name | Type | Range | Source |
|---|---|---|---|
| `pluralism_index` | float | Shannon entropy in bits | ~0.5 bits at 1600 CE → explosive post-2000 |
| `argument_of_progress_adoption` | float | [0.0, 1.0] | fraction treating progress as non-stationary exploration |
| `push_fragmentation_count` | int | count | independent innovation centers without shared telos |
| `ontological_doubt_prevalence` | float | [0.0, 1.0] | elite actors operating without premature ideological commitment |
| `zombie_persistence_index` | float | [0.0, 1.0] | fraction of institutional energy maintaining MM forms in DM Day |
| `plasticity_demand` | float | normalized rate | required identity-form change per individual per lifetime |
| `heretic_density` | float | fraction | high-status actors oriented toward Dawn Machine |
| `regime` | enum{clear,complicated,complex,chaotic} | categorical | **required on every machine node** |

## LM State Variables (7 total; all carry [CANON] or [EXTRAP] flags)

| Field name | Type | Flag | Range |
|---|---|---|---|
| `capture_resistance_index` | float | [CANON] | [0.0, 1.0] |
| `generative_ai_soc_proximity` | float | [CANON-framing; EXTRAP-values] | [0.0, 1.0] |
| `new_nature_density` | float | [CANON-concept; EXTRAP-metric] | count normalized |
| `liveness_temporal_coupling` | float | [CANON-definition; EXTRAP-measurement] | [0.0, 1.0] |
| `rewilding_fraction` | float | [CANON-definition; EXTRAP-metric] | [0.0, 1.0] |
| `self_organized_criticality_proximity` | float | [EXTRAP] | [0.0, 1.0] |
| `machine_lifespan` | int | [CANON-trend; EXTRAP-LM] | years; LM est. ~300 ± 100 |

## Key machine timeline anchors

| Machine | Dawn | Day | Dusk |
|---|---|---|---|
| MM | 1200±50 → 1600±25 | 1600±25 → 2000±25 | 2000±25 → ~2100-2150 |
| DM | 1650±50 → 2000±25 | 2000±25 → ~2400±50 | ~2400±75 → ~2550 |
| LM | ~2000±75 → ~2300±100 | ~2300±100 → ~2700±150 | highly speculative |

## Transition mechanism triggers (relevant to state variable thresholds)

- `mm_byproduct_load = critical` AND `narrative_coherence < 0.35` → MM→DM Mechanism 1
- `heretic_density > 0.05` AND `divergence_index > 0.20` → Mechanism 2
- `narrative_coherence < 0.25` sustained >50yr → Mechanism 3
- `fiat_progress_credibility < 0.30` AND MM-failure event → Mechanism 4
- All 6 `class_agency_delta` ≥ 0.0 stable >25yr → Mechanism 5
