# Citation audit synthesis — 3.u batch (§1.7.g), 2026-08-11

Three parallel Sonnet auditors (slices K–M, method in `AUDIT_BRIEF.md`'s 3.u-batch
addendum), all three STATUS lines COMPLETE. Per-item detail lives in
`slice-{K,L,M}.md`; this file is the orchestrator's synthesis + fix queue for the
citation-fix session, matching the format of `citations-3t/SUMMARY.md`.

## Headline

~146 source-table entries + ~170 CANON-marked prose/data facts checked across all 15
cards of the 3.u batch (exam-system/cram-school cluster: slice K; care/reproduction
statutory cluster: slice L; care/reproduction economy cluster: slice M): **3 distinct
CONTRADICTED facts, 5 minor discrepancies, 0 fabricated sources**. This is a markedly
better-behaved result than 3.s's base rate on fabrication count, but it reproduces —
**verbatim, in a different card, in the same session's own sibling audit** — the exact
Catherine Day/Mary Laffoy chair-confusion fabrication that 3.s caught once already. See
**Standing traps** below; this is the most important finding in this synthesis, more
important than any individual fix.

## Totals

| Slice | Cards | Items checked | VERIFIED | MINOR-DISCREPANCY | NOT-FOUND | CONTRADICTED |
|---|---|---|---|---|---|---|
| K | gaokao-chinese-college-exam-1952, jee-iit-indian-engineering-exam-1961, grandes-ecoles-concours-france-1794, hagwon-korean-cram-school-class, juku-japanese-cram-school-class | 45 sources + 15 load-bearing facts = 60 | 51 | 3 | 1 | 1 |
| L | dowry-system-south-asia-class, hindu-marriage-act-india-1955, gay-marriage-legalization-2015-class, nhs-uk-national-health-service-1948, bismarckian-pflegeversicherung-1995 | 60 sources + 36 load-bearing facts = 96 | 93 | 1 | 0 | 2 |
| M | cuban-medical-internationalism-class, singaporean-medisave-1984, filipina-ofw-domestic-worker-network-1974, indian-aanganwadi-childcare-1975, ivf-clinic-reproductive-economy-class | 41 audited sources (+10 skipped [STUB-citation]) + ~70 load-bearing facts | ~108 | 2 | 0 | 0 |

Totals across all three slices: ~146 audited source-table entries (10 additionally
skipped as pre-hedged `[STUB-citation]` per brief, not counted as defects) + ~170
load-bearing prose facts — **0 fabricated sources, 3 CONTRADICTED facts, 5
MINOR-DISCREPANCY items, 1 NOT-FOUND (already self-hedged, low stakes)**.

Clean cards (zero defects found, including on the legal/statutory risk surface):
dowry-system-south-asia-class (15 sources + 1 fact, all verified — every Act
number/amendment year/IPC-section-insertion-year on the corpus's known
legal-statutory risk surface held), nhs-uk-national-health-service-1948 (12 sources
+ 6 facts), bismarckian-pflegeversicherung-1995 (8 sources + 5 facts — two of the
card's own self-hedged "moderate confidence" facts, the BVerfG case citation and the
2005 surcharge date, both check out exactly and are flagged as confidence-upgrade
candidates), juku-japanese-cram-school-class (12 sources — "the cleanest and
best-sourced card in the entire slice"), cuban-medical-internationalism-class (2
audited + 3 pre-hedged skips, 15/15 CANON facts verified), filipina-ofw-domestic-worker-network-1974
(8 sources, 14/14 facts including both named-official attributions on the slice's
specific risk surface — Marcos/PD 442, Marcos/LOI 537), ivf-clinic-reproductive-economy-class
(13 sources, all named-people claims held including the previously-fixed Louise
Brown birth details).

## CONTRADICTED — fix queue

1. `gaokao-chinese-college-exam-1952` — the 2014 Shanghai/Zhejiang "New Gaokao"
   pilot was misdescribed as the **"3+1+2"** subject-selection model; the model
   Shanghai and Zhejiang actually piloted from September 2014 was **"3+3"** (3
   mandatory subjects + free choice of any 3 electives from
   physics/chemistry/biology/geography/politics/history). "3+1+2" (forced
   physics-or-history choice + 2 further electives) is a distinct, later reform
   piloted by **eight different provinces** — Hebei, Liaoning, Jiangsu, Fujian,
   Hubei, Hunan, Guangdong, Chongqing — starting in **2019**, not 2014, and not
   Shanghai/Zhejiang. Source:
   [Wikipedia: National College Entrance Examination](https://en.wikipedia.org/wiki/National_College_Entrance_Examination).
   Appeared in **5 locations**, more than slice K's own audit found (whole-card
   grep surfaced two additional occurrences beyond the reported description /
   notable_instances / tool_set_generations trio: the keju-comparison paragraph
   and `organizational_history`). **[APPLIED gaokao-chinese-college-exam-1952.yaml:
   80–90 (description, main claim + CANON-framing note), 155–156 (keju-comparison
   paragraph), 842–858 (notable_instances name + notes), 899 (organizational_history
   legal_form), 927 (tool_set_generations tools list)]** — all five locations
   corrected to state both facts, correctly separated: Shanghai/Zhejiang "3+3"
   from 2014, eight-province "3+1+2" from 2019, both under the same "New Gaokao"
   umbrella. `notable_instances` entry renamed from "...3+1+2 Subject-Selection
   Reform Pilot (Shanghai + Zhejiang)" to "...'3+3' Subject-Selection Reform Pilot
   (Shanghai + Zhejiang)" since it specifically anchors that instance to the
   correct model.

2. `hindu-marriage-act-india-1955` — description states Ambedkar "introduced [the
   Hindu Code Bill] in Parliament in 1951." The Bill was actually first introduced
   in the **Constituent Assembly on 11 April 1947** (revised by the Ministry of
   Law in 1948, referred to a Select Committee chaired by Ambedkar); 1951 is the
   year the Bill's clause-by-clause debate collapsed and Ambedkar resigned as Law
   Minister (27 September 1951) — a real and separately-attested 1951 event, but
   not the introduction. The original card conflated the two into a single 1951
   date, and this conflation had propagated into the structural field
   `t_emerge: 1951`. **Decision: moved `t_emerge` to 1947** (introduction = the
   codification project's actual legislative emergence, well prior to
   `t_active_start: 1955`, consistent with how `t_emerge` is used elsewhere in the
   corpus as a germination marker) **rather than keeping 1951 with a
   "crisis-as-emergence" justification** — the 1951 collapse/resignation is
   better represented as a load-bearing crisis event inside the description and
   `organizational_history` prose, not stretched to double as the field's
   emergence date. **[APPLIED hindu-marriage-act-india-1955.yaml: 25–32
   (description — corrected to 1947 introduction / 1948 revision / 1951
   clause-by-clause collapse / 27 Sept 1951 resignation, explicit correction note
   added), 329 (`t_emerge: 1951` → `1947`, full rationale in inline comment), 349
   (inputs throughput name "...comprehensive 1951 codification proposal" → "...1947
   codification proposal"), 356 (source note "Ambedkar's 1951 Bill and resignation"
   → "Ambedkar's 1947 Bill (introduced 11 Apr 1947, revised 1948) and 1951
   resignation"), 905 (organizational_history legal_form — "unified 1951 Hindu Code
   Bill" → "unified Hindu Code Bill (introduced 1947, collapsed 1951)")]**.
   `couplings`/`cross_era_couplings` re-checked for §8.1 consistency per the
   task brief: all `temporal_window` values are anchored to `max(1955, <other
   endpoint's t_active_start>)`, none reference `t_emerge`; `phase_snapshots`
   begins at `[1955, 1976]`, inside the unchanged `t_active_start: 1955`. No
   downstream inconsistency from the `t_emerge` move — it only pushes the
   emergence marker earlier, which is always permitted relative to
   `t_active_start`.

3. `gay-marriage-legalization-2015-class` — "the 2016–2018 Citizens' Assembly
   (chaired by Justice Mary Laffoy, then Dr Catherine Day)" is a fabrication: Justice
   Mary Laffoy chaired that assembly's **entire** 2016–2018 run alone, with no
   mid-assembly handover. Dr Catherine Day chaired a separate, later body — the
   Citizens' Assembly on Gender Equality (announced 2019, reporting ~2020–2021) —
   not the 2016–2018 one. **This is the identical fabrication pattern the
   AUDIT_BRIEF explicitly names as an already-caught 3.s-session error**, and this
   card's own text claimed to have "deliberately avoided" it — it had not; it
   reproduced it. See **Standing traps** below. Source:
   [Wikipedia: Citizens' Assembly (Ireland)](https://en.wikipedia.org/wiki/Citizens%27_Assembly_(Ireland)).
   Appeared in **2 locations** (DISTINCT-FROM description paragraph;
   cross_era_coupling `observable_signal` prose). **[APPLIED
   gay-marriage-legalization-2015-class.yaml: 186–192 (description — corrected to
   "chaired throughout its entire 2016–2018 run by Justice Mary Laffoy alone,"
   with the Day/Gender-Equality-Assembly distinction spelled out and the
   correction dated), 936–950 (cross_era_coupling `observable_signal` — same
   correction, plus an explicit note that the prior draft's "deliberately avoided
   here" claim was itself false)]**.

## Minor discrepancies — fix queue

1. `gaokao-chinese-college-exam-1952` — 2021 "Double Reduction" (双减) policy
   issuing-body attribution: card said "State Council/Ministry of Education"; the
   actual joint issuers were the **CCP Central Committee General Office** and the
   **State Council General Office** (official title: "Opinions on Further Reducing
   the Burden of Homework and Off-Campus Training for Compulsory Education
   Students"). Year/month/substance were all already correct; only the issuer
   attribution was wrong. Appeared in **4 locations**. **[APPLIED
   gaokao-chinese-college-exam-1952.yaml: 123 (description), 292 (top-level
   sources-list entry, `author` field + correction note appended), 794 (nested
   throughput source entry, `author` field), 867 (notable_instances "Double
   Reduction" entry notes)]** — all four corrected to "CCP Central Committee
   General Office and the State Council General Office" / "CCP Central Committee
   General Office / State Council General Office."

2. `hindu-marriage-act-india-1955` — see CONTRADICTED item 2 above; the
   `t_emerge` correction and the description/source/organizational_history fixes
   are a single combined fix (contradicted fact + structural field), not counted
   twice.

3. `gay-marriage-legalization-2015-class` — Canada's Civil Marriage Act (2005)
   dated "19 July 2005" in the DIFFUSION SEQUENCE description and in a
   `notable_instances` entry; the Senate **passed** the bill 19 July 2005, but
   **Royal Assent** (when it became law) was **20 July 2005**. Country ranking
   (4th country, first in the Americas) was already correct. Appeared in **2
   locations**. **[APPLIED gay-marriage-legalization-2015-class.yaml: 57–61
   (description, DIFFUSION SEQUENCE — now states both the Senate-passage and
   Royal Assent dates), 1415–1427 (notable_instances entry notes — same two-date
   correction)]**.

4. `grandes-ecoles-concours-france-1794` — Bourdieu's *La Noblesse d'État*
   English-translation year misquoted as "1996"; the actual English translation
   (*State Nobility: Elite Schools in the Field of Power*, Stanford University
   Press) was published in **1998**. The French original's 1989 date, used
   throughout the substantive card content (11 other citations of this source all
   correctly cite `year: 1989` with no translation-year claim), was already
   correct — this was a single parenthetical annotation on one top-level source
   entry, not a load-bearing claim repeated elsewhere. **[APPLIED
   grandes-ecoles-concours-france-1794.yaml:205]** — corrected to "trans. State
   Nobility: Elite Schools in the Field of Power, Stanford University Press,
   1998."

5. `singaporean-medisave-1984` — migrant domestic worker (MDW) headcount cited as
   "~310,600 (December 2024)"; official Ministry of Manpower "Foreign workforce
   numbers" data gives the Dec 2024 Work Permit (MDW) figure as **301,600** — a
   ~3% overstatement consistent with a digit-transposition error (301,600 →
   310,600; the audit also checked the adjacent Dec 2025 MOM figure, 316,900, to
   confirm 310,600 wasn't simply a different year's correct figure — it wasn't).
   Source: [MOM Foreign workforce numbers](https://www.mom.gov.sg/documents-and-publications/foreign-workforce-numbers).
   Appeared in **6 locations**, double the 3 the task brief anticipated —
   whole-card grep surfaced three additional occurrences beyond description /
   `inputs` / `phase_snapshots` throughput: a `couplings` inline comment and a
   `landscape_pressure`/tension `name` field. **[APPLIED
   singaporean-medisave-1984.yaml: 124 (description), 190 (coupling_divergence
   claim prose), 277 (tension/landscape-pressure entry name), 371+374 (`inputs`
   throughput name + `quantity: 310600`→`301600`), 566 (couplings inline comment),
   874+877 (`phase_snapshots` throughput name + `quantity`)]** — all six
   (seven counting the two `quantity:` numeric fields) corrected to 301,600 /
   301600.

6. `indian-aanganwadi-childcare-1975` — Palriwala & Neetha, "Care Arrangements and
   Bargains: Anganwadi and Paid Domestic Workers in India" (*International Labour
   Review* 149(4), pp.511–527) cited with `year: 2011`; CrossRef confirms
   publication **December 2010**, not 2011. The card's own hedge ("title
   reproduced from memory") had flagged the *title* as uncertain, but the title
   was in fact exact — the year was the actual error. Appeared in **7 locations**
   (more than the 3 the task brief anticipated) — every occurrence of this source
   across the card's top-level `sources:` list and six nested throughput/tension
   source entries. **[APPLIED indian-aanganwadi-childcare-1975.yaml: 241, 384,
   464, 519, 545, 831, 923 — all seven `year: 2011` → `year: 2010`]**; the
   top-level entry's title-uncertainty hedge (line 241) was also updated to
   record that the title is now confirmed exact via CrossRef, since that
   uncertainty is resolved even though the year uncertainty was the real defect.

*(Task brief item numbering note: the six numbered minors above correspond to
brief items 5, [3→CONTRADICTED], 4, 6, 7, 8 respectively — renumbered here in
card-processing order with the `t_emerge` structural fix folded into its parent
CONTRADICTED item rather than double-counted.)*

## NOT-FOUND — not applied, already appropriately hedged

- `hagwon-korean-cram-school-class` — Kim, Sunwoong & Lee, Ju-Ho, "Private
  Tutoring and the Demand for Education in South Korea." Could not be
  independently located via DuckDuckGo Lite this session either. **[NOT APPLIED
  — already hedged]**: the card had already omitted the publication year rather
  than guessing, and held the source at Medium/0.55 confidence. No escalation
  needed; a successor session with fresh WebSearch budget is the natural place to
  resolve this, not a knowledge-only fix.

## Standing traps

**The Catherine Day / Mary Laffoy Irish-citizens'-assembly chair confusion has now
been independently generated TWICE** — once in session 3.s (Common-Ground-
Collective "King" founder fabrication's sibling error, caught by the 3.s judge
pass) and again in session 3.u's `gay-marriage-legalization-2015-class` card
(caught only by this independent citation audit, despite the card's own authoring-time
text explicitly claiming to have "deliberately avoided" the exact error it then
committed). Two independent authoring passes, working from what should be
well-known corpus history, both produced the same wrong pairing.

**The facts, for the record:**
- **Justice Mary Laffoy** chaired the **2016–2018 Citizens' Assembly** (Ireland)
  for its **entire** run — the body that took up the Eighth Amendment
  (abortion) and whose recommendation fed the 2018 referendum. No mid-assembly
  chair handover occurred.
- **Dr Catherine Day** chaired a **separate, later** body — the **Citizens'
  Assembly on Gender Equality** (announced 2019, reporting approximately
  2020–2021).
- The two names, the two bodies, and the two topics (abortion vs. gender
  equality) are all distinct. The recurring error is pairing Laffoy's assembly
  with Day's name, as if one chair succeeded the other mid-run on the same
  body.

**Standing instruction for every future audit and every future authoring pass**:
grep any card mentioning Irish citizens' assemblies — by name ("Citizens'
Assembly," "Convention on the Constitution") or by topic (abortion, marriage
equality, gender equality, biodiversity, or any other Irish CA-deliberated
question) — for the strings "Laffoy" and "Catherine Day" together. If both
appear in the same paragraph or the same `notable_instances`/coupling entry,
stop and verify which specific assembly is being described before trusting the
chair attribution. This is now a two-time-independently-generated failure mode,
not a one-off slip — treat it with the same standing suspicion the corpus
already applies to founder/chair attributions generally (per the 3.s
"Common Ground Collective / King" precedent), but scoped specifically to this
name pair.

## Process findings

- **Whole-card-grep discipline caught materially more occurrences than the
  orchestrator brief's location counts anticipated on 3 of the 6 minor/contradicted
  fixes**: the gaokao "3+1+2" defect actually appeared in 5 locations (brief said
  3 — missed the keju-comparison paragraph and `organizational_history`); the
  medisave MDW headcount appeared in 6 locations (brief said 3 — missed a
  `couplings` inline comment and a tension/`landscape_pressure` entry name); the
  aanganwadi Palriwala & Neetha year appeared in 7 locations (brief said 3 — every
  nested throughput/tension source entry across the card, not just the top-level
  bibliography). This reconfirms 3.s's and 3.t's hard-won lesson: **always
  whole-card-grep before treating an orchestrator brief's location count as
  exhaustive** — briefs are written from the audit slice's own (necessarily
  partial, single-pass) enumeration, not a systematic grep.
- **A structural field can silently inherit a prose defect**: `hindu-marriage-act-
  india-1955`'s `t_emerge: 1951` was not itself flagged by any audit slice as a
  separate error — it surfaced only because the fix-agent traced the description's
  1951-introduction claim through to every field that referenced that date. Any
  future citation-fix pass touching a founding/introduction-year defect should
  check `t_emerge` (and, per the task brief's own instruction, `couplings`/
  `phase_snapshots` for §8.1 consistency) even when the audit slice's findings
  file only mentions the prose location.
- **A card's own "we already fixed this" claim is not evidence the fix
  happened**: `gay-marriage-legalization-2015-class` explicitly narrated, in its
  own authored text, that it had "deliberately avoided" the Laffoy/Day
  confusion — while committing it. Self-reported defect-avoidance claims inside
  card prose should be treated as a claim to verify, not a signal to skip
  verification of that exact sub-claim.
- Search-budget conditions matched 3.t's harder-than-3.s starting point:
  WebSearch quota was exhausted (0/N successful calls) before all three slices
  began. 100% of this session's verification used the WebFetch fallback ladder:
  direct Wikipedia (English + German for the Pflegeversicherung card), CrossRef's
  bibliographic-search API (`api.crossref.org/works?query.bibliographic=...`),
  OpenLibrary's JSON search API, government/institutional primary sources
  (gesetze-im-internet.de, bundesverfassungsgericht.de, mom.gov.sg, moh.gov.sg,
  cpf.gov.sg, indiacode.nic.in, pib.gov.in, api.sci.gov.in), and DuckDuckGo Lite
  (`lite.duckduckgo.com/lite/`) as the last-resort fallback. DuckDuckGo HTML
  (`html.duckduckgo.com`) was skipped entirely per the 3.u-addendum's explicit
  instruction, continuing 3.t's finding that it is CAPTCHA-blocked and no longer
  a usable fallback.
- Two cards' self-flagged "not independently reverified this session" hedges
  were resolved by this pass and, in every case, **confirmed rather than
  corrected** the card's existing claim: `hagwon-korean-cram-school-class`'s
  Constitutional Court ruling date (resolved to 27 April 2000) and Megastudy's
  founding year (resolved to 2000); `bismarckian-pflegeversicherung-1995`'s
  BVerfG case citation and 2005 surcharge date. These are flagged as
  confidence-upgrade candidates for a future authoring touch, not fix-queue
  items — appropriately calibrated self-doubt, not a citation problem.
