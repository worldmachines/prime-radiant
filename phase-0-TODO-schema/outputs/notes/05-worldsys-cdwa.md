# Notes — research/05-world-systems/chase-dunn-wallerstein-arrighi/findings.md

## Source

- Wave 4 brief: `05-world-systems/chase-dunn-wallerstein-arrighi`
- Status: DONE (2026-05-23)
- Composed from sub-subagent notes: `arrighi-ltc.md`, `wallerstein-world-systems.md`, `american-subsystem-genealogy.md`, `mm-adoption-ordering.md`, `arrighi-beijing.md`
- Primary works (web-synthesised): Arrighi *The Long Twentieth Century* (1994/2010); Arrighi *Adam Smith in Beijing* (2007); Wallerstein *World-Systems Analysis: An Introduction* (2004); Chase-Dunn & Babones quantitative operationalisation
- All sub-subagent material tagged `[FROM-WEB]` — derived from reviews, summaries, NLR, irows.ucr.edu, etc., not direct book access

## Entities the schema must represent

- **Polity / state-place** carrying a `wallerstein_position` (core / semi_periphery / periphery), evaluated per-capita not by aggregate
- **Systemic Cycle of Accumulation (SCA)** — an entity that spans ~150–200 yr, with hegemon, material-expansion phase (M→C→M'), financial-expansion phase (M→M'), signal crisis, terminal crisis. Four canonical SCAs: Genoese-Iberian, Dutch, British, American. Venice = `pre_SCA` predecessor.
- **Hegemon Machine** — a polity-instance that holds an SCA. Has phase lifecycle Day (material) → Dusk (financial expansion / "belle époque" / "sign of autumn") → terminal crisis.
- **Zombie Hegemon** — Arrighi's "domination without hegemony" mode; military supremacy without systemic authority. US post-2008. Source of `zombie_dependency` cross-era coupling kind. `zombie_persistence_index ~0.80` 2026.
- **Kondratiev wave (K-wave, ~50 yr)** nested inside longer "logistics" (~150–300 yr) — own entity with A/B phase
- **Lead sector** per K-wave (textiles, railways/steel, electrical/chemical, oil/auto, ICT/biotech)
- **Anti-market hub** (Braudel) bound 1:1 to dominant SCA: Champagne → Venice → Genoese (Piacenza) → Antwerp → Amsterdam → London → Wall Street → Digital
- **Legibility-move Machine sub-class** (cadastre, surname, weights+measures, currency, postal, census, property registry) — propagates core → semi-periphery → periphery with 50–80 yr lag
- **Inheritance / lineage links** across hegemonic generations (Venice constitutional → Harrington → US founders; Dutch Wisselbank → BoE → BUS)

## Relations the schema must encode

- `wallerstein_position(polity, year)` — time-varying, geopolitically contingent (Moscow Alpha→Sufficiency 2022 = position lost)
- `sca_phase(hegemon, year) -> {material_expansion, financial_expansion, signal_crisis, terminal_crisis}`
- `kondratiev_phase(year) -> {K_A, K_B}` aligned to global system, with lead_sector attribute
- `appropriates_surplus_from(core, semi_periphery)`, `appropriates_surplus_from(core, periphery)`, `appropriates_surplus_from(semi_periphery, periphery)` — Wallerstein "double role" of SP
- **Hegemonic succession** (Genoese → Dutch → British → American → ?) — predecessor/successor link with named crisis hand-off dates
- **Institutional inheritance** (`inherits_from`) across hegemons — Venice constitutional design → US bicameralism; Dutch finance → BoE → BUS; Coke's Institutes → US Bill of Rights
- **Hub-SCA binding** (1:1, each Braudel hub IS the spatial instantiation of its dominant SCA)
- **Adoption-ordering lag**: `adopted_at(legibility_move, polity, year)` with empirically measurable core→SP→P lag of 50–80 yr each step
- **Cross-era couplings**: SCA terminal crisis (MM-substrate event) ↔ Perez TEP turning point ↔ Turchin PSI peak ↔ Wave 0 fiat_progress collapse — "triple alignment"
- `zombie_dependency` coupling kind — Arrighi zombie hegemony is the canonical exemplar (US 2026 still anchors dollar-as-reserve while losing systemic authority)

## Attributes / state variables

- `wallerstein_position: enum {core, semi_periphery, periphery}` (canonical spelling, confirmed in Braudel hub table)
- `wallerstein_position_sector_flag: str` — `[EXTRAP]` per-sector qualifier (China 2026: `"core_in_EVs_renewables"` while semi-peripheral overall)
- `kondratiev_phase: enum {K_A, K_B}`
- `kondratiev_wave: enum {K1, K2, K3, K4, K5}`
- `sca_phase: enum {material_expansion, financial_expansion, signal_crisis, terminal_crisis}`
- `signal_crisis_year`, `terminal_crisis_year` — named anchor years per hegemon
- `zombie_persistence_index: float [0,1]` (Wave 0 var, ~0.80 for US 2026)
- `legibility_coverage: float [0,1]` — biased by `wallerstein_position` with 50–80 yr lag
- `mm_byproduct_load: enum {low, moderate, high, critical}` — Wave 0
- `fiat_progress_credibility: float [0,1]` — global, stays low under multipolar DM
- `push_fragmentation_count: int` — DM, rises under multipolar
- `pluralism_index: float (bits)` — DM
- `capture_resistance_index: float [0,1]` — LM signal
- GNI-per-capita relative to world mean — quant operationalisation: semi-periphery = 0.33–3× world average
- FX-to-trade ratio — financialisation marker (US 1979 >11×; 1984 ~20×)

## Vocabularies / enums

- `wallerstein_position`: `core | semi_periphery | periphery` (NOT `semi-periphery` — underscore canonical)
- `sca_phase`: `material_expansion | financial_expansion | signal_crisis | terminal_crisis`
- `hegemon_id`: `genoese_iberian | dutch | british | american | (china?) | (none — world_market_society?)`
- Venice tagged separately as `pre_SCA` (state-embedded capital, failed to generalise — not in the SCA enum proper)
- `kondratiev_phase`: `K_A | K_B`; `kondratiev_wave`: `K1..K5`
- K-wave lead sectors: `textiles_steam | railways_steel | electrical_chemical_food | oil_auto_mass_consumption | ICT_biotech`
- `legibility_move_type`: `land_cadastre | surname_system | weights_measures | currency_standardisation | postal_system | statistical_bureau | property_registry`
- Hegemonic regime mode: `hegemonic | zombie | world_market_society | endless_chaos` — three scenarios for post-American configuration

## Constraints

- **`wallerstein_position` is time-varying and relational** — not an intrinsic polity property. Must support per-year reclassification (Moscow's collapse, Beijing's rise).
- **Per-capita evaluation** — China & India by GNI per capita, not aggregate GDP
- **Sector qualifier** — single enum value insufficient: China 2026 simultaneously semi-peripheral overall AND core in EVs/renewables/AI. Need either composite field or per-sector projection.
- **SCA timeline anchors** are CANON dates (e.g. Dutch signal crisis ~1740; British signal crisis ~1873; American signal crisis 1968–1973; American terminal crisis 2001–2008+ "ongoing terminal zone"). Schema dates beyond 2026 are `[EXTRAP]`.
- **Hub-SCA 1:1 binding** must be enforced: each Braudel anti-market hub IS the spatial instantiation of exactly one dominant SCA.
- **Adoption-ordering lag**: 50–80 yr core→SP, 30–80 yr SP→P; colonial imposition can accelerate formal adoption without changing position (India's colonial postal+cadastral predates Japan's voluntary Meiji adoption).
- **Cross-era cycle alignment**: K-wave phase, SCA phase, Perez TEP phase, Turchin PSI phase must be co-evaluable for the "triple alignment" mechanism. Schema needs a shared timebase aligned per year.

## Tensions / deferred decisions

- **Serial hegemony assumption may break in DM**: Arrighi's four-SCA framework assumes one dominant centre per cycle. DM Day = no clear successor (world market society scenario, scenario A). Schema must allow `hegemon_id = null` or `hegemon_id = distributed` for post-2008.
- **Venice = `pre_SCA` vs. first SCA**: Arrighi's typology codes Venice as predecessor (state-embedded capital that failed to generalise), Genoese as first true SCA. Schema must distinguish `pre_SCA` from regular SCAs.
- **Wallerstein structural-crisis hypothesis vs. Arrighi successor-hegemon**: Wallerstein says current crisis is structural (no new hegemon possible) — Arrighi (Beijing) says possible East-Asian-centred non-hegemonic configuration. Schema must support both as alternative future trajectories rather than forcing a single resolution.
- **GNI-per-capita threshold is fuzzy** (0.33–3× world average) — boundary cases (Turkey, Mexico) may oscillate; tolerance band needed.
- **Lead sector per K-wave bleeds into Perez TEP** — risk of double-encoding the same fact. Need disambiguation: K-wave lead sector vs. Perez paradigm vs. Smil energy substrate.
- **`zombie_persistence_index` vs. `zombie_dependency` coupling kind** — Wave 0 has the state variable; CDWA names the coupling kind. Need clarity on whether `zombie_dependency` is a typed `Coupling.kind` value (cross-era) or a derived label from the state variable.

## Direct quotes worth preserving

> "In Venice the state was all." — Arrighi on state-embedded capital; Venice as failed SCA prototype. (notes/arrighi-ltc.md §7)

> Signal crisis = "capital withdraws from production into finance; hegemon still stands but begins apparent 'belle époque'." Terminal crisis = "systemic war reshuffles creditor-debtor positions and installs a new center." (arrighi-ltc.md)

> "Domination without hegemony" — Arrighi's diagnostic of US 2001+ (Iraq War demonstrates military supremacy cannot translate to political order).

> "Bottom 90% advanced steadily; top 1% lost ground relatively." — Arrighi on US K4 A-phase golden age 1945–1973 (LTC §5).

> Wallerstein, on the post-1970 conjuncture: a **structural crisis of capitalism itself** — not a hegemonic transition; "age of transition" of ~50 yr with bifurcation (Prigogine metaphor) toward either more egalitarian world order or new hierarchical form without capitalism's specific mechanisms.

> China is NOT likely to become a hegemon in the classical financial-military sense. It is the potential centre of an "East Asian-centred world market society" — a Smithian, non-hegemonic configuration. (Arrighi *Adam Smith in Beijing*, web synthesis §4)

> "The power of flows takes precedence over the flows of power." — Castells (cross-referenced from Sassen/Castells); maps onto Arrighi's financial-expansion phase as the flows-dominant mode of MM Dusk.

> "By 1979, foreign-exchange trading was already >11× the value of global trade; by 1984 nearly 20×." — Arrighi LTC §5; quantitative anchor for US financial expansion / "sign of autumn".
