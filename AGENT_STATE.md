# AGENT_STATE — WS-P1 source pinning and snapshotting

## 1. Mission

Give every `SourceCitation` a resolvable identity (`url` / `oldid` / `doi`) and a local
content-addressed snapshot (`snapshot_sha256`) so verification is fetch-once, verify-offline.
Brief: `docs/briefs/2026-09-08/WS-P1-source-pinning.md` (uncommitted, lives in the main checkout).

## 2. DONE

- (none committed yet)

## 3. IN PROGRESS

- Schema extension of `SourceCitation` in `src/prime_radiant/schema.py` (uncommitted).

## 4. NEXT (in order)

1. Commit schema chunk after confirming all 420 cards still validate.
2. `src/prime_radiant/provenance/` package: text extraction, snapshot store, fetchers,
   `verify_span`, YAML targeted-insertion editor.
3. `scripts/snapshot_sources.py` CLI.
4. `scripts/pin_wikipedia_citations.py` + `--dry-run`; then the live backfill as its OWN commit.
5. Authoring-prompt updates (`phase-1-TODO-cards/prompts/`).
6. `tests/provenance/`, `docs/PROVENANCE.md`, gitignore policy.
7. Full `uv run pytest` with no `.env`; `scripts/gate_cards.py` on a sample; final commit deletes this file.

## 5. HOW TO RESUME

```sh
cd <this worktree>; git log --oneline main..HEAD; git status --short
uv sync && uv run pytest tests/provenance -q
```
Survey script for citation styles: scratchpad `WS-P1/survey.py` (regenerable — see brief).
