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

---

## 1. Core insight: cards as primitives, LLM points while it reasons

The visual-primitives paper (DeepSeek, 2026) demonstrates that interleaving structured spatial markers (`<|box|>[[x1,y1,x2,y2]]<|/box|>`, `<|point|>[[x,y]]<|/point|>`) *inside* the chain-of-thought — rather than post-hoc — produces frontier-competitive spatial reasoning at a fraction of the token budget. The model learns to *point while it reasons*.

The Prime Radiant inherits this pattern wholesale, with the substitution:

| Visual Primitives | Prime Radiant |
|---|---|
| `<\|box\|>[[x1,y1,x2,y2]]<\|/box\|>` | `<\|machine\|>CARD-ID<\|/machine\|>` (reference existing card) |
| `<\|point\|>[[x,y]]<\|/point\|>` | `<\|transition\|>SRC→DST@YEAR<\|/transition\|>` (point at a regime change) |
| Cold-start tasks: counting, spatial reasoning, maze nav | Cold-start tasks: era classification, transition prediction, story-from-graph |
| ViT extracts spatial features | Frozen `gemma3-embedding` extracts card semantics |
| Spatial coords (0–999) | (era, phase, year, place, motor) coordinates |

For *today's* MVP we cannot do the full SFT+RL+RFT pipeline. We **simulate** the pattern with prompting + retrieval: the LLM is instructed to use the card-grammar in its outputs, and we validate / parse the emitted card refs against the graph. That gives us a working "thinking-with-machine-primitives" loop without training. Training comes in the next session, once cards exist and we can synthesize cold-start examples.

---

## 2. Phases — what gets built today

Each phase has a hard time budget. If a phase blows its budget, stop and re-plan rather than push through.

### Phase 0 — Pin the schema (1–2 h) **[BLOCKING]**

Single Pydantic file `schema.py`. The schema fuses the chat-transcript Machine-Card primitives with the WM-framework attributes recovered from matiswiki.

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

### Phase 4 — Gemma 3 reasoning with card grammar (1–2 h)

Local Gemma 3 4B via `llama-cpp-python`. System prompt teaches the card grammar:

```
You are the Prime Radiant. You reason about civilizational machines.
When you refer to a known machine, wrap it: <|machine|>CARD-ID<|/machine|>.
When you assert a transition, wrap it: <|transition|>SRC→DST@YEAR<|/transition|>.
When you must introduce a new sub-machine that does not exist in the context,
emit a card stub: <|new_machine|>{...JSON matching the schema...}<|/new_machine|>.
Stay grounded in the context cards provided. Do not invent counterfactual machines
without an explicit <|new_machine|> stub.
```

Two interaction modes for today:

- **Query mode**: user asks "explain how the Venice 1500 maritime machine became dusk by 1700"; system retrieves the subgraph, passes it as structured context, Gemma reasons with inline card refs.
- **Story mode** (Calvino layer): user picks `(era, year, city, POV)`; system retrieves the cards active in that cell; Gemma generates a story constrained by the subgraph, narrator chosen by era (see `2026-04-27.md` succession table).

Parser to extract emitted `<|machine|>` / `<|new_machine|>` / `<|transition|>` spans into structured artifacts. New cards from `<|new_machine|>` get appended to a `proposals/` queue (not auto-merged) — they're proposals, not commits.

### Phase 5 — Smoke test (1 h)

Two scripted runs:
1. `python -m prime_radiant.query "How does the Medici Bank couple to the printing press in 1500 Northern Italy?"`
2. `python -m prime_radiant.story --era=divergence --year=2026 --city=delhi --pov=chronicler`

Pass criteria:
- Query response cites ≥3 retrieved cards by `<|machine|>...<|/machine|>` correctly.
- Story is recognizably constrained by the subgraph (3+ machine-states reflected in prose).
- No more than 1 hallucinated coupling (i.e., asserting a coupling that doesn't exist in the graph and isn't wrapped in `<|new_machine|>`).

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
| Special-token training (real `<\|machine\|>` tokens added to Gemma) | Needs cold-start SFT data we don't have yet; prompt-engineering equivalent works for MVP | Once we have ~2k card-grammar example traces |
| `Agent`, `HistoryMachine`, `Transition` types | Not on the critical path for the smoke test | Phase 6 when needed |

---

## 5. Concrete risks

1. **Schema instability** — if we don't commit before card-gen, every regenerated batch will diverge. Mitigation: phase 0 ends with one hand-validated worked card; schema is *frozen* before phase 1 starts.
2. **Card-gen LLM hallucinating couplings** — Sonnet will gladly invent couplings between cards it hasn't seen. Mitigation: two-pass generation (cards first, then a separate pass that resolves and validates couplings against the actual generated ID set). Drop couplings with unresolvable targets.
3. **Embedding drift** — gemma3-embedding may not separate cards from different eras cleanly. Mitigation: spot-check by clustering embeddings into 3 clusters and verifying era-purity is >70%. If not, prepend era tags to each description before embedding.
4. **Gemma 3 4B refusing to use card grammar consistently** — small models drift from token conventions. Mitigation: few-shot prime the system prompt with 3 example exchanges showing correct grammar; consider stepping up to Gemma 3 12B if 4B is too weak.
5. **Cost overrun on card generation** — at Sonnet rates, 360 cards × ~2k output tokens = ~$8. Cap hard at $15. If higher, switch to Haiku.

---

## 6. First concrete action (right now)

1. Create the repo skeleton (`mkdir prime_radiant seeds data proposals`) and an empty `schema.py`.
2. Hand-write the schema in `schema.py` against the design above.
3. Hand-author one full sample card: `Venice 1500 Maritime Trade` — every field populated, no LLM. This card becomes the golden reference for prompt engineering in phase 1.
4. Commit. Then proceed to seed list curation for phase 1.

The first commit message should be a sentence: *"Pin Machine Card schema and one hand-authored reference card; prelude to bulk generation."* That commit is the contract everything else depends on.

---

## Reading priority for the next-session agent

If you're picking this up in a fresh session, read in this order:
1. This file.
2. `Prime Radiant.md` — 2 minutes, the conceptual frame.
3. `chat_transcript.md` — skim, focus on the "Machine Cards" and "visual primitives" sections (~75% of the way down).
4. `2026-04-27.md` — the long PRD; only the **Gap Analysis** and **Spike** sections are still current; the rest is being superseded by this plan.
5. `research/papers/jiang_2024_hipporag.pdf` — retrieval pattern.
6. `research/papers/gkountouras_2024_language-agents-meet-causality.pdf` — the architectural blueprint for when we add the trained dynamics model in the next session.

Do **not** start building before pinning the schema.
