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
| `archive_url` | str | Wayback / archive.org capture, when the live URL is fragile or refuses us. Written automatically when the fetch fell back to the archive (§2); `url` still names the real source. |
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
why `text.py` carries `EXTRACTOR_VERSION` and the sidecar records it.

**PDF → text** (`text.pdf_to_text`, pypdf) lands in the same normalised shape, so a `quoted_span`
is checked identically whatever the source format was. It reads each page's text layer in document
order and nothing else — in particular not the document metadata, which carries creation timestamps
and would move the sha256 between otherwise identical fetches. A PDF with no text layer (a pure
scan) extracts to `""` and is reported as unsupported with the reason, never pinned. The version is
now **`"2"`**: `"2"` is `"1"` plus the PDF path, and the HTML/plain-text paths are byte-identical,
so every snapshot stored under `"1"` still hashes to its own name and nothing needs re-fetching.

**Fetching.** `provenance/fetch.py` is the only module that touches the network. Wikipedia goes
through the MediaWiki API (`action=parse`, `formatversion=2`) — one request per page, redirects
resolved and recorded, disambiguation pages reported rather than followed. Every request passes a
shared rate limiter (≤ 1 req/s) and a tenacity retry on 429/5xx/network errors, with a descriptive
User-Agent naming the project and a contact address, as Wikimedia asks. No API key is needed.

**Archive fallback.** When a generic URL or DOI comes back 401/403/406/429/451, a 5xx that survives
the retries, or a connection error, `fetch_url` asks the Wayback availability API
(`https://archive.org/wayback/available?url=…`) for the closest capture and fetches it in its raw
`id_` form — the identity modifier, which returns the captured bytes without archive.org's injected
toolbar and link rewriting, so the body (and therefore the sha256) is the source's, not the
archive's. The citation keeps `url` pointing at the real source and gains `archive_url` naming the
capture; the sidecar records `fetched_via: wayback`, `archive_timestamp` and the `live_fetch_failure`
that sent us there. For a DOI, the publisher landing page the request redirected to is looked up as
well as `doi.org/…` itself — that page is the one that refused us, and it is the one the archive
actually holds.

Three rules keep the fallback from manufacturing verifiability, which §7 calls the worst outcome a
provenance system can have:

- **A 404 is never sent to the archive.** "There is no such page" is a different fact from "this
  host refuses us."
- **A capture shorter than `MIN_ARCHIVE_TEXT_CHARS` (500) is refused, not pinned.** Publisher pages
  behind a JavaScript shell archive as the literal string `Loading...` — 11 characters that would
  pass every structural check while containing no source. Measured live on `doi:10.1093/qje/qjt012`,
  2026-09-09.
- **When no usable capture exists the original error stands unchanged**, and the result's
  `extra['archive_note']` says which of these applied, so an author records a real reason in `notes`
  rather than "the fetch failed".

`--no-archive` disables the fallback. The User-Agent is never disguised as a browser to get past a
block: it stays descriptive and truthful, and the archive is the answer instead.

---

## 3. Commands

```sh
# Snapshot one source; prints the YAML fragment to paste into the citation
uv run python scripts/snapshot_sources.py --wikipedia "Qanat"
uv run python scripts/snapshot_sources.py --wikipedia "Pflegeversicherung (Deutschland)" --lang de
uv run python scripts/snapshot_sources.py --oldid 1370057803
uv run python scripts/snapshot_sources.py --doi 10.1038/s41586-020-2649-2
uv run python scripts/snapshot_sources.py --url https://example.org/report.html
uv run python scripts/snapshot_sources.py --url https://www.fatf-gafi.org/report.pdf   # PDFs too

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
uv run python scripts/pin_wikipedia_citations.py --near-miss      # resolve near-miss titles (§6.2)

# The URL/DOI backfill — citations that already write down an identifier (§6.1)
uv run python scripts/pin_url_doi_citations.py --dry-run --report /tmp/plan.json
uv run python scripts/pin_url_doi_citations.py --limit 10
```

Common flags: `--dry-run` (resolve and print, fetch nothing), `--limit N` (cap fetches),
`--store PATH`, `--today YYYY-MM-DD`, `--no-archive` (never use the Wayback fallback).

**`--url` and `--doi` say which path they took.** Three things can happen — live fetch, archive
rescue, honest failure — and the output names each one, so an author never has to guess what the
snapshot actually holds:

```
[pinned] https://…/report.pdf -> https://…/report.pdf (48213 chars)
    via live fetch; PDF, 74 pages
    url: "https://…/report.pdf", retrieved: "2026-09-09", snapshot_sha256: "…"

[pinned] https://www.oecd.org/…/beps.html -> https://web.archive.org/web/20240117101112/… (9104 chars)
    via WAYBACK capture 20240117101112 — the live URL failed (HTTP 403)
    url: "https://www.oecd.org/…/beps.html", archive_url: "https://web.archive.org/web/…", retrieved: …

[missing] https://www.oecd.org/…/beps.html: HTTP 403, content-type None
    archive fallback: no Wayback capture exists for this URL
    this source is honestly unpinnable — leave the pin fields unset and record the command
    and this error in the citation's `notes`; never invent an identifier.
```

Paste the fragment as printed. `archive_url` appears **only** when the body came from a capture, and
`url` always names the real source, not the archive — the capture says which bytes the
`snapshot_sha256` is of, it does not replace the citation's identity.

**Pick a `quoted_span` that lies on one line of the snapshot `.txt`.** The extractor writes one
block element per line (§2), so a span copied across what a browser renders as one flowing sentence
can straddle two blocks and pick up — or lose — whatever sits between them; when that happens
`--verify` now says `span crosses a snapshot line break — pick a span on one line, or split the
quote` instead of reporting the quote as absent, because the two failures are not the same finding
and §5 reads the second as fabrication.

Library entry points (`prime_radiant.provenance`): `SnapshotStore`, `html_to_text`, `sha256_text`,
`find_span`, and **`verify_span(citation, store=None) -> bool`** — the offline check WS-N calls. A
citation with no `quoted_span` has nothing to verify and returns `True`; one whose snapshot is
missing from the store returns `False` (unverifiable is not verified). `find_span` reports *how* it
matched: `strict` (whitespace-collapsed exact) or `loose` (additionally folding curly quotes,
dashes and Unicode compatibility forms, for spans copied out of a rendered page). On a miss it
also reports *how it failed*: `SpanMatch.detail` distinguishes a span whose opening ~40 characters
are in the snapshot (a line-break straddle) from one that is not there at all, and
`SpanMatch.crosses_line_break` is the boolean form.

---

## 4. Gitignore policy — **the store is committed whole**

Bodies, sidecars and `index.jsonl` are all in git. After the Wikipedia backfill the store was
**111 snapshots, 2.9 MB** (2.86 MB bodies, 63 KB sidecars) — plain text, which packs well; after
session 3.w's authoring and the D2 passes (§6.1, §6.2) it is **165 snapshots, 5.2 MB**.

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
  capitalisation or disambiguator; **17 of the 25 are now resolved** — see §6.2.

The write path never re-serialises a card. `provenance/yaml_edit.py` uses `yaml.compose` to locate
each citation mapping and its style (block vs flow, read from the node, never inferred from
indentation) and splices the new keys at character offsets. Before any file is written, the edit is
proved purely additive with `only_added_keys(before, after)` and the result is re-validated with
`Machine(**yaml)`; a card that fails either check is left untouched and reported.

### 6.1 The URL/DOI pass (decision D2, 2026-09-10)

`scripts/pin_url_doi_citations.py` is §7's "do now" recommendation, executed: every citation whose
`url`/`doi` field is set, or whose `work`/`notes` prose already writes down a resolvable URL or DOI,
fetched and pinned through the same write path.

| | |
|---|---|
| citations in scope | **44** across 15 cards |
| citations pinned | **40** across 12 cards |
| distinct sources fetched | 32 (28 pinned, 1 unsupported, 3 unreachable) |
| pinned from a Wayback capture (`archive_url` recorded) | 3 |
| citations skipped, not guessed | **7** |
| store after the run | 163 snapshots, 5.08 MB (was 136, 3.93 MB) |

The identifier must be *written in the card* — no title is looked up and no host is inferred
(`provenance.citations.url_doi_target`). Three refusals, all deliberate:

- **2 citations whose `notes` are the transcript of an earlier failed pin** (the exact
  `snapshot_sources.py` command, HTTP 403, "pin fields left UNSET"). That URL is evidence about a
  fetch, not the work's identity — and in the Zucman case the DOI in the note belongs to a companion
  paper, not to the book being cited. Pinning either would attach a snapshot to the wrong work.
- **1 citation naming two identifiers** (`https://gitcoin.co; https://optimism.io/rpgf`). Two works
  in one citation; picking either is a guess about which the claim rests on.
- **4 unreachable sources**, left exactly as authored: `twitch.tv` and `doi:10.1126/science.aac4716`
  both HTTP 403 with no Wayback capture, `gida-global.org/care` HTTP 404 (never sent to the
  archive — see §2), and `hyperledger.github.io/anoncreds-spec` a JavaScript shell with no
  extractable text. All four are honestly unpinnable in §7's sense.

Everything else in the corpus — books, papers and agency reports with no identifier on the page —
is out of scope by decision D2 and is not reported as "skipped": it was never a candidate.

### 6.2 The near-miss titles (decision D2 pass (ii), 2026-09-10)

`pin_wikipedia_citations.py --near-miss` gives a title that comes back missing one second chance:
the wiki's own redirect target if the cited title is a redirect, otherwise the `list=search` top
hit — **accepted only if that hit is the cited title up to case and a trailing parenthetical**
(`provenance.citations.titles_match`). Search suggests; it never decides. A hit that differs by a
word, an order or a qualifier is a judgement about whether two works are the same work, and is
refused and listed with its pair.

| cited title | outcome |
|---|---|
| `History of Coffee` | → **`History of coffee`** (search; case only) — 7 citations |
| `William Farr (statistician)` | → **`William Farr`** (search; parenthetical) — 7 citations |
| `Aquaculture (FAO SOFIA data aggregate)` | → **`Aquaculture`** (search; parenthetical) — 3 citations |
| `General Register Office (United Kingdom)` | **refused** — top hit `Register office (United Kingdom)` is a different article. The right one is almost certainly `General Register Office`, but naming it is a human's call, not the matcher's. 7 citations |
| `Joseph Bazalgette (eng. history synthesis)` | **refused** — no search result at all; the parenthetical is a note about *our* synthesis, so the citation needs re-authoring rather than resolving. 1 citation |

**17 citations pinned across 3 cards, 8 left for a human**; store 163 → 165 snapshots, 5.08 → 5.20 MB.
Re-fetching `William Farr` (already in the store from a citation that spelled it correctly) landed
on the same `sha256` under `EXTRACTOR_VERSION` `"2"` as it had under `"1"` — the compatibility claim
in §2, checked by accident and passed.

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

   **Session 3.w put this recommendation under load and it did not hold** (smoke report B3): of
   nine `--url`/`--doi` attempts, two were refused on `content-type: application/pdf` and three
   came back HTTP 403 (`fatf-gafi.org` ×2, `oecd.org`, and a QJE DOI). Much primary agency and
   academic material ships only as PDF, and the agencies this section names are exactly the hosts
   that block a non-browser client — so the two commonest kinds of pinnable primary source were
   both structurally unpinnable. The hawala card fell back to a 1970 print book for a claim FATF
   publishes openly. **Both tool gaps are now closed**: PDFs are extracted (§2), and a blocked host
   falls through to the Wayback capture with `archive_url` recorded. That is not the same as saying
   every blocked source now pins — see the re-measurement below — but the *category* of source this
   recommendation had in mind is reachable again, and a failure is now a fact about the source
   rather than about the fetcher.

   Three failure modes survive, and are honest unpinnable cases rather than tool gaps: a **scanned
   PDF with no text layer** (nothing to quote from — cite it with a page number in `notes`); a
   **blocked host with no Wayback capture**; and a **capture that is only a JavaScript shell**. In
   all three the error stands: record the command and the reason in `notes`, and never invent an
   identifier.

   **Re-measured live 2026-09-09**, after the fixes, on the two failures the smoke report names by
   URL — both still fail, now with a stated reason rather than silently:

   | command | outcome |
   |---|---|
   | `--url https://www.oecd.org/en/topics/policy-issues/base-erosion-and-profit-shifting-beps.html` | HTTP 403; **no Wayback capture exists** for that URL. Honestly unpinnable. |
   | `--doi 10.1093/qje/qjt012` | HTTP 403; a capture of the OUP landing page exists but extracts to 11 chars (`Loading...`) and is **refused as a shell page**. Honestly unpinnable. |
   | `--url https://www.oecd.org/` (control) | 403 live → **pinned from the Wayback capture**, 43,573 chars, `archive_url` recorded. |
   | `--url https://arxiv.org/pdf/1706.03762` (control) | **pinned**, PDF, 15 pages, 39,508 chars; two independent fetches produced the same `snapshot_sha256`. |

   The controls are what say the machinery works; the two named failures are properties of those
   two sources, not of the tool. **A blocked source with no capture is still unpinnable, and that
   is the correct answer** — an author meeting one should stop looking and write the reason down.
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
