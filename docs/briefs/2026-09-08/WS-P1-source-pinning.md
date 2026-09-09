# WS-P1 — Source pinning and snapshotting

Plan section: `docs/PLAN_PROVENANCE_AND_GRAPH.md` §3 "WS-P1". Phase 0, start-first workstream.
Read `COMMON.md` first.

## Mission

Give every citation a resolvable identity and a local, content-addressed snapshot so that source
verification is **fetch once at authoring time, verify offline forever after**. This unblocks WS-N
(neurosymbolic verification), whose Tier-0 span match is impossible without pinned snapshots.

## You own

- `src/prime_radiant/schema.py` — **`SourceCitation` class only** (line ~762). Nothing else in the file.
- `phase-1-TODO-cards/prompts/` — both prompt files (the authoring guide and meta-supervisor prompt).
- `scripts/snapshot_sources.py` (new), `scripts/pin_wikipedia_citations.py` (new).
- `src/prime_radiant/provenance/` (new package, if you want library code separate from the script).
- `data/02_intermediate/source_snapshots/` (new; decide gitignore policy — see below).
- `tests/provenance/` (new).
- `data/01_raw/cards/**` — **mechanical identifier backfill only** (see step 4). No prose edits.
- `docs/PROVENANCE.md` (new) — how the pinning + snapshot store works and how to use it.

## Current state you are extending

```python
class SourceCitation(BaseModel):
    model_config = STRICT          # extra fields are rejected — new fields must be declared
    author: str
    work: str
    year: Optional[int] = None
    wiki_path: Optional[str] = None   # 80 citations set this; values are BOTH full URLs and bare titles
    notes_path: Optional[str] = None
    notes: Optional[str] = None
    confidence_class: Optional[ConfidenceClass] = None
    confidence: Optional[Float01] = None
```

Corpus measurements (2026-08-27): 21,490 author fields, 55 URLs, 0 Wikipedia revision ids, 5 DOIs,
80 `wiki_path` values. `kg/shred.py` line ~369 enumerates source attributes explicitly, so new
optional fields will be silently ignored by the KG — that is acceptable for this workstream, note it.

## Steps

1. **Schema.** Extend `SourceCitation` with optional fields, all defaulting to `None`:
   - `url: Optional[str]` — canonical resolvable URL.
   - `oldid: Optional[int]` — Wikipedia revision id.
   - `doi: Optional[str]`.
   - `archive_url: Optional[str]` — Wayback/archive.org capture.
   - `retrieved: Optional[date]` (ISO date).
   - `quoted_span: Optional[str]` — the exact text the citation rests on; must appear verbatim in
     the snapshot.
   - `snapshot_sha256: Optional[str]` — 64 hex chars; content address of the local capture.
   Add a model validator: if `quoted_span` is set, `snapshot_sha256` must be set too (a quoted span
   with no snapshot is unverifiable). Keep all 420 cards valid: run `uv run pytest` and
   `uv run python scripts/gate_cards.py` on a sample to prove it.
2. **Snapshot store** — `scripts/snapshot_sources.py` plus library code. Given a citation (or a URL /
   Wikipedia title / oldid / DOI), fetch once, extract plain text, and write
   `data/02_intermediate/source_snapshots/<sha256>.txt` alongside a sidecar `<sha256>.json`
   holding `{url, resolved_url, oldid|doi|null, retrieved, fetch_status, content_type, text_length}`.
   Maintain an index file `data/02_intermediate/source_snapshots/index.jsonl` (one line per
   snapshot) so lookups never require scanning. For Wikipedia use the MediaWiki API
   (`action=query&prop=revisions&rvprop=ids|content` or `action=parse&oldid=`) — pin by `oldid`, and
   when given only a title, resolve the current revision and record its id. Strip markup to plain
   text well enough that a `quoted_span` sentence survives verbatim. Rate-limit and retry (tenacity
   is already a dependency). Provide `verify_span(citation) -> bool` that does the offline
   `str.find()` check WS-N will call. Provide a `--dry-run` and `--limit N`.
3. **Gitignore policy.** Snapshot text files can be large. Recommended: commit `index.jsonl` and the
   `.json` sidecars; gitignore the `.txt` bodies, and document how to re-materialise them (the
   sidecar has everything needed to re-fetch by `oldid`). If the total is small (< ~20 MB) after the
   backfill in step 4, committing the bodies is acceptable — state which you chose and why.
4. **Backfill, mechanical only.** Write `scripts/pin_wikipedia_citations.py`: for every citation
   whose `wiki_path` is set OR whose `author` is `Wikipedia` / `Wikipedia contributors` with a
   resolvable `work` title, resolve the current `oldid`, snapshot it, and write `url`, `oldid`,
   `retrieved`, `snapshot_sha256` back into the card. Rules for the card write: parse the YAML,
   modify the citation dict, and re-serialise **preserving the file's existing style** — the corpus
   uses both block-style and flow-style (`{author: ..., work: ...}`) citations and both zero-indent
   and two-indent list styles; a bulk editor must decide from the parsed document, never from
   indentation. If a faithful re-serialise is not achievable with PyYAML, do a targeted text
   insertion on the citation's own lines instead. Verify with `git diff --stat` that only citation
   lines changed, and that every touched card still round-trips through `Machine(**yaml)`. Do NOT
   guess titles for ambiguous works; skip and list them. Do not touch non-Wikipedia citations — the
   depth of that backfill is a **user decision** still open (plan §5 Q1). Commit the backfill as its
   own commit so it can be reverted independently.
5. **Authoring prompts.** Update `card-authoring-guide.md` §B.4 (Provenance) and the
   meta-supervisor prompt: new cards MUST carry `url`/`oldid`/`doi` + `retrieved` +
   `snapshot_sha256` on every citation, and `quoted_span` on every `[CANON]` claim that names a
   person, a date, or a headline statistic; authors run `snapshot_sources.py` at authoring time;
   the dispatch brief is never a citable source; a citation whose `quoted_span` is not found
   verbatim in its snapshot is a hard gate failure. Keep edits surgical — the guide is long and
   load-bearing; do not restructure it.
6. **Tests** in `tests/provenance/`: schema round-trip with the new fields; the quoted_span /
   snapshot validator; the snapshot store round-trip using a local fixture (no network in tests —
   monkeypatch the fetcher); `verify_span` positive and negative; the YAML re-serialiser preserving
   both citation styles on fixture cards; the backfill script in `--dry-run` on a fixture.
7. **Docs**: `docs/PROVENANCE.md` — the field semantics, the store layout, the commands, the
   gitignore policy, and the open backfill question with your recommendation.

## Acceptance (from the plan)

New cards carry pinned identifiers (prompts enforce it); snapshot store round-trips; all 420 cards
still validate unchanged (modulo the mechanical Wikipedia backfill); full pytest green.

## Report back specifically

How many citations were pinned by the backfill, how many skipped as ambiguous, total snapshot size,
and your recommendation on plan §5 Q1 (backfill depth) with a cost estimate in fetches.
