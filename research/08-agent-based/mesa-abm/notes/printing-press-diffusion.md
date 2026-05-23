# Printing Press Diffusion 1450–1550 — Notes (Historical Ground-Truth)
Sources: 
- Buringh & van Zanden (2009), "Charting the Rise of the West," Journal of Economic History 69(2): 409-445
- Wikipedia, "Global spread of the printing press" (secondary, with verified facts)
- Eisenstein, E.L. (1979), *The Printing Press as an Agent of Change*, Cambridge UP (referenced via secondary)

---

## Key quantitative data

**Production inflection**:
- Pre-1450: manuscripts only; production doubling time ~104 years
- Post-Gutenberg: printed book production doubling time drops to ~43 years
- Price: real book prices in Netherlands fell ~5× between 1460–1550; cost per book ~341× cheaper than scribe labor

**City diffusion timeline** (year each city first got a press):

| Year | Cities |
|------|--------|
| 1452–1457 | Mainz (first), Bamberg |
| 1460–1466 | Strasbourg, Cologne |
| 1467–1469 | Rome, Venice, Subiaco |
| 1470–1471 | Paris, Milan, Naples, Florence, Bologna |
| 1473 | Buda, Kraków |
| 1477 | London |
| 1480–1482 | Leipzig, Vienna, Munich, Augsburg |
| ~1488–1491 | Hamburg, Hagenau, Freiburg |
| By 1481 | Netherlands: 21 cities; Italy: ~40 towns; Germany: ~40 towns |
| By 1500 | 236 European towns had presses; ~20 million books printed |
| 1550s | Geneva alone: 300+ printers/booksellers |

**Geographic pattern**: Radial diffusion from Mainz (Rhine valley) → German cities → Italian city-states → Northern/Western Europe → periphery (Scandinavia, Eastern Europe, Iberia). Venice became the dominant printing center (~30% of Italian printers by 1500).

## Eisenstein's key interpretive claims (via secondary)

1. Print created "typographical fixity" — ideas could propagate without corruption across large distances
2. Transition from "hearing public" to "reading public" — shift in knowledge regime (legibility_coverage proxy)
3. Printing enabled vernacular language standardization (national languages → nation-state formation = MM transition)
4. Protestant Reformation critically dependent on print: Luther's 95 Theses reproduced ~300,000 copies within weeks in 1517

## ABM pseudocode implications

The historical data supports a **threshold-contagion model** (not pure epidemic):
- Cities with existing commercial/scholarly networks adopt faster (Venice, Paris vs. peripheral cities)
- Population size + university presence + merchant network density predict adoption timing
- Geographic proximity to Mainz matters but is NOT sufficient — commercial connectivity matters more (Venice adopted before many closer German cities)
- Once adopted, cities act as secondary diffusion hubs (not just passive recipients)

**Ground-truth validation benchmark**:
- t=0 (1450): 1 city (Mainz)
- t=20 (1470): ~15–20 major cities (Germany + Italy + Paris)
- t=50 (1500): 236 cities
- t=100 (1550): most major European commercial centers covered

A correct Mesa model should reproduce the S-curve shape with inflection around 1470–1480, reaching ~80% of commercially-connected cities by 1500.
