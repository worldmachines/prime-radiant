# Research brief — Saskia Sassen, global cities and expulsions

**Read first**: `../../00-world-machines-eras/brief.md`, `../../04-physical-substrate/west-scaling-laws/brief.md`.

## Why this matters for the Prime Radiant

Sassen supplies the **transnational-flows ontology** for cities. A city is not its territory but its position in global flows of capital, labour, information, and people. This is directly compatible with Massey's relational space and Bryant's place-defined-by-what-it-touches.

Sassen also supplies the **expulsions framing** — *Expulsions* (2014) catalogs the 21st-century structural dynamics of people, biomes, and capital being expelled from systems they once inhabited. This is the DM's dark side: variety is also abandonment.

## What to extract

### Global-cities thesis (Sassen 1991)

- A small number of cities (initially New York, London, Tokyo; expanded set now) function as command-and-control nodes for the global economy: concentrated finance, business services, headquarters of MNCs.
- Global cities are linked more strongly to each other than to their national hinterlands. The map of power *runs through cities*, not states.
- The labour structure of global cities polarizes — high-end professional class and low-wage service class with the middle hollowed out.

### Expulsions (2014)

- Late-modern systems produce expulsions: people from labour markets (unemployment as structural), people from territories (displacement, migration), biomes from continued existence (extinction, ecosystem collapse), capital from productive use (financial extraction).
- These expulsions are not failures of the system but its operating mode. The system runs *by* expelling.

### Sassen ↔ World Machines

- The MM-as-Dusk produces expulsions as its terminal mode. Late-modern zombie persistence = systematized expulsion.
- Global cities are MM-Dusk command-nodes whose internal logic is increasingly DM (variety, plurality at the elite end; survival improvisation at the precarious end).
- LM speculation: would an LM "global city" be one whose throughput optimizes for *non-expulsion* — capture-resistance of its inhabitants from expulsion processes?

## Questions for the research agent

1. **Global city schema**: propose a `GlobalCity` sub-type with fields for: command-function-density, headquarter count, business-services share of GDP, financial-services share, network centrality in inter-city flows. Field-by-field, with data sources.
2. **Expulsions as state-variable**: propose an `expulsion_index` per polity computed from: structural unemployment, displacement rates, extraction-to-investment ratio, ecological loss. Test against ~10 polities 2000–2026.
3. **City-vs-state precedence**: in the simulator, when do *cities* drive the dynamics and when do *states*? Sassen says cities increasingly drive; Turchin's polity-level SDT assumes states drive. Reconcile.
4. **DM-era global city signature**: hypothesis — DM global cities decentralize away from the Sassen NY/London/Tokyo top tier. Test against current data (Dubai, Singapore, Mumbai, São Paulo, Shenzhen, Lagos rising).
5. **LM city candidates**: which present-day cities show the strongest LM signals (capture-resistance, alternative-economy presence, ecological re-integration)? Speculative; propose 3–5.

## Operational handles

- `GlobalCity` sub-type with command-function fields
- `expulsion_index` per polity per year
- A network of inter-city flows as a sub-graph distinct from the polity-state graph
- LM-signal-cities tracked separately

## Primary sources

- Saskia Sassen, *The Global City: New York, London, Tokyo* (Princeton UP, 1991, 2001). Canonical.
- Saskia Sassen, *Expulsions: Brutality and Complexity in the Global Economy* (Harvard UP, 2014). Late-modern dark side.
- Saskia Sassen, *Cities in a World Economy* (Sage, 5th ed. 2018).
- Saskia Sassen, "The Global City: Introducing a Concept" (*Brown Journal of World Affairs*, 2005). The accessible summary.
- Globalization and World Cities (GaWC) research network — https://www.lboro.ac.uk/microsites/geography/gawc/. Quantitative rankings.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/aspatial-globalisation.md`, `power-geometry.md` (Massey-adjacent).

## Output

```
findings.md
  ## GlobalCity sub-type schema
  ## Expulsion index (composition + 10-polity tests)
  ## City-vs-state precedence reconciliation
  ## DM-era global city geography (decentralizing thesis test)
  ## LM-city candidates (≥3)
  ## Source index
```

Keep under ~2500 words.
