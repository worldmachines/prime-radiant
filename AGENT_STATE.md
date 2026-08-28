# AGENT_STATE — card session 3.v (§1.7.h biophysical / agronomic / material)

## Mission

Author ~20 Machine Cards for §1.7.h (crops, livestock, water, mining as civilizational machines)
into `data/01_raw/cards/`, taking the corpus 400 → ~420/500. Session cap ~20; STOP at the cap or
the cluster, whichever comes first. Do NOT start §1.7.i.

Branch: `worktree-agent-ab9ed7ac1d8b19f86` (worktree at
`/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-ab9ed7ac1d8b19f86`),
based on `main` @ `8ea14cb`.

## DONE

- Pre-flight disk grep: **none** of the 22 seed ids are on disk; no near-duplicate under a
  different id. Adjacent-but-distinct cards that new cards must differentiate from (recorded so a
  successor does not redo the grep): `three-field-crop-rotation-1000`,
  `manorial-system-carolingian-800`, `agroforestry-cooperative-class`, `seed-saving-network-class`,
  `water-stewardship-watershed-class`, `freshwater-sanitation-municipal-1840s`, `suez-canal-1869`,
  `panama-canal-1914`, `manchester-cotton-mill-complex-1780`, `east-india-company-1600` /
  `-instance-1709`, `potosi-silver-mountain-1545`, `aztec-mexica-tribute-1428`,
  `place:johannesburg-1886-2025`, `place:mexico-city-1500-2025`, `standard-oil-1870`,
  `us-steel-corporation-1901`, `national-park-1872`, `conservation-ngo-1960`,
  `bioregional-rewilding-2020`, `indian-colonial-railway-state-1853`.
- Reusable gate script written (round-trip, §8.1 both directions, empty-window scan, §12.1.6 both
  directions, cross-era kind/path_type, §B.3 DM/LM density, Tensions grammar, DISTINCT FROM
  banner, dangling-target soft scan, then `validate_card_collection` over the whole corpus).
  Path: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/800a5fe2-1f2a-47a4-8d30-10640cd8b6e5/scratchpad/gate.py`
  Smoke-tested against 2 existing cards; behaves.
- **SB1 (4 crop cards) landed, gated, committed.** `rice-paddy-east-asia-class` (988 ln),
  `maize-mesoamerica-class` (1306), `potato-andean-then-irish-class` (1149),
  `wheat-mediterranean-class` (1253). Gate: round-trip 4/4, §8.1 both directions 0,
  empty-window 0, §12.1.6 both directions 0, Tensions 4/4 × 4 entries with
  `heretic_incubation` on all four, DISTINCT FROM 4/4, `validate_card_collection` PASS at 404.
  **Zero hard AND zero soft findings** — every referenced target resolves on disk.
  Corpus 400 → 404.
- **SB2 (4 plantation/trade-crop cards) landed, gated, committed.**
  `sugar-cane-caribbean-plantation-class` (1016 ln), `cotton-american-south-plantation-1793`
  (1076→1027), `opium-bengal-china-trade-class` (1102→1053),
  `coffee-ethiopian-then-brazilian-colombian-class` (1263 — over the 700–1100 band; the author
  flagged it rather than cutting citations, which is the right call). Gate after fixes: 0 hard,
  0 soft; `validate_card_collection` PASS at 408. All four carry `heretic_incubation`; the
  plantation trio (sugar↔cotton↔coffee) is mutually reciprocated, so no one-way hubs.
  Corpus 404 → 408.
- **SB3 (livestock + first water) landed, GATED, committed `e9dfb24`.**
  `cattle-american-great-plains-class` (1044 ln), `tyson-broiler-chicken-system-1935` (1096),
  `factory-fishing-fleet-class` (1096), `mesopotamian-canal-irrigation-class` (1096).
  These four were authored by orphaned sub-agents after the 2026-08-11 supervisor stop and sat
  UNGATED in `bde3f04`; the orchestrator ran the gate on 2026-08-27: **0 hard, 0 soft**,
  `validate_card_collection` PASS at 412. The known tyson↔factory-fishing sibling risk resolved
  as a legitimate ONE-WAY edge — `supplies_fishmeal_feedstock_to` is directional (fishmeal into
  broiler feed; no reverse flow), so the 3.t one-way-hub rule (which governs symmetric
  `parallel_class` edges) does not apply. One stale prose fix applied to tyson's DECLINED
  COUPLINGS item (6). Corpus 408 → 412.

- **NEW GATE CHECK ADDED THIS SESSION — and it immediately caught 4 real defects.** The gate now
  also asserts `window_start <= the SOURCE card's own t_active_end`, the mirror image of the
  3.t escalation (#1), which only covered the target side. It caught: cotton (ends 1940) →
  `walmart-logistics-complex-1962` [1962] and → `ecological-debt-coordination-class` [1997];
  opium (ends 1917) → `place:hong-kong-1980-2020` [1980] and → `ecological-debt-coordination-class`
  [1997]. All four were scrupulously authored, low-strength, `[EXTRAP]`, correctly reasoned — and
  all four asserted a temporal overlap that never existed. **Fixed by removing the edges and
  writing the relations into `description` under a `DECLINED COUPLINGS` heading** (not YAML
  comments — comments are discarded by the shredder, per 3.t finding #5). Both cards now carry
  `cross_era_couplings: []`, which is legal for MM cards.
- Common dispatch brief written to
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/800a5fe2-1f2a-47a4-8d30-10640cd8b6e5/scratchpad/pr-3v-common.md`

## IN PROGRESS — SB4 (water) not yet dispatched

SB3 is CLOSED and GATED (see DONE). Next action: dispatch SB4 (4 water cards), then SB5
(4 mining cards). Cap: 16 gated so far, session cap ~20 → SB4 lands at 416, SB5 at 420
which is the cap. SB5 may need to roll to the next session if the window is short.

## SB2 history (2026-08-11, after the 5-hour-wall kill and resume)

**Wall incident**: the session was killed mid-SB2 at ~04:57. Of the four SB2 sub-agents, only
`sugar-cane-caribbean-plantation-class` had written its file; cotton, opium and coffee wrote
nothing. Net cost: three cards re-dispatched, zero committed work lost.

**The sugar draft was inspected as a half-write suspect and CLEARED.** 1016 lines, every section
present through `phase_snapshots`, clean ending, gate PASS (0 hard). Its only two soft findings
were dangling references to the killed cotton and coffee siblings, which the re-dispatch resolves.
Two notes: (a) `target:` at top level is a **legitimate `Machine` field** (schema.py line 1111),
not stray junk — `model_config = STRICT` sets `extra="forbid"`, so any real stray key would have
failed round-trip; (b) one duplicated `class_parent_id: null` key was removed by the supervisor
(same sloppiness class as 3.u's duplicate `dm_current`).

Uncommitted right now: `data/01_raw/cards/sugar-cane-caribbean-plantation-class.yaml` (gated,
awaiting its three siblings so the sub-batch commits together).

Re-dispatched and in flight: `cotton-american-south-plantation-1793`,
`opium-bengal-china-trade-class`, `coffee-ethiopian-then-brazilian-colombian-class`. Each was
pointed at the completed sugar card as a structural model and told to reciprocate its
`parallel_class` couplings (the one-way-hub defect from 3.t).

Verified facts for SB2–SB5 are banked at `<scratchpad>/pr-3v-verified-facts.md` — pass that file
to every remaining sub-agent alongside `pr-3v-common.md`. It contains six places where the seed
list itself is factually wrong.

## ESCALATION opened 2026-08-27 — empty cross_era_couplings with eligible targets

The gate gained a check (`gate_3v.py`, empty-list justification) after the Grand Canal card
passed while asserting in prose that its empty `cross_era_couplings` was arithmetically
forced. It was not: six targets were eligible. `[]` is legal for MM cards so nothing tripped,
and the false reason lived in `description`, which the shredder ingests as a claim.

Running the new check over the already-committed SB2 cards found two more:

- `cotton-american-south-plantation-1793` — **9** eligible targets, incl.
  `place:mumbai-1850-2025` and `machine:swadeshi-postdevelopment-india-class`.
- `opium-bengal-china-trade-class` — **7** eligible, incl. the same two.

These are probably not merely unjustified — they look like genuinely MISSED couplings. Both
cards were left with `cross_era_couplings: []` earlier this session when the supervisor
REMOVED edges that failed the new empty-window check (cotton → walmart-logistics-complex-1962
and → ecological-debt-coordination-class; opium → place:hong-kong-1980-2020 and →
ecological-debt-coordination-class). The removal was correct; the mistake was not then
searching for VALID replacements. Bombay's cotton mills and the 1861-65 cotton famine, and
the swadeshi boycott of British cloth, are documented mechanisms sitting inside legal windows.

**Handle at the session close gate**, not mid-chain: one agent, both cards, add
DECLINED CROSS-ERA COUPLINGS paragraphs and ADD any coupling that genuinely holds. Re-run
ingest + embeddings afterward since couplings change the graph channel. Do not let this
silently become "prose fix only" — the point is the missing edges.

Also worth a corpus-wide sweep at Phase-1 close: how many other MM cards carry `[]` with
eligible targets? The check makes that a one-command query.

## NEXT (sub-batches, in order; ≤4 Sonnet sub-agents each, one card each)

- ~~SB1 crops A (DONE, committed f2e1da2)~~: `rice-paddy-east-asia-class`, `maize-mesoamerica-class`,
  `potato-andean-then-irish-class`, `wheat-mediterranean-class`
- ~~SB2 crops B / plantation (DONE, committed e4284a6)~~: `sugar-cane-caribbean-plantation-class`,
  `cotton-american-south-plantation-1793`, `opium-bengal-china-trade-class`,
  `coffee-ethiopian-then-brazilian-colombian-class`
- ~~SB3 livestock + first water (DONE, gated + committed e9dfb24)~~: `cattle-american-great-plains-class`,
  `tyson-broiler-chicken-system-1935`, `factory-fishing-fleet-class`,
  `mesopotamian-canal-irrigation-class`
- **SB4 water — NEXT**: `aztec-chinampas-floating-gardens-class`, `persian-qanat-underground-class`,
  `tang-grand-canal-china-605`, `california-water-project-1960`
- SB5 mining: `witwatersrand-gold-mining-1886`, `congolese-cobalt-mining-class`,
  `australian-iron-ore-pilbara-class`, `chilean-copper-chuquicamata-class`
- ROLLS TO NEXT SESSION (cap): `enclosure-acts-uk-1604-1914`,
  `brazilian-amazon-cattle-frontier-class` (the §1.7.h land/forest pair).

Then: session close gate — full-collection validate, sanity greps, Opus judge spot-check on 3–5
new cards (≥6/7 dims, zero hard-fails), fix or flag, update `phase-1-TODO-cards/STATUS.md`, final
commit deletes this file.

## ⛔ SUPERSEDED — CARD AUTHORING IS PAUSED (user directive, 2026-08-27, later in session)

**The autonomous card chain below is CANCELLED.** After the escalation-#1 repair lands and 3.v
merges, work STOPS. The next work is `docs/PLAN_PROVENANCE_AND_GRAPH.md`, not more cards. Card
authoring resumes only after those tools are implemented, tested and verified. The 5-hour sentinel
Monitors have been stopped and must NOT be re-armed for authoring. Read
`docs/HANDOFF_2026-08-27.md` first. Everything below is retained as the record of how the session
ran, not as instructions.

## STANDING USER DIRECTIVE (2026-08-27) — SUPERSEDED, see above

> "keep going through SB4 and SB5 and continue till all cards are complete or until i
> interrupt, use the 5h reset windows to continue"

The chain runs **autonomously and continuously** until the corpus is complete (~500) or the
user interrupts. Do not stop at the session cap to ask permission — close 3.v, then open the
next cluster session (§1.7.i criminal/shadow ~12, then §1.7.j subaltern, then k–r) per the
queue in `HANDOFF_2026-08-11.md` §4.

Two hard constraints on how:

1. **ONE subagent at a time** (user directive, 2026-08-27; supersedes the ≤4-parallel
   sub-batch pattern used in 3.s–3.v SB1–SB3). Serial dispatch means a token wall costs at
   most one card of redo instead of four. Gate and commit each card as it lands rather than
   batching four before the first commit.
2. **Reset boundaries do not kill work — they GRANT tokens** (user correction, 2026-08-27).
   The orchestrator initially had this backwards and held a dispatch at 16:05 to avoid
   "the wall". Wrong: an agent in flight across a reset keeps working, and the reset simply
   refills the budget. The real failure mode is *exhausting* the budget mid-window, which
   can happen at any moment, not at the boundary. **Never pause or hold a dispatch because a
   reset is near — dispatch continuously.** The sentinels exist only to RESTART the chain if
   a run died of token exhaustion while unattended; they are recovery, not a schedule.
   (The "write the card in one pass, late" instruction to authors remains correct — it
   guards against any mid-run kill — but the reason is budget exhaustion, not the reset.)
3. **A sentinel Monitor is armed for every upcoming 5-hour reset** (…16:10 → 21:10 → 02:10 →
   07:10 PDT…), firing ~4 min after each reset so the chain self-resumes without the user
   present. Arm the next window's sentinel before the current one fires.

## HOW TO RESUME

1. `git -C <worktree> log --oneline -5` to see which sub-batches landed.
2. `ls data/01_raw/cards/` and grep for the ids in NEXT — skip any already on disk and committed.
3. Re-read the two scratchpad files above (they are NOT in git; if the scratchpad is gone,
   re-derive from `phase-1-TODO-cards/STATUS.md` 3.u section + `card-authoring-guide.md`).
4. Gate command:
   `uv run python -W ignore <scratchpad>/gate.py <id-without-machine-prefix> ...`
5. `git checkout -- conf/base/aliases/` before EVERY commit. Never commit that directory.

## Factual traps flagged to authors (do not lose these)

All verified this session against Wikipedia (WebSearch quota assumed exhausted; direct fetch worked).

- **`tang-grand-canal-china-605`**: 605 is **Sui**, not Tang — first major section (the Bian Qu)
  completed 605 under Emperor Yang of Sui; full 604–609 build. The **Beijing–Hangzhou** alignment
  is the **Yuan** 1280s summit cut across the Shandong massif (shortened the route by ~700 km).
  Modern Jing-Hang length 1,776 km. Keep the plan's id; get the prose right.
- **`california-water-project-1960`**: the State Water Project is NOT the Owens Valley / Los
  Angeles Aqueduct (1913, City of LA) and NOT the federal Central Valley Project (the CVP serves
  agriculture and shares facilities; water interchanges between them). Burns-Porter Act **1959**,
  $1.75bn bond ratified by voters Nov **1960** by ~174,000 of 5.8M ballots; construction from 1960;
  Oroville 1961; California Aqueduct + San Luis 1963; Southern California deliveries 1973.
- **`witwatersrand-gold-mining-1886`**: Anglo American Corporation was founded **1917 in
  Johannesburg** by Ernest Oppenheimer, backed by J.P. Morgan & Co. — **not 1886**. AAC became
  majority stakeholder in De Beers in **1926**.
- **`chilean-copper-chuquicamata-class`**: Guggenheim Brothers organised the **Chile Exploration
  Company (Chilex) 1912**; production started **18 May 1915**; nationalised **1971**. Codelco's
  formal constitution date is later than 1971 — hedge it rather than asserting a year.
- **`aztec-chinampas-floating-gardens-class`**: chinampas are in the **freshwater** Lakes
  **Xochimilco and Chalco**, not saline Lake Texcoco (the seed line is wrong). Earliest securely
  dated fields **Middle Postclassic, 1150–1350 CE** — so t_active_start ~1150–1250, well before
  the Mexica. Up to 7 harvests/yr. UNESCO GIAHS designation **2018**. Not "floating" — they are
  anchored raised beds; say so.
- **`persian-qanat-underground-class`**: originated in ancient Iran ~3,000 years ago (early 1st
  millennium BCE); a Southeast Arabian origin is also argued — hedge. Gonabad qanats built
  **700–500 BCE**. Iran census: ~50,000 mid-20th c.; 28,038 in 1984–85; 33,691 in 2002–03; ~37,000
  in 2015 (the series is not monotonic — quote it as a series with vintages, not a trend).
  UNESCO World Heritage inscription of "The Persian Qanat" **2016**.
- **`cotton-american-south-plantation-1793`**: Whitney's gin — invented 1793, patented 1794.

## PAUSE NOTE (orchestrator, 2026-08-11 ~9am PT)

User paused the chain mid-SB3. The supervisor was stopped AFTER dispatching SB3
(cattle, tyson-broiler, factory-fishing, mesopotamian-irrigation); all four
sub-agents finished as orphans and their cards are on disk, complete and
self-validated (round-trip OK per each author's report) but **UNGATED** — no
supervisor gate ran (§8.1 both directions, §12.1.6, sibling-coupling windows,
Tensions grammar, DISTINCT FROM). Known sibling risk: tyson ↔ factory-fishing
declared couplings to each other. Committed as WIP UNGATED for safety.

The gate script referenced above lived in a session-scoped scratchpad; a copy
now sits at the worktree root as `gate_3v.py` (run with `uv run python gate_3v.py`).

Successor: gate the 4 SB3 drafts FIRST, fix or re-dispatch failures, re-commit
as a proper gated SB3, then continue SB4/SB5 per the dispatch plan below (6
pre-verified factual traps recorded earlier in this file). Cap ~20 total for
the session (12 done + SB3's 4 = 16 gated-candidates; ~4-6 more after).
