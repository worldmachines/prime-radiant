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

## 0. Serve it

`fetch()` is blocked on `file://`, so the page must be served over HTTP:

```sh
cd site && python3 -m http.server 8788
# then open http://localhost:8788/atlas/?fixture=1
```

If you open it as a file instead, an amber banner appears at the top saying
exactly that — which is itself check 0b. **Expected:** banner with
`python3 -m http.server` in monospace; the rest of the page still lays out.

`?fixture=1` reads `site/atlas/fixture/*.json`. Without it the page reads
`./data/*.json`, which the exporter owns and which does not exist yet — see §8.

---

## 1. First paint — `/atlas/?fixture=1`

| Where | Expected |
|---|---|
| Tab title | `The Walkable Radiant — an atlas of civilizational machines, 1200–2400` |
| Masthead | `Prime Radiant / The Walkable Radiant` then `14 cards · 2026-08-08 · 1200–2400 · FIXTURE` |
| Readout | year box reads **1650**; alive **4**, emerging **0**, spent **0**, unborn **10**; in season **Modernity · dusk** |
| Readout right | one grey chip: **`8 layers loaded`** (no amber chips) |
| Tension tally | four chips with glyphs — diamond/triangle/cross/circle — reading `0 · 0 · 0 · 3` left to right (latent, loading, rupturing, resolved) |
| Map | three lanes labelled **MM Modernity · dusk**, **DM Divergence · day**, **LM Liveness · dawn**, with `5 cards` / `5 cards` / `4 cards` beneath |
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
  `⇧`+arrow leaps, `Home` → 1200, `End` → 2400. The vertical playhead line and
  the year plaque under the axis must move together with the slider thumb.
- **The scale is warped on purpose.** Equal pixel distances are *not* equal
  spans of years: 1200–1500 gets 10% of the width, 2000–2050 gets 20%. Axis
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
stop. Any manual scrub also stops it.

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
  bars may re-shuffle between rows — that is expected). Nothing should overflow
  horizontally.
- Below 980px the panel drops beneath the map; below 620px the lane gutter
  narrows. No horizontal page scrollbar at any width.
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

`node --check` passes on `app.js` and on `verify.mjs`; all nine fixture files
parse (the eight data layers, now including `atlas_view` on both
`ledger.json` entries, plus the new `ask_responses.json`).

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

**Not implemented — still out of scope:** the *predict* and *prophesy* head
actions — the ask surface covers `query` and `story`, and the other two need
their own registers and judges (plan §5, §10); branch maps (phase C);
following a *ledger note's* `atlas_view` link is still a real page reload,
though an *answer's* `atlas_view` is now applied live in place (§13d), so the
machinery to make the ledger link seamless too now exists;
`docs/ATLAS_DATA_CONTRACT.md` documents neither `atlas_view` on `ledger.json`
nor the `/api/ask` HeadResult shape this page reads — both belong to the real
exporter and the trunk API, out of this agent's `site/atlas/`-only scope.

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
