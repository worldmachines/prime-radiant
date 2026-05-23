# Research brief — Peter Turchin, structural-demographic theory (SDT) and cliodynamics

**Read first**: `../../00-world-machines-eras/brief.md`, `../../02-causal-substrate/pearl-causal-dag/brief.md`, `../../02-causal-substrate/meadows-system-dynamics/brief.md`.

## Why this matters for the Prime Radiant

Turchin is the **closest living working analogue to the Prime Radiant**. Cliodynamics is the field he founded — *mathematical history*, attempting to model long-term social dynamics with structural-demographic theory (SDT). The Seshat databank (one of our primary data sources) is his project. His *Futures* 2025 paper on SDT + AI is on the priority reading list.

For the world-machines simulator, Turchin supplies the **~50-year secular cycle** as a plausible feedback structure for the socio-political layer. Aligns naturally with our 25-year stepping (every two ticks = one half-cycle).

## What to extract

### Core SDT mechanism

The structural-demographic feedback loop:

1. **Population growth** → labour surplus → falling real wages and rising rents/elite incomes
2. **Elite over-production** → competition for limited positions → intra-elite conflict
3. **State fiscal stress** → cannot maintain order or co-opt elites → legitimacy collapse
4. **Instability spike** → demographic crash, restructuring, return to step 1

Period: ~50 years (the *secular cycle*). Two cycles per long century.

### Operational components

- **Political stress index** (PSI): a composite of mass mobilisation potential, elite mobilisation potential, and state fiscal health. Turchin and Nefedov built explicit equations for this in *Secular Cycles* (2009).
- **Mass mobilisation potential** (MMP): function of real wages, urbanization, age structure.
- **Elite mobilisation potential** (EMP): function of elite numbers, elite income, elite competition intensity.
- **State fiscal stress** (SFS): function of expenditure vs revenue, debt, currency stability.
- **Predictive checkpoints**: Turchin's 2010 *Nature* commentary predicted US instability spike around 2020 from these indicators. The "End Times" thesis is his 2023 follow-up.

### Turchin ↔ World Machines

- The MM contains roughly **8 secular cycles** (1200–1600 construction = 4 cycles; 1600–2000 operation = 8 cycles; 1900–2100 decline = 4 cycles).
- The DM is currently turning on in the middle of a Turchin instability spike (~2020s) — Rao's "Covid + AI made Fiat Progress impossible to operate with a straight face" maps onto Turchin's late-cycle instability moment.
- **Hypothesis to test**: world-machine transitions cluster at Turchin instability peaks. If true, Turchin's cycle gives us the *timing* mechanism for transitions; the world-machine framework gives us the *phenomenology* of which-becomes-what.

## Questions for the research agent

1. **Encode one secular cycle as a time-unrolled DAG**: pick England 1485–1640 (Turchin's worked example) or Han China 200 BCE–8 CE. Show every node, every edge, the structural equations, and the resulting PSI trajectory.
2. **Multi-cycle interlock with Perez**: Turchin gives ~50 yr socio-political cycles, Perez gives ~50 yr techno-economic cycles. Do they superpose constructively (in-phase) or destructively (out-of-phase)? Find the historical record of phase alignments and what happened at each.
3. **WM-transition clustering hypothesis**: test whether MM→DM transition (~2015–2025) and the predicted Turchin instability peak (~2020) line up by coincidence or necessity. If necessity: propose the mechanism. If coincidence: propose how to distinguish from confounding factors.
4. **Seshat operationalization**: the data is in CSV form (https://github.com/Seshat-Global-History-Databank/seshat). Identify the 20–30 Seshat variables most directly required to compute PSI for any polity-century. Identify which variables are missing or sparsely populated for the pre-1500 Old World.
5. **Limits / failure modes**: SDT performs well in agrarian state-level polities. Where does it break? (Probable answers: micro-states, multi-ethnic empires with unusual fiscal structures, hyper-modern post-industrial polities. Worth knowing.)

## Operational handles

- A `PoliticalStressIndex(polity, year) → float` computation function
- `MMP, EMP, SFS` as required state variables on every `polity`-type machine
- A `secular_cycle_phase: {integrative, disintegrative}` tag derivable from PSI trajectory
- Hooks into the WM-transition signal: when PSI crosses a threshold and the Dawn-machine paradigm-shift indicators exceed a co-threshold, fire a transition event

## Primary sources

- Peter Turchin, *Secular Cycles* (Princeton UP, 2009, with Sergey Nefedov). The canonical text — has the equations and the worked historical cases.
- Peter Turchin, *Ages of Discord* (Beresta Books, 2016). Applied to the US, with the 2020 prediction.
- Peter Turchin, *End Times: Elites, Counter-Elites, and the Path of Political Disintegration* (Penguin, 2023). The popular account of where we are now.
- Peter Turchin, "The Great Holocene Transformation" (Beresta Books, 2025). Latest.
- Turchin et al., "Disentangling the evolutionary drivers of social complexity: A comprehensive test of hypotheses" (*Science Advances*, 2022) — Seshat-based.
- *Futures* 2025 — Turchin SDT + AI paper, https://www.sciencedirect.com/science/article/pii/S0016328725000060.
- Peter Turchin's Substack — https://peterturchin.substack.com/p/seshat-and-ai.
- Seshat Equinox-2020 dataset — https://github.com/Seshat-Global-History-Databank/seshat.
- Cliopatria (Seshat polygons + ruler lists, 2025) — https://www.nature.com/articles/s41597-025-04516-9.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/secular-cycles.md`, `social-development-index.md`.
- **Whitehouse/Slingerland retraction note**: 2021 *Nature* retraction confirmed systematic coding errors in Seshat for ambiguous variables. Treat as noisy priors.

## Output

```
findings.md
  ## SDT formalism with equations
  ## Time-unrolled DAG of one secular cycle (worked example)
  ## Turchin × Perez phase-superposition analysis
  ## WM-transition clustering hypothesis (test result)
  ## Seshat operationalization (variable list, coverage map)
  ## Limits and failure modes
  ## Source index

cycle_example.py  (optional: code that reproduces one secular cycle)
```

Keep under ~4000 words. Turchin earns a higher word budget because the formalism is dense and the operational payoff is large.
