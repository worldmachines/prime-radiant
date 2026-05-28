# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

Prime Radiant is a planned **civilizational machine simulator** for Rao's three world-machine eras — Modernity (Dusk), Divergence (Day), Liveness (Dawn). The MVP is a **retrieval-augmented reasoning stack over hand-curated Machine Cards**, not a trained dynamics model. See `MVP_PLAN.md` for the day-of build plan; `2026-04-27.md` is the longer-horizon PRD (kept as a journal exception until the Northern Italy 1500→1600 spike succeeds — do **not** migrate it).

The repo currently has only research outputs and verification plumbing. The simulator modules under `prime_radiant/` are intentionally empty pending Phase 0 (see "Critical gating" below).

## Tech stack

- Python 3.13+, managed with **uv** (`pyproject.toml`, `uv.lock` committed). Never invoke pip directly — use `uv run`, `uv sync`, `uv add`.
- **DuckDB + VSS** for storage / vector index (one `.duckdb` file under `data/`).
- **gemma3-embedding** via llama.cpp for local 768-dim embeddings (`LLAMA_EMBEDDING_BIN`, `EMBEDDING_MODEL_PATH` in `.env`).
- **Gemma 3 4B** via llama.cpp for local reasoning (`LLAMA_CPP_BIN`, `GEMMA_MODEL_PATH`).
- **Claude Sonnet via the Anthropic SDK** for one-shot bulk card generation only (Phase 1).
- networkx for the in-memory graph (PageRank-based retrieval), pydantic v2 for the card schema.

## Commands

```sh
uv sync                                  # install deps from uv.lock
cp .env.example .env                     # then fill in ANTHROPIC_API_KEY and model paths
uv run python scripts/verify_stack.py    # smoke-test DuckDB+VSS plumbing (creates data/prime_radiant.duckdb)
```

No test suite, linter, or build step is configured yet — don't invent one unless asked.

## Architecture (planned, per MVP_PLAN.md)

```
research/ findings.md  →  schema.py (Pydantic)
                              ↓
Sonnet API  ──────────►  ~485 Machine Cards as JSON (data/cards/)  [target revised 2026-05-27 from ~360 → ~485; MVP_PLAN.md §1.6 range 200-500]
                              ↓
                       DuckDB + VSS  ──HNSW index over gemma3-embedding(description)──
                              ↓
              HippoRAG-lite: vector seed → networkx PageRank expand
                              ↓
   Gemma 3 4B local, emits inline primitive grammar tokens:
   <|machine|>, <|coupling|>, <|signal|>, <|stress|>, <|transition|>, <|new_machine|>
                              ↓
   prime_radiant/parse.py → validated card refs + proposals/ queue
```

Two interaction modes: **query** (explain how X coupled to Y) and **story** (Calvino-layer narrative constrained by retrieved subgraph). See MVP_PLAN.md §1 for the primitive-grammar table and §4 for the system prompt.

## Critical gating: schema pinning blocks on research

`prime_radiant/schema.py` does not exist yet **by design**. The schema's typed fields (e.g., `parent_machine`, `motor`, `heavy_or_light`, `Coupling.kind`, `Throughput`) are downstream of research findings in `research/<NN-topic>/<brief>/findings.md`.

Before writing `schema.py`:
1. Read `research/PROGRESS.md` to see which briefs are `accepted`.
2. Wave 0 (`00-world-machines-eras/`) is required — defines the era frame and required schema fields (`regime`, `pace_layer`, `machine_lifespan`, `[CANON]`/`[EXTRAP]` flags).
3. Wave 1 ontology briefs (`01-ontology/bryant-onto-cartography`, `01-ontology/delanda-assemblage`) are required — define the load-bearing Machine/Path/Place distinction.
4. Compile a `field_name → research_source → constraint` table from accepted `findings.md` files, then pin the schema. Hand-author the "Venice 1500 Maritime Trade" reference card to validate every field.

If those briefs aren't accepted yet, use the wait window for schema-independent prep (seed concept lists in `seeds/`, DuckDB skeleton, llama.cpp pipeline validation against synthetic vectors — already partially done by `scripts/verify_stack.py`).

## Subagent dispatching (load-bearing — read before launching anything)

When launching parallel `claude` subagents (research, implementation, drafter, etc.):

- **ALWAYS use worktrees, NEVER tabs in the shared working tree.** Pattern: `supacode repo worktree-new --branch <name> --base main` first, then `supacode tab new -i 'claude --dangerously-skip-permissions "<prompt>"'` inside that worktree. Reason: agents in a shared worktree clobber each other's branch state via `git checkout`, silently overwriting uncommitted work. Incident: 2026-05-27 — Foundation, AI Interfaces, and Drafter all reported HEAD shifting mid-session when launched as tabs sharing a worktree; MVP_PLAN.md edits were lost when Foundation's branch operations reverted the working tree.
- **Always interactive `claude`, never `claude --print`.** The user prefers to attach to any tab and intervene mid-run. Headless removes that affordance and is explicitly disallowed.
- **Always pass `--dangerously-skip-permissions`** to subagents. The user has pre-authorized this for parallel dispatching workflows; without it agents block on every tool call.
- **Completion detection via sentinel file** (e.g. `/tmp/pr-<name>-DONE.txt`). Don't poll tab buffers. The orchestrator closes the tab via `supacode tab close -t <tab-id>` after observing the sentinel.
- **Scope each agent to a non-overlapping subtree** of the codebase to minimize merge conflicts when the worktrees rebase. Especially: only one agent owns `pyproject.toml` per dispatch cohort.

## Research phase rules

The research/ tree is run by a supervisor agent (`research/SUPERVISOR_PROMPT.md`) that dispatches per-brief subagents in supacode worktrees. If you're working on research content:

- **No runnable code in `research/<brief>/`.** Findings are concepts only — markdown tables, pseudocode, adjacency-list prose. Pilot-era `.py` files (`research/01-ontology/bryant-onto-cartography/schema.py`, `research/02-causal-substrate/pearl-causal-dag/dag.py`) predate this rule and are scheduled for removal on redispatch; don't add new ones.
- Each brief folder gets `findings.md` + `STATUS.md` + `notes/<topic>.md` per source. The final findings are composed by re-reading `notes/`, never from context memory.
- Long reads (books, papers >2000 words, transcripts) must be delegated to sub-subagents via the `Agent` tool — never read directly.
- The supervisor's 6-point validation gate is in `research/SUPERVISOR_PROMPT.md` §3.5. Apply it before merging an agent branch into main.
- **Do not modify any `brief.md`.** If unclear, flag it in `research/SYNTHESIS.md` open questions.

## Document hierarchy (which doc owns what)

- `Prime Radiant.md` — conceptual frame (2-minute read; what the Prime Radiant is per Asimov).
- `2026-04-27.md` — long-horizon PRD; **Gap Analysis** + **Spike** sections are still current, the rest is being superseded by MVP_PLAN.md. Stays in-place as a journal exception.
- `MVP_PLAN.md` — today's build plan; supersedes the spike spec in `2026-04-27.md` for the current session.
- `research/README.md` — world-machines lens, folder map.
- `research/PROGRESS.md` — live status of dispatched research agents (the user's primary visibility).
- `research/SUPERVISOR_PROMPT.md` — the supervisor's operating manual; treat as authoritative for research dispatch mechanics.
- `archive/chat_transcript.md` — early exploratory ontology source for Machine Cards. **Archived as superseded** — current ontology lives in Wave 6 findings (`research/01-ontology/*`, `research/02-causal-substrate/*`, `research/09-atlas/dm-mm-industrial-stubs/findings.md`). Do not seed new schema or agent design from this file.
