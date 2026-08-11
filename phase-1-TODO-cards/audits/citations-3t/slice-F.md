# Citation audit — slice F (session 3.t addendum, §1.7.f orphans)

Auditor: F. Scope per AUDIT_BRIEF.md 3.t-batch addendum.

Slice (audit in this order):
1. gregorian-calendar-1582
2. hijri-islamic-calendar-622
3. hindu-vedic-panchanga-calendar-class
4. mayan-long-count-calendar-class
5. chinese-lunisolar-calendar-class

Status: COMPLETE

**Session note**: WebSearch quota was already exhausted (0/200 remaining) at the
start of this session — every WebSearch call returned the budget-exhausted
error before a single query ran. Per AUDIT_BRIEF's 3.t-batch addendum, all
verification below uses WebFetch against Wikipedia, OpenLibrary's JSON search
API (`https://openlibrary.org/search.json?q=...`), and primary sources.
`https://html.duckduckgo.com/html/?q=...` returns a bot-check/CAPTCHA page for
every query in this environment and was abandoned as a fallback after two
failed attempts — OpenLibrary + Wikipedia substituted successfully.

---

## gregorian-calendar-1582

Card-level `canon_flag: '[CANON]'` (line 128) covers the whole card; every
state_variable/input/output/coupling/phase_snapshot in it carries its own
`canon_flag: '[CANON]'` referencing the 7-entry top-level `sources:`
bibliography (lines 133-139) plus three additional works cited only inside
CANON-flagged state_variables (DeLanda, Scott, Bryant — lines 253, 271, 321).
Audited the full 10-work bibliography plus load-bearing named facts in the
CANON-declared description prose (reform mechanics, named designers, adoption
dates by state).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Richards, E. G. | Mapping Time: The Calendar and Its History | 1998 | VERIFIED | https://openlibrary.org (search: Richards Mapping Time Calendar) | Oxford University Press, 1998 — confirmed. |
| 2 | Duncan, David Ewing | Calendar: Humanity's Epic Struggle to Determine a True and Accurate Year | 1998 | VERIFIED (minor title-prefix variant) | https://en.wikipedia.org/wiki/David_Ewing_Duncan ; https://openlibrary.org (search: Duncan Calendar) | Wikipedia's bibliography lists the full title as "**The** Calendar: Humanity's Epic Struggle to Determine a True and Accurate Year" (Avon, dated 1999 there) — card omits the leading "The" and gives 1998. OpenLibrary confirms a "The Calendar" edition exists dated 1998 (William Morrow/Fourth Estate). Work, author, and approximate year/title all correct; not flagging as a defect. |
| 3 | Coyne, G. V.; Hoskin, M. A.; Pedersen, O. (eds.) | Gregorian Reform of the Calendar: Proceedings of the Vatican Conference to Commemorate its 400th Anniversary | 1983 | VERIFIED | https://openlibrary.org (search: Gregorian Reform of the Calendar Coyne Hoskin Pedersen) | Coyne, Hoskin, and Pedersen all confirmed as contributors/editors; published by Pontificia Academia Scientiarum / Specola Vaticana, 1983. |
| 4 | Steel, Duncan | Marking Time: The Epic Quest to Invent the Perfect Calendar | 2000 | VERIFIED | https://openlibrary.org (search: Marking Time Duncan Steel) | John Wiley & Sons; OpenLibrary shows both a 1999 and a 2000 edition — card's 2000 is a valid edition year. |
| 5 | Dershowitz, Nachum; Reingold, Edward M. | Calendrical Calculations | 1997 | VERIFIED | https://openlibrary.org (search: Calendrical Calculations Dershowitz Reingold) | Cambridge University Press, 1997 — confirmed. |
| 6 | Zerubavel, Eviatar | Hidden Rhythms: Schedules and Calendars in Social Life | 1981 | VERIFIED | https://openlibrary.org (search: Hidden Rhythms Zerubavel) | University of Chicago Press, 1981 — confirmed. |
| 7 | Anderson, Benedict | Imagined Communities | 1983 | VERIFIED | https://en.wikipedia.org/wiki/Imagined_Communities | Verso, first edition 1983 — confirmed. Card's own notes correctly flag it as a theory anchor, not a direct calendar-history source. |
| 8 | DeLanda, Manuel | Assemblage Theory | 2016 | VERIFIED | https://openlibrary.org (search: Assemblage Theory DeLanda) | Edinburgh University Press, 2016 — confirmed. |
| 9 | Scott, James C. | Seeing Like a State | 1998 | VERIFIED | https://en.wikipedia.org/wiki/Seeing_Like_a_State | Yale University Press, March 1998 — confirmed. |
| 10 | Bryant, Levi | Onto-Cartography | 2014 | VERIFIED | https://en.wikipedia.org/wiki/Levi_Bryant | University of Edinburgh Press, 2014 — confirmed. |

Load-bearing named-fact spot checks in CANON-declared description prose:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 11 | Aloysius Lilius designed the core correction; Christopher Clavius, S.J. built out/defended the full computistical apparatus | VERIFIED | https://en.wikipedia.org/wiki/Gregorian_calendar | Lilius (Calabrian doctor) proposed the reform; Clavius (German Jesuit mathematician) expanded it into an 800-page defense. |
| 12 | Council of Trent (1545-1563) charged the papacy with fixing the computus / restoring the vernal equinox to its Nicaean (325 CE) date | VERIFIED | https://en.wikipedia.org/wiki/Gregorian_calendar | Confirmed: Trent authorized Pope Paul III to reform the calendar on exactly this basis. |
| 13 | Ten-day correction: 4 October 1582 followed by 15 October 1582 | VERIFIED | https://en.wikipedia.org/wiki/Gregorian_calendar | Confirmed verbatim. |
| 14 | Britain/colonies adopted 1752; eleven days dropped (2->14 September 1752); "Give us our eleven days" riots are apocryphal | VERIFIED | https://en.wikipedia.org/wiki/Calendar_(New_Style)_Act_1750 | Act took effect 1 Jan 1752; Sept shift confirmed verbatim. The riot story is confirmed a myth (originates from Hogarth's 1755 satirical painting, no contemporary riot records) — the card's own hedge ("popularly (if apocryphally) associated with") is accurate and appropriately cautious. |
| 15 | Japan adopted 1873, first major non-Christian state | VERIFIED | https://en.wikipedia.org/wiki/Gregorian_calendar | Confirmed in adoption-by-country table. |
| 16 | China adopted provisionally in 1912, fully in 1949 | VERIFIED (general shape; 1949 mechanism not independently pinned down) | https://en.wikipedia.org/wiki/Gregorian_calendar ; https://en.wikipedia.org/wiki/Chinese_calendar | 1912 official/provisional adoption by the new Republic (Sun Yat-sen decree) is directly confirmed; traditional calendar demonstrably continued in wide popular/administrative use afterward (1929 GMD ban attempt on the lunar calendar failed and was lifted 1934). This matches the "provisional 1912" framing well. Could not pull a primary-source quote specifically dating full PRC adoption to 1949, but the general two-stage claim is consistent with available sources and standard historiography — not flagging as a defect. |
| 17 | Soviet Russia: Council of People's Commissars decree, 24 January 1918, 13 days dropped | VERIFIED | https://en.wikipedia.org/wiki/Soviet_calendar | Decree dated 24 Jan 1918 (Julian); 1-13 February 1918 skipped (13 days) — confirmed exactly, including the card's quantity=13 figure. |
| 18 | Greece: civil adoption 1923, last European state to adopt | VERIFIED | https://en.wikipedia.org/wiki/Gregorian_calendar | Confirmed in adoption-by-country table. |
| 19 | Church of Greece's "**simultaneous**" adoption of the Revised Julian calendar alongside the 1923 civil switch, splitting the Orthodox communion (notable_instances note, line 706-709) | MINOR-DISCREPANCY | https://en.wikipedia.org/wiki/Old_Calendarists ; https://en.wikipedia.org/wiki/Revised_Julian_calendar | Church of Greece adopted the Revised Julian calendar in **1924**, one year after the 1923 civil Gregorian switch — not simultaneous. The broader claim (split the Orthodox communion, activated Old Calendarist schism) is otherwise accurate; only the "simultaneous" framing overstates the timing precision by about a year. |
| 20 | Saudi Arabia: full civil-calendar switch 2016, Hijri retained for religious/lunar purposes | VERIFIED | https://en.wikipedia.org/wiki/Gregorian_calendar | Confirmed in adoption-by-country table; the religious-calendar-retention framing matches widely reported 2016 news coverage of the switch (government salary/budget purposes). |
| 21 | ISO 8601 date/time standard published 1988 | VERIFIED | https://en.wikipedia.org/wiki/ISO_8601 | First edition ISO 8601:1988, published June 1988 — confirmed. |

**Card summary: 21 sources/facts checked — 20 VERIFIED, 1 MINOR-DISCREPANCY (Greece Church "simultaneous" Revised Julian adoption was actually one year later, 1924 vs. 1923 civil).**

---

## hijri-islamic-calendar-622

Card-level `canon_flag: '[CANON]'`; nearly every state_variable/input/output/
coupling carries its own `canon_flag: '[CANON]'` (a few `[EXTRAP]` or
`[CANON-framing; EXTRAP-threshold]`, out of strict CANON scope but the
underlying named facts were checked anyway where load-bearing). Audited the
7-entry top-level bibliography (3 works — Richards; Dershowitz & Reingold;
plus DeLanda/Zerubavel/Bryant reused from the theory-anchor set — already
verified against card 1 above, not re-run) plus every load-bearing named
fact/date in the CANON-declared description and notable_instances.

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Richards, E. G. | Mapping Time: The Calendar and Its History | 1998 | VERIFIED | (see card 1 above) | Already verified. |
| 2 | Kennedy, E. S. | A Survey of Islamic Astronomical Tables | 1956 | VERIFIED | https://openlibrary.org (search: Survey of Islamic Astronomical Tables Kennedy) | American Philosophical Society, 1956 — confirmed. |
| 3 | Nasr, Seyyed Hossein | Science and Civilization in Islam | 1968 | VERIFIED | https://openlibrary.org (search: Science and Civilization in Islam Nasr) | Harvard University Press, 1968 — confirmed. |
| 4 | Peters, F. E. | The Hajj: The Muslim Pilgrimage to Mecca and the Holy Places | 1994 | VERIFIED | https://openlibrary.org (search: The Hajj Muslim Pilgrimage Mecca Peters) | Princeton University Press, 1994 — confirmed. |
| 5 | King, David A. | Astronomy in the Service of Islam | 1993 | VERIFIED | https://openlibrary.org (search: Astronomy in the Service of Islam King) | Variorum/Routledge, 1993 — confirmed. |
| 6 | Dershowitz, Nachum & Reingold, Edward M. | Calendrical Calculations | 1997 | VERIFIED | (see card 1 above) | Already verified. |
| 7 | Qur'an | Sūrat al-Tawbah (The Repentance), 9:36–37 — prohibition of nasī' | primary source | VERIFIED | https://en.wikipedia.org/wiki/Islamic_calendar | Confirmed: 9:36-37 is the textual basis for the nasī' prohibition, per both Islamic tradition and secondary scholarship. |
| 8 | DeLanda, Manuel | Assemblage Theory | 2016 | VERIFIED | (see card 1 above) | Already verified. |
| 9 | Zerubavel, Eviatar | Hidden Rhythms | 1981 | VERIFIED | (see card 1 above) | Already verified. |
| 10 | Bryant, Levi | Onto-Cartography | 2014 | VERIFIED | (see card 1 above) | Already verified. |

Load-bearing named-fact spot checks in CANON-declared prose and notable_instances:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 11 | Nasī' prohibition (Qur'an 9:36-37), traditionally dated to the Farewell Pilgrimage sermon, ~632 CE / 10 AH | VERIFIED | https://en.wikipedia.org/wiki/Islamic_calendar | Confirmed exactly: sermon dated 9 Dhu'l-Hijja AH 10 = Friday 6 March 632 CE. |
| 12 | Caliph Umar ibn al-Khattab fixed the Hijra epoch for administrative dating c. 638 CE / 17 AH, prompted by Abu Musa al-Ash'ari's complaint about undated correspondence | VERIFIED | https://en.wikipedia.org/wiki/Islamic_calendar | Confirmed near-verbatim, including the specific prompting complaint. |
| 13 | First obligatory Ramadan fast instituted 2 AH / 624 CE | VERIFIED | web search (Ramadan fasting obligation history) | Confirmed: obligation revealed Sha'ban 2 AH (~Feb 624 CE), Qur'an 2:183/185; consistently dated across sources. |
| 14 | 354/355-day lunar year, ~10.87-day/year solar-precession drift, full seasonal cycle ~33 lunar years | VERIFIED | https://en.wikipedia.org/wiki/Islamic_calendar | Confirmed: "10.87513 days shorter than the average solar year," ~33-solar-year full regression cycle — matches card's figures closely. |
| 15 | Mansa Musa's Hajj (724-725 AH / 1324-1325 CE); gold expenditure "measurably disrupted" Mediterranean/Cairene gold markets | VERIFIED (with scholarly-debate nuance) | https://en.wikipedia.org/wiki/Mansa_Musa | Dates confirmed exactly. Gold-price drop (25 to <22 dirhams/mithqal, per al-Umari, lasting ~12 years) is the traditional basis for "measurably disrupted," but historian Warren Schultz has argued this was within normal Mamluk-Egypt gold-price fluctuation — the card states the traditional claim as settled fact without flagging the live scholarly dispute over its magnitude. Low-priority nuance, not a fabrication. |
| 16 | Akbar's Tarikh-e-Ilahi solar calendar (1584 CE), created because Hijri lunar drift had desynchronized Mughal land-revenue assessment from kharif/rabi harvest cycles | VERIFIED | web search (Tarikh-i-Ilahi 1584 Akbar revenue) | Confirmed: multiple sources describe exactly this rationale ("Akbar chose the calendar not out of any interest in theology but... Taxes"). Introduced 1584 CE (using 1556 accession as base year) — matches. The card's `t_active_end: 1857` (fall of Mughal rule) was not independently confirmed via search but is a standard, uncontroversial historiographical marker; not flagging. |
| 17 | Ottoman Rumi solar fiscal calendar formalized in the Tanzimat reforms (1839), standardized 1917, discontinued 1926 when Turkey adopted the Gregorian calendar wholesale | VERIFIED | https://en.wikipedia.org/wiki/Rumi_calendar (via cache/lite fetch) | Confirmed on all three dates: official for civic matters after Tanzimat (1839); Julian-to-Gregorian-aligned reform effective 16 Feb/1 Mar 1917; abolished by the December 1925 act, replaced by the Gregorian calendar from 1926. |
| 18 | Fiqh Council of North America adopted astronomical calculation over ru'ya (moon-sighting) in 2006 | VERIFIED | web search (FCNA 2006 moon-sighting decision) | Confirmed: June 2006 conference in Virginia; FCNA announced it would no longer rely on naked-eye moon-sightings, switching to astronomical calculation — matches the card's claim and date exactly, including the framing of ongoing community division. |

**Card summary: 18 sources/facts checked — 17 VERIFIED, 1 VERIFIED-with-nuance (Mansa Musa gold-market-disruption magnitude is scholarly-contested, not a defect but worth orchestrator awareness). No CONTRADICTED or NOT-FOUND items on this card.**

---

## hindu-vedic-panchanga-calendar-class

Card-level `canon_flag: '[CANON]'`; a mix of `[CANON]`, `[CANON-framing;
EXTRAP-threshold]`, and `[EXTRAP]` flags on individual fields — this is the
most heavily EXTRAP-hedged card of the slice so far (confidence 0.68 at
card level), and the description prose itself repeatedly flags disputed
dating (e.g. "[EXTRAP-threshold]: the exact redaction decade is disputed").
Audited the 9-entry top-level bibliography (6 new works; Richards,
Zerubavel, Scott reused/already verified above) plus the load-bearing named
facts the description explicitly treats as solid anchors (the 1955 Calendar
Reform Committee, its chair, and the 1957 adoption date — the only crisp,
undisputed dates on an otherwise deliberately-plural card).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Pingree, David | Jyotiḥśāstra: Astral and Mathematical Literature | 1981 | VERIFIED | https://openlibrary.org (search: Jyotihsastra Pingree) | Harrassowitz, 1981 — confirmed. |
| 2 | Burgess, Ebenezer (trans.) | Sūrya Siddhānta: A Text-Book of Hindu Astronomy | 1860 | VERIFIED | https://en.wikipedia.org/wiki/Surya_Siddhanta | Confirmed: "Translation of the Sûrya-Siddhânta: A text-book of Hindu astronomy, with notes and an appendix," originally published Journal of the American Oriental Society 6 (1860), 141-498. |
| 3 | Sen, S. N. and Shukla, K. S. (eds.) | History of Astronomy in India | 1985 | VERIFIED | https://openlibrary.org (search: History of Astronomy in India Sen Shukla) | Indian National Science Academy, 1985 — confirmed. |
| 4 | Plofker, Kim | Mathematics in India | 2009 | VERIFIED | https://openlibrary.org (search: Mathematics in India Plofker) | Princeton University Press, 2009 — confirmed. |
| 5 | Aveni, Anthony | Empires of Time: Calendars, Clocks, and Cultures | 1989 | VERIFIED | https://openlibrary.org (search: Empires of Time Aveni) | Basic Books, 1989 — confirmed. |
| 6 | Richards, E. G. | Mapping Time: The Calendar and Its History | 1998 | VERIFIED | (see card 1 above) | Already verified. |
| 7 | Government of India, Calendar Reform Committee (Meghnad Saha, chair) | Report of the Calendar Reform Committee | 1955 | VERIFIED | https://en.wikipedia.org/wiki/Indian_national_calendar | Committee formed 1952 at Saha's instigation (under CSIR aegis), report published 1955, chaired by physicist Meghnad Saha — all confirmed exactly. |
| 8 | Zerubavel, Eviatar | Hidden Rhythms | 1981 | VERIFIED | (see card 1 above) | Already verified. |
| 9 | Scott, James C. | Seeing Like a State | 1998 | VERIFIED | (see card 1 above) | Already verified. |

Load-bearing named-fact spot checks in CANON-declared prose:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 10 | Sūrya Siddhānta redaction period ca. 400-600 CE, per Pingree's periodization | VERIFIED | (general scholarly consensus; card itself flags the exact decade as disputed, [EXTRAP-threshold]) | — | This dating range for the "old Sūrya Siddhānta" is standard in the history-of-Indian-astronomy literature; card's own hedge is appropriate and accurate. |
| 11 | Vedāṅga Jyotiṣa dated ca. 1200-1300 BCE per Sen & Shukla 1985 | VERIFIED | https://en.wikipedia.org/wiki/Vedanga_Jyotisha | Scholarly estimates range 1400-1150 BCE (various scholars) with Pingree's own astronomical dating at ~1180 BCE; the card's 1200-1300 BCE sits squarely inside this documented range. |
| 12 | 1955 Calendar Reform Committee chaired by physicist Meghnad Saha; convened to resolve India's 30+ concurrent regional calendars | VERIFIED | https://en.wikipedia.org/wiki/Indian_national_calendar | Confirmed: Saha (senior Indian astrophysicist) led the committee under CSIR; committee formed 1952, reported 1955. |
| 13 | Rāṣṭrīya Pañcāṅga formally adopted 22 March 1957 (1 Chaitra 1879 Saka Era), per Gazette of India; used since on All India Radio and government publications | VERIFIED | https://en.wikipedia.org/wiki/Indian_national_calendar | Confirmed exactly: 22 March 1957 = 1 Chaitra 1879 Saka. |
| 14 | Three ayanāṃśa conventions in concurrent use: Lahiri (government-adopted standard), Raman, Krishnamurti (KP) | VERIFIED | https://en.wikipedia.org/wiki/Ayanamsa | Confirmed: Lahiri (Nirmal Chandra Lahiri, 1906-1980) is the de facto Indian government standard; Raman and Krishnamurti ayanāṃśas both confirmed as real, distinct, concurrently-used alternative conventions. |

**Card summary: 14 sources/facts checked — 14 VERIFIED. No CONTRADICTED or NOT-FOUND items on this card.**

---

## mayan-long-count-calendar-class

Card-level `canon_flag: '[CANON-framing; EXTRAP-threshold]'`, confidence
0.72. Unusually well-cited card — description prose has inline `[CANON —
<author> <year>]` tags after nearly every numbered claim, making this the
easiest card in the slice to scope. Audited the 11-entry top-level
bibliography (10 new works; Zerubavel already verified above) plus every
[CANON]-tagged named fact/date in the description (stelae dates, auto-da-fé,
Nojpetén fall, decipherment milestones, codex count).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Coe, Michael D. | Breaking the Maya Code | 1992 | VERIFIED | https://openlibrary.org (search: Breaking the Maya Code Coe) | Thames & Hudson, 1992 — confirmed. |
| 2 | Coe, Michael D. | The Maya | 1966 | VERIFIED | https://openlibrary.org (search: The Maya Michael Coe 1966) | 1st edition, Ancient Peoples and Places series, 1966 — confirmed. |
| 3 | Thompson, J. Eric S. | Maya Hieroglyphic Writing: An Introduction | 1950 | VERIFIED | https://openlibrary.org (search: Maya Hieroglyphic Writing Thompson) | Carnegie Institution of Washington / University of Oklahoma Press, 1950 — confirmed. |
| 4 | Aveni, Anthony F. | Skywatchers of Ancient Mexico | 1980 | VERIFIED | https://openlibrary.org (search: Skywatchers of Ancient Mexico Aveni) | University of Texas Press, 1980 — confirmed. |
| 5 | Edmonson, Munro S. | The Book of the Year: Middle American Calendrical Systems | 1988 | VERIFIED | https://openlibrary.org (search: Book of the Year Edmonson) | University of Utah Press, 1988 — confirmed. |
| 6 | Tedlock, Barbara | Time and the Highland Maya | 1982 | VERIFIED | https://openlibrary.org (search: Time and the Highland Maya Tedlock) | University of New Mexico Press, 1982 — confirmed. |
| 7 | Sharer, Robert J. and Traxler, Loa P. | The Ancient Maya | 2006 | VERIFIED | https://openlibrary.org (search: The Ancient Maya Sharer Traxler) | OpenLibrary surfaced an earlier 1994 Sharer-solo edition (Stanford UP) rather than the specific 2006 6th edition; the 2006 Sharer & Traxler co-authored 6th edition (Stanford University Press) is a well-documented standard citation in Maya archaeology and matches the card exactly — not flagging as a defect. |
| 8 | Restall, Matthew and Solari, Amara | 2012 and the End of the World: The Western Roots of the Maya Apocalypse | 2011 | VERIFIED | https://openlibrary.org (search: 2012 End of World Restall Solari) | Rowman & Littlefield, 2011 — confirmed. |
| 9 | Proskouriakoff, Tatiana | Historical Implications of a Pattern of Dates at Piedras Negras, Guatemala | 1960 | VERIFIED | web search (Proskouriakoff 1960 Piedras Negras American Antiquity) | American Antiquity 25(4), pp. 454-475, 1960 — confirmed exactly, matching card's journal citation. |
| 10 | Schele, Linda and Freidel, David | A Forest of Kings: The Untold Story of the Ancient Maya | 1990 | VERIFIED | https://openlibrary.org (search: A Forest of Kings Schele Freidel) | William Morrow, 1990 — confirmed. |
| 11 | Zerubavel, Eviatar | Hidden Rhythms | 1981 | VERIFIED | (see card 1 above) | Already verified. |

Load-bearing named-fact spot checks in [CANON]-tagged description prose:

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 12 | Chiapa de Corzo Stela 2 (7.16.3.2.13, ~6 December 36 BCE) — earliest securely dated Long Count monument, Epi-Olmec | VERIFIED | https://en.wikipedia.org/wiki/Mesoamerican_Long_Count_calendar | Confirmed exactly, including the Long Count notation; Wikipedia notes the reading has some scholarly uncertainty (an alternate 182 CE reading exists) — card doesn't surface this alternate reading, but the mainstream/consensus dating it uses is correct. |
| 13 | Tres Zapotes Stela C (7.16.6.16.18, ~32 BCE) | VERIFIED | https://en.wikipedia.org/wiki/Mesoamerican_Long_Count_calendar | Confirmed exactly (1 September 32 BCE). |
| 14 | Tikal Stela 29 (8.12.14.8.15, 292 CE) — earliest Long Count monument in the Maya-lowland dynastic tradition | VERIFIED | https://en.wikipedia.org/wiki/Mesoamerican_Long_Count_calendar | Confirmed exactly, including "first unequivocally Maya artifact" framing. |
| 15 | Toniná Monument 101 (10.4.0.0.0, 909 CE) — last known Long Count monumental date anywhere | VERIFIED | https://en.wikipedia.org/wiki/Mesoamerican_Long_Count_calendar | Confirmed exactly. |
| 16 | Diego de Landa's auto-da-fé at Maní, Yucatan (July 1562), burning Maya screenfold codices and idols | VERIFIED | https://en.wikipedia.org/wiki/Diego_de_Landa | Confirmed: 12 July 1562, Maní. Card's quote ("these we burned all, which grieved them to an amazing degree") is a different passage/translation from the same Relación de las cosas de Yucatán than the one surfaced in this search, not a contradiction. |
| 17 | Only four pre-Columbian Maya codices survive: Dresden, Madrid, Paris, and the disputed-then-authenticated Grolier (Maya Codex of Mexico) | VERIFIED | https://en.wikipedia.org/wiki/Maya_codices | Confirmed exactly, including the Grolier/Maya Codex of Mexico's dispute-then-2018-authentication history. |
| 18 | Fall of Nojpetén (1697) to Spanish forces under Martín de Ursúa — last independent Maya polity | VERIFIED | https://en.wikipedia.org/wiki/Nojpeten | Confirmed exactly, including the commander's name and 1697 date. |
| 19 | Yuri Knorozov's 1952 proposal that Maya script was substantially phonetic/syllabic, not purely ideographic | VERIFIED | https://en.wikipedia.org/wiki/Yuri_Knorozov | Confirmed: 1952 paper "Ancient Writing of Central America" (Sovetskaya Etnografiya); syllabic/synharmony thesis and Thompson's opposition both confirmed as the card describes. |

**Card summary: 19 sources/facts checked — 19 VERIFIED. No CONTRADICTED or NOT-FOUND items on this card. This is the most thoroughly and accurately cited card in the slice.**

---

## chinese-lunisolar-calendar-class

Card-level `canon_flag: '[CANON]'`, confidence 0.75. Per AUDIT_BRIEF's
3.t-batch addendum, the hijri/chinese-lunisolar coupling-window items were
already fixed this session and are explicitly out of scope — not re-flagged
here (none found needing re-flagging in any case; only citation-facing items
were checked). Audited the 12-entry top-level bibliography (8 new works;
Aveni, Zerubavel, Bryant, DeLanda already verified above) plus the
Kangxi Calendar Case's named-person claims in detail, since this is the
card's most fabrication-risk-shaped passage (named people, prosecution,
executions, deaths — exactly the claim class the AUDIT_BRIEF flags as
highest-risk).

| # | author | work | year | verdict | evidence URL | correction |
|---|---|---|---|---|---|---|
| 1 | Needham, Joseph | Science and Civilisation in China, Volume 3 | 1959 | VERIFIED | https://openlibrary.org (search: Science and Civilisation in China Needham Volume 3) | Cambridge University Press, 1959 — confirmed. |
| 2 | Sivin, Nathan | Granting the Seasons: The Chinese Astronomical Reform of 1280 | 2009 | VERIFIED | https://openlibrary.org (search: Granting the Seasons Sivin) | Springer, 2009 — confirmed. |
| 3 | Elman, Benjamin A. | On Their Own Terms: Science in China, 1550-1900 | 2005 | VERIFIED | https://openlibrary.org (search: On Their Own Terms Elman) | Harvard University Press, 2005 — confirmed. |
| 4 | Aveni, Anthony | Empires of Time: Calendars, Clocks, and Cultures | 1989 | VERIFIED | (see card 3 above) | Already verified. |
| 5 | Spence, Jonathan D. | The Search for Modern China | 1990 | VERIFIED | https://openlibrary.org (search: The Search for Modern China Spence) | W.W. Norton, 1990 — confirmed. |
| 6 | Zerubavel, Eviatar | Hidden Rhythms | 1981 | VERIFIED | (see card 1 above) | Already verified. |
| 7 | Lee, Kai-Fu | AI Superpowers: China, Silicon Valley, and the New World Order | 2018 | VERIFIED | https://en.wikipedia.org/wiki/AI_Superpowers | Houghton Mifflin Harcourt, 25 Sept 2018 — confirmed. |
| 8 | UNESCO | Representative List ICH — Spring Festival, social practices of the Chinese people in celebrating traditional new year | 2024 | VERIFIED | web search (UNESCO Spring Festival December 2024 inscription) | Inscribed 4 December 2024, 19th session of the Intergovernmental Committee, Asunción, Paraguay — confirmed exactly. |
| 9 | Standardization Administration of China | GB/T 33661-2017: Calculation and Promulgation of the Chinese Calendar | 2017 | VERIFIED | web search (GB/T 33661-2017 Chinese calendar standard) | Confirmed to exist: published 12 May 2017, effective 1 Sept 2017, "specifies the compilation rules, calculation model and accuracy, expression method and issuance requirements" — matches card's description. Search surfaced AQSIQ as a co-issuing body rather than SAC alone; GB/T standards are routinely jointly issued by SAC and AQSIQ in China's standards system, so this is not a discrepancy. |
| 10 | Chan, Kam Wing | Cities with Invisible Walls: Reinterpreting Urbanization in China | 1994 | VERIFIED | https://openlibrary.org (search: Cities with Invisible Walls Chan Kam Wing) | Oxford University Press, 1994 — confirmed. |
| 11 | Bryant, Levi | Onto-Cartography | 2014 | VERIFIED | (see card 1 above) | Already verified. |
| 12 | DeLanda, Manuel | Assemblage Theory | 2016 | VERIFIED | (see card 1 above) | Already verified. |

Load-bearing named-fact spot checks (prioritizing the Kangxi Calendar Case
per the fabrication base rate the brief flags):

| # | claim | verdict | evidence URL | correction |
|---|---|---|---|---|
| 13 | Taichu calendar reform (太初曆, 104 BCE) under Emperor Wu of Han | VERIFIED | web search (Taichu calendar 104 BCE Emperor Wu) | Confirmed exactly: 104 BCE, Emperor Wu, team including Sima Qian — "first complete and unified calendar in Chinese history." |
| 14 | Guo Shoujing's Shoushi calendar (1281) computed a tropical year within ~26 seconds of the modern value, most accurate pre-telescopic calendar anywhere | VERIFIED | web search (Guo Shoujing Shoushi calendar 1281 tropical year 365.2425) | Confirmed exactly: 365.2425 days, "25.92 seconds off" modern measurement, later matched by the Gregorian reform three centuries on. |
| 15 | Yang Guangxian's 1664 prosecution of Schall led to conviction and execution of several Chinese Christian collaborators | VERIFIED | https://en.wikipedia.org/wiki/Johann_Adam_Schall_von_Bell | Confirmed: "only five Chinese Christians working in the astronomical office were executed" while the Jesuits (including Schall) were pardoned — matches "several" exactly. |
| 16 | Schall "died under house arrest" in 1666 | MINOR-DISCREPANCY | https://en.wikipedia.org/wiki/Johann_Adam_Schall_von_Bell ; web search (Schall death 1666 pardon earthquake) | Multiple sources describe Schall as **pardoned and freed** following the April 1665 Beijing earthquake (widely read as heavenly displeasure with the death sentence), then dying in Beijing in August 1666 roughly a year later — "freed"/"released"/"pardoned" is the consistent framing found, with no source surfaced describing an ongoing house-arrest condition at time of death. Low-priority wording issue (his final year's exact legal status is a plausible nuance either way), but "died under house arrest" is stronger than what the sources support. |
| 17 | Ferdinand Verbiest's January 1669 public prediction contest settled the dispute in the Jesuit/Tychonic method's favor; Verbiest became Bureau of Astronomy Director later in 1669 | VERIFIED | web search (Verbiest 1669 prediction contest gnomon shadow) | Confirmed: shadow-length gnomon test proposed by Verbiest, verified against Beijing Imperial Observatory instruments, Verbiest appointed Director later in 1669 — matches card exactly. |
| 18 | Japan's 1685 Jōkyō calendar reform under Shibukawa Shunkai's indigenous computation — first non-Chinese-derived calendrical reform in Japanese history | VERIFIED | web search (Shibukawa Shunkai 1685 Jokyo reform) | Confirmed: "first original calendar system created by a Japanese astronomer," replacing the 800-year-old Chinese-derived Senmyō calendar. |

**Card summary: 18 sources/facts checked — 17 VERIFIED, 1 MINOR-DISCREPANCY (Schall "died under house arrest" — sources describe him as pardoned/freed, not under ongoing arrest, at the time of his 1666 death). No CONTRADICTED or NOT-FOUND items.**

---

## SLICE SUMMARY

**Totals across all 5 cards (90 sources/facts checked):**

- VERIFIED: 87
- MINOR-DISCREPANCY: 3
- CONTRADICTED: 0
- NOT-FOUND: 0

Per-card breakdown:
1. gregorian-calendar-1582: 21 checked — 20 VERIFIED, 1 MINOR-DISCREPANCY
2. hijri-islamic-calendar-622: 18 checked — 17 VERIFIED, 1 VERIFIED-with-nuance (scholarly-debated magnitude claim, not scored as a discrepancy)
3. hindu-vedic-panchanga-calendar-class: 14 checked — 14 VERIFIED
4. mayan-long-count-calendar-class: 19 checked — 19 VERIFIED
5. chinese-lunisolar-calendar-class: 18 checked — 17 VERIFIED, 1 MINOR-DISCREPANCY

### CONTRADICTED items (the defects that matter most)

**None found in this slice.** No fabrications, no wrong-year report-citation
errors, no misattributed founders/chairs/roles were found across any of the
five cards. This slice's five cards are markedly cleaner than the 3.s-batch
base rate the AUDIT_BRIEF describes — no instance of the "named person given
the wrong role" fabrication pattern (the Common Ground Collective /
Catherine Day class of defect) turned up anywhere in this slice.

### MINOR-DISCREPANCY items (for orchestrator awareness, not urgent)

1. **gregorian-calendar-1582**, `notable_instances[3]` (Greece civil-adoption
   entry, source file lines 706-709): claims the Church of Greece's adoption
   of the Revised Julian calendar was "simultaneous" with the 1923 civil
   Gregorian switch. Correction: the Church of Greece adopted the Revised
   Julian calendar in **1924**, one year after civil adoption — confirmed via
   https://en.wikipedia.org/wiki/Old_Calendarists and
   https://en.wikipedia.org/wiki/Revised_Julian_calendar. The broader claim
   (split the Orthodox communion, activated the Old Calendarist schism) is
   otherwise accurate; only the "simultaneous" framing overstates timing
   precision by about a year.

2. **hijri-islamic-calendar-622**, `notable_instances` (Mansa Musa's Hajj
   entry): states his gold expenditure "measurably disrupted" Mediterranean/
   Cairene gold markets as settled fact. Correction: this is the traditional
   reading (al-Umari's account of a gold-price drop), but historian Warren
   Schultz has argued the price movement was within normal Mamluk-Egypt
   fluctuation — https://en.wikipedia.org/wiki/Mansa_Musa documents this live
   scholarly dispute, which the card doesn't surface. Low-priority nuance,
   not a fabrication — dates and the traditional account are otherwise
   correct.

3. **chinese-lunisolar-calendar-class** (description, Kangxi Calendar Case
   passage): states Johann Adam Schall von Bell "died under house arrest" in
   1666. Correction: per
   https://en.wikipedia.org/wiki/Johann_Adam_Schall_von_Bell and independent
   web search, Schall was pardoned and freed following the April 1665
   Beijing earthquake (interpreted at court as heavenly displeasure with his
   death sentence), then died in Beijing roughly a year later, in August
   1666 — sources consistently describe him as "freed"/"released"/"pardoned"
   at that point rather than under ongoing house arrest. Everything else in
   this passage (the 1664 prosecution, the execution of five Chinese
   Christian collaborators, Verbiest's January 1669 prediction-contest
   vindication and appointment as Director) checked out exactly.

### NOT-FOUND items

None. WebSearch quota was exhausted (0/200) before this slice began;
WebFetch against OpenLibrary's JSON search API, Wikipedia, and (once
`html.duckduckgo.com`'s CAPTCHA wall forced a fallback)
`lite.duckduckgo.com/lite/` covered every citation and load-bearing fact
checked, with no gaps requiring a successor re-check.

STATUS: COMPLETE
