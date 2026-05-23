# Research brief — César Hidalgo, economic complexity and the product space

**Read first**: `../../00-world-machines-eras/brief.md`. Useful complement: `../west-scaling-laws/brief.md`.

## Why this matters for the Prime Radiant

Hidalgo gives us **quantitative discipline on what a place can plausibly produce**. The Economic Complexity Index (ECI) and Product Space are *real datasets* (Atlas of Economic Complexity, OEC) with country/city sophistication scores. They directly constrain what new machines can emerge in a given polity, which is exactly what the LLM edit proposal agent needs.

The PRD lists Hidalgo as an honorable mention with the note "directly usable as a state variable on each polity/city node." This brief makes that operational.

## What to extract

### Core concepts

- **Economic Complexity Index (ECI)**: composite measure of a country's productive capability inferred from the diversity and ubiquity of its export basket. Diverse + non-ubiquitous = complex.
- **Product Space**: a network where products are linked if they require similar capabilities. Empirically constructed from co-export patterns. Sparse rather than uniform.
- **Proximity**: probability that a country exports product B given that it exports product A. The Product Space measures proximity.
- **Capabilities**: latent productive knowledge (skills, institutions, supply chains) that a country accumulates. Not directly observed, but inferable from what the country can already make.
- **Path dependency**: countries can move to products *adjacent* in the Product Space more easily than to distant products. This is why structural transformation is path-dependent and rare.

### Hidalgo ↔ World Machines

- **MM phenomenology**: the MM converges; it homogenizes productive structure into a relatively small set of high-complexity exports (financial services, machinery, pharma). The product space is *centralized*.
- **DM phenomenology**: variety/divergence implies a *thicker* product space — more niche products, more local capabilities. DM cities may show high diversity at low ubiquity (the long tail of bespoke production).
- **LM phenomenology**: speculative — possibly product spaces that include capture-resistant goods (open-source software, decentralized infrastructure, biological autonomy goods like fermentation, repair-economy outputs).

## Questions for the research agent

1. **ECI as state variable**: every polity/city in the simulator carries an `eci: float` and a `product_basket: List[product_code]`. Validate: pull the OEC data for ~20 polities in 1962 → 2023 and check that ECI trajectories match real history.
2. **Pre-1962 ECI proxies**: the Hidalgo dataset starts 1962. For 1200–1962, propose proxies (Maddison GDP, trade-route involvement, technological diffusion indices). This is the MM construction + most of operation phase.
3. **Product Space evolution**: does the Product Space's structure itself shift between eras? Hypothesis: MM product space was centralized; DM product space is becoming more multi-modal. Test against the Hidalgo Atlas's temporal changes 1962–2023.
4. **Capability accretion rule**: encode "a city can develop product X next year only if it already produces product Y where proximity(X,Y) > θ." This is the constraint the LLM edit agent must respect.
5. **LM product candidates**: speculative — what would a "Liveness Machine product" look like in Hidalgo's framework? Propose 5–10 candidate product categories with rationale.

## Operational handles

- `ECI` and `product_basket` per polity per year
- A `proximity` table over products (the Product Space) — either Hidalgo's empirical version or a reduced learnable version
- A `can_produce_next(polity, product, year) → bool` predicate using proximity
- An LM-product-candidate registry that the LLM uses when proposing forward edits

## Primary sources

- César Hidalgo, *The Atlas of Economic Complexity: Mapping Paths to Prosperity* (with Ricardo Hausmann et al., MIT Press, 2014). Canonical text. https://atlas.cid.harvard.edu (online tool).
- Hidalgo et al., "The product space conditions the development of nations" (*Science*, 2007).
- Hidalgo, *Why Information Grows: The Evolution of Order, from Atoms to Economies* (Basic Books, 2015). The philosophical framing.
- Hidalgo, "Economic complexity: from useless to keystone" (*Nature Physics*, 2018, perspective).
- OEC (Observatory of Economic Complexity), https://oec.world. Live data.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/entities/cesar-hidalgo.md`.

## Output

```
findings.md
  ## ECI / Product Space formalism
  ## Historical validation (≥20 polities 1962–2023)
  ## Pre-1962 ECI proxies proposal
  ## Product Space evolution: era shifts
  ## can_produce_next predicate (pseudocode)
  ## LM product candidates (≥5)
  ## Source index
```

Keep under ~2500 words.
