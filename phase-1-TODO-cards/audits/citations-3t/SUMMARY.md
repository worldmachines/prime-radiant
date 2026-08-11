# Citation audit synthesis — 3.t batch (§1.7.f), 2026-08-10

Five parallel Sonnet auditors (slices F–J, method in `AUDIT_BRIEF.md`'s 3.t-batch
addendum), all five STATUS lines COMPLETE. Per-item detail lives in
`slice-{F..J}.md`; this file is the orchestrator's synthesis + fix queue for
the citation-fix session, matching the format of `citations-3s/SUMMARY.md`.

## Headline

~360 items checked across all 25 cards of the 3.t batch (11 calendar/festival
orphans + 14 session-3.t-proper cards): 0 fabrications, 1 contradicted
statistic. This is a markedly cleaner result than 3.s's base rate (9 distinct
CONTRADICTED facts / 2 outright fabrications across ~217 items) -- no wrongly
attributed founder/chair/role fabrication of the Common-Ground-Collective or
Catherine-Day class turned up anywhere in this batch. The defects found were
almost entirely MINOR-DISCREPANCY grade plus one already-self-flagged figure
that stayed genuinely unverifiable after a real search attempt.

## Totals

| Slice | Cards | Items checked | VERIFIED | MINOR-DISCREPANCY | NOT-FOUND | CONTRADICTED |
|---|---|---|---|---|---|---|
| F | gregorian-calendar-1582, hijri-islamic-calendar-622, hindu-vedic-panchanga-calendar-class, mayan-long-count-calendar-class, chinese-lunisolar-calendar-class | 90 | 87 | 3 | 0 | 0 |
| G | persian-jalali-calendar-1079, ethiopian-coptic-calendar-class, hebrew-jewish-calendar-class, olympic-games-modern-1896, fifa-world-cup-1930 | 47 sources + load-bearing facts | 45 sources (+facts) | 2 sources + 1 load-bearing | 0 | 1 |
| H | kumbh-mela-12-yearly-class, hajj-saudi-administration-class, eid-al-fitr-coordination-class, lunar-new-year-coordination-class, carnival-rio-trinidad-class | 69 | 62 | 1 | 1 | 0 |
| I | day-of-the-dead-dia-de-muertos-class, hollywood-studio-system-1920, bollywood-mumbai-cinema-1913, nollywood-nigerian-cinema-1992, hong-kong-cinema-shaw-1958 | 63 | 52 | 8 | 0 | 0 |
| J | k-pop-trainee-system-sm-1995, italian-cuisine-substrate-class, chinese-cuisine-eight-regional-substrate-class, indian-mughlai-cuisine-substrate-class, japanese-washoku-substrate-class | 65 sources + 26 load-bearing = 91 | 89 | 1 | 0 (2 unresolved, hedged) | 0 |

Totals across all five slices: ~360 items -- 335 VERIFIED, ~16
MINOR-DISCREPANCY, 1 NOT-FOUND (plus 2 lower-stakes unresolved, already
hedged), 1 distinct CONTRADICTED fact. (`nollywood-nigerian-cinema-1992`'s
two judge-flagged year suspicions -- McCall 2004/*Transition*, Haynes & Okome
1995 -- were already resolved earlier in this session per the AUDIT_BRIEF
addendum and are not re-counted here.)

Clean cards (zero defects found): hindu-vedic-panchanga-calendar-class (14/14),
mayan-long-count-calendar-class (19/19, "the most thoroughly and accurately
cited card in the slice"), ethiopian-coptic-calendar-class (10/10),
hebrew-jewish-calendar-class (10/10), fifa-world-cup-1930 (11/11, "every
specific date, vote count, and figure independently verified matched the
card's claims exactly"), kumbh-mela-12-yearly-class (14/14),
italian-cuisine-substrate-class (11/11), k-pop-trainee-system-sm-1995
(11 sources + 10 facts, 1 low-stakes unresolved), and
chinese-cuisine-eight-regional-substrate-class (15/15 sources, 1 enrichment
note not a defect).

## CONTRADICTED -- fix queue

1. `olympic-games-modern-1896` -- Oxford Olympics Study (Flyvbjerg, Stewart &
   Budzier 2016) headline cost-overrun figure: card said 172%; the primary
   source PDF's actual finding is 156% ("at 156 percent in real terms,
   the Olympics have the highest average cost overrun of any type of
   megaproject" -- https://www.playthegame.org/media/kgzkvqjq/ssrn-2804554.pdf).
   Appeared in 3 locations (description, mm_byproduct_load state-variable
   sourcing note, host-infrastructure-investment input note).
   **[APPLIED olympic-games-modern-1896.yaml:38,465,607]** -- all three
   occurrences corrected 172%->156%.

## Priority fixes (from orchestrator brief)

1. `olympic-games-modern-1896` -- Oxford Olympics Study 172%->156% (see
   CONTRADICTED item 1 above). Also fixed the related LA 1984 surplus
   load-bearing quantity in the same pass (see minor-discrepancy queue below).
2. `indian-mughlai-cuisine-substrate-class` -- chicken tikka masala UK
   parliamentary Early Day Motion: card said "recalled ca. 2001"; actually
   tabled July 2009 by Labour MP Mohammad Sarwar ("...recognises that
   it was invented in the great City of Glasgow by Ali Ahmed Aslam, proprietor
   of the Shish Mahal restaurant..."). Appeared in 3 locations (description,
   sources-list entry, notable_instances notes). **[APPLIED
   indian-mughlai-cuisine-substrate-class.yaml:138-141,380,1086-1091]** --
   all three corrected to July 2009 / Mohammad Sarwar, keeping the card's
   existing hedge tone (year/EDM-number/full-text still flagged
   EXTRAP-threshold where genuinely unverified further). Care was taken NOT
   to touch the card's separate, correctly-verified "2001" references to
   Robin Cook's Foreign Secretary speech (a different, real 2001 event) --
   whole-card grep distinguished the two "2001" claims before editing.

## Minor discrepancies -- fix queue

1. `gregorian-calendar-1582` -- Church of Greece's adoption of the Revised
   Julian calendar described as "simultaneous" with the 1923 civil Gregorian
   switch; actually 1924, one year later (the 1923 date is correct for
   the Ecumenical Patriarchate of Constantinople and other jurisdictions, not
   Greece specifically). **[APPLIED gregorian-calendar-1582.yaml:565,706-709,
   730-732]** -- the Greece-specific notable_instance corrected to state 1924
   and remove "simultaneous"; the broader heretic_density sourcing note and
   the "Old Calendarist Orthodox continuation" notable_instance's notes both
   updated to distinguish Constantinople's 1923 adoption from Greece's 1924
   adoption, preserving internal consistency with the latter instance's
   unchanged t_active_start: 1923 (defensible for the broader Old-Calendarist
   movement's genesis).

2. `hijri-islamic-calendar-622` -- Mansa Musa's Hajj gold-market disruption
   stated as settled fact ("measurably disrupted"); historian Warren Schultz
   has argued the price movement was within normal Mamluk-Egypt fluctuation --
   a live scholarly dispute over magnitude, not occurrence. **[APPLIED
   hijri-islamic-calendar-622.yaml:626-639]** -- notable_instance notes
   reworded to "traditionally described... as gold expenditure that disrupted"
   with an added scholarly-dispute hedge naming Warren Schultz.

3. `chinese-lunisolar-calendar-class` -- Kangxi Calendar Case passage stated
   Johann Adam Schall von Bell "died under house arrest" in 1666; sources
   consistently describe him as pardoned and freed following the April
   1665 Beijing earthquake (read at court as heavenly displeasure with his
   death sentence), then dying roughly a year later. **[APPLIED
   chinese-lunisolar-calendar-class.yaml:54-64]** -- corrected to "pardoned
   and freed... then died in Beijing roughly a year later, in 1666."

4. `hajj-saudi-administration-class` -- Jamarat Bridge rebuild described as
   "five-level," "completed in 2006"; per Wikipedia it is a four-storey
   structure, with only the ground and first levels ready for the 2006/2007
   Hajj season and full completion in December 2007. Appeared in 4
   locations (description, a throughput entry name, a notable_instance name
   + notes, and a tool-set generation entry). **[APPLIED
   hajj-saudi-administration-class.yaml:92-98,917,1071-1079,1144]** -- all
   four corrected to four-storey / phased 2006-07 season readiness / full
   completion December 2007; the notable_instance's t_active_end also
   updated 2006->2007 to match the corrected completion date.

5. `bollywood-mumbai-cinema-1913` -- three distinct defects on this card:
   - *Alam Ara* (1931) studio named "Imperial Movietone"; correct name is
     Imperial Film Company (founded by Ardeshir Irani 1926; distributed
     by Sagar Movietone -- the likely source of the conflation). **[APPLIED
     bollywood-mumbai-cinema-1913.yaml:49-50]**.
   - Bombay Talkies (1934) co-founders named as only Himanshu Rai and Devika
     Rani; a third co-founder, Niranjan Pal, was omitted. **[APPLIED
     bollywood-mumbai-cinema-1913.yaml:170-172,846]** -- both the description
     and the notable_instances entry corrected to name all three
     co-founders.
   - "Indian Cinematograph Act, 1918" -- independently re-verified via
     WebFetch this session (per the brief's instruction) against CBFC's own
     Wikipedia page: "The Indian Cinematograph Act came into effect in 1920,
     seven years after the production of India's first film." No source
     supporting 1918 was found. **[APPLIED
     bollywood-mumbai-cinema-1913.yaml:152-156,364]** -- corrected to 1920 in
     both the description and the sources-list entry, with the correction
     and evidence recorded inline.

6. `hollywood-studio-system-1920` -- Motion Picture Patents Company ("Edison
   Trust") described as having its "federal antitrust dissolution in 1915";
   the district-court ruling was indeed October 1915, but the company was
   not officially terminated until 1918, after an unsuccessful appeal.
   **[APPLIED hollywood-studio-system-1920.yaml:56-58]** -- reworded to
   "federal antitrust defeat (district-court ruling October 1915; the
   company was not officially terminated until 1918, after an unsuccessful
   appeal)." Other "1908-1915" references on the card describe the Trust's
   active-enforcement window (a defensible, distinct framing per slice-I's
   own assessment) and were left unchanged.

7. `day-of-the-dead-dia-de-muertos-class` -- Posada's calavera broadsheet
   print dated 1910 with a loose "commonly cited c. 1910-1913" hedge; the
   etching was created c. 1910-1912, but first *certain* documented
   publication (Vanegas Arroyo broadside) is 1913. **[APPLIED
   day-of-the-dead-dia-de-muertos-class.yaml:257,817-827,834]** -- year field
   updated 1910->1913 in all three source-entry occurrences (top-level
   bibliography, throughput entry, and its nested sources), with the
   existing hedge strengthened to state the etching/publication distinction
   explicitly rather than just widening the cited range.

8. `hong-kong-cinema-shaw-1958` -- Milkyway Image (1996) named only Johnnie
   To as founder; co-founder Wai Ka-Fai was omitted. **[APPLIED
   hong-kong-cinema-shaw-1958.yaml:101,972,1061-1064]** -- all three
   occurrences (description, throughput entry name, notable_instance notes)
   corrected to name both co-founders.

9. `persian-jalali-calendar-1079` -- Katouzian's book subtitle misquoted as
   "...the Emergence of the Pahlavis"; correct subtitle is "...the Rise of
   the Pahlavis." Appeared in 11 locations across the card (top-level
   bibliography, multiple state_variable/throughput/notable_instance sources
   entries). **[APPLIED persian-jalali-calendar-1079.yaml: all 11
   occurrences via replace_all]** -- corrected "Emergence" -> "Rise"
   card-wide; verified zero remaining "Emergence of the Pahlavis" strings
   post-edit.

10. `olympic-games-modern-1896` -- LA 1984 operating surplus stated as
    "roughly US$225 million"; Wikipedia's figure is US$232.5 million.
    US$225 million is a separate, real figure: ABC's total US
    broadcast-rights payment for the Games, a plausible and apparently
    actual source of conflation in the original draft. Appeared in 4
    locations (description, a throughput quantity field + its source note,
    a form entry's notes, and a notable_instances entry's notes).
    **[APPLIED olympic-games-modern-1896.yaml:52-57,1118-1134,1319-1335,
    1474-1493]** -- all four corrected to $232.5M with an explicit
    disambiguating parenthetical distinguishing it from ABC's separate
    $225M broadcast-rights payment; the throughput's quantity: field
    itself changed from 225 to 232.5.

## STUB-citation hedge (not proven wrong, not resolvable this session)

- `lunar-new-year-coordination-class` -- the "2020 chunyun totaled 1.476
  billion trips, a five-year low" figure could not be located after a
  genuine multi-engine WebFetch search this session (DuckDuckGo CAPTCHA-
  blocked, Bing/Google returned no usable content, Reuters/AP unreachable).
  The surrounding facts in the same passage (chunyun 2020 start date 10 Jan,
  Wuhan lockdown 23 Jan, ~5 million pre-lockdown departures) are all
  independently confirmed correct -- reassuring context, but not a
  substitute for verifying the total-trips figure itself. **[APPLIED
  lunar-new-year-coordination-class.yaml:182-188,325-327,349,951-962,
  1034-1035]** -- added explicit [STUB-citation] hedge markers at all 5
  locations where the figure appears (description, coupling-divergence
  claim prose, top-level source entry, throughput entry + its nested
  source, notable_instance notes), each stating what IS independently
  confirmed vs. what awaits verification; the source entry's confidence
  correspondingly lowered (0.78->0.65) and the throughput entry's
  canon_flag downgraded ([CANON]->[CANON-framing; EXTRAP-threshold]).
  A successor session with fresh WebSearch budget should re-attempt this
  one figure (query suggestion carried over from slice-H: "chunyun 2020
  total passenger trips coronavirus five-year low billion").

## Optional enrichment (applied, one-line touch)

- `chinese-cuisine-eight-regional-substrate-class` -- the 1968 Kwok NEJM
  letter ("Chinese Restaurant Syndrome") is accurately cited as real and
  correctly attributed, but richer, more specific scholarly doubt exists:
  the letter was likely satire about postprandial somnolence, later misread
  as sincere, and a "Howard Steel" falsely claimed authorship of it decades
  later (per a *This American Life* investigation, documented on Wikipedia's
  MSG symptom complex article). This strengthens rather than undermines the
  card's own point about ethnic pseudoscience. **[APPLIED
  chinese-cuisine-eight-regional-substrate-class.yaml:141-144]** -- one
  bracketed clause added inline at the existing [CANON] tag; no
  restructuring needed, consistent with the brief's "skip if it would
  require restructuring" guidance.

## Left unverified / appropriately hedged -- NOT in fix queue

These were checked and found genuinely unresolvable within this session's
search budget, but are already self-flagged with appropriately reduced
confidence by the cards' own authors -- the audit's independent checking
confirms that self-assessment was well-calibrated, not optimistic. No card
edits applied; listed here for a successor session with fresh search budget.

- `k-pop-trainee-system-sm-1995` -- Bubble (DearU-operated paid fan-messaging
  app) launch date "~2020": Wikipedia's DearU page 404'd, no substitute
  source found. **[NOT APPLIED -- already hedged, low stakes]**
- `japanese-washoku-substrate-class` -- wagyu genetic-material
  export-restriction tightening "~2020" following a reported smuggling case:
  not found in the Wikipedia Wagyu page section fetched; real per general
  knowledge but not independently confirmed via search this session.
  **[NOT APPLIED -- already hedged, low stakes]**
- `hollywood-studio-system-1920` -- Paramount consent-decree termination
  (2020) and Zukor/Famous Players-Lasky theater-acquisition timeline
  ("from roughly 1919"): both already self-flagged EXTRAP-threshold/
  budget-exhausted by the card's own authors. **[NOT APPLIED -- already
  hedged]**
- `bollywood-mumbai-cinema-1913` -- FICCI/KPMG-EY industry report (2024) and
  the T-Series-vs-PewDiePie subscriber race (2019): both already
  self-flagged Low confidence, no named-person fabrication risk. **[NOT
  APPLIED -- already hedged]**
- `nollywood-nigerian-cinema-1992` -- Larkin 2004 (*Degraded Images,
  Distorted Sounds*): Project MUSE returned only a bot-verification wall,
  not a negative signal; Haynes 2016 (*Nollywood: The Creation of Nigerian
  Film Genres*): a well-known standard reference cited ~20+ times on the
  card, not re-checked for existence to conserve budget. **[NOT APPLIED --
  low fabrication risk]**
- `hong-kong-cinema-shaw-1958` -- CEPA film co-production provisions (2003),
  Film Censorship Ordinance national-security amendment (2021), 1992
  industry anti-triad protest: all three already explicitly marked [STUB]
  by the card's own authors. **[NOT APPLIED -- already hedged]**
- `eid-al-fitr-coordination-class` -- Umm al-Qura civil-calendar/
  moon-sighting-committee announcements and Moonsighting.com's
  organizational history: both already self-flagged Low confidence generic/
  aggregator sources. **[NOT APPLIED -- already hedged]**
- `carnival-rio-trinidad-class` -- Cidade do Samba's exact opening date/
  architect sub-claim, and Winston Simon's 1939 pan-invention date/
  Chaguaramas mechanism: broader claims and adjacent details verified
  precisely in both cases, only a narrower sub-detail unconfirmed. **[NOT
  APPLIED -- already hedged, broader claims verified]**
- `hajj-saudi-administration-class` -- OIC national pilgrim-quota resolution
  (no single citable document locatable, though the underlying causal fact
  is well-corroborated) and the Vision 2030 "30 million Umrah by 2030"
  figure: both already self-flagged. **[NOT APPLIED -- already hedged]**
- `hong-kong-cinema-shaw-1958` -- Movietown's 3-year construction-to-opening
  gap (built from 1958, officially opened December 1961) isn't surfaced in
  the card's prose, though the underlying 1958 incorporation-year anchor
  itself is confirmed correct -- an omission, not a factual error. **[NOT
  APPLIED -- not a defect, no card claim is contradicted]**

## Process findings

- WebFetch fallback channels that worked (all five auditors independently
  converged on the same ranked list): OpenLibrary's JSON search API
  (`https://openlibrary.org/search.json?q=...` / `?title=...&author=...`) and
  direct Wikipedia article fetches did the bulk of bibliographic and
  factual verification and were the single most reliable fallback across
  every slice; CrossRef's bibliographic-search API
  (`https://api.crossref.org/works?query.bibliographic=...`) was
  independently discovered by slice J and worked well for journal articles
  and edited-volume chapters; targeted institutional/publisher pages (UNESCO
  ICH listings, university press catalogs, court/government filings) closed
  the remaining gaps. DuckDuckGo Lite (`lite.duckduckgo.com/lite/`) was
  used successfully by slice F and H as a secondary fallback after
  `html.duckduckgo.com` failed.
- DuckDuckGo HTML CAPTCHA-blocked: `https://html.duckduckgo.com/html/?q=...`
  returned a bot-check/CAPTCHA page for essentially every query across every
  slice this session and was abandoned as a fallback after the first one or
  two failed attempts in each slice -- confirming and extending 3.s's own
  finding (which used DuckDuckGo HTML successfully at the time; it appears to
  have become unreliable since). Bing and Google search-result pages
  returned only query-echo/JS-rendered shells with no extractable content via
  WebFetch and were not usable as search surfaces this session either.
- WebSearch quota was exhausted session-wide (0/200) before every single
  slice began -- none of the five auditors made a single successful
  WebSearch call; all ~360 items were verified entirely via the WebFetch
  fallback chain above, at (per each auditor's own assessment) the same
  evidentiary bar WebSearch would have provided. This is a harder starting
  condition than 3.s faced (where slices A/C finished on WebSearch before
  the quota ran out mid-batch) and makes this batch's near-zero defect rate
  more notable, not less.
- Whole-card-grep discipline held: following 3.s's hard-won lesson (the
  same defect recurring in multiple locations per card -- "King founder" and
  "2018 report year" each surviving in one location after a first fix pass),
  every fix in this session's queue was applied via a full-card grep before
  editing, per the task's non-negotiable method. This caught multi-location
  recurrences on `olympic-games-modern-1896` (3x for the 172% figure, 4x for
  the LA84 surplus), `indian-mughlai-cuisine-substrate-class` (3x for the EDM
  year -- while correctly leaving the card's separate, unrelated "2001"
  references to Robin Cook's real speech untouched), `hajj-saudi-
  administration-class` (4x for the Jamarat Bridge level-count/completion
  date), `hong-kong-cinema-shaw-1958` (3x for the Milkyway co-founder),
  `persian-jalali-calendar-1079` (11x for the Katouzian subtitle, applied via
  replace_all), and `lunar-new-year-coordination-class` (5x for the
  chunyun-trips STUB hedge).
- A defect can hide behind a correct-looking hedge: `gregorian-
  calendar-1582`'s "simultaneous" framing for Church of Greece's Revised
  Julian adoption was carried inside a [CANON]/[CANON-framing]-tagged
  passage with no hedge language at all on that specific sub-claim, even
  though the broader passage was otherwise well-sourced. Distinguishing
  which specific sub-claim inside a CANON-tagged block needs correction
  (vs. leaving unrelated, still-correct sub-claims in the same block alone)
  required care on this card and on `indian-mughlai-cuisine-substrate-class`
  (two different "2001" claims coexisting on the same card, only one wrong).
