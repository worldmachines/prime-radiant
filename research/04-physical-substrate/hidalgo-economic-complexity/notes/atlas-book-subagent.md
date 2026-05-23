# Atlas of Economic Complexity — Notes
**Source**: Hausmann, Hidalgo et al., *The Atlas of Economic Complexity: Mapping Paths to Prosperity* (MIT Press, 2014 / original 2011 edition). Supplemented by the foundational PNAS 2009 paper ("Building Blocks of Economic Complexity") and the 2007 Science paper ("Product Space Conditions the Development of Nations").

---

## 1. ECI Formula — Method of Reflections

### The Mcp Matrix
The entire apparatus begins with a binary adjacency matrix **M** where:

> **Mcp = 1** if country *c* is a significant exporter of product *p* (i.e., RCA ≥ 1), and **0** otherwise.

This is a bipartite country–product network. Each row represents a country; each column a product.

### Initial Conditions (Degree Measures)
- **kc,0** = diversity = number of products exported by country *c* with RCA ≥ 1  
  (i.e., the row sum: kc,0 = Σp Mcp)
- **kp,0** = ubiquity = number of countries that export product *p* with RCA ≥ 1  
  (i.e., the column sum: kp,0 = Σc Mcp)

### The Iterative Procedure (Method of Reflections)
For iterations n = 1, 2, 3, …:

> **kc,n = (1/kc,0) × Σp Mcp × kp,n−1**

> **kp,n = (1/kp,0) × Σc Mcp × kc,n−1**

At each step, a country's complexity measure is updated as the average (ubiquity-normalized) complexity of its products, and each product's complexity is updated as the average (diversity-normalized) complexity of its exporters. Because of the cross-referencing symmetry of the bipartite network, the two sequences alternate: country updates use the previous product values and vice versa.

**Convergence**: The process converges after a few iterations. The fixed-point captures "the largest amount of variance in the system."

### ECI as Eigenvector
The Method of Reflections is mathematically equivalent to finding eigenvectors of the matrix:

> **M̃ = D⁻¹ · M · U⁻¹ · Mᵀ**

where **D** is the diagonal matrix of diversity (kc,0) and **U** is the diagonal matrix of ubiquity (kp,0).

- The **first** eigenvector of M̃ is trivial (proportional to the all-ones vector).
- The **ECI is the eigenvector associated with the second largest eigenvalue** of M̃, normalized to zero mean and unit standard deviation.
- Equivalently (per Mealy et al. 2019), the ECI is the Fiedler eigenvector — a spectral clustering / two-dimensional embedding of the bipartite network.
- The **Product Complexity Index (PCI)** is defined analogously for products (second eigenvector of M̃ᵀ = U⁻¹ · Mᵀ · D⁻¹ · M).

---

## 2. Product Space — Proximity φ(p,p') and RCA

### RCA (Revealed Comparative Advantage) — Balassa Formula
> **RCA(c,p) = [x(c,p) / Σp x(c,p)] / [Σc x(c,p) / Σc Σp x(c,p)]**

This is country *c*'s share of product *p* in its total exports, divided by product *p*'s share in world exports. **RCA ≥ 1** means the country exports that product at least as intensively as the world average — it is counted as having a revealed comparative advantage.

### Proximity Formula
The proximity between two products *p* and *p'* is:

> **φ(p,p') = min [ P(RCA_p ≥ 1 | RCA_p' ≥ 1), P(RCA_p' ≥ 1 | RCA_p ≥ 1) ]**

That is, the minimum of the two pairwise conditional probabilities that a country exports one product given it exports the other. Taking the minimum (rather than the average) corrects for the bias introduced by products that are exported by very few countries: a country exporting both a rare product and a common one would appear highly "close," but the rare product's exporters nearly always export the common one too. The minimum penalizes this asymmetry.

### Product Space Visualization
- The full network contains ~775 product categories (HS or SITC classification depending on edition).
- A visualization threshold of **φ ≥ 0.55** is used for the primary product space maps; simulations sometimes use **φ ≥ 0.65**.
- The product space has a dense, highly connected **core** (machinery, electronics, chemicals) and a sparse **periphery** (agricultural commodities, raw materials). Countries in the periphery face more difficulty diversifying because nearby products are few and far.

---

## 3. Density Formula

Density measures how "surrounded" an unoccupied product *p* is by a country *c*'s current export basket — i.e., how reachable it is given current capabilities:

> **ω(c,p) = Σi xi · φ(i,p) / Σi φ(i,p)**

where the sum runs over all products *i*, and **xi = 1** if country *c* currently exports product *i* with RCA ≥ 1 (and 0 otherwise). This is a weighted average of proximity values, with weight 1 for occupied neighbors and weight 0 for unoccupied ones.

A high density value for product *p* in country *c* means that many of the country's current exports are close to *p* in the product space — implying the country likely already possesses the underlying capabilities needed to produce *p*.

### Predictive Power
In the 2007 Science paper (Hidalgo, Klinger, Hausmann, Barabási), empirical analysis showed:
- For **79% of products**, the density was higher for countries that subsequently transitioned into producing that product versus those that did not.
- There is a monotonic relationship between proximity to the nearest existing export (with RCA ≥ 1) and the probability of transitioning into the new product.
- No single canonical "threshold θ" is specified in the Atlas; density is used as a continuous predictor of transition probability rather than a binary threshold.

---

## 4. Country Path-Dependency Examples

The Atlas and related papers illustrate that structural transformation is highly path-dependent — countries move toward products close to what they already produce.

### South Korea
The canonical case. In 1970, over 40% of South Korea's exports were labor-intensive goods: **wigs, textiles, and garments** (all products in the peripheral, low-complexity cluster). By the 1980s, Korea had moved to **steel and shipbuilding** (proximity: shared metalworking/engineering capabilities). By the 1990s, it had jumped to **electronics and semiconductors** (the dense core). Korea's ECI rose from negative values in the 1960s to approximately **+1.54** by 2021, one of the highest in the world. Each step was to a proximate, higher-PCI cluster.

### Pakistan vs. Malaysia (PNAS 2009 comparison)
Both exported roughly **104 products** in 2000 by count (equal kc,0 = diversity). However:
- Malaysia: kc,1 ≈ **18** (its products were exported by few other countries — low ubiquity, high complexity)
- Pakistan: kc,1 ≈ **27.5** (its products were more ubiquitous — lower complexity)

This illustrates that raw diversity is misleading; the *kind* of products matters. Malaysia's position near the machine/electronics core was fundamentally different from Pakistan's position in textiles.

### General Pattern (East Asia)
East Asian industrializers (South Korea, Taiwan, Japan) developed RCA in **garments → electronics → machinery clusters** — all adjacent in the product space. Sub-Saharan African economies, by contrast, are concentrated in agricultural and extractive periphery products with sparse proximity to the core, making diversification structurally harder.

---

## 5. Historical Data — Pre-1962

The Atlas and the underlying Harvard Growth Lab datasets use **UN COMTRADE** and IMF trade statistics, which begin in earnest around **1962–1964**. The book explicitly analyzes 1964–2008 for its growth regressions and presents product space snapshots from the 1960s onward. There is **no discussion of pre-1962 historical trade data** in the Atlas. The "42 years of trade data" referenced in the 2009 PNAS paper spans approximately 1963–2005. No medieval, early modern, or pre-WWII data is incorporated or discussed.

---

## 6. ECI and Growth — Regression Results

The Atlas presents a cross-country panel regression of GDP per capita growth over **10-year periods** on ECI (controlling for initial income and changes in natural resource income per capita):

**Key findings (Table 3.1.1, Column 2, based on 1978–2008 data):**
- **ECI coefficient: ~0.044** (statistically significant, p < 0.01)
- **Interaction term [ECI × log(GDP per capita)]: ~−0.0037** (p < 0.01) — indicating that the growth benefit of complexity is larger for poorer countries
- **R² ≈ 0.434** with ECI included vs. **R² ≈ 0.285** without — a gain of roughly **15 percentage points**
- The increase in R² attributable to ECI alone is "more than a third of the variance explained by the whole equation"

**Headline policy finding**: An increase of **one standard deviation in ECI** is associated with an acceleration of a country's long-term growth rate of approximately **1.6 percentage points per year** over the subsequent decade.

**With the Complexity Outlook Index (COI)** (which measures how close a country is to complex products it doesn't yet export): Including both ECI and COI in the regression explains roughly **half the variance** of 10-year per capita growth across 100+ countries over three decades, with ECI + COI jointly adding **21 percentage points** to R².

**Forecast period in the book**: The 2011/2014 editions used 1998–2008 ECI values to forecast growth trajectories for **2008–2020**.

---

## Summary Notes for Prime Radiant Schema

| Concept | Formula / Value | Relevance to Machine Cards |
|---|---|---|
| RCA threshold | RCA ≥ 1 | Binary capability signal: country "has" a product |
| Mcp matrix | Binary, row=country col=product | Bipartite capability-product network |
| kc,0 (diversity) | Row sums of Mcp | Country's total capability count |
| kp,0 (ubiquity) | Column sums of Mcp | Product's rarity/exclusivity |
| ECI | 2nd eigenvector of M̃ | Scalar complexity score per country |
| Proximity φ | min[P(p|p'), P(p'|p)] | Edge weight in product space graph |
| Density ω | Σ xi·φ(i,p) / Σ φ(i,p) | "Reachability" of next product |
| ECI→growth | +1.6%/yr per σ | Empirical grounding for complexity driving trajectories |
| Data range | ~1962–2008 (primary) | No pre-modern data; simulator needs synthetic extension |

The Atlas provides no pre-1962 historical data. For Prime Radiant's pre-modern machine cards (Venice 1500, Northern Italy 1500–1600), the proximity and density framework must be adapted conceptually — the bipartite structure (place × technique/trade-good) is preserved, but RCA proxies must be hand-curated rather than computed from trade statistics.
