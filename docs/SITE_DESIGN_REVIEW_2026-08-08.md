# Site design review — 2026-08-08

Reviewer: site-design agent (judgment only; no site files changed).
Scope: the public CF Pages site at `site/`, reviewed for coherence with the trunk-and-heads
pivot and with the Walkable Radiant Atlas (WS4) now being built at `site/atlas/`.

---

## 0. What I did NOT review

Stated up front so nobody mistakes this for a review of the Atlas.

- **`site/atlas/` itself — not reviewed, not seen.** It is being built in a different worktree
  and does not exist on `main` or in mine. Every statement here about the Atlas is derived from
  the written brief and from `docs/PLAN_TRUNK_AND_HEADS.md` §9, not from its code.
- **`docs/ATLAS_DATA_CONTRACT.md` — does not exist** on `main` or in this worktree. I could not
  read it. If it pins token names, layer names, or era/phase colour keys that differ from §3
  below, **the data contract wins** and this document should be reconciled to it.
- **`docs/PLAN_TRUNK_AND_HEADS.md` §15.5 and §17 — do not exist.** The plan on `main` has 14
  sections. I read §9 (WS4 Atlas), which is the substantive Atlas spec available, plus
  `docs/roadmap-2026-07-18.html` §3 ("The Walkable Radiant"), which is the fuller prose vision.
- **The live deployed site** — no network fetch. All findings are from source in the repo.
- **`site/inquiry/` runtime behaviour** — I read `index.html`, `styles.css`, and the
  `functions/api/*.js` backends, but did not execute `app.js` / `minimap.js` / `logbook.js`.
- **The ~255 individual card pages** — reviewed as a template (via `styles.css` `.machine-card*`
  rules and two sample pages), not page by page.

---

## 1. Verdict per existing page

| Path | Verdict | One-line reason |
|---|---|---|
| `site/index.html` | **Rewrite + restyle (P0)** | Sells a product that no longer exists ("cross-era prediction simulator"), never mentions trunk-and-heads, heads, tensions, ledgers, or the Atlas; and its cream/serif/terracotta look collides with the Atlas. |
| `site/styles.css` | **Restyle in place (P0)** | Structure and class vocabulary are good and worth keeping; the token block is the problem. Swap `:root`, keep the components. |
| `site/inquiry/` | **Demote now, archive at Atlas phase B** | Backend is dead (OpenAI, out of credits) yet it is the masthead's primary CTA — the site's single most misleading element. |
| `site/functions/api/*.js` | **Archive + rotate secrets (P1)** | 3 files call `api.openai.com` with `env.OPENAI_API_KEY`; 4 proxy a self-hosted host. All dead weight once the Atlas lands; the key binding should be removed from CF Pages. |
| `site/phase-minus-1/` | **Keep — restyle, relocate to `/log/`** | The best page on the site: real, dense, original SVG wave map. Only fault is a duplicated token block. |
| `site/phase-minus-1/styles.css` | **Delete the `:root` block (P0)** | Near-verbatim duplicate of `site/styles.css` `:root`; guarantees the two go out of sync the moment the dark palette lands. |
| `site/phase-0/` | **Keep — demote to `/log/`** | Real content, but the schema is pinned; this is now build history, not a live claim. |
| `site/phase-1/` | **Keep — demote to `/log/`, fix numbers** | Real content; says 234 cards, actual is 255/500. |
| `site/phase-1/cards/` | **Keep — promote to `/cards/`, restyle** | This is the Atlas's detail layer's ancestor; the Atlas will deep-link card pages. It should not be buried under a phase number. |
| `site/phase-2/index.html` | **Archive (P0)** | Placeholder stub badged "not started" for work that is **built and tested** (ingest + embeddings). Actively misinforms. |
| `site/phase-3/index.html` | **Archive (P0)** | Same: badged "not started"; the 17-tool query layer is built and tested. |
| `site/phase-4/index.html` | **Archive (P0)** | Describes "Gemma 3 4B + prompt-variant search"; the model is `gemma-4-26b-a4b-it` and prompt-variant search is **explicitly retired** (plan §13). |
| `site/phase-5/index.html` | **Archive (P0)** | Describes a validation phase superseded by the per-head tournament harness (decision E). |
| `site/phase-2/graph/index.html` | **Keep — promote to `/graph/`, restyle** | Second-best page on the site; a genuinely good explainer of temporal + spatial graph topology. It is the Atlas's conceptual prerequisite and should not be buried under an archived phase. |
| `site/_redirects` | **Keep — extend (P0)** | Already-correct discipline; needs the new route map. |
| — | **Add `/legend/` (P0)** | See §5. A chart without a legend is unusable, and this is also the first-time-visitor page. |

### 1.1 The landing page's factual debt (exhaustive)

Every item below is a wrong statement currently served to the public. An implementing agent
should treat this as the fix list, not a sample.

| Location | Says | Should say |
|---|---|---|
| `<title>`, kicker, footer | "Cross-era prediction simulator" | Prediction is **one of four heads**. The system is a trunk with heads. |
| 7 occurrences — `index.html` lines 60, 166, 299, 320, 321, 448, 462 | "234 / ~485" cards | **255 / 500** |
| Hero stat "Method" | "RAG + primitives" | 17 deterministic tools + interchangeable heads |
| Arch SVG, Phase −1 box | "23 findings · 10 waves" | **30 briefs accepted** (`research/PROGRESS.md`) |
| Arch SVG, Phase 2 box | "3 HNSW indices" | **6 HNSW indices** |
| Arch SVG legend | 3 embedding spaces (semantic/state/graph) | **5 channels**: semantic 768d, state 53d, triple 128d, graph_now 64d, graph_causal 64d |
| Arch SVG, Phase 4 box | "Gemma 3 4B" | `@cf/google/gemma-4-26b-a4b-it` via CF Workers AI — and it must be presented **behind the adapter seam**, not as the system's identity (plan invariant 4) |
| Arch SVG, Phase 3 box | "HippoRAG-lite" | The 17-tool query layer (`cite_*` / `query_*` / construction) |
| "Seven Primitives" section | Presented as the conceptual core | Superseded by the 17-tool layer. Keep the grammar only if it is still live in head prompts — do not present it as the system's centre. |
| Phase tiles 2/3/4 | "Not started" | Tiers 1–3 are **built and tested** |
| Whole page | — | **Absent entirely**: trunk-and-heads, the four heads, prophecy registers, Tensions, the potentials/tension ledger, the Divergence Ledger, the Salience Observatory, and the Atlas. |

Related doc inconsistency, flagged not fixed: `CLAUDE.md`'s architecture block says "**four**
channels per card" and then lists five. `PLAN_TRUNK_AND_HEADS.md` §2 says five. Worth one edit
by whoever owns `CLAUDE.md`.

---

## 2. Design direction: the honest diagnosis

**The current site is a textbook instance of the most common AI-generated design default.** Warm
cream ground (`#f7f3ea`, within a hair of the canonical `#F4F1EA`), high-contrast serif display
(Newsreader), terracotta accent (`#a04e2a`), Inter for UI, 2px radii. It is *well executed* —
the spacing is disciplined, the accessibility floor is real — but nothing about it is derived
from this subject. It would sit unchanged on a coffee brand or a design studio's about page.

Two things now force the issue:

1. **The Atlas is dark and cartographic.** A cream landing page opening into a dark star-chart
   reads as two different products bolted together. The seam would be the first thing a visitor
   notices.
2. **The cream paper actively contradicts the source text.** `Prime Radiant.md` describes
   "luminous symbols floating in space… not a display but an environment." Luminous symbols
   require darkness. The paper metaphor is fighting the founding document.

**Recommendation: go dark site-wide, anchored to the Atlas.** The landing page's job changes
from "brochure" to "vestibule" — the room you cross to reach the instrument.

I considered and reject the alternative (cream landing, dark Atlas, framed as "the essay vs the
instrument"). It is defensible in the abstract, but here the Atlas *is* the product and the
landing page is 20 seconds of a visitor's life. Spending those 20 seconds establishing a visual
language the next click discards is a waste of the only first impression there is.

### 2.1 Not the other default either

The obvious swap — near-black plus one acid-green or vermilion accent — is the *second* stock
AI look and would be no better. The palette below is specific instead: a **deep prussian chart
ground**, ink that remembers paper (`#e8e4da`, warm, not `#fff`), a graticule that is barely
there, and colour spent **only on data**. All chrome is monochrome.

### 2.2 Two encoding rules (these are the design, not decoration)

**Rule 1 — era is hue, phase is luminance.** The corpus has two orthogonal axes: era identity
(MM / DM / LM) and lifecycle phase (Dawn / Day / Dusk). The current site colours them from two
unrelated palettes, which loses the relationship. Instead: each era owns a **hue family**; phase
moves **lightness and warmth** within it. Dawn is dim and rising, Day is full, Dusk is dimmed and
warm-shifted.

Why this earns its place: on a time-scrub interface, machines then *literally brighten and dim as
you scrub*. Phase needs no legend key — it is legible as light. And "Dawn / Day / Dusk" stops
being a set of labels and becomes what the words already mean.

**Rule 2 — provenance is line style, not colour.** Real charts distinguish surveyed coastline
(solid) from reported-but-unsurveyed (dashed, marked *PA*, position approximate). Use exactly
that: `CANON` renders solid, `EXTRAP` renders dashed at reduced opacity. This frees the entire
colour channel for era and tension, and it is the single most subject-true device available —
the corpus's speculative LM cards genuinely *are* unsurveyed coastline.

### 2.3 The typographic signature (the one risk I am taking)

**Typography encodes the architecture.** The project's spine is "determinism below the line,
voice above it." Make that visible:

- **Serif (Spectral)** — anything a *head* says: prophecy, story, query answers, and the
  landing page's thesis prose. This is voice.
- **Mono (IBM Plex Mono)** — anything the *trunk* emits: card ids, years, coordinates, state
  variables, tension phases, citation strips. Tabular numerals throughout. This is readout.
- **Sans (IBM Plex Sans)** — chrome only: nav, buttons, labels, captions. The instrument's
  housing, deliberately neutral.

So when a prophecy renders in the Atlas, you can *see* which layer is talking, and you can see
the trunk interrupting the voice at every citation.

**The risk, stated honestly:** mixed-family text can degrade into ransom-note typography.
**The mitigation is a hard rule:** family switches happen at **block** level — a whole prophecy
is serif, a whole citation strip is mono — with exactly one inline exception: card ids embedded
in head prose, which is precisely the moment the trunk interrupts the voice and *should* be
visible. Any other mid-sentence family switch is a bug.

This also retires Inter + Newsreader, the two most default-signalling faces on the site.

---

## 3. Proposed shared token block (paste-ready)

Replaces the `:root` block in `site/styles.css` (lines 12–64) **and** the duplicate in
`site/phase-minus-1/styles.css` (which should then keep only its page-specific rules).

The site commits to a single dark look — no `prefers-color-scheme`, no `data-theme`. Every value
is defined once on bare `:root`. `color-scheme: dark` is set so scrollbars and form controls
match.

```css
/* ============================================================
   Prime Radiant — shared tokens (2026-08-08)
   Dark cartographic. Single committed theme; no light variant.
   Anchored to the Walkable Radiant Atlas.
   ============================================================ */

:root {
  color-scheme: dark;

  /* ---------- Type families ----------
     voice = what a head says · data = what the trunk emits · ui = chrome  */
  --ff-voice: "Spectral", "Newsreader", Georgia, "Times New Roman", serif;
  --ff-ui:    "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --ff-data:  "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

  /* ---------- Ground: prussian chart, night ---------- */
  --ground-abyss:  #070c12;   /* page ground, beyond the chart */
  --ground:        #0d141c;   /* the chart field */
  --ground-raised: #141d27;   /* panels, cards, sparkline wells */
  --ground-inset:  #090f16;   /* inputs, scrub track, code blocks */

  /* ---------- Ink: remembers paper, never pure white ---------- */
  --ink:       #e8e4da;   /* primary            ~15:1 on --ground */
  --ink-soft:  #a9b0b8;   /* secondary prose     ~8:1 */
  --ink-mute:  #7c8892;   /* labels, captions    ~5:1 — min size 12px */
  --ink-faint: #4a545e;   /* DECORATIVE ONLY — fails AA, never body text */

  /* ---------- Chart line-work ---------- */
  --rule:            #1e2a36;  /* panel borders */
  --rule-strong:     #2c3d4c;  /* emphasised divisions */
  --graticule:       #16212c;  /* decade grid — barely there */
  --graticule-major: #24333f;  /* century lines */

  /* ---------- Era = hue family ---------- */
  --mm: #b87fae;   /* Modernity   — plum        */
  --dm: #5aa8c4;   /* Divergence  — chart cyan  */
  --lm: #6bb583;   /* Liveness    — verdigris   */

  /* ---------- Phase = luminance within the era hue ---------- */
  --mm-dawn: #7c4f70;  --mm-day: #c98fbc;  --mm-dusk: #a86a8a;
  --dm-dawn: #3d6b7d;  --dm-day: #6fc0da;  --dm-dusk: #517e8c;
  --lm-dawn: #6aa87d;  --lm-day: #7fd39a;  --lm-dusk: #557f66;

  /* Era-agnostic phase tints (legends, generic dots) */
  --phase-dawn: #6aa87d;
  --phase-day:  #d9b56a;
  --phase-dusk: #b3705c;

  /* ---------- Tension ledger: the only hot colour on the map ---------- */
  --tension-latent:    #4a4038;
  --tension-loading:   #a8703c;
  --tension-rupturing: #d4544a;  /* graphics/large text only (~4.5:1) */
  --tension-resolved:  #46574f;

  /* ---------- Signal / interactive — monochrome by design ---------- */
  --signal:      #f2ede1;  /* focus rings, active cursor, primary button face */
  --signal-dim:  #c9c2b4;
  --on-signal:   #0b1119;  /* text on a --signal fill */

  /* ---------- Provenance: line style, not colour (Rule 2) ---------- */
  --stroke-canon: none;    /* solid */
  --stroke-extrap: 4 3;    /* stroke-dasharray */
  --opacity-extrap: 0.62;

  /* ---------- Type scale ---------- */
  --fs-micro: 0.6875rem;  /* 11px — chart labels, badges */
  --fs-tiny:  0.75rem;    /* 12px — captions, eyebrows */
  --fs-small: 0.8125rem;  /* 13px — nav, UI labels */
  --fs-base:  0.9375rem;  /* 15px — UI body */
  --fs-read:  1.0625rem;  /* 17px — voice prose */
  --fs-lede:  1.25rem;    /* 20px */
  --fs-h3:    1.5rem;
  --fs-h2:    clamp(1.75rem, 3.2vw, 2.5rem);
  --fs-h1:    clamp(2.5rem, 6vw, 4.5rem);

  --lh-tight: 1.08;
  --lh-snug:  1.3;
  --lh-read:  1.62;

  /* ---------- Spacing: 4px base ---------- */
  --sp-1: 0.25rem;  --sp-2: 0.5rem;   --sp-3: 0.75rem;
  --sp-4: 1rem;     --sp-5: 1.5rem;   --sp-6: 2rem;
  --sp-7: 3rem;     --sp-8: 4rem;     --sp-9: 6rem;

  /* ---------- Geometry: charts do not have rounded data ---------- */
  --r-none: 0;
  --r-sm:   2px;
  --r-md:   3px;
  --hair:   1px;

  /* ---------- Layout ---------- */
  --maxw:        1280px;
  --maxw-narrow: 68ch;
  --pad:         clamp(1.25rem, 4vw, 2.75rem);
  --gap-section: clamp(3.5rem, 7vw, 6.5rem);
}

/* The voice line, made mechanical. Use these two classes; do not hand-set families. */
.voice   { font-family: var(--ff-voice); }
.readout { font-family: var(--ff-data); font-variant-numeric: tabular-nums; letter-spacing: 0; }
```

### 3.1 Font loading (replaces the current triple-load)

The site currently loads its fonts **twice on every page**: an `@import` at `site/styles.css:9`
*and* a `<link>` in each page's head. The `@import` is the worse of the two — it serialises
behind the stylesheet before the browser can even start the font request. Delete the `@import`;
keep one `<link>` per page:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,300;0,400;0,600;1,400&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
```

### 3.2 Contrast notes for the implementing agent

Checked against `--ground: #0d141c`. Do not treat these as suggestions.

- `--ink`, `--ink-soft`, and all three `*-day` era colours: pass AA for body text.
- `--ink-mute` ≈ 5:1 — fine for labels **at 12px or larger**; do not use below that.
- `--ink-faint` **fails AA**. Decorative strokes and disabled states only. Never text a user
  must read.
- `--tension-rupturing` ≈ 4.5:1 — safe for strokes, fills, and large text; if it must carry a
  small text label, set the label in `--ink` and use the colour on an adjacent swatch.
- All `*-dawn` variants are deliberately dim — they encode "not yet fully ignited." Use them for
  **graphics only**, never for text.

---

## 4. Information architecture

The site's centre becomes the Atlas. Everything else is either a door to it, a legend for it, or
an archive behind it.

```
/               landing — thesis + door to the Atlas
/atlas/         ★ THE ATLAS (flagship; built elsewhere)
/legend/        How to read the Radiant   [NEW — see §5]
/cards/         corpus browser            (from /phase-1/cards/)
/graph/         how the graph works       (from /phase-2/graph/)
/log/           build log index           (phase-minus-1, phase-0, phase-1, restyled + labelled archive)
/inquiry/       legacy PoC — de-navved, bannered, retained at URL
```

**Masthead nav — four items, no more:** `Atlas · Legend · Cards · Log`.
`/graph/` is linked from `/legend/`, not from the masthead — it is depth, not a destination.

Rationale for the two promotions: `phase-2/graph/` and `phase-1/cards/` are the two pages the
Atlas will actually want to link into (a card detail view, an explanation of why time and space
are modelled the way they are). Leaving them addressed by phase number couples permanent content
to a build-plan vocabulary that is already superseded.

**`_redirects` additions:**

```
/phase-1/cards/*   /cards/:splat    301
/phase-2/graph/*   /graph/:splat    301
/phase-minus-1/*   /log/research/:splat   301
/phase-0/*         /log/schema/:splat     301
/phase-1/*         /log/cards/:splat      301
/phase-2           /log/                  301
/phase-3           /log/                  301
/phase-4           /log/                  301
/phase-5           /log/                  301
```

**On `inquiry/`:** do not delete it yet. Remove it from the masthead, add the banner in P0-3, and
leave it addressable — it is the only evidence the retrieval loop ever ran end to end. Delete it
(and `301` it to `/atlas/`) when Atlas **phase B** ships live heads, because that is the moment
its replacement genuinely exists. Deleting before then trades a stale artifact for a gap.

---

## 5. The one missing page: `/legend/` — "How to read the Radiant"

This is the content gap, and it is the same page twice over: the Atlas's legend **and** the
first-time visitor's orientation. A chart without a legend is decoration.

One page, six short blocks, in this order:

1. **The three eras** — MM / DM / LM, their spans, and the fact that all three run concurrently
   in 2026. Show the hue families.
2. **Dawn / Day / Dusk** — that each era runs its own lifecycle, and that on this chart *phase is
   brightness*. Show one era's three luminances side by side.
3. **What a machine card is** — a class, not an instance ("the joint-stock company," not "the
   VOC"). One real example.
4. **Solid vs dashed** — canon vs extrapolated; surveyed vs reported coastline. This is the
   single most important thing a reader must know before trusting anything on the LM lane.
5. **Tensions** — the four phases (latent → loading → rupturing → resolved) and the heat ramp.
6. **Who is speaking** — the trunk/heads distinction and the voice line: serif is a head talking,
   mono is the trunk citing. This is where the site states the honesty commitment plainly:
   *the trunk is a model, not a prophecy; the heads may prophesy and always name their sources.*

Reachable from a persistent `?` affordance in the Atlas chrome and from the landing hero's
secondary CTA. Keep it under 800 words — it is a key, not an essay.

The landing page must **not** absorb this. Landing is thesis and door; legend is manual. Merging
them produces a landing page nobody finishes and a legend nobody can find.

---

## 6. Prioritised punch list

### P0 — must land with the Atlas

---

#### P0-1 · Replace the landing hero with the Atlas door

Rewrites `site/index.html`'s `<header>` + `<section class="hero">`. The hero visual is a static
era-lane chart with the cursor at 2026 — it previews the Atlas's visual language, demonstrates
both encoding rules, and *proves the page's own thesis* (at 2026 the cursor crosses MM-dusk,
DM-day, and LM-dawn simultaneously).

When `site/atlas/` ships, swap this SVG for a real snapshot or a live embed. Until then it is
honest: it is the actual geometry, drawn to the actual scale.

```html
<header class="masthead">
  <div class="masthead__inner">
    <a class="masthead__home" href="/">
      <span class="masthead__mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
          <circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1"/>
          <circle cx="10" cy="10" r="4.5" stroke="currentColor" stroke-width="1" opacity="0.55"/>
          <circle cx="10" cy="10" r="1.5" fill="currentColor"/>
        </svg>
      </span>
      <span class="masthead__project">Prime Radiant</span>
    </a>
    <nav class="masthead__nav" aria-label="Site">
      <a href="/atlas/" class="masthead__nav--primary">Atlas</a>
      <a href="/legend/">Legend</a>
      <a href="/cards/">Cards</a>
      <a href="/log/">Log</a>
    </nav>
  </div>
</header>

<main id="main">
  <section class="hero">
    <div class="container">
      <p class="eyebrow">A chart of civilizational machines · 1200–2400</p>
      <h1 class="hero__title voice">A navigational chart for time.</h1>

      <p class="hero__lede voice">
        Prime Radiant charts the machines civilization runs on — the joint-stock company,
        the nation-state, the cloud platform — across three overlapping eras. Scrub the
        years and watch them ignite, couple, load with tension, and decay.
      </p>

      <figure class="hero__chart">
        <svg viewBox="0 0 1200 268" role="img"
             aria-label="Three era lanes from 1200 to 2400. In 2026 the Modernity Machine is in
                         Dusk, the Divergence Machine is in Day, and the Liveness Machine is in
                         Dawn — all three are active at once.">
          <!-- century graticule -->
          <g stroke="var(--graticule-major)" stroke-width="1">
            <line x1="0"    y1="26" x2="0"    y2="230"/>
            <line x1="100"  y1="26" x2="100"  y2="230"/>
            <line x1="200"  y1="26" x2="200"  y2="230"/>
            <line x1="300"  y1="26" x2="300"  y2="230"/>
            <line x1="400"  y1="26" x2="400"  y2="230"/>
            <line x1="500"  y1="26" x2="500"  y2="230"/>
            <line x1="600"  y1="26" x2="600"  y2="230"/>
            <line x1="700"  y1="26" x2="700"  y2="230"/>
            <line x1="800"  y1="26" x2="800"  y2="230"/>
            <line x1="900"  y1="26" x2="900"  y2="230"/>
            <line x1="1000" y1="26" x2="1000" y2="230"/>
            <line x1="1100" y1="26" x2="1100" y2="230"/>
            <line x1="1200" y1="26" x2="1200" y2="230"/>
          </g>

          <!-- MM · 1200–2150 · plum · currently Dusk -->
          <rect x="0"   y="58"  width="300" height="22" fill="var(--mm-dawn)"/>
          <rect x="300" y="58"  width="500" height="22" fill="var(--mm-day)"/>
          <rect x="800" y="58"  width="150" height="22" fill="var(--mm-dusk)"/>

          <!-- DM · 1650–2400 · cyan · currently Day -->
          <rect x="450" y="128" width="365" height="22" fill="var(--dm-dawn)"/>
          <rect x="815" y="128" width="235" height="22" fill="var(--dm-day)"/>
          <rect x="1050" y="128" width="150" height="22" fill="var(--dm-dusk)"/>

          <!-- LM · 2000–2300 · verdigris · currently Dawn · EXTRAPOLATED → dashed -->
          <g opacity="var(--opacity-extrap)">
            <rect x="800" y="198" width="150" height="22" fill="var(--lm-dawn)"/>
            <rect x="950" y="198" width="130" height="22" fill="var(--lm-day)"/>
            <rect x="1080" y="198" width="20"  height="22" fill="var(--lm-dusk)"/>
          </g>
          <rect x="800" y="198" width="300" height="22" fill="none"
                stroke="var(--lm)" stroke-width="1" stroke-dasharray="4 3"/>

          <!-- lane labels -->
          <g font-family="var(--ff-ui)" font-size="12" font-weight="500">
            <text x="0" y="48"  fill="var(--mm)">MODERNITY</text>
            <text x="450" y="118" fill="var(--dm)">DIVERGENCE</text>
            <text x="800" y="188" fill="var(--lm)">LIVENESS</text>
          </g>

          <!-- year cursor at 2026 → x = 826 -->
          <line x1="826" y1="20" x2="826" y2="238" stroke="var(--signal)" stroke-width="1"/>
          <circle cx="826" cy="69"  r="4" fill="var(--signal)"/>
          <circle cx="826" cy="139" r="4" fill="var(--signal)"/>
          <circle cx="826" cy="209" r="4" fill="var(--signal)"/>
          <text x="832" y="17" font-family="var(--ff-data)" font-size="13"
                fill="var(--signal)">2026</text>

          <!-- scale -->
          <g font-family="var(--ff-data)" font-size="11" fill="var(--ink-mute)">
            <text x="0" y="258">1200</text>
            <text x="1200" y="258" text-anchor="end">2400</text>
          </g>
        </svg>
        <figcaption class="hero__chart-cap">
          At the cursor: Modernity in Dusk, Divergence in Day, Liveness in Dawn.
          Three machines, one moment. Dashed lanes are extrapolated, not surveyed.
        </figcaption>
      </figure>

      <p class="hero__cta">
        <a class="btn btn--primary" href="/atlas/">Open the Atlas</a>
        <a class="btn btn--ghost" href="/legend/">How to read it</a>
      </p>

      <p class="hero__thesis voice">
        The chart is a model, not a prophecy — deterministic, citable, revisable. What reads
        from it may speak: a query head that explains, a prediction head that forecasts within
        tolerances, a prophecy head, a story head. Determinism below the line, voice above it.
      </p>

      <dl class="readout-strip readout">
        <div><dt>Cards charted</dt><dd>255 / 500</dd></div>
        <div><dt>Span</dt><dd>1200–2400</dd></div>
        <div><dt>Eras</dt><dd>MM · DM · LM</dd></div>
        <div><dt>Trunk</dt><dd>built</dd></div>
        <div><dt>Heads</dt><dd>in progress</dd></div>
      </dl>
    </div>
  </section>
```

Supporting CSS (append to `site/styles.css`; all selectors are single-class, no specificity
collisions with the existing `.section` / `.container` rules):

```css
body {
  margin: 0;
  background: var(--ground-abyss);
  color: var(--ink);
  font-family: var(--ff-ui);
  font-size: var(--fs-base);
  line-height: var(--lh-read);
  -webkit-font-smoothing: antialiased;
}

.eyebrow {
  font-family: var(--ff-ui);
  font-size: var(--fs-tiny);
  font-weight: 500;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ink-mute);
  margin: 0 0 var(--sp-5);
}

.hero { padding: var(--sp-9) 0 var(--sp-8); background: var(--ground); }

.hero__title {
  font-size: var(--fs-h1);
  font-weight: 300;
  line-height: var(--lh-tight);
  letter-spacing: -0.02em;
  margin: 0 0 var(--sp-5);
  max-width: 16ch;
  text-wrap: balance;
}

.hero__lede {
  font-size: var(--fs-lede);
  line-height: 1.5;
  color: var(--ink-soft);
  max-width: 46ch;
  margin: 0 0 var(--sp-7);
}

.hero__chart {
  margin: 0 0 var(--sp-6);
  padding: var(--sp-5);
  background: var(--ground-raised);
  border: var(--hair) solid var(--rule);
  border-radius: var(--r-sm);
  overflow-x: auto;
}
.hero__chart svg { width: 100%; min-width: 640px; height: auto; display: block; }
.hero__chart-cap {
  font-family: var(--ff-ui);
  font-size: var(--fs-tiny);
  color: var(--ink-mute);
  margin-top: var(--sp-4);
  max-width: 62ch;
}

.hero__cta { display: flex; flex-wrap: wrap; gap: var(--sp-3); margin: 0 0 var(--sp-7); }

.btn {
  display: inline-block;
  font-family: var(--ff-ui);
  font-size: var(--fs-base);
  font-weight: 500;
  letter-spacing: 0.01em;
  padding: 0.6rem 1.15rem;
  border-radius: var(--r-sm);
  border: var(--hair) solid transparent;
  text-decoration: none;
  transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease;
}
.btn--primary { background: var(--signal); color: var(--on-signal); border-color: var(--signal); }
.btn--primary:hover, .btn--primary:focus-visible { background: var(--signal-dim); border-color: var(--signal-dim); }
.btn--ghost { color: var(--ink); border-color: var(--rule-strong); background: transparent; }
.btn--ghost:hover, .btn--ghost:focus-visible { border-color: var(--ink-soft); color: var(--ink); }

.hero__thesis {
  font-size: var(--fs-read);
  line-height: var(--lh-read);
  color: var(--ink-soft);
  max-width: 62ch;
  margin: 0 0 var(--sp-7);
  padding-left: var(--sp-5);
  border-left: var(--hair) solid var(--rule-strong);
}

.readout-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  gap: var(--sp-4) var(--sp-6);
  margin: 0;
  padding-top: var(--sp-5);
  border-top: var(--hair) solid var(--rule);
}
.readout-strip > div { margin: 0; }
.readout-strip dt {
  font-family: var(--ff-ui);
  font-size: var(--fs-micro);
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--ink-mute);
  margin-bottom: var(--sp-1);
}
.readout-strip dd { margin: 0; font-size: var(--fs-read); color: var(--ink); }

.masthead {
  position: sticky; top: 0; z-index: 50;
  background: rgba(9, 15, 22, 0.88);
  backdrop-filter: saturate(130%) blur(10px);
  -webkit-backdrop-filter: saturate(130%) blur(10px);
  border-bottom: var(--hair) solid var(--rule);
}
.masthead__inner {
  display: flex; align-items: center; gap: var(--sp-3);
  max-width: var(--maxw); margin: 0 auto; padding: var(--sp-3) var(--pad);
}
.masthead__home { display: inline-flex; align-items: center; gap: var(--sp-3); text-decoration: none; color: var(--ink); }
.masthead__mark { color: var(--dm); display: flex; }
.masthead__project { font-family: var(--ff-ui); font-size: var(--fs-small); font-weight: 600; letter-spacing: 0.02em; }
.masthead__nav {
  margin-left: auto; display: flex; gap: var(--sp-5);
  font-family: var(--ff-ui); font-size: var(--fs-small);
  letter-spacing: 0.06em; text-transform: uppercase;
}
.masthead__nav a { color: var(--ink-mute); text-decoration: none; padding: var(--sp-1) 0; border-bottom: var(--hair) solid transparent; }
.masthead__nav a:hover, .masthead__nav a:focus-visible { color: var(--ink); border-bottom-color: var(--ink-soft); }
.masthead__nav .masthead__nav--primary { color: var(--ink); border-bottom-color: var(--dm); }
.masthead__nav .masthead__nav--primary:hover,
.masthead__nav .masthead__nav--primary:focus-visible { color: var(--dm-day); border-bottom-color: var(--dm-day); }

:focus-visible { outline: 2px solid var(--signal); outline-offset: 3px; border-radius: var(--r-sm); }

@media (max-width: 780px) {
  .masthead__nav { gap: var(--sp-4); }
  .masthead__nav a:not(.masthead__nav--primary) { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; animation: none !important; }
}
```

> Note the mobile rule: the existing site hides the **entire** nav under 780px, which on the new
> IA would hide the Atlas link — the one thing the site exists to reach. The rule above keeps the
> primary Atlas link visible and drops only the secondary items.

---

#### P0-2 · Adopt the token block; delete the duplicate

1. Replace `site/styles.css` `:root` (lines 12–64) with §3's block.
2. Delete the `@import` at `site/styles.css:9`; add the `<link>` from §3.1 to every page head.
3. Delete the `:root` block from `site/phase-minus-1/styles.css` (lines ~8–45) and the header
   comment claiming that file "keeps its own styles.css unchanged." Add
   `<link rel="stylesheet" href="../styles.css">` **before** its own stylesheet, matching the
   pattern `site/inquiry/index.html` already uses correctly.
4. Sweep the component rules in `site/styles.css` for values the old palette assumed:
   `.masthead` `rgba(247,243,234,…)`, `.era-badge` `color:#fff`, `.era__mark` `color:#fff`,
   `.schema-table tbody tr:nth-child(odd)` `rgba(255,255,255,0.18)`, and the `@media print`
   block. Each needs the dark equivalent — badge text becomes `var(--on-signal)`, the zebra
   stripe becomes `rgba(255,255,255,0.03)`.
5. `site/inquiry/styles.css`: two hardcoded `#b03425` (lines 44 and 332) → `var(--tension-rupturing)`.
   These are the only stray literals outside the two `:root` blocks — everything else in `site/`
   already goes through tokens, which is why this migration is a token swap and not a rewrite.

Do this in one commit. A half-migrated palette is worse than either end state.

---

#### P0-3 · Stop advertising a dead backend

The masthead currently makes **Inquiry** the primary CTA, styled as the one boxed button on the
page, pointing at a UI whose backend is out of credits. It also tells visitors the system reasons
with `gpt-4o-mini` — which contradicts the project's own model-agnosticism invariant and its
actual Gemma-via-CF-Workers-AI stack.

1. Remove `Inquiry` from the masthead (done by P0-1's nav).
2. Insert at the top of `<main>` in `site/inquiry/index.html`:

```html
<div class="notice notice--retired" role="status">
  <p class="notice__title">This proof of concept is retired.</p>
  <p class="notice__body voice">
    The retrieval server behind this page is switched off. It is kept as a record of the first
    end-to-end run of the reasoning loop, in early 2026. Its replacement is the
    <a href="/atlas/">Atlas</a> — the same corpus, walkable.
  </p>
</div>
```

```css
.notice {
  max-width: var(--maxw); margin: var(--sp-5) auto; padding: var(--sp-4) var(--sp-5);
  border: var(--hair) solid var(--rule-strong); border-left: 3px solid var(--tension-loading);
  border-radius: var(--r-sm); background: var(--ground-raised);
}
.notice__title { font-family: var(--ff-ui); font-size: var(--fs-base); font-weight: 600; margin: 0 0 var(--sp-2); color: var(--ink); }
.notice__body  { font-size: var(--fs-read); line-height: var(--lh-read); color: var(--ink-soft); margin: 0; max-width: 62ch; }
```

3. Delete the `gpt-4o-mini` sentence from the inquiry lede regardless — it is wrong about the
   project as it now stands.
4. Disable the query form's submit control so the page cannot produce a spinner that never ends.

---

#### P0-4 · Archive the four stub phase pages; ship `/legend/`

Archiving `phase-2` … `phase-5` is P0 and not cosmetic: three of them are badged **"not started"**
for work that is built and tested, and `phase-4` advertises a technique the plan explicitly
retired. Add the `_redirects` from §4, build `/log/` as a plain index of the three real build-log
pages, and write `/legend/` to the six-block outline in §5.

---

### P1 — soon after

- **P1-1 · Promote `/cards/` and `/graph/`.** Move the files, add redirects, restyle to the dark
  tokens. `/cards/` also needs its count corrected and the era filter chips restyled (`.chip.active`
  currently inverts to `var(--ink)` on `var(--bg)` — on dark it should fill with the era hue and
  set text to `var(--on-signal)`).
- **P1-2 · Retire the API functions and rotate the key.** Delete `site/functions/api/*.js` once
  the Atlas serves static exports, and **remove the `OPENAI_API_KEY` binding from the CF Pages
  project**. Three deployed endpoints (`agent.js`, `embed.js`, `llm.js`) will read that secret for
  as long as it exists, whatever the site links to.
- **P1-3 · Unify the footer.** Three competing patterns exist today (`.page-footer`, `.footer`,
  `.poc-footer`). Keep `.page-footer`, delete the others, and set its content in `.readout` mono
  with live-accurate figures.
- **P1-4 · Restyle the card detail template** to the dark tokens, and apply Rule 2 there: a card's
  `EXTRAP` badge and any extrapolated coupling row render dashed-bordered at `--opacity-extrap`,
  so provenance reads identically on the chart and on the page.
- **P1-5 · Replace the landing page's architecture SVG.** It documents a superseded pipeline. The
  replacement is a trunk-and-heads diagram: the trunk as a solid horizontal band, the four heads
  branching above it, with the voice line drawn literally — everything below in mono, everything
  above in serif.
- **P1-6 · Add the Tensions layer to the landing page.** Tensions are the most distinctive thing
  the corpus now contains and appear nowhere on the public site. One section, the four-phase heat
  ramp, one real example from a card.

### P2 — nice

- **P2-1 · Self-host and subset the three families.** Removes two `preconnect`s and the
  third-party dependency; Spectral and both Plex faces are OFL.
- **P2-2 · Era-lane favicon and OG image** drawn from the P0-1 hero SVG, so a shared link looks
  like the chart.
- **P2-3 · A single ambient motion moment on the landing hero:** the year cursor drifts 1900→2026
  once on load, over ~1.2s, then stops. One orchestrated moment, not scattered effects; wrapped in
  `prefers-reduced-motion`. If it does not feel inevitable, cut it — the chart is strong static.
- **P2-4 · Print stylesheet for the dark theme** — the existing `@media print` block assumes light
  and will now be actively useful, since a chart people want on paper is a real use case.

---

## 7. What is worth preserving deliberately

The current site is stale and templated, but it is not careless. These things should survive the
restyle, and an implementing agent should be told not to "improve" them away:

1. **The accessibility floor.** Skip link, `:focus-visible` with offset, `prefers-reduced-motion`,
   a print stylesheet, real `<dl>` / `<table>` / `<figcaption>` semantics. This is better than
   most shipped sites and cost someone deliberate effort. Carry every piece forward.
2. **2–3px radii, never pills.** The restraint is already correct for an instrument. Keep it, and
   keep data marks at `--r-none`.
3. **Era colour as a stable identity system.** MM/DM/LM already have consistent hue identities
   across ~255 card pages. §3 **lifts them into the dark palette without changing their hue
   families** precisely so that existing content still reads as the same eras. Do not re-assign.
4. **`site/phase-minus-1/index.html` and `site/phase-2/graph/index.html`.** The two genuinely
   substantial pages, with original hand-authored SVG. Restyle them; do not rewrite them, and do
   not let the archive framing bury them.
5. **The class vocabulary in `styles.css`.** `.machine-card__*`, `.coupling-list`, `.sv-grid`,
   `.snapshot--dawn/day/dusk` are well-named and already map onto real schema objects. The token
   swap should leave every selector standing.
6. **The warm ink.** `--ink: #e8e4da` is deliberately warm rather than `#fff` — it keeps the paper
   memory of the old site so the dark version reads as an aged chart rather than a terminal. This
   is the one thread of visual continuity worth having.
7. **`_redirects` hygiene.** Someone already renamed `/poc/` → `/inquiry/` with proper 301s
   instead of breaking links. Keep that habit; §4's route changes need the same care.

---

## 8. Coherence check against the Atlas

Where this document and `site/atlas/` must agree, and the resolution rule if they do not:

| Surface | Rule |
|---|---|
| Token names + values | **The Atlas / `ATLAS_DATA_CONTRACT.md` wins.** I could not read either. If the Atlas already ships a `:root`, §3 should be reconciled to it, not the reverse. |
| Era hue families | Must be identical across landing, legend, cards, and Atlas — this is identity, not decoration. |
| Phase encoding | Rule 1 (phase = luminance) only pays off if the Atlas's time-scrub actually renders it. If the Atlas encodes phase some other way, the legend and landing must follow the Atlas. |
| Provenance | Rule 2 (canon solid / extrap dashed) must hold on the chart **and** on card pages, or it teaches a reading that breaks on the second click. |
| Voice line | Serif = head, mono = trunk. If the Atlas renders head output, it should honour this; it is the only device that makes the trunk/heads distinction visible rather than merely stated. |
| Nav | The Atlas needs a route back to `/legend/` and `/cards/`, and the landing masthead needs `/atlas/` as primary. Coordinate before either ships. |
