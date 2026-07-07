# Phase 1 — Bulk Machine Card generation (supervisor brief)

**MVP phase**: 1 (per `MVP_PLAN.md` §2 "Phase 1 — Bootstrap 200–500 cards")
**Position in plan**: ENTERED 2026-05-25 (Phase 0 + Phase −1 both closed). Authoritative spec is `MVP_PLAN.md` §3 Phase 1; this file is the supervisor's operating manual.
**Closes when**: ≥200 validated cards in `data/cards/`, lineage + cross-era audits PASS, 10-card manual review PASS. At that point rename directory to `phase-1-DONE-cards/`.

---

## 1. Mission

Author ~485 Machine Cards (target revised 2026-05-27 per user direction from ~360 → ~485; MVP_PLAN.md §1.6 range 200-500; absolute floor 200, ceiling 500) as Pydantic-valid YAML files in `data/cards/`. The cards are the corpus the simulator retrieves over for cross-era structural prediction (`WHAT_THIS_IS.md`, `RESEARCH_AUDIT_BRIEF.md` §6.4). The expanded ~485 corpus adds 18 lateral-lens clusters (§1.7.a-r of `outputs/batch-3-plan.md`) — geographic non-Western coverage, cultural-cosmological-ritual, care-reproduction, biophysical-agronomic, criminal-shadow, subaltern-resistance, ecclesiastical-detail, knowledge-epistemic-infrastructure, surveillance-security, gift-reciprocity, trader-diasporas, space-substrate, Paths-as-corridors, cartel-think-tank-foundation — so the knowledge-graph substrate for the Prime Radiant has dense node + edge coverage. The schema is **law** — `prime_radiant/schema.py` v0.1 (1489 lines; 32/32 pytest pass) + `prime_radiant/validators.py` (cross-card rules). Every card MUST validate before landing on main.

You orchestrate; you do not author. Card authoring is delegated to **Sonnet sub-subagents via the `Agent` tool** (the pattern Phase 0 A.3 used for the 6 worked-example cards in `data/cards/`). Your job: dispatch in batches, validate, merge, gate the next batch on the previous batch's signal.

---

## 2. Required reading (in this order)

Read before any dispatch:

1. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/MVP_PLAN.md` — §3 Phase 1 (authoritative); §5 risks 1–9; §7 open design questions (7.1 reverse substrate_jump, 7.2 adjacency peripheral-trap).
2. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/WHAT_THIS_IS.md` — cross-era prediction framing.
3. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/research/SYNTHESIS.md` — **v2** (post-Wave-7); §2 pinned schema, §3 three generators, §4 snapshot-vs-lineage, §5 cross-era coupling typology, §6 80-stub atlas, §10.2 v0.2 patch surface to triage against.
4. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/phase-1-TODO-cards/brief.md` — **this file**.
5. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/phase-1-TODO-cards/prompts/card-authoring-guide.md` — **the sub-subagent system prompt** (722 lines; 29-pitfall reference; ready-to-paste). Sub-subagents read this; you cite sections of it when correcting authoring errors.
6. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/prime_radiant/schema.py` + `prime_radiant/validators.py` — schema law. Spot-check §12.1 hard invariants + the P29 anti-pitfall (`SuccessionType` ↔ `CrossEraCouplingKind` confusion).
7. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/phase-0-DONE-schema/outputs/schema_v0.1.md` — canonical data-dictionary; cite section numbers when correcting cards.
8. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/data/01_raw/cards/` — the 6 Phase 0 worked-example cards: `venice-1500-maritime-trade.yaml` (Place), 3-card JSC lineage chain (`joint-stock-company-mercantile-1602.yaml` + `-industrial-1850.yaml` + `-platform-1980.yaml`), `wikipedia-2001.yaml` (classes-first instance), `bioregional-rewilding-2020.yaml` (LM `motor=null` gauntlet). These are the exemplars for sub-subagents.
9. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md` — Opus judge rubric (7 dimensions, 14 hard-fails, 16 soft-warnings). Spot-check tool for per-batch sample.
10. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/research/09-atlas/dm-mm-industrial-stubs/findings.md` — 80-stub seed list (MM-01–MM-40 + DM-01–DM-40). Each stub block becomes a full card.
11. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/research/01-ontology/cross-era-coupling-typology/findings.md` — 5 Wave-6 LM stubs (open-source-ecosystem, decentralized-identity-protocol, llm-inference-platform, rewilding-project-network, mutual-aid-network-at-scale).
12. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/research/01-ontology/machine-substitution-lineage/findings.md` — 5 canonical lineage chains (JSC, University, CentralBank, Military, InfoSubstrate) and the `succession_type` enum semantics.
13. `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/research/PROGRESS.md` — live phase log; append rows at every batch event.

You do NOT need to read every Wave 0–7 finding. SYNTHESIS v2 is the distilled orientation. Pull individual findings only when a sub-subagent flags a research-silent question.

---

## 3. Authoring mechanics

### 3.1 Sub-subagent dispatch (Agent tool, NOT supacode worktrees)

Cards are short (~700–900 lines of YAML); parallel-cheap; no need for git branch isolation. Use the `Agent` tool with one Sonnet sub-subagent per card (or per small bundle of 2–3 closely-related cards in a lineage chain).

Per-card sub-subagent prompt shape:

- **System prompt**: paste `phase-1-TODO-cards/prompts/card-authoring-guide.md` verbatim. It is the ready-to-paste authoring system prompt.
- **Task**: name the card (id + brief description + atlas stub ID if applicable), absolute output path under `data/cards/<id>.yaml`, reference exemplars to imitate from `data/cards/` (pick the one closest in structure: Place, lineage-chain member, classes-first instance, LM `motor=null`).
- **Constraints**: respect schema §12.1 invariants verbatim; cite sources inline; mark `[CANON]`/`[EXTRAP]` per Wave 0 convention; honest `[STUB]` placeholders beat hallucinated values; round-trip the card through `uv run python -c "import yaml; from prime_radiant.schema import Machine; Machine(**yaml.safe_load(open('data/cards/<id>.yaml')))"` before declaring done.
- **Deliverable**: one YAML file + a 1-paragraph summary noting any schema gap surfaced (NOT silent — gaps go to the supervisor for triage).
- **Word/line budget**: cards in `data/cards/` range 650–900 lines; that's the natural budget.

### 3.2 Parallelism

Up to ~6 sub-subagents in parallel per batch dispatch (Anthropic API rate limits + Sonnet cost; per MVP_PLAN.md §5 risk 9). For lineage chains, dispatch the chain's cards **sequentially** so each card sees its predecessor's `identity_lineage_id` (the Phase 0 A.3 JSC chain pattern).

---

## 4. The batched-dispatch guardrail (load-bearing)

**Do not single-shot the ~485-card dispatch.** Split into 3 sequential batches with a validation gate between each. The guardrail bounds the blast radius of any systematic Sonnet authoring error to ~30 cards instead of all-at-once, and converts the "discover a v0.2 patch at card 80" failure mode into "discover at card 20 of batch 1, batch 2 absorbs." Batch 3 was rescoped 2026-05-27 from 92 → ~350 cards under a single batch-close umbrella via `outputs/batch-3-plan.md` §1.6 (audit-resolution) + §1.7 (~250-card lateral expansion). Original 360-card framing preserved historically below; current authoritative target is ~485 (ceiling 500).

### Batch 1 — Pilot (30 cards) — stress test the schema at scale

Composition (deliberate stress on the patterns Phase 0 A.3 surfaced):

- **6 lineage-chain cards** (3 chains from Wave 6 machine-substitution-lineage, 2 cards each — pick CentralBank Wisselbank-1609 + BoE-Gold-1844, Military Standing-Louis-XIV-1660 + Conscript-Levée-1793, InfoSubstrate Print-Gutenberg-1450 + NewspaperBroadcast-1830). Stresses `successor_of` + `identity_lineage_id` + `succession_type` + `typology_break_pattern`.
- **8 MM atlas stubs** mixed across clusters (e.g., MM-01 British-Empire-State, MM-04 German-Imperial-Nation-State, MM-09 Standard-Oil, MM-10 Ford-Motor-System, MM-12 Bell-System-AT&T, MM-14 US-New-Deal-Admin-State, MM-27 National-Electrical-Grid, MM-31 Post-Humboldtian-Research-University). Stresses `motor` + `heavy_or_light` + `wallerstein_position_*` + `tep_paradigm_*` + `organizational_history`.
- **8 DM atlas stubs** mixed across clusters (e.g., DM-01 Amazon, DM-04 Meta, DM-09 Uber, DM-11 AWS, DM-24 Wikipedia, DM-30 Linux, DM-31 ICANN-IETF-W3C, DM-36 OpenAI). Stresses `cross_era_couplings` density + `class_card`-vs-`notable_instances` discrimination + `dm_current`.
- **5 LM stubs** (all 5 Wave-6 cross-era-coupling-typology stubs: open-source-ecosystem, decentralized-identity-protocol, llm-inference-platform, rewilding-project-network, mutual-aid-network-at-scale). Stresses `motor=null` + `confidence < 0.5 ⇒ [EXTRAP]` + ≥1 (target ≥3 per HF6 soft) `cross_era_couplings` + LM-specific state variables (`capture_resistance_index`, `rewilding_fraction`, `liveness_temporal_coupling`).
- **3 Place / Path / Throughput-heavy cards** (e.g., a DM-04 instance Place; a Path card from the atlas with `is_path=true`; a heavy-Throughput MM card with EROI numbers). Stresses Place-extra and Path-extra discriminator fields.

### Batch 1 gate (BLOCKING)

Before dispatching Batch 2, the supervisor must verify ALL of:

1. **30/30 Pydantic round-trip** (every card loads via `Machine(**yaml.safe_load(...))` without error).
2. **Cross-card validators PASS** on the batch (run `uv run pytest` or invoke validators directly): lineage DAG acyclicity, CrossEraCoupling target-era differs, alias-rewrite idempotency.
3. **Manual spot-check of 5 random cards** by supervisor: read for slop, hallucinated couplings, `[STUB]`/`[EXTRAP]` honesty, source citations inline.
4. **Opus judge spot-check on 3 cards** (sample 1 MM, 1 DM, 1 LM): run the judge per `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`. Each must score ≥6/7 dimensions PASS with zero HF (hard-fail) flags.
5. **No systematic schema gap** surfaced ≥2 times. A gap surfacing once = sub-subagent error (re-prompt that card); ≥2 times = real v0.2 candidate (escalate per §7 below).

If any of the above fails: pause. Triage. Fix the card-authoring-guide.md, re-prompt the affected cards, OR escalate to user. Do NOT dispatch Batch 2 with a known systematic error in flight.

### Batch 2 — Bulk middle (~120 cards)

After Batch 1 PASS: dispatch the bulk of well-understood patterns.

- Remaining MM atlas stubs (~32; MM-02, MM-03, MM-05–MM-08, MM-11, MM-13, MM-15–MM-40 minus the 8 in Batch 1).
- Remaining DM atlas stubs (~32; DM-02, DM-03, DM-05–DM-08, DM-10, DM-12–DM-23, DM-25–DM-29, DM-32–DM-35, DM-37–DM-40).
- 6 more lineage-chain cards (complete the 5 canonical chains: JSC-Mercantile-1602 + JSC-Industrial-1850 + JSC-Platform-1980 are already on disk; Wisselbank + BoE-Gold went into Batch 1; add Fiat-post-Nixon-1971 + Digital-Currency-EXTRAP for CentralBank; remaining Military: Mercantile-1300 + Drone&Cyber-2000; remaining InfoSubstrate: Scribal-pre-1450 + SocialPlatform-1995 + GenAI-EXTRAP; remaining University chain: Medieval-Bologna-1088 + Humboldtian-1810 + Platform-Bayh-Dole-1980).
- ~50 hand-curated MM-Day / MM-Dawn cards from `seeds/mm_dawn_day.txt` if populated; otherwise supervisor curates from MM-era machines not in the atlas (peasant agriculture, manorial system, Roman Catholic Church, medieval guilds, etc.).

### Batch 2 gate

Same 5-point check as Batch 1, scaled to 120 cards: full Pydantic + cross-card validators on the batch; 10-card manual spot-check; 5-card Opus judge spot-check; same v0.2-escalation rule.

### Batch 3 — Final fill (~210 cards)

After Batch 2 PASS: hand-curated MM-Dawn era machines (~60 from `seeds/mm_dawn_day.txt` or supervisor curation), LM-Dawn cards beyond the 5 Wave-6 stubs (~40 from `seeds/lm_dawn.txt` or framework-native-generators §1 forward-application list — permacomputing collective, post-credentialism-network, civic-cred-protocol, etc.; all `[EXTRAP]`), instance cards from `seeds/instances.txt` where load-bearing (~20), Place cards for canonical instances (Venice already on disk; Amsterdam, Antwerp, London, NYC, digital-network as Massey-style Place attachments per the Braudel 8-hub anti-market succession from Wave 1).

### Batch 3 gate

Final 5-point check + the two whole-corpus audits from `phase-1-TODO-cards/STATUS.md`:

- **Lineage-link audit PASS**: every `successor_of`/`preceded_by` closes (no dangling pointers); every `identity_lineage_id` cluster is internally connected.
- **Cross-era coupling audit PASS**: every LM card has ≥3 `cross_era_couplings` to active MM/DM machines (`schema.py` HF6 soft warning becomes hard PASS criterion at Phase 1 close); every cross-era coupling's `target_id` exists on main.

---

## 5. Per-batch protocol

For each batch:

1. **Plan composition** (write to `phase-1-TODO-cards/outputs/batch-<N>-plan.md`: card IDs, atlas/Wave-6 source, lineage-chain dependencies, sub-subagent dispatch order).
2. **Dispatch** via Agent tool. Lineage-chain cards sequential; everything else parallel-batched in groups of ≤6.
3. **Round-trip validate each card** as it lands (Pydantic load + dump diff). Reject cards that don't round-trip; re-prompt the responsible sub-subagent with the specific error.
4. **Move validated cards to `data/cards/`**. Quarantined cards (Pydantic-failed, irrecoverable) go to `phase-1-TODO-cards/outputs/quarantine/<id>.yaml` with a 1-line failure note.
5. **Run batch validators** (`uv run pytest`) on the cumulative `data/cards/`.
6. **Apply the 5-point gate** (per §4).
7. **Append PROGRESS.md row**: batch N dispatched/completed; cards-merged count; cards-quarantined count; v0.2 surfaces if any.
8. **Commit** to main with message format: `Phase 1 batch <N>: <count> cards merged (cumulative <total>/360)` — note the `/360` denominator is preserved for commit-history consistency across all sessions in the Phase 1 run even though the actual target was revised to ~485 on 2026-05-27. The wrapper's `TARGET` env var is what gates loop termination; the denominator string is cosmetic.

---

## 6. Validation harness

Three layers:

### 6.1 Pydantic schema validation (per-card, hard gate)

`Machine(**yaml.safe_load(open(card)))` must succeed. The schema has 15 hard invariants (§12.1) + 7 soft warnings + P29 anti-pitfall. Cards failing hard invariants are rejected; cards triggering soft warnings get the warning noted but proceed.

### 6.2 Cross-card validators (per-batch, hard gate)

`uv run pytest tests/` (the 6 rules in `prime_radiant/validators.py`: lineage DAG acyclicity, CrossEraCoupling target era differs, alias-rewrite idempotency, etc.). Run on cumulative `data/cards/` after each batch.

### 6.3 Opus judge spot-check (per-batch, sampling gate)

Per `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`. Sample 3 cards per batch (1 MM, 1 DM, 1 LM); score against 7 dimensions + 14 hard-fails. A card with a HF flag means either the card needs fixing OR the card-authoring-guide.md needs a clarification (escalate as v0.2 candidate per §7).

---

## 7. v0.2 patch surface handling

The aggregated v0.2 patch surface is documented in `SYNTHESIS.md` §10.2: (i) scorecard H1/H4 substrate_jump misuse, (ii) brief word-budget under-calibration (Wave 7 phase-overlap), (iii) Wave 6 6-vs-10 enum reconciliation already done, (iv) 7 Phase 0 deferred V2.1–V2.7 items + 3 round-trip surfaces (`phase-0-DONE-schema/outputs/implementation_notes.md` + `spec-iteration-notes.md`).

**During Phase 1, you do NOT patch the schema unless a v0.2 candidate is operationally blocking authoring.** Operationally-blocking means: ≥3 cards in a single batch hit the same gap, with no card-authoring-guide.md workaround that produces an honest card. Anything else (single-card edge cases, design-tagged speculation, low-impact patches) gets logged to `phase-1-TODO-cards/outputs/v0.2-surfaces.md` for batched absorption into a schema v0.2 release after Phase 1 closes.

Schema bumps require: (a) supervisor escalates to user with the ≥3-card evidence; (b) user approval before any edit to `prime_radiant/schema.py`; (c) all already-validated cards re-validated against the patched schema before Phase 1 resumes.

---

## 8. Boundaries

- **Cards are CLASSES by default** (`card-authoring-guide.md §B.1`). Instances live as `notable_instances` on the class. Promote instances to their own cards only when ≥2 of the criteria in §B.1 hold. Singular load-bearing exceptions are enumerated; do not invent new ones.
- **LM Machines MUST have `motor=null`** (schema §12.1.2). LM Machines SHOULD have ≥3 `cross_era_couplings` to MM/DM (HF6 soft; Phase-1-close hard).
- **`confidence < 0.5` ⇒ `canon_flag` includes `EXTRAP`** (§12.1.7). Apply per-LM-card and per-coupling.
- **Honest `[STUB]` placeholders beat hallucinated values**. The simulator depends on knowing what is and is not known.
- **No code in `research/<brief>/`** (per `CLAUDE.md`). Phase 1 writes only to `data/cards/`, `phase-1-TODO-cards/outputs/`, `phase-1-TODO-cards/STATUS.md`, and `research/PROGRESS.md`.
- **Don't auto-promote LLM-emitted `<|new_machine|>` stubs** — those come from the Phase 5 LLM edit agent at simulation time and go to `proposals/`. Phase 1 is hand-curated bulk gen, not simulation output.
- **Cost track**: 500 cards × ~3k output tokens ≈ $20–40 on Sonnet. Switch to Haiku if Sonnet balloons past $60 (MVP_PLAN.md §5 risk 9).
- **Do NOT modify the schema, the canonical findings, or `research/SYNTHESIS.md`** during Phase 1. Those are frozen contracts. v0.2 patch absorption is post-Phase-1.
- **MVP_PLAN.md §7 open design questions** (reverse substrate_jump detection; adjacency peripheral-trap re-weighting) are forward-looking; they bite at Phase 5, not Phase 1. Do NOT try to resolve them inside Phase 1.

---

## 9. Reporting

- **Per-batch**: row in `research/PROGRESS.md` at dispatch + at completion. Format follows the Wave 7 pattern (timestamp, batch ID, status, notes including card count, quarantine count, v0.2 surfaces).
- **Per-card**: only log if quarantined or v0.2-surfacing. Successful cards land silently in `data/cards/`.
- **Phase-1 STATUS.md**: check off boxes as each batch + audit completes; append a "Notes" entry per batch with surfacing summary.
- **User check-ins reserved for**: (a) any schema-bump escalation, (b) Batch 1 gate FAIL, (c) Phase-1-close (write the consolidated handoff report).

---

## 10. Completion

Phase 1 closes when:

1. ≥200 cards on main in `data/cards/` (target revised 2026-05-27 to ~485; floor 200 + ceiling 500 per MVP_PLAN.md §1.6).
2. Pydantic + cross-card validators all PASS on the cumulative corpus.
3. Lineage-link audit PASS (no dangling `successor_of`/`preceded_by`; `identity_lineage_id` clusters connected).
4. Cross-era coupling audit PASS (every LM card has ≥3 cross_era_couplings; every coupling `target_id` exists).
5. 10 random cards manually reviewed by supervisor with no rejections.
6. `data/prime_radiant.duckdb` populated with all cards (raw load — embeddings come in Phase 2; the duckdb load is just a sanity-check that the schema round-trips through the DB as well as the YAML).

At close: append "Phase 1 complete" row to PROGRESS.md, rename directory `phase-1-TODO-cards/ → phase-1-DONE-cards/`, hand off to Phase 2 (DuckDB + VSS + multi-view embeddings per MVP_PLAN.md §3 Phase 2).

---

## 11. Continuity

Predecessor phases: Phase 0 (schema pin) closed 2026-05-25T07:19Z; Phase −1 (residual research) closed 2026-05-25T08:55Z (SYNTHESIS v2 committed). 30 findings.md files on main across Waves 0–7. 6 worked-example cards already in `data/cards/`. The research substrate is complete.

Successor phase: Phase 2 (DuckDB + VSS + multi-view embeddings). Phase 1's output is its input.

The schema is law. The atlas + Wave-6 LM stubs + Wave-6 lineage chains are the seed. The card-authoring-guide is the system prompt. The batched-dispatch guardrail is what bounds blast radius. Go.
