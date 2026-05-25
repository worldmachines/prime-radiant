# Prime Radiant — Plan (cross-era prediction reframe, v2)

**Date**: 2026-05-23 (v2 rewrite, supersedes 2026-05-22 Venice-MVP draft).
**Author**: planning pass after project reframe. Reads `WHAT_THIS_IS.md` (vision), `RESEARCH_AUDIT_BRIEF.md` (live spec), `research/SYNTHESIS.md` §2 (schema baseline, being extended not replaced), `research/PROGRESS.md` (wave status). Pending Wave 6 / Wave 7 outputs are gating dependencies.
**Status**: technical plan v2. Supersedes the original Venice-MVP draft (2026-05-22) and the spike spec in `2026-04-27.md`. The "one day" time-cap and the $5–$15 budget caps are dropped per user direction — build to fit the right design.

---

## TL;DR

1. The Prime Radiant is a **cross-era prediction simulator** for civilizational machinery (MM → DM → LM). See `WHAT_THIS_IS.md` for the project's vision; see `RESEARCH_AUDIT_BRIEF.md` for the live spec. **Venice 1500→1600 has been demoted** from primary spike target to schema-instantiation test — it survives as one worked example, not the validation anchor.
2. **No time or budget cap.** The original "built in one day" envelope was an artifact of an underspecified MVP. Scope is allowed to expand to fit the right design.
3. The system is **"Thinking with Machine Primitives"** — the civilizational analogue of DeepSeek's *Thinking with Visual Primitives*. The Machine Card (a *class* of civilizational machine, with phase-snapshot trajectories) is the minimal unit of thought; the LLM cites and composes cards inline while it reasons. A new `<|trace|>` primitive carries cross-phase / cross-era transition reasoning.
4. The deliverable is a **retrieval-augmented reasoning stack** over hand-curated Machine Cards, augmented with **multi-view embeddings** (semantic + state + graph) and an **autoresearch-style optimization loop** for the reasoning system prompt. A trained dynamics model (ROLAND-style snapshot GNN over the populated graph) is no longer a separate "next session" — it's the natural extension once the prediction signal is strong enough.
5. Stack: **DuckDB + VSS** (storage + three HNSW indices over multi-view embeddings), **embeddinggemma-300M** (semantic), deterministic derivation for **state_emb** (~50d), **node2vec** for **graph_emb** (~64d), **Gemma 3 4B** (local reasoning), **Claude Sonnet** (bulk card generation), **Claude Opus** (autoresearch judge).
6. Data target: **200–500 Machine Cards** (revised from 360), **classes-first** (joint-stock company as the class; VOC / BlackRock as `notable_instances`), with **phase-indexed snapshot trajectories** within cards and **lineage links** (`identity_lineage_id` + `succession_type`) between cards when typology breaks. ~80 of the cards come from `research/09-atlas/dm-mm-industrial-stubs/findings.md` (Wave 6, in flight); the remainder are hand-curated.
7. **⚠️ Phase 0 is BLOCKED on Wave 6 research.** Specifically: `cross-era-coupling-typology`, `machine-substitution-lineage`, `framework-native-generators`, `dm-mm-industrial-stubs` (incl. its schema-stress report §3.1 / §3.2). Wave 7 (cross-era-validation-scorecard, phase-overlap-mechanics, mesa-boundary-renegotiation) extends Phase 5 and gates a SYNTHESIS v2. See `research/PROGRESS.md` for live status and §2 "Phase −1" below.

---

## 1. Core insight: machine primitives, LLM cites while it reasons

The visual-primitives paper (DeepSeek, 2026) demonstrates that interleaving typed structural markers *inside* the chain-of-thought — rather than post-hoc — produces frontier-competitive reasoning at a fraction of the token budget. The model learns to *cite the world while it reasons about it*. We inherit the pattern but swap the domain entirely: we are not pointing at pixels, we are citing civilizational machines.

Prime Radiant defines its own primitive grammar drawn from the chat-transcript ontology (Machine, Coupling, Signal, Stress, Transition, Failure mode) plus a Trace primitive for cross-era reasoning. The model reasons by emitting these tagged tokens inline:

| Token | Purpose | Example |
|---|---|---|
| `<\|machine\|>CARD-ID<\|/machine\|>` | cite an existing machine card | `<\|machine\|>JSC-MERCANTILE<\|/machine\|>` |
| `<\|coupling\|>SRC→DST:KIND<\|/coupling\|>` | assert a relation between two machines | `<\|coupling\|>VOC→DUTCH-STATE:supplies<\|/coupling\|>` |
| `<\|signal\|>METRIC@CARD-ID:VALUE<\|/signal\|>` | cite a measurable trace from a machine | `<\|signal\|>print_titles_per_capita@PRINTING-PRESS:0.2@1600<\|/signal\|>` |
| `<\|stress\|>KIND@CARD-ID<\|/stress\|>` | name a pressure on a machine | `<\|stress\|>ottoman_trade_disruption@VENICE-MARITIME<\|/stress\|>` |
| `<\|transition\|>SRC→DST@YEAR<\|/transition\|>` | assert a regime change between machines | `<\|transition\|>MM-DAY→MM-DUSK@2000<\|/transition\|>` |
| `<\|trace\|>CARD-ID:phase1@year1→phase2@year2→...<\|/trace\|>` | assert a phase / cross-era trajectory for a machine; can predict next snapshot or next-in-lineage successor | `<\|trace\|>JSC-MERCANTILE:mm-day@1700→mm-dusk@1850→succeeded-by:JSC-INDUSTRIAL@1850<\|/trace\|>` |
| `<\|new_machine\|>{...JSON...}<\|/new_machine\|>` | propose a card stub for a machine not yet in the graph | (JSON matching the `MachineCard` stub-validity subset from Phase 0) |

Mapping back to the source paper: their `<|box|>` localizes objects in pixel space; our `<|machine|>` localizes operations in civilizational space; our `<|trace|>` localizes *operations through time* (the visual paper has no direct equivalent because pixels don't evolve along a phase lifecycle). The seven primitives mirror the load-bearing kinds in the chat-transcript ontology plus the Wave 6 phase-trajectory machinery.

| Visual paper element | Prime Radiant element |
|---|---|
| ViT extracts spatial features | Frozen `embeddinggemma-300M` extracts card semantics (`semantic_emb`) |
| Spatial coords normalized 0–999 | (era, phase, year, place, motor) coordinates + `state_emb` (~50d typed vector) + `graph_emb` (~64d topological) |
| Cold-start tasks: counting, spatial reasoning, maze nav | Cold-start tasks (per RESEARCH_AUDIT_BRIEF.md §6.4): (a) generate-stubs for cross-era emergences (primary); (b) score plausibility of candidate cards (primary eval); (c) era/phase classification; (d) transition-timing prediction |
| Post-training: SFT → RL → RFT → distillation | Same pipeline once enough cold-start traces exist. The autoresearch loop in Phase 4 is our closest pre-RL approximation (prompt-variant search against an Opus judge). |

For the current build phase we cannot run full SFT+RL+RFT. We **simulate** the pattern with prompting + retrieval + autoresearch: the LLM is instructed to use the primitive grammar, we parse emitted primitive spans back into structured artifacts, and an Opus judge scores outputs against the four prediction tasks. Real token-level fine-tuning lands once we have ~2k high-quality cold-start traces from the autoresearch loop.

---

## 2. Phases

Phase numbering preserved from v1 for continuity. Time budgets dropped throughout — phases gate on artifact quality, not wall-clock.

### Phase −1 — Consume background research [GATE on Phase 0]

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

### Phase 0 — Pin the schema [BLOCKING on Phase −1]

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

### Phase 1 — Bootstrap 200–500 cards [BLOCKING on Phase 0]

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

### Phase 2 — DuckDB + VSS + multi-view embeddings

The DuckDB schema below replaces v1's single-embedding column with three (semantic + state + graph) and adds a per-snapshot table:

```python
duckdb.sql("INSTALL vss; LOAD vss;")
duckdb.sql("SET hnsw_enable_experimental_persistence = true;")

duckdb.sql("""
CREATE TABLE cards (
  id                  VARCHAR PRIMARY KEY,
  class_or_instance   VARCHAR,
  parent_machine      VARCHAR,
  name                VARCHAR,
  description         VARCHAR,
  identity_lineage_id VARCHAR,
  succession_type     VARCHAR,
  succeeds            VARCHAR,
  succeeded_by        VARCHAR,
  payload             JSON,            -- full Pydantic dump for round-trip
  semantic_emb        FLOAT[768],
  state_emb           FLOAT[50],       -- normalized state_variables + phase one-hot
  graph_emb           FLOAT[64]        -- node2vec over coupling graph
);
CREATE TABLE snapshots (
  card_id             VARCHAR REFERENCES cards(id),
  era                 VARCHAR,
  phase               VARCHAR,
  year_from           INTEGER,
  year_to             INTEGER,
  state               JSON,            -- full MachineState dump
  PRIMARY KEY (card_id, era, phase, year_from)
);
CREATE TABLE edges (
  src                 VARCHAR REFERENCES cards(id),
  dst                 VARCHAR REFERENCES cards(id),
  kind                VARCHAR,
  coupling_type       VARCHAR,         -- includes cross-era enum
  strength            FLOAT,
  t_from              INTEGER,
  t_to                INTEGER
);
CREATE INDEX cards_sem_hnsw   ON cards USING HNSW (semantic_emb);
CREATE INDEX cards_state_hnsw ON cards USING HNSW (state_emb);
CREATE INDEX cards_graph_hnsw ON cards USING HNSW (graph_emb);
""")
```

**Embedding pipelines (order matters — graph_emb depends on populated edges):**

1. **`semantic_emb`** — embeddinggemma-300M via `llama-cpp-python` over each card's `description`. Local-only. ~300 cards × ~250 tokens → <10 min on Apple Silicon.
2. **`state_emb`** — deterministic: normalize each of the 23 Wave 0 state variables to [0,1] (per-variable ranges from SYNTHESIS §3); concatenate with a 3-element era one-hot + 3-element phase one-hot (+ optional substrate one-hot). Result ~50d. Computed per card from the *latest* snapshot. Per-snapshot state_emb stored inside `snapshots.state`.
3. **`graph_emb`** — node2vec over the populated coupling graph (use the `node2vec` Python package). ~64d. Recompute after all cards generated and edges resolved.

**Build-time analysis (audit gap 5 — state-variable orthogonality):**
Once cards are loaded, compute empirical covariance of the 23 Wave 0 state variables across cards. Variables that always co-move add noise to state_emb without signal — candidates for PCA reduction OR dropping from state_emb (still kept in schema for human readability). Run this analysis BEFORE finalizing state_emb dimensionality.

Persist DuckDB file to `data/prime_radiant.duckdb`. Done.

### Phase 3 — HippoRAG-lite retrieval (multi-view)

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

### Phase 4 — Reasoning with primitive grammar

In this section the system prompt will need to be iterated on using the autoresearch methodlogy: https://github.com/karpathy/autoresearch

We will have a specialised Opus model with details of the project to judge if the models' outputs are good for this we will need to define quality parameters which the Opus model will score against. We will optimize for maximum score. 

This needs further thinking and validation: The system prompt should include the idea that the AI may need to generate machine cards during thinking using sub-agents to be able to use the cards primitives. The idea is that the original Thinking with Visual Primitives paper uses vision models to draw bounding boxes around identified objects and then uses the boxes to be able to reason about the pictures. Such that items can be reliably counted etc. For our project we need a clear equivalent of this so that the model can think of the process in causal (or something similar like Bayesian) modes. Topological reasoning will be one of the key features for the prime radiant. Topology is important because where a machine can go, what resources our outputs it connects to and how it can evolve is deeply related to it's phase, state, location, and time-period. 

The rest of this section will need to be updated once we identify the best approach. The best approach itself may need autoresearch style optimization where we try many different ideas and see what works the best. 

**Convergence note (post-RESEARCH_AUDIT_BRIEF.md).** Several open questions from the paragraphs above have since resolved:

- The bounding-box equivalent for civilizational reasoning is **the transition trace** — a sequence of phase-snapshot points (or lineage-linked card transitions) through state-embedding space. A new `<|trace|>` primitive carries this reasoning move (added to the grammar block below).
- Topological reasoning is now first-class via three embedding spaces (semantic + state + graph, Phase 2). The model can be prompted to reason in any combination by varying retrieval mode (Phase 3).
- The four prediction-task modes are fixed in RESEARCH_AUDIT_BRIEF.md §6.4: (a) generate stubs (primary capability), (b) score plausibility (primary eval), (c) classify era/phase (sub-eval), (d) predict transition timing (sub-eval). The autoresearch loop optimizes a weighted aggregate over these.
- "Generate machine cards during thinking using sub-agents" concretizes as: the LLM emits `<|new_machine|>` stubs inline (cheap, minimum-fields-only per the Phase 0 stub-validity gradient); a separate downstream pass (or a Sonnet sub-call) optionally expands a stub into a full card if it passes plausibility scoring.
- Framework-native generators (heretic-finder, bug→feature, Hidalgo-lifted machine adjacency) from Wave 6 `framework-native-generators` provide the **causal kernel** for stub generation — the LLM doesn't free-associate stubs; it runs typed generation procedures grounded in the schema.

The autoresearch judge rubric design is **user-owned** and not committed in this plan.

We need to pick the better outcome from either the latest sonnet model or Local Gemma 4 via `llama-cpp-python`. System prompt teaches the full Prime Radiant primitive grammar from §1:

```
You are the Prime Radiant. You reason about civilizational machines by citing
them inline using a typed primitive grammar.

- Cite an existing machine card:        <|machine|>CARD-ID<|/machine|>
- Assert a relation between machines:   <|coupling|>SRC→DST:KIND<|/coupling|>
- Cite a measurable trace:              <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- Name a pressure on a machine:         <|stress|>KIND@CARD-ID<|/stress|>
- Assert a regime change:               <|transition|>SRC→DST@YEAR<|/transition|>
- Assert a phase / cross-era trajectory:<|trace|>CARD-ID:phase1@year1→phase2@year2→...<|/trace|>
- Propose a machine not in the graph:   <|new_machine|>{...JSON...}<|/new_machine|>

Stay grounded in the context cards provided. Do not invent couplings, signals,
or transitions that contradict the provided context. If a sub-machine is needed
that does not exist in the context, you MUST introduce it via <|new_machine|>
with a JSON stub matching the schema's stub-validity gradient.
```

Three interaction modes:

- **Query mode**: user asks "explain how the Venice 1500 maritime machine became dusk by 1700"; system retrieves the subgraph, passes it as structured context, AI model reasons with inline card refs.
- **Story mode** (Calvino layer): user picks `(era, year, city, POV)`; system retrieves the cards active in that cell; Gemma generates a story constrained by the subgraph, narrator chosen by era (see `2026-04-27.md` succession table).
- **Cross-era prediction mode** (the headline capability): user picks an MM-Day or DM-Day card-set; system retrieves the surrounding subgraph; LLM emits `<|new_machine|>` stubs for predicted successor / emergent machines in the next era, each with a `<|trace|>` justifying the prediction by reference to source-machine snapshots. The Opus judge scores per RESEARCH_AUDIT_BRIEF.md §6.4 tasks (a) and (b).

Parser (`prime_radiant/parse.py`) extracts all seven primitive tag types into structured artifacts:
- `<|machine|>` refs are validated against the existing card set (hallucination if unresolved).
- `<|coupling|>`, `<|signal|>`, `<|stress|>`, `<|transition|>` spans are logged as *claims* on cards, attached to the response trace.
- `<|trace|>` spans are validated against the `snapshots` table (each declared phase-snapshot must exist on the card OR be the predicted endpoint; lineage-step references must match `succeeds` / `succeeded_by`).
- `<|new_machine|>` payloads are JSON-validated against `schema.py`'s stub-validity subset and appended to a `proposals/` queue with `stub_lifecycle="proposed"` (not auto-merged).

### Phase 5 — Cross-era smoke test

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
- Hallucination rate >25% (unresolvable card refs).
- Generation latency >60s per response on the local stack.
- Test 1: <2/5 stubs pass plausibility gate.
- Test 2: <5/10 classification accuracy.

Failures route to: model upgrade (Gemma 3 4B → 12B), retrieval-mode change (blended vs staged in Phase 3), or stub-generation prompt iteration (autoresearch loop in Phase 4).

**Venice 1500→1600 as schema-instantiation test** (kept from the original spike, demoted from primary validation): one worked-example card per the Phase 0 decision gate, plus a single `<|trace|>` test that the model can emit Venice's MM-Day → MM-Dusk transition. This is a smoke test for the schema, not validation of cross-era prediction.

---

## 3. Tech stack (committed)

| Concern | Choice | Why |
|---|---|---|
| Storage | DuckDB + VSS | One file; vectors + relational + JSON in one engine. Local-first. |
| Semantic embeddings | `embeddinggemma-300M` via llama.cpp | Local, 768-dim, Apple-Silicon-friendly. |
| State embeddings | Deterministic normalized + concatenated 23 Wave 0 state vars + era + phase one-hot | ~50d; no model needed; **load-bearing for cross-era prediction**. |
| Graph embeddings | `node2vec` over populated coupling graph | ~64d; recompute after card-gen + edge resolution. |
| Bulk card gen | Claude Sonnet via API | High-throughput needed for 200–500 cards × multi-snapshot. |
| Reasoning (LLM) | Gemma 3 4B (escalate to 12B if 4B fails) via llama.cpp | Local; matches stated final-model target. |
| Autoresearch judge | Claude Opus via API | High capability needed for plausibility scoring across 4 tasks. |
| Graph | NetworkX (in-memory) | 200–500 nodes is trivial; PageRank is a one-liner. |
| Schema | Pydantic v2 | JSON-schema export feeds straight into the card-gen prompt. |
| Language | Python 3.13+ via uv | Per CLAUDE.md. |

Repo layout (revised):
```
prime-radiant/
├── schema.py                         # Pydantic models (Phase 0)
├── seeds/
│   ├── mm_dawn_day.txt               # hand-curated seed concept lists
│   ├── lm_dawn.txt
│   └── instances.txt                 # singularly-load-bearing instances (Wikipedia, …)
├── data/
│   ├── prime_radiant.duckdb          # the database
│   └── cards/                        # generated JSON per card (audit trail)
├── prime_radiant/
│   ├── generate.py                   # Phase 1: bulk card gen
│   ├── load.py                       # Phase 2: DuckDB ingest + semantic_emb
│   ├── state_emb.py                  # Phase 2: deterministic state_emb
│   ├── graph_emb.py                  # Phase 2: node2vec graph_emb
│   ├── retrieve.py                   # Phase 3: HippoRAG-lite multi-view
│   ├── reason.py                     # Phase 4: Gemma / Sonnet reasoning loop
│   ├── parse.py                      # Phase 4: parse primitive grammar (incl. <|trace|>)
│   ├── judge.py                      # Phase 4: Opus judge harness
│   ├── autoresearch.py               # Phase 4: prompt-variant search
│   ├── predict_emergences.py         # Phase 5: cross-era prediction task (a)
│   ├── classify_artifact.py          # Phase 5: zombie/ghost classification
│   └── cli.py                        # smoke-test entrypoints
├── proposals/                        # <|new_machine|> stubs awaiting review
└── research/                         # populated by background agents
```

---

## 4. What's deferred (and why)

| Deferred | Why | When |
|---|---|---|
| ROLAND-style snapshot GNN training | Needs ~5k+ labeled transition pairs; we'll have 200–500 cards × ~3 snapshots ≈ 600–1500 snapshots — *closer than v1 assumed*. The autoresearch loop may surface learnable signal sooner. | Promote to **Phase 4.5** if Phase 5 cross-era smoke tests pass marginally but plausibility scores cluster around chance. |
| Full SFT / RL / RFT on primitive grammar | Needs cold-start traces we don't yet have. | After Phase 4 autoresearch yields ~2k high-quality traces. |
| Multi-agent debate for edit validation | Not needed for current scope. | When stepping the simulator forward in time. |
| Backward simulation validation (1500→1600 Italy) | Demoted to schema-instantiation test (Phase 0 worked example + Phase 5 trace test); full backward sim is its own day. | After cross-era prediction validates. |
| Visualization UI (stratigraphic atlas, mappamundi, etc.) | Backend first. | Next sprint. |
| Real primitive tokens added to Gemma's tokenizer | Needs cold-start SFT data. | Once Phase 4 yields ~2k example traces. |
| `Agent`, `HistoryMachine` types | Not on critical path. | When needed. |

---

## 5. Concrete risks

1. **Schema instability** — if we don't pin before card-gen, every batch will diverge. Mitigation: Phase 0 ends with *three* hand-validated worked cards (was one); schema is frozen before Phase 1.
2. **Card-gen LLM hallucinating couplings (especially cross-era)** — Sonnet will gladly invent. Mitigation: two-pass generation (cards first, then resolve+validate); cross-era couplings audited specifically (every LM card ≥3 to MM/DM).
3. **Embedding-space disagreement** — semantic vs state vs graph may rank neighbors differently. Mitigation: spot-check by clustering each space (semantic → ~3 era clusters; state → ~9 era×phase clusters; graph → topological communities, not necessarily era-aligned). If state_emb fails era purity, the state-variable normalization needs rework.
4. **Reasoning model drift from primitive grammar** — small models drift, especially with 7 tag types (was 6). Mitigation: few-shot prime; escalate to Gemma 12B; fallback to 3 core tags (`<|machine|>`, `<|trace|>`, `<|new_machine|>`).
5. **Classes-vs-instances granularity wrong** — too-coarse classes obscure prediction signal; too-fine instances explode the catalog. Mitigation: start with ~60 classes + ~20 instances; review after the first Phase 1 batch (80 cards); revise granularity rule if cards feel redundant or under-specified.
6. **Phase-snapshot generation expensive** — every card carries multiple snapshots, each with full state. Mitigation: snapshots can be sparse (phase boundaries + 1 mid-phase point); LLM generates 2–4 snapshots per card by default.
7. **Cross-era coupling graph too dense** — if every LM card has 5+ MM couplings, PageRank dynamics degrade. Mitigation: per-card upper bound (≤8 cross_era couplings) + edge-pruning pass.
8. **Multi-embedding overhead / overfit** — three embeddings × ~400 cards = ~3.5M floats; storage trivial but retrieval-mode tuning has search space. Mitigation: start with blended mode + uniform weights; only invest in stage-mode tuning if blended underperforms.
9. **Cost overrun on card-gen** — at Sonnet rates, 500 cards × ~3k output tokens × multi-snapshot ≈ $20–40. Hard cap removed but worth tracking; switch to Haiku if it balloons.

---

## 6. First concrete action (right now)

**Wave 6 is in flight** (supervisor dispatched 4 briefs; expected wall-clock 60–120 min). Current state per `research/PROGRESS.md`:
- Waves 0–5 closed and merged (23 findings).
- Wave 6 running (`cross-era-coupling-typology`, `machine-substitution-lineage`, `framework-native-generators`, `dm-mm-industrial-stubs`).
- Wave 7 drafted-but-deferred until Wave 6 lands.

**What to do while Wave 6 runs (Phase 0-independent prep):**

1. Bring up DuckDB+VSS skeleton (Phase 2) with placeholder 3-embedding-column schema. Confirm `INSTALL vss; LOAD vss;` + HNSW on synthetic 50d/64d/768d vectors works.
2. Validate llama.cpp + embeddinggemma-300M end-to-end on dummy text → 768d round-trip through DuckDB.
3. Validate Gemma 3 4B via llama.cpp on a no-context primitive-grammar prompt.
4. Stub `seeds/mm_dawn_day.txt`, `seeds/lm_dawn.txt`, `seeds/instances.txt` with hand-curated concepts per Phase 1.
5. Read `RESEARCH_AUDIT_BRIEF.md` §6 (clarification axes) cover-to-cover to internalize classes-first / snapshot-vs-lineage / cross-era-coupling typology.

**When Wave 6 lands** (all four briefs `accepted-merged`):

1. Read `dm-mm-industrial-stubs/findings.md` §3.1 (field-level failures) and §3.2 (enum gaps) FIRST. Schema must absorb any flagged gaps.
2. Read `cross-era-coupling-typology/findings.md` + `machine-substitution-lineage/findings.md` for the Coupling enum and `succession_type` enum to bake into Phase 0.
3. Compile updated `field_name → research_source → constraint` table extending SYNTHESIS §2.
4. Hand-author the three worked examples (JSC lineage, Venice, Wikipedia) per Phase 0 decision gate.
5. Commit `schema.py` with message: *"Pin Machine Card schema v0.1 against Wave 0–6 findings; three hand-authored reference cards."*

**When Wave 7 lands** (after supervisor follow-up):

- SYNTHESIS v2 rewrite (supervisor task, not yours).
- Phase 5 smoke-test scorecard absorbs `cross-era-validation-scorecard` items.
- Phase 4 mesa-boundary clarification absorbed.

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

1. This file (especially TL;DR, Phase −1, §6).
2. `WHAT_THIS_IS.md` — project vision in non-technical prose; explains why anyone should care.
3. `RESEARCH_AUDIT_BRIEF.md` — live spec for the cross-era reframe; §6 clarification axes are load-bearing.
4. `research/PROGRESS.md` — **mandatory before any build action.** Live wave status.
5. `research/SYNTHESIS.md` — schema baseline (§2); validation scorecard (§5, Venice-only, superseded by Wave 7).
6. Wave 6 findings (when accepted):
   - `research/01-ontology/cross-era-coupling-typology/findings.md`
   - `research/01-ontology/machine-substitution-lineage/findings.md`
   - `research/02-causal-substrate/framework-native-generators/findings.md`
   - `research/09-atlas/dm-mm-industrial-stubs/findings.md` (esp. §3.1 + §3.2)
7. `research/00-world-machines-eras/findings.md` — parent frame; 23 canonical state variables.
8. `research/01-ontology/bryant-onto-cartography/findings.md` (v2) — Machine/Place/Path/Throughput substrate.
9. `Prime Radiant.md` — 2-minute Asimov-frame essay.
10. ~~`chat_transcript.md`~~ — **archived as superseded 2026-05-24** (now at `archive/chat_transcript.md`); the Machine-Card ontology now lives in Wave 6 findings. Do not seed schema design from this file.
11. `2026-04-27.md` — long PRD; **journal exception**; only the **Gap Analysis** section is still current (the spike spec is fully superseded).
12. `research/papers/jiang_2024_hipporag.pdf` — retrieval pattern for Phase 3.
13. `research/papers/gkountouras_2024_language-agents-meet-causality.pdf` — blueprint for the trained-dynamics extension (Phase 4.5).

Do **not** start pinning the schema before Wave 6's `cross-era-coupling-typology`, `machine-substitution-lineage`, and `dm-mm-industrial-stubs` land. Use the wait window for the Phase 0-independent prep work in §6.
