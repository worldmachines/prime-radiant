# AGENT_STATE — WS-P1 source pinning and snapshotting

## 1. Mission

Give every `SourceCitation` a resolvable identity (`url` / `oldid` / `doi`) and a local
content-addressed snapshot (`snapshot_sha256`) so verification is fetch-once, verify-offline.
Brief: `docs/briefs/2026-09-08/WS-P1-source-pinning.md`.

## 2. DONE

- `41b6a97` schema: `SourceCitation` extended (url/oldid/doi/archive_url/retrieved/quoted_span/snapshot_sha256).
- `4e78a54` orchestrator WIP checkpoint: `src/prime_radiant/provenance/` package, both scripts,
  `tests/provenance/` (65 tests). Reviewed by the successor — code is sound; 65 tests pass.
- (this commit) `tests/provenance/test_backfill_script.py` — the two scripts were untested;
  now covers dry-run/live/idempotency/limit/skip/validation-abort + `snapshot_sources` verify,
  stats, rebuild-index and dry-run paths. 79 tests pass.

## 3. IN PROGRESS

- (nothing uncommitted)

## 4. NEXT (in order)

1. Live smoke test: one real Wikipedia fetch into `data/02_intermediate/source_snapshots/`.
2. `pin_wikipedia_citations.py --dry-run` over the 420-card corpus; then the live backfill
   as its OWN commit (verify `git diff --stat` touches only citation lines).
3. Gitignore policy for snapshot bodies (+ `.gitignore` entry).
4. `phase-1-TODO-cards/prompts/card-authoring-guide.md` §B.4 + meta-supervisor prompt (surgical).
5. `docs/PROVENANCE.md`.
6. `uv run python scripts/gate_cards.py --all` (must exit 0) and full `uv run pytest` with
   empty CF/ANTHROPIC/OPENAI env vars. Final commit deletes this file.

## 5. HOW TO RESUME

```sh
cd <this worktree>; git log --oneline main..HEAD; git status --short
CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest tests/provenance -q
uv run python scripts/pin_wikipedia_citations.py --dry-run --report /tmp/p1-dry.json
```
