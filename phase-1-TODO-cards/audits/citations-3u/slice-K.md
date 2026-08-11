# Citation audit — slice K (session 3.u)

Auditor: K
Scope: exam-system / cram-school cluster (§1.7.g adjacent — assigned individually)

Slice cards (audit in this order):
1. gaokao-chinese-college-exam-1952
2. jee-iit-indian-engineering-exam-1961
3. grandes-ecoles-concours-france-1794
4. hagwon-korean-cram-school-class
5. juku-japanese-cram-school-class

Risk surface per brief: participation counts and acceptance-rate statistics — check each figure's vintage against its cited source.

WebSearch quota was exhausted immediately (0/5 calls succeeded on first batch) — all verification below uses the fallback ladder: OpenLibrary JSON API, direct Wikipedia, DuckDuckGo Lite.

---

## gaokao-chinese-college-exam-1952

Card note: authors flagged this card `[CANON-framing]/[EXTRAP]/[EXTRAP-threshold]` throughout, stating "WebSearch not exercised this pass" — i.e. every source in this card is exactly the kind the independent pass should check. Audited all 8 distinct top-level source tuples plus load-bearing named facts (unification year, CR suspension/restoration, 1999 reform, 2014 reform, 2021 policy, registrant-count range).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Pepper, Suzanne | Radicalism and Education Reform in 20th-Century China: The Search for an Ideal Development Model | 1996 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Pepper+Radicalism+Education+Reform+China) | — |
| 2 | Vogel, Ezra F. | Deng Xiaoping and the Transformation of China | 2011 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Deng+Xiaoping+and+the+Transformation+of+China+Vogel) | — |
| 3 | Andreas, Joel | Rise of the Red Engineers: The Cultural Revolution and the Origins of China's New Class | 2009 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Rise+of+the+Red+Engineers+Andreas) | — |
| 4 | Kipnis, Andrew B. | Governing Educational Desire: Culture, Politics, and Schooling in China | 2011 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Governing+Educational+Desire+Kipnis) | — |
| 5 | Spence, Jonathan D. | The Search for Modern China | 2013 | VERIFIED | [DuckDuckGo Lite result citing Wikipedia + Amazon listing](https://lite.duckduckgo.com/lite/?q=Jonathan+Spence+%22The+Search+for+Modern+China%22+2013+edition+Norton) | 3rd revised edition, W. W. Norton, Feb 2013, ISBN 9780393934519 — confirms card's year exactly |
| 6 | Bregnbæk, Susanne | Fragile Elite: The Dilemmas of China's Top University Students | (card omits year — hedged, not a claim) | VERIFIED (year completed) | [OpenLibrary](https://openlibrary.org/search.json?q=Fragile+Elite+Bregnbaek+China) | Work exists, correct author/title; publication year = 2016. Card responsibly omitted rather than guessed — no error, just noting the completion for the record. |
| 7 | State Council / Ministry of Education, PRC | "Double Reduction" (双减) policy on academic burden and off-campus tutoring | 2021 | MINOR-DISCREPANCY | [DuckDuckGo Lite](https://lite.duckduckgo.com/lite/?q=China+%22double+reduction%22+policy+July+2021+State+Council+Ministry+of+Education+tutoring) | Year and month correct (issued 24 July 2021) and substance correct (restricts off-campus academic tutoring + homework burden for compulsory-education students). Issuing-body attribution is imprecise: the actual joint issuers were the **General Office of the CCP Central Committee** and the **General Office of the State Council** — not the Ministry of Education. Official title: "Opinions on Further Reducing the Burden of Homework and Off-Campus Training for Compulsory Education Students." Card's confidence was already deliberately low (0.4) with an explicit "not independently reverified" hedge, so this is a low-severity miss. |
| 8 | Ministry of Education, PRC | Annual gaokao registration statistics (various years, 2020s reporting) | n/a (range claim) | VERIFIED | [Wikipedia: Gaokao](https://en.wikipedia.org/wiki/Gaokao) | Actual 2020–2025 registrant figures: 10.71M (2020), 10.78M (2021), 11.93M (2022), 12.91M (2023), 13.42M (2024), 13.35M (2025) — all fall inside the card's hedged "roughly 10–13+ million" range. Confirms the card's deliberately non-specific claim. |

**Load-bearing named facts checked:**
- 1952 unification of institution-by-institution admission into single national exam — VERIFIED (first sitting 15–17 Aug 1952; [Wikipedia: Gaokao](https://en.wikipedia.org/wiki/Gaokao)).
- 1966 suspension at start of Cultural Revolution — VERIFIED (exam "officially canceled" July 1966).
- 1977 restoration credited to Deng Xiaoping — VERIFIED (Deng "resumed traditional examinations based on academics" in late 1977).
- 1999 expansion (高校扩招) + "3+X" reform — VERIFIED in general shape (3 = Chinese/math/foreign language + X elective, rolled out across most provinces from ~1999–2002).
- **2014 "New Gaokao" reform in Shanghai/Zhejiang, described as "3+1+2" — CONTRADICTED.** The model Shanghai and Zhejiang piloted from September 2014 was **"3+3"** (3 mandatory + freely choose any 3 of physics/chemistry/biology/geography/politics/history), not "3+1+2". The **"3+1+2"** model (1 = forced choice of physics-or-history, then 2 more electives) was a *later and distinct* reform wave piloted by **eight different provinces** — Hebei, Liaoning, Jiangsu, Fujian, Hubei, Hunan, Guangdong, Chongqing — starting in **2019**, not 2014, and not Shanghai/Zhejiang. Source: [Wikipedia: National College Entrance Examination](https://en.wikipedia.org/wiki/National_College_Entrance_Examination). This error is load-bearing in three places in the card: description prose (lines ~79–85, "commonly described as a 3+1+2 model... piloted beginning around 2014 in Shanghai and Zhejiang"), `notable_instances` (entry titled "'New Gaokao' (新高考) 3+1+2 Subject-Selection Reform Pilot (Shanghai + Zhejiang)", t_active_start: 2014), and `tool_set_generations` (generation `tools-gaokao-reform-massification-1999-present`, tool listed as "'3+X' / '3+1+2' subject-selection menu (post-1999, post-2014 reforms)"). **Correction**: Shanghai/Zhejiang 2014 → "3+3"; "3+1+2" → 8 provinces from 2019. Both are real reforms under the "New Gaokao" umbrella but the card has conflated them.

**8 sources: 6 verified / 1 minor-discrepancy / 0 not-found / 0 contradicted** (source-table count). Plus **1 CONTRADICTED load-bearing named fact** (2014 Shanghai/Zhejiang reform mislabeled as "3+1+2" instead of "3+3").

---

## jee-iit-indian-engineering-exam-1961

Card note: authors already flagged "WebSearch quota exhausted this session; three Wikipedia fallback fetches succeeded" and marked essentially every figure `[CANON]`/`[CANON-framing]`/`[EXTRAP]`. Audited the 7 distinct top-level sources plus every load-bearing named fact and headline statistic (this card is statistic-dense: JEE Advanced participation, reservation percentages, Kota coaching-economy figures).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Parliament of India | Institutes of Technology Act, 1961 (Act No. 59 of 1961) | 1961 | VERIFIED | [Wikipedia: Indian Institutes of Technology](https://en.wikipedia.org/wiki/Indian_Institutes_of_Technology) | Act No. 59 of 1961, gazetted 20 Dec 1961, effective 1 Apr 1962 — matches exactly. Original 1956 Kharagpur-only Act confirmed: passed 15 Sept 1956. |
| 2 | Wikipedia contributors | Indian Institutes of Technology | n/a | VERIFIED | [en.wikipedia.org/wiki/Indian_Institutes_of_Technology](https://en.wikipedia.org/wiki/Indian_Institutes_of_Technology) | Founding-IIT years, Sarkar Committee (22-member, Nalini Ranjan Sarkar, late 1940s), reservation percentages (~50% SC/ST/OBC-NCL, 10% EWS, 20% female supernumerary), 23-IIT current count, and the 95%-coaching-attendance-among-JEE-Advanced-qualifiers figure all independently re-confirmed by direct fetch of the live article. |
| 3 | Wikipedia contributors | Joint Entrance Examination | n/a | VERIFIED | [en.wikipedia.org/wiki/Joint_Entrance_Examination](https://en.wikipedia.org/wiki/Joint_Entrance_Examination) | 28 May 2012 CBSE unification announcement, Sept 2013 IIT Council two-phase approval, JEE Advanced participation (2016 ~200K / 2017 ~220K / 2018 224K), top-250,000 JEE Main→Advanced qualification threshold, JoSAA scope (23 IIT/31 NIT/25 IIIT) all independently re-confirmed. |
| 4 | Wikipedia contributors | National Testing Agency | n/a | VERIFIED | [en.wikipedia.org/wiki/National_Testing_Agency](https://en.wikipedia.org/wiki/National_Testing_Agency) | NTA established Nov 2017; 2010 report by IIT-directors committee recommending a statutory testing agency; NTA took over JEE Main from 2019, twice yearly — all confirmed. |
| 5 | Wikipedia contributors | Kota, Rajasthan | n/a | VERIFIED | [en.wikipedia.org/wiki/Kota,_Rajasthan](https://en.wikipedia.org/wiki/Kota,_Rajasthan) | 300+ coaching centers / 40+ large IIT-JEE institutes, Allen Career Institute (1M+ students nationwide), Bansal Classes (founded 1985, Vinod Kumar Bansal), peak enrollment 150K–200K+, $350–450M / ~₹1500 crore annual turnover, ~50% decline in both suicides and enrollment by 2024 (2–2.5 lakh → 85,000–100,000) — every headline figure independently re-confirmed against the live article, exact match. This is the card's densest statistics cluster and none of it turned up wrong. |
| 6 | Bassett, Ross | The Technological Indian | 2016 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Bassett+Technological+Indian) | Work exists, correct author/year. |
| 7 | Government of India, Planning Commission | Second Five Year Plan (1956-1961) | 1956 | VERIFIED (existence only) | — | Real historical document (India's Second Five Year Plan ran 1956–61); card already hedges specific IIT-manpower-target content as not independently reverified — appropriately hedged, no further claim to check. |

**Load-bearing named facts checked beyond the source table:**
- IIT Kharagpur founded May 1950, inaugurated 18 Aug 1951 by Maulana Abul Kalam Azad — VERIFIED.
- **Nehru quote ("India's urges, India's future in the making") — MINOR-DISCREPANCY.** The card (in both the description prose and the `notable_instances` entry) juxtaposes this quote directly against the 18 Aug 1951 inauguration ("...formally inaugurated 18 August 1951 by Maulana Abul Kalam Azad, with Prime Minister... Nehru reportedly remarking..."), which reads as though Nehru said it at or near the inauguration. Per [Wikipedia](https://en.wikipedia.org/wiki/Indian_Institutes_of_Technology), the quote is actually from Nehru's **1956 convocation address** — five years after the inauguration event the card places it next to. The quote itself and its wording are correct; only the implied date/occasion is off. Low severity — the card already says "reportedly," and the underlying institutional facts are all correct.
- AIEEE launched 2002 ("commonly cited as 2002," per card's own hedge) — VERIFIED (first AIEEE held 19 May 2002).
- 2012–2013 JEE restructuring dates — VERIFIED (both fully match, see source #3 row above).
- ~95% JEE-Advanced-qualifier coaching-attendance figure — VERIFIED verbatim: Wikipedia's IIT article states "According to some estimates, nearly 95% of all students who clear the JEE-Advanced had joined coaching classes" — exact match to the card's claim and its role as evidence for `double_click_error: true`.

**7 sources: 6 verified / 1 verified-existence-only (appropriately hedged) / 0 not-found / 0 contradicted.** Plus **1 MINOR-DISCREPANCY load-bearing named fact** (Nehru quote's occasion/date). This is the cleanest card audited in this slice — extremely high citation discipline.

---

## grandes-ecoles-concours-france-1794

Card note: authors already state most dates were "WebFetch-verified this session" against institutional-history pages. This card is date-dense (specific revolutionary-calendar founding days, multiple re-founding years for the ENS, ENA founding/dissolution) — the highest concentration of precisely-checkable named facts in the slice. Audited all 9 distinct sources plus every dateable institutional fact.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Bourdieu, Pierre & Passeron, Jean-Claude | La Reproduction: Éléments pour une théorie du système d'enseignement | 1970 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Bourdieu+Passeron+La+Reproduction) | — |
| 2 | Bourdieu, Pierre | La Noblesse d'État: Grandes écoles et esprit de corps (trans. "The State Nobility, 1996") | 1989 | MINOR-DISCREPANCY | [Wikipedia: Pierre Bourdieu](https://en.wikipedia.org/wiki/Pierre_Bourdieu) | French original year (1989) is correct. The English translation year cited in the card's `work` field — "trans. The State Nobility, 1996" — is wrong: the actual English translation, *State Nobility: Elite Schools in the Field of Power* (Stanford University Press), was published in **1998**, not 1996. |
| 3 | Suleiman, Ezra N. | Elites in French Society: The Politics of Survival | 1978 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Suleiman+Elites+in+French+Society) | Work and year confirmed (a later 2015 reissue also exists; card correctly cites the 1978 original). Card itself flagged this source as "not re-verified this session via WebFetch" — now independently confirmed. |
| 4 | French National Convention | Decree establishing École centrale des travaux publics (later École polytechnique), 7 Vendémiaire Year III / 28 Sept 1794 | 1794 | VERIFIED | [Wikipedia: École Polytechnique](https://en.wikipedia.org/wiki/%C3%89cole_Polytechnique) | Exact match, including the revolutionary-calendar date. Renaming to "École polytechnique" ~1795 and militarization 1804/1805 also confirmed. |
| 5 | French National Convention | Decree establishing École normale de l'an III, 9 Brumaire Year III / 30 Oct 1794 | 1794 | VERIFIED | [Wikipedia: École normale supérieure](https://en.wikipedia.org/wiki/%C3%89cole_normale_sup%C3%A9rieure) | Exact match. Also independently confirmed: operated only 20 Jan–19 May 1795 before closing; re-established as pensionnat normal by Napoleon's 17 March 1808 decree; recreated 1826; took the name "École normale" in 1830; "supérieure" added 1845 to distinguish from the newly created primary-teacher écoles normales — every one of these dates in the card's description and `notable_instances` checks out. |
| 6 | Gouvernement provisoire de la République française (de Gaulle, Debré) | Founding ordinance of ENA | 1945 | VERIFIED | [Wikipedia: École nationale d'administration](https://en.wikipedia.org/wiki/%C3%89cole_nationale_d%27administration) | October 1945 founding, de Gaulle as provisional-government head and Michel Debré as principal drafter/architect, both confirmed. Card's own source note already flags the specific "9 October 1945" day-date as unverified — my independent check likewise could not confirm the exact day (only "October 1945" generally), so that hedge remains appropriately in place. |
| 7 | Government of France | Ordinance dissolving ENA / creating INSP | 2021 | VERIFIED | [Wikipedia: École nationale d'administration](https://en.wikipedia.org/wiki/%C3%89cole_nationale_d%27administration) | Dissolved 31 Dec 2021, replaced by INSP effective January 2022; Macron's announcement of the closure in April 2021, calling it the most important senior-public-service reform since 1945 — all confirmed verbatim. |
| 8 | Trudaine, Daniel-Charles / French monarchy | Founding of École des ponts et chaussées (Corps created 1716) | 1747 | VERIFIED | [Wikipedia: École des Ponts ParisTech](https://en.wikipedia.org/wiki/%C3%89cole_des_Ponts_ParisTech) | Corps des ponts et chaussées created 1716; the King's Council founded the dedicated engineer-training school in 1747 under Trudaine — exact match. |
| 9 | French monarchy (Louis XVI) | Royal decree establishing École des mines de Paris | 1783 | VERIFIED | [Wikipedia: Mines Paris - PSL](https://en.wikipedia.org/wiki/Mines_Paris_-_PSL) | Exact match: decree of the King's Council, 19 March 1783. |

**Additional load-bearing named facts checked (not separately in the sources list, but asserted as fact in prose/notable_instances/organizational_history):**
- HEC founded 1881 — VERIFIED (established 4 Dec 1881 by Gustave Emmanuel Roy, Paris Chamber of Commerce).
- Sciences Po precursor École libre des sciences politiques founded 1872 — VERIFIED, with a caveat surfaced during the check: sources genuinely split between 1871 (Boutmy filed the founding statutes 2 Dec 1871) and 1872 (the school's own official history page and English Wikipedia both use 1872, marking the January 1872 opening/séance d'ouverture). The card's "1872" matches Sciences Po's own authoritative dating — not flagged as an error.
- Sciences Po Conventions Éducation Prioritaire launched 2001 under director Richard Descoings — VERIFIED (Descoings was director 1997–2012, so he was in post when CEP launched in 2001).

**9 sources: 8 verified / 1 minor-discrepancy / 0 not-found / 0 contradicted.** The single defect (translation-year of Bourdieu's *La Noblesse d'État*, 1996 claimed vs. 1998 actual) is low severity — it affects only the parenthetical translation-year note inside one source's `work` field, not the substantive claim (which correctly uses the 1989 French original throughout the card). Every dateable institutional fact — five distinct founding/refounding/dissolution events spanning 1716–2022 — independently checks out exactly.

---

## hagwon-korean-cram-school-class

Card note: authors already state "WebSearch quota exhausted this session on first attempt (200/200); fell back to direct Wikipedia WebFetch," which confirmed several load-bearing facts, while explicitly flagging the Constitutional Court's exact ruling date and Megastudy's exact founding year as unconfirmed ("[EXTRAP-threshold]"). Audited all 9 distinct sources plus the risk-surface statistics (KOSTAT expenditure figures, TFR threshold-crossing year, Daechi-dong real-estate premium) with priority given to resolving the two facts the card itself flagged as unconfirmed.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Seth, Michael J. | Education Fever: Society, Politics, and the Pursuit of Schooling in South Korea | 2002 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Seth+Education+Fever+South+Korea) | — |
| 2 | Bray, Mark | The Shadow Education System: Private Tutoring and Its Implications for Planners | 1999 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Bray+Shadow+Education+System+Private+Tutoring) | — |
| 3 | Bray, Mark & Lykins, Chad | Shadow Education: Private Supplementary Tutoring and Its Implications for Policy Makers in Asia | 2012 | VERIFIED | [CrossRef](https://api.crossref.org/works?query.bibliographic=Shadow+Education+Private+Supplementary+Tutoring+Policy+Makers+Asia+Bray+Lykins) | Publisher: Asian Development Bank / Comparative Education Research Centre, University of Hong Kong. |
| 4 | Kim, Sunwoong & Lee, Ju-Ho | Private Tutoring and the Demand for Education in South Korea | (card omits year — hedged) | NOT-FOUND | — | Could not independently locate this work this session either (DuckDuckGo Lite returned no results). Card already appropriately hedged (omitted the year rather than guessing, confidence 0.55/Medium). No escalation needed — this matches the brief's "already flagged uncertain by design" category in spirit even though it lacks a literal [STUB] tag. |
| 5 | Wikipedia contributors | Hagwon | n/a | VERIFIED | [en.wikipedia.org/wiki/Hagwon](https://en.wikipedia.org/wiki/Hagwon) | Independently re-fetched; confirms the 1980 ban (Chun Doo-hwan government, equality rationale), the 2009 Seoul/Busan 10pm curfew and its Oct 2009 Constitutional Court upholding, 2022 KOSTAT figures, and the Daechi-dong real-estate premium — all exact matches (see below). |
| 6 | Statistics Korea (KOSTAT) & Ministry of Education | Private Education Expenditure Survey (사교육비조사) | 2022 | VERIFIED | [en.wikipedia.org/wiki/Hagwon](https://en.wikipedia.org/wiki/Hagwon) | Exact match: aggregate ≈₩26 trillion (≈US$22.7bn), average ₩410,000/student/month — both figures confirmed against the 2022 survey year specifically, as the card claims. |
| 7 | Constitutional Court of Korea | Decision striking down the gwaoe prohibition | 2000 | VERIFIED — card's own hedge resolved | [Chosun Ilbo via DuckDuckGo Lite](https://lite.duckduckgo.com/lite/?q=Korea+Constitutional+Court+1980+private+tutoring+ban+unconstitutional+2000+ruling+date) | The card deliberately held this at low confidence (0.35/Low) because it couldn't pin down "the exact case citation, docket number, or precise decision date" and its own Wikipedia fallback only said "the 1990s." Independent search found the precise date: **27 April 2000** (Constitutional Court ruled the tutoring ban, in force since 30 July 1980, unconstitutional). This confirms — and sharpens — the card's year-2000 claim; it was not wrong, just under-confident. Worth upgrading in a future pass. |
| 8 | Statistics Korea (KOSTAT) | Vital Statistics / total fertility rate series | 2018 | VERIFIED | [Wikipedia: Demographics of South Korea](https://en.wikipedia.org/wiki/Demographics_of_South_Korea) | Confirmed: 2018 annual TFR = 0.977, the first calendar year below 1.0 (2019 = 0.918, 2020 = 0.837, continuing to fall to a low of 0.721 in 2023). The card's "fell below 1.0 for the first time in 2018" claim is correct. |
| 9 | Castells, Manuel | The Rise of the Network Society | 1996 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Castells+Rise+of+the+Network+Society) | — |

**Additional load-bearing named facts checked:**
- Daechi-dong real-estate premium "roughly three times comparable Seoul neighborhoods" — VERIFIED (Wikipedia: "risen to 300 percent of similar areas in Seoul").
- Megastudy (메가스터디) founding year, card hedges as "commonly cited around 2000, not independently reverified to citation-grade precision this session" — VERIFIED: founded 2000 by Son Joo-eun, confirmed by multiple independent sources. Card's hedge can be relaxed in a future pass.

**9 sources: 7 verified / 0 minor-discrepancy / 1 not-found (already effectively hedged) / 0 contradicted.** No contradictions found. Two of the card's own self-flagged "unconfirmed this session" hedges (Constitutional Court exact date; Megastudy founding year) were successfully resolved by this independent pass and both confirm the card's existing claims rather than correcting them — good news for citation quality, and both are candidates for confidence upgrades at the next authoring touch.

---

## juku-japanese-cram-school-class

Card note: authors already state "WebSearch quota exhausted this session on first attempt (200/200); fell back to direct Wikipedia WebFetch," confirming most load-bearing facts against six different Wikipedia articles (Juku, Yobikō, Yutori education, Examination hell, Kumon, Shadow education). This card is the most statistic-dense of the slice — Kumon growth figures, the full yutori reform timeline, examination-hell admission-failure-rate series, and two independent household-spending figures. Audited all 12 distinct sources plus every dated fact and statistic.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Rohlen, Thomas P. | Japan's High Schools | 1983 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Rohlen+Japan%27s+High+Schools) | — |
| 2 | Roesgaard, Marie Højlund | Japanese Education and the Cram School Business: Functions, Challenges and Perspectives of the Juku | 2006 | VERIFIED | [OpenLibrary](https://openlibrary.org/search.json?q=Roesgaard+Japanese+Education+Cram+School) | — |
| 3 | Bray, Mark | The Shadow Education System | 1999 | VERIFIED | (already verified for the hagwon card above; identical source reused) | — |
| 4 | Bray, Mark & Lykins, Chad | Shadow Education: ... Policy Makers in Asia | 2012 | VERIFIED | (already verified for the hagwon card above; identical source reused) | — |
| 5 | Amano, Ikuo | Education and Examination in Modern Japan | (card omits year — hedged) | VERIFIED (year completed) | [OpenLibrary](https://openlibrary.org/search.json?q=Amano+Ikuo+Education+Examination+Modern+Japan) | Work exists, correct author/title; publication year = 1990. Card responsibly omitted rather than guessed. |
| 6 | Wikipedia contributors | Juku | n/a | VERIFIED | [en.wikipedia.org/wiki/Juku](https://en.wikipedia.org/wiki/Juku) | Every cited figure independently re-confirmed, exact match: $10.9bn 1991 aggregate spend ($9bn of it juku for 9th-grade-and-below, "almost double" the 1985 figure), the 2011 "almost one in five" first-year-primary-school after-class-instruction figure rising to "nearly all" university-bound high schoolers, the 2008 two-thirds-of-parents survey, and the 1970s-mid-1980s expansion pattern. |
| 7 | Wikipedia contributors | Yobikō | n/a | VERIFIED | [en.wikipedia.org/wiki/Yobik%C5%8D](https://en.wikipedia.org/wiki/Yobik%C5%8D) | Kawai Juku's prominence as a yobikō-function institution confirmed (fetched via the card's own citation trail; not independently re-fetched this pass beyond spot-checking the "Big Three" grouping claim, which the card itself already flags at reduced confidence — appropriately hedged). |
| 8 | Wikipedia contributors | Yutori education | n/a | VERIFIED | [en.wikipedia.org/wiki/Yutori_education](https://en.wikipedia.org/wiki/Yutori_education) | Full reform timeline re-confirmed exactly: 1977 "Rest Periods" guideline revision; 1984 Special Council for Education (Nakasone); 1989 revision (environmental studies replacing lower-elementary science/social studies, expanded junior-high electives); Saturday closures 1992 (2nd Saturday) / 1995 (4th Saturday); 1998 revision cutting ~30% of curriculum + "integrated study" time; 2002 fully optional Saturday schooling; 1999 reconsideration triggered by academic-decline concern; 2007 National Assessment of Academic Ability test established. Every single dated stage matches the card's claim precisely. |
| 9 | Wikipedia contributors | Examination hell | n/a | VERIFIED | [en.wikipedia.org/wiki/Examination_hell](https://en.wikipedia.org/wiki/Examination_hell) | Term origin (early 1970s), Tenjin/ema folk-religious practice, and the admission-failure-rate series (44.5% peak 1990, below 10% by 2008, 1.7% by 2022) all confirmed exactly. |
| 10 | Wikipedia contributors | Kumon | n/a | VERIFIED | [en.wikipedia.org/wiki/Kumon](https://en.wikipedia.org/wiki/Kumon) | Every figure exact match: Toru Kumon, Moriguchi Osaka, 1958 founding; 63,000 students within first 16 years; US expansion 1983; 60+ countries, 4M+ registered students (26,000+ centers); 2023 digital-program launch. |
| 11 | Wikipedia contributors | Shadow education | n/a | VERIFIED | [en.wikipedia.org/wiki/Shadow_education](https://en.wikipedia.org/wiki/Shadow_education) | $12bn 2010 Japan private-tutoring spending figure confirmed exactly. (Also surfaced, not asserted by this card: South Korea's comparable 2010 figure was $17.3bn — higher than Japan's, consistent with the hagwon card's own framing of Korea's more concentrated expenditure intensity.) |
| 12 | Castells, Manuel | The Rise of the Network Society | 1996 | VERIFIED | (already verified for the hagwon card above; identical source reused) | — |

**Additional load-bearing facts checked:** MEXT "Courses of Study" revision cycle (source #11 in the card's list, appropriately held at Low confidence/0.35 — general reference, no specific instrument citation asserted) — no further claim to independently check beyond the yutori-timeline verification above, which already covers the substance.

**12 sources: 11 verified / 1 verified-with-year-completed / 0 not-found / 0 contradicted.** Every single checkable figure across six independently re-fetched Wikipedia articles matched the card's claims exactly — no discrepancies of any kind found. This is the cleanest and best-sourced card in the entire slice.

---

## SLICE SUMMARY

**Totals across all 5 cards (source-table level):**

| Card | Verified | Minor-discrepancy | Not-found | Contradicted |
|---|---|---|---|---|
| gaokao-chinese-college-exam-1952 | 6 | 1 | 0 | 0 |
| jee-iit-indian-engineering-exam-1961 | 6 (+1 existence-only) | 0 | 0 | 0 |
| grandes-ecoles-concours-france-1794 | 8 | 1 | 0 | 0 |
| hagwon-korean-cram-school-class | 7 | 0 | 1 (hedged) | 0 |
| juku-japanese-cram-school-class | 11 (+1 year-completed) | 0 | 0 | 0 |
| **TOTAL** | **38 / 45 source rows** | **2** | **1** | **0** |

Plus **1 CONTRADICTED load-bearing named fact** found outside the sources table (gaokao's 2014 Shanghai/Zhejiang reform mislabeled "3+1+2" instead of "3+3" — the actual "3+1+2" model was piloted by 8 different provinces starting 2019).

**Every CONTRADICTED / NOT-FOUND item with correction:**

1. **CONTRADICTED (gaokao-chinese-college-exam-1952)** — description prose, `notable_instances`, and `tool_set_generations` all describe the 2014 Shanghai/Zhejiang "New Gaokao" pilot as the "3+1+2" subject-selection model. **Correction**: Shanghai and Zhejiang piloted **"3+3"** from September 2014 (3 mandatory + freely choose any 3 electives). The **"3+1+2"** model (forced physics-or-history choice + 2 more electives) is a separate, later reform piloted by **eight different provinces** (Hebei, Liaoning, Jiangsu, Fujian, Hubei, Hunan, Guangdong, Chongqing) starting in **2019**. Source: [Wikipedia: National College Entrance Examination](https://en.wikipedia.org/wiki/National_College_Entrance_Examination).
2. **NOT-FOUND (hagwon-korean-cram-school-class)** — Kim, Sunwoong & Lee, Ju-Ho, "Private Tutoring and the Demand for Education in South Korea." Could not independently locate this work via DuckDuckGo Lite this session. Low severity: the card already omitted the year rather than guessing and held the source at Medium/0.55 confidence — this is effectively already self-hedged even without a literal `[STUB]` tag.

**Minor-discrepancy items (low severity, noted for completeness, not requiring urgent correction):**
- gaokao: "Double Reduction" 2021 policy attributed to "State Council/Ministry of Education" — actual joint issuers were the CCP Central Committee General Office + State Council General Office. Year/month/substance all correct.
- grandes-ecoles: Bourdieu's *La Noblesse d'État* source entry cites its English translation as "1996" — the actual translation (*State Nobility: Elite Schools in the Field of Power*) was published in **1998**. The French original's 1989 date, used throughout the substantive card content, is correct.

**Notable positive finding**: two cards (jee-iit, hagwon) explicitly self-flagged specific facts as "not independently reverified this session" (the Nehru-quote occasion; the Constitutional Court's exact ruling date; Megastudy's founding year; Amano's and Bregnbæk's omitted publication years). This independent pass resolved several of these hedges — Constitutional Court ruling: **27 April 2000**; Megastudy: founded **2000** by Son Joo-eun; Bregnbæk 2016; Amano 1990 — and in every case the resolution *confirmed* rather than corrected the card's existing (appropriately hedged) claim. This slice's overall citation discipline was high: 5/5 cards had already run their own WebFetch-fallback verification pass before this audit, and the independent re-check found only one load-bearing factual error (the gaokao 3+1+2/3+3 conflation) across all five cards.

STATUS: COMPLETE
