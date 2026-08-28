# Common author brief — card session 3.v (§1.7.h biophysical / agronomic / material)

Rebuilt 2026-08-27 by the orchestrator. The original lived in a session scratchpad that
has since been deleted; **this copy is committed on the branch so it cannot be lost again.**
Delete it in the session's final commit, together with `AGENT_STATE.md`.

You are authoring **ONE Machine Card**. You are dispatched serially — no sibling author is
running concurrently (user directive 2026-08-27: one subagent at a time, so a token wall
costs at most one card of redo).

## Read first, in this order

1. `phase-1-TODO-cards/prompts/card-authoring-guide.md` — the canonical authoring spec (833
   lines). It, not this file, governs card structure. This file only carries the rules that
   were learned after the guide was written.
2. `src/prime_radiant/schema.py` — the pinned Pydantic schema. Your card must round-trip
   through `Machine(**yaml)`. `model_config = STRICT` sets `extra="forbid"`: any key the
   schema does not know is a hard failure.
3. Two or three recently-gated §1.7.h cards as structural models — best current examples:
   `data/01_raw/cards/factory-fishing-fleet-class.yaml`,
   `data/01_raw/cards/wheat-mediterranean-class.yaml`,
   `data/01_raw/cards/sugar-cane-caribbean-plantation-class.yaml`.

## Your deliverable

One file at `data/01_raw/cards/<id-without-the-machine:-prefix>.yaml`, **700–1100 lines**
(coffee ran to 1263 and was accepted because the overflow was citations, not padding — that
is the only acceptable reason to exceed the band). Do **not** commit; do **not** touch
`conf/base/aliases/`. Round-trip your own card before reporting done:

```sh
uv run python -c "
import yaml, warnings; warnings.filterwarnings('ignore')
from prime_radiant.schema import Machine
m = Machine(**yaml.safe_load(open('data/01_raw/cards/<your-id>.yaml')))
print('round-trip OK', m.id)
"
```

Report back: the file path, line count, the round-trip result, every `[STUB-citation]` you
left, and any place where the seed line in `batch-3-plan.md` was factually wrong.

## Hard rules — each one was earned by a defect that shipped

1. **Hedge-first authoring.** Named people/roles and headline statistics are the two
   fabrication surfaces. If you have not confirmed it against a source you actually
   retrieved this session, write `[STUB-citation]` and hedge the prose — never assert.
   Two consecutive batches (3.t ~360 items, 3.u ~316 items) hit **zero fabrications**
   under this rule. Every card is citation-audited after the batch; a fabricated source is
   the single worst outcome available to you, worse than a thin card.
2. **Arrow of time, both directions (§8.1).** A coupling's `temporal_window` start must be
   `>= max(this card's t_active_start, the target's t_active_start)`.
3. **Empty-window ban (both directions).** `window_start` must also be `<=` **both** this
   card's `t_active_end` **and** the target's `t_active_end`. This mirror check was added in
   3.v and immediately caught 4 real defects in scrupulously-authored cards (cotton ends
   1940 but coupled to a 1962 and a 1997 machine; opium ends 1917 but coupled to 1980 and
   1997). If a relation you believe in fails this test, **delete the edge and write the
   relation into `description` under a `DECLINED COUPLINGS` heading** — prose, never a YAML
   comment: the shredder discards comments (3.t finding #5). `cross_era_couplings: []` is
   legal for MM cards.
4. **§12.1.6 both directions.** Cross-era coupling targets must have a *different*
   `parent_machine`; intra-era coupling targets must have a *matching* one.
5. **§B.3 density.** DM cards need ≥1 cross-era coupling; LM cards need ≥3.
6. **Reciprocate symmetric edges; do not reciprocate directional ones.** A
   `parallel_class`-style homology is symmetric — if you assert it, the sibling must assert
   it back, or you create the one-way hub defect from 3.t. A *directional* flow
   (X supplies feedstock to Y) is correctly one-way; say so explicitly in DECLINED
   COUPLINGS on the other side. Since you are dispatched serially, every sibling you might
   couple to is already on disk — **grep before you reference**. A dangling target id is a
   gate failure.
7. **Tensions heading is mandatory**: 2–4 entries, each with all five fields, `kind` drawn
   only from `zombie_load_bearing | telos_flow_contradiction | coupling_divergence |
   legitimacy_debt | heretic_incubation`. Prefer at least one `heretic_incubation`.
8. **DISTINCT FROM banner** in `description` — name the adjacent on-disk cards this one could
   be confused with and say what separates them. The §1.7.h adjacency set, already grepped
   (do not redo this): `three-field-crop-rotation-1000`, `manorial-system-carolingian-800`,
   `agroforestry-cooperative-class`, `seed-saving-network-class`,
   `water-stewardship-watershed-class`, `freshwater-sanitation-municipal-1840s`,
   `suez-canal-1869`, `panama-canal-1914`, `manchester-cotton-mill-complex-1780`,
   `east-india-company-1600` / `-instance-1709`, `potosi-silver-mountain-1545`,
   `aztec-mexica-tribute-1428`, `place:johannesburg-1886-2025`,
   `place:mexico-city-1500-2025`, `standard-oil-1870`, `us-steel-corporation-1901`,
   `national-park-1872`, `conservation-ngo-1960`, `bioregional-rewilding-2020`,
   `indian-colonial-railway-state-1853`.
9. **`parasitic_extraction` direction is inverted in ~⅓ of existing corpus uses.** Get
   yours right; do not copy the back-corpus pattern.
10. **`phase_snapshots` year ranges must end at or before `t_active_end`.**
11. **State-variable naming**: reuse an existing corpus name only if you also reuse its
    semantics and normalization. Divergent semantics under a shared name is an open
    escalation (3.u) — do not add to it.

## Research, with WebSearch exhausted

WebSearch quota is shared and routinely exhausted on arrival. The fallback ladder that
works, in order: **OpenLibrary JSON API → direct Wikipedia (fetch the article) →
DuckDuckGo Lite (`lite.duckduckgo.com/lite/`) → CrossRef API.** DuckDuckGo *HTML* serves
CAPTCHAs — use the Lite endpoint. Cite with the vintage you actually saw
(e.g. `[Wikipedia, session-verified 2026-08-27, "Persian Qanat"]`).

## STANDING TRAP (independently regenerated twice — 3.s and 3.u)

Irish Citizens' Assembly chairs: **Justice Mary Laffoy chaired 2016–2018 alone**;
**Dr Catherine Day** chaired the separate ~2019–2021 Gender Equality assembly. If your card
touches Irish assemblies, get this right.

## Pre-verified factual traps for the remaining §1.7.h cards

All verified against Wikipedia on 2026-08-11. The seed lines in `batch-3-plan.md` are
**wrong** in six places; these corrections win over the seed.

- **`tang-grand-canal-china-605`** — 605 is **Sui**, not Tang: the first major section (the
  Bian Qu) was completed in 605 under Emperor Yang of Sui; the full build ran 604–609. The
  **Beijing–Hangzhou** alignment is the **Yuan** 1280s summit cut across the Shandong
  massif (shortened the route by ~700 km). Modern Jing-Hang length 1,776 km. Keep the
  planned id; get the prose right.
- **`california-water-project-1960`** — the State Water Project is **not** the Owens Valley /
  Los Angeles Aqueduct (1913, City of LA) and **not** the federal Central Valley Project
  (the CVP serves agriculture and shares facilities; water interchanges between them).
  Burns-Porter Act **1959**; $1.75bn bond ratified by voters Nov **1960** by ~174,000 votes
  of 5.8M cast; construction from 1960; Oroville 1961; California Aqueduct + San Luis 1963;
  Southern California deliveries 1973. **The seed line's "Owens-Valley + Colorado-River
  appropriation" gloss is wrong** — say so in your report.
- **`aztec-chinampas-floating-gardens-class`** — chinampas are in the **freshwater** Lakes
  **Xochimilco and Chalco**, not saline Lake Texcoco (the seed line is wrong). Earliest
  securely dated fields are **Middle Postclassic, 1150–1350 CE**, so `t_active_start`
  ~1150–1250 — well before the Mexica. Up to 7 harvests/yr. **FAO** GIAHS (Globally Important Agricultural Heritage Systems) designation **2018**
  — GIAHS is an **FAO** programme, *not* UNESCO; an earlier revision of this brief said
  UNESCO and was wrong (caught by the chinampas author, 2026-08-27). Note that the qanat
  entry below *is* correctly UNESCO — The Persian Qanat is a World Heritage Site. Keep the
  two bodies straight. They are **not** floating: they are anchored raised beds. Say so.
- **`persian-qanat-underground-class`** — originated in ancient Iran ~3,000 years ago (early
  1st millennium BCE); a Southeast Arabian origin is also argued — **hedge**. Gonabad qanats
  built **700–500 BCE**. Iran counts: ~50,000 mid-20th c.; 28,038 in 1984–85; 33,691 in
  2002–03; ~37,000 in 2015 — **the series is not monotonic; quote it as a dated series, not
  a trend**. UNESCO World Heritage inscription of "The Persian Qanat" **2016**.
- **`witwatersrand-gold-mining-1886`** — Anglo American Corporation was founded **1917 in
  Johannesburg** by Ernest Oppenheimer, backed by J.P. Morgan & Co. — **not 1886**. AAC
  became majority stakeholder in De Beers in **1926**.
- **`chilean-copper-chuquicamata-class`** — Guggenheim Brothers organised the **Chile
  Exploration Company (Chilex) in 1912**; production started **18 May 1915**; nationalised
  **1971**. Codelco's formal constitution date is later than 1971 — **hedge it rather than
  asserting a year**.

## Remaining dispatch order

- **SB4 water**: `aztec-chinampas-floating-gardens-class`, `persian-qanat-underground-class`,
  `tang-grand-canal-china-605`, `california-water-project-1960`
- **SB5 mining**: `witwatersrand-gold-mining-1886`, `congolese-cobalt-mining-class`,
  `australian-iron-ore-pilbara-class`, `chilean-copper-chuquicamata-class`
- Rolls to the next session (session cap ~20): `enclosure-acts-uk-1604-1914`,
  `brazilian-amazon-cattle-frontier-class` (the §1.7.h land/forest pair).
