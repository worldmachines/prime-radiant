# Common rules for the 2026-09-08 provenance cohort

Four agents run concurrently, each in its own git worktree on its own branch, each scoped to a
non-overlapping subtree. Read this file, then your own `WS-*.md` brief, then
`docs/PLAN_PROVENANCE_AND_GRAPH.md` (the approved plan) and `docs/HANDOFF_2026-08-27.md` (state).

## Non-negotiables

1. **Card authoring is paused.** Do not author, edit, or "fix" cards under `data/01_raw/cards/`
   unless your brief explicitly grants a *mechanical* write (WS-P1's identifier backfill is the only
   one). No prose edits to any card, ever, in this cohort.
2. **Stay inside your owned subtree.** The ownership table is in your brief. If you believe you need
   a file outside it, do not touch it — write the need into your final report and into
   `AGENT_STATE.md` NEXT. In particular:
   - `pyproject.toml` / `uv.lock` are owned by **WS-G only**. Everyone else: no `uv add`. If you need
     a dependency, say so in your report; run it via `uvx` or `uv run --with` in the meantime.
   - `src/prime_radiant/schema.py` is owned by **WS-P1 only** (and only `SourceCitation`).
3. **Maintain `AGENT_STATE.md` at the worktree root, committed with every chunk.** Sections: (1)
   mission one-liner; (2) DONE with commit hashes; (3) IN PROGRESS incl. uncommitted paths; (4) NEXT
   in order; (5) HOW TO RESUME. Delete it in your final commit. Commit small and often — a token wall
   loses only the uncommitted delta.
4. **Do not push. Do not merge. Do not deploy.** Commit on your branch; the orchestrator merges.
5. **Full test suite green before you report complete**: `uv run pytest` from the repo root
   (baseline: 1549 passed, 1 xfailed). Run it with NO `.env` credentials exported so you see what CI
   will see. If a pre-existing test needs network/credentials, say so — do not paper over it.
6. **Scratch space**: use `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/<your-ws-id>/` — your own subdirectory. The shared
   scratchpad is contended; agents have overwritten each other's scripts before.
7. **This brief is not a citable source.** Nothing in `docs/briefs/` may appear in a card's
   `sources`.
8. **Never invoke pip.** `uv run`, `uv sync`, `uvx`.
9. If `uv run` fails with "Failed to spawn" / "bad interpreter": `rm -rf .venv && uv sync`.
10. Wikipedia and other fetches: use `requests` with a descriptive User-Agent, ≤1 request/second,
    and cache to disk. Never use the WebSearch tool for bulk work — it has a ~200/window quota.

## Final report format (returned to the orchestrator)

- Branch name and tip commit hash.
- What landed (bullet list, file paths).
- Test result line (`N passed, M xfailed`).
- Deviations from the brief and why.
- Decisions the user must make (only genuine ones).
- Anything outside your subtree that now needs a follow-up commit.
