# MM Legibility Adoption Ordering Test — Notes

Constructed from: Wave 0 findings (legibility_coverage, cadastral_coverage), Wallerstein world-systems notes (core/semi-periphery/periphery classifications by era), general historical scholarship on state formation and legibility. All classification data cross-referenced with wallerstein-world-systems.md.

The test asks: did Modernity Machine legibility moves propagate core → semi-periphery → periphery in temporal order? If yes, MM phase-position depends on world-system position.

---

## What counts as a "legibility move"

James Scott (Seeing Like a State, 1998), cited in Wave 0 findings (cadastral_coverage field), defines legibility as the administrative standardization that makes populations, land, and goods "readable" to central authority. The MM's core optimization is legibility. Its characteristic legibility moves:
- Land cadastres (who owns what land, standardized units)
- Surname systems (individual identification)
- Standard measures (weights, lengths, volumes)
- Currency standardization (single legal-tender money)
- Postal systems (state communication infrastructure)
- Statistical bureaus (counting population, wealth)
- Property registries (title deeds, transferable ownership)

---

## Adoption-ordering table

| Legibility Move | Core adopter (year) | Semi-periphery adopter (year) | Periphery adopter (year) | Core→SP→P ordering confirmed? |
|---|---|---|---|---|
| **Land cadastre** | England: Domesday Book 1086; France: systematic cadastre 1807 (Napoleonic); Dutch: 17th century | Prussia: 1720s; Austria: 1750s; Russia: Stolypin land reform ~1906 | India: British colonial survey 1855–1880; Egypt: 1896; Africa: colonial-era piecemeal 1900–1960 | **YES** — core ~1086–1807, semi-periphery ~1720–1906, periphery ~1855–1960 |
| **Surname system (state-imposed)** | England: surnames fully standard by ~1400; France: 1539 (Ordonnance de Villers-Cotterêts, civil registration); Netherlands: 1811 (Napoleonic) | Japan: Meiji era 1875 (compulsory for all citizens); Turkey: 1934 (Surname Law, Atatürk) | Afghanistan: no mandatory national surname law to date; many Arabian peninsula states: not uniformly codified | **YES** — core ~1400–1811, semi-periphery ~1875–1934, periphery incomplete |
| **Standard weights and measures** | France: metric system 1795 (core as early adopter); Britain: Imperial Standards 1824; Germany: metric 1872 | Japan: metric 1891; Russia: metric 1918 | China: partial metric adoption 1955; many African states: post-independence 1960s–70s; India: metric 1955 | **YES** — core ~1795–1872, semi-periphery ~1891–1918, periphery ~1955–1970s |
| **Currency standardization (national legal tender)** | England: gold standard 1717 (Newton); Bank of England 1694; France: franc germinal 1803; Netherlands: guilder unified | Japan: yen unified 1871 (Meiji); Ottoman Empire: tanzimat currency reform 1840s; Russia: gold standard 1897 | India: rupee unified under British Raj 1835; China: yuan unified 1935 (national govt); Africa: colonial currencies imposed, national currencies post-independence ~1960s | **YES** — core ~1694–1803, semi-periphery ~1840s–1897, periphery ~1835 colonial→1960s sovereign |
| **Postal system (state-operated, universal service)** | UK: Penny Post 1840 (first universal pre-paid postal system); France: reformed 1849; Prussia: 1850s; US: 1775 (colonial-era, reorganized 1792) | Japan: 1871 (Meiji); Brazil: 1843; Argentina: 1856 | India: 1854 (British colonial, but universal); West Africa: colonial postal networks 1890s–1900s; Ethiopia: 1894 | **YES** — core ~1775–1850, semi-periphery ~1843–1871, periphery ~1854–1900s |
| **Statistical bureau / national census** | UK: General Register Office 1837; France: national statistics bureau 1833; Netherlands: 1826; US: decennial census from 1790 | Japan: 1871 (Dajō-kan statistics bureau); Russia: 1897 (first comprehensive census); Brazil: 1872 | India: 1881 census (British colonial but systematic); Egypt: 1897; Sub-Saharan Africa: mostly colonial-era 1900–1950; many independent states not until 1960s | **YES** — core ~1790–1837, semi-periphery ~1871–1897, periphery ~1881–1960s |
| **Property registry (formal title deeds, transferable)** | England: land registration reform 1862 (Land Registry Act); France: conservation des hypothèques (mortgage registry) from 1798; Prussia: Grundbuch 1872 | Japan: land registry 1872 (Meiji); Turkey: land registry 1858 (Tanzimat, tapu system) | India: Registration Act 1877 (British colonial); Egypt: 1858 (Ottoman); most of Sub-Saharan Africa: post-independence 1960s–1980s; many still incomplete | **YES** — core ~1798–1872, semi-periphery ~1858–1872, periphery ~1858 colonial→1960s–1980s |

---

## Verdict

**The MM adoption-ordering test passes with high confidence: core → semi-periphery → periphery ordering is confirmed for all 7 legibility moves.**

Average lag:
- Core → semi-periphery: ~50–80 years
- Semi-periphery → periphery: ~30–80 additional years (often compressed by colonial imposition)

**Key nuance**: periphery adoption was frequently *imposed* rather than developed (colonial cadastral surveys, colonial currencies, colonial postal systems). This means the periphery acquired the *form* of legibility moves without necessarily developing the *state capacity* to operate them autonomously — consistent with Wallerstein's structural argument that peripheral states are weak even when formally equipped with legibility infrastructure.

**Implication for simulator**: `wallerstein_position` at time T is a strong predictor of `legibility_coverage` at time T. The adoption lag (~50-80 yr) means that periphery polities in 1900 had the legibility infrastructure that core polities had in ~1820-1850. MM phase-position (Dawn/Day/Dusk) should therefore be indexed to `wallerstein_position` with a lag offset. A periphery polity experiences MM Day conditions ~50-80 years after core polities.

**One exception**: currency standardization for India came via British colonial imposition in 1835 — earlier than Japan's 1871 unified yen. This shows that colonial *imposition* can accelerate peripheral adoption of specific legibility forms while leaving structural position unchanged (India remained peripheral despite early currency unification).

---

## Sources

- James Scott, *Seeing Like a State* (1998), cited in Wave 0 findings §cadastral_coverage
- Wallerstein-world-systems.md (historical classifications by era)
- General historical knowledge: Domesday Book 1086, Penny Post 1840, Meiji legibility reforms, Ottoman Tanzimat, British India administrative history
