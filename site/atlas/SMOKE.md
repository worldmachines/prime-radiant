# Atlas phase A — manual smoke checks

The agent that built this could not open a browser. Everything below was
verified headlessly (app.js executed against a DOM shim: full boot, a 201-step
scrub sweep across 1200–2400, all 14 machines selected at three different
years, both ledger pins opened, every toggle cycled). The numbers quoted are
the ones that run produced. What remains for a human is *visual* confirmation —
that the instrument reads as a map.

**2026-08-09 update (plan §18.2 URL-state + prophecy deep-links, §18.3 future
region):** a second agent, also unable to open a browser, added URL-state
serialization, constellation highlighting, the future-region style, and a
"copy view link" control. That work was verified the same way — a hand-rolled
headless DOM shim (no jsdom in this project; a fresh minimal one, since the
first agent's shim wasn't committed) executing `app.js` end to end: three
fresh "page loads" from different query strings, a real copy-link click, an
Escape keypress, and a genuine round trip (load → click copy-link → reload
from the exact URL produced). 42 of 42 checks passed, including three
regression checks against numbers this file already documented (`n-alive` at
1650, `n-gest` at 1786) to confirm nothing existing broke. New checks are
§10–§11 below; the closing section names what still needs human eyes.

**2026-08-09 update 2 (plan §18.1b — the in-Atlas ask + Calvino story
surface, and §18.1c replay):** a third agent, also unable to open a browser,
added the ask cartouche, stepped-disclosure answer rendering, live
application of a response's `atlas_view`, and path replay. This pass stopped
throwing the shim away: **`site/atlas/verify.mjs` is committed**, runs
`app.js` inside real jsdom against the committed fixtures, and drives the
page the way a reader would. **175 of 175 behavioural checks pass**, nine of
them regressions against numbers this file already documents. New checks are
§13–§14; §10's param table gains two rows; the closing section is updated.
Run it with:

```sh
mkdir -p /tmp/atlas-verify && cd /tmp/atlas-verify && npm i jsdom
cd <repo> && node site/atlas/verify.mjs
```

jsdom is deliberately **not** a project dependency — nothing the Atlas ships
needs it, and the harness looks in `/tmp/atlas-verify`, `$JSDOM_HOME`, or
alongside itself. The harness asserts on behaviour only; no run of it can
retire an appearance item from the needs-eyes list at the end of this file.

**2026-08-10 update (four reader-reported defects + the narrow-viewport pass
they implied):** the walk reaching `meta.year_max` instead of stalling at the
present, an emergence layer so the future region has something that *arrives*,
a legend that folds and stays folded, and a timeline the frame slides along.
Same harness, extended: **231 of 231 checks pass**, and one of the new
sections drives the *real exported corpus* (`site/atlas/data/`) rather than
only the fixture — so the numbers the user actually sees are now under test.
New checks are §15–§18 below; §1's layer chip, §2's walk paragraph and §12's
responsive notes are amended in place.

**2026-08-11 update (the populated deep future, §19–§22):** the map now runs to
`generated + 500` and the prophecy zone has inhabitants that form on one
another, plus predicted ends on the machines still running. Same harness,
extended: **307 of 307 checks pass**. The four new sections are §19–§22 below.
This pass introduced a **second committed fixture** rather than editing the
first — `?fixture=deep` reads `site/atlas/fixture/deep/`, and `?fixture=1` is
byte-identical to what it was, so every number §1–§18 documents still means
what it meant. Sections 1–18 of the harness were not touched except for one
layer count (nine → ten, `terminations.json`).

## 0. Serve it

`fetch()` is blocked on `file://`, so the page must be served over HTTP:

```sh
cd site && python3 -m http.server 8788
# then open http://localhost:8788/atlas/?fixture=1
```

If you open it as a file instead, an amber banner appears at the top saying
exactly that — which is itself check 0b. **Expected:** banner with
`python3 -m http.server` in monospace; the rest of the page still lays out.

`?fixture=1` reads `site/atlas/fixture/*.json` — the frozen 14-card set.
`?fixture=deep` reads `site/atlas/fixture/deep/*.json` — 30 cards, 45
candidates, 20 predicted ends; this is the one to open for anything in
§19–§22. Without either, the page reads `./data/*.json`, the real export.

---

## 1. First paint — `/atlas/?fixture=1`

| Where | Expected |
|---|---|
| Tab title | `The Walkable Radiant — an atlas of civilizational machines and the futures sealed against them` |
| Masthead | `Prime Radiant / The Walkable Radiant` then `14 cards · 2026-08-08 · 1200–2400 · FIXTURE` |
| Readout | year box reads **1650**; alive **4**, emerging **0**, spent **0**, unborn **10**; in season **Modernity · dusk** |
| Readout right | one grey chip: **`10 layers loaded`** (no amber chips) |
| Tension tally | four chips with glyphs — diamond/triangle/cross/circle — reading `0 · 0 · 0 · 3` left to right (latent, loading, rupturing, resolved) |
| Map | three lanes labelled **MM Modernity · dusk**, **DM Divergence · day**, **LM Liveness · dawn**, with `5 cards` / `5 cards` / `4 cards` beneath, then a fourth lane **?? Prophecy zone · predicted emergence** reading `3 candidates` |
| Map | **14** life-bars total, but only the 4 MM ones are visible at 1650 — DM and LM lanes look empty |
| Axis | ticks with labels; a `now` label at 2026; **2** diamond pins on the rail above the axis |
| Panel | Selection ("No machine selected…"), Topography open with 3 movers and 4 variable groups, Briefs collapsed |

**The look**, which is the part only you can check: dark blue-black ground, no
gradients, no drop shadows, thin rules. It should read as a nautical chart, not
a dashboard. Three lanes distinguished by *lightness* (MM greyest, LM palest
cyan), not by three unrelated hues.

---

## 2. Time-scrub

Drag the slider under the axis, or type in the year box, or use the keyboard.

- **Keyboard:** click the map once (or Tab to the slider), then `←` / `→` step,
  `⇧`+arrow leaps, `Home` → `year_min`, `End` → `year_max` (1200 / 2400 in the
  fixture; −3000 / 2526 on the real export — see §19). The vertical playhead line and
  the year plaque under the axis must move together with the slider thumb.
- **The scale is warped on purpose.** Equal pixel distances are *not* equal
  spans of years: 1200–1500 gets ~8% of the width, 2000–2050 ~16%, and
  everything past 2050 about a third (the §19 pass added three future bands;
  the weights in `SEGMENTS` are relative and normalised, so widening the
  future compressed the past rather than overflowing). Axis
  ticks at the segment boundaries make this visible. This is stated in the
  legend — confirm the legend says so.

Scrub to each year and check the readout counters:

| Year | alive | emerging | spent | unborn | in season |
|---|---|---|---|---|---|
| 1200 | 0 | 0 | 0 | 14 | none active |
| 1500 | 1 | 0 | 0 | 13 | Modernity · dusk |
| 1650 | 4 | 0 | 0 | 10 | Modernity · dusk |
| 1786 | 2 | 1 | 2 | 9 | Modernity · dusk |
| 1950 | 2 | 0 | 5 | 7 | Divergence · day |
| 1986 | 0 | 0 | 7 | 7 | none active |
| 2040 | 7 | 0 | 7 | 0 | Divergence · day |
| 2181 | 6 | 0 | 8 | 0 | Divergence · day |

(1986 having nothing alive is a property of the 14-card fixture, not a bug —
the Bell System closes in 1984 and rewilding does not emerge until 1995. It is
a useful check: **at 1986 every bar on the map is a grey ghost.**)

**Walk** button in the masthead advances the year on its own; press again to
stop. Any manual scrub also stops it. It runs **all the way to `year_max`** —
through the future region, not up to the present — and pressing it when the
year is already at the far end starts the map over from `year_min`. See §15
for the stall this used to have.

---

## 3. Era lanes and life-bars

At **1650**, in the MM lane:

- `Bills of Exchange (1300s)` — a long bar ending right about at the playhead
  (it closes in 1650).
- `Amsterdam (1650)`, `Amsterdam Bourse (1602)`, `Bank of Amsterdam (1609)` —
  vivid, playhead crossing each.
- `British Empire State Machine (1815)` — **absent** (unborn: emerges 1763).

Now scrub to **2026** and check the three states side by side:

- **vivid** — AWS, TikTok, ASML, Bioregional Rewilding (full-brightness bars).
- **ghosted** — every MM bar and Bell/Bretton Woods (grey, ~30% opacity, still
  labelled).
- **emerging** — three of them: `Bioregional Permaculture Collective`,
  `Civic Credential Protocol` and `Capture-Resistant AI Infrastructure`. Their
  dotted lead-in line is visible but the solid bar is not yet — they emerge in
  2015 / 2024 / 2023 but do not activate until 2028 / 2032 / 2035.
- **absent** — nothing: at 2026 all 14 have at least emerged (alive 4,
  emerging 3, spent 7, unborn 0).

Other bar encodings to confirm visually:

- **Thickness = gravitational weight.** AWS (0.91) is a visibly fatter bar than
  Bioregional Rewilding (0.20).
- **Dashed continuation** past 2026 on every machine with no declared end
  (AWS, TikTok, ASML, rewilding, permaculture, civic-cred).
- **Solid end** on `Capture-Resistant AI Infrastructure`, which closes in 2120 —
  scrub past 2120 and watch that one alone go grey (spent goes 7 → 8).
- **Place marker.** `Amsterdam (1650)` is the only `place:` card; it carries a
  small hollow square at the left end of its bar.

---

## 4. Tension layer

Toggle **Tensions** in the masthead off and on. Off → all tension marks vanish
and the tally area reads `tension layer off`.

- At **1650**: 1 curved edge (Bourse ↔ Bank of Amsterdam) plus 2 notches
  standing on bars (counterparties with no card: canon-law usury doctrine,
  and Amsterdam's tension against a not-yet-born British Empire).
- At **2040**: 7 edges and 5 notches — the densest state. All four phases are
  on screen at once here. Check the four are distinguishable **with the colour
  ignored**: latent = dotted + hollow diamond, loading = dashed + filled
  triangle, rupturing = heavy solid + cross, resolved = thin solid + hollow
  circle.
- Anchors **ride the playhead**: scrub slowly around 2030 and watch an edge's
  endpoints slide along their bars rather than sitting still.
- At **1986** the three edges on screen are all between spent machines and are
  drawn at ~28% opacity — present but receded.

---

## 5. Coupling flows

Couplings are drawn only for the machine hovered or selected — never all at
once.

- Hover `AWS Cloud Infrastructure (2006)` at year **2040**: **4** arcs appear,
  each with an arrowhead and a monospace kind label at its apex
  (`substrate_provision`, `precedes`, `↗ hostile_inheritance`).
- The one to `Capture-Resistant AI Infrastructure` is **cross-era** — it spans
  from the DM lane down into the LM lane and is drawn brighter, thicker, with a
  bead at the apex and a `↗` prefix on its label.
- Hover `British Empire State Machine (1815)` at year **1950**: 4 arcs, **2** of
  them cross-era (to Bell System and to Bretton Woods), both crossing from the
  MM lane into DM.
- Move the pointer off the map — all arcs disappear. Click a machine to pin
  them; `Esc` clears.

---

## 6. Ledger pins

Two diamonds sit on the rail above the axis, and two faint dotted vertical
lines run up through the whole map at the same years.

- **2040 — `◆ ldg-2026-001`, published:** solid filled diamond.
- **2087 — `◈ ldg-2026-002`, vaulted:** hollow diamond with a short dashed stem
  hanging below it.

Click either. A strip opens between the axis and the scrubber with the id,
kind, status, horizon, review date and the entry text. The vaulted one is
styled differently — its head reads `VAULTED — sealed` and its text is set in
italic grey. `×` or `Esc` closes it.

Toggle **Horizons** off: the dotted vertical lines through the map disappear;
the pins on the axis rail stay (they are the axis, not an overlay).

---

## 7. Detail panel — stepped disclosure (plan §17)

Click `Amsterdam Bourse (1602)`.

- **Level 0, always open:** `MM` badge, name, the one-line function, the window
  `1602–1795` with a state word for the current scrub year, then fact chips
  (phase, pace, motor, position, substrate, weight) and the raw id.
- **Level 1 `Tensions (1)`** — open by default. Phase badge with its glyph,
  kind, `against Bank of Amsterdam (1609)` as a link, the claim in serif, the
  rupture signal beneath.
- **Level 2 `Couplings (4)`** — collapsed. Open it: direction arrows, kinds,
  a `cross-era` tag on the ByteDance one, strength and window.
- **Level 3 `Raw record`** — collapsed. Open it: the machine's JSON row.

Click the `Bank of Amsterdam (1609)` link inside level 1 — the panel should
jump to that machine and the map selection should follow (the map scrolls it
into view if it is off-screen).

Scrub the year while a machine is selected: the state word in level 0 changes
(`alive at this year` → `spent`) without you having to re-click.

---

## 8. Topography panel (plan §15.5)

- **Movers:** 3 rows. `legibility_coverage` and `mm_byproduct_load` are
  `compounding` and carry a highlighted `∫` badge; `opp_strength` is
  `saturating` with no `∫`. Compounding + integrable are the ones the plan says
  to highlight — confirm they are the visually loudest.
- **Trajectory fields:** 4 variable groups, 8 sparklines total.
  `coordination_yield_index` has no mover row, so it is tagged `unclassed` —
  that path is deliberately exercised.
- Each sparkline is direct-labelled with its machine name and year span; the
  ByteDance one is tagged `(raw)` because its `norm` values are null.
- **The sparklines are wired to the scrub.** Set the year to **1700**: the
  `legibility_coverage / Amsterdam Bourse` sparkline shows a dashed vertical
  tick partway along and the value **`0.52`** at its right; `opp_strength /
  Amsterdam Bourse` shows **`0.62`**. Set the year to **1200** and every value
  reads `—` with the tick off-screen.

**Briefs** (collapsed by default): 2 entries, ranked, each with an era badge,
the question in serif, an `armed` meter (0.62 and 0.28), mover chips and the
tension claims.

---

## 9. Graceful degradation — the important one

**9a. Nothing exported.** Open `/atlas/` with **no** `?fixture=1`. The page
reads `./data/*.json`, which does not exist yet.

Expected: **no blank page and no console-breaking error.** Instead —
- eight amber chips in the readout, one per file: `machines.json — not exported
  yet`, `couplings.json — not exported yet`, …
- the map draws a single line of text: *"machines.json — not exported yet. The
  map has nothing to draw; other layers still load."*
- the axis still draws its full tick scale and the playhead still moves.
- the panels each say which file is missing rather than going blank.

**9b. Partial export.** Verified headlessly by putting only `meta.json`,
`machines.json` and `ledger.json` in `data/`: all 14 bars, both ledger pins and
both horizon lines drew normally; the five missing layers each produced their
own chip and their own in-panel notice; the tension tally read
`tensions.json — not exported yet`. Re-run this by hand once the exporter lands
partially — it is the state the repo will actually be in.

**9c. Deep link.** `/atlas/?fixture=1&y=2040` opens already scrubbed to 2040.
`?year=2040` (no `y`) still works too — `y` is the canonical param as of
§18.2, `year` is kept as a read-only legacy alias so no link anyone already
shared breaks. See §10 for the full param schema.

---

## 10. URL state, deep links, constellation highlight (plan §18.2)

### Param schema, as shipped

| Param | Meaning | Notes |
|---|---|---|
| `y` | scrub year | canonical; `year` still read as a legacy alias, never written |
| `sel` | selected machine id | drives the panel's Selection pane, same as clicking a bar |
| `layers` | comma list of active toggles, subset of `tensions,horizons,panel` | **omitted entirely** when it equals the default (all three on) — so a plain view keeps a short URL |
| `grammar` | ontological path grammar id (plan §16.2), e.g. `causal_chain` | opaque string — grammars are data, the Atlas does not validate against a fixed enum |
| `nodes` | comma list of bound node ids, in traversal order | paired with `grammar`; either alone does nothing |
| `ask` | `1` when the ask cartouche (§13) is open | omitted when closed, so a plain view keeps a short URL; set it in a link to open the panel on load |
| `mockask` | `1` serves canned answers from `fixture/ask_responses.json` (§13) | like `fixture`, carried forward verbatim by the serializer so it survives every view change |
| `fixture` | unchanged from phase A | carried forward verbatim by the serializer, untouched by any of the above |

`Walk` is deliberately **not** persisted — it is a live animation, not a view
property; resuming it automatically on load would surprise whoever opens the
link. Every other control funnels through `history.replaceState` on a 350ms
debounce (so a scrub-drag or a running Walk doesn't spam session history —
the map itself is always live regardless; only the address bar lags).

**10a. Copy view link.** Masthead button, left of the layer toggles. Click
it: label flips to `Copied!` for ~1.6s, `navigator.clipboard.writeText` if
available, else a hidden-textarea `execCommand('copy')` fallback, else
`window.prompt` with the URL pre-filled so it can be copied by hand — never a
silent failure. **Verified headlessly:** the fallback path (no Clipboard API
in the shim) fires, `execCommand` is invoked, the label flips. **Needs
eyes:** the real Clipboard API path in an actual browser, and the paste.

**10b. Constellation highlight.** Open `/atlas/?fixture=1&y=2040&sel=machine:capture-resistant-ai-infrastructure-class&grammar=causal_chain&nodes=machine:asml-euv-lithography-monopoly-2019,machine:aws-cloud-infrastructure-2006,machine:capture-resistant-ai-infrastructure-class`
(this is the exact `atlas_view` now shipped on fixture ledger entry
`ldg-2026-001` — see §10c). Expected:

- A cyan banner under the masthead reading `view arrived via causal_chain — 3
  bound machines`, with a `×` to dismiss it.
- The three named machines (ASML, AWS, Capture-Resistant AI Infrastructure)
  are drawn at full opacity with a bright glowing outline and a bold white
  label; every other bar on the map dims to ~14% opacity.
- Two glowing arcs connect ASML→AWS→Capture-Resistant in order, independent
  of whether a coupling record exists between them (this is the *path*, not
  a coupling — compare to the plain hover-coupling arcs, which are a
  different, thinner, non-glowing style).
- The selected machine (Capture-Resistant, from `sel`) shows both its normal
  white selection outline *and* the constellation glow at once — the two are
  independent and compose.
- `Esc` clears the constellation entirely (banner, glow, dimming) and drops
  `grammar`/`nodes` from the URL — separately from clearing the map
  selection, which it also still does.
- Dismissing the banner (`×`) hides the *notice* only; the highlight itself
  stays, since it's what the view actually *is*, not a one-time toast.

**Verified headlessly, exactly as described above:** banner text and
visibility, per-machine `m--consel` vs `m--constdim` class assignment (spot
checked: the three named machines get the glow class and never the dim
class; an unrelated machine — Amsterdam Bourse — gets the dim class and
never the glow class), arc count (2 segments × glow-layer + core-layer = 4
path elements), Escape clearing all of the above, and a **full round
trip**: load the page, click Copy view link, then load a *second, independent
page* from the exact URL that produced — same year, same selection, same
constellation, same layer state. **Needs eyes:** whether the glow (`filter:
drop-shadow`) actually reads as a glow at real rendered size, whether 14%
dimming is enough contrast against 100%, whether the two-layer arc (wide
faint + narrow bright) is distinguishable from a normal coupling arc without
a second's hesitation.

**10c. The round trip via the ledger.** Both fixture ledger entries now carry
an `atlas_view` field (plan §18.2's binding claim: every sealed ledger entry
gets one). Click either axis pin (§6) — the ledger note now ends with a link:
`open the view this entry links to — how it was arrived at ↗`. It's a plain
`<a href>` (real navigation, not a JS-only handler — right-click / open in
new tab both work). For `ldg-2026-001` it points at the causal-chain example
in §10b; for `ldg-2026-002` (the vaulted Delphic prophecy) it points at
`?fixture=1&y=2087&sel=machine:civic-cred-protocol-class&grammar=tension_dialectic&nodes=machine:bytedance-tiktok-algorithm-2012,machine:civic-cred-protocol-class`
— TikTok and Civic Credential Protocol, the real `heretic_incubation` tension
pair from `fixture/tensions.json`, so the label is honest even though the
ledger text itself is sealed. **Verified headlessly:** the link renders with
the exact href from `ledger.json`, for the published entry. **Needs eyes:**
following it and confirming the note itself doesn't visually clash with the
just-opened constellation banner (both can be open at once — this was not
designed against, worth a look).

*Note on scope:* the `atlas_view` field is only in `site/atlas/fixture/`,
which this agent owns. `docs/ATLAS_DATA_CONTRACT.md` documents `ledger.json`
without this field — whoever owns the real exporter (`scripts/export_atlas.py`,
WS3 Divergence Ledger) needs to add it there and start emitting it for real
sealed entries. The UI already degrades correctly if it's absent (no link
renders; everything else in the ledger note is unchanged).

---

## 11. The future region — unsurveyed territory (plan §18.3)

Years past `meta.generated` (computed the same way as the existing `now`
line — first 4 digits of `meta.generated`, so 2026 in the fixture) get a
subtle full-height tint plus a 45°-diagonal hatch pattern across every lane,
on both the map and the axis strip, plus a small italic label — `unsurveyed
— the prophecy zone` on the map, `unsurveyed →` on the axis next to `now`.
The region is **never cropped**: it already spans to `year_max` (2400 in the
fixture — 374 years past generation, comfortably over the "≥100y" bar from
the task, so no fixture change was needed here beyond what commit `47f9ad1`
already shipped). Ledger pins, horizon lines and life-bars all draw in their
own SVG groups *after* the future-region group, so they render on top and
stay exactly as prominent as before — confirm this by opening a ledger pin
that sits in the future (both fixture entries do, 2040 and 2087) and checking
its pin, dotted horizon line and glow-on-hover are unchanged from before this
work.

**Verified headlessly:** the future-region group draws exactly 3 children
(tint rect, hatch rect, label) on both the map and axis whenever
`YMIN < PRESENT < YMAX`, at every year checked, independent of scrub
position (it depends only on `meta.generated` vs `meta.year_max`, not the
playhead). **Needs eyes, specifically:**

- Whether the tint + hatch actually reads as "unsurveyed" rather than as a
  rendering artifact — this is the part a screenshot can't self-certify.
- The constellation glow (§10b) uses the same `filter: drop-shadow` technique
  and shares no code with anything visually reviewed before this update —
  worth checking both together.
- Whether the axis's `unsurveyed →` label collides with the playhead's year
  plaque (`ax-play-box`) at some scrub positions — they occupy nearby space
  and this was not exhaustively checked pixel-by-pixel; the label is only
  drawn when there's ≥60px of room, which reduces but doesn't eliminate risk
  at narrow viewports.
- The pattern is defined once in `#map`'s `<defs>` and referenced by the
  same `url(#future-hatch-pattern)` fill from `#axis`, a *different* inline
  `<svg>` root in the same document — this is standard, well-supported
  behavior for fragment references within one HTML document, but it's worth
  a real-browser look since it's the one piece of this update that depends
  on cross-root SVG resolution rather than something fully self-contained.

---

## 12. Layout and accessibility

- **Resize** the window. The map re-lays out (row packing is recomputed, so
  bars may re-shuffle between rows — that is expected). The *page* never
  scrolls horizontally; the **map frame** does, once the viewport is narrower
  than `MIN_MAP_W` (760px) — see §18.
- Below 980px the panel drops beneath the map; below 620px the lane gutter
  narrows; below 430px the chrome, readout, legend and panel all tighten and
  the legend body goes to a single column.
- **Panel** toggle in the masthead hides the side panel and gives the map the
  full width.
- Tab through the page: skip-link, masthead controls (now including **Copy
  view link**), the map (each life-bar is focusable and `Enter`/`Space`
  selects it), the axis pins, the slider.
- The slider carries `aria-valuetext` with the year, so a screen reader
  announces `1650 CE` rather than `190`.
- The constellation banner (§10b) and the ledger note's `atlas_view` link
  (§10c) are both regular focusable elements (`button`, `a`) — tab to them,
  confirm the banner's `×` is reachable and announces as a dismiss control.
- With the ask cartouche open (§13) the tab order runs **ask panel → map →
  right panel**, matching the visual order. Everything in the panel is a
  native control: `button`, `select`, `textarea`, `details`. The replay
  caption is `aria-live="polite"` so each station is announced as it lights;
  the send status is `role="status"`.
- Below 980px the ask cartouche stacks **above** the map rather than beside
  it, same as the right panel stacks below. Check no horizontal scrollbar
  appears at 375px with the panel open.

---

## 13. The ask cartouche — inquiry and story in the map (plan §18.1b)

Open `/atlas/?fixture=1&mockask=1&ask=1`. `mockask=1` is what makes this
section runnable with no backend: every request is served from
`fixture/ask_responses.json` instead of the network, and answers are stamped
with a `canned` chip so you always know which world you are in.

**13a. The surface.** The masthead gains `◈ Ask`. It opens a column on the
**left** of the map — the map narrows and re-lays out, exactly as the
`Panel` toggle already does on the right. It is not a floating overlay, and
that is the one real design decision here: §18.1's whole claim is that the
answer lights up the map it came from, so a panel that covered the
constellation would defeat its own point. Question on the left, map in the
middle, readings on the right.

Expected on open: a doubled hairline rule under the title `ASK THE CORPUS`;
a two-segment `Ask` / `Story` switch; a question box in **monospace** (a
question typed into an instrument is entered data, not prose); a context
line reading `query head · pivot 1650 · /api/ask` — or `· mock` under
`mockask=1`, which is check 13a-ii. `Esc` inside the box does nothing to the
map; **Enter makes a paragraph and ⌘/Ctrl+Enter sends**, because this is a
form for a question and should not behave like a chat box.

**13b. Story mode and the narrator succession.** Switch to `Story`. A
narrator dropdown appears carrying the PRD §193–246 succession — Wanderer
(1000–1500), Chronicler (1500–1800), Historian (1800–2000), Documentarian
(2000–2100), Cartographer (2100–2276) — above a default option, `by year —
the era's own voice`. Left on the default, the note beneath resolves live
against the scrub year: at 1650 it reads `1650 → The Chronicler`, at 2087
`2087 → The Documentarian`. Scrub the year and watch it change. The chosen
narrator is sent as `register`.

**13c. Prefill from the selection.** Click any life-bar. Two dotted chips
appear above the question box, each naming the machine and the year:
`explain this machine` and `tell this machine's story` — or *this place* for
a place card, which `place:amsterdam-1650` is (check both). Clicking a chip
switches to the right mode and fills the box; it never sends for you.

**13d. Ask, and watch the map answer.** With `mockask=1`, ask anything in
`Ask` mode. Expected, in this order: the status line reads `Reading the
corpus…` with a pulsing dot; ~250ms later the answer renders **and the map
jumps to 2040, selects Capture-Resistant AI Infrastructure, and lights the
ASML → AWS → Capture-Resistant constellation** — the same glow, arcs and
dimming as the §10b deep link, applied live with no reload. The URL updates
to match, so `Copy view link` and the browser back button both keep working.

Layer toggles present in a response's `atlas_view` are **deliberately
ignored**: which layers you have on is your setting, and an answer has no
business switching them off. Only year, selection and constellation are
applied.

**13e. The four levels (§17).** Level 0 is always open: the head badge, the
trace id, and the prose itself in the serif at a 46ch measure. A story adds a
narrator badge and sets on a marginal rule, one size larger — the only thing
distinguishing story from query, since neither gets a new colour. Level 1
(open by default) is the path: the question echoed, the grammar, the
traverse, the replay controls, `Copy prophecy link`. Level 2 is the material:
verified citations, each a **button that selects that machine on the map**,
then ungrounded claims struck through with the reason each failed. Level 3 is
the raw payload.

The fixture's ungrounded claims are worth reading — one is a real card whose
claim the corpus does not support, one has no card at all ("a notary in
Bruges", kept as narrative colour). This is the honesty surface; if it ever
renders empty while the prose makes claims, that is a bug in the head, not
here.

**13f. Nothing listening.** Drop `mockask=1` and ask again with no trunk API
running. Expected: a dashed amber notice naming the endpoint it tried, the
real error, `?mockask=1` as the way forward, and the sentence *The map is
untouched*. Confirm the map really is untouched — same year, same selection,
no constellation. On `localhost:8642` only, the context line reads
`/api/ask → :8787` and two endpoints are tried in order before the notice.

**Verified headlessly:** all of 13a–13f, including both prefill wordings,
the narrator resolving at two years, the live application of `atlas_view`
(year, selection, per-machine glow/dim classes by id, arc count), the URL
carrying `y` / `grammar` / `ask` / `mockask` / `fixture` afterwards, the
`canned` chip, a citation click changing the selection, the copy-prophecy
fallback path flipping the label to `Copied!`, the failure notice's exact
content, a reply with no `text` field being treated as a failure rather than
a blank answer, both `:8642` endpoints tried in order as POSTs, and a
**live** endpoint (a stubbed 200) rendering with no canned chip and falling
back to citation order for its path. **Needs eyes:** whether the cartouche
reads as an instrument's margin box rather than a chat sidebar; whether the
doubled rule and the monospace question box carry that; whether the serif
answer at 46ch is comfortable in a 300–384px column; whether the story's
marginal rule is enough to distinguish it from a query answer at a glance.

---

## 14. Replay — walking the path the agent took (plan §18.1c)

In level 1 of any answer, the path is drawn as a **traverse**: a hairline
rail with numbered stations, one per bound node, each carrying the machine
name, its era badge and its window. The numbering is not decoration — the
order is the information, since these are the nodes in the order the agent
walked them.

Where the stations come from, in order of authority: an explicit
`sidecar.ontological_path` (§16); else the `nodes` named by the response's
own `atlas_view`; else `cited_card_ids`, which is a reading order and is
**labelled as one** — `no ontological path recorded — stepping the citations
in the order they were made`. The fixture exercises all three: the query
response carries its path only in `atlas_view`, the story response declares
an `ontological_path`, and any live answer without either falls to citations.

**14a. Step it.** `‹` and `›` walk one station at a time. Each step re-serves
the constellation one node longer, so the machines light one by one, the arcs
grow hop by hop, and everything not yet reached stays dimmed. The caption
names the current station; the counter reads `station 2 / 3`; the rail marks
the current station cyan and walked ones with a cyan border. Clicking any
station jumps straight to it. The map scrolls to bring each station into
view.

**14b. Play it.** `▶ Replay the path` runs it — 950ms a station, 1500ms under
`prefers-reduced-motion` — and flips to `⏸ Pause`. It finishes on the full
constellation, the caption turns cyan reading `traverse complete — the
pronouncement stands on N stations`, and the answer text gains a cyan
marginal rule. The control then offers `↻ Replay the path`.

**14c. It is playback, not a re-run.** No request is made during a replay;
the stations, the glow and the arcs are all rendered from the payload the
answer already delivered. Watch the network tab and confirm it stays silent.

**14d. It yields.** Starting a replay stops `Walk`. `Esc` clears the
constellation and stops the replay. Closing the panel stops it. Asking again
stops it and arms a new traverse. While a replay is stepping the
constellation banner is suppressed — the caption is already narrating, and
the banner would say the same thing with a smaller number — and the reader's
own dismissed/shown choice is restored when the traverse completes.

**Verified headlessly:** stepping forward and back, the constellation node
count and arc count at each step (1 station = 0 arcs, 2 = 2 paths, 3 = 4
paths), per-machine glow-vs-dim by id at a partial step, the caption's
machine name / era badge / window as separate elements, `is-now` and
`is-past` on the right stations, prev disabled at the first and next at the
last, jump-to-station by click *and* by `Enter` on a focused station (each
carries `tabindex="0"` and an `aria-label` naming its number and machine), a
full timed play-through reaching the
completion state, the `ans--landed` marker, banner suppression and its
restoration afterwards, zero `/api/ask` calls across the whole replay, and
`Esc` clearing both. Story replay verified separately on the four-station
`inheritance_walk`, including that **a spent machine in the path still
lights** (Bills of Exchange, dead by 2087, carries `m--consel` and `m--dead`
at once). **Needs eyes:** whether 950ms reads as a walk rather than a
flicker; whether the growing arcs are legible as a path being traced;
whether the rail's numbered stations rhyme with the axis rail below the map
as intended, or just look like a list.

---

## 15. The walk goes all the way (2026-08-10)

**What was wrong.** `startWalk` advanced by reading its own position back out
of `year` — but `setYear` rounds to a whole year for the readout. Wherever one
step advanced less than half a year, the rounding cancelled it and the next
tick started from the same integer. That is not a slow patch, it is a
standstill, and it happens in exactly one place: the **2000–2050 band**, which
is the widest allocation on the warped scale (20% of the width for 50 years =
**0.48 years per step**). So every walk froze on the doorstep of the prophecy
zone. Start it at 1650 and it stopped at 2000; start it at 2026 — where a
reader naturally leaves the scrub — and it never moved at all.

The cursor is a float now (`walkF`), held in the walk itself; `year` is what it
prints, never where it is.

**Check it.** Type `2026` in the year box, press **Walk**. The year must climb
past 2026 within a second, keep climbing through 2050, and end on `year_max`
(2400 fixture / **2526** real export, widened from 2126 in the §19 pass) with
the button back to `Walk`. Press
`End`, then **Walk**: it starts the map over from the far left.

**Related, same commit — the scale now covers the declared range.** `SEGMENTS`
describes the *warp* over 1200–2400, but the real export declares
`year_min: -3000` (36 cards start before 1200). Those were all stacked on the
gutter at `frac() = 0`, unreachable by scrub or walk. `buildScale` now adds a
compressed bookend segment at either end when the data reaches outside the
designed band, and axis ticks in it are labelled `1000 BCE` rather than
`-1000`. On the fixture (1200–2400) nothing changes — no bookends are added.

Axis labels are now placed **boundaries first, round years second**, rather
than strictly left to right. Labelling in reading order dropped whichever
boundary happened to sit close behind a round year — including `1200` (where
the surveyed band begins) and the far end of the map on the real
export. Those are the labels that make the warp legible, so they win ties.
On the real export the axis reads (as amended by §19, which added the future
bands): `3000 BCE · 1200 · 1500 · 1700 · 1850 · 1900 · 1950 · 2000 · 2050 ·
2080 · 2200 · 2400 · 2526`.

**Verified headlessly:** the stall itself (year > 2026 after a second of
walking), the crossing of the dense band, completion on `year_max` on both the
fixture and the real export, and the restart-from-the-end behaviour.
**Needs eyes:** whether ~4 years/step through the deep past and ~0.5
years/step through the present reads as one continuous walk or as a gear
change; and whether the BCE labels crowd at the far left.

---

## 16. Emergence candidates — the future acquires inhabitants (2026-08-10)

**Why there was nothing there.** Every card's `t_active_start` is historical by
construction — a Machine Card documents a machine that *exists*. So the future
region could only ever show machines persisting, never one arriving. On the
real export the maximum year across all 352 cards is **2026**.

The exporter now emits `emergence.json` (see `docs/ATLAS_DATA_CONTRACT.md` for
the schema and the two permitted sources). The UI draws each record in the
grammar the map already uses for *predicted*: **a hollow diamond at the year, a
dashed tail running open to the right edge, an italic label** — never the solid
bar of a surveyed machine — in a lane of its own after the three era lanes,
marked `??` / `Prophecy zone · predicted emergence`. A candidate is invisible
until the scrub year reaches it, exactly as an unborn machine is, and carries a
brighter pin for 15 years after (`cand--fresh`) so the walk shows *arrival*.

Sealed records are dashed; brief-derived records are dotted — the line says
whether the claim was sealed or inferred.

**Amended by §20 (2026-08-11).** A seal that names `window.closes_by` is drawn
as a bounded window rather than an open tail, and its name sits over the window
instead of to the left of the pin. Everything in this section still describes
the unbounded shape exactly — which is what the five real records are, and what
`?fixture=1` still holds.

**Check it** (`?fixture=1`, 3 hand-made records at 2040 / 2087 / 2110):

| Year | candidates visible | future-region label | readout |
|---|---|---|---|
| 1650 | 0 | `unsurveyed — the prophecy zone · 0 of 3 candidates reached` | `predicted 0 / 3` |
| 2050 | 1 (the 2040 one, freshly reached) | `1 of 3 …` | `1 / 3` |
| 2100 | 2 | `2 of 3 …` | `2 / 3` |
| 2200 | 3 | `3 of 3 …` | `3 / 3` |

The **`predicted` counter in the readout** is the reason arrivals are visible
at all on the real export: the prophecy lane is the last of four and the map
is 4,652px tall at 352 cards, so a reader walking into the future would
otherwise miss every arrival off the bottom of the frame. The counter is
hidden entirely when there are no candidates, and it is the one readout figure
that counts *claims* rather than cards — hence the cyan.

Each candidate's name is written **to the left of its pin, right-aligned**,
with the dashed tail running right. Candidates sit near the right edge by
definition; writing rightward truncated every one of them to a stub
(`Open-Source LL…`). The name goes on the surveyed side, the claim runs into
the unsurveyed one.

Click one. The Selection panel must **not** read like a machine panel: a
dashed `predicted` badge instead of an era badge, the year and provenance, an
explicit "Not a surveyed machine" note, the claim, an armed-fraction bar
(`not recorded` where the source records none — *not* 0.00), the **trigger
set** as a list, a Provenance step naming the target machine and the source
cards (linked when the corpus holds them, italicised when it does not), and no
raw-record step, because there is no card. At the bottom, **Ask the trunk
about this** opens the ask cartouche with a question already written, naming
the candidate, its year and the year you are standing in.

**What the current ledger actually yields: 5 records, all `sealed`, years
2030–2040** (the five DM→LM hold-out predictions), and **0 from briefs**. That
is honest, not a bug — and it is thin. What would enrich it, in order of
effort:

1. **Seal conditional prophecies with a window year** (WS3 + plan §15.2). The
   conditional shape is the default and carries no date *by design*; the
   exporter reads `sidecar.window.year` / `opening_year` / `opens_by` when one
   is present, and today none is. One field on the seal turns every future
   prophecy into a candidate.
2. **Give briefs a dated window.** `briefs.window` has four prose fields and no
   year; `horizon_options` is a *menu* (MM 25/60/150y, DM 10/30/75y, LM
   5/15/40y), i.e. a choice not yet made. Turning a menu into a date would be
   inventing the number, so the exporter refuses. A `window.opens_by` chosen by
   WS3 would be read immediately.
3. **Author LM cards with forward `t_emerge`.** If the corpus ever states that
   a Liveness machine emerges in 2035, it lands on the map as a *machine*, not
   a candidate, and this layer stops carrying the future on its own.

Deliberately **not** used as a source: `briefs.trigger_conditions`. Three of
them name a future year on the current corpus and all three cite a *scheduled
external event* as evidence (Brisbane 2032, awarded in 2021; Singapore's 2061
raw-water agreement) — never a year a machine arrives.

**Verified headlessly:** the count drawn, the lane and its label, per-year
arrival at four scrub positions, the provenance class on both kinds, the
absence of any `.m-bar` inside a candidate, the whole selection panel
(claim, warning, trigger count, armed value, target link, no raw step), the
ask hand-off, a candidate deep link (`?sel=emg:…`) and its URL round trip, and
— against the **real** export — that all 5 records draw, none is reached at
2020, and all 5 are reached at `year_max`.
**Needs eyes:** whether a dashed hollow diamond reads as *predicted* next to
the solid bars rather than as a broken one; whether the `??` lane sitting
below LM reads as "not yet surveyed" or just as a fourth era; and whether
`cand--fresh` is a beat of emphasis or a flicker.

---

## 17. The legend folds, and stays folded (2026-08-10)

The legend is the longest thing on the page and the first thing a returning
reader stops needing. It has always been a `<details>`; what it lacked was
memory.

- **First visit only**, the width decides: open at ≥1100px, folded below it.
- Every fold and unfold is written to `localStorage` under
  `atlas.legend.open`. A returning reader gets **their** choice, at any width.
- Folding it gives the height back to the map immediately (`relayout()` runs
  on `toggle`), so on a phone the map roughly doubles.
- `localStorage` is wrapped in `try/catch` — Safari private mode throws on
  `setItem`, and a legend that will not fold is not worth an error.

**Check it.** At a narrow width the legend starts folded. Open it, reload —
still open. Fold it, reload — still folded. Widen the window past 1100px and
reload: still folded, because you said so.

**Verified headlessly:** the width default on a fresh store, both writes, and
two returning-reader loads with the store seeded either way.

---

## 18. The timeline side-scrolls, and follows the walk (2026-08-10)

Below 760px (`MIN_MAP_W`) the map stops shrinking. A warped 3,000-year scale
crushed into 390 pixels puts three centuries under one thumb and stops being a
scale at all. Instead the map keeps its width and **the frame slides along
it**, with the axis strip locked to the same offset (its own scrollbar is
hidden, so there is visibly one timeline, not two).

- **During Walk** the frame follows the playhead, keeping it about two-fifths
  in — far enough left to see where the walk has been, far enough right to see
  what is coming. The follow is a direct `scrollLeft` assignment, never an
  animated scroll: it fires every 60ms and a smooth scroll would spend the
  whole walk chasing its own tail. That also means `prefers-reduced-motion` has
  nothing to suppress here, which is the point.
- **Pan the map by hand and the follow parks itself.** Scrub, type a year, use
  the arrows — the frame will not yank back. **Pressing Walk hands the reins
  back** and the follow resumes. That is the only thing that resumes it.
- On load, the frame opens on the year in the URL rather than at the far left.

**Check it at 390px** (device toolbar, iPhone-ish): no horizontal *page*
scrollbar; the map frame scrolls sideways under the finger and the axis moves
with it; press Walk near 1900 and watch the frame carry the playhead into the
future zone; drag the map left mid-walk and confirm it stays where you put it
until you press Walk again. Then check the rest of the narrow pass — the ask
cartouche and the right panel stack above and below the map (they already
did), the legend is folded, the chrome buttons wrap without clipping, and the
year box still holds a five-character year (`-3000`).

**Verified headlessly** (jsdom has no layout, so the 390px frame is declared
rather than measured): the map and axis both drawn at 760 when the frame is
390, the frame following a year change to the right, the axis mirroring the
offset exactly, a hand-pan suspending the follow, and Walk resuming it.
**Needs eyes:** everything about how it *feels* — whether the follow reads as
the map travelling or as the map twitching; whether losing the axis scrollbar
costs more in orientation than it saves in clutter; and whether 760px is the
right floor or whether the map wants more.

---

## 19. The map reaches generated + 500 (2026-08-11)

`meta.year_max` is now `max(data, generated_year + 500)` — **2526** on the real
export, up from 2126. The reason is the data: WS3 seals candidates into the
2200s and beyond, and a claim dated past the map's own edge would be pinned to
the right margin with nowhere to sit.

`SEGMENTS` gains three future bands mirroring the ones the ledger seals into:
`2050–2080`, `2080–2200`, `2200–2400`, `2400–2526`. The weights in that table
are **relative** — `buildScale` normalises them — so widening the future
compresses the past instead of overflowing it. What used to be "2000–2050 gets
20% of the width" is now closer to 16%, and the whole span past the present
gets about a third of the map. The axis reads
`… 1950 · 2000 · 2050 · 2080 · 2200 · 2400 · 2526`.

**Check it.** Press `End`: the year box must read **2526**, not 2400 and not
2126. Type `2026` and press **Walk**: it must climb past the present, cross
2200, and finish on 2526 with the button back to `Walk` — about half a minute.
Watch for a gear change: the walk covers ~0.5 years a step through 2000–2050
and ~5 through 2400–2526, and whether that reads as one continuous journey is
the thing only eyes can settle.

**Needs eyes:** whether five centuries of prophecy zone next to eight centuries
of record reads as a map with a future or as a map with a large empty right
half; and whether the far-right ticks crowd the way the BCE end does.

---

## 20. Density — forty-five claims in one lane (2026-08-11)

Open `/atlas/?fixture=deep&y=2026`.

The `??` lane divides into **one sub-lane per declared domain** — `tech`,
`politics`, `economy`, `ecology`, `culture`, in that fixed order, with an
`unattributed` sub-lane last if any seal omits the field. The domain label sits
in the gutter, indented past the lane's own `??`, with the sub-lane's count
right-aligned at the far edge; a hairline rule separates each from the one
above.

Why the domain and not something else: the surveyed map is organised by era,
and a candidate's era is *precisely what is not yet known* — that is what the
`??` says. The domain is the one class the seal does record.

**Rows are packed.** This was impossible before: forty-five open-ended tails all
end at the same right edge, so no two can share a row, which is why the earlier
layout was one-per-row. A seal that names `window.closes_by` is a **bounded**
mark, and bounded marks pack. Measured on the deep fixture:

| map width | prophecy rows for 45 candidates |
|---|---|
| 760 (the floor) | 42 |
| 1100 | 26 |
| 1400 | 20 |
| 1800 | 19 |

So it is a design, not a cap — it packs harder as the map gets room, and at the
760px floor it barely packs at all, which is honest: at that width the future
zone is narrower than one label. The frame side-scrolls there anyway (§18).

**One rule places every name:** *the label is written away from the mark's open
side.* A bounded window has no open side, so the name sits **over** it, reading
rightward from the pin the way the years do. An unbounded tail's open side is
the right edge, so its name goes **left**, on the surveyed side — the §16 rule,
unchanged, for exactly the case it was written for. Nothing is truncated in
either shape on the deep fixture; check that with your own eyes at a real width,
since the harness measures characters and not pixels.

The `predicted N / M` counter scales as it stood: `0 / 45` at 2026, `25 / 45` at
2100, `45 / 45` at the far end, and the future-region label says the same thing
in words. A candidate whose **window has closed** — the walk is past its
`closes_by` — gains `cand--shut` and recedes. That is a fact about the claim
(the years it gave itself are gone), never a verdict on the world, so it fades
rather than changing kind.

**Needs eyes:** whether five sub-lanes read as a subdivision of the prophecy
zone or as five more eras; whether the name-over-window layout is legible at
9px when two rows stack; and whether `cand--shut` at 45% opacity is "receded"
or "broken".

---

## 21. Chains — `formed_on` (2026-08-11)

A seal names what it is claimed to stand on: `machine:<card>` for a surveyed
machine, `candidate:<entry>` for another claim. The exporter rewrites the second
into `emg:<entry>` so the map has one id space; the UI draws each parent→child
edge as a **dashed arc with a hollow arrowhead**. Dashed because everything at
the head of one of these is a prediction, and dashed is what this map means by
predicted.

- **An arc appears only once the walk reaches the claim at its head.** Walk
  forward from 2026 and the chains *grow*, root to leaf: 0 arcs at 2026, 12 at
  2040, 35 at 2100, 68 at 2526 on the deep fixture. This is the thing the
  section exists for — check that it reads as growth and not as clutter
  arriving.
- **The parent is anchored at the year the child forms**, not under the
  playhead. The arc's claim is "this was standing when that arrived", which is
  a fixed fact; anchoring it to the cursor would make the whole graph slide
  every time you scrub.
- At rest the arcs are faint (30%). At 2526 there are 68 of them and a
  full-strength layer would be soup. **Selecting any node** — a candidate or a
  real machine — lights its entire formation ancestry and everything downstream
  of it, using the same glow-and-dim the constellation deep link uses. An
  explicit path (a deep link, or an answer's `atlas_view`) always wins over an
  inferred one: that one was asked for.
- The **Chains** toggle in the masthead turns the layer off and joins the
  `layers` URL param, so a view link carries it.

**Check it.** `?fixture=deep&y=2526`, click *Compute as Regulated Utility*. Its
ancestry runs back through *Foundry Commons* and *Lithography as Strategic
Reserve* to two real machines — ASML and TSMC — in the DM lane, and those four
must glow while the rest of the map recedes. The panel's **Formation** step
lists the same edges as links; clicking one selects that node.

**Needs eyes:** whether an arc crossing four lanes reads as a chain or as a
stray coupling; whether 30% is faint enough at 68 arcs and bright enough at 12;
and whether the hollow arrowhead is legible at 8px.

---

## 22. Predicted ends (2026-08-11)

`terminations.json` (the tenth layer) puts an end on a machine that is still
running. Without it every living machine runs open-ended to the right edge of
the map forever, which is a claim in itself and not one the corpus makes.

A living machine's bar now reads left to right as **three statements in three
line styles**:

1. **solid** — the record, from `t_active_start` to the generation year;
2. **dashed 3/3** — "no declared end", the tail this map has always drawn,
   running to where the claim starts;
3. **a bracket, then dashed 1/4** — the window the ledger claims it ends inside,
   closed by a **hollow mode glyph** at the far end.

Four modes, four shapes, never four hues — the same discipline the tension
phases hold, so the marks survive greyscale:

| mode | glyph | reading |
|---|---|---|
| sublimation | two rising chevrons | the function dissolves into what carried it |
| zombie | an empty square | the form outlives the function |
| succession | a stop, then a chevron | something inherits; the name is retired |
| rupture | a cross | it breaks, and nothing inherits |

**The honesty rule, which is the whole point of the section:** nothing here
dims the bar, greys the label or changes the life state. `m--dead` is what this
map means by *spent*, and lending that styling to a prediction would be the map
lying in its own voice. The only year-driven change is `m--closing`, which
brightens **the claim** while the playhead is inside its window. A machine at
2400 whose predicted end opened in 2062 is still drawn `m--alive`.

The readout gains **`closing`** — living machines whose end-window has opened at
this year, over all end-claims on the map: `0 / 20` at 2026, `13 / 20` at 2100,
`20 / 20` at 2400 on the deep fixture. It hides itself entirely when there are
no claims, exactly as `predicted` does.

A card with a **recorded** close gets no predicted one, and two seals against
one card keep only the first — a machine has one end, and drawing two
contradictory ones would say the corpus believes both.

**Select one** (`?fixture=deep`, click AWS Cloud Infrastructure). The panel
opens a **Predicted end** step above the tensions, badged `a claim, not a
record`, carrying: the mode with its gloss, the window and where the walk stands
in it, the claim, probability/armed, the successor it names (or *no successor
named — the seal claims an end and not an heir*), the trigger set, the
discriminator, a link to the view it was sealed from, and **Ask the trunk about
this** with a question already written naming the machine, the window, the mode
and the year you are standing in.

**Needs eyes:** whether the three line styles on one bar read as a sequence of
statements or as a rendering artifact; whether the four glyphs are
distinguishable at 8px against a dense DM lane; and whether a reader who has not
read this file can tell that the second half of the bar is not history.

---

## What is fixture-verified vs. not

**Verified headlessly, end to end (phase A, original pass):** boot with all
eight files; boot with none; boot with three; the full scrub sweep (every
counter, edge and notch count in §2 and §4 above is a measured value, not an
estimate); selecting all 14 machines at 1650 / 2026 / 2120 with the detail
panel rendering 2.2–5.1 KB of markup each time; both ledger pins; every
toggle; walk start/stop.

**Verified headlessly, end to end (2026-08-09, URL-state + deep-links pass,
§10–§11):** three independent page loads from different query strings (plain
fixture boot; a full deep link with `y`+`sel`+`grammar`+`nodes`+partial
`layers`; a legacy `year=` link); every `layers` combination reflected in
both the toggle buttons' visual state and the panel's actual visibility;
per-machine constellation class assignment (glow vs. dim) checked against
all four relevant machines by id, not just counted; the constellation arc
count; the future-region child count on both the map and the axis; the
copy-link button's fallback-copy path and label feedback; `Escape` clearing
the constellation and its URL params while leaving the map selection logic
it already had untouched; the ledger note's new `atlas_view` link rendering
with the exact href from `ledger.json`; and — the one that matters most for
"no reload, stays live" — a genuine **round trip**: load, click copy-link,
load a second independent page from the produced URL, confirm year,
selection, constellation and layers all survived. 42 of 42 checks passed. 2
of those were regression checks re-running numbers this file already
documented (`n-alive` at 1650, `n-gest` at 1786), to catch anything the new
code might have broken in the old flow.

**Verified headlessly, end to end (2026-08-09, ask + story + replay pass,
§13–§14):** 175 checks in ten sections, run by the committed harness
`site/atlas/verify.mjs` against real jsdom — see the header of this file for
how to run it. Each section is a set of independent page loads driven with
real events. In summary: the Atlas with the panel closed is byte-for-byte
the instrument it was; the panel opens from both the toggle and `?ask=1` and
the map redraws all 14 bars at the narrower width; the narrator menu carries
the PRD succession and resolves by year; both prefill wordings fire on a
place card and a machine card; a query ask under `mockask=1` renders all four
disclosure levels and applies its own `atlas_view` live (year, selection,
per-machine glow/dim by id, arc count, and the resulting URL); replay steps,
jumps, plays to completion and makes zero backend calls; the story head
renders its narrator, its marginal rule, its four-station declared path and
its two ungrounded claims; and four separate degradation paths behave
(no service, a textless reply, the `:8642` two-endpoint fallback, and a live
stubbed endpoint with no path metadata). A tenth section pins down the ways
the panel has to yield to the map: `Esc` and the arrow keys inside the
question box never reach the map's global handler, plain `Enter` does not
send while `⌘/Ctrl+Enter` does, starting a replay stops `Walk`, closing the
panel stops the replay and gives the map its full width back, asking again
arms a fresh traverse, and the narrator note and pivot follow the scrub year
across three eras. Arrival is announced in the `role="status"` line
(`Answered — the map is showing the path, 3 stations.`) rather than left
silent, and the traverse stations are keyboard-reachable.

Nine of the 175 are **regression checks** on behaviour this file already
documents — `n-alive` at 1650, `n-gest` at 1786, the 14-bar count, the §10b
deep link's banner text, arc count, glow and dim assignment, the masthead
`Copy view link` fallback, and the `layers` param — to confirm the new
surface broke nothing underneath it.

**Verified headlessly, end to end (2026-08-10, the four-defect pass,
§15–§18):** the harness is now **231 checks in fourteen sections**. The four
new sections are summarised in §15–§18 above. Two things about this pass are
worth calling out separately:

- **Section 15 of the harness drives the real export**, not the fixture — it
  reads `site/atlas/data/meta.json` and asserts against its own numbers
  (`counts.emergence` candidates drawn, none reached at 2020, all reached at
  `year_max`, `year_min` reachable in the year box, and a real walk that ends
  on the exported `year_max`). It skips itself if `data/meta.json` is absent,
  so a checkout without an export still runs green. This is the first check in
  this file that would have caught the walk stall as the *user* met it.
- **The narrow-frame section declares its viewport.** jsdom has no layout
  engine, so `clientWidth` / `scrollWidth` are shadowed with the numbers a
  390px phone produces. That tests the wiring — minimum width, follow,
  mirroring, suspension, resumption — and nothing about how it looks.

**Verified headlessly, end to end (2026-08-11, the populated deep future,
§19–§22):** the harness is now **307 checks in eighteen sections**. The four new
sections (16–19 in the harness, §19–§22 in this file) are summarised above and
all four run against `?fixture=deep`, with cross-checks back against
`?fixture=1` so the legacy shape is proved unchanged rather than assumed:
a corpus with no domains still gets no sub-lanes, its three candidates still sit
one per row with open tails and leftward names, and a corpus with no
terminations sprouts neither marks nor a counter. Three checks are new
regressions in the other direction — the walk crossing five centuries rather
than four, the layers param round-tripping with a fourth toggle, and every
candidate name still written whole at 45 of them.

`node --check` passes on `app.js` and on `verify.mjs`; all eleven files in each
fixture directory parse (the ten data layers plus `ask_responses.json`).

**Not verified — needs your eyes:** anything about *appearance*, old or new.
Specifically: whether the era lightness ramp actually reads as dusk/day/dawn;
whether the four tension phases are distinguishable at real rendered size;
whether label haloes keep names legible where bars are dense; whether the
warped time axis reads as intended rather than as a bug; whether the whole
thing feels like an instrument — **plus, new in this pass:** whether the
constellation glow and the future-region hatch read as intended (§10b, §11);
whether 14% opacity is enough dimming; whether the axis's `unsurveyed →`
label ever collides with the playhead plaque; and the real (non-fallback)
Clipboard API path for Copy view link in an actual browser. **Plus, new in
the §13–§14 pass:** whether the ask cartouche reads as an instrument's margin
box rather than a chat sidebar; whether a 46ch serif measure is comfortable
in a 300–384px column; whether the story's marginal rule alone distinguishes
it from a query answer at a glance; whether 950ms a station reads as a walk
rather than a flicker; whether the traverse rail rhymes with the axis rail
below the map as intended or just looks like a list; and whether the map
narrowing when the panel opens is a pleasant re-lay-out or a jarring reflow.
**Plus, new in the §15–§18 pass:** whether a dashed hollow diamond reads as
*predicted* beside the solid bars; whether the `??` lane reads as unsurveyed
territory or as a fourth era; whether the BCE end of the axis crowds; whether
the side-scrolling frame reads as travelling or as twitching; and whether
hiding the axis's own scrollbar costs more orientation than it saves clutter.
**Plus, new in the §19–§22 pass:** whether five centuries of prophecy zone reads
as a map with a future or as a large empty right half; whether the five domain
sub-lanes read as a subdivision or as five more eras; whether a name written
over its window is legible at 9px when rows stack; whether a formation arc
crossing four lanes reads as a chain or as a stray coupling, and whether 30%
opacity holds at both 12 arcs and 68; whether the four mode glyphs are
distinguishable at 8px in a dense lane; and — the one that matters most —
whether a reader who has not read this file can tell at a glance that the
second half of a terminated machine's bar is not history.

**Not implemented — still out of scope:** the *predict* and *prophesy* head
actions — the ask surface covers `query` and `story`, and the other two need
their own registers and judges (plan §5, §10); branch maps (phase C);
following a *ledger note's* `atlas_view` link is still a real page reload,
though an *answer's* `atlas_view` is now applied live in place (§13d), so the
machinery to make the ledger link seamless too now exists;
`docs/ATLAS_DATA_CONTRACT.md` documents neither `atlas_view` on `ledger.json`
nor the `/api/ask` HeadResult shape this page reads — both belong to the real
exporter and the trunk API, out of that agent's `site/atlas/`-only scope. (It
*does* now document `emergence.json`, which the same agent shipped on both
sides in the 2026-08-10 pass.)

**One contract note for whoever owns `/api/ask`.** This page reads `text`,
`cited_card_ids[]`, `trace_id`, `sidecar.atlas_view`,
`sidecar.inline_citations.{verified,unverified}`, `sidecar.narrator` and
`sidecar.ontological_path`. Everything is optional except `text`, whose
absence is treated as a failure rather than rendered as a blank answer.
Citation entries may be a bare card-id string or an object — `card_id` /
`id` / `card` for the id, `claim` / `quote` / `snippet` / `text` for the
claim, `reason` / `why` for why an unverified one failed, `note` for
provenance — because the shape was still being written next door while this
was built. `sidecar.narrator` may be a string id or an object with `id` /
`name` / `window` / `register`. `sidecar.ontological_path.nodes` may hold id
strings or objects with `id` / `card_id`. Anything unrecognised is left
alone and still appears at level 3.
