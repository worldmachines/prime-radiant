# Atlas phase A — manual smoke checks

The agent that built this could not open a browser. Everything below was
verified headlessly (app.js executed against a DOM shim: full boot, a 201-step
scrub sweep across 1200–2400, all 14 machines selected at three different
years, both ledger pins opened, every toggle cycled). The numbers quoted are
the ones that run produced. What remains for a human is *visual* confirmation —
that the instrument reads as a map.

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

**9c. Deep link.** `/atlas/?fixture=1&year=2040` opens already scrubbed to 2040.

---

## 10. Layout and accessibility

- **Resize** the window. The map re-lays out (row packing is recomputed, so
  bars may re-shuffle between rows — that is expected). Nothing should overflow
  horizontally.
- Below 980px the panel drops beneath the map; below 620px the lane gutter
  narrows. No horizontal page scrollbar at any width.
- **Panel** toggle in the masthead hides the side panel and gives the map the
  full width.
- Tab through the page: skip-link, masthead controls, the map (each life-bar is
  focusable and `Enter`/`Space` selects it), the axis pins, the slider.
- The slider carries `aria-valuetext` with the year, so a screen reader
  announces `1650 CE` rather than `190`.

---

## What is fixture-verified vs. not

**Verified headlessly, end to end:** boot with all eight files; boot with none;
boot with three; the full scrub sweep (every counter, edge and notch count in
§2 and §4 above is a measured value, not an estimate); selecting all 14
machines at 1650 / 2026 / 2120 with the detail panel rendering 2.2–5.1 KB of
markup each time; both ledger pins; every toggle; walk start/stop. `node
--check` passes on `app.js`; all eight fixture files parse.

**Not verified — needs your eyes:** anything about *appearance*. Specifically:
whether the era lightness ramp actually reads as dusk/day/dawn; whether the
four tension phases are distinguishable at real rendered size; whether label
haloes keep names legible where bars are dense; whether the warped time axis
reads as intended rather than as a bug; and whether the whole thing feels like
an instrument.

**Not implemented — out of phase A scope:** clicking through to head actions
(explain / predict / prophesy / tell this city's story) is Atlas phase B;
branch maps are phase C.
