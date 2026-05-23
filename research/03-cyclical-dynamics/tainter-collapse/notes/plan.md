# Plan — tainter-collapse research

**Written**: 2026-05-23
**Agent**: Wave 2 / tainter-collapse

## Deliverable targets

1. `findings.md` — ~2200 words, max 2800
2. `notes/*.md` — one per source
3. `STATUS.md`

## Source selection (5 high-leverage)

| Priority | Source | Read method | Notes file |
|---|---|---|---|
| 1 (CORE) | Tainter, *Collapse of Complex Societies* (1988) | Sub-subagent — web search for key passages, summaries | notes/tainter-collapse-of-complex-societies.md |
| 2 (CORE) | Tainter & Patzek, *Drilling Down* (2012) | Sub-subagent — energy-returns framing | notes/tainter-patzek-drilling-down.md |
| 3 | Tainter, "Social complexity and sustainability" (*Ecological Complexity* 2006) | Web fetch directly | notes/tainter-2006-ecological-complexity.md |
| 4 | Soviet collapse energy data (Gaidar; IEA USSR data 1970–1991) | Web search directly | notes/soviet-collapse-data.md |
| 5 (on-disk) | matiswiki EROI thresholds + emergent-complexity + generative-complexity | Read directly (done) | notes/matiswiki-collapse-concepts.md |

## Execution order

1. **NOW**: write this plan
2. **Parallel launch**: 
   - Sub-subagent A: Tainter *Collapse* synthesis → notes/tainter-collapse-of-complex-societies.md
   - Sub-subagent B: Tainter & Patzek *Drilling Down* synthesis → notes/tainter-patzek-drilling-down.md
   - Self: web search Tainter 2006 paper + Soviet collapse data + matiswiki reads
3. After all notes done: compose findings.md by reading notes/
4. Write STATUS.md
5. Commit

## Key outputs to produce

### Marginal-benefit proxy
- Candidate: `energy_throughput_per_unit_complexity` = (energy per capita in GJ/yr) / (complexity index)
- Link: `marginal_benefit_of_complexity ∝ EROI − threshold`
- Threshold = Hall's 10:1 civilizational minimum; useful-stage ~5:1

### Backward tests
- **Rome 300–500 CE**: declining per-capita energy, rising legionary/bureaucratic cost = rising complexity with falling throughput
- **USSR 1970–1991**: oil production peaks ~1988, EROI of Soviet oil falling sharply; bureaucratic overhead rising

### MM Dusk signatures (≥3)
1. Administrative overhead (regulation-density per capita rising faster than GDP/capita)
2. Infrastructure maintenance burden (deferred maintenance as % of infrastructure stock)
3. EROI of primary energy falling below Hall's 10:1 threshold

### Differently complex extension
- Tainter assumes lower complexity as the only exit. WM framework: exit to *differently* complex (DM capture-resistance, LM liveness) — not just less complexity but different optimization target
- Proposal: `collapse_mode = {gradual, catastrophic, reorganization}` where `reorganization` = transition to differently-complex configuration

### Pre-modern collapse cases
Bronze Age, Late Roman West, Maya Classic, Khmer ~1430, Ming→Qing, Ottoman late, Spanish Empire late, USSR
