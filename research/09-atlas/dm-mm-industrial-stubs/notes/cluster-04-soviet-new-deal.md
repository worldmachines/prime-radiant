# Cluster 04: Soviet + New Deal + USSR Military-Industrial — Research Notes

## Sources consulted

- [FROM-WEB] Wikipedia: Gosplan — founding 22 Feb 1921, dissolved 1 Apr 1991; structure, material balances, five-year plans
- [FROM-WEB] Wikipedia: Military-Industrial Commission of the Soviet Union — VPK founded 6 Dec 1957; nine ministries listed; ~250 staff
- [FROM-WEB] GlobalSecurity.org: Soviet Military Industry — GDP share (~20% GNP), labor force share (~15%), post-Soviet conversion failure
- [FROM-WEB] GlobalSecurity.org: Soviet Oil Production — peak 12.66 Mbbl/day in 1987; 43% decline 1987–1996; cost-of-extraction squeeze
- [FROM-WEB] Perez / P2P Foundation Wiki: tep4 oil/auto turning point 1929–1943; New Deal as institutional reorganization of the turning point
- [FROM-WEB] Britannica: New Deal — agencies created 1933–1939; SEC, FDIC, SSA, TVA, NLRB; lasting regulatory infrastructure
- [FROM-WEB] R Street / Conference Board / SEC 2026 priorities — ongoing deregulation of New Deal financial regulators
- [FROM-WEB] OilPrice.com / Resilience.org — Soviet peak-oil and collapse analysis
- [FROM-WEB] FasterCapital / Encyclopedia.com — Gosplan organizational hierarchy and material-balance methodology

---

## Machine: Soviet Gosplan (Central Planning Machine, 1921–1991)

**t_emerge**: 1917 (War Communism proto-planning, Bolshevik seizure)
**t_active_start**: 1921-02-22 (formal Sovnarkom decree creating Gosplan)
**t_active_end**: 1991-04-01 (dissolved with the USSR)

**heavy_or_light**: heavy

**phase_in_parent_seeded**: day (industrialization drive 1928–1960s = Day; late Brezhnev stagnation / Gorbachev = Dusk)

**motor**: push — production quotas, control figures, and material balances were pushed down the hierarchy from Politburo through Gosplan to ministries to enterprises; enterprises had no market-price signal to pull against

**optimization_target**: Maximum physical throughput of strategic industrial goods (steel, coal, electricity, grain quotas) as proxy for state power and military parity with the capitalist core; legitimacy derived from fulfillment percentages reported up the hierarchy

**primary_inputs**:
1. Political directives from the Politburo / CPSU Central Committee (telos-setting)
2. Production capacity reports from the Central Statistical Directorate (Goskomstat)
3. State-allocated labor (Nomenklatura assignments + Gulag forced labor in Stalin era)
4. Raw material inventories coordinated with Gossnab (State Supply Committee)
5. State bank (Gosbank) capital accounting for investment allocations

**primary_outputs**:
1. Five-year plans (first: 1928–1932; thirteen total through 1991)
2. Annual "control figures" disaggregated to each ministry and large enterprise
3. Material balance sheets (thousands of commodity-pair balances equating supply and demand in physical units)
4. Collectivized agriculture output targets (grain, livestock)
5. Investment allocation tables directing capital to priority sectors

**representative_couplings**:
- {target_machine: "USSR Military-Industrial Complex (VPK)", kind: "resource_allocation"} — Gosplan set material inputs for all nine defense ministries; defense received priority allocation even at civilian cost
- {target_machine: "Soviet Collectivized Agriculture", kind: "quota_imposition"} — grain procurement targets set by Gosplan, enforced through kolkhoz system
- {target_machine: "Gosbank (State Bank of USSR)", kind: "capital_routing"} — investment rubles released only against Gosplan-sanctioned project lists
- {target_machine: "COMECON (Eastern Bloc Trade Network)", kind: "export_quota"} — Gosplan coordinated production commitments to satellite states
- {target_machine: "Soviet Oil & Gas Ministry", kind: "extraction_quota"} — peak-production targets accelerated extraction; EROI squeeze after 1987 [FROM-WEB]

**wave0_state_variable_signature**:
- legibility_coverage: HIGH (entire economy mapped in physical-unit tables; legibility was the machine's core function)
- cadastral_coverage: HIGH (all enterprises registered and reported to Goskomstat)
- fiat_progress_credibility: HIGH early (1930s–1950s industrialization); COLLAPSING by 1980s (statistical falsification, second economy, Tainter signal: extraction cost of oil = world price by mid-1980s) [FROM-WEB]
- mm_byproduct_load: HIGH (ecological destruction from quota-maximizing without price signals; Aral Sea, industrial pollution)
- excess_complexity_index: EXTREME by late period (thousands of material balances; planning iterations couldn't clear; shadow economy required to fill gaps)
- zombie_persistence_index: LOW — machine dissolved cleanly in 1991; successor Central Asian republics retained vestigial planning ministries but not the machine itself
- class_agency_delta: NEGATIVE (Nomenklatura captured plan outputs for own benefit; enterprise managers gamed quotas)
- narrative_coherence: HIGH early (socialist modernization narrative); COLLAPSED by Gorbachev era (glasnost exposed falsification)

**tep_paradigm**: tep3_steel_electricity (Gosplan's industrialization drive 1928–1960 is the canonical tep3 deployment phase for the USSR); tep4_oil_auto also active from 1950s (Soviet auto industry, oil exports) [FROM-WEB]

**wallerstein_position**: semi_periphery — USSR was a "contender hegemon" (per CDWA framework), never fully core by GNI/capita or commodity composition; core in military production and space only

**artifact_type_in_2026**: ennervated_necromancy — machine dissolved 1991; no living institutional successor; Russian economic planning today (Rosstat, sectoral ministries) lacks the integrating material-balance architecture; Central Asian vestiges are skeletal

---

## Machine: US New Deal Administrative State (1933–present)

**t_emerge**: 1929 (Great Depression onset; Roosevelt election 1932)
**t_active_start**: 1933-03-04 (FDR inauguration; First Hundred Days begins)
**t_active_end**: ongoing (agencies persist; scope contested; Dusk since ~1980)

**heavy_or_light**: heavy

**phase_in_parent_seeded**: day (1933–1970s = Day of regulated capitalism); dusk (1980–present = deregulation, hollowing, contested legitimacy)

**motor**: pull — agencies respond to market failures and political demand; Keynesian demand management pulls aggregate demand upward; regulatory agencies pull private actors toward compliance thresholds; contrast with Gosplan's push

**optimization_target**: Stabilization of capitalist market system against Depression-level failures; social insurance floor (Social Security, unemployment); financial system confidence (FDIC deposit insurance); labor market balance (NLRB); regional electrification (TVA); ultimately: reproduction of mass-consumption capitalism

**primary_inputs**:
1. Congressional authorization and appropriations (democratic mandate)
2. Federal tax revenue (income tax, payroll tax for Social Security)
3. State-private partnerships (TVA public utility; FHA mortgage guarantees)
4. Labor union political pressure (NLRB mandate came from CIO/AFL lobbying)
5. Keynesian economic theory (aggregate demand management as intellectual input)

**primary_outputs**:
1. Financial system stability (FDIC deposit insurance; SEC securities regulation)
2. Social insurance programs (Social Security retirement + disability; unemployment insurance)
3. Physical infrastructure (TVA dams and electricity; PWA public works; WPA employment)
4. Labor relations framework (NLRB collective bargaining rights; minimum wage)
5. Regulated capitalism template adopted by post-WWII Western Europe and Japan

**representative_couplings**:
- {target_machine: "US Commercial Banking System", kind: "regulatory_containment"} — FDIC + Glass-Steagall separated commercial/investment banking; constrained systemic risk
- {target_machine: "US Securities Markets", kind: "legibility_imposition"} — SEC required disclosure, prevented fraud, created investor confidence
- {target_machine: "US Labor Market", kind: "power_rebalancing"} — NLRB enabled unions; Wagner Act raised labor's bargaining floor; drove wage-productivity link
- {target_machine: "US Military-Industrial Complex (WWII+)", kind: "institutional_seeding"} — New Deal administrative apparatus provided the contracting infrastructure for WWII mobilization
- {target_machine: "Bretton Woods System", kind: "epistemic_export"} — US regulatory model exported as template for IMF/World Bank conditionality

**wave0_state_variable_signature**:
- legibility_coverage: HIGH (SEC disclosure requirements; Social Security number as universal identifier)
- cadastral_coverage: MEDIUM-HIGH (FHA redlining maps = cadastral coverage with racialized distortion)
- fiat_progress_credibility: HIGH 1933–1970s (agencies delivered stabilization and growth); DECLINING 1980–present (deregulation narrative contested agency legitimacy)
- class_agency_delta: POSITIVE early (labor empowered vs. capital); NEGATIVE since 1980 (union density collapse; regulatory capture)
- mm_byproduct_load: MEDIUM (TVA dam construction had ecological costs; federal highway program enabled sprawl)
- narrative_coherence: CONTESTED — New Deal as "government overreach" vs. "saved capitalism" split defines US political economy debate through 2026
- zombie_persistence_index: HIGH — agencies structurally persist (FDIC, SEC, SSA, NLRB all active 2026) even as functions hollowed by deregulation, staff cuts, and budget pressure [FROM-WEB: SEC workforce -15%; FDIC elimination proposals 2025–26]
- excess_complexity_index: MEDIUM (regulatory complexity accumulated over 90 years; agency overlap; notice-and-comment burden)

**tep_paradigm**: tep4_oil_auto — New Deal IS the canonical institutional reorganization of Perez's tep4 turning point (1929–1943); the machine's purpose was to stabilize mass-production/mass-consumption capitalism and distribute its productivity gains [FROM-WEB]

**wallerstein_position**: core — United States is the hegemonic core power across this entire period

**artifact_type_in_2026**: energetic_zombie — agencies structurally live (payroll, offices, legal authority) but: (1) legitimacy contested by deregulatory politics; (2) enforcement capacity hollowed by staff reductions and political appointments hostile to mission; (3) some functions (Glass-Steagall separation) already killed; the machine fires but with diminishing energy

---

## Machine: USSR Military-Industrial Complex (VPK, 1930s–1991/ongoing)

**t_emerge**: 1930 (first Five-Year Plan defense buildup; Stalin's "socialism in one country" armament)
**t_active_start**: 1957-12-06 (VPK formally constituted; Sputnik launched same year)
**t_active_end**: 1991 (USSR dissolves; VPK formally reorganized); Russian defense industry continues as successor

**heavy_or_light**: heavy

**phase_in_parent_seeded**: day (1957–1985 = full operational Day; arms race peak); dusk (1985–1991 = Gorbachev conversion attempts, resource constraint, collapse)

**motor**: push — defense production targets set by political/military leadership and pushed through nine defense ministries; enterprises had no market test; output was stockpiled or deployed regardless of operational need

**optimization_target**: Military-technological parity with the United States (esp. nuclear arsenal, space systems, conventional forces); regime security via deterrence; secondarily: prestige output (space program, icebreakers, civilian aviation as byproduct)

**primary_inputs**:
1. State capital at priority allocation (VPK received first-call on Gosplan's material balances)
2. Engineering and scientific talent (Akademgorodok closed science cities; recruited from universities)
3. Forced labor (Gulag sharashki in Stalin era; declined post-1953 but structural legacy remained)
4. Raw materials: steel, titanium, rare earths, petroleum — at subsidized internal prices
5. Technology transfer (reverse-engineering Western systems; espionage inputs via KGB)

**primary_outputs**:
1. Nuclear arsenal (estimated 45,000 warheads at peak 1986; ~6,000 active 2026)
2. Space program (Sputnik 1957, Vostok 1961, Mir station 1986)
3. Conventional weapons systems (T-72/T-80 tanks, MiG/Su aircraft, Oscar-class submarines)
4. Missiles (ICBMs, SLBMs, tactical missiles — SS-18 Satan as signature output)
5. Military science and dual-use technology (material science, computing, navigation)

**representative_couplings**:
- {target_machine: "Soviet Gosplan", kind: "priority_claim"} — VPK had first-priority claim on all material allocations; civilian economy received residual
- {target_machine: "Soviet Academy of Sciences", kind: "talent_absorption"} — closed cities (Sarov, Snezhinsk, Akademgorodok) concentrated scientific workforce for weapons programs
- {target_machine: "US Military-Industrial Complex", kind: "competitive_coupling"} — arms race logic: each new US system triggered Soviet counterpart; bidirectional escalation
- {target_machine: "COMECON Defense Pact (Warsaw Pact)", kind: "export_control"} — weapons exported to satellite states; created dependency couplings
- {target_machine: "Soviet Space Program (Roscosmos predecessor)", kind: "institutional_overlap"} — space and ICBM programs shared propulsion, guidance, and manufacturing infrastructure

**wave0_state_variable_signature**:
- legibility_coverage: EXTREME within the complex (every factory, worker, output catalogued by the VPK secretariat and 10–15 departmental apparatus); opaque to the outside world (mailbox factory names until 1989)
- cadastral_coverage: HIGH (closed cities mapped with extreme precision; access controlled)
- fiat_progress_credibility: HIGH 1957–1979 (Sputnik, Vostok, parity with US nuclear; credible deterrence); DECLINING 1980s (SDI threat, budget constraint, technology gap in microelectronics)
- mm_byproduct_load: EXTREME (nuclear test contamination: Semipalatinsk, Novaya Zemlya; chemical weapons; industrial pollution of closed cities)
- class_agency_delta: NEGATIVE (VPK workers were relatively privileged but had no voice; scientists in closed cities had no exit)
- narrative_coherence: HIGH internally (patriotic defense narrative); COLLAPSED post-1991
- zombie_persistence_index: HIGH — nuclear arsenal, key facilities, and institutional culture persisted post-1991; Russian defense industry (Rostec) is a direct descendant; ~1,550 deployed warheads as of 2026 [FROM-WEB: estimate]
- excess_complexity_index: HIGH (duplication by design: two or more competing factories per weapons category for redundancy)

**tep_paradigm**: tep4_oil_auto — Soviet VPK operated in the same paradigm epoch as the US military-industrial complex; mass-production manufacturing logic applied to weapons; oil revenues financed the complex

**wallerstein_position**: semi_periphery by GNI/capita and civilian technology; effectively core in military production and nuclear deterrence — a structural anomaly (military core, civilian semi-periphery)

**artifact_type_in_2026**: intelligent_ghost — the machine's formal Soviet institutional form is dissolved, but: (1) nuclear arsenal persists and is operationally maintained; (2) Rostec and successor defense enterprises continue producing; (3) significant diaspora of engineers (Israel, US, Ukraine, Germany absorbed talent post-1991); (4) organizational culture and some closed-city infrastructure survives; the ghost retains functional military capability

---

## Schema stress flags

1. **Dual tep_paradigm for Gosplan**: Gosplan spans both tep3 (steel/electricity industrialization 1928–1955) and tep4 (oil/auto era 1955–1991). The schema field `tep_paradigm` appears to be a single-value enum. Suggest either (a) tagging the machine's dominant paradigm at peak (tep3_steel_electricity) with a note, or (b) adding a `tep_paradigm_secondary` field. [SCHEMA_ISSUE]

2. **VPK Wallerstein position anomaly**: The USSR is genuinely ambiguous — semi_periphery by GNI/capita metrics, but core in nuclear/space production. The schema's `wallerstein_position` field may need a `contested` value or a sub-field `wallerstein_position_military` to capture this structural split. [SCHEMA_ISSUE]

3. **artifact_type temporal drift**: All three machines show different artifact states across time (e.g., New Deal agencies were `live` 1933–1980, now `energetic_zombie`). The field appears to capture 2026 snapshot only — this is sufficient for MVP but lose historical trajectory information. [SCHEMA_NOTE]

4. **t_active_end for New Deal**: The machine is ongoing (no clean dissolution); `t_active_end` is left open. Schema should support NULL/open-ended dates for machines still operating. [SCHEMA_ISSUE]

5. **Gosplan EROI signal**: The $15/bbl extraction cost vs ~$14/bbl world price by mid-1980s cited in the brief prompt is not confirmed by web sources found; sources confirm peak production 1987 and subsequent decline and cost squeeze but the specific per-barrel figures are [UNKNOWN] from sources accessed. Do not use as a hard citation without primary source (Smil or Allen).
