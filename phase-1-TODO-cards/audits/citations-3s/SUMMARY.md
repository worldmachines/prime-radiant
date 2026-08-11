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
2. `platform-cooperative-federation-class` — CoopCycle "founded 2016 by Nicolas
   Mendez" (l.89 + l.1207): fabricated name. Developer: Alexandre Segura; platform
   2016; formal association Sept 2017.
3. `indigenous-data-sovereignty-class` — BC (Biocultural) Labels co-created by Jane
   Anderson **and Maui Hudson** (2019); Kim Christen is TK Labels only.
4. `disaster-collectivism-network-class` — `notable_instances[0].notes` (l.895)
   still carries the "crow/Rahim/King" founder fabrication that 3.s fixed in the
   `description` block. Real founders: scott crow, Malik Rahim, Sharon Johnson.
5. `citizens-assembly-deliberation-class` — First Report year fixed to 2017 in
   bibliography (l.206) but still 2018 at l.490 (`outputs`) and l.949
   (`phase_snapshots`).
6. `buen-vivir-andean-coordination-class` — cites Freedom Charter (1955) as the
   anti-apartheid "cooperative strand"; primary text contains no cooperative
   language (calls for nationalization/state ownership). Remove or recast.
7. `community-radio-india-class` — claims Telegraph Act 1885 is "still the
   operative statutory root" of Indian broadcast licensing. **Telecommunications
   Act 2023 repealed the 1885 Act** before authoring date. STRUCTURAL: a
   `landscape_pressure` entry and a `hostile_inheritance` cross-era coupling are
   built on the false claim — needs re-derivation, not a string swap.
8. `public-interest-internet-archive-class` — "designated a library under
   California law, AB 1750, 2013" (×2): designation was 2007; AB 1750 (2013–14) is
   an unrelated ethnic-studies bill. Fabricated/misattributed legal instrument.
9. `public-interest-internet-archive-class` — UMG v. Internet Archive framed as
   unresolved and driving `landscape_pressure` 0.85 + "two simultaneous ongoing
   federal lawsuits". Suit settled Sept 2025, ~11 months pre-authoring. STRUCTURAL:
   recast pressure intensity + narrative.

## Minor discrepancies (14 — see slice files; highlights)

- Te Mana Raraunga founding better dated 19 Oct 2015 (card reasons t_active_start
  from 2016) [E]
- 2021 PIF declaration title has "and Continental Shelves" wrongly appended, ×3 [E]
- Scholz 2023 subtitle misquoted [C]; Kauffman & Martin subtitle misquoted [D]
- NZ Public Finance (Wellbeing) Amendment Act passed June 2020, not tied-to-2019 [B]
- Deep Adaptation "10,000 members" was 3 platforms combined, not the FB group [B]
- CARE Principles primary authorship = GIDA; card credits only Te Mana Raraunga [B]
- BC 2009 electoral-reform referendum (39%) was a clear loss, not "narrowly
  rejected" [A]; Porto Alegre PB cancelled 2017 not 2016 [A]; Chiemgauer demurrage
  cadence [A]; Lietaer subtitle variant [A]; Freire first publication likely
  Spanish 1968, not Portuguese [D]; Maiam nayri Wingara 2017-vs-2018 (already
  STUB-flagged) [E]

## De-stub opportunities (upgrade STUB → CANON with primary source)

- Falepili Union statehood/maritime-permanence clause = Article 2(2)(b) [E]
- ICJ climate advisory opinion date confirmed 23 July 2025 [E]

## Left unverified — cleanup pass queued (WebFetch-fallback method)

- relocalization-currency-class: Peter North 2007 book, Sardex, Circles, Brixton
  Pound (slice-A quota casualties; flagged NOT-FOUND-due-to-quota, not wrong)
- community-radio-india-class: O'Connor 1990 Bolivian miners'-radio (already
  STUB-flagged; fallback 404'd)
- civic-data-trust-class: ODI three-pilots "no working legal trust" claim (already
  STUB-flagged; partially confirmed)

## Process findings

- `community-radio-india-class` does not use the `[CANON]` notes-tagging
  convention at all (audited via its GROUND TRUTH ANCHORS block) — needs a tagging
  pass for sibling consistency.
- **Lesson (2 incidents)**: defects recur in multiple locations per card;
  both the "King founder" and "2018 report year" fixes previously landed in ONE
  location while the same error survived elsewhere in the same file. All fixes in
  the queue above must be applied via whole-card grep for every occurrence.
- WebSearch quota is session-wide (~200 calls), exhausted mid-audit; slices B/D/E
  finished at the same evidentiary bar via WebFetch against primary sources.
  Future audit briefs should name the WebFetch fallback explicitly.
