# Notes — Bettencourt, Science 2013

**Full citation**: Bettencourt, L.M.A. (2013). The Origins of Scaling in Cities. *Science*, 340(6139), 1438–1441.  
**DOI**: 10.1126/science.1235823  
**Read by**: agent directly via pdftotext on downloaded PDF (colorado.edu socialreactors mirror), 2026-05-23

---

## Central claim

"Here, I show how all cities may evolve according to a small set of basic principles that operate locally."

The 2013 paper provides the **first-principles theoretical derivation** of the scaling exponents reported empirically in Bettencourt et al. 2007. The 2007 paper was descriptive/empirical; 2013 is theoretical.

---

## The four principles (formal derivation)

The model begins with a city of circumscribing land area A and population N. Social interactions between people are local, occur over an interaction area a₀, and have strength gk.

**Principle 1: Mixing population**  
The city develops so citizens can explore it fully given available resources. Formalized as an "entry condition": minimum resources accessible to each urbanite, Ymin/N ~ GN/A, must match the cost of reaching anywhere in the city.

**Principle 2: Incremental network growth**  
Infrastructure networks develop gradually to connect people as they join → decentralized networks. Average distance between individuals d = n^(-1/2) = (A/N)^(1/2) equals average infrastructure network length per capita.

**Principle 3: Human effort is bounded**  
G ≡ (social output per interaction) × (area per capita) is, on average, **independent of N**: dG/dN = 0. This is confirmed empirically (GDP × road volume, both per capita, is scale-invariant across 313 US MSAs, R² = 0.003 for regression of G on N).

**Principle 4: Socioeconomic outputs proportional to local social interactions**  
Y = G · N² / Aₙ, where Aₙ is total infrastructure network area. Cities are concentrations not just of people, but of social interactions.

---

## Derived scaling relations (key equations)

With D=2 dimensions, H=1 (fractal dimension of travel paths), the model gives δ = 1/6:

| Urban scaling relation | Formula | Predicted exponent (D=2, H=1) | Observed range |
|---|---|---|---|
| Land area | A = a · N^α | α = 2/3 ≈ 0.667 | [0.56, 1.04] |
| Network volume | Aₙ = A₀ · N^ν | ν = 5/6 ≈ 0.833 | [0.74, 0.92] |
| Network length | Lₙ = L₀ · N^λ | λ = 2/3 ≈ 0.667 | [0.55, 0.78] |
| Interactions per capita | Iᵢ = I₀ · N^δ | **δ = 1/6 ≈ 0.167** | [0.00, 0.25] |
| Socioeconomic rates | Y = Y₀ · N^β | **β = 7/6 ≈ 1.167** | [1.01, 1.33] |
| Network power dissipation | W = W₀ · N^ω | ω = 7/6 ≈ 1.167 | [1.05, 1.17] |
| Average land rents | P_L = P₀ · N^δ_L | δ_L = 1/2 = 0.500 | [0.46, 0.52] |

**Key insight**: All exponents are functions of a single parameter δ = 1/6 (the "agglomeration increment"). The exponents are not independent empirical values — they are all derived from one underlying quantity.

**Infrastructure confirmation**: Road volume exponent = 0.849 ± 0.038 [95% CI, R² = 0.65] from 415 US MSAs 2006. Theory predicts 5/6 ≈ 0.833.  
**Socioeconomic confirmation**: Gross metropolitan product exponent = 1.126 ± 0.023 [95% CI, R² = 0.96] from 363 US MSAs 2006. Theory predicts 7/6 ≈ 1.167.

---

## Key mechanism verbatim

"The average number of local interactions per person is given by the product of the volume spanned by their movement, a₀ℓ, times the population density n = N/A, where ℓ is the typical length traveled by people, goods, and information. The total average social output of a city can be obtained by multiplying the total number of interactions by the average outcome per interaction, g, leading to Y = G · N²/A, with the parameter G ≡ ga₀ℓ measuring the product of average social output times area, both per capita."

---

## Implications for the Prime Radiant

1. **The δ = 1/6 parameter is the single load-bearing primitive.** All observable scaling differences between eras / city-types could be expressed as differences in δ. A Liveness Machine city might have δ → 0 (linear scaling throughout — no agglomeration bonus but also no agglomeration "bads").

2. **Conservation law on G**: The invariance of G (social output × area per capita) is a conservation law that the simulator's predicate can test. If a city claims high productivity AND small area without a compensating reduction in infrastructure, G is violated.

3. **Pre-modern applicability**: The derivation uses only population, area, and network geometry — no assumptions about capitalism, nation-states, or modern institutions. The four principles are generic to any human settlement where people move and interact. This is the theoretical foundation supporting Ortman et al.'s empirical pre-Columbian result.

4. **β = 7/6 as canonical "socioeconomic" value**: More precise than the oft-cited 1.15. The 2007 paper reports empirical values clustered around 1.1–1.34; the theoretical prediction is 7/6 = 1.167. Use 7/6 as the canonical reference and note empirical scatter around it.

5. **Infrastructure exponent**: ν = 5/6 for network *volume*; λ = 2/3 for network *length*. The 2007 paper's "β ≈ 0.85" corresponds to ν = 5/6. Road *surface* fits β = 0.83 ± 0.09 in German cities (Table 1, 2007 paper) — consistent with both λ and ν estimates.
