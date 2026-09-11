# Prime Radiant — Plan (cross-era prediction reframe, v2)

**Date**: 2026-05-23 (v2 rewrite), refined 2026-05-27 (Cloudflare-only inference stack, Gemma 4 native tool-call protocol via vLLM/OpenAI Chat Completions wire format, four-channel embeddings with temporal random walks — see `docs/CARD_TO_KG.md`).
**Author**: planning pass after project reframe. Reads `docs/CARD_TO_KG.md` (ingest pipeline + KG topology + tool-call protocol — authoritative), `WHAT_THIS_IS.md` (vision), `RESEARCH_AUDIT_BRIEF.md` (live spec), `research/SYNTHESIS.md` §2 (schema baseline), `research/PROGRESS.md` (wave status).
**Status**: technical plan v2. Supersedes the original Venice-MVP draft (2026-05-22) and the spike spec in `2026-04-27.md`. The "one day" time-cap and the $5–$15 budget caps are dropped — build to fit the right design.

> **Scope update 2026-07-18**: this document remains authoritative for the **trunk** build detail
> (Tiers 1–4, Phases 0–5), but its "interaction modes" framing and the autoresearch
> prompt-variant-search intent are superseded by `docs/PLAN_TRUNK_AND_HEADS.md` (trunk + four
> heads — query / prediction / prophecy / story — plus six new workstreams; autoresearch nodes are
> now per-head tournament infrastructure; JEPA retired). Read that plan first.

---

## TL;DR

1. The Prime Radiant is a **cross-era prediction simulator** for civilizational machinery (MM → DM → LM). See `WHAT_THIS_IS.md` for the project's vision; see `RESEARCH_AUDIT_BRIEF.md` for the live spec. **Venice 1500→1600 has been demoted** from primary spike target to schema-instantiation test — it survives as one worked example, not the validation anchor.
2. **No time or budget cap.** The original "built in one day" envelope was an artifact of an underspecified MVP. Scope is allowed to expand to fit the right design.
3. The system is **"Thinking with Machine Primitives"** — the civilizational analogue of DeepSeek's *Thinking with Visual Primitives*. The Machine Card (a *class* of civilizational machine, with phase-snapshot trajectories) is the minimal unit of thought; the LLM cites and composes cards inline while it reasons. A new `<|trace|>` primitive carries cross-phase / cross-era transition reasoning.
4. The deliverable is a **retrieval-augmented reasoning stack** over hand-curated Machine Cards, augmented with **multi-view embeddings** (semantic + state + graph) and an **autoresearch-style optimization loop** for the reasoning system prompt. A trained dynamics model (ROLAND-style snapshot GNN over the populated graph) is no longer a separate "next session" — it's the natural extension once the prediction signal is strong enough.
5. Stack: **Cloudflare Workers AI** (embeddinggemma-300m + gemma-4-26b-a4b-it via OpenAI Chat Completions wire format) + **DuckDB + VSS** (storage + 6 HNSW indices over four embedding channels) + **Kedro** (declarative pipelines) + **Claude Sonnet** (bulk card generation) + **Claude Opus** (autoresearch judge). Full details in §3 and `docs/CARD_TO_KG.md` §10.
6. Data target: **200–500 Machine Cards**, **classes-first** (joint-stock company as the class; VOC / BlackRock as `notable_instances`), with **phase-indexed snapshot trajectories** and **lineage links** (`identity_lineage_id` + `succession_type`). **209 cards currently live in `data/01_raw/cards/`** as of 2026-05-27.
7. The Kedro project structure is **scaffolded and the DAG renders in `kedro viz`** as of 2026-05-27. Pipeline node *bodies* are partially implemented — see the "Current state" section below and `docs/IMPLEMENTATION_TIERS.md` for the roadmap from "DAG with stubs" to "fully runnable kedro runs".

---

## Current state (2026-07-06) — for fresh agents landing here

**If you are an agent picking this project up, read the latest `docs/HANDOFF_*.md` first (authoritative session-to-session state), then this section, then `docs/IMPLEMENTATION_TIERS.md`. That doc is the implementation roadmap. This MVP plan is the conceptual frame and history.**

### What is done (updated 2026-07-06)

- **Phase 0 — Schema pin** ✓. `src/prime_radiant/schema.py` is committed (1489 lines, full Pydantic MachineCard model with all 13 enums, snapshot trajectories, lineage fields, cross-era coupling typology).
- **Phase 1 — Cards** IN PROGRESS: **255/500** in `data/01_raw/cards/` (target revised up from ~360 on 2026-05-27; the 500 cap was briefly raised on 2026-09-10 and then reinstated the same evening — user decision: **stop at 500**; §1.7.n–§1.7.r do not run; briefs through 3.am land at 498; one explicit exception, §1.7.s popular-imagination frontier machines, 16 cards → **514 final**). Resumes at meta-supervisor session 3.o — see `phase-1-TODO-cards/STATUS.md`.
- **Phase 2 — Ingest + four-channel embeddings** ✓. Tiers 1 + 2 of IMPLEMENTATION_TIERS.md landed (commits `1a8a7e8` and `857de9c`). DuckDB at `data/08_reporting/prime_radiant.duckdb` (derived, gitignored — regenerate locally) carries all 255 cards with all five embedding columns populated (semantic 768d / state 53d / triple 128d / graph_now 64d / graph_causal 64d). §8.1 arrow-of-time violations remediated to **0** (Phase 0 remediation, 2026-06-02).
- **Phase 3 — Reasoning runtime primitives** ✓. CF Workers AI client (`cf_workers.py`, contract live-verified), 17 tool schemas + dispatcher + citation + construction + query tools (Tier 3, commit `05752fd`), drafter spawn + registry. CF integration tests pass live. **Caveat**: these are primitives — no assembled end-to-end "ask a question" entrypoint exists yet (see What remains).
- **Authoritative spec doc**: `docs/CARD_TO_KG.md` (KG topology, embeddings, tool-call protocol, machine-proposal lifecycle). v0.1 + v0.1.1.
- **214 tests passing**, 1 xfailed (Fed 1913 lineage-data gap, documented in `docs/CARD_TO_KG_QUESTIONS.md` Q5/Q6).
- **JEPA (Phase 4.5, exploratory)** — Tier 0 kNN baseline done; Tier 1 deliberately deferred (see `docs/JEPA_APPROACH.md` + latest handoff). At 255 cards: semantic residual 0.431, triple 0.378 — the only channels with structure a JEPA could add.

### What remains

- **Phase 1 completion** — 255 → ~500 cards (the bulk of remaining wall-clock), then the Phase-1 close gate in `phase-1-TODO-cards/STATUS.md`.
- **Phase 4 — Autoresearch loop** (Tier 4 in IMPLEMENTATION_TIERS.md). Judge rubric **drafted 2026-07-06** (`phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`, v0.1, user-authorized) — implementation to that spec is now unblocked.
- **Reasoning entrypoint** — wire `cf_workers.chat_with_tools` + `tools.dispatcher` into a runnable app for the three interaction modes (query / story / cross-era prediction). Story mode has zero code; prediction mode needs the construction-tool loop assembled. Scope decision pending (see latest handoff).
- **Phase 5 — Cross-era smoke test**. Depends on the above.
- **Website reconnect** — live site intentionally serves the stale POC DB until all cards are created (user decision 2026-06-02).

### Open questions worth a glance

- **Q5/Q6** — Fed 1913 lineage gap (xfailed test pinned to this).
- **Q7** — §8.1 arrow-of-time: data remediated to 0 violations; whether to loosen the validator (`<` → `≤`) vs keep strict is still a user-owned spec decision.
- **Q8** — which 23 of the 51 canonical state vars; Tier 2 froze a working choice in `embeddings/state.py::CANONICAL_23`.
- **Q9** — `Phase` enum has 5 values but `state_emb` allocates 3 one-hot dims; Tier 2 zeros the non-canonical phases.

### Where to start next (the live agent decision tree)

| If you want to … | Go here |
|---|---|
| Understand what each `kedro run` needs and pick up the next implementation tier | `docs/IMPLEMENTATION_TIERS.md` |
| Understand the KG design (ingest pipeline + tool protocol + machine-proposal lifecycle) | `docs/CARD_TO_KG.md` (**authoritative**) |
| See what open spec ambiguities are tracked | `docs/CARD_TO_KG_QUESTIONS.md` |
| Understand the project vision (non-technical) | `WHAT_THIS_IS.md` |
| Inspect the live pipeline DAG | `uv run kedro viz` |
| Visually inspect a card | `data/01_raw/cards/venice-1500-maritime-trade.yaml` or `joint-stock-company-mercantile-1602.yaml` |
| Check research wave status | `research/PROGRESS.md` |
| Understand the exploratory JEPA approach (proposed Phase 4.5 alternative) | `docs/JEPA_APPROACH.md` |

**Tier 1 (Cloudflare-only ingest pipeline) is the most-current implementation focus.** Tier 2 (embeddings) is the next runnable target. Tier 3 (query tools for the reasoning loop) can run in parallel with Tier 2 if dispatched separately. Tier 4 (autoresearch) waits for the user-owned judge rubric.

---

## 1. Core insight: machine primitives, LLM cites while it reasons

The visual-primitives paper (DeepSeek, 2026) demonstrates that interleaving typed structural markers *inside* the chain-of-thought — rather than post-hoc — produces frontier-competitive reasoning at a fraction of the token budget. The model learns to *cite the world while it reasons about it*. We inherit the pattern but swap the domain entirely: we are not pointing at pixels, we are citing civilizational machines.

Prime Radiant defines its own primitive grammar drawn from the chat-transcript ontology (Machine, Coupling, Signal, Stress, Transition, Failure mode) plus a Trace primitive for cross-era reasoning, a Property primitive for structural-RDF assertions, and a Diffusion primitive for temporally-monotone influence paths. The model reasons by emitting these tagged tokens inline.

> **Implementation note (2026-05-27, locked)**: the conceptual grammar below is realized through Gemma 4's tool-call protocol. CF Workers AI exposes Gemma 4 via vLLM's OpenAI Chat Completions wire format — verified live. Three tool families (citation / query / construction, 17 tools total). See `docs/CARD_TO_KG.md` §13 for the exhaustive spec and `src/prime_radiant/cf_workers.py` for the wire-level details. The token table below is preserved as the conceptual frame.

| Token | Purpose | Example |
|---|---|---|
| `<\|machine\|>CARD-ID@YEAR?<\|/machine\|>` | cite an existing machine card, optionally at a specific time | `<\|machine\|>JSC-MERCANTILE@1750<\|/machine\|>` |
| `<\|coupling\|>SRC→DST:KIND<\|/coupling\|>` | assert a relation between two machines | `<\|coupling\|>VOC→DUTCH-STATE:supplies<\|/coupling\|>` |
| `<\|signal\|>METRIC@CARD-ID:VALUE<\|/signal\|>` | cite a measurable trace from a machine | `<\|signal\|>print_titles_per_capita@PRINTING-PRESS:0.2@1600<\|/signal\|>` |
| `<\|stress\|>KIND@CARD-ID<\|/stress\|>` | name a pressure on a machine | `<\|stress\|>ottoman_trade_disruption@VENICE-MARITIME<\|/stress\|>` |
| `<\|transition\|>SRC→DST@YEAR<\|/transition\|>` | assert a regime change between machines | `<\|transition\|>MM-DAY→MM-DUSK@2000<\|/transition\|>` |
| `<\|trace\|>CARD-ID:phase1@year1→phase2@year2→...<\|/trace\|>` | assert a phase / cross-era trajectory for a machine | `<\|trace\|>JSC-MERCANTILE:mm-day@1700→mm-dusk@1850→succeeded-by:JSC-INDUSTRIAL@1850<\|/trace\|>` |
| `<\|property\|>CARD-ID:predicate=object<\|/property\|>` | cite that a card holds a typed property (RDF assertion) | `<\|property\|>VENICE-1500:hasMotor=pull<\|/property\|>` |
| `<\|diffusion\|>SRC→...→TGT@y1→...→yN<\|/diffusion\|>` | cite a temporally-monotone influence path; constraint: each step's year ≥ prior step's year | `<\|diffusion\|>HINDU-NUMERALS→ISLAMIC-MATH→IBERIAN-TRANSLATION→EUROPEAN-MATH@600→825→1100→1200<\|/diffusion\|>` |
| `<\|new_machine\|>{...JSON...}<\|/new_machine\|>` | propose a card stub inline (cheap, sync). For full async card drafts via spawned subagent, use `request_card_draft` from §13.3 of the doc. | (JSON matching the schema's stub-validity subset from Phase 0) |

Mapping back to the source paper: their `<|box|>` localizes objects in pixel space; our `<|machine|>` localizes operations in civilizational space; our `<|trace|>` localizes *operations through time*; our `<|diffusion|>` localizes *paths of influence* across time and intermediate machines (the visual paper has no analogue — pixels neither evolve along a phase lifecycle nor diffuse through topology). The nine primitives mirror the load-bearing kinds in the chat-transcript ontology + Wave 6 phase-trajectory machinery + the topology-aware extensions from `docs/CARD_TO_KG.md` §8–9.

| Visual paper element | Prime Radiant element |
|---|---|
| ViT extracts spatial features | `@cf/google/embeddinggemma-300m` via Cloudflare Workers AI (768d) |
| Spatial coords normalized 0–999 | Five embedding columns per card (semantic 768d + state 53d + triple 128d + graph_now 64d + graph_causal 64d) — see `docs/CARD_TO_KG.md` §9 |
| Cold-start tasks: counting, spatial reasoning, maze nav | Cold-start tasks (per RESEARCH_AUDIT_BRIEF.md §6.4): (a) generate-stubs for cross-era emergences (primary); (b) score plausibility of candidate cards (primary eval); (c) era/phase classification; (d) transition-timing prediction |
| Post-training: SFT → RL → RFT → distillation | Same pipeline once enough cold-start traces exist. The autoresearch loop in Phase 4 is our closest pre-RL approximation (prompt-variant search against an Opus judge). |

For the current build phase we cannot run full SFT+RL+RFT. We **simulate** the pattern with prompting + retrieval + multi-turn tool-call loops + autoresearch: the LLM emits citation / query / construction tool calls inline, the dispatcher routes them to KG queries, and the multi-turn loop iterates up to ~10 turns per response. An Opus judge scores outputs against the four prediction tasks. Real token-level fine-tuning lands once we have ~2k high-quality cold-start traces from the autoresearch loop.

---

## 2. Phases

Phase numbering preserved from v1 for continuity. Time budgets dropped throughout — phases gate on artifact quality, not wall-clock.

### Phase −1 — Consume background research [GATE on Phase 0 — DONE]

Research runs in waves dispatched by a supervisor agent (`research/PROGRESS.md` for live status). Each wave's findings extend the schema, the validation scorecard, or the generators.

**Wave 0–5 (CLOSED, 23 findings merged):**
`research/SYNTHESIS.md` captures the consolidated baseline. §2 is the schema substrate (Bryant primitives + 13 enums + Wave 0–5 extensions). §5 is the (Venice-only) validation scorecard, **to be superseded by Wave 7 cross-era-validation-scorecard**. Treat SYNTHESIS §2 as the schema baseline being *extended*, not replaced.

**Wave 6 (IN FLIGHT — 4 briefs, expected 60–120 min wall-clock):**

| Brief | Folder | Closes | Gates |
|---|---|---|---|
| `cross-era-coupling-typology` | `research/01-ontology/cross-era-coupling-typology/` | Audit gaps 1 + 8 (5-element coupling enum + substrate_jump pathway) | Phase 0 schema |
| `machine-substitution-lineage` | `research/01-ontology/machine-substitution-lineage/` | Audit gaps 2 + 7 (snapshot-vs-lineage discrimination rule + succession_type enum) | Phase 0 schema |
| `framework-native-generators` | `research/02-causal-substrate/framework-native-generators/` | Heretic-finder + bug→feature + Hidalgo-lifted machine adjacency (causal kernel for task-(a) stub generation) | Phase 4 reasoning |
| `dm-mm-industrial-stubs` | `research/09-atlas/dm-mm-industrial-stubs/` | Audit gap 6 + industrial-MM hole (40 MM-industrial + 40 DM stubs + schema-stress report §3.1 / §3.2) | Phase 0 + Phase 1 |

**Wave 7 (DRAFTED-DEFERRED, dispatches after Wave 6 merges):**

| Brief | Closes | Gates |
|---|---|---|
| `cross-era-validation-scorecard` | Replaces SYNTHESIS §5 Venice items; 5 MM→DM hindcasts + 5 DM→LM holdouts | Phase 5 smoke test |
| `phase-overlap-mechanics` | Operationalizes 3-machine simultaneity as typed edges | Phase 0 / SYNTHESIS v2 |
| `mesa-boundary-renegotiation` | LLM-edit-agent vs Mesa boundary | Phase 4 / SYNTHESIS v2 |

**Build-time-only work (not research; do in Phase 2 / Phase 4 prep):**
- State-variable orthogonality (audit gap 5) — empirical covariance analysis once cards exist; belongs in Phase 2.
- `<|trace|>` primitive grounding — light desk-research against visual-primitives paper; fold into Phase 4 prep.

**User-owned (not research, not this plan):**
- Phase 4 autoresearch judge rubric design.

**Stable findings — DO NOT touch when updating downstream artifacts:**
`bryant-onto-cartography` (era-agnostic by design), `pearl-causal-dag` (`time_unroll` formalism), `west-scaling-laws` (β exponents temporally stable), `hidalgo-economic-complexity` (ECI + `can_produce_next` template — the strongest cross-era artifact), `sassen-global-cities` (natively DM), `castells-network-society` (natively DM, Real Autonomy LM), `dator-four-archetypes` (US 1950–2026 trace), `brander-deep-future` (7-stage pipeline + STEEPED, era-agnostic), `ritchey-morphological-analysis` (era-agnostic filter), `tainter-collapse` (accept it's MM-focused). These transfer cleanly to the new spec.

**How to consume Wave 6 findings (procedural):**

1. Poll `research/PROGRESS.md` for Wave 6 acceptance markers (`accepted-merged`).
2. When `cross-era-coupling-typology` and `machine-substitution-lineage` both `accepted-merged`, read both `findings.md`. Extract the operational handles: coupling enum, lineage rule, `succession_type` enum.
3. When `dm-mm-industrial-stubs` is `accepted-merged`, read its `findings.md` §3.1 (field-level failures) and §3.2 (enum gaps) **before writing schema.py**. The schema must absorb any flagged gaps.
4. When `framework-native-generators` is `accepted-merged`, fold its pseudocode into Phase 4 prep — these generators are the causal kernel for task (a) stub generation; the LLM doesn't free-associate stubs.
5. Compile updated `field_name → research_source → constraint` table extending SYNTHESIS.md §2. This is the contract for `schema.py`.
6. Wave 7 dispatches automatically once Wave 6 merges (per supervisor). Its outputs gate Phase 5 (cross-era scorecard) and a future SYNTHESIS v2.

**Wait-window prep (Phase 0-independent, do now):**
- Bring up DuckDB+VSS skeleton (Phase 2) with placeholder 3-embedding-column schema; confirm HNSW on synthetic 50d / 64d / 768d vectors works.
- Validate llama.cpp + embeddinggemma-300M end-to-end on dummy text → 768d round-trip through DuckDB.
- Validate Gemma 3 4B via llama.cpp on a no-context primitive-grammar prompt.
- Stub `seeds/mm_dawn_day.txt`, `seeds/lm_dawn.txt`, `seeds/instances.txt` with hand-curated concepts per the Phase 1 list.
- Read `RESEARCH_AUDIT_BRIEF.md` §6 (clarification axes) cover-to-cover to internalize classes-first / snapshot-vs-lineage / cross-era-coupling typology.

### Phase 0 — Pin the schema [BLOCKING on Phase −1 — DONE]

**Status**: schema committed to `src/prime_radiant/schema.py` (1489 lines). Three worked examples (JSC lineage chain, Venice 1500, Wikipedia) validate every field. The text below describes the design intent for historical context. If you are picking this project up, you do not need to re-do Phase 0.



Single Pydantic file `schema.py`. The schema **extends** `research/SYNTHESIS.md` §2 (the Wave 0–5 consolidated baseline) with the Wave 6 additions: cross-era coupling typology, identity-lineage machinery, phase-snapshot trajectories, multi-embedding columns, stub-validity gradient.

**Inputs to schema pin:**
- `research/SYNTHESIS.md` §2 — Bryant primitives + 13 enums + Wave 0–5 extensions.
- `research/01-ontology/cross-era-coupling-typology/findings.md` — cross-era Coupling enum + substrate_jump pathway type.
- `research/01-ontology/machine-substitution-lineage/findings.md` — snapshot-vs-lineage discrimination rule + `succession_type` enum.
- `research/09-atlas/dm-mm-industrial-stubs/findings.md` §3.1 (field-level failures) and §3.2 (enum gaps) — schema-stress report from instantiating 80 cards. **Read first** — schema must absorb flagged gaps.
- `RESEARCH_AUDIT_BRIEF.md` §2 (cross-era reality), §3 (phase-evolution), §4 (multi-embedding), §6 (clarification axes).

**Fields added beyond SYNTHESIS §2:**

```python
class MachineCard(BaseModel):
    # === Inherited from SYNTHESIS §2 (Bryant + Wave 0–5) ===
    # id, name, description, machine_type, substrate, plasticity, has_interiority,
    # gravitational_type (derived), temporal_rate, machine_lifespan,
    # world_machine_phase, pace_layer, regime, pace_layer_mismatch_stress,
    # wallerstein_position, kondratiev_phase, kondratiev_wave, secular_cycle_phase,
    # tep_phase, tep_paradigm, geels_level, delanda_territorialization,
    # delanda_coding, flow_aggregation_level, inputs (list[Throughput]),
    # outputs (list[Throughput]), state_variables (list[StateVariable]), place_id

    # === Wave 6 additions: granularity ===
    class_or_instance: Literal["class", "instance"]
    notable_instances: List["InstanceRef"]               # populated when class_or_instance=="class"
    instance_of: Optional[str]                           # populated when class_or_instance=="instance"

    # === Wave 6 additions: phase-snapshot trajectory ===
    phase_snapshots: Dict[
        Tuple[Literal["MM","DM","LM"], Literal["dawn","day","dusk"], Tuple[int,int]],
        "MachineState"
    ]
    adaptation_events: List["AdaptationEvent"]           # within-trajectory shifts that don't break typology

    # === Wave 6 additions: lineage (across typology breaks) ===
    identity_lineage_id: Optional[str]                   # shared across successor cards
    succession_type: Optional[Literal[
        "evolution", "substitution", "adaptation", "hostile_takeover", "substrate_jump"
    ]]
    succeeded_by: Optional[str]                          # card_id of next-in-lineage
    succeeds: Optional[str]                              # card_id of predecessor

    # === Wave 6 additions: cross-era couplings ===
    cross_era_couplings: List["CrossEraCoupling"]
    # CrossEraCoupling fields: target_id, coupling_type, temporal_window, strength
    # coupling_type ∈ {zombie_dependency | adapted_inheritance | hostile_inheritance |
    #                  parasitic_extraction | substrate_provision}

    # === Multi-embedding columns (computed in Phase 2, not authored) ===
    semantic_emb: Optional[List[float]]                  # 768d, embeddinggemma-300M(description)
    state_emb: Optional[List[float]]                     # ~50d, normalized state_variables + phase one-hot
    graph_emb: Optional[List[float]]                     # ~64d, node2vec over coupling graph

    # === Stub-validity gradient (for <|new_machine|> outputs) ===
    stub_flag: bool                                      # True iff minimum-required-fields-only
    stub_lifecycle: Literal["proposed", "reviewed", "integrated"]
    # Minimum required for a valid stub:
    #   id, name, class_or_instance, world_machine_phase, phase_in_parent,
    #   ≥1 cross_era_coupling (if cross-era applicable), ≥1 state_variable
    # Everything else optional; populate with [STUB] flag in payload

    # === Provenance (per-field, not just per-card) ===
    sources: List["Source"]                              # Source: {field_path, citation, confidence ∈ [0,1]}
    canon_flag_per_field: Dict[str, Literal["CANON", "EXTRAP"]]
```

Secondary types — existing in SYNTHESIS: `Path` (hyperedge), `Throughput` (commodity flow), `StateVariable`. New in Wave 6: `MachineState` (per-snapshot state — carries state_variables, regime, gravitational_type, throughputs *as quantities*); `AdaptationEvent` (within-trajectory shifts); `CrossEraCoupling` (typed era-spanning edge with temporal window); `InstanceRef` (notable_instances entry: name, year_active, place, brief description, optional own_card_id).

**Decision gate**: hand-author **three** full worked examples (was one):
1. **Joint-stock company lineage** (3 cards: JSC-Mercantile 1602–1850 → JSC-Industrial 1850–1980 → JSC-Platform 1980–) — proves snapshot trajectory + lineage links + `succession_type`.
2. **Venice 1500 Maritime Trade** — proves Place + cross-era couplings + the SYNTHESIS §5 item-1 schema-instantiation test (demoted from primary spike to instantiation test).
3. **Wikipedia** (singularly load-bearing instance) — proves `class_or_instance` + InstanceRef + DM Dawn template behavior.

Every field on every example populated honestly. If a field cannot be filled, drop it OR add a sentinel ("didn't exist for this machine"). Schema commits only after all three worked examples pass Pydantic validation round-trip.

### Phase 1 — Bootstrap 200–500 cards [IN PROGRESS — 255/500, resumes at session 3.o]

**Status**: 209 cards in `data/01_raw/cards/`. Bulk gen used a mix of Sonnet authoring + hand-curation per the original plan. The text below preserves the design intent and prompt-template guidance for any future card additions (or for the autoresearch loop's drafter subagent in Phase 4 / Tier 4).



Use **Claude Sonnet via API** for high-throughput generation. Local inference is too slow at this card count.

**Card count revised: 200–500 total (was 360).** The right number falls out of the right granularity (RESEARCH_AUDIT_BRIEF.md §6.1) — we are not committed to 360.

**Granularity: classes-first.** Cards are classes by default ("joint-stock company"); named instances attach via `notable_instances` UNLESS singularly load-bearing for an era's identity (Wikipedia warrants its own card; VOC does not).

**Seed sources:**

| Source | Contribution | Approx count |
|---|---|---|
| `research/09-atlas/dm-mm-industrial-stubs/findings.md` | 40 MM-industrial + 40 DM stubs (research-derived) | ~80 |
| Hand-curated MM-Dawn / MM-Day / pre-1750 seed list | Classes that pre-date the dm-mm-industrial atlas | ~60–80 |
| Hand-curated LM-Dawn seed list | Speculative; all fields `[EXTRAP]` | ~40–60 |
| Per-class instance expansion | Only when an instance is singularly load-bearing | ~20–80 |

**Hand-curated seed lists (Phase 0-prep work):**
- **MM-Dawn / MM-Day** (pre-industrial / early-modern): state bureaucracy, double-entry bookkeeping, printing press, scientific method, mechanical clock, fiat currency, public health, urban grid, university, parliament, central bank, postal system, customs union, vaccination, sewerage. (Parameter ranges per SYNTHESIS §3.1.)
- **LM-Dawn**: regenerative agriculture, biohacker/citizen-science labs, hyperlocal energy, decentralized identity, prediction markets, post-AGI commons, agentic web, seedling network states, climate-adaptive urbanism, Indigenous-knowledge sovereignty projects, biomimetic supply chains, generative-art collectives. (All `[EXTRAP]`; per SYNTHESIS §3.3.)
- **Singularly load-bearing instances**: Wikipedia (DM Dawn crowd-edited reference works template); add others only on clear evidence.

**Prompt template** (illustrative; final form after Phase 0 schema pin):
```
You are generating a Machine Card for the Prime Radiant.
Schema: { ...full Pydantic schema... }

Seed concept: "Joint-stock company"
Granularity: class
Parent era: modernity
Lineage role: MERCANTILE successor-set (1602–1850).
  Will be succeeded by JSC-Industrial (1850–1980) via succession_type=substitution.

Required:
- description: 150–400 words
- phase_snapshots: at least 2 (MM-Dawn 1602–1700, MM-Day 1700–1850),
  each with state_variables populated
- cross_era_couplings: required if this card spans into DM
- inputs / outputs / constraints / signals / stresses / failure_modes / byproducts: 3–8 each
- state_variables: at least 6, drawn from Wave 0 canonical 23
- notable_instances: 3–8 (VOC, English East India Company, Hudson's Bay Company, …)

Forbidden:
- State-variable names outside Wave 0 canonical 23
- Setting gravitational_type directly (derived from coupling graph)
- stub_flag=False without ≥5 cross_era_couplings when cross-era applicable

Return strict JSON matching the schema. Mark every speculative field [EXTRAP].
```

Run in batches of 20 cards with deduplication on `id`. After generation:

1. **Resolve dangling couplings** — second pass creates stub cards (`stub_flag=True`) for unresolved coupling targets OR drops the coupling.
2. **Manual review of 10 random cards** before mass-loading — validation gate per original plan.
3. **Lineage-link audit** — every card with `succeeds` or `succeeded_by` must have its counterpart in the set (or in the stub queue). Lineage chains must close.
4. **Cross-era coupling audit** — every LM card must declare ≥3 couplings to still-active MM (or DM) machines per RESEARCH_AUDIT_BRIEF.md §2. Cards failing this gate go back for regeneration.

### Phase 2 — DuckDB + VSS + four-channel embeddings [SCAFFOLDED — Tier 1 + Tier 2 implementation in flight]

**Status (2026-05-27)**: Kedro project structure, DuckDB schema, three pipeline DAGs (`ingest_cards`, `embeddings`, `autoresearch`) all committed and visible in `kedro viz`. Library primitives split:

- ✓ `kg/init_db.py`, `kg/validate.py`, `kg/currency.py` implemented
- ✗ `kg/{shred, canonicalize, nodes, edges, kedro_datasets}.py` — **Tier 1, in flight as `feat/tier1-ingest`**
- ✗ `kg/temporal_walks.py` + `embeddings/{semantic, state, triple, graph}.py` — **Tier 2, next after Tier 1 merges**
- ✗ `pipelines/{ingest_cards, embeddings}/nodes.py` — wrappers, owned by their respective tiers

**See `docs/IMPLEMENTATION_TIERS.md` for the file-by-file implementation roadmap and acceptance criteria.** The design intent below is preserved for context.



**Storage schema**: see `docs/CARD_TO_KG.md` §11 for the full DuckDB schema (cards / snapshots / edges / nodes tables + six HNSW indices). Extends v1 with four embedding channels, time-varying coupling strengths via `strength_samples`, a separate `nodes` table for properties / places / snapshots / era-phase landmarks, and per-snapshot `state_emb`.

**Embedding pipelines (four channels; order matters — `graph_emb_*` depend on populated edges):**

Full spec in `docs/CARD_TO_KG.md` §9. Summary:

1. **`semantic_emb`** (768d) — `@cf/google/embeddinggemma-300m` via Cloudflare Workers AI over each card's `description` + concatenated coupling `observable_signal` + organizational_history notes (prose only). Batch size 16. ~pennies for 500 cards.
2. **`state_emb`** (53d) — deterministic per-snapshot vector: 23 normalized state vars + era one-hot + phase one-hot + `currency_index` + 23 mask bits. Lossless; **no bucketing of continuous values**. Stored per-snapshot AND on cards (latest snapshot).
3. **`triple_emb`** (128d) — TF-IDF over `(predicate, object)` bag → TruncatedSVD. Captures property-bundle signature.
4. **`graph_emb_now`** (64d) and **`graph_emb_causal`** (64d) — temporal random walks (CTDNE-style) over the unified RDF graph (cards + property nodes + snapshots + place nodes + era-phase landmarks). `now` uses only edges active at `ref_year=2026` and only starts walks from `is_currently_active` nodes (defunct machines appear as terminal destinations only). `causal` walks the full history with arrow-of-time monotonicity. Edge weights carry continuous state-var values losslessly. See `docs/CARD_TO_KG.md` §8.4.

Total per card: ~1077 floats ≈ 4.3 KB. For 500 cards: 2.1 MB. Five HNSW indices.

**Build-time analysis (audit gap 5 — state-variable orthogonality + property IDF):**
Once cards are loaded, compute empirical covariance of the 23 Wave 0 state variables across cards. Variables that always co-move add noise to state_emb without signal — candidates for PCA reduction OR dropping from state_emb (still kept in schema for human readability). The same per-predicate frequency distribution also feeds the IDF weighting and df-cutoff threshold for `graph_emb_*` construction (see `docs/CARD_TO_KG.md` §6) — one analysis serves both.

**Arrow-of-time as ingest invariant**: see `docs/CARD_TO_KG.md` §8.1. Ingest fails closed on temporal-causality violations (coupling t_from < src/dst t_active_start, etc.).

Persist DuckDB file to `data/prime_radiant.duckdb`. Done.

### Phase 3 — HippoRAG-lite retrieval (multi-view) [DEPENDS ON Tier 2 + Tier 3]

**Status (2026-05-27)**: deferred until the four embedding channels are populated (Tier 2). The retrieval layer ALSO depends on `tools/query.py` being implemented (Tier 3 — the 8 query tools the Gemma 4 reasoning loop calls). The design below was the v1 sketch using NetworkX PageRank; the actual implementation will use DuckDB VSS `array_cosine_distance` against the per-channel HNSW indices, with optional NetworkX expansion for path queries (`causal_path` tool). See `docs/CARD_TO_KG.md` §13.2.



The retrieval pattern is unchanged from v1; the novelty is the seed-selection layer. With three embedding spaces the retriever can either *blend* or *stage*.

```python
def retrieve(query: str, k_seed: int = 8, k_expand: int = 20, mode: str = "blended"):
    q_sem = embed_semantic(query)
    q_state = embed_state(query)    # if query carries era/phase/variable cues; else None
    if mode == "blended":
        # weighted-sum distance across embedding spaces
        seeds = duckdb.sql("...combined-distance query...").fetchall()
    elif mode == "staged":
        # seed via graph_emb (topology) → expand via semantic_emb
        ...
    G = load_edges_to_networkx()
    personalization = {s[0]: 1.0/len(seeds) for s in seeds}
    pr = networkx.pagerank(G, alpha=0.5, personalization=personalization)
    top = sorted(pr.items(), key=lambda x: -x[1])[:k_expand]
    return load_card_payloads([cid for cid, _ in top])
```

Multi-view blending modes are a Phase 4 autoresearch optimization target — different retrieval modes likely suit different prediction tasks (RESEARCH_AUDIT_BRIEF.md §6.4):
- Task (a) generate-stubs: graph_emb seed (topologically similar successors) → semantic_emb expand.
- Task (c) classify era/phase: state_emb-only retrieval (state-trajectory neighbors).
- Task (d) predict transition timing: state_emb trajectory match (similar phase-progressions).

### Phase 4 — Reasoning with primitive grammar [RUNTIME PARTIALLY IMPLEMENTED — see Tier 3 + Tier 4]

**Status (2026-05-27)**:
- ✓ Cloudflare Workers AI client (`cf_workers.py`, contract live-verified)
- ✓ Tool schemas (`tools/schemas.py`, 17 tools)
- ✓ Tool dispatcher (`tools/dispatcher.py`)
- ✓ Citation tools (`tools/citation.py`, all 7 `cite_*` implemented)
- ✓ Construction tools (`tools/construction.py`, propose / request / check)
- ✓ Drafter spawning infrastructure (`drafter/{spawn,registry}.py`)
- ✓ Query tools (`tools/query.py`) — Tier 3, landed `05752fd`
- ✗ Autoresearch loop (`pipelines/autoresearch/`) — **Tier 4**; judge rubric drafted 2026-07-06 (`phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`), implementation unblocked



In this section the system prompt will need to be iterated on using the autoresearch methodlogy: https://github.com/karpathy/autoresearch

We will have a specialised Opus model with details of the project to judge if the models' outputs are good for this we will need to define quality parameters which the Opus model will score against. We will optimize for maximum score. 

This needs further thinking and validation: The system prompt should include the idea that the AI may need to generate machine cards during thinking using sub-agents to be able to use the cards primitives. The idea is that the original Thinking with Visual Primitives paper uses vision models to draw bounding boxes around identified objects and then uses the boxes to be able to reason about the pictures. Such that items can be reliably counted etc. For our project we need a clear equivalent of this so that the model can think of the process in causal (or something similar like Bayesian) modes. Topological reasoning will be one of the key features for the prime radiant. Topology is important because where a machine can go, what resources our outputs it connects to and how it can evolve is deeply related to it's phase, state, location, and time-period. 

The rest of this section will need to be updated once we identify the best approach. The best approach itself may need autoresearch style optimization where we try many different ideas and see what works the best. 

**Convergence note (post-RESEARCH_AUDIT_BRIEF.md, refined 2026-05-27).** Open questions from the early paragraphs have resolved as follows:

- **Bounding-box equivalent**: the **transition trace** plus the **diffusion path** — `<|trace|>` localizes a single machine's evolution through state-embedding space; `<|diffusion|>` localizes a propagation chain through time and intermediate machines (the zero-from-India-to-Europe pattern). Together they replace the visual paper's static spatial reasoning with civilizational *space-time* reasoning.
- **Topological reasoning is first-class via four embedding channels** (semantic + state + triple + graph_now + graph_causal — see `docs/CARD_TO_KG.md` §9). Each channel surfaces a different signal; retrieval mode picks per task. Temporal random walks (CTDNE-style) respect arrow-of-time; place nodes capture geographic clustering.
- **Prediction-task modes** are fixed in RESEARCH_AUDIT_BRIEF.md §6.4: (a) generate stubs, (b) score plausibility, (c) classify era/phase, (d) predict transition timing. Autoresearch optimizes a weighted aggregate.
- **Machine generation during thinking** concretizes as a two-tier construction tool family (`docs/CARD_TO_KG.md` §13.3 + §14): `propose_machine_stub` (sync, inline, minimum-fields-only) for mid-reasoning gap filling; `request_card_draft` (async, spawns a `supacode tab new -i 'claude --dangerously-skip-permissions ...'` drafter subagent) for fully-grounded candidate cards. The same infrastructure feeds autoresearch training data: hold out post-pivot cards as ground truth, predict from pre-pivot subgraph, score by semantic + structural + capability similarity.
- **Framework-native generators** (heretic-finder, bug→feature, Hidalgo-lifted machine adjacency) from Wave 6 provide the **causal kernel** for stub generation — the LLM doesn't free-associate; it runs typed generation procedures grounded in the schema.

The autoresearch judge rubric was user-owned until 2026-07-06, when the user authorized Claude (Fable 5) to draft it. **v0.1 lives at `phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`** — pending user review of its §9 decision points, but Tier 4 implementation may proceed to that spec.

**Reasoning runtime** (committed 2026-05-27, contract live-verified): `@cf/google/gemma-4-26b-a4b-it` via Cloudflare Workers AI. Picked over local Gemma 3 4B for multi-turn agentic loops: τ2-bench 86.4% (Gemma 4 family) vs 6.6% (Gemma 3 family); native tool-call protocol exposed by CF as OpenAI Chat Completions (vLLM); Apache 2.0. Latency ~1-2 min per 5-turn query at $0.002/query.

**System prompt** instructs the model to use the tool-call protocol (citation / query / construction families, 17 tools total) from `docs/CARD_TO_KG.md` §13. Three interaction modes route to different prompt scaffolds:

- **Query mode**: user asks "explain how Venice 1500 became dusk by 1700"; dispatcher retrieves initial subgraph; model iteratively calls `query_neighbors`, `causal_path`, `retrieve_similar` while reasoning with `cite_*` calls.
- **Story mode** (Calvino layer): user picks `(era, year, city, POV)`; system retrieves cards active in that cell via `cards_active_at(...)`; model generates story constrained by retrieved context; narrator chosen by era.
- **Cross-era prediction mode** (headline): user picks an MM-Day or DM-Day card-set; dispatcher retrieves surrounding subgraph; model emits `propose_machine_stub` and/or `request_card_draft` calls for predicted successors, each accompanied by `cite_trace` + `cite_diffusion` justifications. Opus judge scores per RESEARCH_AUDIT_BRIEF.md §6.4 tasks (a) + (b).

Parser / dispatcher (`src/prime_radiant/tools/dispatcher.py`) handles Gemma 4's native tool-call envelope, validates against the per-tool JSON Schema (`src/prime_radiant/tools/schemas.py`), routes to citation / query / construction implementations, formats responses. Validation rules per `docs/CARD_TO_KG.md` §13: unresolved card refs in `cite_machine` flagged as hallucination; `cite_diffusion` paths checked for temporal monotonicity; `propose_machine_stub` payloads validated against the schema's stub-validity subset and appended to `proposals/stubs/` with `stub_lifecycle="proposed"`.

### Phase 5 — Cross-era smoke test [NOT STARTED]

**Status (2026-05-27)**: depends on Phases 2, 3, 4 completing. The three scripted runs below are the v1 spike specification; Phase 5 will reuse them once Tier 1 + Tier 2 + Tier 3 land.



Three scripted runs replace the original Venice/Delhi pair:

1. `python -m prime_radiant.predict_emergences --from-set "MM-industrial+DM Day stubs" --target-era LM --target-year 2050 --k 5`
   - **Pass criterion**: model emits 5 `<|new_machine|>` stubs with `class_or_instance="class"`, each `stub_flag=True`, ≥1 `cross_era_coupling` back to source set, ≥1 state_variable populated, and a `<|trace|>` justifying the prediction.
   - **Quality gate (Opus judge)**: 3 of 5 stubs score ≥0.5 plausibility (RESEARCH_AUDIT_BRIEF.md §6.4 task (b)). Recalibrate tolerance against Wave 7 `cross-era-validation-scorecard` once landed.

2. `python -m prime_radiant.classify_artifact --card-ids <list-of-10>` (artifact-typology classification)
   - **Pass criterion**: model classifies each as `live | energetic_zombie | intelligent_ghost | ennervated_necromancy` with a `<|trace|>`-backed rationale.
   - **Quality gate**: ≥7/10 match human-labeled ground truth (the 10 cards have known `artifact_type` from Phase 1).

3. `python -m prime_radiant.story --era=divergence --year=2026 --pov=chronicler` (legacy Calvino-layer demonstration)
   - **Pass criterion**: story is recognizably constrained by the retrieved subgraph (3+ machine-states reflected in prose); ≤1 unresolvable `<|machine|>` reference per response.

**Fail criteria** (any of):
- Hallucination rate >25% (unresolvable card refs from `cite_machine`).
- Generation latency >5 min per 5-turn response.
- Test 1: <2/5 stubs pass plausibility gate.
- Test 2: <5/10 classification accuracy.

Failures route to: tool-call schema tightening (`docs/CARD_TO_KG.md` §13), retrieval-mode change (channel weights in Phase 3), or prompt-variant iteration (autoresearch loop in Phase 4 — see `docs/CARD_TO_KG.md` §14.3).

**Venice 1500→1600 as schema-instantiation test** (kept from the original spike, demoted from primary validation): one worked-example card per the Phase 0 decision gate, plus a single `<|trace|>` test that the model can emit Venice's MM-Day → MM-Dusk transition. This is a smoke test for the schema, not validation of cross-era prediction.

---

## 3. Tech stack (committed)

| Concern | Choice | Why |
|---|---|---|
| Storage | DuckDB + VSS | One file; vectors + relational + JSON in one engine. Local. |
| Semantic embeddings | `@cf/google/embeddinggemma-300m` via Cloudflare Workers AI | 768d, MRL-truncatable, ~pennies for 500-card ingest. **Cloudflare-only stack since 2026-05-27.** |
| State embeddings | Deterministic 53d vector: 23 normalized state vars + era + phase one-hot + currency_index + mask bits | No model; lossless; per-snapshot. See `docs/CARD_TO_KG.md` §7. |
| Triple embedding | TF-IDF over (predicate, object) bag → TruncatedSVD to 128d | Pure structural signature; cheap; easier to drop than retrofit. |
| Graph embeddings | Temporal node2vec walks (CTDNE-style) × 2 channels (`now` + `causal`), 64d each | Respects arrow-of-time. See `docs/CARD_TO_KG.md` §8.4. |
| Bulk card gen | Claude Sonnet via API | High-throughput for 200–500 cards × multi-snapshot. |
| Reasoning (LLM) | `@cf/google/gemma-4-26b-a4b-it` (MoE, 3.8B active, Apache 2.0) via Cloudflare Workers AI | OpenAI Chat Completions wire format (vLLM); native tool-call protocol; τ2-bench 86.4% vs 6.6% Gemma 3 family; ~$0.002 per 5-turn query. Live-verified 2026-05-27. |
| Autoresearch judge | Claude Opus via API | High capability for plausibility scoring across 4 tasks. |
| Card drafter | Spawned `claude --dangerously-skip-permissions` subagents via `supacode tab new` in dedicated worktrees | Async deep card generation. See `docs/CARD_TO_KG.md` §14.2. |
| Graph | NetworkX (in-memory) + custom temporal-walk generator (~150 LOC) | 200–500 nodes is trivial; vanilla node2vec libs don't support temporal walks. |
| Pipeline | Kedro | Declarative DAG; nodes per `docs/CARD_TO_KG.md` §12. |
| Schema | Pydantic v2 | JSON-schema export feeds card-gen prompt. |
| Language | Python 3.13+ via uv | Per CLAUDE.md. |

Repo layout (revised):
```
prime-radiant/
├── schema.py                         # Pydantic models (Phase 0)
├── seeds/
│   ├── mm_dawn_day.txt               # hand-curated seed concept lists
│   ├── lm_dawn.txt
│   └── instances.txt                 # singularly-load-bearing instances (Wikipedia, …)
├── docs/
│   ├── CARD_TO_KG.md                 # authoritative spec for ingest pipeline + tool layer
│   └── CARD_TO_KG_QUESTIONS.md       # append-only ambiguity log
├── kg/                               # alias files + blocklist + manual-review queues
│   ├── aliases/                      # authors.yaml, tools.yaml, commodities.yaml
│   └── blocklist_predicates.yaml
├── conf/                             # Kedro config (base/parameters.yml, base/catalog.yml)
├── conf/                             # Kedro config (Kedro convention)
│   ├── base/
│   │   ├── catalog.yml + parameters.yml + blocklist_predicates.yaml
│   │   └── aliases/{authors,tools,commodities}.yaml
│   └── local/credentials.yml.example
├── data/                             # Kedro layered convention
│   ├── 01_raw/cards/                 # source YAML Machine Cards
│   ├── 02_intermediate/ … 07_model_output/   # pipeline-stage outputs
│   ├── 08_reporting/                 # prime_radiant.duckdb + embeddings_manifest.json
│   ├── manual_review/                # operator queues
│   └── reasoning_traces/             # one JSONL per response (cite_* claims)
├── src/                              # Kedro src/ layout
│   └── prime_radiant/
│       ├── __main__.py + settings.py + pipeline_registry.py    # Kedro entry points
│       ├── pipelines/                # 3 Kedro pipelines (find_pipelines auto-discovery)
│       │   ├── ingest_cards/{nodes.py, pipeline.py}
│       │   ├── embeddings/{nodes.py, pipeline.py}
│       │   └── autoresearch/{nodes.py, pipeline.py, assemble_training_data.py}
│       ├── kg/                       # library: shred, canonicalize, edges, temporal_walks, currency, validate, init_db
│       ├── embeddings/               # library: semantic, state, triple, graph
│       ├── cf_workers.py             # Cloudflare Workers AI client (OpenAI Chat Completions)
│       ├── tools/                    # runtime: schemas (17 tools), dispatcher, citation, query, construction
│       ├── drafter/                  # runtime: spawn + registry + prompt_template
│       ├── schema.py + validators.py
│       └── generate.py               # Phase 1: bulk card gen via Sonnet
├── proposals/                        # stubs/ + drafts/ + reviewed/ + draft_registry.jsonl
└── research/                         # populated by background agents
```

Detailed layout + module contracts in `docs/CARD_TO_KG.md` §15. Visualise the pipeline DAG with `uv run kedro viz` (web UI at http://127.0.0.1:4141).

---

## 4. What's deferred (and why)

| Deferred | Why | When |
|---|---|---|
| ROLAND-style snapshot GNN training | Needs ~5k+ labeled transition pairs; we'll have 200–500 cards × ~3 snapshots ≈ 600–1500 snapshots. The autoresearch loop may surface learnable signal sooner. **JEPA-style latent prediction over the existing five embedding channels is the proposed lighter-weight alternative — see `docs/JEPA_APPROACH.md` for tiered approach + reading list.** | Promote to **Phase 4.5** if Phase 5 cross-era smoke tests pass marginally but plausibility scores cluster around chance. |
| metapath2vec / heterogeneous-graph embeddings (HIN2Vec) | Standard weighted temporal node2vec (`docs/CARD_TO_KG.md` §8.4) is the v0.1 choice; upgrade only if `graph_emb_*` underperforms property-similarity queries. | Phase 4.5 if needed |
| Full CTDNE with Hawkes-process intensity | Monotone-time random walks give most of the signal at v0.1 fidelity. | Phase 4.5 |
| Full SFT / RL / RFT on tool-call protocol | Needs cold-start traces we don't yet have. Autoresearch (`docs/CARD_TO_KG.md` §14.3) is the v0.1 substitute. | After Phase 4 autoresearch yields ~2k high-quality traces. |
| Multi-agent debate for edit validation | Not needed for current scope. | When stepping the simulator forward in time. |
| Backward simulation validation (1500→1600 Italy) | Demoted to schema-instantiation test (Phase 0 worked example + Phase 5 trace test). | After cross-era prediction validates. |
| Visualization UI (stratigraphic atlas, mappamundi, etc.) | Backend first. | Next sprint. |
| Custom tokenizer additions for tool-call tokens | Gemma 4's native protocol already has trained logit bias — no custom tokens needed for v0.1. | Only if benchmarks show emission-token cost is binding. |
| Explicit `adaptation_events[]` backfill across cards | `currency_index` derives signal from existing fields (`tool_set_generations`, `organizational_history`, `notable_instances`); backfill is nice-to-have, not blocking. | Phase 1.5 if Phase 5 currency discrimination is weak. |
| Drafter subagent self-refinement loop | v0.1 drafters output once and exit; operator-reviewed. | After autoresearch matures. |
| `Agent`, `HistoryMachine` types | Not on critical path. | When needed. |

---

## 5. Concrete risks

1. **Schema instability** — if we don't pin before card-gen, every batch will diverge. Mitigation: Phase 0 ends with *three* hand-validated worked cards (was one); schema is frozen before Phase 1.
2. **Card-gen LLM hallucinating couplings (especially cross-era)** — Sonnet will gladly invent. Mitigation: two-pass generation (cards first, then resolve+validate); cross-era couplings audited specifically (every LM card ≥3 to MM/DM).
3. **Channel disagreement across four embedding spaces** — semantic / state / triple / graph_now / graph_causal may rank neighbors differently. Each is *intended* to surface a different signal (narrative similarity, state-trajectory similarity, property-bundle signature, current relational position, diffusion-respecting historical position). Mitigation: spot-check by clustering each (semantic → ~3 era clusters; state → ~9 era×phase clusters; graph_now should concentrate active-2026 cards; graph_causal should tighten lineage families; triple should split on property bundles). If clusters look wrong, tune IDF cutoff or temporal-walk parameters before any architectural change. See `docs/CARD_TO_KG.md` §9.
4. **Reasoning model drift from tool-call protocol** — Gemma 4 has trained logit bias for its native `<|tool_call|>` envelope and CF wraps it in OpenAI shape, but the model can still emit malformed JSON-string arguments mid-loop. Mitigation: dispatcher returns structured errors that the multi-turn loop can recover from (the model sees the error in the next `tool` message and self-corrects). Fallback: tighter system-prompt few-shot priming via the autoresearch loop.
5. **Classes-vs-instances granularity wrong** — too-coarse classes obscure prediction signal; too-fine instances explode the catalog. Mitigation: start with ~60 classes + ~20 instances; review after the first Phase 1 batch (80 cards); revise granularity rule if cards feel redundant or under-specified.
6. **Phase-snapshot generation expensive** — every card carries multiple snapshots, each with full state. Mitigation: snapshots can be sparse (phase boundaries + 1 mid-phase point); LLM generates 2–4 snapshots per card by default.
7. **Cross-era coupling graph too dense** — if every LM card has 5+ MM couplings, temporal random walks lose focus. Mitigation: per-card upper bound (≤8 cross_era couplings) + IDF edge-pruning pass at graph_emb construction.
8. **Time-topology edge cases** — defunct-but-influential machines (e.g., French Revolutionary State 1799 with adapted_inheritance to GDPR 2018+) currently appear as terminal-only destinations in `graph_emb_now` per the walk-start asymmetry rule (`docs/CARD_TO_KG.md` §8.4). Mitigation: monitor Phase 5 — if these machines cluster incorrectly, refine the rule. Tracked as open question in CARD_TO_KG §17.
9. **Cost overrun on card-gen** — at Sonnet rates, 500 cards × ~3k output tokens × multi-snapshot ≈ $20–40. Hard cap removed but worth tracking; switch to Haiku if it balloons. Cloudflare inference (embedding + reasoning) is pennies — not a meaningful cost line.

---

## 6. First concrete action (where the next agent picks up)

**As of 2026-05-27 the project is past Phases 0 and 1.** Schema is pinned, 209 cards live, Kedro structure committed, runtime layer ~80% done. The next concrete action depends on what you want to ship:

### If you want to get a `kedro run` working end-to-end (most likely)

**Start at `docs/IMPLEMENTATION_TIERS.md`.** It is the file-by-file roadmap. Implement tiers in this order:

1. **Tier 1** — gates `kedro run --pipeline=ingest_cards`. Implementation is in flight on branch `feat/tier1-ingest` (worktree `pr-tier1-ingest`); check `/tmp/pr-tier1-ingest-DONE.txt` for completion. If that branch has landed on main, jump to Tier 2.
2. **Tier 2** — gates `kedro run --pipeline=embeddings`. ~500 LOC across `kg/temporal_walks.py` + `embeddings/{semantic,state,triple,graph}.py` + the pipeline wrapper. After this tier, every card has all 5 embedding channels populated and the KG is queryable.
3. **Tier 3** — gates the multi-turn Gemma 4 reasoning loop. Implements `tools/query.py` (8 stubs). Can run in parallel with Tier 2 since it touches only one file.
4. **Tier 4** — gates `kedro run --pipeline=autoresearch`. **Blocked on the user-owned judge rubric** per §4 below — do not invent it.

Each tier in `IMPLEMENTATION_TIERS.md` carries acceptance criteria; a tier is done when those pass.

### If you want to refine the doc / fix a Q5/Q6-style spec gap

`docs/CARD_TO_KG_QUESTIONS.md` is the append-only ambiguity log. Q5/Q6 (Fed 1913 lineage data gap + `preceded_by` naming) are open and have two possible resolutions (data fix vs. spec extension). Either is acceptable; pick one and execute, then mark the question resolved.

### If you want to extend the card corpus

The Phase 1 prompt template (further down) is still the reference. Drafter subagent infrastructure (`src/prime_radiant/drafter/`) lets the reasoning loop spawn supacode subagents to draft new cards; this is also the autoresearch training-data assembly mechanism (see Tier 4).

### Dispatching parallel work

Always use **worktrees, not tabs in the shared working tree** (the rule codified in CLAUDE.md after the 2026-05-27 contention incident). Pattern:

```sh
supacode repo worktree-new --branch feat/<name> --base main --name pr-<name>
supacode tab new -w "<worktree-id>" -i 'claude --dangerously-skip-permissions "$(cat /tmp/pr-<name>-prompt.txt)"'
```

Each agent writes `DONE` to `/tmp/pr-<name>-DONE.txt` when complete; the orchestrator closes the tab.

---

## 7. Open design questions surfaced by Phase −1 closure (2026-05-25)

Two forward-looking design questions surfaced by Wave 7 cross-era-validation-scorecard + phase-overlap-mechanics; recorded here so they don't get lost between Phase −1 close and the Phase 5 / autoresearch work where they bite.

### 7.1 Reverse `substrate_jump` detection (corporeal+animate target era)

**Surfaced by**: scorecard P3 (rewilding network 2040 hold-out) + phase-overlap-mechanics §7 open questions.

The `framework-native-generators` machine-space-adjacency predicate was designed for the dominant cross-era direction: MM corporeal → DM incorporeal (Standard-Oil → AWS, broadcast → social platform, etc.). The reverse direction — **DM incorporeal knowledge → LM corporeal+animate primary substrate** (conservation-science → rewilding-project-network; cloud compute → permacomputing collectives) — under-performs adjacency: ω(conservation-science, rewilding-network) ≈ 0.35, barely above θ=0.30; ω(hyperscaler-cloud, permacomputing) ≈ 0.15, a peripheral trap.

**Question**: Does the generator policy get a dedicated reverse-substrate-jump pathway (separate adjacency matrix over corporeal+animate `machine_type` targets, scoring shared *substrate*-features rather than coupling-features), or is this absorbed via autoresearch prompt-variant search (a prompt that lifts heretic-finder weight when target `machine_type ∈ {corporeal, corporeal+animate}` and source `machine_type=incorporeal`)?

**Where it bites**: Phase 5 LLM edit agent's per-tick reasoning; Phase 4 autoresearch optimization signal.

### 7.2 Adjacency peripheral-trap composite re-weighting (heretic-fires + low-ω rule)

**Surfaced by**: scorecard H5 (Bitcoin MM→DM hindcast FAIL, BS=0.2025; ω(central-bank-fiat, bitcoin) ≈ 0.15) + P5 (permacomputing same pattern).

The current composite generator policy (`framework-native-generators §4`) uses weights 40% heretic-finder / 25% bug→feature inverter / 35% adjacency for task (a) generate-stubs. When heretic-finder fires AND ω < 0.30 (peripheral trap), adjacency drags the composite confidence down on items that other generators agree are likely. The Wave 7 scorecard recommends a conditional re-weighting: when heretic-finder fires AND ω < 0.30, reduce adjacency weight to ≤15% and lift heretic-finder to ≥50%.

**Question**: Bake the conditional re-weighting into the composite policy now (v0.1.1) and ship Phase 5 with the patched weights, OR leave the v0.1 weights as-is and let the Phase 4 autoresearch loop discover the re-weighting through prompt-variant search? Argument for baking it in: H5 + P5 are concrete failure cases with a known fix; shipping with a known-broken composite wastes autoresearch iterations re-discovering it. Argument against: autoresearch loop is *designed* to discover prompt-level optimizations; pre-empting it removes a known-good calibration signal.

**Where it bites**: Phase 5 first run; Phase 4 autoresearch iteration count to convergence.

---

## Reading priority for the next-session agent

If you're picking this up in a fresh session, read in this order:

1. This file — especially **TL;DR + the "Current state" block + §6**. The "Current state" block tells you exactly where the project stands today and which doc owns "what to do next".
2. `docs/IMPLEMENTATION_TIERS.md` — **the implementation roadmap** (Tiers 1–4). If you're picking up to make `kedro run` work end-to-end, this is your starting point.
3. `docs/CARD_TO_KG.md` — **authoritative for ingest pipeline + KG topology + tool-call protocol + machine-proposal lifecycle**. Supersedes the inline schema/embedding/grammar specs that used to live in this file's §1, §2, §4. (Added 2026-05-27.)
4. `docs/CARD_TO_KG_QUESTIONS.md` — append-only ambiguity log; Q1+Q3 resolved 2026-05-27.
5. `WHAT_THIS_IS.md` — project vision in non-technical prose.
6. `RESEARCH_AUDIT_BRIEF.md` — live spec for the cross-era reframe; §6 clarification axes are load-bearing.
7. `research/PROGRESS.md` — live wave status.
8. `research/SYNTHESIS.md` — schema baseline (§2); validation scorecard (§5, Venice-only, superseded by Wave 7).
8. Wave 6 findings (when accepted):
   - `research/01-ontology/cross-era-coupling-typology/findings.md`
   - `research/01-ontology/machine-substitution-lineage/findings.md`
   - `research/02-causal-substrate/framework-native-generators/findings.md`
   - `research/09-atlas/dm-mm-industrial-stubs/findings.md` (esp. §3.1 + §3.2)
9. `research/00-world-machines-eras/findings.md` — parent frame; 23 canonical state variables.
10. `research/01-ontology/bryant-onto-cartography/findings.md` (v2) — Machine/Place/Path/Throughput substrate.
11. `Prime Radiant.md` — 2-minute Asimov-frame essay.
12. ~~`chat_transcript.md`~~ — **archived as superseded 2026-05-24** (now at `archive/chat_transcript.md`). Do not seed schema design from this file.
13. `2026-04-27.md` — long PRD; **journal exception**; only the **Gap Analysis** section is still current.
14. `research/papers/jiang_2024_hipporag.pdf` — retrieval pattern for Phase 3.
15. `research/papers/gkountouras_2024_language-agents-meet-causality.pdf` — blueprint for the trained-dynamics extension (Phase 4.5).

**Note (2026-05-27)**: Phase 0 (schema pin) and Phase 1 (card bootstrap) are complete. Wave 6 closed; schema lives in `src/prime_radiant/schema.py`. If you are picking this up, your next concrete action is in **§6 "First concrete action"** above — which points at `docs/IMPLEMENTATION_TIERS.md` as the implementation roadmap.
