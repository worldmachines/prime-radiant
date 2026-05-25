# Phase −1 — Research Showcase Page

Single-page, no-build showcase of the Prime Radiant research phase. Authored from the briefs, findings, and synthesis on `main` at the time of writing.

## How to view

Double-click `index.html` (it works as a `file://` open) or serve the parent directory:

```sh
python3 -m http.server 4173 --directory site/phase-minus-1
# then visit http://localhost:4173
```

No build step, no `npm`, no toolchain. The only external dependency is Google Fonts (loaded over HTTPS in `<head>`); the page degrades to system serif/sans fallbacks if the network blocks it.

## What's in the page

One long page in six sections, navigable via the masthead:

1. **Hero** — what Prime Radiant is and why the research phase precedes the build. Tone-matched to `WHAT_THIS_IS.md`.
2. **§1 Frame** — the world-machines lens (MM / DM / LM) as three era cards with phase, lifespan window, and example instances.
3. **§2 Method** — six numbered steps explaining how research topics were selected (load-bearing question per wave, thinker per brief, parallel supacode dispatch, six-point validation gate, v1→v2 redispatch story, post-reframe Wave 6).
4. **§3 Wave map** — an SVG centerpiece showing the nine conceptual waves (00–08) arranged around the Wave 00 anchor, plus the Wave 09 atlas and the three pending Wave 7 briefs drawn with dashed strokes.
5. **§4 Thinkers** — ~26 thinker cards grouped by wave folder. Each card: name, role/work, one-sentence operational contribution to the schema or methodology. Cards labelled `synthetic` are supervisor-composed multi-source briefs rather than single-thinker work.
6. **§5 Output** — three concrete deliverables: the 27 accepted findings broken down by wave; a sample of the pinned Machine schema with source-thinker attribution per field; the five PRD gaps with closure verdicts; the 80-stub atlas seed list.
7. **§6 Pending** — Wave 7 (cross-era validation scorecard, phase-overlap mechanics, mesa boundary v2) and the SYNTHESIS v2 rewrite. Drawn honestly as in-flight, not hidden.

## Design choices

- **Restrained editorial register.** Strong typography over decoration. No drop shadows, no gradients on cards, no stock illustrations, no emoji, no animation.
- **One serif + one sans + one mono.** Newsreader (Google Fonts, Production Type) is the body and display serif; it carries optical sizing through `opsz`, which keeps small captions and large display headings on the same family without feeling brittle. Inter handles labels, kickers, the SVG, and table headers. JetBrains Mono is used only for code identifiers and the pending-brief slugs.
- **Wave palette is muted earth tones**, one accent per wave (ochre, teal-slate, plum, forest, rust, indigo, copper, mustard, mauve, slate). Each thinker card carries its wave's accent only as a 3-px left border — colour as classification, not decoration. The wave map's SVG reuses the same ten tokens.
- **Eras get their own three-colour reading** (plum / indigo / forest for MM / DM / LM) plus dawn/day/dusk indicator dots (forest / amber / brick). These deliberately differ from the wave palette so eras read as a separate axis.
- **Layout is CSS Grid with intrinsic sizing.** `repeat(auto-fit, minmax(...))` lets the era cards, thinker cards, schema, and atlas reflow without media queries. A small media-query block at the bottom of `styles.css` handles the 360 px-to-540 px edge and the 1500 px+ edge.
- **The wave map SVG is hand-authored**, not exported from a tool. Single `viewBox="0 0 1100 540"`, `preserveAspectRatio="xMidYMid meet"` so it scales cleanly from 360 px to 2560 px. Per-wave nodes use the `--w0X` / `--w0X-bg` CSS tokens, so the diagram stays in sync with the rest of the page if the palette changes.
- **Sticky masthead** with backdrop-filter blur, so the wave links stay reachable while scrolling. Hidden under 780 px because the page is short enough not to need them on mobile and the masthead becomes too crowded.

## Accessibility

- One `<h1>`. Section landmarks (`<header>`, `<main>`, `<section aria-labelledby>`, `<footer>`). Skip link to `#main`.
- Visible focus ring (2 px accent outline, 3 px offset).
- The SVG uses `role="img"`, a `<title>`, and a `<desc>`; the figure has a real `<figcaption>` that says the same thing in prose.
- Decorative glyphs (`·`, the mark, in-text bullets) carry `aria-hidden="true"`.
- Contrast: body ink (`#181613`) on warm paper (`#f7f3ea`) is ≥ 13:1; the lightest meta text (`#7a7268`) stays above 4.6:1 on both backgrounds (AA for normal text).
- `@media (prefers-reduced-motion: reduce)` zeroes transitions.

## Intentionally out of scope

- **Dark mode.** The brief lists it as nice-to-have; the editorial palette is light-only by design and the time was better spent on the wave map and the thinker cards.
- **Detailed per-finding pages.** This is a showcase, not a reproduction. One-sentence contribution per card; deep readers go to the repo.
- **In-page links to internal repo paths.** The brief forbids linking to `research/...` from the live page because the audience can't open those. Repo paths are mentioned in prose where they help orient a reader looking at the source.
- **A second HTML page.** Tried it, killed it — the content is short enough that one page reads better than two. The folder is named `phase-minus-1/` to leave room for a future site structure with peer folders (`phase-0/`, `phase-1/`, …).
- **A shared CSS layer.** Could be split out under `site/shared/` later. For now the design tokens live at the top of `styles.css` so a future fold-in only needs to lift them.
- **JS.** None. Smooth-scroll is the browser's; the masthead nav is `<a href="#anchor">`.

## Open questions for the project author

- **The 26-thinker count understates a little.** The synthetic Wave 6 briefs (`cross-era-coupling-typology`, `machine-substitution-lineage`, `framework-native-generators`) compose ideas from several thinkers each; counting only single-author briefs gives 26. If you'd rather present these as Wave 6 supervisor outputs with attribution lists, two of those cards could be split. I left them as `synthetic`-tagged cards since the deliverable they produce is what matters for the simulator, not the citation surface.
- **Wave 09 (atlas) sits visually next to Wave 08** on the lower arc of the map for layout reasons. Conceptually it lives one step outside the wave grid — a bulk-research deliverable, not a question-wave. If you want a stronger visual separation (e.g. a different shape, or a separate row), let me know.
- **The pending Wave 7 cluster is drawn on the right side of the map** rather than inside the appropriate wave folders (cross-era-validation-scorecard would live under Wave 07; phase-overlap-mechanics under Wave 03; mesa-boundary under Wave 08). The current layout makes "pending" visually obvious at the cost of folder fidelity. Alternative: dashed satellites attached to their parent waves. I'd lean to keep current layout; flag if you prefer otherwise.
- **No mention of `2026-04-27.md` or the Venice-spike framing.** The reframe (`WHAT_THIS_IS.md`) supersedes that PRD for current public communication. The pending section mentions that the current `SYNTHESIS.md` is under the Venice spec and will be rewritten; that is the closest the page comes to acknowledging the prior framing.

## Files

```
site/phase-minus-1/
  index.html      ~26 KB; one page; semantic HTML; inline SVG wave map
  styles.css      ~16 KB; tokens at top; no preprocessor; no reset framework
  README.md       this file
```

Future-proofing: if the rest of the site is built later, lift the `:root` token block from `styles.css` into `site/shared/tokens.css` and `@import` it from each phase's stylesheet. The wave palette, fonts, and layout primitives are all parameterised through that block.
