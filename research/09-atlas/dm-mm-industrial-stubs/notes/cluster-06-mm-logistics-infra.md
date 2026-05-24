# Cluster 06: MM Distribution/Logistics + Infrastructure — Research Notes

## Sources consulted

- Wikipedia: Malcom McLean, Richmond Union Passenger Railway, Frank J. Sprague, Samuel Insull, Interstate Highway System, Federal-Aid Highway Act of 1956, Motor Carrier Act of 1980, Natural gas pipeline system in the United States, Great Stink, Levée en masse
- FreightWaves: "The launch of the shipping container"
- IncoDocs: "History of the Shipping Container created in 1956"
- HISTORY.com: "History of Sears"
- The Social Historian: "Sears Roebuck Mail Order Catalogue"
- Eisenhower Presidential Library: Interstate Highway System documents
- National Archives: National Interstate and Defense Highways Act (1956)
- Britannica: levee en masse
- Yale Energy History: Samuel Insull, "The Obligations of Monopoly Must be Accepted," 1910
- FreeingEnergy: How Edison's protege made the power industry into a regulated monopoly
- Woodway Energy: History of Transportation of Natural Gas by Pipeline
- U.S. EIA: Natural gas pipelines
- Heritage Calling: The Story of London's Sewer System
- VCU Magazine: "A streetcar undesired"
- Econlib: Trucking Deregulation
- FHWA: History of the Interstate Highway System

---

## Machine: Container Shipping System (Sea-Land 1956+)

- `motor`: push (McLean's invention disrupted existing break-bulk; operator pushed standardized boxes into global trade; demand latent, not yet articulated)
- `optimization_target`: cost-per-ton-mile of intercontinental goods movement; port turnaround time
- `primary_inputs`: steel ISO containers (20ft/40ft standard), container ships and cranes, port terminal infrastructure, intermodal rail/truck chassis, global trade agreements (GATT/WTO)
- `primary_outputs`: low-cost intercontinental goods transport, global supply-chain fragmentation, offshoring of manufacturing, cheap consumer goods, intermodal logistics industry
- `representative_couplings`:
  - {target_machine: "US Interstate-Era Trucking System", kind: "intermodal handoff — containers move by ship then truck/rail"}
  - {target_machine: "Sears Roebuck Mail-Order System", kind: "successor disruption — cheap imports undercut domestic catalog goods"}
  - {target_machine: "National Electrical Grid (Insull model)", kind: "energy dependency — port cranes and refrigerated containers draw grid power"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "logistics substrate — container system descends partly from WWII military logistics doctrine"}
  - {target_machine: "National Gas Pipeline Network", kind: "co-infrastructure — both are heavy capital networks enabling industrial throughput"}
- `wave0_state_variable_signature`: pace_layer=infrastructure, machine_lifespan=multidecadal, regime=MM-Dusk→DM-Dawn, heavy=true, [CANON] (McLean 1956 documented; ISO standardization 1968 [FROM-WEB])
- `tep_paradigm`: tep4_oil_auto (born in oil-auto era, capital-intensive fossil shipping) → tep5_ict (enables DM-era just-in-time global supply chains; transition machine)
- `wallerstein_position`: core (technology originated and owned by US/European capital; ports in periphery serve as throughput nodes)
- `artifact_type_in_2026`: live (container shipping fully operational and central to global trade; ~90% of non-bulk goods move by container [FROM-WEB])
- `heavy_or_light`: heavy
- `phase_in_parent_seeded`: dusk (MM-Dusk / DM-Dawn transition; created in late MM, became DM backbone)
- `t_emerge`: 1956
- `t_active_start`: 1960 (ISO standardization negotiations begin; Sea-Land scales to 30+ ports)
- `t_active_end`: ongoing (active in 2026)

---

## Machine: US Interstate Highway System

- `motor`: push (federally mandated and funded; demand for such infrastructure existed but required state action to realize)
- `optimization_target`: national military mobility and civilian automobile throughput; state-to-state commercial freight speed
- `primary_inputs`: federal Highway Trust Fund revenues (gas taxes, tire taxes, truck taxes), state right-of-way acquisition, civil engineering expertise, concrete and asphalt, eminent domain legal framework
- `primary_outputs`: automobile mobility at scale, suburban sprawl, trucking logistics backbone, economic integration of US regions, decline of passenger rail
- `representative_couplings`:
  - {target_machine: "US Interstate-Era Trucking System", kind: "constitutive infrastructure — highways are the substrate trucking rides"}
  - {target_machine: "National Electrical Grid (Insull model)", kind: "parallel heavy infrastructure built on similar state/federal franchise model"}
  - {target_machine: "Urban Streetcar System", kind: "displacement — highway investment accelerated streetcar abandonment"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "design rationale — military logistics requirements shaped routing (Eisenhower-autobahn link)"}
  - {target_machine: "Freshwater-Sanitation Municipal Machine", kind: "co-infrastructure — both are municipal/federal public-works machines requiring bond and tax financing"}
- `wave0_state_variable_signature`: pace_layer=infrastructure, machine_lifespan=multidecadal, regime=MM-Day, heavy=true, [CANON] (Federal Aid Highway Act 1956 documented)
- `tep_paradigm`: tep4_oil_auto (archetypal expression of oil-auto paradigm; inseparable from gasoline consumption and private automobile)
- `wallerstein_position`: core (US-internal machine; other nations built analogues but this is the originating instance)
- `artifact_type_in_2026`: energetic_zombie (infrastructure still in use and essential; but aging — maintenance backlog estimated at $786B [FROM-WEB]; EV transition and autonomous vehicles require different infrastructure logic; past its paradigmatic peak)
- `heavy_or_light`: heavy
- `phase_in_parent_seeded`: day (quintessential MM-Day machine; authorized 1956, substantially complete by ~1992)
- `t_emerge`: 1956
- `t_active_start`: 1960 (first major segments open)
- `t_active_end`: ongoing (operationally live but paradigmatically zombified)

---

## Machine: Sears Roebuck Mail-Order System

- `motor`: pull (responded to latent rural consumer demand; customers sent away for catalog, then ordered; rural Americans pulled goods to themselves)
- `optimization_target`: reach of retail to geographically dispersed low-density population; catalog breadth vs. shipping cost
- `primary_inputs`: print catalog (500+ pages by late 1890s), US Postal Service and Rural Free Delivery (RFD 1898), railroad freight network, central warehousing (Chicago), consumer credit accounts, standardized pricing
- `primary_outputs`: retail access for rural America (~70% of US population in 1890s), standardized consumer goods pricing, catalog as mass medium, consumer credit normalization, displacement of local general stores
- `representative_couplings`:
  - {target_machine: "US Interstate Highway System", kind: "successor displacement — highways and automobiles enabled rural access to physical retail, undermining mail-order's monopoly"}
  - {target_machine: "National Electrical Grid (Insull model)", kind: "product dependency — Sears catalog sold electrical appliances; grid expansion drove catalog demand"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "parallel push-pull — both mobilized large dispersed populations through centralized logistics"}
  - {target_machine: "Container Shipping System", kind: "successor disruption — cheap container imports enabled Amazon to supersede Sears catalog logic"}
  - {target_machine: "Freshwater-Sanitation Municipal Machine", kind: "weak coupling — urbanization and public health enabled the dense population that later built Sears retail stores"}
- `wave0_state_variable_signature`: pace_layer=commerce, machine_lifespan=decadal-to-multidecadal, regime=MM-Day, heavy=true, [CANON] (Sears & Roebuck 1893 incorporation documented)
- `tep_paradigm`: tep3_steel_electricity (mass-production era retail; leveraged railroad steel infrastructure and postal state)
- `wallerstein_position`: core (US domestic machine serving continental internal market)
- `artifact_type_in_2026`: ennervated_necromancy (Sears Holdings filed bankruptcy 2018; the mail-order CLASS superseded by Amazon e-commerce; the specific instance dead; the logic lives only as ghost in Amazon's fulfillment model)
- `heavy_or_light`: heavy (warehouse infrastructure, railroad contracts, printing plants — capital-intensive)
- `phase_in_parent_seeded`: day (MM-Day peak retail machine; predates automobiles, peaks in tep3 era)
- `t_emerge`: 1888 (first catalog; watches)
- `t_active_start`: 1893 (incorporated; general catalog)
- `t_active_end`: 2018 (bankruptcy filing; Sears Holdings)

---

## Machine: Mass Conscript Army (modern)

- `motor`: push (state coercion; draft compels participation; not demand-driven)
- `optimization_target`: military manpower throughput at minimum per-soldier cost; mass force projection
- `primary_inputs`: young male population cohort (18-25), state legal coercion (conscription law), industrial weapons and logistics, training infrastructure, national identity ideology
- `primary_outputs`: mass military force, national identity formation ("citizen-soldier"), labor discipline spillover into civilian workforce, demographic cost (war dead and wounded), veterans' benefit systems
- `representative_couplings`:
  - {target_machine: "National Electrical Grid (Insull model)", kind: "industrial substrate — military-industrial complex draws electricity for weapons manufacturing"}
  - {target_machine: "US Interstate Highway System", kind: "military rationale — interstate design requirements included troop movement corridors"}
  - {target_machine: "Container Shipping System", kind: "logistics inheritance — containerization partly descended from WWII military supply chain standardization"}
  - {target_machine: "Freshwater-Sanitation Municipal Machine", kind: "public health prerequisite — mass armies required sanitation to prevent disease decimation (Crimean/Civil War lessons)"}
  - {target_machine: "National Gas Pipeline Network", kind: "industrial fuel dependency — weapons manufacturing and base heating require gas"}
- `wave0_state_variable_signature`: pace_layer=governance/military, machine_lifespan=generational, regime=MM-Day, heavy=true, [CANON] (levée en masse 1793 documented; universal conscription adopted across Europe by 1870s)
- `tep_paradigm`: tep3_steel_electricity (industrial-scale warfare; mass armies = mass production of soldiers; paradigmatically enabled by rail logistics and steel weapons)
- `wallerstein_position`: core (class originated in European core states; adopted by periphery as modernization signal)
- `artifact_type_in_2026`: energetic_zombie (US/UK professional armies replaced conscription; but class persists in Russia, Israel, South Korea, Switzerland, Norway — zombie in Western core, energetic in semi-periphery)
- `heavy_or_light`: heavy (massive fixed capital in bases, equipment, training infrastructure)
- `phase_in_parent_seeded`: dawn→day (levée en masse 1793 = dawn of MM military machine; universal conscription across Europe by 1870 = day; WWII = peak; Cold War professionalization = dusk of class in core states)
- `t_emerge`: 1793 (levée en masse, French Revolution)
- `t_active_start`: 1870s (universal male conscription standard across major European powers)
- `t_active_end`: [UNKNOWN] — varies by nation; US ended peacetime draft 1973; class persists in some states

---

## Machine: US Interstate-Era Trucking System

- `motor`: pull (shippers demanded freight transport; trucking companies built capacity to meet freight pull; market-organized)
- `optimization_target`: cost-per-ton-mile of overland freight; delivery speed and geographic coverage
- `primary_inputs`: Interstate Highway System (substrate), diesel fuel, Class 8 trucks, ICC/later FMCSA regulatory framework, truck drivers (labor), logistics software (later tep5)
- `primary_outputs`: just-in-time overland freight delivery, displacement of rail freight for short-to-medium hauls, retail supply chains, lean inventory models
- `representative_couplings`:
  - {target_machine: "US Interstate Highway System", kind: "constitutive — trucking IS the operational instantiation of interstate infrastructure"}
  - {target_machine: "Container Shipping System", kind: "intermodal handoff — drayage trucks pick up containers from ports"}
  - {target_machine: "National Gas Pipeline Network", kind: "parallel logistics — both move commodities across US territory; compete for industrial freight"}
  - {target_machine: "Sears Roebuck Mail-Order System", kind: "successor enabler — trucking + interstate enabled physical retail to displace mail-order"}
  - {target_machine: "National Electrical Grid (Insull model)", kind: "weak coupling — truck stops and cold chain warehouses require grid power"}
- `wave0_state_variable_signature`: pace_layer=commerce/logistics, machine_lifespan=multidecadal, regime=MM-Day, heavy=true, [CANON] (Motor Carrier Act 1935 and 1980 documented; Interstate Highway Act 1956 documented)
- `tep_paradigm`: tep4_oil_auto (diesel-powered; inseparable from oil paradigm; Motor Carrier Act 1980 deregulation marks maturation)
- `wallerstein_position`: core (US-internal machine; key to core consumer economy)
- `artifact_type_in_2026`: energetic_zombie (trucking still essential and growing in ton-miles; but diesel fleet faces EV transition; autonomous trucks emerging; the class form persists even as energy and control systems shift)
- `heavy_or_light`: heavy (capital-intensive: trucks, terminals, refrigerated infrastructure)
- `phase_in_parent_seeded`: day (MM-Day peak; 1956 Interstates → 1980 deregulation = full maturation)
- `t_emerge`: 1920s (first motor carrier regulation; intercity trucking emerges post-WWI)
- `t_active_start`: 1956 (Interstate Highway System authorizes trucking backbone)
- `t_active_end`: ongoing (operationally live; paradigmatically zombifying)

---

## Machine: National Electrical Grid (Insull model)

- `motor`: push (Insull actively built demand by lowering rates; used rate structure to push electrification into new customer classes; supply created demand)
- `optimization_target`: economies of scale in generation; universal service at regulated rates; load diversity to reduce peak generation requirements
- `primary_inputs`: coal/gas/nuclear/hydro fuel, transmission and distribution infrastructure, engineering expertise, state and federal regulation (rate-of-return regulation), capital markets (utility bonds)
- `primary_outputs`: electricity as universal public service, electrification of industry and homes, enabling electric traction (streetcars, railways), enabling communications (telegraph, telephone, radio, later internet), industrial productivity gains
- `representative_couplings`:
  - {target_machine: "Urban Streetcar System", kind: "constitutive dependency — streetcars required grid power; Insull's companies owned traction utilities"}
  - {target_machine: "National Gas Pipeline Network", kind: "competitive coupling — gas and electricity competed for heating/industrial market; later gas turbines became grid generation fuel"}
  - {target_machine: "Freshwater-Sanitation Municipal Machine", kind: "enabling coupling — electric pumps replaced steam; grid enabled modern water/sewage treatment"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "industrial substrate — military-industrial production requires electrification"}
  - {target_machine: "Sears Roebuck Mail-Order System", kind: "product market — electrical appliances became major Sears catalog category after 1910s"}
- `wave0_state_variable_signature`: pace_layer=infrastructure, machine_lifespan=multigenerational, regime=MM-Day, heavy=true, [CANON] (Insull 1892 Chicago Edison documented; Commonwealth Edison 1907 merger documented)
- `tep_paradigm`: tep3_steel_electricity (this machine IS the defining infrastructure of the tep3 paradigm)
- `wallerstein_position`: core (model originated in US/UK/Germany; exported to semi-periphery and periphery as modernization)
- `artifact_type_in_2026`: energetic_zombie (grid fully operational and essential; but fossil fuel base contested by renewables transition; the organizational/regulatory form (rate-of-return regulated utility) is under stress from distributed generation and storage; form persists while energy source migrates)
- `heavy_or_light`: heavy (generation plants, transmission towers, transformers — massive fixed capital)
- `phase_in_parent_seeded`: dawn→day (Edison DC systems 1880s = dawn; Insull AC scale-up 1892+ = day; rural electrification completion 1940s = full day)
- `t_emerge`: 1882 (Edison Pearl Street Station, NYC — first central generating station)
- `t_active_start`: 1892 (Insull takes Chicago Edison; begins scaling model)
- `t_active_end`: ongoing (structurally live; paradigmatically transitioning)

---

## Machine: National Gas Pipeline Network

- `motor`: push (pipeline companies built capacity ahead of demand; federal regulation encouraged network expansion; supply-push to new markets)
- `optimization_target`: cost-per-BTU delivery of natural gas from wellhead to end user; network coverage (heating fuel for homes, industrial feedstock)
- `primary_inputs`: natural gas wellfields (Texas, Louisiana, Appalachia), high-pressure steel pipelines, compressor stations, rights-of-way (eminent domain), federal regulation (FERC, predecessor FPC), capital markets
- `primary_outputs`: residential heating fuel, industrial process heat, ammonia/fertilizer feedstock (Haber-Bosch), electricity generation fuel (gas turbines), displacement of coal in heating
- `representative_couplings`:
  - {target_machine: "National Electrical Grid (Insull model)", kind: "fuel supply — gas-fired power plants use pipeline gas; grid and pipeline co-evolved as energy systems"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "wartime origin — Big Inch/Little Big Inch pipelines built 1943 for WWII manufacturing"}
  - {target_machine: "US Interstate Highway System", kind: "parallel infrastructure — both are federal-enabled heavy capital networks crossing state lines"}
  - {target_machine: "Freshwater-Sanitation Municipal Machine", kind: "municipal coupling — gas used for municipal incinerators and facility heating"}
  - {target_machine: "Container Shipping System", kind: "weak coupling — LNG shipping is containerization applied to gas; later development"}
- `wave0_state_variable_signature`: pace_layer=infrastructure, machine_lifespan=multidecadal, regime=MM-Day, heavy=true, [CANON] (Big Inch 1943 documented; postwar expansion documented by EIA)
- `tep_paradigm`: tep4_oil_auto (natural gas expansion co-occurs with oil-auto paradigm; both are fossil fuel distribution networks)
- `wallerstein_position`: core (US system serves core industrial economy; pipeline model exported)
- `artifact_type_in_2026`: energetic_zombie (pipeline network fully operational; but under climate/political pressure; methane leakage contested; renewable energy transition threatens long-run demand; infrastructure aging — average US gas pipe ~45 years old [FROM-WEB])
- `heavy_or_light`: heavy (thousands of miles of buried steel pipe, compressor stations, processing plants)
- `phase_in_parent_seeded`: day (WWII-era trunk lines = dawn of national system; 1950s-60s expansion = full day)
- `t_emerge`: 1891 (first long-distance gas pipeline, Indiana to Chicago [FROM-WEB])
- `t_active_start`: 1943 (Big Inch pipeline; first true interstate trunk system)
- `t_active_end`: ongoing (operationally live; under transition pressure)

---

## Machine: Freshwater-Sanitation Municipal Machine

- `motor`: push (state/municipal intervention; public health crisis forced construction; not market-demand-pull — cholera killed rich and poor alike, forcing collective action)
- `optimization_target`: elimination of waterborne disease (cholera, typhoid); cost-per-household of clean water delivery and sewage removal
- `primary_inputs`: water sources (rivers, reservoirs, aquifers), pipes (cast iron, later PVC), pumping stations, filtration and chlorination plants, municipal finance (bonds), civil engineering expertise, public health regulatory frameworks
- `primary_outputs`: elimination of cholera/typhoid epidemics, urbanization enablement (cities could scale beyond disease threshold), public health as civic good, municipal government capacity-building, real estate value in served areas
- `representative_couplings`:
  - {target_machine: "National Electrical Grid (Insull model)", kind: "enabling dependency — electric pumps replaced steam; grid power runs modern water/sewage treatment"}
  - {target_machine: "Urban Streetcar System", kind: "co-enablement — both enabled dense urban living; sanitation made streetcar-served neighborhoods viable"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "public health precedent — military sanitation reforms (Nightingale, Crimean War) fed back into municipal practice"}
  - {target_machine: "Sears Roebuck Mail-Order System", kind: "weak coupling — urbanization via sanitation created the urban consumer class Sears later served with retail stores"}
  - {target_machine: "National Gas Pipeline Network", kind: "parallel municipal infrastructure — gas and water networks share right-of-way and municipal bonding model"}
- `wave0_state_variable_signature`: pace_layer=infrastructure, machine_lifespan=multigenerational, regime=MM-Day, heavy=true, [CANON] (Bazalgette London sewers 1858-1875 documented; US municipal waterworks expansion 1880s-1910s documented)
- `tep_paradigm`: tep3_steel_electricity (infrastructure paradigm; cast-iron pipes and steam pumps = tep3 materials; electrification upgraded the pumping)
- `wallerstein_position`: core (model originated in UK/US/Germany; incomplete in semi-periphery and periphery — Flint water crisis 2014-2019 shows even core systems can degrade)
- `artifact_type_in_2026`: live (essential infrastructure; still functional in most of core; but aging — US water infrastructure D+ rated by ASCE [FROM-WEB]; Flint-type crises signal stress)
- `heavy_or_light`: heavy (buried pipe networks, treatment plants, reservoir infrastructure)
- `phase_in_parent_seeded`: dawn→day (London Great Stink 1858 = dawn of modern sanitation machine; US municipal waterworks buildout 1880s-1940s = day; rural electrification and suburban extension = full maturation)
- `t_emerge`: 1858 (Great Stink crisis; Bazalgette authorized)
- `t_active_start`: 1865 (Bazalgette's London system operational; US cities begin systematic waterworks)
- `t_active_end`: ongoing (live and essential)

---

## Machine: Urban Streetcar System

- `motor`: pull (riders demanded urban mobility; franchise granted to operators who responded to transit demand; also real estate speculation pull — developers built streetcar lines to open suburbs)
- `optimization_target`: passenger throughput per route-mile at low fare; urban density enablement; franchise revenue
- `primary_inputs`: electric power (from grid), steel track and rolling stock, municipal franchise grants, right-of-way in streets, operators (labor), fare revenues
- `primary_outputs`: urban mass mobility (working-class commuting), real estate development along routes ("streetcar suburbs"), urban density concentration, displacement of horse-drawn transit, later superseded by bus and automobile
- `representative_couplings`:
  - {target_machine: "National Electrical Grid (Insull model)", kind: "constitutive dependency — Insull's companies directly owned traction utilities; grid = power source"}
  - {target_machine: "Urban Streetcar System", kind: "self-replicating — successful systems in one city prompted franchise applications in others; template propagation"}
  - {target_machine: "US Interstate Highway System", kind: "displacement — highway investment and GM bus conspiracy jointly killed streetcars"}
  - {target_machine: "Freshwater-Sanitation Municipal Machine", kind: "co-infrastructure — both operated under municipal franchise; both enabled dense urban neighborhoods"}
  - {target_machine: "Mass Conscript Army (modern)", kind: "weak coupling — streetcars carried workers to industrial/military production facilities in WWI/WWII"}
- `wave0_state_variable_signature`: pace_layer=infrastructure/commerce, machine_lifespan=decadal, regime=MM-Day, heavy=true, [CANON] (Sprague Richmond 1888 documented; peak 45,000 track-miles US by 1920 documented [FROM-WEB])
- `tep_paradigm`: tep3_steel_electricity (electric traction = defining application of steel/electricity paradigm in urban transport)
- `wallerstein_position`: core (originated in US; diffused to European cities; never fully reached periphery)
- `artifact_type_in_2026`: intelligent_ghost (original streetcar systems dismantled by 1955 in most US cities; the class form persists as "light rail" revival in DM era — but as a different machine with different economics, governance, and technology; the template haunts transit planning, route logic, and TOD urban design)
- `heavy_or_light`: heavy (track infrastructure, overhead wire, rolling stock, carbarn facilities — fixed capital-intensive)
- `phase_in_parent_seeded`: day→dusk (Sprague 1888 = dawn; peak 1910-1920 = day; GM conspiracy + highways 1935-1955 = dusk; class extinct in US by ~1955)
- `t_emerge`: 1888 (Sprague's Richmond system)
- `t_active_start`: 1890s (rapid diffusion across US and European cities)
- `t_active_end`: ~1955 (most US systems closed; last major US system San Francisco Municipal Railway survived)

---

## Schema stress flags

**Cross-era coupling issues (Container Shipping):**
- Container Shipping spans MM-Dusk/DM-Dawn — it is a genuine transition machine. The `phase_in_parent_seeded` field needs to accommodate "cross-era" values or flag this as a coupling-era anomaly. Suggest adding a `transition_machine: bool` flag to schema or allowing array values for `regime`.

**tep_paradigm transition ambiguity:**
- Container Shipping was born in tep4_oil_auto but its primary economic effect (enabling offshoring, global supply chains) belongs to tep5_ict. Schema should consider allowing `tep_paradigm: [tep4_oil_auto, tep5_ict]` or a `tep_transition_note` field.

**Heavy_or_light borderline:**
- Sears Mail-Order: heavy classification is correct (warehouse, print, rail contracts) but the core "machine" logic is light (catalog-as-information). When the information layer is stripped away (bankruptcy), the physical assets have near-zero residual value — an edge case for the heavy/light taxonomy.
- Mass Conscript Army: "heavy" is correct for the industrial-era instance (bases, equipment) but the core input is coerced human bodies — a non-capital input unlike other heavy machines. Flag for schema discussion.

**Granularity issues (Electrical Grid):**
- National Electrical Grid (Insull model) is simultaneously a class AND an instance (the Insull organizational model is a specific historical instance; "national electrical grid" is a class). The schema should clarify whether machine cards represent organizational templates (Insull model) or physical infrastructure (the grid itself). Recommend splitting into: `Insull Utility Model (organizational class)` and `AC Electrical Grid (physical infrastructure class)`.

**Artifact_type edge cases:**
- Urban Streetcar is `intelligent_ghost` but light rail revival is arguably a new machine that descends from the template — not the same machine in ghost form. The `intelligent_ghost` category may need a `descendant_machine` pointer field.
- Mass Conscript Army is `energetic_zombie` in Western core but still `live` in Israel, South Korea, Russia — geography-dependent artifact type is a schema stress that single-value fields cannot capture.

**t_active_end uncertainty:**
- Several machines (Interstate Highway, Electrical Grid, Gas Pipeline, Trucking) have `t_active_end: ongoing` — they are operationally live but paradigmatically zombifying. The schema needs to distinguish operational_end from paradigmatic_end, or the `artifact_type` field carries that burden (which is acceptable).
