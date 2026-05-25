> **SUPERSEDED 2026-05-24** — this handoff doc is replaced by `phase-0-TODO-schema/brief.md` (independent-synthesis approach) and `phase-1-TODO-cards/prep.md` (Part A stack-validation tasks extracted). Kept here for historical reference.

# Phase 0 handoff — pin the Machine Card schema

**Audience**: the agent picking up Prime Radiant after the research phase closes (Waves 6 + 7 merged).
**Scope**: Phase 0 of `MVP_PLAN.md` — pin `schema.py`, hand-author three worked-example cards, finish Phase 0-independent prep. **Stop before Phase 1** (bulk card generation).
**Expected duration**: not time-capped per user direction (`MVP_PLAN.md` TL;DR item 2). Optimize for correctness over speed.

---

## 0. Context you don't have

You are inheriting a project mid-flight. Read these *in order* before any action:

1. `CLAUDE.md` — repo conventions, uv discipline, research-phase rules, agent guidance.
2. `WHAT_THIS_IS.md` — project vision; explains *why* this exists. Read it once even if you're tempted to skip.
3. `MVP_PLAN.md` — the authoritative build plan. Phase 0 is your section; TL;DR + Phase −1 + §6 are also load-bearing.
4. `RESEARCH_AUDIT_BRIEF.md` — live spec from the cross-era reframe. **§6 clarification axes are committed working spec** (classes-first granularity, snapshot-vs-lineage rule, cross-era coupling typology with 5-element enum, the four prediction-task modes). Treat these as decided, not open.
5. `research/PROGRESS.md` — wave-status log; verify the state described in §1 below matches reality.
6. `research/SYNTHESIS.md` §2 — schema baseline. **Extend, do not replace.**

Then the research findings (delegate long reads to `Agent` subagents with `subagent_type="Explore"` to avoid burning your context):

7. Wave 6 findings (all four are mandatory):
   - `research/01-ontology/cross-era-coupling-typology/findings.md` — supplies the cross-era Coupling enum and the `substrate_jump` pathway type
   - `research/01-ontology/machine-substitution-lineage/findings.md` — supplies the snapshot-vs-lineage discrimination rule and the `succession_type` enum
   - `research/02-causal-substrate/framework-native-generators/findings.md` — supplies generator pseudocode (Phase 4 concern, but you may need typed inputs in the schema)
   - `research/09-atlas/dm-mm-industrial-stubs/findings.md` — **read §3.1 (field-level failures) and §3.2 (enum gaps) BEFORE anything else.** This is the schema-stress report from instantiating 80 cards against an early-draft schema. Whatever §3.1/§3.2 flag MUST be absorbed before you start authoring.
8. Wave 7 findings if they exist (check `PROGRESS.md`; folder paths will be listed there):
   - `cross-era-validation-scorecard` — gates Phase 5, not Phase 0, but check for field implications
   - `phase-overlap-mechanics` — may introduce schema fields for three-machine simultaneity
   - `mesa-boundary-renegotiation` — Phase 4 concern; check for schema implications
9. `research/01-ontology/bryant-onto-cartography/findings.md` (v2) — the Machine/Place/Path/Throughput substrate (load-bearing primary source for the schema's typed core).

---

## 1. State verification — run these before any work

```bash
cd /Users/aneeshsathe/Code/prime-radiant
git status                                                # expect clean tree
git log --oneline -10                                     # sanity: recent commits
cat research/PROGRESS.md | tail -30                       # expect Wave 6 (and ideally Wave 7) marked complete

# All four Wave 6 findings must exist:
ls research/01-ontology/cross-era-coupling-typology/findings.md
ls research/01-ontology/machine-substitution-lineage/findings.md
ls research/02-causal-substrate/framework-native-generators/findings.md
ls research/09-atlas/dm-mm-industrial-stubs/findings.md

# These should NOT exist yet (you create them):
ls schema.py                                              # expect: No such file
ls data/cards/                                            # expect: empty or missing
ls seeds/                                                 # may be empty

# Environment:
cat .env                                                  # confirm ANTHROPIC_API_KEY, LLAMA_*, GEMMA_* paths set
uv sync                                                   # bring deps up to lockfile
```

If any Wave 6 findings.md is missing, **STOP and surface the discrepancy to the user.** Don't try to proceed from a partially-merged research state.

---

## 2. The work

Two parts. Part A (prep) can run in parallel with reading; Part B (schema) is the headline artifact.

### Part A — Phase 0-independent prep (per `MVP_PLAN.md` §6)

These are quick and worth front-loading because they fail fast if the local stack is broken:

1. **DuckDB+VSS smoke test**. Extend `scripts/verify_stack.py` (or write a new one) that:
   - `INSTALL vss; LOAD vss;` in a fresh DuckDB
   - Creates a table with three FLOAT[] columns sized 50, 64, 768 (placeholder embeddings)
   - Inserts synthetic vectors
   - Creates HNSW indices on each
   - Runs a nearest-neighbor query against each
   - Persists to a throwaway `.duckdb` file; confirms round-trip

2. **llama.cpp + gemma3-embedding round-trip**. Confirm `LLAMA_EMBEDDING_BIN` + `EMBEDDING_MODEL_PATH` work end-to-end: call the binary on a dummy string, get a 768d float vector, insert into DuckDB FLOAT[768], retrieve, compare element-wise (no precision loss beyond float32).

3. **Gemma 3 4B no-context prompt**. Confirm `LLAMA_CPP_BIN` + `GEMMA_MODEL_PATH` produce coherent text. Bonus: test whether the model can emit primitive-grammar tag syntax (`<|machine|>`, `<|trace|>`) without few-shot priming. Just note the drift level — informs Phase 4 prompt design later.

4. **Hand-curated seed files**. Create:
   - `seeds/mm_dawn_day.txt` — ~60–80 concept names per `MVP_PLAN.md` Phase 1 starter list
   - `seeds/lm_dawn.txt` — ~40–60 LM-Dawn concept names (all `[EXTRAP]`)
   - `seeds/instances.txt` — singularly load-bearing instances (Wikipedia is canonical; add others only with clear evidence per `RESEARCH_AUDIT_BRIEF.md` §6.1)
   One concept per line; `#` comments allowed.

### Part B — Pin `schema.py` (the headline work)

Inputs:
- `research/SYNTHESIS.md` §2 — baseline (extend, don't replace).
- All four Wave 6 findings (and Wave 7 if merged).
- `RESEARCH_AUDIT_BRIEF.md` §6 — committed working spec.
- `MVP_PLAN.md` Phase 0 schema sketch — illustrative; reconcile against findings.

Process (don't skip steps):

1. **Read `dm-mm-industrial-stubs/findings.md` §3.1 + §3.2 first.** Make a list of every flagged field-level failure and every flagged enum gap. These constraints win against any draft sketch.

2. **Read the other three Wave 6 findings.** Extract:
   - The 5-element cross-era coupling typology + `temporal_window` field shape (`cross-era-coupling-typology`)
   - The snapshot-vs-lineage discrimination rule + `succession_type` enum (5 values: evolution / substitution / adaptation / hostile_takeover / substrate_jump per `RESEARCH_AUDIT_BRIEF.md` §3)
   - Generator typed inputs (`framework-native-generators` — may name fields the LLM-edit agent will read in Phase 4)

3. **Compile a contract table.** Write `schema_field_table.md` at repo root with three columns: `field_name | research_source (file path + section) | constraint (type, range, allowed values)`. Every field in your schema must have an entry. This is the audit trail.

4. **Write `schema.py`** in Pydantic v2. Structure:
   - `MachineCard` — the top-level type per `MVP_PLAN.md` Phase 0 sketch (all SYNTHESIS §2 baseline fields + all Wave 6 additions)
   - Secondary types: `MachineState`, `AdaptationEvent`, `CrossEraCoupling`, `InstanceRef`, `Source` (new) plus `Path`, `Throughput`, `StateVariable` (from SYNTHESIS §2)
   - Use `Literal[...]` for enums (13 from SYNTHESIS §2 + new Wave 6 enums)
   - Use `Optional[...]` discipline: required vs optional per `RESEARCH_AUDIT_BRIEF.md` §6.5 (stub-validity gradient)

5. **Hand-author three worked examples** (the decision gate):
   - `data/cards/jsc-mercantile.json` + `jsc-industrial.json` + `jsc-platform.json` — proves snapshot trajectory + lineage links + `succession_type` chain across MM-Dawn → MM-Day → MM-Dusk → DM-Day
   - `data/cards/venice-1500-maritime.json` — proves Place + cross-era couplings + the SYNTHESIS §5 instantiation test (demoted from primary spike to schema validation)
   - `data/cards/wikipedia.json` — proves `class_or_instance="instance"` + DM-Dawn template behavior
   
   Every field populated honestly. If a field cannot be filled, either drop it from the schema OR use a sentinel ("didn't exist for this machine"). The sentinel choice is per-field, not global.

6. **All three examples must round-trip through Pydantic** without validation errors. Write `scripts/validate_cards.py` that loads each JSON, instantiates `MachineCard`, dumps back to JSON, and confirms semantic equality (modulo ordering).

7. **Commit** when all three examples validate. Suggested message:
   > Pin Machine Card schema v0.1 against Wave 0–6 (and Wave 7 if present) findings; three hand-authored reference cards (JSC lineage / Venice / Wikipedia).

---

## 3. What NOT to do

- **Do not start Phase 1 (bulk card generation).** That's the next handoff. Stop after the three worked examples + commit.
- **Do not modify any `research/<brief>/findings.md` or `brief.md`.** The research phase is closed. If you find a flaw, flag it in a new `SYNTHESIS_OPEN_QUESTIONS.md` at repo root or escalate to the user.
- **Do not write `.py` or `.ts` files inside `research/`.** Per `CLAUDE.md` and the `feedback-research-no-code` memory. `schema.py` lives at repo root.
- **Do not rewrite `SYNTHESIS.md`.** A v2 is the supervisor's task post-Wave 7, not yours.
- **Do not silently invent fields, enums, or types** without research grounding. If you need something and can't find research support, write it but flag with a comment at the field's definition: `# [UNGROUNDED] — added because <reason>; needs Wave 8 or user escalation`. Then surface these in your handoff doc.
- **Do not redesign Phase 4** (autoresearch loop, judge rubric). That is user-owned per `MVP_PLAN.md` §6 and the supervisor's reply.
- **Do not skip the worked examples.** They are the gate, not optional.
- **Do not invoke `pip` directly.** Use `uv add`, `uv sync`, `uv run` per `CLAUDE.md`.

---

## 4. Decision-gate checklist

Before declaring Phase 0 complete, all of these must be true:

- [ ] `schema.py` exists at repo root with all SYNTHESIS §2 baseline fields integrated
- [ ] All Wave 6 fields integrated: `class_or_instance`, `notable_instances`, `instance_of`, `phase_snapshots`, `adaptation_events`, `identity_lineage_id`, `succession_type`, `succeeds`, `succeeded_by`, `cross_era_couplings`, `semantic_emb`, `state_emb`, `graph_emb`, `stub_flag`, `stub_lifecycle`, per-field `sources`, `canon_flag_per_field`
- [ ] Wave 7 fields integrated if Wave 7 merged
- [ ] Secondary types defined: `MachineState`, `AdaptationEvent`, `CrossEraCoupling`, `InstanceRef`, `Source` (new) + `Path`, `Throughput`, `StateVariable` (from SYNTHESIS §2)
- [ ] `schema_field_table.md` at repo root with `field → research_source → constraint` mapping
- [ ] `data/cards/jsc-mercantile.json` + `jsc-industrial.json` + `jsc-platform.json` exist and round-trip validate
- [ ] `data/cards/venice-1500-maritime.json` exists and round-trips
- [ ] `data/cards/wikipedia.json` exists and round-trips
- [ ] `seeds/mm_dawn_day.txt`, `seeds/lm_dawn.txt`, `seeds/instances.txt` exist
- [ ] DuckDB+VSS smoke test passes (`scripts/verify_stack.py` or equivalent)
- [ ] llama.cpp + gemma3-embedding round-trip works
- [ ] Gemma 3 4B no-context prompt runs
- [ ] `scripts/validate_cards.py` (or equivalent) loads all five JSON cards without error
- [ ] Git tree clean; no untracked debris; commit landed on `main`

---

## 5. Handoff to Phase 1

When Phase 0 is done, write `PHASE_1_HANDOFF.md` capturing:

- What schema you pinned (link `schema.py` + `schema_field_table.md`)
- What surprised you in Wave 6/7 findings (post-hoc reactions worth knowing — these don't go in memory; they go in the handoff so the next agent has the same insight you do)
- Any `[UNGROUNDED]` decisions and why
- Any fields you marked sentinel ("didn't exist for this machine") and why
- Known schema risks for Phase 1 to watch (e.g., enums that felt under-specified; fields that may need migration)
- Open questions you couldn't resolve

The next agent's first action will be to read `PHASE_1_HANDOFF.md` + `MVP_PLAN.md` Phase 1 + your schema. Their job is bulk card generation via Claude Sonnet API, targeting 200–500 cards (`MVP_PLAN.md` TL;DR item 6).

End your session with a single commit on `main`. Do not push.

---

## 6. Working discipline

- **Use TaskCreate to track Phase 0 steps.** This is multi-step work; a task list will help you and the user see progress.
- **Save memories** when the user corrects an approach or confirms a non-obvious choice. The auto-memory system is at `~/.claude/projects/-Users-aneeshsathe-Code-prime-radiant/memory/`. Check existing memories before writing new ones — the `project-prime-radiant` memory has the current project framing; the `feedback-*` memories carry behavioral rules.
- **Delegate long reads.** Each Wave 6 finding is 2000–3500 words. Use `Agent` with `subagent_type="Explore"` to extract specific sections (e.g., "read `dm-mm-industrial-stubs/findings.md` §3.1 and §3.2 and report the exact list of field-level failures and enum gaps") rather than reading each in full into your context window.
- **Ask before guessing.** If you hit a non-obvious schema decision with multiple defensible options (e.g., should `phase_snapshots` be a dict keyed by tuple, a list of records, or a separate table referenced by id?), use `AskUserQuestion` with 2–3 framed options. Each option should cite the constraint pulling toward it. Don't ask open-ended questions — concrete trade-offs only. But spend up to a minute on read-only investigation first so your question is precise.
- **Verify, don't trust.** When this handoff doc names a file path or finding section, confirm it exists before acting on it. Research findings may have shifted between when this doc was written and when you run.
