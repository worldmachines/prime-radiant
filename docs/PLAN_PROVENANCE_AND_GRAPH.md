# PLAN — Provenance, constraints, and the graph layer

**Status**: approved 2026-08-27. Execution begins **after** the escalation-#1 repair lands and
session 3.v is merged to `main` with pipelines regenerated. Nothing here starts before that.

**Authoritative for**: source pinning, constraint formalization, entity identity, the LadybugDB
pilot, and the neurosymbolic verification pipeline. Sits alongside
`docs/PLAN_TRUNK_AND_HEADS.md`, which remains authoritative for trunk-and-heads scope.

---

## 1. Why this plan exists

Session 3.v (2026-08-27) authored 20 cards and, in the process, ran the most thorough audit the
corpus has had. The defects it surfaced fall into two populations with very different economics:

| population | examples from 3.v | caught by |
|---|---|---|
| **Structural** | 343 empty-window couplings; 121+ direction inversions; missing `## Tensions`; empty cross-era lists | a 214-line Python script |
| **Provenance / truth** | 2 fabricated quotations; 28 citations naming an internal brief as author; 5 citations for claims their source does not make; an *inverted* 1922 Rand Revolt gloss; a capacity figure sold as output | adversarial reading + source re-fetching |

The structural half was already being caught cheaply. **The provenance half is where the corpus's
credibility actually lives, and it is currently defended only by expensive human-equivalent
attention.** A reader who finds one fabricated quotation stops trusting the graph; nobody has ever
checked our cardinality constraints.

Two measurements frame everything below:

- **21,490 author fields, 55 URLs, 0 Wikipedia revision ids, 5 DOIs.** The citation graph has
  essentially no resolvable identifiers, so verifying a single citation means guessing which
  article was meant and re-reading it. The 3.v judge spent 71 tool calls doing exactly that.
- **No CI, no pre-commit.** The gate script is good and runs only when someone remembers.

---

## 2. Sequencing and the one hard dependency

```
PHASE 0  (start immediately after merge — mutually independent)
  WS-P1  source pinning + snapshotting      ← START FIRST, cost of delay
  WS-P2  CI / pre-commit
  WS-P5  data dictionary + units

PHASE 1  (decision gate)
  WS-G   LadybugDB pilot ──────────► decide: Cypher or Python as constraint language

PHASE 2  (after WS-P1 lands; implementation language set by WS-G)
  WS-N   neurosymbolic verification    [HARD DEPENDENCY on WS-P1]
  WS-P3  interval constraint table
  WS-P4  entity identity
  WS-P6  derived-layer tests           [may be fully absorbed by WS-G]
```

**Why WS-P1 goes first**: not a dependency argument — a cost-of-delay one. Every card authored
without a pinned source identifier is a card to retrofit later, and the corpus is at 420 heading
past 500. Ladybug can wait two weeks at zero cost; citation debt compounds daily.

**Why WS-G gates Phase 2**: WS-P3, WS-P4 and WS-P6 all get *implemented* in whatever the constraint
language turns out to be. Writing them in Pandera/Python and then migrating to Cypher is the one
piece of genuinely wasted work available here. WS-P6 in particular is largely absorbed if Ladybug
wins — "every edge resolves to a live node" is a Cypher query, not a Pandera schema.

**The hard dependency**: WS-N's entire Tier-0 layer is impossible without pinned, snapshotted
sources. Do not start WS-N before WS-P1 has landed for new cards.

---

## 3. Workstreams

Each is one subagent brief. **Subtree ownership is non-overlapping by design** (per `CLAUDE.md`
dispatch invariant 2); the one shared file is `src/prime_radiant/schema.py`, and only WS-P1 owns it
in Phase 0 — WS-P5 must take its schema edit as a follow-up commit after WS-P1 merges, or be
dispatched in a later cohort.

### WS-P1 — Source pinning and snapshotting `[PHASE 0 · START FIRST]`

**Owns**: `schema.py` (`SourceCitation` only), `phase-1-TODO-cards/prompts/`, `scripts/snapshot_sources.py`, `data/02_intermediate/source_snapshots/`

Extend `SourceCitation` with resolvable identity and a local snapshot:

```yaml
{author: "Wikipedia contributors", work: "Qanat",
 oldid: 1291847362,              # or doi:, or archive_url:
 retrieved: "2026-08-27",
 quoted_span: "Gonabad qanats were built 700 BCE to 500 BCE",
 snapshot_sha256: "a3f1..."}     # local capture, content-addressed
```

- Fields **optional** at first so all 420 cards stay valid; required for *new* cards via the
  authoring guide, enforced later once backfill is underway.
- `scripts/snapshot_sources.py` fetches once and stores text + hash + URL + timestamp. **Fetch at
  authoring time; verify offline forever after.** This is what makes WS-N free to run and immune
  to the ~200/window WebSearch quota, and stable against Wikipedia mutating under us.
- Backfill is opportunistic, not a blocking sweep: new cards first, then highest-risk existing
  cards (anything `[CANON]` carrying a named person or a headline statistic).

**Acceptance**: new cards carry pinned identifiers; snapshot store round-trips; 420 cards still
validate unchanged.

### WS-P2 — CI and pre-commit `[PHASE 0]`

**Owns**: `.github/workflows/`, `.pre-commit-config.yaml`

- **pre-commit**: fast, offline checks only — Pydantic round-trip, `validate_card_collection`, and
  (once WS-N exists) Tier-0 symbolic checks. Must stay fast; a hook that materializes a graph
  database will get bypassed with `--no-verify`, which is worse than no hook.
- **CI**: full `pytest`, the whole-corpus gate, and later the graph build plus constraint suite.
- Promote the session gate (`gate_3v.py`) into a permanent `scripts/gate_cards.py` — it is
  session-named for historical reasons and is now load-bearing.

**Acceptance**: a card with a known defect cannot be committed; CI red on a corpus violation.

### WS-P5 — State-variable data dictionary `[PHASE 0]`

**Owns**: `docs/DATA_DICTIONARY.md`, and a **later** schema commit (see ownership note above)

Closes the standing escalation *"same-named state variables with divergent semantics/normalization"*.
The 51-name registry pins names but not meanings. For each: definition, unit, range, normalization,
and a worked example. Without this, cross-card numeric comparison is not defensible — and 3.v leaned
on exactly that when it claimed `labour_polarization_index` 0.80 / 0.72 / 0.20 was an inversion pair.

**Acceptance**: every one of the 51 names has a definition and unit; conflicting existing uses listed.

### WS-G — LadybugDB pilot `[PHASE 1 · decision gate]`

**Owns**: `src/prime_radiant/graph/` (new), `conf/base/catalog` graph entries

LadybugDB is an embedded property-graph database with Cypher, MIT-licensed, a maintained successor
to the archived `kuzudb/kuzu`. Verified 2026-08-27: 1,673★, 93 commits in August, weekly releases
(v0.19.1), live bindings for Python/Node/Java/Rust/Go. **Risks: 76 of the last 100 commits are from
a single author, it is pre-1.0, and its docs never mention Kuzu.**

**Why it fits**: one cross-era edge carries 13 attributes. That is a property graph. RDF cannot put
attributes on an edge without reification, so RDF would fight the model; a property graph is the
model. The prize is **Cypher as a constraint language** — the 343-edge audit is five lines:

```cypher
MATCH (s:Machine)-[c:COUPLES_TO]->(t:Machine)
WHERE c.window_start > t.t_active_end OR c.window_start > s.t_active_end
RETURN s.id, t.id, c.kind, c.window_start
```

**Scope it as a reversible experiment.** The DuckDB file is a derived, gitignored artifact
regenerated from YAML — the cards are the source of truth — so a new graph store can be stood up
alongside and deleted if it disappoints. Add a `graph` Kedro pipeline that materializes cards into
Ladybug **in parallel with** the existing DuckDB build; port the constraint suite to Cypher; run
both for several sessions and compare.

**Constraints**: pin the version (pre-1.0 minors break). **Do not consolidate the vector layer** —
DuckDB VSS stays until the graph half has proved itself; otherwise two subsystems ride one young
dependency. Adopt for *expressiveness*, never for scale — 420 nodes is nothing.

**Acceptance / decision**: Cypher constraint suite agrees with the Python suite on all known
defects, and is shorter and clearer. If yes, Phase 2 targets Cypher. If no, Phase 2 targets Python
and Ladybug is deleted at no loss.

### WS-N — Neurosymbolic verification pipeline `[PHASE 2 · needs WS-P1]`

**Owns**: `src/prime_radiant/verify/` (new), `pipelines/verify/`

Three tiers, cheapest first. **The model goes last, not first.**

**Tier 0 — symbolic, no model, no network.** Would have caught 5 of the 6 provenance defect classes
found in 3.v:
- *span match* — is `quoted_span` present verbatim in the pinned snapshot? Catches both fabricated
  quotations with `str.find()`.
- *arithmetic* — "N years after `<year>`" with both operands present is a subtraction. The
  "46 years after 1990" error appeared six times.
- *internal consistency* — the same fact in `description`, `notable_instances` and `phase_snapshots`
  must agree. The Irish-assembly trap survived three audits by hiding in instance notes.
- *cross-card contradiction* — same entity, same attribute, different values. The Chamber of Mines
  1887/1889 case, found in 3.v only by luck.
- *basis/unit agreement* — comparisons across mismatched bases are a hard error. Three 3.v defects
  in one rule (capacity vs output; nominal vs real; one-country vs two-country).

**Tier 1 — cheap model (Gemma via the existing `cf_workers.py` client).** For claims a snapshot
supports without quoting verbatim.

> **The design rule that makes this safe: never ask the cheap model for a verdict. Ask it for
> evidence, then verify the evidence symbolically.**

```
Given SOURCE_TEXT and CLAIM, return JSON:
  {"verdict": "supported"|"contradicted"|"not_stated",
   "evidence_span": "<exact sentence copied from SOURCE_TEXT>"}
```

Then string-match `evidence_span` against `SOURCE_TEXT`. **If it is not present verbatim, the model
fabricated its evidence and the result is discarded automatically.** Neural proposes, symbolic
verifies — that is the actual neurosymbolic move, and it means a weak model cannot silently launder
a bad claim. It also makes every green verdict auditable, because it carries the sentence it rested on.

**Tier 2 — Opus, on escalation only**: `contradicted`, `not_stated` on a `[CANON]` claim, a failed
span match, or disagreement between two Tier-1 runs.

**Stated limit — do not oversell this internally.** The 1922 Rand Revolt inversion ("struck against
a widened colour bar" vs against its *erosion*) is fluent, plausible, and requires understanding the
political economy to catch. A cheap entailment check will likely mark it supported. **A checker
weaker than the author has a ceiling, and semantic inversion sits above it.** Build this to stop
spending Opus time on `str.find()` — not to stop spending Opus time.

**Mandatory**: Opus re-judges a random 2% of Tier-1's *green* verdicts each cycle. A fact-checker
nobody checks becomes a rubber stamp, and that is undetectable from the inside.

**Acceptance**: replaying 3.v's known defects, Tier 0 catches the four certain ones; Tier 1 catches
the citation-support failures; the span-verification step rejects any fabricated evidence span.

### WS-P3 — Interval constraint table `[PHASE 2]`

**Owns**: the constraint table (location set by WS-G)

Escalation #1 stalled for weeks on a binary question — *is an empty window legal or a defect?* — that
has no good answer. **Allen's interval algebra (1983) makes it per-kind and declarative:**

| kind | required relation |
|---|---|
| `substrate_provision` | must `overlap` — cannot receive substrate from a dead machine |
| `parasitic_extraction` | must `overlap` — extraction needs a live host |
| `adapted_inheritance` | may be `after` — inheriting from the dead is normal |
| `sublimation_coupling` | may be `after` — obsolescence outlives the obsolete |

This replaces the sweep's string test on kind names (`inherit`/`descend`/…), which was over-literal
and wrongly swept `modeled_on`, `tool_set_evolution_of` and `instance_of`. Ground it in
`research/01-ontology/cross-era-coupling-typology/findings.md` §1.5, §1.1, §1.6, which already state
the co-liveness requirement.

### WS-P4 — Entity identity `[PHASE 2]`

**Owns**: `conf/base/aliases/`, `src/prime_radiant/kg/canonicalize.py`

`canonicalize` fails closed on unknown authors, and ~97 unresolved author strings currently break
`test_ingest_e2e`. Model the alias map on **SKOS** (`prefLabel` / `altLabel` / `exactMatch`) and bind
entities to **Wikidata QIDs** where they exist. The Chamber of Mines 1887-vs-1889 contradiction is an
entity-identity problem wearing a date costume; QIDs make founding dates and successor relations
externally cross-checkable.

### WS-P6 — Derived-layer data-quality tests `[PHASE 2 · may be absorbed by WS-G]`

**Owns**: `tests/data_quality/`

Nothing currently guards the DuckDB tables, embeddings, or ledger. If WS-G succeeds these become
Cypher constraints; if not, Pandera (Kedro-native) or dbt (DuckDB is a first-class target).
**Do not start before the WS-G decision** — this is the workstream most likely to be written twice.

---

## 4. What this plan deliberately does not do

- **No RDF / OWL / RDFS migration.** The model is a property graph with 13 attributes per edge; RDF
  needs reification to express that. OWL is actively wrong for validation — its open-world assumption
  means it infers rather than rejects, and given 1887 vs 1889 it would conclude both are true of
  possibly-different individuals rather than flagging the contradiction. Steal `owl:inverseOf`'s
  discipline (already done via `relation_direction`) and PROV-O's provenance shape (WS-P1); skip the
  stack.
- **No blind sweep of the 121 `substrate_provision` direction inversions.** Correcting one relocates
  an edge between cards, which can breach §B.3 density. The v0.2 `relation_direction` field makes it a
  field write instead. (Note: the field does not yet reach the KG — `kg/shred.py` enumerates coupling
  attributes explicitly and silently drops it. **That follow-up is required** and belongs with WS-G/WS-P3.)
- **No retirement of citation audits or adversarial judging.** Every automated layer here raises the
  floor. None raises the ceiling.

## 5. Open questions for the user

1. Backfill depth for WS-P1 — all 21,490 citations, or `[CANON]` claims with named people and
   headline statistics only?
2. WS-G timebox — how long before the Ladybug pilot is called either way?
3. Whether `parasitic_extraction`'s prose inversions (~⅓ of uses, per the 3.u escalation) get an Opus
   prose pass before or after the `relation_direction` backfill applies. Temporal inference writes the
   *definitional* direction, which will silently disagree with those cards' prose either way.

---

## 6. Decision log (2026-09-10, user)

Phase 0 (WS-P1, WS-P2, WS-P5) and the WS-G gate landed 2026-09-10 (`docs/HANDOFF_2026-09-10.md`).
The user decided:

- **D1 — WS-G verdict accepted: Phase 2 targets Python.** Delete `src/prime_radiant/graph/`,
  `src/prime_radiant/pipelines/graph/`, `conf/base/{catalog,parameters}_graph.yml`, `tests/graph/`
  and the `ladybug` pin, in one commit that salvages `graph/python_checks.py` →
  `src/prime_radiant/checks.py`. Keep the `relation_direction` plumbing in `kg/shred.py` and the
  `triples` catalog entry. WS-P3/P4/P6 are Python.
- **D2 — Backfill depth (§5 Q1): stop at Wikipedia + the ~44 URL/DOI citations + one assisted
  pass over the 25 near-miss Wikipedia titles.** No bulk backfill of books, papers or agency
  reports — pinning a book to a bookseller page manufactures verifiability. New cards pin at
  authoring time (guide §B.4.1).
- **D3 — `DATA_DICTIONARY.md` §9 schema follow-ups.** Land now: the domain-range validator
  (rejects nothing in the current corpus), the 51→56 registry label in three files,
  `command_function_density` → `Float01`, `black_box_depth` `ge=0`. Defer the `unit` enum to a
  **remediation session scheduled immediately after the 3.w smoke test** (546 entries use prose in
  `unit`). In that same session: add `throughput_intensity_index` and re-point the 35 `[0,1]`
  `energy_rate_density` uses to it, leaving the registry name for Chaisson's absolute scale;
  re-author `marginal_benefit_of_complexity` on a zero-centred scale (24 entries / 7 cards).
  `psi` and `triple_alignment_flag` stay blocked in the prompts until a polity PSI-peak field exists.
- **D4 — `relation_direction`:** run `scripts/backfill_coupling_direction.py` now so the field is
  populated; the `parasitic_extraction` prose pass joins the D3 remediation session and edits prose
  to match the field, which is authoritative (v0.2).

Sequence: 3.w smoke test → tooling fixes it surfaces → D1 commit → D3 "land now" commit → D4
backfill → one remediation session (D3 deferred + D4 prose) → authoring resumes at scale.
