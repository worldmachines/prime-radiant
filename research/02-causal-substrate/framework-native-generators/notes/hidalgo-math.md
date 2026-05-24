# Hidalgo Product-Space: Mathematical Details for Machine-Space Lift
Source: Hidalgo & Klinger & Hausmann & Barabási (Science 2007); Hidalgo & Hausmann (PNAS 2009); Hidalgo "Why Information Grows" (2015); follow-on literature.

---

## 1. φ Formula: Exact Definition and Why Minimum

**Formula:**
```
φ(i,j) = min{ P(RCA_c,i ≥ 1 | RCA_c,j ≥ 1),  P(RCA_c,j ≥ 1 | RCA_c,i ≥ 1) }
```
where RCA_c,p = [x(c,p)/Σ_p x(c,p)] / [Σ_c x(c,p) / Σ_{c,p} x(c,p)].

In matrix notation: `φ(i,j) = min{ (MᵀM)_{ij}/k_{j,0}, (MᵀM)_{ij}/k_{i,0} }`, where M is the binary country-product matrix and k_{p,0} is product ubiquity (count of countries exporting it).

**Why minimum, not average or geometric mean:** A ubiquitous product (exported by 90 countries) will have high conditional probabilities with almost any product simply because so many countries export it. The minimum corrects for this asymmetric ubiquity bias. If product i is rare and product j is common, P(j|i) ≈ 1.0 but P(i|j) ≈ 0.05; the minimum captures the binding constraint — that the rare capability is the hard one to acquire. The minimum is the most conservative test of genuine co-occurrence: *both* conditional probabilities must be high for φ to be high. This is the same logic as the "weakest-link" in capability bundling: you need all required capabilities, not just the average.

---

## 2. ω Formula: Exact + Edge Cases

**Formula:**
```
ω(c, p) = Σ_i x_{c,i} · φ(i, p)  /  Σ_i φ(i, p)
```
where x_{c,i} = 1 if country c currently exports product i with RCA ≥ 1, else 0. Equivalently: `ω = (D⁻¹ M Φ)_{c,p}`, the density = weighted fraction of the p-neighbourhood already occupied by c.

**Edge cases:**
- **φ_sum ≈ 0**: Product p has near-zero proximity to everything — it is an isolated node in the product graph. ω is undefined (0/0); in practice p is excluded from density ranking or assigned ω = 0. This is the "peripheral singleton" problem: products with no known co-occurrence partners cannot be reached via density.
- **c has zero exports (RCA = 0 for all p)**: numerator = 0, ω = 0 for all products. Cold-start case — see §6.
- **c already exports p** (x_{c,p}=1): ω is high by construction because φ(p,p) = 1; this is not a prediction problem but a self-confirmation artifact.

---

## 3. Generalizability: What Hidalgo Says + Inferences

Hidalgo's 2007 Science paper and 2009 PNAS paper are framed entirely around international trade (SITC-4 product codes, ~774 products). The framework is not explicitly extended to non-trade domains in those papers. However:

**What Hidalgo says explicitly:**
- "Why Information Grows" (2015) frames the entire theory in terms of capabilities, not products. Products are just the observable proxy for an underlying capability bundle. The book argues that the product-space structure is downstream of a capability-space structure: products are adjacent because they draw on overlapping capability sets.
- The 2025 "Across Time and (Product) Space" paper (arXiv:2508.21616) explicitly proposes that "an analogy could easily be drawn to networks such as the Research Space…or social networks connecting individuals," and that the model is "broadly generalizable" to research foci, hobbies, and other activities.

**What can be inferred:**
- The mechanism is domain-agnostic: any bipartite agent–activity matrix where M_{cp} = 1 if agent c performs activity p at some threshold level admits the same φ/ω construction.
- Researchers have already applied the framework to: patents (technology space), scientific publications (research space), occupations (labour space), cities and industries. The mathematical procedure is identical — only the empirical matrix M changes.
- The key assumption that must hold for transfer to Machine Cards: **co-occurrence of capabilities across agents (polities/eras) is a valid proxy for underlying shared capability requirements**. This is sound if machines from the same era cluster because they share tacit knowledge inputs, which is precisely what the Prime Radiant hypothesis asserts.
- The main limitation for temporal/cross-era generalization: the original φ matrix is computed over a *synchronic* cross-section of countries. For machine-space across eras, we need a *diachronic* analogue — either φ computed over historical polities across time, or derived from co-occurrence in intellectual/material genealogies rather than trade data. The 2025 paper directly addresses this with temporal extensions.

---

## 4. Personbyte / Firmbyte as Machine Card Analogues

Hidalgo introduces two quantization units in "Why Information Grows":

**Personbyte**: the maximum knowledge-and-knowhow carrying capacity of a single human nervous system. An individual can only hold so many capabilities; beyond this limit, knowledge must be distributed.

**Firmbyte**: the analogous limit for an organization. A firm bundles multiple personbytes into a coordinated unit; but firms too have capacity limits, forcing knowledge to be distributed across networks of firms.

**Mapping to Machine Cards:**
A Machine Card in Prime Radiant encodes the capability bundle required to instantiate a specific machine (printing press, insurance contract, joint-stock company). Each card is approximately a **firmbyte** in Hidalgo's vocabulary: the minimal organizational unit that crystallizes a specific chunk of civilizational knowhow. The firmbyte concept explains *why* machines have discrete boundaries — they correspond to the knowledge-quantization grain of their era.

The adjacency structure of the product space is, at bottom, a map of **capability overlap between firmbytes**. Two machines are adjacent if their firmbytes share significant tacit-knowledge subsets. The φ formula operationalizes this: high φ(M1, M2) = high probability that the capability set enabling M1 also enables M2.

This makes the lift from product-space to machine-space conceptually clean: Machine Cards are firmbytes, φ measures capability-set overlap, and ω measures how many of a target machine's required capabilities are already present in the current civilizational substrate.

The Modernity→Divergence→Liveness era transitions correspond to wholesale firmbyte topology shifts: new capability categories (electricity, algorithmic reasoning) appear that have no high-φ connections to the prior era's machines, explaining why transitions involve disruption rather than smooth adjacency walks.

---

## 5. Matrix Properties: Sparsity, Symmetry, Threshold

**Symmetry:** φ is symmetric by construction — min(a, b) = min(b, a). The product-space adjacency graph is undirected.

**Sparsity:** In the original 2007 paper, the authors apply a threshold of φ ≥ 0.55 to draw edges for visualization, producing a network that is visibly sparse (~5–10% of all possible product pairs). The full unthresholded matrix is dense (all pairs have some non-zero φ), but operationally only high-φ pairs are treated as "adjacent." Most literature uses thresholds in the 0.4–0.65 range depending on corpus.

**Self-similarity:** φ(p, p) = 1 by definition (every country exporting p exports p).

**For machine-space:** expect a sparser matrix than trade products because machines are more heterogeneous than SITC codes. A threshold of ~0.3–0.4 may be needed to get non-trivial neighbourhoods, especially for cross-era machine pairs.

---

## 6. Cold-Start Problem: Hidalgo's Approach + Cross-Era Implications

**Hidalgo's handling:** The product-space framework has no explicit cold-start solution for polities with zero or near-zero exports. In practice:
- New or undiversified countries simply have ω ≈ 0 for most products — they are located in the periphery with no density gradient to climb.
- The 2025 capability-centric paper explicitly avoids excluding low-export countries (including zero-trade-flow countries) to "prevent artificially altering the distribution of country exports." Zero entries are preserved — they are informative about absence of capability.
- For industrial policy use, UNCTAD methodology imputes initial positions from geographic or structural neighbours rather than leaving ω undefined.

**Cross-era cold-start (Prime Radiant-specific):**
When seeding into a new era (e.g., Liveness/Dawn) where no Machine Cards yet exist, ω cannot be computed directly. Two viable approaches:
1. **Seed from structural analogues**: find Liveness-era machines with the highest φ to the most advanced Divergence-era machines. This requires a cross-era φ matrix computed over historical co-occurrence or capability genealogy rather than contemporaneous trade data.
2. **Use ECI-style reflections**: the method-of-reflections (PNAS 2009) bootstraps complexity from diversity and ubiquity alone, without needing per-polity density. Apply analogously to count how many machine families a candidate machine belongs to across known eras.

The cold-start is the sharpest challenge for the lift to `machine_adjacent_candidates(seed, target_era, θ)`: if target_era = Dawn and no Dawn machines are in the corpus, φ_sum for all candidate machines = 0. This means the predicate must fall back to capability-genealogy proximity (shared `motor`, `regime`, or `pace_layer` fields in the card schema) rather than empirical co-occurrence.

---

## 7. Failure Modes / Critiques

**Confound with diversification level:** Density ω is strongly correlated with overall diversification k_{c,0}. Studies show diversification + ubiquity together explain ~93% of density's variance, raising the question of whether density adds signal beyond "this country already makes many things." More diversified countries have high density for almost everything — density conflates genuine relatedness with mere portfolio breadth.

**Peripheral trap:** Countries (and by analogy, eras/polities) that start in the periphery of the product space face a structural cold-start: the peripheral region is sparsely connected, so ω is low everywhere, and there is no nearby density peak to climb toward. The framework predicts stagnation but offers no mechanism to escape it — a major critique for development policy.

**Temporal incommensurability:** The ECI and density values are relative measures re-normalized each year. They cannot be compared across time periods without additional anchoring — a critical failure for any cross-era Prime Radiant application.

**Relatedness alone is insufficient:** The 2021 Research Policy special issue (reviewed in Hidalgo-adjacent literature) concludes that "relatedness provides indications about direction and speed of path-dependent processes but is insufficient to evaluate these processes' economic value." High density predicts that a polity *can* move toward a product but not that it *should* — value, demand, and institutional fit are orthogonal.

**Individual country noise:** Non-parametric tests show that while the product-space idea holds in aggregate, individual countries fit the density-prediction model poorly — some countries develop products with low density while others fail to develop high-density products. The framework is a population-level tendency, not a deterministic law.

**Tacit knowledge opacity:** The framework operates at the "phenotypic" level (observable exports) without access to the "genotypic" capability layer. High φ tells you two products co-occur; it does not tell you *which* shared capabilities drive that co-occurrence. This limits the interpretability of the adjacency predicate for machine-space reasoning where understanding *why* two machines are adjacent matters for narrative generation.
