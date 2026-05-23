# Notes — Wave 0 Findings (World Machines Eras)

Source: `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md`

## Key operational handles for Brander brief

### Era × `regime` field mapping (canonical)
- MM = `complicated` (risk regime; known outcomes, assignable probabilities)
- DM = `complex` (uncertainty regime; unknown possible outcomes, bounded)
- LM = `chaotic-leaning` (self-organized criticality; robustness across multiple futures required)

The `regime` field is **required on every machine node** — this is the field that flips reasoning mode in the LLM edit agent (Cynefin).

### WM phase × era table

| Era | Phase | Years |
|---|---|---|
| MM | Dawn | ~1200–1600 CE |
| MM | Day | ~1600–2000 CE |
| MM | Dusk | ~2000–2150 CE (est.) |
| DM | Dawn | ~1650–2000 CE |
| DM | Day | ~2000–2400 CE (est.) |
| LM | Dawn | ~2000–2300 CE (speculative) |

### Key state variables for Cynefin threshold mapping

**MM state variables** (Cynefin signals):
- `fiat_progress_credibility`: float [0,1] — MM Day peak ~0.85; Dusk ~0.05 by 2025 CE
- `narrative_coherence`: float [0,1] — MM Day peak ~0.75; Dusk ~0.15
- `mm_byproduct_load`: enum {low, moderate, high, critical} — Dusk = critical
- `excess_complexity_index`: int — MM Day ~50–1000s actors

**DM state variables** (Cynefin signals):
- `pluralism_index`: float (Shannon entropy, bits) — DM Day ~3.0+ bits
- `heretic_density`: float [0,1] — DM Day ~0.05–0.12
- `ontological_doubt_prevalence`: float [0,1] — DM Day ~0.10–0.45

**LM state variables** ([CANON] / [EXTRAP]):
- `capture_resistance_index`: float [0,1] [CANON]
- `self_organized_criticality_proximity`: float [0,1] [EXTRAP]
- `generative_ai_soc_proximity`: float [0,1] [CANON-framing/EXTRAP-values]

### Machine lifespan acceleration
Paleolithic ~100,000 yr → Neolithic ~15,000 yr → Bronze ~4,000 → Medieval ~700 → MM ~800 → LM ~300 (est.)
Non-stationary cycle times: simulator must support variable stepping rates.

### 6-era classifier for Cynefin mapping
The simulator needs to classify each moment into one of 6 sub-eras:
`MM-Dawn`, `MM-Day`, `MM-Dusk`, `DM-Dawn`, `DM-Day`, `LM-Dawn`

Each era has distinct Cynefin regime + reasoning mode implications.
