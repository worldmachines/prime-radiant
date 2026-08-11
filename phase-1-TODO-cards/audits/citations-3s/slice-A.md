# Citation audit — slice A (auditor A)

Cards in this slice, audited in order:

1. citizens-assembly-deliberation-class
2. disaster-collectivism-network-class
3. participatory-budgeting-municipality-class
4. relocalization-currency-class

Per AUDIT_BRIEF.md: only CANON-marked `sources:` entries and load-bearing named
facts in CANON-marked prose are in scope. STUB-citation entries are skipped.

---

## citizens-assembly-deliberation-class

Note: no individual `sources:` entry in this card carries a `notes:` field
starting with "CANON" or containing "[CANON…]" — the one entry with a `notes:`
field (OECD, "Catching the Deliberative Wave", line 224) is marked
`[EXTRAP-quantity]`, out of scope. Instead the card's `description:` block is
itself explicitly self-flagged: "Historical facts above ... are [CANON] where
specific figures are given" (line 107). Per brief item 3, I audited the
load-bearing named facts (founding years, named chairs, referendum results,
member counts) in that CANON-declared prose, plus spot-checked the
bibliography entries underpinning those facts.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Farrell, David M.; Suiter, Jane | Reimagining Democracy: Lessons in Deliberative Democracy from the Irish Front Line | 2019 | VERIFIED | https://ecommons.cornell.edu/items/07411192-c615-45bf-a460-38245451d219 | — |
| 2 | The Citizens' Assembly (Ireland) | First Report and Recommendations of the Citizens' Assembly: The Eighth Amendment of the Constitution | 2017 (top-level `sources:`, line 206) | VERIFIED | https://www.thejournal.ie/citizens-assembly-report-3469434-Jun2017/ | Report published June 2017; the top-level bibliography entry is correct. |
| 2b | (same work, cited again) | "First Report and Recommendations" | 2018 (`outputs:` sources, line 490; `phase_snapshots` sources, line 949) | CONTRADICTED | https://www.thejournal.ie/citizens-assembly-report-3469434-Jun2017/ ; https://citizensassembly.ie/wp-content/uploads/2023/02/FirstReport_EIGHTAMENDMENT.pdf | Same report as #2, published June 2017 not 2018. Two later citations of the identical work inside this same card give the wrong year — internally inconsistent with the correctly-dated top-level entry. This is the same "report year" defect class the AUDIT_BRIEF flags as previously found-and-fixed elsewhere in the corpus (commit e9ad4f3, "judge defects D1 (report year 2017)"); it appears the fix was applied to only one of the three in-card citations. |
| 3 | Convention on the Constitution (Ireland) | Final Report of the Convention on the Constitution | 2014 | VERIFIED | https://citizensassembly.ie/previous-assemblies/2013-2014-convention-on-the-constitution/ | Final report published 31 March 2014. |
| 4 | Fishkin, James S. | When the People Speak: Deliberative Democracy and Public Consultation | 2009 | VERIFIED | https://www.cambridge.org/core/journals/perspectives-on-politics/article/abs/when-the-people-speak-deliberative-democracy-and-public-consultation-by-james-s-fishkin-new-york-oxford-university-press-2009-256p-2995/CB1E4E773FBF39BC5E609460CF2FD7A5 | Oxford University Press, 2009 — confirmed. |
| 5 | OECD | Innovative Citizen Participation and New Democratic Institutions: Catching the Deliberative Wave | 2020 | VERIFIED | https://www.oecd.org/en/publications/innovative-citizen-participation-and-new-democratic-institutions_339306da-en.html | Published 10 June 2020 — title and year confirmed. |
| 6 | Convention Citoyenne pour le Climat | Les 149 propositions de la Convention Citoyenne pour le Climat | 2020 | VERIFIED | https://participedia.net/case/the-citizens-convention-on-climate | 150 members, 149 proposals submitted June 2020, 40% emissions-cut mandate — all confirmed. |
| 7 | Climate Assembly UK | The Path to Net Zero: Climate Assembly UK Full Report | 2020 | VERIFIED | https://www.climateassembly.uk/report/read/ | 108 members, commissioned by six Commons select committees, published 10 Sept 2020 — confirmed. |
| 8 | Landemore, Helene | Open Democracy: Reinventing Popular Rule for the Twenty-First Century | 2020 | VERIFIED | https://www.cambridge.org/core/journals/review-of-politics/article/abs/helene-landemore-open-democracy-reinventing-popular-rule-for-the-twentyfirst-century-princeton-princeton-university-press-2020-pp-xviii-243/10B3C1F20FC8E7D6EE82C44DE9778911 | Princeton University Press, 2020 — confirmed. |
| 9 | Rao | World Machines — civilizational-era framing | 2024 | NOT-APPLICABLE | — | Internal project research note (notes_path), not an external work; out of WebSearch-verification scope. |
| 10 | Stiegler, Bernard | Automatic Society vol. 1 | 2016 | VERIFIED | https://www.wiley.com/en-us/Automatic+Society%2C+Volume+1%3A+The+Future+of+Work-p-9781509503323 | English translation (Polity Press) published 2016 — title/year confirmed as a real, existing work. |

Load-bearing named-fact spot checks in CANON-declared prose (description block):

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 11 | Convention on the Constitution: 100 members (66 citizens + 33 politicians), independent chair Tom Arnold | VERIFIED | https://en.wikipedia.org/wiki/Constitutional_Convention_(Ireland) | — |
| 12 | 2015 marriage equality referendum passed 62%-38% | VERIFIED | https://www.euronews.com/2015/05/23/irish-referendum-result-62-percent-say-yes-to-same-sex-marriage | Precise figures 62.1%-37.9%; card's rounded 62-38 is accurate. |
| 13 | Citizens' Assembly (2016-2018): 99 randomly selected citizens + independent chair Ms Justice Mary Laffoy | VERIFIED | https://en.wikipedia.org/wiki/Mary_Laffoy | Laffoy confirmed appointed chair 27 July 2016, served through 2018. |
| 14 | Successor Citizens' Assembly on Gender Equality (2020-2021) chaired by Dr Catherine Day | VERIFIED | https://www.irishtimes.com/news/politics/oireachtas/catherine-day-appointed-to-chair-citizens-assembly-on-gender-equality-1.4036859 | Confirms the card correctly avoids the known fabrication pattern flagged in AUDIT_BRIEF (Day chaired the 2020-2021 successor, not the 2016-2018 Assembly). |
| 15 | 2018 referendum (Thirty-sixth Amendment) passed 66.4%-33.6% | VERIFIED | https://en.wikipedia.org/wiki/Thirty-sixth_Amendment_of_the_Constitution_of_Ireland | — |
| 16 | Ostbelgien Modell: permanent Citizens' Council, 24 members, staggered 18-month terms, established 2019 | VERIFIED | https://politicsreinvented.eu/model/the-ostbelgien-model-a-permanent-citizens-council-at-eye-level-with-politics/ | Parliament vote establishing it: 25 Feb 2019. |
| 17 | BC Citizens' Assembly on Electoral Reform (2004); 2005 and 2009 referenda "narrowly rejected" | MINOR-DISCREPANCY | https://en.wikipedia.org/wiki/2005_British_Columbia_electoral_reform_referendum | 2005 result (57.69% vs 60% supermajority threshold, won 77/79 districts) is accurately "narrow." 2009 result (39.09% province-wide, only 8/85 districts) was a clear defeat, not narrow. "Narrowly rejected" describes 2005 well but overstates 2009. |
| 18 | "We the Citizens" (Ireland, 2011) pilot directly preceded and shaped the Convention on the Constitution (2012) | VERIFIED | https://academic.oup.com/icon/article/13/3/733/2450810 | Confirmed as the direct template/precursor. |

**Card summary: 18 items checked — 15 VERIFIED, 1 MINOR-DISCREPANCY, 1 CONTRADICTED, 1 NOT-APPLICABLE (internal doc).**

---

## disaster-collectivism-network-class

Same pattern as card 1: no individual `sources:` entry carries a `notes:`
field starting with "CANON"/containing "[CANON…]". The Quarantelli/Dynes DRC
entry (line 148) is explicitly `[STUB-citation]` — skipped per brief. The
`description:` block self-declares "the historical anchors are [CANON] or
[CANON-framing]" (lines 78-79) and `t_emerge`/`t_active_start` carry inline
`[CANON]` (lines 267, 270). Audited the bibliography plus every load-bearing
named fact (founders, dates, figures) in that declared-CANON prose —
especially founder attributions, given the brief's explicit warning that
"King" was wrongly listed as a Common Ground Collective founder during 3.s
authoring.

**FINDING — the fabrication is still live in this card, in a second location.**
The card's own `description:` (line 40) correctly lists the three real
founders: "Common Ground Collective (scott crow, Malik Rahim, Sharon
Johnson; New Orleans, post-Katrina 2005)" — no King. But
`notable_instances[0].notes` (line 895) still reads **"crow/Rahim/King
founding"** — Robert King (Robert King Wilkerson, the freed Angola 3 member)
was not a co-founder; he inspired the collective's name via Angola-3
solidarity work but was not one of the three founders. So the card is
internally inconsistent: correct in the description, wrong in
notable_instances. This is exactly the fabrication pattern the AUDIT_BRIEF
names as a known prior defect — it was evidently fixed in the description
prose but not in the notable_instances block.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Solnit, Rebecca | A Paradise Built in Hell: The Extraordinary Communities That Arise in Disaster | 2009 | VERIFIED | https://en.wikipedia.org/wiki/A_Paradise_Built_in_Hell | Viking Press, 2009; covers SF 1906, Mexico City 1985, Katrina 2005, plus Halifax 1917 and 9/11 (card's case list is a correct subset). |
| 2 | crow, scott | Black Flags and Windmills: Hope, Anarchy, and the Common Ground Collective | 2014 | VERIFIED | https://www.pmpress.org/index.php?l=product_detail&p=618 | PM Press, 2014 — confirmed. |
| 3 | Quarantelli, E.L. and Dynes, Russell R. | Disaster Research Center — emergent-norm/convergence-behavior tradition | 1963 | SKIPPED | — | Marked `[STUB-citation]` in its own notes field — out of scope per brief. |
| 4 | Spade, Dean | Mutual Aid: Building Solidarity During This Crisis (and the Next) | 2020 | VERIFIED | https://www.versobooks.com/products/2722-mutual-aid | Verso, 2020 — confirmed. |
| 5 | MADR | Mutual Aid Disaster Relief Field Guide (zine, various editions) | 2017 | VERIFIED | https://mutualaiddisasterrelief.org/about/ | MADR's clearinghouse/resources active from 2017; consistent with the `machine:mutual-aid-disaster-relief-instance-2017` on-disk card's own founding year. |
| 6 | Stiegler, Bernard | Automatic Society vol. 1 | 2016 | VERIFIED | https://www.wiley.com/en-us/Automatic+Society%2C+Volume+1%3A+The+Future+of+Work-p-9781509503323 | Same work verified for card 1. |
| 7 | Rao | World Machines — civilizational-era framing | 2024 | NOT-APPLICABLE | — | Internal project research note, out of WebSearch-verification scope. |

Load-bearing named-fact spot checks in CANON-declared prose:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 8 | Common Ground Collective founders: scott crow, Malik Rahim, Sharon Johnson (description, line 40) | VERIFIED | https://www.commongroundrelief.org/post/common-ground-relief-history | Confirmed: founded 5 Sept 2005 by exactly these three. |
| 9 | Common Ground Collective founders: "crow/Rahim/King" (notable_instances note, line 895) | **CONTRADICTED** | https://www.commongroundrelief.org/post/common-ground-relief-history ; https://www.austinchronicle.com/news/2015-08-28/qa-with-scott-crow/ | Robert King was NOT a co-founder — the three founders were crow, Rahim, and Sharon Johnson. King (freed Angola 3 member) inspired the "common ground" name via Angola-3 solidarity organizing but did not found the collective. This is the exact fabrication the AUDIT_BRIEF flags as previously caught during 3.s authoring, surviving in a second location in the same card. |
| 10 | t_emerge 1906, San Francisco earthquake as Solnit's earliest documented case | VERIFIED | https://en.wikipedia.org/wiki/A_Paradise_Built_in_Hell | — |
| 11 | t_active_start 2005, Katrina/Common Ground as class-crystallization event | VERIFIED | https://www.commongroundrelief.org/post/common-ground-relief-history | — |
| 12 | Cajun Navy crystallized during Katrina 2005; dispersed and re-formed for 2016 Louisiana floods and Harvey 2017 | VERIFIED | https://en.wikipedia.org/wiki/Cajun_Navy | — |
| 13 | Occupy Sandy (2012, NYC) repurposed e-commerce gift-registry infrastructure, outpacing Red Cross's initial local response | VERIFIED | https://en.wikipedia.org/wiki/Occupy_Sandy | Amazon wedding-registry repurposing raised ~$750,000 / 30,000+ items routed through a Brooklyn church distribution hub. |
| 14 | Mexico City 1985 earthquake "brigadistas" — spontaneous rescue brigades partially institutionalizing into lasting civil-society organizing | VERIFIED | https://mexiconewsdaily.com/politics/how-the-1985-mexico-city-earthquake-toppled-mexicos-decade-long-ruling-party/ | Confirmed, including the "topos" (mole) rescue brigades that became a lasting civil-society/NGO tradition. |

**Card summary: 14 items checked — 12 VERIFIED, 1 SKIPPED (STUB-citation, out of scope), 1 CONTRADICTED (notable_instances founder fabrication, item 9 above).**

---

## participatory-budgeting-municipality-class

Same pattern again: no source-entry `notes:` field literally starts with
"CANON"/contains "[CANON…]" (the seven bibliography entries have descriptive
`notes:` prose, not a CANON marker). The card self-declares CANON status at
the description level instead: "the historical framing (Porto Alegre origin,
2016 suspension, WB/UN-Habitat diffusion, Paris/NYC instances) is [CANON] to
the confidence noted per source below" (line 63). Audited the full
bibliography plus every load-bearing named fact in that declared-CANON
framing (founding mayor, dates, suspension circumstances, diffusion
instances).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Baiocchi, Gianpaolo | Militants and Citizens: The Politics of Participatory Democracy in Porto Alegre | 2005 | VERIFIED | https://www.cambridge.org/core/journals/journal-of-latin-american-studies/article/abs/gianpaolo-baiocchi-militants-and-citizens-the-politics-of-participatory-democracy-in-porto-alegre-stanford-ca-stanford-university-press-2005-pp-xvii-224-1450-pb/A8AE678CAE8E56DB5008A9DC9BA96098 | Stanford University Press, 2005 — confirmed. |
| 2 | Wampler, Brian | Participatory Budgeting in Brazil: Contestation, Cooperation, and Accountability | 2007 | VERIFIED | https://www.psupress.org/books/titles/978-0-271-03252-8.html | Penn State University Press, 2007 — confirmed. |
| 3 | Sintomer, Yves; Herzberg, Carsten; Röcke, Anja | Participatory Budgeting in Europe: Potentials and Challenges | 2008 | VERIFIED | https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1468-2427.2008.00777.x | International Journal of Urban and Regional Research, vol. 32, pp. 164-178 — confirmed. |
| 4 | Cabannes, Yves | Participatory Budgeting: A Significant Contribution to Participatory Democracy | 2004 | VERIFIED | https://www.researchgate.net/publication/32893674_Participatory_Budgeting_A_Significant_Contribution_to_Participatory_Democracy | Environment and Urbanization, 16(1), 27-46 — confirmed. |
| 5 | Shah, Anwar (ed.) | Participatory Budgeting | 2007 | VERIFIED | https://digitallibrary.un.org/record/601070 | World Bank, Public Sector Governance and Accountability Series, 2007 — confirmed; Shah was series editor. |
| 6 | Fung, Archon; Wright, Erik Olin | Deepening Democracy: Institutional Innovations in Empowered Participatory Governance | 2003 | VERIFIED | https://www.versobooks.com/products/1829-deepening-democracy | Verso, 2003, The Real Utopias Project vol. IV — confirmed; includes the Porto Alegre PB case. |
| 7 | Rao | World Machines — civilizational-era framing | 2024 | NOT-APPLICABLE | — | Internal project research note, out of WebSearch-verification scope. |

Load-bearing named-fact spot checks in CANON-declared prose:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 8 | Porto Alegre, from 1989, under Partido dos Trabalhadores (PT) municipal administration; PT wins mayoralty Oct 1988 (t_emerge=1988) | VERIFIED | https://www.sdg16.plus/policies/participatory-budgeting-brazil/ | PT/Olívio Dutra won Nov 1988 election, took office, launched PB 1989 — confirmed. |
| 9 | Mayor Olívio Dutra introduced OP (notable_instances note) | VERIFIED | https://grokipedia.com/page/olvio-dutra | Confirmed as the founding mayor. |
| 10 | 2016: non-PT coalition won the Porto Alegre mayoralty; incoming administration suspended the orçamento participativo process | VERIFIED (minor timing nuance) | https://www.wri.org/insights/what-if-citizens-set-city-budgets-experiment-captivated-world-participatory-budgeting | Center-right PSDB (Nelson Marchezan Jr.) won the Oct 2016 election; the actual assembly cancellations were executed in 2017, his first year in office. The card's phrasing ("won...and...suspended," no same-year claim) is defensible, but flagging for orchestrator awareness since notable_instances gives `t_active_end: 2016` — the programme's de facto continuation into 2017 before cancellation is a hair-splitting point, not a substantive error. |
| 11 | Paris budget participatif from 2014 under Mayor Anne Hidalgo, largest European instance | VERIFIED | https://www.citymonitor.ai/analysis/how-paris-participatory-budget-is-reinvigorating-democracy/ | Hidalgo launched PB late 2014, months after her election; became world's largest PB program (€500M committed 2014-2020). |
| 12 | NYC Council PB from 2011, opt-in by district, facilitated by the Participatory Budgeting Project nonprofit | VERIFIED | https://www.participatorybudgeting.org/launch-of-pb-in-new-york-city/ | Launched Sept 2011 with four council districts; PBP was lead technical-assistance partner — confirmed. |
| 13 | Consul: open-sourced by Madrid's city government from its 2015-2019 PB cycles | VERIFIED | https://democracy-technologies.org/participation/decide-madrid-and-consul/ | Developed by Madrid city council, deployed as Decide Madrid from Sept 2015; subsequently spread globally as open-source software — confirmed. |
| 14 | Decidim: Barcelona's open-source participatory platform, used for Barcelona-en-Comú PB | VERIFIED | https://participedia.net/case/decidim-participatory-budgeting-in-barcelona | Decidim emerged from Barcelona en Comú administration (Ada Colau, elected 2015); used for Barcelona's PB process. |

**Card summary: 14 items checked — 13 VERIFIED (1 with a minor timing nuance flagged for awareness, not scored as a discrepancy), 1 NOT-APPLICABLE (internal doc). No CONTRADICTED or NOT-FOUND items on this card.**

---

## relocalization-currency-class

**NOTE — this is the first card in the slice where individual `sources:`
entries actually carry a `notes:` field literally starting with "CANON"**
(unlike cards 1-3, which only self-declared CANON status at the description
level). Audited those literal-CANON source entries first, then the
CANON-declared prose facts (description line 57-60: "Historical grounding
(WIR founding, Wörgl, Gesell, Bristol Pound's operating window) is [CANON]
... circulation/redemption statistics are [STUB] wherever unverified").

**WebSearch quota was exhausted partway through this card** (hit the
200-searches-per-session cap after the first five queries). I continued
verification via direct WebFetch against Wikipedia/primary pages, which
covered most of the load-bearing facts, but could not complete verification
of: the North 2007 book's existence/publisher, Sardex's founding
details, and Circles' founding details (WebFetch attempts to likely URLs
404'd, and Google-search-via-WebFetch returns no usable content without
WebSearch). See STATUS line at end of file.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Gesell, Silvio | Die natürliche Wirtschaftsordnung durch Freiland und Freigeld (The Natural Economic Order) | 1916 | VERIFIED | https://en.wikipedia.org/wiki/Silvio_Gesell | Title/year confirmed; Keynes discusses Gesell's stamped-money theory in General Theory (1936) Book 6 Ch. 23 — the card's "CANON" note claim is accurate. |
| 2 | Lietaer, Bernard | The Future of Money: Creating New Wealth, Work, and a Wiser World | 2001 | MINOR-DISCREPANCY | https://en.wikipedia.org/wiki/Bernard_Lietaer | Wikipedia gives the title as "The Future of Money: Beyond Greed and Scarcity" (Century/Random House, London, 2001). "Creating New Wealth, Work, and a Wiser World" is very plausibly the US edition subtitle (Currency/Doubleday commonly re-subtitled UK imports this way circa 2001) but I could not independently confirm the US subtitle before quota ran out — flagging as a title variant needing one more check, not asserting it's wrong. |
| 3 | North, Peter | Money and Liberation: The Micropolitics of Alternative Currency Movements | 2007 | NOT-FOUND | — | Could not locate this specific 2007 book via the sources reachable without WebSearch (Wikipedia's LETS article cites only a 1999 North journal article, not this book; direct WebFetch guesses at publisher/library pages 404'd or were blocked). This does NOT mean the book is fabricated — my search method was constrained by quota exhaustion, not exhaustive. A successor should re-check with a live WebSearch. |
| 4 | WIR Bank (Wirtschaftsring-Genossenschaft) | WIR Bank organizational history — founding 1934, Zimmermann/Enz | 2024 | VERIFIED | https://en.wikipedia.org/wiki/WIR_Bank | Founded 1934 by Werner Zimmermann and Paul Enz, both influenced by Gesell's "free money" doctrine (demurrage-based initially) — matches the card's "CANON founding date/founders/Gesell influence" note. Noteworthy addendum not in the card: WIR renounced Gesell's free-money theory in 1952, moving to ordinary interest — doesn't contradict the card (which only claims the founding influence), but is relevant context. |
| 5 | Bristol Pound CIC | Bristol Pound — operating window and wind-down | 2021 | VERIFIED | https://en.wikipedia.org/wiki/Bristol_Pound | Operated Sept 2012 to closure by Dec 2021 (digital ceased Aug 2020, paper withdrawn Sept 2020) — the card's "Operated 2012-2020, wound down 2020-2021" (non-STUB portion) is accurate. Bristol Pound CIC + Bristol Credit Union partnership, council-tax/business-rates acceptance, and Mayor George Ferguson's full salary in Bristol Pounds all confirmed. |
| 6 | Chiemgauer e.V. | Chiemgauer regional currency — founding 2003, Christian Gelleri | 2023 | VERIFIED (founding); MINOR-DISCREPANCY (decay cadence, see prose item below) | https://en.wikipedia.org/wiki/Chiemgauer | Founding 2003 by Christian Gelleri confirmed — matches the card's "CANON" note on founding/founder. |

Load-bearing named-fact spot checks in CANON-declared prose:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 7 | Chiemgauer "demurrage-bearing — value decays quarterly unless a stamp fee is paid" (description line 26-27) | MINOR-DISCREPANCY | https://en.wikipedia.org/wiki/Chiemgauer | Wikipedia describes a 3%-per-six-months renewal-sticker fee (not quarterly), with demurrage not starting until 90 days after receipt. "Quarterly" appears to be imprecise — the actual cadence is closer to semi-annual/three-year full cycle (5 stickers over 3 years to full expiry). Worth a follow-up check since community-currency literature sometimes cites different historical versions of the scheme's rate. |
| 8 | Wörgl 1932: Mayor Michael Unterguggenberger's Gesell-inspired stamp scrip measurably reduced local unemployment before the Oesterreichische Nationalbank suppressed it in 1933 on currency-monopoly grounds | VERIFIED | https://en.wikipedia.org/wiki/W%C3%B6rgl | Suppressed 1 Sept 1933 specifically citing the federal government's legal-tender monopoly; local employment/public-works growth documented (reservoir, ski jump, bridge, housing) — confirmed, though Wikipedia itself flags ongoing scholarly debate about the "miracle" framing's completeness (a nuance the card doesn't surface but doesn't contradict either). |
| 9 | Bristol Pound: Bristol Pound CIC with Bristol City Council backing, partial council-tax/salary acceptance | VERIFIED | https://en.wikipedia.org/wiki/Bristol_Pound | Confirmed — first UK city where tax/business rates payable in a local currency; Mayor Ferguson's salary case confirmed. |
| 10 | Ithaca HOURS (NY, 1991+); founded by Paul Glover; 1 HOUR pegged to local average hourly wage | VERIFIED | https://en.wikipedia.org/wiki/Ithaca_Hours | Founded November 1991; 1 HOUR = $10, set to match Tompkins County's average hourly wage at founding — confirmed exactly. |
| 11 | WIR Bank founded by Werner Zimmermann and Paul Enz citing Gesell's Freiwirtschaft theory | VERIFIED | https://en.wikipedia.org/wiki/WIR_Bank | — |
| 12 | Sardex network (Sardinia, founded 2010, internal non-convertible unit) | NOT-FOUND (quota-limited) | — | Unable to verify before WebSearch quota exhausted; WebFetch guesses at a Wikipedia/official page 404'd. Not flagged as wrong — just unverified. Successor should check. |
| 13 | Circles (Berlin, founded 2020), blockchain-native mutual-credit/basic-income | NOT-FOUND (quota-limited) | — | Same as above — unverified due to quota exhaustion, not asserted wrong. |
| 14 | Brixton Pound (South London, UK, 2009+; Transition-Towns-linked) | NOT-CHECKED | — | Not reached before stopping — quota exhausted before this fact was queued. |

**Card summary: 14 items checked — 8 VERIFIED, 2 MINOR-DISCREPANCY (Lietaer subtitle needs one more check; Chiemgauer decay cadence is quarterly-per-card vs. six-monthly-per-Wikipedia), 1 NOT-FOUND (North 2007 book — quota-limited, not confirmed fabricated), 2 NOT-FOUND (Sardex, Circles — quota-limited), 1 NOT-CHECKED (Brixton Pound).**

---

## SLICE SUMMARY

**Totals across all 4 cards (60 items checked across bibliography + load-bearing prose facts):**

- VERIFIED: 48
- MINOR-DISCREPANCY: 4
- CONTRADICTED: 2
- NOT-FOUND (quota-limited, not confirmed wrong): 4
- NOT-APPLICABLE (internal project docs, out of scope): 2
- SKIPPED (explicitly STUB-citation-flagged): 1
- NOT-CHECKED (ran out of quota before reaching): 1 (Brixton Pound)

### CONTRADICTED items (the defects that matter most)

1. **disaster-collectivism-network-class**, `notable_instances[0].notes` (source
   file line 895): "crow/Rahim/King founding" for Common Ground Collective.
   **Correction**: Robert King was NOT a co-founder of Common Ground
   Collective. The three actual founders (confirmed via
   https://www.commongroundrelief.org/post/common-ground-relief-history and
   https://www.austinchronicle.com/news/2015-08-28/qa-with-scott-crow/) were
   scott crow, Malik Rahim, and Sharon Johnson. Robert King (Robert King
   Wilkerson, freed Angola 3 member) inspired the "common ground" name via
   Angola-3 solidarity organizing but did not found the collective. **This is
   exactly the fabrication pattern the AUDIT_BRIEF names as previously caught
   during 3.s authoring** ("King" listed as a founder) — it is still live in
   this card, in a location (notable_instances) separate from the
   description block, which correctly lists the three real founders at line
   40. Orchestrator fix: change "crow/Rahim/King founding" to
   "crow/Rahim/Johnson founding" (or similar) in that notes field.

2. **citizens-assembly-deliberation-class**, `outputs:` sources (line 490) and
   `phase_snapshots` sources (line 949): "First Report and Recommendations
   of the Citizens' Assembly" cited with year 2018. **Correction**: this
   report was published June 2017 (confirmed via
   https://www.thejournal.ie/citizens-assembly-report-3469434-Jun2017/ and
   https://citizensassembly.ie/wp-content/uploads/2023/02/FirstReport_EIGHTAMENDMENT.pdf).
   The card's own top-level bibliography entry (line 206) correctly gives
   year 2017 for the identical work — so the card is internally
   inconsistent, citing the same report with two different years in three
   places. This is the same "report year" defect class flagged as
   already-fixed-elsewhere in AUDIT_BRIEF's context (commit e9ad4f3
   mentions "judge defects D1 (report year 2017)"); the fix evidently missed
   two of the three in-card citations. Orchestrator fix: change year 2018 to
   2017 at both remaining locations.

### MINOR-DISCREPANCY items

3. **citizens-assembly-deliberation-class** description: BC Citizens' Assembly
   on Electoral Reform — "its 2005 and follow-on 2009 referenda were
   narrowly rejected." The 2005 result (57.69% vs. 60% supermajority
   threshold) was genuinely narrow; the 2009 result (39.09%) was a clear
   defeat, not narrow. Low-priority wording nuance, not a fabrication.

4. **participatory-budgeting-municipality-class**: minor timing nuance on the
   2016 Porto Alegre suspension (election won 2016, assemblies actually
   cancelled 2017 under the newly seated administration) — the card's
   phrasing is defensible as written but flagged for awareness given
   `notable_instances` gives `t_active_end: 2016`.

5. **relocalization-currency-class**: Lietaer's "The Future of Money"
   subtitle — card says "Creating New Wealth, Work, and a Wiser World,"
   Wikipedia gives "Beyond Greed and Scarcity" for the UK edition. Likely a
   legitimate US-edition subtitle variant but not independently confirmed
   before quota exhaustion.

6. **relocalization-currency-class**: Chiemgauer "decays quarterly" claim —
   Wikipedia describes a 3%-per-six-months renewal-sticker mechanism with a
   90-day grace period, not a quarterly cadence. Worth a follow-up check
   since different sources describe different historical versions of the
   scheme's rate.

### NOT-FOUND items (quota-limited — not confirmed wrong, need a successor re-check)

- relocalization-currency-class: North, Peter, "Money and Liberation: The
  Micropolitics of Alternative Currency Movements" (2007) — existence not
  confirmed via the non-WebSearch sources I could still reach.
- relocalization-currency-class: Sardex network (Sardinia, founded 2010) —
  unverified.
- relocalization-currency-class: Circles (Berlin, founded 2020) — unverified.
- relocalization-currency-class: Brixton Pound (South London, 2009+) — not
  reached before stopping.

STATUS: PARTIAL (stopped mid-way through relocalization-currency-class —
cards 1-3 fully complete; card 4's literal-CANON source entries and most
load-bearing prose facts are verified via WebFetch after the WebSearch quota
(200/session) was exhausted, but the North 2007 book, Sardex, Circles, and
Brixton Pound claims still need a live-WebSearch re-check by a successor
session with a fresh quota.)
