# Card → Knowledge Graph Design

**Status**: v0.1, design-frozen 2026-05-27.
**Supersedes**: the inline DuckDB schema + embedding section of `MVP_PLAN.md` §2 (which now references this file).
**Authoritative for**: the Kedro pipeline that ingests `data/cards/*.yaml` into the queryable KG and the AI tool-call layer that reasons over it.

This document specifies (a) how YAML Machine Cards are shredded into a multi-relation knowledge graph, (b) the four embedding channels produced from that graph, (c) the temporal-topology rules that constrain walks and queries, (d) the Cloudflare-only inference stack, and (e) the tool-call protocol the Gemma 4 reasoning loop uses against the KG, including the machine-proposal lifecycle that feeds the autoresearch training data.

---

## 1. Inputs

Source artifacts (read-only at ingest):

- `data/cards/*.yaml` — ~200–500 Machine Cards. Schema is Pydantic v0.1 (see `schema.py` once committed); examples in `data/cards/venice-1500-maritime-trade.yaml`, `data/cards/joint-stock-company-mercantile-1602.yaml`.
- `research/SYNTHESIS.md` §2 — canonical 23 state variables and their normalization ranges.
- `research/01-ontology/cross-era-coupling-typology/findings.md` — Coupling enum.
- `research/01-ontology/machine-substitution-lineage/findings.md` — `succession_type` enum.

The KG is **derived**. Cards remain the source of truth. Re-running ingest on the same cards produces byte-identical KG artifacts (deterministic shred + deterministic state_emb; only `graph_emb_*` and `semantic_emb` vary by model version, recorded in `data/embeddings_manifest.json`).

## 2. RDF shredding & predicate vocabulary

Each YAML card maps to a fixed predicate vocabulary. The mapping is one-to-one (one YAML key → one predicate URI). The vocabulary is frozen for v0.1.

| YAML key | Predicate | Object kind |
|---|---|---|
| `id` | (subject identity, not a predicate) | card URI |
| `name` | `:hasName` | literal |
| `description` | `:hasDescription` | literal (long text) |
| `machine_type` | `:hasMachineType` | enum URI (`:mt-corporeal`, `:mt-incorporeal`, `:mt-cognitive`, `:mt-corporeal-animate`) |
| `substrate` | `:hasSubstrate` | enum URI (list) |
| `plasticity` | `:hasPlasticity` | enum URI |
| `parent_machine` | `:hasParentMachine` | enum URI (`:era-mm`, `:era-dm`, `:era-lm`) |
| `phase_in_parent` | `:hasPhase` | enum URI (`:phase-dawn`, `:phase-day`, `:phase-dusk`) |
| `pace_layer` | `:hasPaceLayer` | enum URI |
| `motor` | `:hasMotor` | enum URI (`:motor-push`, `:motor-pull`, `:motor-coast`) |
| `wallerstein_position_geographic` | `:hasWallersteinGeo` | enum URI |
| `wallerstein_position_functional` | `:hasWallersteinFunc` | enum URI |
| `tep_paradigm_primary` | `:hasTepParadigm` | enum URI |
| `secular_cycle_phase` | `:hasSecularCyclePhase` | enum URI |
| `geels_level` | `:hasGeelsLevel` | enum URI |
| `place_id` / `lat`+`lon` | `:hasPlace` | place URI |
| `t_emerge`, `t_active_start`, `t_active_end` | (special — see §9) | literal years |
| `state_variables[].name` + `.value` | `:hasStateVar` → state-var URI (with weight) | state-var URI; **value carried as edge weight** |
| `inputs[]` | `:hasInput` → throughput blank node | bnode with predicates `:flowType`, `:hasCommodity`, `:hasQuantity`, etc. |
| `outputs[]` | `:hasOutput` → throughput blank node | same |
| `tool_set_generations[].tools[]` | `:hasTool` | tool URI |
| `sources[].author` | `:hasSource` | author URI |
| `notable_instances[].name` (with `instance_id` if present) | `:hasInstance` | instance URI (or card URI if promoted) |
| `couplings[]` | `:coupledTo` (with attributes: kind, strength, t_from, t_to) | card URI (target) |
| `cross_era_couplings[]` | `:crossEraCoupledTo` (with same attributes + `path_type`, `observable_signal`) | card URI (target) |
| `succeeds`, `succeeded_by` | `:succeeds`, `:succeededBy` | card URI |
| `identity_lineage_id` | `:hasLineage` | lineage URI |
| `phase_snapshots[]` | `:hasSnapshot` | snapshot URI |
| `adaptation_events[]` | `:hasAdaptation` | adaptation bnode |

**Out of vocabulary**: any YAML key not in the table above is preserved in `cards.payload` JSON for round-trip but does not produce graph edges. Adding a new predicate requires a v0.x schema bump.

## 3. Node taxonomy

| Node kind | URI pattern | Source | Cardinality |
|---|---|---|---|
| **Card** | `machine:<slug>` | YAML `id` | 200–500 |
| **Property** | `:<predicate-suffix>-<value-slug>` | distinct values in object position for the closed-set predicates (enums, motors, eras, etc.) | low hundreds |
| **State-variable** | `:statevar-<name>` | 23 canonical state vars | 23 |
| **Place** | `:place-<slug>` | `place_id` / lat+lon | one per distinct `place_id`; cards lacking place_id but with lat+lon get a synthesized `:place-<lat>-<lon>` |
| **Era-phase landmark** | `:landmark-{era}-{phase}` | nine fixed: MM × {dawn, day, dusk}, DM × {dawn, day, dusk}, LM × {dawn, day, dusk} | 9 |
| **Snapshot** | `:snap-<card_slug>-<era>-<phase>-<year_from>` | each entry in `phase_snapshots[]` | ~2–10 per card |
| **Lineage** | `:lineage-<slug>` | `identity_lineage_id` | one per distinct lineage |
| **Author/source** | `:author-<slug>` | `sources[].author` after alias resolution | dozens |
| **Tool** | `:tool-<slug>` | `tool_set_generations[].tools[]` after alias resolution | hundreds |
| **Commodity** | `:commodity-<slug>` | throughput `commodity` field | dozens |
| **Throughput** | bnode | `inputs[]` / `outputs[]` entries | thousands |
| **Adaptation** | bnode | `adaptation_events[]` | tens (sparse) |

Snapshots are first-class nodes — they carry their own `state_emb` and participate in random walks. Era-phase landmarks bridge contemporaneous cards that don't directly couple. Place nodes bridge geographically co-located machines.

## 4. Edge taxonomy

Every edge carries `(predicate, src, dst)` plus three universal attributes: `weight` (float ∈ [0,1] or null), `t_from` (year or null), `t_to` (year or null). Specific edge kinds add more:

| Edge kind | From | To | Carries | Source |
|---|---|---|---|---|
| `:hasSnapshot` | card | snapshot | none | `phase_snapshots[]` |
| `:precedes` | snapshot | snapshot | none | within-card snapshot order |
| `:inLandmark` | snapshot | era-phase landmark | none | snapshot's `(era, phase)` |
| `:hasStateVar` | card or snapshot | state-var | **weight = raw value normalized to [0,1]**; `t_from/t_to` = card or snapshot active window | `state_variables[].value` |
| `:coupledTo` | card | card | `kind` (enum), `strength_samples: JSON [(year, strength), ...]`, `t_from`, `t_to`, `causal_kind` | `couplings[]` + per-snapshot `coupling_strengths` lifted into samples |
| `:crossEraCoupledTo` | card | card | `kind` (cross-era enum), `path_type`, `strength_samples`, `t_from`, `t_to`, `observable_signal` | `cross_era_couplings[]` |
| `:succeeds`, `:succeededBy` | card | card | `succession_type` | `succeeds` / `succeeded_by` |
| `:hasLineage` | card | lineage | none | `identity_lineage_id` |
| `:hasPlace` | card | place | none | place fields |
| `:hasTool` | card | tool | `t_from`, `t_to` from owning `tool_set_generations.year_range` | `tool_set_generations[].tools[]` |
| `:hasSource` | card | author | none | `sources[].author` |
| `:holds-<predicate>` | card | property | none (universal weight = 1) | closed-set enum fields (motor, era, phase, pace_layer, wallerstein, etc.) |
| `:hasInput`, `:hasOutput` | card | throughput bnode | none | `inputs[]`, `outputs[]` |
| `:hasCommodity` | throughput bnode | commodity | `quantity`, `unit`, `year` | throughput |

**Continuous values are edge weights, never bucketed.** A card holding `opp_strength: 0.88` has an edge `:hasStateVar` to `:statevar-opp-strength` with `weight=0.88`. node2vec uses `weight` as random-walk transition probability scaler.

**Time-varying coupling strengths.** Cards declare a single `couplings[]` entry with one `strength` plus per-snapshot `coupling_strengths` overrides. Ingest merges these into a single `strength_samples: JSON` array on the edge. Query-time interpolation is piecewise-linear between samples; outside the samples, the value clamps to the edge's `strength` field (the card-level default).

## 5. Canonicalization

Object normalization is required for **authors**, **tools**, and **commodities**. Other predicates already resolve to closed Pydantic-validated enums.

- **`kg/aliases/authors.yaml`** — versioned alias file. Format: `canonical_slug: [alias1, alias2, ...]`. Example: `braudel-fernand: ["Braudel", "Fernand Braudel", "F. Braudel"]`. Lookup is exact-match after lowercase + strip.
- **`kg/aliases/tools.yaml`** — same shape. Tools tend to have multi-word names with hyphen/space variance; lookup uses lowercase + slug + rapidfuzz fuzzy match with threshold ≥0.92. Ambiguous matches (between 0.85 and 0.92) write to `kg/manual_review/tools.csv` for operator decision.
- **`kg/aliases/commodities.yaml`** — same shape, small closed set in practice.

**Failure mode**: ingest fails closed on unknown objects (author, tool, commodity not in alias file and not matched). The operator either adds an alias or accepts the new entry. No silent "unknown" passthrough.

Alias files are git-versioned. Editing them does not require schema bump — they're data, not contract.

## 6. High-cardinality handling (IDF + thresholds)

Property nodes vary wildly in cardinality. `:era-mm` connects ~60% of cards — useless signal. `:tool-aldine-press` connects 1 card — high signal.

**IDF weighting at graph-emb construction**:

```
weight(card → property_node) = log(N / df(property_node))
```

where `N` = total cards, `df` = document frequency (cards holding that property).

**Hard exclusion**: properties with `df / N > 0.6` are dropped from `graph_emb_*` construction (still kept as raw `:holds-*` edges in the DB for query). Configurable via `params:graph_emb.idf_high_df_threshold`.

**Blocklist**: `kg/blocklist_predicates.yaml` carries predicates that should never produce graph edges regardless of df (e.g., `:hasDescription` is a literal, not an entity; `:schema_version` is metadata).

The build-time analysis from MVP_PLAN.md §2 (audit gap 5 — state-var orthogonality) now serves dual duty: report which state vars covary AND inform IDF cutoffs for state-var edges.

## 7. Continuous values & `state_emb`

`state_emb` is **per-snapshot**, deterministic, lossless. Computation:

```
state_emb(snapshot) = concat(
    [normalize(sv.value, sv.range)              for sv in snapshot.state_variables],   # 23 dims, missing-as-NaN→0.0 with mask bit
    [1 if snapshot.era == e else 0              for e in {MM, DM, LM}],                # 3 dims
    [1 if snapshot.phase == p else 0            for p in {dawn, day, dusk}],           # 3 dims
    [currency_index(snapshot.card, ref_year)],                                           # 1 dim
    [mask_bit for sv in 23 canonical vars]                                              # 23 dims; 1 if value present
)
```

Total dimension: 23 + 3 + 3 + 1 + 23 = **53d** (slight bump from the ~50d in MVP_PLAN.md; the mask block lets downstream consumers ignore unpopulated state vars).

Card-level `state_emb` = the latest snapshot's vector (the snapshot with the largest `year_from` that is ≤ `ref_year`).

Build-time covariance analysis runs after first ingest. If two state vars have |corr| > 0.85 across cards, log a warning but do not auto-collapse — operator decision.

## 8. Time topology

Three rules govern how time enters the graph:

### 8.1 Arrow of time as an ingest validation invariant

Ingest fails closed if any of the following hold:

- A coupling `t_from < src.t_active_start` or `t_from < dst.t_active_start`.
- A `succeeds`/`succeeded_by` link points from card A to card B where `B.t_active_start > A.t_active_start`.
- A snapshot's `year_range[1] > t_active_end` (when `t_active_end` is non-null).

These are data-entry errors. Failures write to `data/ingest_errors.json` with card id, field path, and violation.

### 8.2 `is_currently_active(card, ref_year)`

A card is currently active at `ref_year` iff:

```
(t_active_end IS NULL OR t_active_end >= ref_year) AND has_no_forward_successor(card)
```

The "no forward successor" clause handles lineage-split cards (e.g., Federal Reserve 1913 is followed by the post-Nixon successor; the successor handles current-time queries, the 1913 card is historical backbone).

**Forward-successor field name (resolved 2026-05-27)**: the on-disk Pydantic schema uses `preceded_by: list[str] | None` as the forward-pointing successor list — the name is historical and misleading (it actually means "this card is followed by"). The doc's `succeeded_by` and `preceded_by` are treated as **aliases for the same forward link**. Ingest accepts either spelling. `has_no_forward_successor(card)` checks both fields. See `prime_radiant.kg.currency._has_successor`. A future schema bump should rename `preceded_by` → `succeeded_by`.

**Caveat**: at v0.1, lineage links between cards are populated only when authored explicitly. The Federal Reserve 1913 card may have its post-Nixon successor only documented in prose (no structured forward link), in which case `is_currently_active` returns True despite the doc's intent. Two fixes possible (operator decision):
- **Data fix**: add `preceded_by: [machine:central-bank-fiat-post-nixon-1971]` to the 1913 card YAML.
- **Spec extension**: also resolve forward successors via `identity_lineage_id` (find other cards sharing the lineage with later `t_active_start`).
Tracked in `docs/CARD_TO_KG_QUESTIONS.md` Q5/Q6.

### 8.3 `currency_index(card, ref_year=2026, window=200)`

Derived signal for "stayed current." Aggregates four sources with equal weight (skipping unpopulated):

```
signals = []

# 1. Latest tool generation within window
if card.tool_set_generations:
    latest_tool_year = max(g.year_range[1] or ref_year for g in card.tool_set_generations)
    signals.append(1.0 if (ref_year - latest_tool_year) < window else 0.0)

# 2. Latest organizational_history form within window
if card.organizational_history:
    latest_org_year = max(f.year_end or ref_year for f in card.organizational_history)
    signals.append(1.0 if (ref_year - latest_org_year) < window else 0.0)

# 3. Density of currently-active notable_instances
null_end = sum(1 for i in card.notable_instances if i.t_active_end is None)
signals.append(min(null_end / 3, 1.0))

# 4. Recent adaptation_events (when populated)
if card.adaptation_events:
    recent = sum(1 for a in card.adaptation_events if a.year > ref_year - window)
    signals.append(min(recent / 3, 1.0))

return mean(signals) if signals else 0.0
```

Stored on the card and used as a `state_emb` dimension. Cards with high `currency_index` (Catholic Church, Federal Reserve via successor) discriminate from cards with low currency_index (Romanticism, Lutheran-as-energetic-zombie).

### 8.4 Temporal random walks (CTDNE-style)

Walks respect arrow-of-time. A walk is a sequence `(v0, t0) → (v1, t1) → ... → (vK, tK)` where:

- `tk` ≥ `t_{k-1}` for all k (monotone forward).
- Edge `(v_{k-1}, vk)` is active at time `tk`: edge.t_from ≤ tk ≤ edge.t_to (null upper bound treated as ∞).
- For `graph_emb_now` walks: the **starting node v0 must pass `is_currently_active(v0, ref_year)`**. Defunct nodes can only appear as terminal walk destinations via incoming edges; walks cannot originate or continue from them.
- For `graph_emb_causal` walks: v0 can be any node; t0 is sampled from v0's active window; each subsequent t is sampled from the intersection of (current edge's active window) and (next-node's active window).

**Implementation note**: standard node2vec libraries don't support temporal walks. Implement a custom walk generator in `prime_radiant/kg/temporal_walks.py` (~150 lines of Python). Skipgram training reuses gensim `Word2Vec` on emitted walks.

### 8.5 Place nodes

Cards declare `place_id` or `lat`+`lon`. Both produce `:hasPlace` edges to `:place-<slug>` nodes. Lat/lon synthesis: `:place-<round(lat,1)>-<round(lon,1)>` — coarse 0.1° grid avoids exploding the place namespace. Cards with both `place_id` and lat/lon use `place_id`; lat/lon is metadata.

No automatic place hierarchy (no auto-derived `:isIn` from lat/lon). If authored fields establish a hierarchy (rare in current cards), they're respected.

## 9. Embedding channels

Four channels, five HNSW indices.

| Channel | Source slice | Dim | Stored on | Index |
|---|---|---|---|---|
| `semantic_emb` | `description` + concatenated coupling `observable_signal` + organizational_history notes + tool_set notes — prose only | 768 | cards | HNSW |
| `state_emb` | Per-snapshot deterministic vector (§7); card-level = latest snapshot's vector | 53 | cards (latest) + snapshots (all) | HNSW × 2 (cards, snapshots) |
| `triple_emb` | TF-IDF over `(predicate, object)` bag → TruncatedSVD to dense | 128 | cards | HNSW |
| `graph_emb_now` | Temporal node2vec walks at `ref_year` (§8.4); only starts from active nodes | 64 | cards | HNSW |
| `graph_emb_causal` | Temporal node2vec walks across full history with arrow-of-time | 64 | cards | HNSW |

Total per-card storage: 768 + 53 + 128 + 64 + 64 = **1077 floats** ≈ 4.3 KB. For 500 cards: 2.1 MB. Trivial.

`triple_emb` is included from v0.1 even though `graph_emb_*` partially subsumes it. Rationale: cheaper to drop later than to retrofit. TF-IDF + SVD is ~100 lines, no training, no API calls.

## 10. Cloudflare-only inference stack

**Embedding**: `@cf/google/embeddinggemma-300m`. 768d, MRL-truncatable, billed via Neurons (~pennies per 500-card ingest). Batch size 16, exponential backoff retry.

**Reasoning**: `@cf/google/gemma-4-26b-a4b-it` (26B MoE, 3.8B active). Apache 2.0. Native tool-call protocol. $0.10/M input, $0.30/M output ≈ $0.002 per 5-turn query.

**No local fallback** in v0.1. Removing `LLAMA_CPP_BIN`, `EMBEDDING_MODEL_PATH`, `GEMMA_MODEL_PATH` from `.env`. New required entries: `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`.

**Reproducibility manifest**: `data/embeddings_manifest.json` written on every ingest run. Fields:

```json
{
  "ingest_run_id": "uuid",
  "ingest_timestamp": "iso8601",
  "embedding_model": "@cf/google/embeddinggemma-300m",
  "embedding_model_version": "<from CF response if available>",
  "reasoning_model": "@cf/google/gemma-4-26b-a4b-it",
  "card_count": 487,
  "graph_node_count": ...,
  "graph_edge_count": ...,
  "card_ids": ["machine:..."]  // sorted for determinism
}
```

Ingest refuses to write if a previous manifest exists with a different embedding model — switching models requires explicit `--force-reembed` plus a fresh DuckDB file. Prevents silent vector-space drift.

## 11. DuckDB schema

Extends the inline schema in MVP_PLAN.md §2.

```sql
CREATE TABLE cards (
  id                    VARCHAR PRIMARY KEY,
  name                  VARCHAR,
  description           VARCHAR,
  class_or_instance     VARCHAR,
  parent_machine        VARCHAR,
  phase_in_parent       VARCHAR,
  t_emerge              INTEGER,
  t_active_start        INTEGER,
  t_active_end          INTEGER,                -- null = ongoing
  succeeded_by          VARCHAR,
  succeeds              VARCHAR,
  identity_lineage_id   VARCHAR,
  currency_index        FLOAT,                  -- §8.3, recomputed on ingest
  is_currently_active   BOOLEAN,                -- §8.2 derived
  payload               JSON,                   -- full Pydantic dump
  semantic_emb          FLOAT[768],
  state_emb             FLOAT[53],
  triple_emb            FLOAT[128],
  graph_emb_now         FLOAT[64],
  graph_emb_causal      FLOAT[64]
);

CREATE TABLE snapshots (
  id                    VARCHAR PRIMARY KEY,    -- :snap-...
  card_id               VARCHAR REFERENCES cards(id),
  era                   VARCHAR,
  phase                 VARCHAR,
  year_from             INTEGER,
  year_to               INTEGER,
  regime                VARCHAR,
  state                 JSON,                   -- full MachineState dump
  state_emb             FLOAT[53]
);

CREATE TABLE edges (
  edge_id               VARCHAR PRIMARY KEY,
  src                   VARCHAR,                -- node URI (card or other kind)
  dst                   VARCHAR,
  predicate             VARCHAR,                -- :coupledTo, :hasStateVar, etc.
  kind                  VARCHAR,                -- coupling kind enum or null
  weight                FLOAT,                  -- continuous value or 1.0
  t_from                INTEGER,
  t_to                  INTEGER,
  strength_samples      JSON,                   -- [(year, strength), ...] for time-varying couplings; null otherwise
  attrs                 JSON                    -- predicate-specific extras (path_type, observable_signal, etc.)
);

CREATE TABLE nodes (
  uri                   VARCHAR PRIMARY KEY,
  kind                  VARCHAR,                -- card | property | snapshot | place | landmark | lineage | author | tool | commodity | throughput | adaptation
  payload               JSON                    -- kind-specific data; null for pure entity URIs
);

-- HNSW indices
CREATE INDEX cards_sem_hnsw          ON cards    USING HNSW (semantic_emb);
CREATE INDEX cards_state_hnsw        ON cards    USING HNSW (state_emb);
CREATE INDEX cards_triple_hnsw       ON cards    USING HNSW (triple_emb);
CREATE INDEX cards_graph_now_hnsw    ON cards    USING HNSW (graph_emb_now);
CREATE INDEX cards_graph_causal_hnsw ON cards    USING HNSW (graph_emb_causal);
CREATE INDEX snapshots_state_hnsw    ON snapshots USING HNSW (state_emb);

-- Lookup indices
CREATE INDEX edges_src_idx           ON edges (src);
CREATE INDEX edges_dst_idx           ON edges (dst);
CREATE INDEX edges_predicate_idx     ON edges (predicate);
CREATE INDEX edges_temporal_idx      ON edges (t_from, t_to);
```

## 12. Kedro pipeline DAG

One pipeline `ingest_cards_to_kg`. Nodes (in dependency order; nodes on the same level run in parallel):

```
parse_card_yamls (cards/*.yaml → list[MachineCard])
        │
        ▼
validate_cards (Pydantic + arrow-of-time invariant §8.1)
        │
        ▼
load_alias_files (kg/aliases/*.yaml → canonical_maps)
        │
        ▼
extract_triples (cards + alias_maps → list[Triple])
        │
        ├──────────────────────┬─────────────────────┐
        ▼                      ▼                     ▼
extract_nodes        extract_edges          compute_property_idf
        │                      │                     │
        ▼                      ▼                     ▼
load_nodes_table     load_edges_table       (idf_table feeds graph_emb steps)
        │                      │
        └──────────┬───────────┘
                   ▼
        load_cards_table (cards + currency_index + is_currently_active)
                   │
                   ▼
        load_snapshots_table
                   │
        ┌──────────┼──────────┬──────────┐
        ▼          ▼          ▼          ▼
compute_         compute_   compute_   compute_
semantic_emb     state_emb  triple_emb graph_embs
(CF batch)       (deter-    (TF-IDF→   (temporal
                 ministic)  SVD)       node2vec
                                       × 2)
        │          │          │          │
        └──────────┴──────────┴──────────┘
                   │
                   ▼
        write_embeddings_to_cards (and snapshots.state_emb)
                   │
                   ▼
        create_hnsw_indices
                   │
                   ▼
        write_manifest (embeddings_manifest.json)
                   │
                   ▼
        post_ingest_analysis (covariance, df distribution, audit reports)
```

`compute_graph_embs` is one node that internally runs two temporal-walk passes (now + causal) and emits two columns. They share walk infrastructure but use different start-node policies.

Parameters live in `conf/base/parameters.yml`:

```yaml
ref_year: 2026
currency_index_window_years: 200
graph_emb:
  walks_per_node: 20
  walk_length: 40
  embedding_dim: 64
  context_window: 5
  idf_high_df_threshold: 0.6
triple_emb:
  dim: 128
state_emb:
  include_currency_index: true
cloudflare:
  embedding_model: "@cf/google/embeddinggemma-300m"
  reasoning_model: "@cf/google/gemma-4-26b-a4b-it"
  embedding_batch_size: 16
```

Catalog (`conf/base/catalog.yml`) registers card YAML loader, alias YAML loaders, and a DuckDB-backed dataset for cards/snapshots/edges/nodes tables.

## 13. Tool-call protocol

Gemma 4's native tool-call envelope is used; bespoke `<|machine|>` tags are dropped. Tools group into three families.

### 13.1 Citation tools — log claims, return ack

Used for inline assertions during reasoning. Side effect: append to `data/reasoning_traces/{trace_id}.jsonl`. Return: `{"ack": true, "claim_id": "..."}`.

```python
cite_machine(id: str, year: int | None = None)
cite_coupling(src: str, dst: str, kind: str, year: int | None = None)
cite_signal(metric: str, card_id: str, value: float, year: int | None = None)
cite_stress(kind: str, card_id: str)
cite_transition(src: str, dst: str, year: int)
cite_trace(card_id: str, phases: list[tuple[str, int]])     # [(phase, year), ...]
cite_diffusion(path: list[str], years: list[int])           # parallel arrays
```

The parser validates: `cite_machine` ids must resolve to existing cards; `cite_coupling` must match an existing edge or be flagged as `proposed_edge`; `cite_diffusion` paths must be temporally monotone and reachable in `graph_emb_causal`-induced reachability.

### 13.2 Query tools — model actively retrieves

Used mid-reasoning to fetch context. Return: structured JSON.

```python
query_neighbors(card_id: str, hops: int = 1, kind: str | None = None) -> list[CardSummary]
query_by_property(predicate: str, value: str) -> list[CardSummary]
causal_path(src_id: str, dst_id: str, max_hops: int = 8) -> list[PathStep] | None
cards_active_at(year: int, place: str | None = None, era: str | None = None) -> list[CardSummary]
retrieve_similar(card_id: str, channel: Literal['semantic','state','triple','graph_now','graph_causal'], k: int = 5) -> list[CardSummary]
fetch_snapshot(card_id: str, year: int) -> Snapshot      # closest snapshot at-or-before year
fetch_card_payload(card_id: str) -> dict                 # full Pydantic dump for the card
```

`CardSummary` is a compact view: `{id, name, parent_machine, phase_in_parent, t_active_start, t_active_end, currency_index, top_3_couplings}`. Full card payload is fetched explicitly via `fetch_card_payload(id)`.

**Tool total: 7 citation + 7 query + 3 construction = 17.**

### 13.3 Construction tools — propose new machines

See §14 for the lifecycle. Two tools:

```python
propose_machine_stub(stub: dict) -> {"draft_id": str, "lifecycle": "proposed"}
request_card_draft(seed_concept: str, parent_card_id: str | None, era: Literal["MM","DM","LM"], phase: Literal["dawn","day","dusk"], constraints: dict) -> {"draft_id": str, "lifecycle": "drafting"}
check_draft_status(draft_id: str) -> {"lifecycle": "drafting"|"drafted"|"failed", "card_yaml_path": str | None}
```

### 13.4 Dispatcher

`prime_radiant/tools/dispatcher.py` parses Gemma 4 `<|tool_call|>` JSON, validates against per-tool JSON Schema (defined in `prime_radiant/tools/schemas.py`), routes to the implementation, formats the response into `<|tool_response|>`. Tools fail loudly with structured errors that the model can recover from (the multi-turn loop continues with the error in context).

## 14. Machine proposal lifecycle & autoresearch training data

### 14.1 Stub lifecycle

```
proposed   — propose_machine_stub written to proposals/stubs/{draft_id}.yaml
   │       Minimum-required fields per Phase 0 stub-validity gradient
   ▼
drafting   — request_card_draft spawned a drafter subagent; proposals/drafts/{draft_id}.yaml does not exist yet
   │
   ▼
drafted    — drafter completed; proposals/drafts/{draft_id}.yaml exists
   │       Full card YAML; lifecycle_status: "drafted"
   ▼
reviewed   — operator reviewed (manual or via review subagent); proposals/reviewed/{draft_id}.yaml
   │       Sign-off recorded in proposals/review_log.jsonl
   ▼
integrated — moved to data/cards/{slug}.yaml; lifecycle_status: "integrated"
            Re-ingest runs to populate KG
```

### 14.2 Drafter subagent contract

Spawned by `request_card_draft`. A bash command of the form:

```sh
supacode tab new -i "claude 'Draft a Machine Card for seed_concept=\"...\" parent=\"...\" era=\"...\" phase=\"...\". Read docs/CARD_TO_KG.md §14.2, schema.py, the parent card, and the 5 nearest cards by graph_emb_causal. Write to proposals/drafts/{draft_id}.yaml.'"
```

The drafter:

1. Reads the schema and the doc.
2. Fetches the parent card and the 5 nearest cards via `retrieve_similar(parent_card_id, channel='graph_emb_causal', k=5)`.
3. (For prediction tasks) reads `research/SYNTHESIS.md` and the relevant wave findings.
4. Synthesizes a full Machine Card YAML matching the Pydantic schema.
5. Sets `lifecycle_status: "drafted"`, `stub_flag: false`, `wave_source: "drafter-subagent-{draft_id}"`.
6. Writes to `proposals/drafts/{draft_id}.yaml`.
7. Exits.

The reasoning model polls via `check_draft_status` until lifecycle reaches "drafted". The polling is filesystem-based; no inter-process signaling.

### 14.3 Autoresearch training data assembly

Reuses the proposal infrastructure. Pipeline `autoresearch_assemble_training_data`:

1. **Hold-out selection**: choose pivot year `Y` (e.g., 2010). Held-out set = cards with `t_active_start > Y` and `parent_machine = DM` or `LM`. The remaining "pre-pivot" cards form the visible subgraph.
2. **Prompt rendering**: produce N prompt variants asking the model to predict successor / emergent machines, given the pre-pivot subgraph context.
3. **Inference batch**: run each prompt variant K times through Gemma 4 with the tool layer enabled. Collect emitted `propose_machine_stub` and `request_card_draft` calls.
4. **Drafter expansion**: for each `request_card_draft`, run the drafter subagent. Each held-out card has 0..N predicted candidates.
5. **Scoring**: for each (held-out ground-truth card, predicted candidate) pair, compute:
   - Semantic similarity: cosine(GT.semantic_emb, candidate.semantic_emb)
   - Structural similarity: Jaccard over coupling targets + Jaccard over tools + Jaccard over capability_bundle
   - Capability overlap: count of GT.capability_bundle items present in candidate.capability_bundle
   - Plausibility: Opus judge score against rubric (user-owned, see MVP_PLAN.md §4)
   Aggregate via weighted sum (weights as a Kedro parameter).
6. **Prompt-variant ranking**: rank variants by aggregate score across all held-out cards. Top quartile is kept; bottom quartile is mutated (LLM-edit pass) and re-tested. Standard autoresearch loop.

Output: `data/autoresearch/{run_id}/`:
- `prompt_variants.jsonl`
- `predictions/{variant_id}/{card_id}/{draft_id}.yaml`
- `scores.jsonl` — one row per (variant_id, ground_truth_id, prediction_id, score_components)
- `best_prompt.txt` — winning prompt for the next reasoning runtime
- `manifest.json` — pivot year, held-out card IDs, ground-truth count, variant count

Future SFT/RFT signal: the top-quartile (prompt, prediction, ground_truth) triples become training data once we have ~2k of them (per MVP_PLAN.md §"What's deferred").

## 15. Project layout

Standard Kedro layout (https://docs.kedro.org/en/stable/create/minimal_kedro_project/) — `src/` package + layered `data/` + `conf/{base,local}/` + Kedro entry points. Restructured 2026-05-27.

```
prime-radiant/
├── docs/
│   ├── CARD_TO_KG.md                    # this file (authoritative spec)
│   └── CARD_TO_KG_QUESTIONS.md          # append-only ambiguity log
├── conf/
│   ├── base/
│   │   ├── catalog.yml                  # Kedro datasets (cards, db_*, aliases_*)
│   │   ├── parameters.yml               # ref_year, graph_emb knobs, idf threshold, …
│   │   ├── blocklist_predicates.yaml    # predicates excluded from graph_emb
│   │   └── aliases/
│   │       ├── authors.yaml             # author → canonical slug
│   │       ├── tools.yaml               # tool name → canonical slug
│   │       └── commodities.yaml         # commodity → canonical slug
│   └── local/
│       └── credentials.yml.example      # CF tokens template; gitignored
├── data/                                # Kedro layered convention
│   ├── 01_raw/cards/                    # source YAML Machine Cards
│   ├── 02_intermediate/                 # parsed cards, triples
│   ├── 03_primary/                      # canonicalized nodes/edges
│   ├── 04_feature/                      # state_emb, triple_emb (deterministic)
│   ├── 05_model_input/                  # graph used by node2vec
│   ├── 06_models/                       # gensim Word2Vec model files
│   ├── 07_model_output/                 # semantic_emb, graph_emb_* outputs
│   ├── 08_reporting/                    # final consumable artefacts
│   │   ├── prime_radiant.duckdb         # the database
│   │   ├── embeddings_manifest.json     # CF model version stamp per ingest
│   │   └── ingest_errors.json
│   ├── manual_review/                   # operator queues (ambiguous fuzzy matches)
│   ├── reasoning_traces/                # one JSONL per response (cite_* claims)
│   └── poc/                             # POC site artefacts (untouched by Kedro)
├── src/
│   └── prime_radiant/
│       ├── __init__.py
│       ├── __main__.py                  # CLI entry: `python -m prime_radiant`
│       ├── settings.py                  # Kedro project settings
│       ├── pipeline_registry.py         # auto-discovers pipelines/*/
│       ├── pipelines/                   # Kedro-managed pipelines
│       │   ├── ingest_cards/{nodes.py, pipeline.py}    # YAML → triples → DuckDB
│       │   ├── embeddings/{nodes.py, pipeline.py}      # 4 channels per card
│       │   └── autoresearch/{nodes.py, pipeline.py,    # holdout → predict → score → rank
│       │       assemble_training_data.py}              # (legacy orchestrator)
│       ├── kg/                          # library: KG primitives
│       │   ├── shred.py                 # YAML → triples
│       │   ├── canonicalize.py          # alias resolution + fuzzy match
│       │   ├── nodes.py                 # node taxonomy
│       │   ├── edges.py                 # edge taxonomy + strength_samples merge
│       │   ├── temporal_walks.py        # custom temporal node2vec
│       │   ├── currency.py              # currency_index + is_currently_active
│       │   ├── validate.py              # arrow-of-time invariants
│       │   ├── init_db.py               # DuckDB schema bootstrap
│       │   └── kedro_datasets.py        # DuckDBTableDataset
│       ├── embeddings/                  # library: embedding primitives
│       │   ├── semantic.py              # CF batch wrapper
│       │   ├── state.py                 # deterministic
│       │   ├── triple.py                # TF-IDF + SVD
│       │   └── graph.py                 # temporal walks → gensim Word2Vec
│       ├── tools/                       # runtime: tool dispatcher for reasoning loop
│       │   ├── schemas.py               # JSON Schema per tool (17 total)
│       │   ├── dispatcher.py            # tool-call parser + router
│       │   ├── citation.py              # cite_* implementations
│       │   ├── query.py                 # query_* implementations
│       │   └── construction.py          # propose_*, request_*, check_*
│       ├── drafter/                     # runtime: drafter subagent spawning
│       │   ├── spawn.py                 # request_card_draft → supacode tab
│       │   ├── registry.py              # proposals/draft_registry.jsonl I/O
│       │   └── prompt_template.md       # drafter subagent's prompt
│       ├── cf_workers.py                # Cloudflare Workers AI client
│       ├── schema.py                    # Pydantic MachineCard schema
│       └── validators.py                # arrow-of-time validators
├── proposals/
│   ├── stubs/                           # propose_machine_stub outputs
│   ├── drafts/                          # request_card_draft outputs
│   ├── reviewed/                        # operator-reviewed drafts
│   ├── draft_registry.jsonl             # spawn registry
│   └── README.md
├── tests/                               # mirrors src/prime_radiant structure
├── notebooks/                           # (empty for now)
├── pyproject.toml                       # includes [tool.kedro], [tool.hatch.build]
└── uv.lock
```

### Visualising the pipeline DAG

```sh
uv run kedro viz                 # interactive web UI at http://127.0.0.1:4141
uv run kedro registry list       # text list of registered pipelines
uv run kedro registry describe ingest_cards   # node/dataset breakdown
```

`kedro viz` auto-discovers the three pipelines (`ingest_cards`, `embeddings`, `autoresearch`) via `pipeline_registry.py` and renders a clickable graph. v0.1 nodes are unimplemented (raise `NotImplementedError`) — the graph structure is real, the bodies are stubs awaiting Phase 0/1.

## 16. Deferred

Items explicitly out of v0.1 scope:

- **metapath2vec / HIN2Vec** (heterogeneous information network embeddings). Standard weighted temporal node2vec is the v0.1 choice. Upgrade if v0.1 `graph_emb_*` underperforms property-similarity queries in Phase 5.
- **Continuous-time dynamic network embedding (Hawkes-process variants)**. Temporal random walks with monotone time give most of the signal; full CTDNE goes to Phase 4.5.
- **Auto-derived place hierarchy from lat/lon clustering**. Only authored hierarchies in v0.1.
- **Real token-level SFT/RL/RFT on the tool-call protocol**. Autoresearch (§14.3) is the v0.1 substitute. Real fine-tuning at ~2k cold-start traces.
- **Explicit `adaptation_events[]` backfill across cards**. `currency_index` derives from existing fields; backfill is nice-to-have, not blocking.
- **Drafter subagent self-grading / refinement loop**. v0.1 drafters output once and exit; review is operator-driven. Self-refinement after autoresearch loop matures.

## 17. Open questions (tracked, not blocking)

- **CF Workers AI tool-call contract** — **RESOLVED 2026-05-27**. CF exposes Gemma 4 via vLLM's OpenAI-compatible Chat Completions endpoint. Tool schemas use `{"type": "function", "function": {name, description, parameters}}`; tool calls come back structured as `result.choices[0].message.tool_calls[]` (OpenAI shape) with `function.arguments` as a JSON string; thinking chain is `message.reasoning` (separate field, not inline `<|channel|>` markers). See `prime_radiant/cf_workers.py` docstring + `docs/CARD_TO_KG_QUESTIONS.md` Q1/Q3 for full contract.
- **Defunct-machine cross-era couplings semantics**: §8.4 says defunct nodes appear in `graph_emb_now` only as terminal destinations. The French Revolutionary State case (defunct 1799 but with adapted_inheritance couplings to GDPR 2018+) tests this. Re-evaluate after Phase 5 smoke tests — if defunct-but-influential machines cluster incorrectly, refine the walk-start asymmetry rule.
- **Stub validation vs full validation**: `proposals/stubs/*.yaml` are validated against the minimum-required subset; `proposals/drafts/*.yaml` against full schema. Clarify whether the partial-schema validator lives in `schema.py` or a separate `stub_schema.py`.

---

**Change log**:

- v0.1 (2026-05-27) — Initial design, frozen for first Kedro implementation pass.
- v0.1.1 (2026-05-27) — Q1/Q3 resolved: CF Workers AI uses OpenAI Chat Completions wire format; tool calls structured (not inline); thinking chain in `message.reasoning` field. `cf_workers.py` rewritten. `CF_AI_TOKEN` accepted alongside legacy `CLOUDFLARE_API_TOKEN`.
