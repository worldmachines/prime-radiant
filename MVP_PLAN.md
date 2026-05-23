# Prime Radiant — Minimum Viable Plan (built in one day)

**Date**: 2026-05-22.
**Author**: planning pass after reading `Prime Radiant.md`, `chat_transcript.md`, `2026-04-27.md`, `Thinking_with_Visual_Primitives.pdf`, `research/README.md`, and matiswiki research on the WM framework.
**Status**: technical plan. Supersedes the spike spec in `2026-04-27.md` for *today's* build; that document remains the longer-horizon PRD.

---

## TL;DR

1. The Prime Radiant MVP is **"Thinking with Machine Primitives"** — the civilizational analogue of DeepSeek's *Thinking with Visual Primitives*. The **Machine Card** is the minimal unit of thought; the LLM cites and composes cards inline while it reasons.
2. Today's deliverable is a **retrieval-augmented reasoning stack**, not a trained dynamics model. Storage + embeddings + retrieval + LLM-with-card-grammar. Training the small specialist head (ROLAND/GNN over snapshots) is the next session.
3. Stack: **DuckDB + VSS** for storage/vector index, **gemma3-embedding** (via llama.cpp) for frozen text embeddings, **Gemma 3 4B** (via llama.cpp) as the reasoning model, **Claude Sonnet** via API for the one-shot bulk card-generation step.
4. Data target: **3 World Machines × ~120 sub-machine cards each = ~360 cards** with hand-curated couplings, anchoring Modernity (Dusk), Divergence (Day), Liveness (Dawn).
5. The schema is gated on the WM-framework concepts (motor, phase, dawn/day/dusk, heretic-pattern, energy×evol-intelligence plane, heavy/light, history-machine assembly). Schema must be pinned before any card generation.
6. **⚠️ Phase 0 is BLOCKED on background research.** A parallel supervisor is running per-brief research agents under `research/<NN-topic>/<brief-name>/` (see `research/PROGRESS.md` for live status). Each writes a `findings.md` with operational handles — these feed directly into the schema's typed fields. Do not pin `schema.py` until at least the Wave-0 brief (`00-world-machines-eras`) and the Wave-1 ontology briefs (`01-ontology/*`) have `STATUS.md` marked `accepted`. See §2 "Phase −1" below.

---

## 1. Core insight: machine primitives, LLM cites while it reasons

The visual-primitives paper (DeepSeek, 2026) demonstrates that interleaving typed structural markers *inside* the chain-of-thought — rather than post-hoc — produces frontier-competitive reasoning at a fraction of the token budget. The model learns to *cite the world while it reasons about it*. We inherit the pattern but swap the domain entirely: we are not pointing at pixels, we are citing civilizational machines.

Prime Radiant defines its own primitive grammar drawn from the chat-transcript ontology (Machine, Coupling, Signal, Stress, Transition, Failure mode, Intervention window). The model reasons by emitting these tagged tokens inline:

| Token | Purpose | Example |
|---|---|---|
| `<\|machine\|>CARD-ID<\|/machine\|>` | cite an existing machine card | `<\|machine\|>MOD-DAY-VENICE-MARITIME-1500<\|/machine\|>` |
| `<\|coupling\|>SRC→DST:KIND<\|/coupling\|>` | assert a relation between two machines | `<\|coupling\|>VENICE-ARSENALE→GENOESE-BANKING:supplies<\|/coupling\|>` |
| `<\|signal\|>METRIC@CARD-ID:VALUE<\|/signal\|>` | cite a measurable trace from a machine | `<\|signal\|>shipping_tonnage@VENICE-MARITIME:0.8<\|/signal\|>` |
| `<\|stress\|>KIND@CARD-ID<\|/stress\|>` | name a pressure on a machine | `<\|stress\|>ottoman_trade_disruption@VENICE-MARITIME<\|/stress\|>` |
| `<\|transition\|>SRC→DST@YEAR<\|/transition\|>` | assert a regime change between machines | `<\|transition\|>MOD-DAY→MOD-DUSK@1789<\|/transition\|>` |
| `<\|new_machine\|>{...JSON...}<\|/new_machine\|>` | propose a card stub for a machine not yet in the graph | (JSON matching `schema.py`) |

Mapping back to the source paper: their `<\|box\|>` localizes objects in pixel space; our `<\|machine\|>` localizes operations in civilizational space. They have two primitive types because pixels only need two; we have six because the chat-transcript ontology already gives us six load-bearing kinds. Other transferred elements:

| Visual paper element | Prime Radiant element |
|---|---|
| ViT extracts spatial features | Frozen `gemma3-embedding` extracts card semantics |
| Spatial coords normalized 0–999 | (era, phase, year, place, motor) coordinates |
| Cold-start tasks: counting, spatial reasoning, maze nav | Cold-start tasks: era classification, transition prediction, story-from-graph |
| Post-training: SFT → RL → RFT → distillation | Same pipeline once we have enough cold-start traces (next-session work) |

For *today's* MVP we cannot run the full SFT+RL+RFT pipeline. We **simulate** the pattern with prompting + retrieval: the LLM is instructed to use the primitive grammar in its outputs, and we parse the emitted primitive spans back into structured artifacts. That gives us a working "thinking-with-machine-primitives" loop without training. Real token-level fine-tuning comes in the next session, once cards exist and we can synthesize cold-start traces.

---

## 2. Phases — what gets built today

Each phase has a hard time budget. If a phase blows its budget, stop and re-plan rather than push through.

### Phase −1 — Consume background research **[GATE on Phase 0]**

A background supervisor (see `research/PROGRESS.md`) is dispatching per-brief research agents in supacode worktrees. Each agent writes `findings.md` + `STATUS.md` to its own folder. **The schema in Phase 0 is the downstream consumer of these findings** — pinning the schema before they land risks committing a structure that the operational handles invalidate within hours.

**What each research folder feeds into the schema:**

| Research folder | Schema field(s) it informs |
|---|---|
| `00-world-machines-eras/` | `parent_machine` enum (modernity/divergence/liveness), `motor`, `optimization_target`, the dawn/day/dusk phase lifecycle |
| `01-ontology/` (Bryant, DeLanda, Latour, Massey) | The fundamental Machine vs Sub-machine vs Place vs Path distinction; whether `Path` needs its own type or is just an edge; `heavy_or_light` operationalization |
| `02-causal-substrate/` (Pearl, Meadows) | `Coupling.kind` enum (causal vs feedback vs flow); whether the graph is a DAG or admits cycles; edge typology |
| `03-cyclical-dynamics/` (Turchin, Perez, Geels, Tainter, Braudel) | Phase lifecycle parameters; transition mechanisms (what triggers dawn→day→dusk); `stresses` enum for socio-political cards |
| `04-physical-substrate/` (Smil, West, Hidalgo) | `Throughput` schema (units, magnitudes); scaling exponents on city-cards; `energy_throughput` and `material_throughputs` validation |
| `05-world-systems/` (Sassen, Chase-Dunn/Wallerstein/Arrighi) | `spatial_scale` field semantics; core/periphery flags; hegemony-cycle position on global-scale cards |
| `06-network-information/` (Castells) | Card subtype for informational/digital machines; whether "space of flows" is its own card class |
| `07-foresight-methodology/` (Dator, Ritchey, Brander, Tetlock) | Validation scorecard structure; scenario-archetype tagging on speculative Liveness cards; confidence calibration |
| `08-agent-based/` (Mesa) | Optional — only relevant if sub-model ABM gets added; can be skipped for MVP |

**How to consume the findings (procedural):**

1. Read `research/PROGRESS.md` — find the briefs marked `accepted`. Anything `running` / `dispatched` is not yet usable.
2. For each accepted brief, read `research/<folder>/<brief-name>/findings.md`. Extract the **Operational handles** section (every brief is required to produce one — if missing, treat as not-accepted).
3. Compile a single working table: `field_name → research_source → constraint`. This table is the contract for `schema.py`.
4. **If Wave-0 (`00-world-machines-eras`) is not yet accepted, stop.** Everything else hangs off that frame. Either wait, or escalate to the user.
5. **If Wave-1 ontology briefs (`01-ontology/bryant-onto-cartography`, `01-ontology/delanda-assemblage`) are not yet accepted, also stop.** They define the load-bearing Machine/Path/Place distinction.
6. Once Wave-0 + the two ontology briefs are accepted, you can pin `schema.py` even if later waves are still running. Mark the schema version as `v0.1` and note which research folders were available at pin time; downstream waves can drive a `v0.2` migration if needed.

**Estimated wait:** unknown — depends on agent throughput in `research/PROGRESS.md`. Use the wait window productively: curate the seed concept lists for Phase 1, set up the DuckDB skeleton from Phase 2, validate llama.cpp + gemma3-embedding works end-to-end on a dummy card. None of those depends on schema specifics.

### Phase 0 — Pin the schema (1–2 h) **[BLOCKING on Phase −1]**

Single Pydantic file `schema.py`. The schema fuses the chat-transcript Machine-Card primitives + the WM-framework attributes from matiswiki + the operational handles extracted from accepted research briefs in Phase −1.

The skeleton below is a **draft to be reconciled against the research findings**, not a final spec. Fields likely to be revised once findings land are marked `# RESEARCH-DEPENDENT`.

```python
class MachineCard(BaseModel):
    # --- Identity ---
    id: str                          # e.g., "MOD-DAY-VENICE-MARITIME-TRADE-1500"
    name: str
    description: str                 # 150-400 words; THIS IS WHAT GETS EMBEDDED
    parent_machine: Literal["modernity","divergence","liveness"]
    phase_in_parent: Literal["dawn","day","dusk"]

    # --- Time ---
    t_emerge: int
    t_active_start: int
    t_active_end: Optional[int]
    t_decline_end: Optional[int]

    # --- Place ---
    location: List[str]
    spatial_scale: Literal["local","regional","national","continental","global"]

    # --- Operational (Bryant/chat-transcript primitives) ---
    inputs: List[str]
    outputs: List[str]
    constraints: List[str]
    signals: List[str]               # measurable traces
    stresses: List[str]
    failure_modes: List[str]
    byproducts: List[str]            # structural contradictions (WM-specific)

    # --- Couplings (graph edges, machine-to-machine) ---
    couplings: List[Coupling]        # {target_id, type, strength, direction}

    # --- WM-specific ---
    motor: Optional[Literal["pull","push","emergence"]]
    optimization_target: Optional[str]            # legibility / variety / liveness
    heavy_or_light: Literal["heavy","light"]      # Bryant inertia/displacement-cost

    # Zombie/ghost taxonomy: 2D plane
    energy_score: float                            # 0..1
    evol_intelligence_score: float                 # 0..1
    artifact_type: Optional[Literal[
        "live","energetic_zombie","intelligent_ghost","ennervated_necromancy"
    ]]

    # --- Physical anchors (Smil-style) ---
    energy_throughput: Optional[Throughput]
    material_throughputs: List[Throughput]

    # --- Hierarchy ---
    parent_cards: List[str]
    child_cards: List[str]

    # --- Provenance ---
    sources: List[str]
    confidence: float                              # 0..1
    historical_instance: bool                      # real vs projected/speculative
```

Two secondary types: `Coupling` (edge), `Throughput` (units + magnitude + year). Skip `Agent`, `HistoryMachine`, `Transition` for today — they can be added in phase 6 when needed.

**Decision gate**: write one fully-worked sample card by hand ("Venice 1500 Maritime Trade") with every field populated. If a field can't be filled honestly, drop it from the schema. Schema commits only after the worked example.

### Phase 1 — Bootstrap 360 cards (3–4 h)

Use **Claude Sonnet via API** (not local Gemma) for high-throughput card generation. Local inference is too slow for 360 cards.

Three seed lists, ~120 candidates each, hand-curated:

- **Modernity (Dusk) seed list**: state bureaucracy, joint-stock company, double-entry bookkeeping, printing press, scientific method, mechanical clock, fiat currency, public health, urban grid, electrical grid, telegraph, railroad, factory, university, nation-state, parliament, central bank, gold standard, postal system, customs union, intelligence agency, civil service, vaccination, sewerage, gridiron survey, time zones, ISO standards, mass-conscript army, oil major, automobile, broadcast media, suburb, mass-tourism, container shipping (transition card), Cold War MAD complex, World Bank/IMF, GATT/WTO, Davos forum, OECD, IPCC, etc.
- **Divergence (Day) seed list**: Wikipedia, open source, Internet, smartphone, social media platform, GPS, MOOC, fediverse, crypto/blockchain, AI labs (OpenAI/Anthropic), git/version control, gene editing (CRISPR), mRNA platform, ride-share platform, attention-economy, gig labor, ESG framework, climate accord, NFT, DAO, podcast network, Substack-style indie publishing, mesh networks, RTS satellite constellations, BRICS+, regional supply-chain rerouting, Belt-and-Road, semiconductor sovereignty, drone warfare, etc.
- **Liveness (Dawn) seed list**: LLM agents, generative art collectives, regenerative agriculture, biohacker/citizen-science labs, useless-machine art, hyperlocal energy, AI tutors, computational neuroscience labs, decentralized identity, prediction markets, post-AGI commons, agentic web, public AI infrastructure (vibes), seedling network states, climate-adaptive urbanism, Indigenous-knowledge sovereignty projects, biomimetic supply chains, etc.

**Prompt template** (gives the LLM the schema as a strict JSON output constraint):
```
You are generating a Machine Card for the Prime Radiant.
Schema: { ...full schema... }
Seed concept: "Joint-stock company"
Parent machine: modernity
Constraints:
- description must be 150–400 words
- inputs/outputs/constraints/signals/stresses/failure_modes/byproducts each must have 3–8 items
- couplings: 5–12 references to other cards in the seed list (by predicted ID)
- artifact_type: choose carefully — joint-stock company today is a textbook intelligent_ghost
- be historically literate; cite primary sources where you can
Return strict JSON matching the schema.
```

Run in batches of 20 cards with deduplication on ID. Total cost: ~$5–10 in Sonnet tokens. After generation, dedupe IDs and **manually review 10 random cards** before mass-loading — this is the validation gate.

**Coupling resolution**: cards reference each other by ID; after all 360 are generated, run a second pass that resolves dangling coupling targets (create stub cards for missing targets, or drop the coupling).

### Phase 2 — DuckDB + VSS + embeddings (1 h)

```python
# install once
duckdb.sql("INSTALL vss; LOAD vss;")
duckdb.sql("SET hnsw_enable_experimental_persistence = true;")

# schema
duckdb.sql("""
CREATE TABLE cards (
  id            VARCHAR PRIMARY KEY,
  parent_machine VARCHAR,
  phase         VARCHAR,
  name          VARCHAR,
  description   VARCHAR,
  t_emerge      INTEGER,
  t_active_start INTEGER,
  t_active_end  INTEGER,
  t_decline_end INTEGER,
  payload       JSON,           -- full Pydantic dump for round-trip
  embedding     FLOAT[768]
);
CREATE TABLE edges (
  src           VARCHAR REFERENCES cards(id),
  dst           VARCHAR REFERENCES cards(id),
  kind          VARCHAR,        -- supplies/depends_on/inhibits/precedes/etc.
  strength      FLOAT,
  t_from        INTEGER,
  t_to          INTEGER
);
CREATE INDEX cards_emb_hnsw ON cards USING HNSW (embedding);
""")
```

Embeddings: run gemma3-embedding (300M, 768-dim) via `llama-cpp-python` over each card's `description`. Local-only; no API calls. ~360 cards × ~150 tokens / card → trivial wall-clock (<5 min on Apple Silicon).

Persist DuckDB file to `data/prime_radiant.duckdb`. Done.

### Phase 3 — HippoRAG-lite retrieval (1–2 h)

The card graph is too small for full PPR-over-millions-of-nodes, but the *pattern* is right and worth implementing now because it scales.

```python
def retrieve(query: str, k_seed: int = 8, k_expand: int = 20):
    q_vec = embed(query)
    seeds = duckdb.sql(
        "SELECT id FROM cards ORDER BY array_distance(embedding, ?::FLOAT[768]) LIMIT ?",
        [q_vec, k_seed]).fetchall()
    G = load_edges_to_networkx()
    personalization = {s[0]: 1.0/len(seeds) for s in seeds}
    pr = networkx.pagerank(G, alpha=0.5, personalization=personalization)
    top = sorted(pr.items(), key=lambda x: -x[1])[:k_expand]
    return load_card_payloads([cid for cid, _ in top])
```

That's the whole retriever. Wrap as a function `retrieve(query) -> List[MachineCard]`. The subgraph it returns is the context the reasoning LLM gets.

### Phase 4 — Gemma 3 reasoning with primitive grammar (1–2 h)

Local Gemma 3 4B via `llama-cpp-python`. System prompt teaches the full Prime Radiant primitive grammar from §1:

```
You are the Prime Radiant. You reason about civilizational machines by citing
them inline using a typed primitive grammar.

- Cite an existing machine card:        <|machine|>CARD-ID<|/machine|>
- Assert a relation between machines:   <|coupling|>SRC→DST:KIND<|/coupling|>
- Cite a measurable trace:              <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- Name a pressure on a machine:         <|stress|>KIND@CARD-ID<|/stress|>
- Assert a regime change:               <|transition|>SRC→DST@YEAR<|/transition|>
- Propose a machine not in the graph:   <|new_machine|>{...JSON...}<|/new_machine|>

Stay grounded in the context cards provided. Do not invent couplings, signals,
or transitions that contradict the provided context. If a sub-machine is needed
that does not exist in the context, you MUST introduce it via <|new_machine|>
with a full JSON stub matching the schema.
```

Two interaction modes for today:

- **Query mode**: user asks "explain how the Venice 1500 maritime machine became dusk by 1700"; system retrieves the subgraph, passes it as structured context, Gemma reasons with inline card refs.
- **Story mode** (Calvino layer): user picks `(era, year, city, POV)`; system retrieves the cards active in that cell; Gemma generates a story constrained by the subgraph, narrator chosen by era (see `2026-04-27.md` succession table).

Parser (`prime_radiant/parse.py`) extracts all six primitive tag types into structured artifacts:
- `<|machine|>` refs are validated against the existing card set (hallucination if unresolved).
- `<|coupling|>`, `<|signal|>`, `<|stress|>`, `<|transition|>` spans are logged as *claims* on cards, attached to the response trace.
- `<|new_machine|>` payloads are JSON-validated against `schema.py` and appended to a `proposals/` queue (not auto-merged) — they're proposals, not commits.

### Phase 5 — Smoke test (1 h)

Two scripted runs:
1. `python -m prime_radiant.query "How does the Medici Bank couple to the printing press in 1500 Northern Italy?"`
2. `python -m prime_radiant.story --era=divergence --year=2026 --city=delhi --pov=chronicler`

Pass criteria:
- Query response cites ≥3 retrieved cards by `<|machine|>...<|/machine|>` correctly.
- Query response uses at least 2 of the 5 non-machine primitive types (`<|coupling|>`, `<|signal|>`, `<|stress|>`, `<|transition|>`, `<|new_machine|>`) appropriately.
- Story is recognizably constrained by the subgraph (3+ machine-states reflected in prose).
- No more than 1 unresolvable `<|machine|>` reference (citing a card ID that doesn't exist) per response.

Fail criteria: hallucination rate >25% of card refs, or generation latency >60s per response on the local stack — diagnose and retry.

---

## 3. Tech stack (committed)

| Concern | Choice | Why |
|---|---|---|
| Storage | DuckDB + VSS | One file, vectors + relational + JSON columns in one query engine. Local-first. |
| Embeddings | `gemma3-embedding` via llama.cpp | Local, 768-dim, Apple-Silicon-friendly, you said you have it. |
| Bulk card gen | Claude Sonnet via API | 360 cards in one day requires API throughput; cost ~$10. |
| Reasoning | Gemma 3 4B via llama.cpp | Local, matches your stated final-model target. |
| Graph | NetworkX (in-memory) | 360 nodes is trivial; PPR is a one-liner. Move to graph DB only if scale demands. |
| Schema | Pydantic v2 | JSON-schema export feeds straight into the card-gen prompt as a constraint. |
| Language | Python 3.11+ | Standard. |

Repo layout:
```
prime-radiant/
├── schema.py                       # Pydantic models
├── seeds/
│   ├── modernity.txt               # seed concept lists
│   ├── divergence.txt
│   └── liveness.txt
├── data/
│   ├── prime_radiant.duckdb        # the database
│   └── cards/                      # generated JSON per card (audit trail)
├── prime_radiant/
│   ├── generate.py                 # phase 1: bulk card gen
│   ├── load.py                     # phase 2: DuckDB ingest + embed
│   ├── retrieve.py                 # phase 3: HippoRAG-lite
│   ├── reason.py                   # phase 4: Gemma reasoning loop
│   ├── parse.py                    # phase 4: parse card-grammar outputs
│   └── cli.py                      # smoke test entrypoints
├── proposals/                      # <|new_machine|> stubs the LLM emits
└── research/                       # already populated by background agent
```

---

## 4. What's deferred (and why)

| Deferred | Why | When |
|---|---|---|
| ROLAND-style snapshot GNN training | Needs 5,000+ labeled transition pairs; we'll have <100 transition edges today | Next session, once card graph is dense |
| Causal-DAG / Pearl SCM machinery | Requires schema-pinned typed variables across 360 cards; premature today | After card review pass |
| Multi-agent debate ensemble for edit validation | Pure deferral; not needed for retrieval-augmented reasoning | When we start *stepping* the simulator |
| Backward simulation validation (1500→1600 Italy) | Validation is its own day of work | After GNN is in place |
| Visualization UI (stratigraphic atlas, mappamundi, etc.) | The PRD calls this out as separate track; backend MVP first | Next sprint |
| Real primitive tokens added to Gemma's tokenizer | Needs cold-start SFT data we don't have yet; prompt-engineering equivalent works for MVP | Once we have ~2k primitive-grammar example traces |
| `Agent`, `HistoryMachine`, `Transition` types | Not on the critical path for the smoke test | Phase 6 when needed |

---

## 5. Concrete risks

1. **Schema instability** — if we don't commit before card-gen, every regenerated batch will diverge. Mitigation: phase 0 ends with one hand-validated worked card; schema is *frozen* before phase 1 starts.
2. **Card-gen LLM hallucinating couplings** — Sonnet will gladly invent couplings between cards it hasn't seen. Mitigation: two-pass generation (cards first, then a separate pass that resolves and validates couplings against the actual generated ID set). Drop couplings with unresolvable targets.
3. **Embedding drift** — gemma3-embedding may not separate cards from different eras cleanly. Mitigation: spot-check by clustering embeddings into 3 clusters and verifying era-purity is >70%. If not, prepend era tags to each description before embedding.
4. **Gemma 3 4B refusing to use the primitive grammar consistently** — small models drift from token conventions, especially with 6 tag types. Mitigation: few-shot prime the system prompt with 3 example exchanges showing correct grammar across all tag types; consider stepping up to Gemma 3 12B if 4B is too weak. If even 12B struggles, drop to 3 core tags (`<|machine|>`, `<|transition|>`, `<|new_machine|>`) and treat the others as inline plain-text annotations.
5. **Cost overrun on card generation** — at Sonnet rates, 360 cards × ~2k output tokens = ~$8. Cap hard at $15. If higher, switch to Haiku.

---

## 6. First concrete action (right now)

**Before anything else: check `research/PROGRESS.md`.** The schema in Phase 0 is downstream of the background research agents. The right "first action" depends on what is and isn't yet accepted.

**If Wave-0 (`00-world-machines-eras`) + the two Wave-1 ontology briefs (`01-ontology/bryant-onto-cartography`, `01-ontology/delanda-assemblage`) are all marked `accepted`:**

1. Read their `findings.md` and compile the `field_name → research_source → constraint` table (Phase −1, step 3).
2. Create the repo skeleton (`mkdir prime_radiant seeds data proposals`) and an empty `schema.py`.
3. Hand-write the schema in `schema.py` reconciling the draft skeleton in Phase 0 with the findings table.
4. Hand-author one full sample card: `Venice 1500 Maritime Trade` — every field populated, no LLM. This card becomes the golden reference for prompt engineering in Phase 1.
5. Commit with message: *"Pin Machine Card schema v0.1 against accepted research findings; one hand-authored reference card."* That commit is the contract everything else depends on.

**If those briefs are not yet accepted:**

1. Do **not** pin the schema. Anything you commit will be invalidated when the findings land.
2. Use the wait window productively:
   - Curate the three seed concept lists (`seeds/modernity.txt`, `seeds/divergence.txt`, `seeds/liveness.txt`) — ~120 candidates each. This is independent of schema specifics.
   - Bring up the DuckDB+VSS skeleton (Phase 2) with a placeholder cards table — confirm `INSTALL vss; LOAD vss;` works and HNSW index creation succeeds against synthetic 768-dim vectors.
   - Validate the llama.cpp + gemma3-embedding pipeline end-to-end on a dummy text string — confirm you get a 768-dim float vector back and that it round-trips through DuckDB.
   - Validate Gemma 3 4B via llama.cpp on a one-shot prompt — confirm it stays in token grammar with no card context (the easy case).
3. Check `research/PROGRESS.md` periodically for `accepted` status. When the gate clears, return to the "if accepted" path above.

---

## Reading priority for the next-session agent

If you're picking this up in a fresh session, read in this order:
1. This file (especially Phase −1 and §6).
2. `research/PROGRESS.md` — **mandatory before any build action.** Tells you what's `accepted` vs `running`, which gates Phase 0.
3. `research/00-world-machines-eras/findings.md` (if accepted) — the parent frame.
4. `research/01-ontology/*/findings.md` (if accepted) — the Machine vs Path vs Place distinction.
5. `Prime Radiant.md` — 2 minutes, the conceptual frame.
6. `chat_transcript.md` — skim, focus on the "Machine Cards" and "visual primitives" sections (~75% of the way down).
7. `2026-04-27.md` — the long PRD; only the **Gap Analysis** and **Spike** sections are still current; the rest is being superseded by this plan.
8. `research/papers/jiang_2024_hipporag.pdf` — retrieval pattern for Phase 3.
9. `research/papers/gkountouras_2024_language-agents-meet-causality.pdf` — architectural blueprint for the trained-dynamics next session.

Do **not** start pinning the schema before the research gate in Phase −1 clears. Use the wait window for the schema-independent prep work in §6.
