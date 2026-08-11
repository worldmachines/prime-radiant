# Citation audit synthesis — 3.s batch (§1.7.e), 2026-08-10

Five parallel Sonnet auditors (slices A–E, method in `AUDIT_BRIEF.md`), all five
STATUS lines in (A: PARTIAL-by-quota, B/C/D/E: COMPLETE). Per-item detail lives in
`slice-{A..E}.md`; this file is the orchestrator's synthesis + fix queue.

## Totals

~217 CANON items checked across all 19 cards of the 3.s batch:
**184 verified · 14 minor-discrepancy · 9 distinct CONTRADICTED facts · 6 left
unverified** (4 slice-A WebSearch-quota casualties + 2 already-STUB-flagged items
whose fallback fetches failed). Clean cards (zero defects): african-feminist (10/10),
swadeshi-postdevelopment (12/12), fab-city, open-source-pharma.

## CONTRADICTED — fix queue for merge duty (apply with whole-card grep, see §Lesson)

1. `ecological-debt-coordination-class` — banner (l.13) + `notable_instances` say
   Acción Ecológica "coined" ecological debt. Coined 1992 by María Luisa Robleto &
   Wilfredo Marcelo (Instituto de Ecología Política, Chile); AE popularized from 1997.
   Body prose (l.75–78) is already correct ("popularized").
   **[APPLIED ecological-debt-coordination-class.yaml:13,220,1159-1162]** — banner,
   source-entry notes, and `notable_instances` notes all corrected to "popularized
   from 1997" with the true 1992/Robleto-Marcelo coinage attribution added.
2. `platform-cooperative-federation-class` — CoopCycle "founded 2016 by Nicolas
   Mendez" (l.89 + l.1207): fabricated name. Developer: Alexandre Segura; platform
   2016; formal association Sept 2017.
   **[APPLIED platform-cooperative-federation-class.yaml:89-90,236,1207-1208]** —
   description, source-entry, and `notable_instances` notes all corrected to
   Alexandre Segura (developer, 2016) / formal association Sept 2017; Scholz 2023
   subtitle also corrected on this card as part of the minor-discrepancy pass (see
   below).
3. `indigenous-data-sovereignty-class` — BC (Biocultural) Labels co-created by Jane
   Anderson **and Maui Hudson** (2019); Kim Christen is TK Labels only.
   **[APPLIED indigenous-data-sovereignty-class.yaml:32-33,122-127,358-366,and 3
   more `sources:` entries at the CoopCycle-pattern-matching author-field
   (replace_all)]** — banner, description, and all 4 "Anderson, Jane & Christen,
   Kim" source-entry author fields split to distinguish TK Labels (Anderson &
   Christen) from BC Labels (Anderson & Hudson, 2019). Te Mana Raraunga founding
   date (19 Oct 2015 inaugural meeting vs. 2016 charter) also corrected on this
   card as part of the minor-discrepancy pass (see below).
4. `disaster-collectivism-network-class` — `notable_instances[0].notes` (l.895)
   still carries the "crow/Rahim/King" founder fabrication that 3.s fixed in the
   `description` block. Real founders: scott crow, Malik Rahim, Sharon Johnson.
   **[APPLIED disaster-collectivism-network-class.yaml:895]** — "crow/Rahim/King"
   → "crow/Rahim/Johnson".
5. `citizens-assembly-deliberation-class` — First Report year fixed to 2017 in
   bibliography (l.206) but still 2018 at l.490 (`outputs`) and l.949
   (`phase_snapshots`).
   **[APPLIED citizens-assembly-deliberation-class.yaml:489-491,915,949-951]** —
   whole-card grep found 3 remaining occurrences (not 2) at lines ~491, ~917, and
   ~951 post-edit; all corrected 2018→2017. BC 2009 referendum wording also
   corrected on this card as part of the minor-discrepancy pass (see below).
6. ~~`buen-vivir-andean-coordination-class`~~ — **CARD-ID CORRECTION**: this
   SUMMARY.md line misattributed the defect. Per slice-D.md's actual evidence
   table, the Freedom Charter/"cooperative strand" defect is in
   **`ubuntu-cooperatives-southern-africa-class`**, not buen-vivir. Cites Freedom
   Charter (1955) as the anti-apartheid "cooperative strand"; primary text
   contains no cooperative language (calls for nationalization/state ownership).
   **[APPLIED ubuntu-cooperatives-southern-africa-class.yaml:105-110,261]** —
   recast as "shared-economy strand" (the wealth-sharing clause's actual content)
   rather than "cooperative strand"; description and source-entry notes both
   corrected. (buen-vivir-andean-coordination-class.yaml's own defect — the
   Kauffman & Martin subtitle misquote — is handled separately below; that card
   does not reference the Freedom Charter at all.)
7. `community-radio-india-class` — claims Telegraph Act 1885 is "still the
   operative statutory root" of Indian broadcast licensing. **Telecommunications
   Act 2023 repealed the 1885 Act** before authoring date. STRUCTURAL: a
   `landscape_pressure` entry and a `hostile_inheritance` cross-era coupling are
   built on the false claim — needs re-derivation, not a string swap.
   **[APPLIED community-radio-india-class.yaml:39-47(banner),316-352(source entry
   + new Telecommunications Act 2023 source entry added),544-558(landscape_pressure
   `colonial_statute_licensing_root_persistence`, intensity 0.50→0.45),
   964-999(hostile_inheritance cross_era_coupling, strength 0.60→0.55, severity
   0.55→0.50, confidence 0.58→0.52)]** — re-derived per the brief's guidance: the
   Telecommunications Act 2023 (assented 25 Dec 2023, Sec. 60(1)) repealed the 1885
   Act; its Sec. 6/60(2) savings clause continues existing licences, so the
   hostile-inheritance/licensing-control-persistence argument now runs through
   statutory succession rather than the repealed Act's direct continuation. Also
   used this pass to run the CANON-tagging work item (item 4 below) on this same
   card's full `sources:` list, and to fix the Freire Spanish/Portuguese
   minor-discrepancy (below).
8. `public-interest-internet-archive-class` — "designated a library under
   California law, AB 1750, 2013" (×2): designation was 2007; AB 1750 (2013–14) is
   an unrelated ethnic-studies bill. Fabricated/misattributed legal instrument.
   **[APPLIED public-interest-internet-archive-class.yaml: 6 locations —
   description ~l.125-131, source-entry notes ~l.378, cross_era_coupling
   observable_signal ~l.1049, notable_instances notes ~l.1495-1503, plus 2 more
   "AB 1750" occurrences]** — year corrected to 2007 everywhere; the "AB 1750"
   citation removed/flagged as fabricated. Correct bill/statute number for the
   2007 designation was **not** identified even after a dedicated WebFetch
   re-check this session — left as `[STUB-citation: exact legal instrument]`, a
   successor with WebSearch budget should locate it.
9. `public-interest-internet-archive-class` — UMG v. Internet Archive framed as
   unresolved and driving `landscape_pressure` 0.85 + "two simultaneous ongoing
   federal lawsuits". Suit settled Sept 2025, ~11 months pre-authoring. STRUCTURAL:
   recast pressure intensity + narrative.
   **[APPLIED public-interest-internet-archive-class.yaml: ~10 locations —
   description ~l.148-158, source-entry ~l.390, "two simultaneous" framing
   ~l.264-269, hostile_inheritance coupling comment + observable_signal
   ~l.960-990, landscape_pressure `copyright_litigation_against_digital_lending...`
   intensity 0.85→0.65 ~l.554-570, `regime: chaotic` comment, phase_snapshot
   state-variable comment, class_agency_delta comment, and the
   "umg-recordings-v-internet-archive-resolution" signpost marked FIRED]** —
   settled 15 Sept 2025 per Internet Archive's own blog + Reuters/SF
   Chronicle/Rolling Stone corroboration (confidential resolution, dismissal with
   prejudice pending performance conditions, no judgment/liability admission);
   intensity recalibrated down from 0.85 to 0.65 per the brief's instruction
   (one adjudicated defeat + one settled-not-adjudicated suit, not two live
   fronts) — recalibration rationale recorded inline as a YAML comment.

## Minor discrepancies (14 — see slice files; highlights)

- Te Mana Raraunga founding better dated 19 Oct 2015 (card reasons t_active_start
  from 2016) [E] — **[APPLIED indigenous-data-sovereignty-class.yaml:108-110,
  331-336,615-620]** — description, source entry, and t_active_start comment all
  corrected to "formed 19 Oct 2015 (Hopuhopu), Charter approved 5 Apr 2016";
  t_active_start left at 2016 (still defensible via USIDSN's 2016 founding +
  TMR's charter-adoption date) but the reasoning comment now states the true
  dates rather than "both found in 2016."
- 2021 PIF declaration title has "and Continental Shelves" wrongly appended, ×3 [E]
  — **[APPLIED pacific-climate-resilience-network-class.yaml: 3 `work:` fields
  (source entry, output, state_variables) + description l.140-142]** — "and
  Continental Shelves" removed from all 4 occurrences (3 flagged + 1 description
  mention the slice note didn't separately count).
- Scholz 2023 subtitle misquoted [C] — **[APPLIED
  platform-cooperative-federation-class.yaml:218-221]** — corrected to "Own This!
  How Platform Cooperatives Help Workers Build a Democratic Internet".
  Kauffman & Martin subtitle misquoted [D] — **[APPLIED
  buen-vivir-andean-coordination-class.yaml: 3 occurrences via replace_all]** —
  corrected to "Strategies for Building a More Sustainable Future".
- NZ Public Finance (Wellbeing) Amendment Act passed June 2020, not tied-to-2019
  [B] — **[APPLIED wellbeing-economy-government-class.yaml:27-33,99-104]** —
  description and source-entry notes both corrected to sequence the 2019 budget
  (policy commitment) before the June 2020 statutory amendment.
- Deep Adaptation "10,000 members" was 3 platforms combined, not the FB group [B]
  — **[APPLIED ecological-grief-collective-class.yaml: 4 locations —
  description l.79-89, tep_paradigm_primary comment, hostile/parasitic-coupling
  observable_signal, self_organized_criticality comment]** — all corrected to
  "Facebook + LinkedIn + Ning combined."
- CARE Principles primary authorship = GIDA; card credits only Te Mana Raraunga
  [B] — **[APPLIED civic-data-trust-class.yaml:30-37(banner),301-306(source
  entry)]** — author field changed to lead with GIDA, Te Mana Raraunga recast as
  antecedent influence.
- BC 2009 electoral-reform referendum (39%) was a clear loss, not "narrowly
  rejected" [A] — **[APPLIED citizens-assembly-deliberation-class.yaml:391-395]**;
  Porto Alegre PB cancelled 2017 not 2016 [A] — **[APPLIED
  participatory-budgeting-municipality-class.yaml: description l.44-49, tension
  claim l.86-92, landscape_pressure comment l.234-236, notable_instances
  l.791-799 (t_active_end 2016→2017)]**; Chiemgauer demurrage cadence [A] —
  **[APPLIED relocalization-currency-class.yaml: description l.26-30,
  notable_instances notes l.695]** — corrected to "3%-per-six-months
  renewal-sticker, ~3-year full cycle" per Wikipedia, not strictly quarterly;
  Lietaer subtitle variant [A] — **[APPLIED relocalization-currency-class.yaml:
  118-124]** — independently verified this session (Wikipedia's dedicated
  article on the book) as "Beyond Greed and Scarcity"; the card's prior
  "Creating New Wealth, Work, and a Wiser World" is not attested for any edition
  found and has been corrected, not just flagged; Freire first publication likely
  Spanish 1968, not Portuguese [D] — **[APPLIED community-radio-india-class.yaml:
  ~388-397]**; Maiam nayri Wingara 2017-vs-2018 (already STUB-flagged) [E] —
  **[NOT APPLIED — no edit needed]**: slice-E's own finding is that this
  confirms the card's existing self-flagged uncertainty rather than discovering
  a new defect ("this is a confirmation of the card authors' own caution rather
  than a new defect"); left as-is in
  indigenous-data-sovereignty-class.yaml.

## De-stub opportunities (upgrade STUB → CANON with primary source)

- Falepili Union statehood/maritime-permanence clause = Article 2(2)(b) [E] —
  **[APPLIED pacific-climate-resilience-network-class.yaml:131-136(description),
  308-310+695-702(source entries, both occurrences)]**
- ICJ climate advisory opinion date confirmed 23 July 2025 [E] — **[APPLIED
  pacific-climate-resilience-network-class.yaml:119-125(description),
  306-310(source entry)]**

## Left unverified — cleanup pass queued (WebFetch-fallback method)

See dated "## Cleanup pass — 2026-08-10" section at the end of this file for
full verdicts and evidence. Summary: all 6 items resolved this session (5
de-stubbed to CANON, 1 partially de-stubbed with a residual caveat) — none
were confirmed wrong.

- relocalization-currency-class: Peter North 2007 book, Sardex, Circles, Brixton
  Pound (slice-A quota casualties; flagged NOT-FOUND-due-to-quota, not wrong)
  — **[RESOLVED — all 4 confirmed CANON]**
- community-radio-india-class: O'Connor 1990 Bolivian miners'-radio (already
  STUB-flagged; fallback 404'd) — **[RESOLVED — confirmed CANON]**
- civic-data-trust-class: ODI three-pilots "no working legal trust" claim (already
  STUB-flagged; partially confirmed) — **[RESOLVED — de-stubbed to CANON with a
  residual caveat: the qualitative finding is corroborated by the ODI's own
  public framing, but the full report body with a pilot-by-pilot breakdown was
  not independently re-fetched (404s)]**

## Process findings

- `community-radio-india-class` does not use the `[CANON]` notes-tagging
  convention at all (audited via its GROUND TRUTH ANCHORS block) — needs a tagging
  pass for sibling consistency.
  **[APPLIED community-radio-india-class.yaml: all 10 top-level `sources:`
  entries]** — added explicit `CANON: ...` prefixes (9 entries) or an explicit
  `[STUB-citation]`-prefixed rewrite (1 entry, O'Connor — later de-stubbed to
  CANON in the cleanup pass below) consistent with sibling-card convention.
- **Lesson (2 incidents)**: defects recur in multiple locations per card;
  both the "King founder" and "2018 report year" fixes previously landed in ONE
  location while the same error survived elsewhere in the same file. All fixes in
  the queue above must be applied via whole-card grep for every occurrence.
  **Confirmed again this session**: citizens-assembly's "2018" report-year defect
  had *3* remaining occurrences, not the 2 the audit slice found; several other
  fix-queue items (CoopCycle founder, AB 1750, UMG "unresolved") also recurred in
  3-10+ locations each once cross_era_couplings, phase_snapshots, and
  notable_instances blocks were grepped alongside the description/sources blocks
  the audit slices focused on.
- WebSearch quota is session-wide (~200 calls), exhausted mid-audit; slices B/D/E
  finished at the same evidentiary bar via WebFetch against primary sources.
  Future audit briefs should name the WebFetch fallback explicitly.
  **Confirmed again this session**: WebSearch was still at 200/200 quota when
  this fix pass began; every verification below (including the entire cleanup
  pass) was done via WebFetch against DuckDuckGo HTML, Wikipedia, and primary
  sources (icj-cij.org, dfat.gov.au, forumsec.org, ERIC, Project MUSE, Internet
  Archive's own blog, university press catalogs, government/court filings).
- **New finding**: SUMMARY.md's own CONTRADICTED-fix-queue item 6 misattributed
  a defect to the wrong card (`buen-vivir-andean-coordination-class` instead of
  `ubuntu-cooperatives-southern-africa-class`) — the orchestrator's synthesis
  pass introduced a transcription error not present in the underlying slice-D.md
  evidence. Fixed at the correct card; flagging so future syntheses double-check
  card IDs against the slice file before writing the queue.

## Cleanup pass — 2026-08-10 (citation-fix session, method: WebFetch against
## DuckDuckGo HTML + primary/authoritative sources; WebSearch quota exhausted)

All 6 previously-left-unverified items were resolved this session. None were
found to be wrong — all corroborate the cards' existing claims and have been
de-stubbed to CANON (one with a residual caveat, noted).

1. **North, Peter, "Money and Liberation: The Micropolitics of Alternative
   Currency Movements" (2007)** — CONFIRMED. University of Minnesota Press,
   ISBN 9780816649631; also on Archive.org
   (archive.org/details/moneyliberationm0000nort). De-stubbed to CANON in
   `relocalization-currency-class.yaml`.
2. **Sardex (Sardinia, founded 2010)** — CONFIRMED. B2B mutual-credit network,
   internal non-convertible euro-equivalent unit; founders Carlo Mancosu,
   Gabriele Littera, Giuseppe Littera, Franco Contu, Piero Sanna (monneta.org,
   money2069.com, italianfacts.com). Description prose in
   `relocalization-currency-class.yaml` updated with founder names and
   confirmation.
3. **Circles (Berlin, founded 2020)** — CONFIRMED, with a nuance. The Circles
   Coop entity was founded 2020; the Berlin blockchain-UBI *pilot* specifically
   launched in 2021 and ran until the Coop ceased operations in late 2023
   (Frontiers in Blockchain; arXiv 2504.02714). Card's "Berlin, founded 2020"
   conflates the two dates — corrected with both years noted in
   `relocalization-currency-class.yaml`.
4. **Brixton Pound (South London, 2009+)** — CONFIRMED exactly. Launched by
   Transition Town Brixton 17 Sept 2009, first trading day 18 Sept 2009
   (Wikipedia). Description prose in `relocalization-currency-class.yaml`
   updated with the precise launch dates.
5. **O'Connor, Alan, "Bolivian tin-miners' union radio stations" (1990)** —
   CONFIRMED and precisely identified: "The Miners' Radio Stations in Bolivia:
   A Culture of Resistance," *Journal of Communication*, Vol. 40, Issue 1
   (1990), pp. 102-110. Corroborated independently across 4 sources: ERIC
   (EJ408384, primary bibliographic confirmation), Oxford Academic/JOC,
   DeepDyve, and Archive.org's JOC-1990-vol-40 index. Author name corrected
   from "O'Connor, Alan A." to "O'Connor, Alan" (no middle initial found in any
   source) and de-stubbed to CANON in `community-radio-india-class.yaml`.
6. **ODI, "Data trusts: lessons from three pilots" — "pilots did not produce a
   working legal trust" claim** — PARTIALLY CONFIRMED. Report title, year
   (2019), and the 2018 ODI/Innovate UK/Office for AI partnership all confirmed
   via theodi.org's own report page. The specific "did not produce a working
   legal trust" finding is corroborated by the ODI's own public framing
   elsewhere on its site ("Data trusts are not legal trusts but they take what
   we have learnt from them") but the full report body with a pilot-by-pilot
   outcome breakdown could not be independently re-fetched this session (report
   PDF and subpages returned 404s). De-stubbed to CANON in
   `civic-data-trust-class.yaml` with this residual caveat recorded inline —
   a successor with either WebSearch budget or direct report access should
   close the remaining gap.

### Nollywood card (3.t judge year flags) — resolved this session

Two judge-flagged year suspicions in `nollywood-nigerian-cinema-1992.yaml`,
resolved via WebFetch (not guessed):

- **McCall, "Nollywood Confidential: The Unlikely Rise of Nigerian Video
  Film"** — card said 2007; judge suspected 2004 in *Film International*.
  CONFIRMED via Project MUSE (muse.jhu.edu/issue/13015/online): published in
  *Transition*, Issue 95, Vol. 13 No. 1 (2004), pp. 98-109 — the year 2004 was
  right, but the venue is *Transition*, not *Film International* (no McCall
  piece in *Film International* was found). **[APPLIED — 8 occurrences via
  whole-card replace, year 2007→2004, plus the bibliography entry's notes.]**
- **Haynes & Okome, "Cinema and Social Change in West Africa"** — card said
  1998; judge suspected 1995 vs. a possible confusion with the *Nigerian Video
  Films* volume (1997/2000 editions). CONFIRMED two distinct works exist:
  "Cinema and Social Change in West Africa" (Haynes & Okome, Nigerian Film
  Corporation, 1995 original / 1997 revised impression) is the co-authored
  work this card actually cites and describes; "Nigerian Video Films" (Haynes
  alone, ed., 1997 Nigerian ed. / revised & expanded 2000, Ohio University
  Press) is a *different*, separately-edited volume not cited on this card.
  Matched the correction to the work the card describes: 1998→1995. **[APPLIED
  — 4 occurrences via whole-card replace, plus the bibliography entry's
  notes.]**
