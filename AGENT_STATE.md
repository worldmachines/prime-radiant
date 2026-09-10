# AGENT_STATE — tooling-fix agent (session 3.w smoke-test remediation)

**Mission**: land B2 (DISTINCT FROM banner reaches authors + handoff/CI doc fixes) and B3
(PDF + Wayback support in the provenance fetcher) from `SMOKE-REPORT-3w.md`.

Branch: `worktree-agent-a838b1724fbd1cd38`, based on `ab59b17`.

## DONE
- (nothing committed yet)

## IN PROGRESS
- Commit 1 (B2): editing `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`,
  `docs/HANDOFF_2026-09-10.md`, `docs/CI.md`.

## NEXT
1. Commit 1 — B2 doc/prompt fixes; full suite green.
2. Commit 2 — B3 fetcher: `uv add pypdf`, PDF extraction in `provenance/text.py` +
   `fetch.py`, Wayback fallback, `--url` path reporting in `scripts/snapshot_sources.py`,
   tests under `tests/provenance/`, `docs/PROVENANCE.md` §3 + §7.
3. Live re-fetch of the smoke report's failed URLs (<=1 req/s), recorded in the report only.
4. Delete this file in the final commit.

## HOW TO RESUME
- Read `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-affbbb715c6cba0d4/docs/briefs/2026-09-10/SMOKE-REPORT-3w.md` (read-only).
- `uv sync` if `.venv` is missing.
- Test command: `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest`
- Hard constraints: never edit cards, `schema.py`, `card-authoring-guide.md`, `gate_cards.py`,
  `.pre-commit-config.yaml`, `.github/`. No push, no merge. `uv add` limited to `pypdf`.
