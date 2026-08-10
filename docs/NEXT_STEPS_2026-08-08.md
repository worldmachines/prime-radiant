# Next steps toward completion — 2026-08-08

> **RE-PRIORITIZED 2026-08-09 (late evening, user decision): site-functional-first.**
> Card authoring is **PAUSED at 352/500** — sessions eat token windows; the remaining ~148
> cards resume only after the other phases are functional, then land incrementally ("we will
> add the cards as they come in"). Do NOT relaunch card sessions until this line is removed.
> Revised order: (1) Atlas UX + future-emergence fixes (agent in flight: walk must continue to
> year_max 2126; predicted-emergence candidates from ledger seals/briefs render in the prophecy
> zone; legend folds; timeline auto-follows the walk on small screens); (2) **prophecy head
> end-to-end** (register via the story head's `prompt_fn` pattern; composer v0.2 + prophecy
> judge exist as prompts; sidecar carries trigger_conditions / armed_fraction / window /
> atlas_view); (3) WS5 tournament bodies (per-head eval harness); (4) WS2 Salience, WS6 panels,
> Almanac; (5) resume cards → 500 → Phase-1 close gate. Deployment state: trunk container LIVE
> at api.primeradiant.aneeshsathe.com (352-card image deployed 2026-08-09 night; the 401 was
> quoted-secret values, fixed); site live with inquiry + in-Atlas ask/story/replay.

Written after re-reading `docs/HANDOFF_2026-07-18.md` and `docs/PLAN_TRUNK_AND_HEADS.md`, and
after folding the user's 2026-08-08 prophecy ideas into the plan (new §15: conditional prophecy,
windows of leverage, the vault rule, cyclical×eventful intersection, failure-as-material, the
Atlas turn). `prophecy-composer.md` is bumped to v0.2 (conditional sidecar). Baseline verified
this session: **214 passed, 1 xfailed** at 255 cards.

The intention is unchanged and now sharper: **the system creates prophecies** — conditional,
trigger-based, precisely-wrong-able prophecies grounded in the deterministic trunk.

---

## Execution shape: three waves

### Wave 1 — dispatched 2026-08-08 (parallel worktree subagents)

| Agent | Workstream | Deliverables | Model |
|---|---|---|---|
| A | **WS0 Trunk API** (critical path #1) | `trunk/api.py` (`ask(question, head, …)`), `reasoning/adapter.py` (model-agnostic seam over `cf_workers.chat_with_tools`), `trunk/digest.py` + digest Kedro node, CLI `ask` entry, determinism regression test | Opus |
| B | **WS-C tensions tooling** | Tensions-heading requirement + format added to `card-authoring-guide.md` and `meta-supervisor-prompt.md`; `scripts/augment_tensions.py` (batch, resumable, `--dry-run`/`--limit`) | Sonnet |
| C | **WS1 ledger pipeline** | `ledger/prime_movers.py` (+ `integrable` flag per §15.3), `ledger/tensions.py` (lenient `## Tensions` parser), `ledger/briefs.py` (briefs incl. §15.1 window block + armed-fraction fields), Kedro `ledger` pipeline, tests | Opus |

Non-overlap contract: A owns `src/prime_radiant/trunk/`, `src/prime_radiant/reasoning/`,
`__main__.py`, `pipelines/embeddings/`, `conf/base/{catalog,parameters}.yml`. B owns
`phase-1-TODO-cards/prompts/` + `scripts/augment_tensions.py`. C owns
`src/prime_radiant/ledger/`, `pipelines/ledger/`, and new `conf/base/*_ledger.yml` files.
Nobody touches `pyproject.toml`. All work on their own branch in their own worktree; the
orchestrator merges.

### Orchestrator steps after Wave-1 merge (needs local `.env`)

1. Run `scripts/augment_tensions.py` over the existing 255 cards (CF Gemma backend);
   `bootstrap_aliases.py`; regenerate DuckDB + embeddings; spot-check 10 cards; `pytest`.
2. Run `uv run kedro run --pipeline=ledger`; sanity-check prime movers / tensions / briefs
   tables; confirm ≥1 brief per era.
3. Live smoke of the trunk API: `ask` one query-head question end-to-end via CF Gemma; commit
   the trace as the first WS0 artifact.

### Wave 2 — after Wave 1 merges

1. **Card authoring resume (session 3.o → ~500)** — prompts now carry the Tensions requirement.
   Supacode meta-supervisor flow per the 2026-07-18 runbook (user-present preferred).
2. **WS2 Salience Observatory** — `salience/terms.py`, harvesters (Books ngrams, Wikipedia
   pageviews, GDELT/Chronicling America), `salience_series` table; then SalienceBench v0.
3. **WS5 tournament** — the 6 autoresearch node bodies as the per-head eval harness; first
   hindcast: 1963→2026 anti-Jetsons; judge calibration protocol before trusting scores.
4. **WS3 register module** — `divergence/register.py` sealing (content hash + corpus manifest
   hash + trigger set + armed fraction); seal P1–P5 and the first slate immediately. The vault
   rule (§15.2) gates *publication* on armed-fraction threshold (user decision pending).
5. **WS7 ontological paths** (plan §16, added 2026-08-08) — `src/prime_radiant/ontology/`:
   ≥3 declarative path grammars + deterministic walker + budget-aware context packer behind
   WS0's `ContextAssembler` seam; grammar becomes a tournament axis; A/B preference page
   captures which path "feels best" per register. This is the neurosymbolic answer to Gemma's
   limited context: the ontology decides which card slices enter the window.
6. **Trace viewer v0** (plan §17, added 2026-08-08) — static HTML renderer over a trace JSONL:
   the four stepped-disclosure levels (pronouncement → path → material → raw). Developer-facing
   proof of the provenance-UI contract; design rehearsal for Atlas phase B. **DONE 2026-08-08.**
7. **Atlas continuity work** (plan §18, added 2026-08-09): (a) Atlas URL-state serialization +
   `atlas_view` deep-links — **DONE 2026-08-09** (constellation highlight, copy-view-link,
   prophecy-zone styling all live); remaining: composer/WS3 seals write `atlas_view` from §16
   bound nodes; exporter ledger.json contract gains the field. (b) **Inquiry unretired &
   Gemma-wired** (§18.1 clarified): `inquiry/` backend becomes trunk `ask()` via CF
   Worker/container; every answer is a kind of prophecy and links its `atlas_view`. (c) Then:
   in-Atlas ask box + Calvino story action; (d) **trace REPLAY** — animate the recorded trace
   over the map (cards read → tool calls → path hops → constellation → pronouncement); pure
   playback of the trace JSONL, no re-run. (e) future range DONE (exporter + UI).

### Wave 3 — completion arc

1. **WS4 Atlas phase A** — static exports + time-scrub + **topography views** (§15.5); this is
   the website reconnect, elevated to co-equal output.
2. **WS6 panels** (lens prompts + branch extraction) and **WS-S story head** — thin layers on
   WS0 + the register menu.
3. **WS3 review pass** — quarterly verdicts (RIGHT / WRONG / RENDERED_IRRELEVANT) with the
   §15.1 counterfactual discriminator; misses feed card revisions (failure as material, §15.4).
4. **First Almanac edition** after the first tournament pass.
5. **Phase-1 close gate** at ~500 cards (lineage audit, 10-card review, DuckDB load, rename to
   `phase-1-DONE-cards/`).

## "Done" for the current horizon

A user can run `uv run python -m prime_radiant ask "…" --head prophecy --register seldon`
and get a **slate of conditional prophecies** — each citing prime movers and tensions from the
ledger, carrying trigger sets with armed fractions, sealed into the Divergence Ledger when
sufficiently armed — plus the Atlas to read the topography those prophecies come from.

## User decisions outstanding (none block Waves 1–2)

Inherited: prediction-rubric §9 sign-off; Q7 validator strictness; Q5/Q6 Fed-1913 gap; WS2
licensing; Almanac cadence/venue; Tensions-heading schema promotion.
New (2026-08-08): armed-fraction publication threshold (strawman 0.8); whether rubric v0.2 adds
`conditionality_precision`.
