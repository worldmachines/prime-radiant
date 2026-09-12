# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

Prime Radiant is a planned **civilizational machine simulator** for Rao's three world-machine eras — Modernity (Dusk), Divergence (Day), Liveness (Dawn). Since 2026-07-18 the target architecture is **trunk and heads**: a deterministic, citable model trunk (cards → KG → embeddings → 17 tools → potentials/tension ledgers) with interchangeable output heads — **query**, **prediction**, **prophecy** (six registers), and **story** (Calvino). `docs/PLAN_TRUNK_AND_HEADS.md` is the authoritative plan for this scope, including the six adopted workstreams (Trunk API, tension headings, potentials/tension ledger, Salience Observatory, Divergence Ledger, Atlas, prophecy head, panels). See `MVP_PLAN.md` for the original trunk build plan; `2026-04-27.md` is the longer-horizon PRD (journal exception — do **not** migrate it).

**Current state (2026-07-18)**: research (Phase −1), schema pin (Phase 0), ingest + embeddings (Tiers 1–2), and the 17-tool layer (Tier 3) are **built and tested**. Card authoring (Phase 1) is at **255/500 cards** (paused at session 3.o; resume only after the tension-heading prompt update — see the plan §5). The autoresearch nodes are stubbed and are now specced as **per-head tournament/eval infrastructure**, not prediction-only; judge rubrics: `phase-4-TODO-reasoning/prompts/opus-prediction-judge.md` (prediction) and `opus-prophecy-judge.md` (prophecy, new). JEPA is **retired** (user decision F). **Read `docs/HANDOFF_<latest-date>.md` first** — it is the authoritative session-to-session state document and where-to-pick-up guide.

## Tech stack

- Python 3.13+, managed with **uv** (`pyproject.toml`, `uv.lock` committed). Never invoke pip directly — use `uv run`, `uv sync`, `uv add`. Hatchling build backend; **`src/` layout per Kedro convention** (package at `src/prime_radiant/`).
- **Kedro 1.4+** for declarative pipelines (`uv run kedro run`, `uv run kedro viz`). Three pipelines registered: `ingest_cards`, `embeddings`, `autoresearch`. See `docs/CARD_TO_KG.md` §12 + §15.
- **DuckDB + VSS** for storage / vector index (single `.duckdb` file at `data/08_reporting/prime_radiant.duckdb`).
- **Cloudflare Workers AI** for inference — no local llama.cpp:
  - `@cf/google/embeddinggemma-300m` for 768d embeddings
  - `@cf/google/gemma-4-26b-a4b-it` for reasoning (OpenAI Chat Completions wire format)
  - `.env`: `CLOUDFLARE_ACCOUNT_ID` + `CF_AI_TOKEN` (CF API token with `Workers AI: Run` scope)
- **Claude Sonnet via the Anthropic SDK** for one-shot bulk card generation only (Phase 1).
- **Claude Opus via the Anthropic SDK** for autoresearch judge scoring.
- networkx for in-memory graph (custom temporal random walks), gensim for node2vec training, pydantic v2 for card schema.

## Commands

```sh
uv sync                                  # install deps from uv.lock
cp .env.example .env                     # then fill in ANTHROPIC_API_KEY, CLOUDFLARE_ACCOUNT_ID, CF_AI_TOKEN

# Tests
uv run pytest                            # full suite (1858 passed, 1 xfailed as of 2026-09-11)
uv run ruff check                        # lint — gating in CI; see docs/TOOLING.md
uv run basedpyright                      # type check — report-only, 432 errors as of 2026-09-11
uv run python scripts/export_card_schema.py --check   # card JSON Schema is in sync

# Kedro pipeline operations
uv run kedro registry list               # show registered pipelines
uv run kedro registry describe <name>    # node / dataset breakdown for one pipeline
uv run kedro viz                         # interactive pipeline graph at http://127.0.0.1:4141
uv run kedro run --pipeline=ingest_cards # ingest + embeddings have real nodes; autoresearch is stubbed
```

The DuckDB and embedding parquets are **derived, gitignored artifacts** — regenerate them after card changes (exact commands in the latest `docs/HANDOFF_*.md`; the embeddings run needs `CF_AI_TOKEN` in `.env`). If `uv run kedro`/`uv run pytest` fail with "Failed to spawn" or "bad interpreter", the venv's shebangs are stale (this repo was moved once): `rm -rf .venv && uv sync`.

Linter is not configured. Build backend is hatchling.

## Architecture (per MVP_PLAN.md + docs/CARD_TO_KG.md)

```
research/findings.md  →  src/prime_radiant/schema.py (Pydantic)
                                ↓
Sonnet API  ──────────►  ~485 Machine Cards as YAML (data/01_raw/cards/)
                                ↓
[Kedro] ingest_cards pipeline: shred YAML → triples → nodes/edges → DuckDB
                                ↓
[Kedro] embeddings pipeline: four channels per card
        semantic_emb (768d) via @cf/google/embeddinggemma-300m
        state_emb (53d) deterministic + currency_index
        triple_emb (128d) TF-IDF → SVD
        graph_emb_now / graph_emb_causal (64d each) — temporal node2vec
                                ↓
        DuckDB + VSS (data/08_reporting/prime_radiant.duckdb) with 6 HNSW indices
                                ↓
@cf/google/gemma-4-26b-a4b-it via Cloudflare Workers AI — multi-turn tool-call loop
   emits OpenAI-format function calls dispatched to 17 tools:
     cite_*    — log claims (7 tools)
     query_*   — retrieve from KG mid-reasoning (7 tools)
     propose_*/request_*/check_* — proposal lifecycle (3 tools)
                                ↓
src/prime_radiant/tools/dispatcher.py validates + routes
src/prime_radiant/drafter/spawn.py spawns supacode subagents for card drafting
                                ↓
[Kedro] autoresearch pipeline: holdout-set training-data assembly
```

The diagram above is the **trunk**. On top of it sit four **heads** (each = prompt + judge rubric + eval harness): **query**, **prediction** (`opus-prediction-judge.md`), **prophecy** (`prophecy-composer.md` + `opus-prophecy-judge.md`; registers: Seldon, Delphic, visionary, quatrain, McLuhan, Toffler), and **story** (Calvino; narrator succession = the register menu). Planned trunk extensions: corpus digest + trunk API (`ask(question, head, …)`), `ledger` pipeline (prime movers + tensions), `salience` pipeline (Observatory). Full plan: `docs/PLAN_TRUNK_AND_HEADS.md`. See `docs/CARD_TO_KG.md` §13 for the tool families and §14 for the proposal lifecycle. The reasoning loop is model-agnostic by design — Gemma today, behind an adapter seam; never hardcode a provider in trunk or head logic.

## Where things stand (what's built vs not)

The gating that used to live here is resolved: all 30 research briefs are accepted (`research/PROGRESS.md`), and the schema is pinned at `src/prime_radiant/schema.py` (1,489 lines, Pydantic v2) with cross-card rules in `validators.py`.

**Built and tested** (`src/prime_radiant/`): `kg/` (shred → canonicalize → nodes/edges → temporal walks → DuckDB), `embeddings/` (all four channels), `tools/` (17 tools: 7 `cite_*`, 7 `query_*`, 3 construction; dispatcher validates + routes), `drafter/` (spawn + registry), `cf_workers.py` (live-verified CF client), `jepa/baseline.py` (Tier 0 kNN). Kedro pipelines `ingest_cards` and `embeddings` have real node bodies.

**Not built**: the trunk API / runnable entrypoint (WS0 — the top priority; `chat_with_tools` ↔ dispatcher primitives exist but nothing wires them into a runnable "ask a question" app); the `autoresearch` pipeline bodies (all 6 nodes raise `NotImplementedError` — now specced as the per-head tournament harness, plan §10); the `ledger` and `salience` pipelines (WS1/WS2); the Divergence Ledger (WS3); the Atlas (WS4); the prophecy and story heads (prompts drafted, no code); Phase 5 smoke-test scripts. **Retired**: JEPA (decision F, 2026-07-18) — `jepa/baseline.py` stays as a yardstick only.

**Active workstreams** (see `docs/PLAN_TRUNK_AND_HEADS.md` §3 for phasing): (1) WS0 trunk API; (2) Phase 1 card authoring, 255/500 — **before resuming session 3.o**, update the authoring prompts with the Tensions-heading requirement (plan §5), then resume via `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`; (3) `scripts/augment_tensions.py` batch pass over the existing 255. After each card batch, run `uv run python scripts/bootstrap_aliases.py` before commit — `canonicalize` fails closed on unknown authors/tools and new cards break ingest otherwise.

## Subagent dispatching (load-bearing — read before launching anything)

- **Every agent maintains `AGENT_STATE.md` at its worktree root, committed with every
  chunk** (user directive 2026-08-10, after three agents died minutes from done at a token
  wall). Format: (1) mission one-liner; (2) DONE — with commit hashes; (3) IN PROGRESS —
  exactly where work stands, including uncommitted file paths; (4) NEXT — the remaining
  steps in order; (5) HOW TO RESUME — the commands/reads a successor needs. The
  orchestrator's brief to every agent must demand this file; a successor agent resumes
  from the branch's `AGENT_STATE.md` + committed chunks, never from a dead transcript.
  Delete the file in the final commit before reporting complete (a finished branch needs
  no resume instructions). Uncommitted work is still lost at a wall — the state file
  reduces the blast radius; commit-per-chunk remains the primary defense.

When launching parallel `claude` subagents (research, implementation, drafter, etc.):

- **ALWAYS use worktrees, NEVER tabs in the shared working tree.** Pattern: `supacode repo worktree-new --branch <name> --base main` first, then `supacode tab new -i 'claude --dangerously-skip-permissions "<prompt>"'` inside that worktree. Reason: agents in a shared worktree clobber each other's branch state via `git checkout`, silently overwriting uncommitted work. Incident: 2026-05-27 — Foundation, AI Interfaces, and Drafter all reported HEAD shifting mid-session when launched as tabs sharing a worktree; MVP_PLAN.md edits were lost when Foundation's branch operations reverted the working tree.
- **Interactive `claude` only, and always `--dangerously-skip-permissions`.** Both rules, and the reasoning, are in the global `~/.claude/CLAUDE.md`, which loads alongside this file — not restated here.
- **Completion detection via sentinel file** (e.g. `/tmp/pr-<name>-DONE.txt`) **watched with the `Monitor` tool**. Don't poll tab buffers. Supacode-tab subagents run as independent claude processes outside your harness — there is **no auto-notification**. Unless you arm a watcher, you'll only know the agent finished when the user tells you. **Arm a `Monitor` for every worktree subagent you dispatch.** Pattern (load-bearing — copy verbatim and edit the two `<name>` / `<branch>` placeholders):

  ```python
  Monitor(
      description="<name> subagent sentinel — fires when /tmp/pr-<name>-DONE.txt appears",
      persistent=True,           # session-long; no 1-hour cap
      timeout_ms=3_600_000,      # ignored when persistent=True
      command="""SENTINEL=/tmp/pr-<name>-DONE.txt
  until [ -f "$SENTINEL" ]; do sleep 30; done
  SENTINEL_BODY=$(cat "$SENTINEL")
  BRANCH_TIP=$(git -C /Users/aneeshsathe/Code/worldmachines-related/prime-radiant log <branch> --oneline -1 2>/dev/null || echo "branch not visible")
  AHEAD=$(git -C /Users/aneeshsathe/Code/worldmachines-related/prime-radiant rev-list --count main..<branch> 2>/dev/null || echo "?")
  DIFFSTAT=$(git -C /Users/aneeshsathe/Code/worldmachines-related/prime-radiant diff --shortstat main..<branch> 2>/dev/null || echo "n/a")
  echo "SENTINEL_FOUND <name> | body=\\"$SENTINEL_BODY\\" | tip=$BRANCH_TIP | ahead=$AHEAD | diffstat=$DIFFSTAT"
  """,
  )
  ```

  Why this exact shape: the `until` loop is **bounded** (it exits the moment the file appears), so Monitor sees one stdout line and ends — that's the single notification you act on. The echo line carries branch state in the notification so you can decide whether to ff-merge or rebase without an extra `Bash` round-trip. Arm one Monitor per dispatched subagent; multiple Monitors run in parallel and notifications arrive in completion order.

  Don't substitute `tail -f` or `inotifywait -m` — they're unbounded and stay armed after the event fires (Monitor's own docs flag this anti-pattern). Don't use `Bash(run_in_background=True)` with the same loop either — Monitor's persistent mode removes the 1-hour cap that Bash backgrounding inherits; Tier-scale implementation can take longer than that.

- **After the notification fires, the orchestrator:** (1) inspects the branch (`git log main..<branch>`, `git diff --stat main..<branch>`), (2) runs the test suite locally, (3) rebases or merges to main, (4) pushes to origin, (5) closes the worktree tab with `supacode tab close -t <tab-id>`, (6) marks the task complete. All steps can happen without the user being present.
- **Scope each agent to a non-overlapping subtree** of the codebase to minimize merge conflicts when the worktrees rebase. Especially: only one agent owns `pyproject.toml` per dispatch cohort.

## Research phase rules

The research/ tree is run by a supervisor agent (`research/SUPERVISOR_PROMPT.md`) that dispatches per-brief subagents in supacode worktrees. If you're working on research content:

- **No runnable code in `research/<brief>/`.** Findings are concepts only — markdown tables, pseudocode, adjacency-list prose. Pilot-era `.py` files (`research/01-ontology/bryant-onto-cartography/schema.py`, `research/02-causal-substrate/pearl-causal-dag/dag.py`) predate this rule and are scheduled for removal on redispatch; don't add new ones.
- Each brief folder gets `findings.md` + `STATUS.md` + `notes/<topic>.md` per source. The final findings are composed by re-reading `notes/`, never from context memory.
- Long reads (books, papers >2000 words, transcripts) must be delegated to sub-subagents via the `Agent` tool — never read directly.
- The supervisor's 6-point validation gate is in `research/SUPERVISOR_PROMPT.md` §3.5. Apply it before merging an agent branch into main.
- **Do not modify any `brief.md`.** If unclear, flag it in `research/SYNTHESIS.md` open questions.

## Document hierarchy (which doc owns what)

- `Prime Radiant.md` — conceptual frame (2-minute read; what the Prime Radiant is per Asimov; includes the 2026-07-18 trunk-and-heads addition).
- `docs/PLAN_TRUNK_AND_HEADS.md` — **authoritative plan for current scope** (trunk + four heads + six workstreams + decision log A–G). Supersedes the "three interaction modes" framing wherever older docs use it.
- `2026-04-27.md` — long-horizon PRD; **Gap Analysis** + **Spike** sections are still current, the rest is being superseded by MVP_PLAN.md. Stays in-place as a journal exception. (The Calvino-layer design §193–246 is the story head's spec.)
- `MVP_PLAN.md` — the original trunk build plan; still authoritative for Tiers 1–4 / Phases 0–5 execution detail; its interaction-mode framing is superseded by PLAN_TRUNK_AND_HEADS.md.
- `docs/TOOLING.md` — what lints, type-checks, fuzzes and gates this code, why each rule is
  on or off, and what was deliberately not adopted. Read before adding a linter or widening a
  rule set.
- `research/README.md` — world-machines lens, folder map.
- `research/PROGRESS.md` — live status of dispatched research agents (the user's primary visibility).
- `research/SUPERVISOR_PROMPT.md` — the supervisor's operating manual; treat as authoritative for research dispatch mechanics.
- `archive/chat_transcript.md` — early exploratory ontology source for Machine Cards. **Archived as superseded** — current ontology lives in Wave 6 findings (`research/01-ontology/*`, `research/02-causal-substrate/*`, `research/09-atlas/dm-mm-industrial-stubs/findings.md`). Do not seed new schema or agent design from this file.
