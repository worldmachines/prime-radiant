# Trunk & Heads — master plan (2026-07-18)

Authoritative plan for the project's expanded scope, agreed with the user 2026-07-17/18. It
supersedes the "three interaction modes" framing in `MVP_PLAN.md` and `docs/CARD_TO_KG.md` §13,
and adds six new workstreams. It does **not** supersede the trunk build plan (Tiers 1–4,
Phases 0–5) — those become the trunk's completion path inside this larger frame.

Read together with: `docs/HANDOFF_<latest>.md` (session state), `CLAUDE.md` (conventions),
`phase-4-TODO-reasoning/prompts/opus-prophecy-judge.md` + `prophecy-composer.md` (new prompts).

---

## 1. What changed, and the decisions that fix it

The user's goal statement (2026-07-17): *"build a rich set of tools agents can use to get
deterministic answers to varied queries and then be able to synthesize a clean model to be used
for any application — prediction, prophecy, or a more artistic output like a Calvino story —
like how deep-learning models have an embedding onto which the last layer is added."*

Prophecy here is Rao's sense (excerpt on file in the 2026-07-17 analysis): judged by
**pattern-matching, not falsification**; biggest failure = failing to anticipate what will be
*interesting* (the Jetsons test); prophecy has non-sequitur license; and the division of labor is
**"prediction is good for potentials, prophecy is better for kinetics"** — the corpus predicts
compounding prime-mover potentials; prophecy speculates their cash-outs.

### Decision log (user, 2026-07-17/18 — all resolved)

| # | Decision | Consequence |
|---|---|---|
| A | Trunk-and-heads is an **addition** to `Prime Radiant.md`, not a reversal | "Model, not prophecy" stays true *of the trunk*; prophecy is one head |
| B | All cards (existing 255 + future) get a **"Tensions" heading** in `description` | Batch-augment existing cards; authoring prompts updated; **no schema unpin** (typed field may be promoted later) |
| C | **Gemma stays** as the reasoning model for now | Trunk API is built model-agnostic (adapter seam); deployment models revisited later |
| D | Story mode **in scope**, as a head | Narrator succession doubles as the register menu (G) |
| E | Autoresearch nodes implemented as **tournament/eval infrastructure** | Not the original prediction-only shape; one harness, per-head rubrics |
| F | **JEPA retired** | Tier-0 kNN baseline stays as a yardstick artifact; no further investment; `docs/JEPA_APPROACH.md` is historical |
| G | Prophecy composer takes a **`register` parameter** | Menu: Seldon, Delphic, Visionary/Rao, Quatrain, McLuhan, Toffler |
| — | All six "groundbreaking" workstreams (WS1–WS6 below) adopted | This document is their implementation plan |

---

## 2. Architecture: the trunk and the heads

```
                     ═══════════════════ THE TRUNK ═══════════════════
 cards (YAML) → KG (DuckDB) → embeddings (5 channels) → 17 tools → corpus digest
              + potentials & tension ledger (WS1)  + salience series (WS2)
   invariants: DETERMINISTIC · CITABLE · VERSIONED · revisable ("model, not prophecy")
                     ═════════════════════╤═══════════════════════════
                                          │  trunk API: ask(question, head, …)
        ┌──────────────┬──────────────────┼──────────────────┬─────────────────┐
   QUERY head     PREDICTION head    PROPHECY head       STORY head      (future heads)
   explain from   existing Opus      composer+judge,     Calvino layer,
   the KG, cited  rubric + holdout   6 registers (G)     narrator = register
        └──────────────┴──────────────────┴──────────────────┴─────────────────┘
                 every head = a thin layer: prompt + judge rubric + eval harness
```

**Trunk invariants (load-bearing, test them):**

1. **Determinism** — the 17 tools and every KG query return identical results for identical DB
   state. Generative synthesis lives *only* in heads. (Seed the temporal walks; they already use
   fixed seeds — add a regression test asserting tool-level determinism.)
2. **Citability** — every head output must be traceable to cards/edges via `cite_*` records.
3. **Versioning** — DB + digest artifacts carry the corpus manifest hash; ledger entries pin it.
4. **Model-agnosticism** — the reasoning loop speaks the OpenAI Chat Completions wire format
   through an adapter (`reasoning/adapter.py`); Gemma is the current default (decision C), and
   swapping models must never require touching trunk or head logic.

---

## 3. Workstreams, dependencies, phasing

| WS | Name | Depends on | Phase |
|---|---|---|---|
| WS0 | Trunk API (runnable entrypoint + corpus digest) | nothing (primitives all exist) | I |
| WS-C | Cards: tension headings + finish 255→500 | authoring-prompt update | I (parallel) |
| WS1 | Potentials & Tension Ledger | WS-C headings (partial ok) | II |
| WS2 | Salience Observatory + SalienceBench | card alias lists (exist) | II (parallel with WS1) |
| WS5 | Prophecy head (composer + judge + tournament) | WS0, WS1; WS2 for scoring | III |
| WS3 | Divergence Ledger | registration: nothing; review pass: WS2 | III (register early!) |
| WS6 | Panels of priors / branch maps | WS0 | III–IV |
| WS4 | Walkable Radiant (Atlas) | WS0 exports; heads for phase B | IV |
| WS-S | Story head | WS0; register menu | IV |
| WS7 | Ontological paths (neurosymbolic context guidance, §16) | WS0 seam; WS1 anchors | II–III |

Phase I is the gate for everything: **build WS0 before any head work**. WS1+WS2 are independent
of each other and parallelizable. WS3 *registration* (sealing P1–P5) should happen the moment the
first prophecies/predictions exist — don't wait for the review machinery.

---

## 4. WS0 — Trunk API

**Goal:** the missing runnable entrypoint (handoff critical-path item #5), built model-agnostic.

- `src/prime_radiant/trunk/api.py` — `ask(question, head="query", register=None, pivot_year=None,
  hearer=None, panel=None) -> HeadResult`. Assembles: system prompt (per head) + corpus digest +
  tool schemas; drives the multi-turn tool loop via the adapter; returns text + trace path +
  cited card ids + structured sidecar.
- `src/prime_radiant/reasoning/adapter.py` — protocol class wrapping today's
  `cf_workers.chat_with_tools` (Gemma via CF Workers AI). One implementation now; the seam is the
  deliverable. Config in `conf/base/parameters.yml` (`reasoning.provider`, `reasoning.model`).
- `src/prime_radiant/trunk/digest.py` — per-card 1–2 KB digest (id, era/phase, one-line function,
  key couplings, active window, top tensions once WS-C lands). New Kedro node appended to the
  embeddings pipeline; artifact `data/08_reporting/corpus_digest.md` + JSONL. The digest travels
  in-context; `fetch_card_payload` remains the deep-dive tool.
- CLI: `uv run python -m prime_radiant ask "…" --head query` (extend `__main__.py`).
- Determinism regression test: run each `query_*` tool twice against a fixed DB, assert equality.

**Done when:** a query-head question runs end-to-end from CLI, produces a cited answer + trace
JSONL, and the determinism test passes.

## 5. WS-C — Cards: tension headings (decision B) + corpus completion

**Format spec** (goes in the authoring guide; the WS1 miner parses it leniently):

```markdown
## Tensions
- kind: zombie_load_bearing | telos_flow_contradiction | coupling_divergence |
        legitimacy_debt | heretic_incubation
  counterparty: <card_id, or free text if the counterparty has no card yet>
  claim: <one sentence stating the contradiction>
  rupture_signal: <observable that would indicate the tension loading or resolving>
  phase: latent | loading | rupturing | resolved
```

- **Augment existing 255**: `scripts/augment_tensions.py` — for each card, a model call reads the
  full card and emits the Tensions section appended to `description`; batch-tier processing;
  round-trip validate (schema untouched — description is free prose); re-run
  `bootstrap_aliases.py` + ingest afterward. Spot-check 10 random cards manually.
- **Future cards**: add the Tensions requirement + format to
  `phase-1-TODO-cards/prompts/card-authoring-guide.md` and the meta-supervisor prompt **before
  resuming session 3.o**, so the remaining ~245 cards are born with headings.
- Corpus completion continues per the existing plan (12–25 sessions, close gate at ~500).

**Done when:** all cards carry a parseable Tensions section and the Phase-1 close gate passes.

## 6. WS1 — Potentials & Tension Ledger

**Goal:** the two derived corpora prophecy feeds on. New Kedro pipeline `ledger`.

- `src/prime_radiant/ledger/prime_movers.py` — sweep the 51-name state-variable registry across
  all `phase_snapshots`; fit per-variable-per-machine trajectories; classify
  `compounding | linear | saturating | decaying`; estimate limits where stated in cards. Output
  DuckDB table `prime_movers(var, machine_ids, trajectory_class, doubling_estimate,
  limit_estimate, confidence, sources)`. (This is the "memory bandwidth" scan — Moore's-law-shaped
  variables are the prophecy launch pads.)
- `src/prime_radiant/ledger/tensions.py` — parse `## Tensions` headings from all cards into table
  `tensions(id, machines[], kind, claim, rupture_signal, phase, source_card)`; then a model pass
  over *coupled card pairs without headings* proposes additional candidates (marked
  `provenance=mined`, reviewed like proposals).
- `src/prime_radiant/ledger/briefs.py` — join prime movers × tensions × era context into standing
  **prophecy briefs**: `briefs(id, prime_movers[], tensions[], era_phase, horizon_options,
  question)` where `question` is Rao's closing move: "what proper prophecies are suggested by
  this trend?"
- Optional (defer until needed): a 5th embedding channel over tension/brief text for
  `retrieve_similar` on the ledger.

**Done when:** `uv run kedro run --pipeline=ledger` populates all three tables at current corpus,
and ≥1 brief per era exists.

## 7. WS2 — Salience Observatory + SalienceBench

**Goal:** make "what people care about" measurable, so the prophecy judge's top dimension is
empirical, the Divergence Ledger can detect *rendered irrelevant*, and the hindcast tournaments
have ground truth.

- **Term lists**: derive per-card concept terms from the existing alias maps + a model-expansion
  pass (synonyms, historical spellings). `salience/terms.py`.
- **Harvesters** (`src/prime_radiant/salience/`): Google Books ngrams (public dumps, per-decade
  frequencies, longest coverage), Wikipedia pageviews API + article creation/edit dates
  (post-2001 salience), and one news-corpus source (GDELT or Chronicling America for the
  historical end). Each is a cached Kedro node; normalize per-source, then compose per-concept
  per-decade **salience vectors** → table `salience_series(concept, decade, source, value,
  normalized)` + parquet.
- **SalienceBench v0** (`benchmarks/saliencebench/`): task = given a cutoff year Y and the
  concept vocabulary known at Y, predict the salience distribution at Y+N (rank + rise/fall/flat
  + free-slot nominations for concepts that don't exist yet, scored by post-hoc matching).
  Baselines: persistence, linear extrapolation, off-the-shelf LLM. Instances: 1963→2026,
  1945→2000, 1995→2025. This is a publishable artifact — keep it self-contained.

**Done when:** salience series exist for ≥80% of card concepts, and SalienceBench scores the
three baseline runs.

## 8. WS3 — Divergence Ledger

**Goal:** the Second Foundation function — a public, timestamped record of every registered
output and its fate, with three verdicts: **RIGHT / WRONG / RENDERED_IRRELEVANT** (+ PENDING).
Rao's failure mode, made first-class.

- **Register** (`src/prime_radiant/divergence/register.py`): seal any head output — content hash,
  timestamp, corpus manifest hash, tolerance bands, resolution criteria, review date. Append-only
  `data/ledger/registry.jsonl`, committed to git (the commit is the tamper-evidence anchor).
  **Register P1–P5 and the first prophecy slate immediately — registration has no dependencies.**
- **Review** (`divergence/review.py`): periodic pass (quarterly) — for each due entry, pull
  current state (intake below), compare against bands → verdict. *Irrelevance test*: the
  question's salience series (WS2) collapsed below threshold → RENDERED_IRRELEVANT regardless of
  correctness. Verdicts append to `data/ledger/verdicts.jsonl`; misses feed card revisions
  through the existing proposal lifecycle (human-gated).
- **Intake**: lightweight currency updater for DM/LM cards (curated sources → state-var updates
  as proposals, never auto-merged). Start manual; automate later.

**Done when:** P1–P5 are sealed with review dates, and one dry-run review pass produces verdicts
on synthetic entries.

## 9. WS4 — Walkable Radiant (the Atlas)

**Goal:** the interface `Prime Radiant.md` already specifies — "not a display but an environment."
This **redefines the website-reconnect task** (old critical-path step 7): the site comes back as
the Atlas, not a card browser.

- **Phase A (static)**: DuckDB → JSON export (cards, couplings, snapshots, tensions, salience
  series); time-scrub UI 1200→2400 on the existing CF Pages site (`site/`): era lanes, machines
  igniting/decaying, tension edges colored by phase, coupling flows between eras.
- **Phase B (live heads)**: a CF Worker endpoint wrapping the trunk API; click any (year, place,
  machine) → head actions in situ: *explain this / predict from here / prophesy from here (pick
  register) / tell this city's story*. Calvino stories render as location pins.
- **Phase C**: branch-map rendering (WS6) — forking paths where panels diverge; Ledger overlay
  (registered prophecies pinned to their horizon years, verdicts colored).

**Done when (A):** the atlas scrubs the full corpus in a browser from static exports.

## 10. WS5 — Prophecy head

**Goal:** composer + judge + tournament + Almanac. Prompts live beside the prediction judge:

- **Composer** — `phase-4-TODO-reasoning/prompts/prophecy-composer.md`. Input: a WS1 brief +
  `register` + horizon + optional hearer. Registers (decision G): **Seldon** (probability flows,
  crisis points, actuarial calm), **Delphic** (second-person conditional mirror), **Visionary/Rao**
  (salience non sequiturs, negative prophecies, category-succession), **Quatrain**
  (Nostradamus-allegorical compression), **McLuhan** (aphoristic probes), **Toffler** (wave
  analysis). Output: prophecy text + structured sidecar (cited prime movers + tensions, tolerance
  bands, reflexivity self-assessment: self-fulfilling / self-defeating / tidal — and for whom).
- **Judge** — `phase-4-TODO-reasoning/prompts/opus-prophecy-judge.md` (v0.1, drafted 2026-07-18).
  Dimensions: `salience_anticipation` .30 (Jetsons test), `ontological_reach` .20 (memex test),
  `potential_grounding` .20 (Moore's-law test — the anti-horoscope floor), `resonance` .15,
  `era_invariance` .08 (Seldon test), `address_reflexivity` .07. Hard-fails include
  *Jetsons-fail*, *horoscope-generic* (swapped-era/hearer discrimination test — the shuffled-pair
  trick generalized), *event-cosplay*, *unmoored* (no cited ledger potential). Wrongness is
  deliberately **not** a hard-fail. Register-conditioned weight tweaks are in the rubric.
- **Tournament** (decision E — this is what the 6 stubbed autoresearch nodes become): generalize
  `select_holdout → render → run → expand → score → rank` into a per-head eval harness driven by
  a head config (prediction head uses `opus-prediction-judge.md`; prophecy head uses the new
  rubric + WS2 scoring). Prophecy output is a **slate, not a consensus** — top-k kept
  unsynthesized. Hindcast instances: **1963→2026** (anti-Jetsons), **1945→2000** (memex),
  **1995→2025** (vs Rao's essays as reference-class great prophecy), **Venice 1500→1600** (the
  retired spike resurrected; the old 5-item scorecard becomes the era-invariance check). All
  scored against the target year's salience landscape (WS2), not just its event record.
- **Almanac**: annual artifact `almanac/<year>/` — sealed slate across registers and horizons
  (hashes via WS3), each edition opens by grading its predecessor. First edition after the first
  tournament pass.

**Done when:** one full tournament runs on a hindcast instance and the judge's calibration
protocol (in the rubric) is executed.

## 11. WS6 — Panels of priors / branch maps

- Lens prompts (`phase-4-TODO-reasoning/prompts/lenses/`): Marxist, Hayekian, Latourian, Rao-ist,
  Braudelian (extendable). Any head accepts `panel=[lenses]`; the harness runs the head once per
  lens, then a divergence-extraction pass clusters outputs into `branches(question, branch[],
  lens_support[], divergence_points[])`.
- Divergence is the signal, per the PRD: "the points where the future genuinely branches."
  Branch maps feed the Atlas (WS4 phase C) and diversify tournament judging panels.

## 12. WS-S — Story head (decision D)

Per the PRD design (`2026-04-27.md` §193–246): input `(era, year, place, POV)` → constraint
pack from `cards_active_at` + tensions + snapshots → composition in the era's narrator voice
(Wanderer → Chronicler → Historian → Documentarian → Cartographer). The narrator menu and the
prophecy register menu are the same machinery — a story is a prophecy in narrative register,
subject to the same citability invariant (constraints logged, tensions named). Style references
per PRD: Sebald, Galeano, Tsing, Le Guin, Chiang.

---

## 13. Explicitly retired / do-not-do

- **JEPA** (decision F): retired. Keep `jepa/baseline.py` + the Tier-0 report as the yardstick;
  `docs/JEPA_APPROACH.md` and `docs/jepa_reading_notes/` are historical. No new representation
  learning without a fresh user decision.
- **Prompt-variant mutation search** (the original autoresearch `rank_variants` intent): dropped
  in favor of output tournaments (decision E).
- **Corpus scale-up beyond 500 before WS0–WS2 exist**: card count improves the trunk linearly;
  the workstreams change what the project is. Finish 500, then stop and build.
- **Model migration now** (decision C): Gemma stays; revisit at deployment. Keep the adapter seam
  honest — no head or trunk logic may hardcode a provider.
- Story mode is **no longer** an open scope question (old handoffs said "don't build without
  asking") — decision D resolves it in scope, as a head.

## 14. Open questions (user-owned, none blocking Phase I)

1. Inherited from 2026-07-06: prediction-rubric §9 sign-off; Q7 validator strictness; Q5/Q6
   Fed-1913 lineage gap (the 1 xfailed test).
2. WS2 source licensing check before SalienceBench is published externally.
3. Almanac cadence + venue (repo-only vs public site).
4. Whether the Tensions heading gets promoted to a typed schema field after the miner has run
   (revisit at Phase-1 close gate with real parse-failure data).
5. **(2026-08-08)** The armed-fraction publication threshold (§15.2 — what fraction of a
   prophecy's trigger set must hold before it is sealed in the Divergence Ledger; strawman 0.8).
6. **(2026-08-08)** Whether the prophecy judge gains a `conditionality_precision` dimension in
   rubric v0.2 (§15.3 — "precise enough to be precisely wrong").

---

## 15. Conditional prophecy, windows of leverage, the Atlas turn (2026-08-08 addendum)

Source: user's discussion notes (Florian, Andre, Venkatesh), brought in 2026-08-08. These
refine — do not replace — the prophecy head's design. Five ideas, each with a concrete
consequence for a workstream.

### 15.1 The window model (bounded perturbation)

A system normally **absorbs, resists, or attenuates** an intervention. A bounded perturbation
temporarily changes constraints, couplings, sensitivities, or accessible pathways so that a
specific intervention becomes *temporarily more effective*. The operator's problem is fourfold:
**detect** the altered state early enough, **match** an intervention to it, **act** before the
window closes, and later **discriminate** causal effect from change that would have happened
anyway.

**Consequence (WS1, WS3):** tensions' `rupture_signal`s are window-opening detectors. Prophecy
briefs gain a window block:

```
window:
  opening_signal: <observable that marks the altered state>
  matched_intervention: <class of action the window makes unusually effective>
  closing_condition: <what re-normalizes the system>
  counterfactual_discriminator: <observable that separates "the intervention worked"
                                 from "it would have happened anyway">
```

The WS3 review pass asks the counterfactual-discriminator question at verdict time.

### 15.2 Prophecy as remembered causality → conditional shape (the vault rule)

Small-scope prophecies are **causalities packaged to transfer over time via memory** — "if the
waters retreat, run for the hills." Most real prophecies (Excalibur, sword-in-the-stone) are
**conditional ("if X, then Y"), not dated**. Venkatesh's vault: "if these 100 variables reach a
state, and 80 are already in place, open the vault and make the prophecy" — use causality to
carve out **islands of physics-like predictability** inside generally unpredictable history.

**Consequence (WS5, WS3):** the canonical prophecy sidecar becomes conditional — a **trigger
set** over state variables / rupture signals, an **armed fraction** (how many trigger conditions
already hold at composition time), a consequent, and the §15.1 window block. Dated bands remain
allowed where the register demands them (Seldon); conditional is the default shape. The vault
rule gives the head a *publication* policy: compose freely from briefs, but **seal in the
Divergence Ledger when the armed fraction crosses a threshold** (threshold = open question 5).
`prophecy-composer.md` updated accordingly (2026-08-08).

### 15.3 The cyclical × eventful intersection (what to aim at, and guardrails)

Reject **principle cyclical thinking** — detecting a cycle and inventing a just-so narrative
(Elliott-wave crackpottery, Popper's pseudoscience test). True cycles have **integrable
quantities** with underlying physics: tectonic pressure must discharge; aging populations
generate and absorb fewer ideas. **Eventful phenomena** (revolutions, pandemics, tsunamis) are
self-contained billiard-ball impulses. The valuable prophecy target is the **intersection**: a
cyclical integrable quantity crossing a threshold *triggers* an event — elite overproduction →
revolution. Turchin's full program is unworkable (no database is rich enough; the mule always
arrives), but this narrower version is.

**Consequences (WS1, WS5):**
- Prime-mover classification gains an `integrable` flag: does the variable *accumulate* such
  that it must eventually discharge or saturate?
- Brief assembly preferentially pairs integrable prime movers with tensions in `loading` phase —
  those pairs are the cycle-crosses-threshold-triggers-event candidates.
- **Precision requirement:** a prophecy must be focused enough to be **"precisely wrong"** if
  wrong ("a particular kind of revolution in China within 20 years"), never a vague hedge.
- **Do-not-do:** no long-range cycle fitting without a stated integrable mechanism; no arbitrary
  space-time queries ("what happens in Poland in 2067?"). The head answers *briefs*, not
  coordinates.

### 15.4 Failure as material (the climate-model stance)

Prophecies and predictions are **material**; being wrong is not just tolerable but *the point* —
a failed prediction localizes exactly where reality diverges from the model, the way climate-model
misses do. Learn from quantitative-but-uncertain sciences (astronomy, climatology). Modern
tooling can bridge the 1980s quantifiers-vs-hermeneuts split.

**Consequence (WS3):** already structurally present (WRONG verdicts feed card revisions); elevate
it — Divergence Ledger misses are the project's **primary learning input**, and the Almanac's
self-grading preface is the designated quantifier–hermeneut bridge. Never delete or bury a WRONG
entry; the miss analysis is the artifact.

### 15.5 The Atlas turn (taxonomy → topography)

Even if mathematical analysis of history isn't predictive, **taxonomy can reveal a topography**
— as pre-existing lineage taxonomy enabled Humboldt's discovery that *geography*, not lineage,
was the organizing variable. The best use of an LLM-like model of history may not be prediction
but an **Atlas we read**: mapping in a non-human-readable way (embeddings, ledgers) that yields
human-readable outputs. (Venkatesh endorsed; consistent with trigger-based prophecy.)

**Consequence (WS4):** raises the Atlas's standing from interface to *co-equal output of the
project*. Phase A must include **topography views** — prime-mover trajectory fields, tension
phase-fields, coupling flows — not just a card timeline. The map itself, browsed, is a way the
system answers "what might the world hold?" without composing a single prophecy.

---

## 16. WS7 — Ontological paths: neurosymbolic context guidance (2026-08-08 addendum 2)

User direction (2026-08-08): use **neurosymbolic AI** — ontologies guiding prophecy creation.
Several candidate **ontological paths** should exist, with user feedback deciding which "feels
best." Motivation is practical as well as principled: Gemma's context is limited and machine
cards are long, so the ontology must constrain *what the model picks up into its context*.

### 16.1 Framing (what the literature calls this)

In Kautz's neurosymbolic taxonomy the trunk is **already** a hybrid: a neural reasoner (Gemma)
invoking deterministic symbolic tools mid-loop over a typed KG (`Symbolic[Neuro]` /
`Neuro|Symbolic`), with citability as symbolic verification of neural output. WS7 adds the
missing direction of control: the **symbolic side steering the neural side's input** — the
GraphRAG family's move of retrieving *typed subgraphs and reasoning paths* rather than text
chunks, so relational structure survives retrieval and the context window carries only what the
ontology says is relevant.

### 16.2 Components (new module `src/prime_radiant/ontology/`)

1. **Path grammars** — declarative, versioned traversal templates over the KG's type system
   (node kinds: machine, era, state variable, tension, coupling; edge kinds per the schema).
   A grammar is a sequence of typed hops with binding constraints. Initial menu (the "several
   ontological paths" to be compared):
   - `causal_chain`: prime mover → machines where it compounds → couplings → downstream
     machine → tension in `loading` phase → rupture signal. (The §15.3 intersection, as a path.)
   - `tension_dialectic`: tension → counterparty machine → its own tensions → shared era phase —
     the dialectical neighborhood of a contradiction.
   - `era_succession`: machine → lineage/succession edges → category-succession candidates
     (feeds the composer's highest form).
   - `topography`: embedding-neighborhood (semantic/graph channels) → shared state variables →
     cross-era analogs. (§15.5's Humboldt move, as a path — the one non-purely-symbolic grammar;
     the neural map proposes, the symbolic walk disposes.)
2. **Path walker** (`ontology/walker.py`) — executes a grammar against DuckDB. Fully
   deterministic (trunk invariant §2.1): identical DB + grammar → identical bound paths, with a
   deterministic ranking rule per grammar.
3. **Context packer** (`ontology/packer.py`) — budget-aware assembly: from bound paths, pull
   card *slices* (digest line + only the fields the path actually binds: the relevant snapshot
   rows, the specific tension items, the coupling records), never whole cards; hard token budget
   with per-section allocation; emits a provenance map (context item → binding path) that flows
   into citations. This replaces naive digest-stuffing for path-aware heads and is the concrete
   answer to Gemma's context limit.
4. **Path-conditioned prophecy** — the composer receives brief + path trace; its sidecar gains
   `ontological_path` (grammar id + bound node ids) so every prophecy records *which ontology
   produced its worldview*. Registered outputs (WS3) seal the grammar id too.

### 16.3 Feedback loop (which path "feels best")

Grammar choice is an empirical, user-judged question, run through existing machinery:

- **Tournament axis (WS5):** the harness gains a `path_grammar` factor alongside `register` —
  same brief × k grammars × registers → slates, judged as usual. Judge scores answer "which
  grammar produces *better* prophecies"; they do not answer "feels best."
- **Preference capture:** a lightweight A/B review page (same rich-HTML pattern as the roadmap
  pages; later, Atlas phase B in situ) presents grammar-anonymous slates side by side; the
  user's picks append to `data/ledger/grammar_preferences.jsonl`. Per-register default grammars
  are set from accumulated preferences, not hardcoded.

### 16.4 Seams and phasing

- **WS0 dependency:** context assembly in the trunk API must sit behind a small
  `ContextAssembler` seam (digest-based default now; the packer becomes a second implementation).
  Requested of the WS0 agent in-flight, 2026-08-08.
- **WS1 anchors:** grammars start from ledger rows (prime movers, tensions, briefs) — build
  after WS1 lands; Phase II–III.
- Grammars are data (YAML/py-declarative), not code forks — adding a grammar must not touch
  walker or packer logic.

**Done when:** ≥3 grammars run deterministically over the real corpus; the query head can answer
with packer-assembled context under a stated token budget; one tournament round has compared
grammars on a single brief; the preference page has captured at least one user session.

---

## 17. Prophecy provenance UI — stepped disclosure (2026-08-08 addendum 3)

User requirement (2026-08-08, verbatim intent): the web UI must show **the prophecy, the path
the system took to arrive at it (cards read, new ones generated, …), and let the reader click
into details or stay at the big picture** — progressive disclosure, big picture first.

### 17.1 The four disclosure levels

| Level | Shows | Backing data (already in `HeadResult` / planned) |
|---|---|---|
| 0 — pronouncement | The prophecy/answer itself; register badge; armed fraction; one-line "why now" | `text`, `sidecar.register`, `sidecar.armed_fraction` |
| 1 — the path | The ontological path walked (grammar + bound nodes as a readable chain); the brief (prime movers, tensions, window) | `sidecar.ontological_path` (§16), the WS1 brief |
| 2 — the material | Cards read (digest slices, linked); tool calls in order; citations (verified + rejected); anything *generated* (mined tensions, proposals) | `trace`, `context_provenance`, `sidecar.inline_citations`, proposal records |
| 3 — the raw | Full trace JSONL, citation log, sidecar | `trace_path`, `sidecar.citation_log` |

### 17.2 Contract and phasing

- **Contract (binding on every head, now):** a `HeadResult` must carry enough structured
  provenance to render all four levels **without re-running anything**. WS0 already satisfies
  this for the query head (trace + context provenance + verified citations); WS5/WS7 extend it
  (brief + path). Any future head field that a level needs goes in the sidecar, not in prose.
- **Trace viewer v0 (Wave 2, small):** a static HTML renderer over a trace JSONL — one file in,
  one self-contained page out, the four levels as nested disclosure. No server. This is the
  developer-facing proof of §17.1 and the design rehearsal for the Atlas.
- **Atlas phase B (Wave 3):** the same four levels rendered in situ — click a prophecy pin →
  level 0, expand to path → material → raw. The stepped-disclosure pattern is the Atlas's
  default idiom for *every* head output, not just prophecy.

---

## 18. Atlas continuity commitments (2026-08-09, user direction)

1. **Chat and Calvino storytelling are preserved surfaces, not casualties of the Atlas.**
   Retiring the POC inquiry app retired a dead *backend*, never the *mode*. Atlas phase B
   restores the conversational surface as trunk-API chat (`ask()` behind a CF Worker), and the
   story head (WS-S — Calvino per the PRD §193–246) renders in situ: *tell this city's story*
   stays a first-class Atlas action alongside explain/predict/prophesy. Any site IA change that
   drops the chat or story affordance violates this section.

   **Clarified 2026-08-09 (user, verbatim intent): `inquiry/` is UNRETIRED and gets wired to
   Gemma** — the existing page's backend becomes the trunk API (`ask()`), not OpenAI. Inquiry
   outputs are themselves *a kind of prophecy*: every inquiry answer links back to an
   `atlas_view` (§18.2) showing its bound nodes. The target architecture goes further:
   **inquiry + Calvino story generation integrated INTO the Atlas view**, such that once an
   output is created the reader can **REPLAY the paths the agent took** — an animated playback
   over the map of the trace (context cards lighting as they were read, tool calls stepping
   through the KG, path hops walking hop-by-hop) culminating in the final constellation + the
   pronouncement. The trace JSONL + `context_provenance` + §16 bound nodes already carry the
   data; replay is a rendering of the existing record, never a re-run. Phasing: (a) wire
   `inquiry/` to a Gemma-backed `ask()` endpoint with `atlas_view` links in answers (phase B
   first milestone); (b) in-Atlas ask box + story action; (c) trace replay animation.
2. **Prophecy → Atlas view deep-links.** Atlas view state — scrub year, selected machine(s),
   active layers, highlighted ontological path (grammar + bound nodes) — must serialize to a
   URL (query params on `/atlas/`). Every prophecy sidecar and every WS3 sealed entry gains an
   `atlas_view` field: the link that shows **how the prophecy was arrived at**, rendered as a
   highlighted constellation at the relevant year. §17 level-1 disclosure gains an "open in
   Atlas" affordance pointing at the same URL. (The §16 `bound_nodes` are exactly the payload.)
3. **The map reaches ≥100 years past its generation date** (implemented in `export_atlas.py`,
   2026-08-09). The future region is the prophecy zone — horizons, ledger pins, and deep-linked
   prophecy views live there; style it as unsurveyed territory, never crop it to the present.
