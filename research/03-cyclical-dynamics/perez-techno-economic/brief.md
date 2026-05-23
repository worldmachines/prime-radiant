# Research brief — Carlota Perez, techno-economic paradigms (TEPs)

**Read first**: `../../00-world-machines-eras/brief.md` and `../turchin-structural-demographic/brief.md` (Perez and Turchin interlock — see brief 03/turchin question 2).

## Why this matters for the Prime Radiant

Perez gives us the **~50-year techno-economic cycle** to pair with Turchin's socio-political cycle. Together they supply the timing skeleton of the MM operation phase (1600–2000) and the early DM (2000–present).

Perez also supplies a clean *phase typology* (irruption / frenzy / synergy / maturity / turning point) that the simulator can treat as a categorical state variable per sub-period. This is exactly the kind of operational handle the PRD wants.

## What to extract

### Five techno-economic paradigms since 1770s

| # | Paradigm | Irruption | Mature peak |
|---|---|---|---|
| 1 | Industrial Revolution (factory / canals) | 1771 | ~1820s |
| 2 | Age of Steam and Railways | 1829 | ~1870s |
| 3 | Age of Steel, Electricity, Heavy Engineering | 1875 | ~1910s |
| 4 | Age of Oil, Automobiles, Mass Production | 1908 | ~1960s |
| 5 | Age of Information and Telecommunications | 1971 | ~2010s? (currently in synergy/maturity) |

Each paradigm has a roughly 50-year lifespan with two halves: *installation period* (irruption + frenzy, ~25 years) and *deployment period* (synergy + maturity, ~25 years), separated by a *turning point* (financial crash + institutional reorganization).

### The five phases

1. **Irruption** — new tech bursts, capital floods in, productive economy lags
2. **Frenzy** — speculative bubble, decoupling of financial and real economy
3. **Turning point** — crash + institutional reorganization (typically state-led)
4. **Synergy** — productive deployment, broadly shared gains
5. **Maturity** — diminishing returns, search for next paradigm

### Perez ↔ World Machines

- The MM operation phase (1600–2000) contains the first four Perez paradigms.
- The DM ascent overlaps with TEP 5 (Information/Telecom, 1971–) and the speculative TEP 6 (AI / biotech, 2010s–).
- The LM cusp technology (generative AI) coincides with TEP 6 frenzy or turning point.
- **Hypothesis**: world-machine transitions cluster at Perez turning points (1849, 1893, 1929, 1971, 2007, ~2030?). The MM→DM transition aligning with the 2007–2030 turning point would be the Perez-style reading of what Rao calls "DM turned on in the last decade."

## Questions for the research agent

1. **Phase variable**: every machine in the simulator carries a `(paradigm, phase) ∈ {1..6} × {irruption, frenzy, turning_point, synergy, maturity}` tuple. Worked example: assign every century 1700–2026 to its paradigm/phase for a specified set of polities (UK, US, India, China, Brazil — diverse coverage).
2. **Pre-Industrial extensibility**: Perez's framework starts in 1771. Does it extend backwards? Identify proto-paradigms in the 13th–17th c. that fit the framework (papal revolution? printing? double-entry bookkeeping? Atlantic shipping?) — necessary for the MM construction phase (1200–1600).
3. **Turchin × Perez interlock**: in which decades did Turchin's PSI peak align with a Perez turning point? When did they fall in counter-phase? Use this to refine the world-machine transition timing.
4. **TEP 6 (AI / biotech) characterization**: as of 2026, which phase is TEP 6 in? Frenzy peak? Turning point? Justify with the standard Perez markers (financial decoupling, speculative bubble pattern, productive lag).
5. **Limits**: Perez is Eurocentric in original formulation and assumes a global hegemon. How does the framework adapt to multipolar TEP rollout (China-as-installer vs US-as-installer of TEP 5/6)?

## Operational handles

- `(paradigm, phase)` tuple per polity per year
- `turning_point_event` as a typed graph event with required fields (crash magnitude, regulatory response)
- A `tep_phase_to_wm_transition_probability` lookup that biases the LLM-edit proposal agent toward transition-flavored edits when the phase is right

## Primary sources

- Carlota Perez, *Technological Revolutions and Financial Capital: The Dynamics of Bubbles and Golden Ages* (Edward Elgar, 2002). The canonical statement.
- Carlota Perez, "Technological revolutions and techno-economic paradigms" (*Cambridge Journal of Economics*, 2010).
- Carlota Perez & Tamsin Murray Leach, "Beyond the Crisis: Dimensions of a New Way of Life" (2015).
- Perez's website: https://www.carlotaperez.org/.
- For TEP 6 commentary: Mariana Mazzucato adjacent work; Brad DeLong, *Slouching Towards Utopia* (2022) for the post-1870 framing.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/argument-of-progress.md`, `fiat-progress.md`.

## Output

```
findings.md
  ## TEP formalism with phase typology
  ## Worked phase assignments 1700–2026 for ≥5 polities
  ## Pre-1771 proto-paradigm candidates (with criteria)
  ## Turchin × Perez interlock historical record
  ## TEP 6 (AI/biotech) current-phase assessment
  ## Multipolar TEP rollout adaptation
  ## Source index
```

Keep under ~3000 words.
