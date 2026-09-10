# AGENT_STATE — D2 (citation pins beyond Wikipedia, plus A1 and A5)

**Mission.** Deliver the four commits of `docs/briefs/2026-09-10/D2-citation-pins.md`:
(1) URL/DOI pin pass, (2) near-miss Wikipedia pass, (3) A1 line-break `--verify` message,
(4) A5 `gate_cards.py --targets`.

Branch: `worktree-agent-a26d55eb68a6c265c`. Baseline on main with credentials blanked:
**1776 passed, 3 skipped, 1 xfailed**.

## DONE

**Commit 1 — pass (i), URL/DOI pins** (this commit; hash recorded in the next chunk).
Full suite: 1801 passed, 3 skipped, 1 xfailed. Paths:

- `src/prime_radiant/provenance/citations.py` — added `url_doi_target` / `UrlDoiTarget` /
  `UrlDoiScan` / `identifiers_in_text` / `trim_identifier` / `normalise_doi` / `snapshot_target`;
  `PinResult` gained `fetch` (so a failure reports its HTTP status) and `_finish` now puts the
  HTTP status + archive note into `reason`.
- `scripts/pin_url_doi_citations.py` (new) — the driver, modelled on `pin_wikipedia_citations.py`.
- `tests/provenance/test_url_doi_pins.py` (new) + `tests/provenance/fixtures/url_doi_cards/`.
- `tests/provenance/conftest.py` — `RouteSession` moved here from `test_pdf_and_wayback.py`
  (which now imports it) so both suites share one generic HTTP stub.
- 12 rewritten cards under `data/01_raw/cards/` + 27 new snapshots under
  `data/02_intermediate/source_snapshots/`.
- `docs/PROVENANCE.md` — new §6.1 recording the pass, plus the §3 command and the §4 store size.

Run result: 44 candidates / 40 pinned across 12 cards / 7 skipped; 32 distinct targets
(28 pinned, 3 via Wayback, 1 unsupported JS shell, 3 unreachable); store 136 → 163 snapshots,
3.93 → 5.08 MB. `gate_cards.py --all` exit 0; `bootstrap_aliases.py` no drift;
`snapshot_sources.py --verify` over all 12 touched cards exit 0 (0 spans — the pass adds no
`quoted_span`).

## IN PROGRESS

**Commit 2 — the 25 near-miss Wikipedia titles.** The resolution rule is written and lifted
out to `…/scratchpad/d2/c2_{citations,fetch}.py.part` so commit 1 could land clean; restore
with `uv run python …/scratchpad/d2/split_c2.py restore`. Still to do: the `--near-miss` mode
in `scripts/pin_wikipedia_citations.py`, its tests, and the live run.

The 25 citations are 5 distinct titles (scan: `…/scratchpad/d2/nearmiss_scan.py`):
`Aquaculture (FAO SOFIA data aggregate)` x3, `General Register Office (United Kingdom)` x7,
`History of Coffee` x7, `Joseph Bazalgette (eng. history synthesis)` x1,
`William Farr (statistician)` x7.

## NEXT

1. Commit 2 — `--near-miss` mode over the 25 titles in `docs/PROVENANCE.md` §6: MediaWiki
   `list=search` top hit, accepted only if it case-folds/strips-a-parenthetical to the cited
   work or is the redirect target of the cited title. Everything else skipped and listed.
3. Commit 3 — A1: `find_span`/`verify_span` report "span crosses a snapshot line break" when a
   whitespace-collapsed ~40-char prefix matches; one sentence into `docs/PROVENANCE.md` §3 and
   the Live-patches citations bullet of `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`
   (NOT the immutable guide). Tests.
4. Commit 4 — A5: `gate_cards.py --targets <card-id>` (+ `--json`), reusing
   `src/prime_radiant/checks.py` / `_gate.py`; a line in the supervisor template's pre-flight;
   `tests/test_gate_cards.py`.
5. Delete this file in the final commit.

## HOW TO RESUME

```sh
cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a26d55eb68a6c265c
uv sync
git log --oneline -5
CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest -q
uv run python scripts/gate_cards.py --all --quiet-soft
```

Read `docs/briefs/2026-09-10/D2-citation-pins.md` first, then `docs/PROVENANCE.md` §6/§6.1 and
`docs/briefs/2026-09-10/SMOKE-REPORT-3w.md` §A1/§A5. Scratch lives in
`…/scratchpad/d2/` (survey + run reports).
