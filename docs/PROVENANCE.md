# Provenance: source pinning and snapshotting

**The rule: fetch once at authoring time, verify offline forever after.**

A citation that names a work but cannot be re-checked is a claim about a claim. WS-P1 gives every
`SourceCitation` a *resolvable identity* (`url` / `oldid` / `doi`) and a *local, content-addressed
snapshot* (`snapshot_sha256`), so that any later check — a human reviewer, `gate_cards.py`, WS-N's
Tier-0 span match — runs against bytes on disk, with no network and no drift.

Owner: WS-P1 (`docs/briefs/2026-09-08/WS-P1-source-pinning.md`), plan
`docs/PLAN_PROVENANCE_AND_GRAPH.md` §3.

---

## 1. The fields

`SourceCitation` (`src/prime_radiant/schema.py`) — all provenance fields are optional so the
pre-WS-P1 corpus stays valid; the authoring guide (§B.4.1) requires them on every *new* citation.

| field | type | meaning |
|---|---|---|
| `url` | str | Canonical resolvable URL. For Wikipedia, the *article* URL (not the permalink). |
| `oldid` | int > 0 | Wikipedia revision id — what actually pins the text. Permalink: `https://<lang>.wikipedia.org/w/index.php?oldid=<oldid>`. |
| `doi` | str | Bare DOI (`10.xxxx/yyy`). A `https://doi.org/…` or `doi:` prefix is stripped on load; a value not starting `10.` is rejected. |
| `archive_url` | str | Wayback / archive.org capture, when the live URL is fragile. |
| `retrieved` | date | ISO date the source was fetched and snapshotted. |
| `quoted_span` | str | The exact sentence the claim rests on. Must appear verbatim in the snapshot. |
| `snapshot_sha256` | str | 64 lowercase hex — sha256 of the snapshot body. Lower-cased on load. |

Two schema-level rules:

- **`quoted_span` requires `snapshot_sha256`.** A quoted span with no local snapshot cannot be
  verified offline, so it is rejected at load time — not warned about.
- A blank `quoted_span` is rejected.

Everything else is a *gate* rule, not a schema rule (see §5): a `quoted_span` that is not found in
its snapshot loads fine and fails the gate.

> **KG note.** `kg/shred.py` (~line 369) enumerates source attributes explicitly, so the new fields
> are currently invisible to the knowledge graph. That is deliberate for this workstream — the
> pins live in the cards and the store. Surfacing `oldid` / `snapshot_sha256` as node attributes is
> a follow-up for whoever next touches the shredder.

---

## 2. The snapshot store

`data/02_intermediate/source_snapshots/`

```
<sha256>.txt      plain-text body — the thing quoted_span is checked against
<sha256>.json     sidecar: url, resolved_url, oldid|doi, retrieved, fetch_status,
                  content_type, text_length, title/resolved_title, lang, source_kind,
                  extractor_version
index.jsonl       one sidecar per line, so a lookup never scans the directory
```

The name **is** the content address: `sha256` over the UTF-8 bytes of the `.txt`. A body can always
be re-verified against its own filename (`snapshot_sources.py --stats` reports
`integrity_failures`), and re-fetching the same `oldid` with the same extractor lands on the same
address.

**Extraction.** HTML → text keeps every element a reader sees as prose (paragraphs, headings,
lists, tables, infoboxes) and drops only chrome: scripts, styles, `[12]` reference superscripts,
`[edit]` links, navboxes, the reference list, category links. One block element per line,
whitespace collapsed. It is deterministic — changing it invalidates every stored hash, which is
why `text.py` carries `EXTRACTOR_VERSION` (currently `"1"`) and the sidecar records it.

**Fetching.** `provenance/fetch.py` is the only module that touches the network. Wikipedia goes
through the MediaWiki API (`action=parse`, `formatversion=2`) — one request per page, redirects
resolved and recorded, disambiguation pages reported rather than followed. Every request passes a
shared rate limiter (≤ 1 req/s) and a tenacity retry on 429/5xx/network errors, with a descriptive
User-Agent naming the project and a contact address, as Wikimedia asks. No API key is needed.

---

## 3. Commands

```sh
# Snapshot one source; prints the YAML fragment to paste into the citation
uv run python scripts/snapshot_sources.py --wikipedia "Qanat"
uv run python scripts/snapshot_sources.py --wikipedia "Pflegeversicherung (Deutschland)" --lang de
uv run python scripts/snapshot_sources.py --oldid 1370057803
uv run python scripts/snapshot_sources.py --doi 10.1038/s41586-020-2649-2
uv run python scripts/snapshot_sources.py --url https://example.org/report.html

# Every pinnable citation on a card (never writes the card — prints fragments)
uv run python scripts/snapshot_sources.py --card qanat-persia-700bce

# Offline verification of quoted_span (all cards if no id given)
uv run python scripts/snapshot_sources.py --verify qanat-persia-700bce

# Store health / size
uv run python scripts/snapshot_sources.py --stats
uv run python scripts/snapshot_sources.py --rebuild-index

# The mechanical Wikipedia backfill (already run once — see §6)
uv run python scripts/pin_wikipedia_citations.py --dry-run --report /tmp/plan.json
uv run python scripts/pin_wikipedia_citations.py --limit 20
```

Common flags: `--dry-run` (resolve and print, fetch nothing), `--limit N` (cap fetches),
`--store PATH`, `--today YYYY-MM-DD`.

Library entry points (`prime_radiant.provenance`): `SnapshotStore`, `html_to_text`, `sha256_text`,
`find_span`, and **`verify_span(citation, store=None) -> bool`** — the offline check WS-N calls. A
citation with no `quoted_span` has nothing to verify and returns `True`; one whose snapshot is
missing from the store returns `False` (unverifiable is not verified). `find_span` reports *how* it
matched: `strict` (whitespace-collapsed exact) or `loose` (additionally folding curly quotes,
dashes and Unicode compatibility forms, for spans copied out of a rendered page).

---

## 4. Gitignore policy — **the store is committed whole**

Bodies, sidecars and `index.jsonl` are all in git. After the Wikipedia backfill the store is
**111 snapshots, 2.9 MB** (2.86 MB bodies, 63 KB sidecars) — plain text, which packs well.

Why commit the bodies rather than gitignore them:

- The whole point is *verify offline forever after*. If the bodies are gitignored, a fresh clone
  cannot check a single `quoted_span` without re-fetching — and re-fetching is exactly the failure
  mode being designed out (rate limits, network-less CI, a revision that stops resolving).
- The sidecar does hold enough to re-materialise a body by `oldid`, but that path depends on
  Wikimedia still serving it, and on `EXTRACTOR_VERSION` being unchanged. It is a recovery
  procedure, not a verification procedure.
- 2.9 MB is inside the brief's "< ~20 MB is acceptable" band with a lot of headroom.

**When to revisit:** if `--stats` reports `total_bytes` above ~20 MB — plausible once non-Wikipedia
sources are pinned at scale — switch to gitignoring `*.txt` while keeping `*.json` and
`index.jsonl`, and re-materialise with:

```sh
uv run python - <<'PY'
from prime_radiant.provenance.store import SnapshotStore
from prime_radiant.provenance.fetch import WikipediaFetcher
store, wiki = SnapshotStore(), WikipediaFetcher()
for m in store:
    if not store.has(m.sha256) and m.oldid:
        store.put(wiki.fetch(oldid=m.oldid, lang=m.lang or "en").text, m.to_dict())
PY
```

A re-materialised body whose sha256 does not match its filename means the extractor changed or the
revision was suppressed — that is a real provenance failure and must be investigated, not patched
by renaming the file.

---

## 5. Gates

- **Schema (hard, at load):** `quoted_span` without `snapshot_sha256`; a non-hex or wrong-length
  `snapshot_sha256`; `oldid <= 0`; a `doi` not starting `10.`.
- **Authoring gate (hard, before commit):** `scripts/snapshot_sources.py --verify <card-ids>` must
  exit 0. A `quoted_span` not found verbatim in its snapshot is a fabricated quote, not a
  formatting slip.
- **Authoring rule (card-authoring-guide.md §B.4.1):** every new citation carries `url` (+ `oldid`
  for Wikipedia) or `doi`, plus `retrieved` and `snapshot_sha256`; `quoted_span` is required on
  every `[CANON]` claim that names a person, a date, or a headline statistic.
- **Never citable:** a dispatch brief, the authoring guide, a supervisor message, another agent's
  report, or a search-result summary. Cite the source itself, fetched and snapshotted. A source
  that genuinely has no URL/DOI (a physical book) may leave the pin fields unset — say so in
  `notes`; never invent an identifier to satisfy the rule.

---

## 6. What the Wikipedia backfill did (2026-09-09)

`scripts/pin_wikipedia_citations.py` over all 420 cards, mechanical only:

| | |
|---|---|
| citations pinned | **702** across 40 cards |
| distinct articles resolved | 117 (112 fetched, 5 unresolvable) |
| citations skipped, not guessed | **151** |
| redirects followed and recorded | 20 |
| store after the run | 111 snapshots, 2.9 MB |

A citation was in scope iff `wiki_path` was set, **or** `author` was exactly `Wikipedia` /
`Wikipedia contributors` **and** `work` was a single article title. Titles were derived, never
invented: trailing annotations about *our* fetch (`(direct article WebFetch retrieval,
session-verified 2026-08-27)`, `(session 3.v supervisor fact-check)`) and `(German Wikipedia)`-style
language suffixes were stripped; real disambiguators like `(China)` were kept.

Skipped rather than guessed:

- **126** aggregate or composite citations — multi-article works (`Barbed wire / Joseph Glidden /
  Texas fever / …`), section notes (`Suez Canal — Traffic Statistics`), `(aggregate topic)` markers,
  and composite authors (`Wikipedia / ACP`, `Wikipedia contributors / Army University Press`).
- **25** whose derived title does not resolve to an article (`History of Coffee`, `William Farr
  (statistician)`, `General Register Office (United Kingdom)`, …). These are near-misses on
  capitalisation or disambiguator; fixing them needs a human to name the right article.

The write path never re-serialises a card. `provenance/yaml_edit.py` uses `yaml.compose` to locate
each citation mapping and its style (block vs flow, read from the node, never inferred from
indentation) and splices the new keys at character offsets. Before any file is written, the edit is
proved purely additive with `only_added_keys(before, after)` and the result is re-validated with
`Machine(**yaml)`; a card that fails either check is left untouched and reported.

---

## 7. Open question — how deep should the backfill go? (plan §5 Q1)

Corpus as it stands: **21,499 citations**, of which 702 are now pinned.

| bucket | citations | distinct works | pinnable mechanically? |
|---|---:|---:|---|
| Wikipedia, pinned | 702 | 117 | done |
| Wikipedia, ambiguous/unresolved | 151 | 21 | no — needs a human to name the article |
| Internal (`Atlas (Prime Radiant)`, `Wave-N`) | 1,674 | — | no — and shouldn't be; these are internal corpus references |
| External, URL or DOI already present in the card text | ~44 | 39 URLs + 5 DOIs | **yes** |
| External org / agency reports | ~1,321 | ~300–500 | partly — needs a lookup per work |
| External books and papers (Braudel, Stiegler, Chandler, …) | ~17,651 | ~3,400 | no |

**Recommendation: stop the bulk backfill just past where it now stands.**

1. **Do now (cheap, mechanical):** sweep the ~44 citations whose card text already contains a URL or
   DOI. **≈ 44 fetches, under two minutes** at 1 req/s. Same guarantees as the Wikipedia pass:
   resolve what is written down, never guess.
2. **Do opportunistically, at authoring time:** org/agency reports. They *are* pinnable, but each
   one needs a lookup and a judgment call about which edition is being cited. Folding that into
   §B.4.1 — the author pins the source they actually read — costs nothing extra and gets it right;
   a bulk pass would be 300–500 lookups plus a large human-review burden for pins nobody verified.
3. **Do not backfill books and papers.** A book has no snapshot. Pinning `Braudel, *The
   Mediterranean*` to a bookseller or Google Books page would manufacture the appearance of
   verifiability without any of it — the worst outcome for a provenance system. For these,
   `quoted_span` plus an edition and page number in `notes` is the honest artefact, and going
   forward §B.4.1 asks for exactly that.

For scale: a *full* retroactive backfill means resolving ≈ **3,841 distinct (author, work) pairs**,
each needing at least one search/lookup call plus one fetch — **≈ 8,000 requests, 2–3 hours of
wall-clock at the 1 req/s limit**, and the large majority would land on pages that do not contain
the quoted claim. The value is in *new* citations being born pinned, which the prompt change (§5)
now enforces, not in retrofitting 17,000 book references.
