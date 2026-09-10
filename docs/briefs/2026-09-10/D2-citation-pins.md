# D2 — citation pins beyond Wikipedia, plus two authoring aids (A1, A5)

Decision D2 (`docs/PLAN_PROVENANCE_AND_GRAPH.md` §6): the bulk backfill stops at Wikipedia plus
**(i)** the ~44 citations that already carry a URL or DOI in the card text and **(ii)** one assisted
pass over the 25 near-miss Wikipedia titles listed in `docs/PROVENANCE.md` §6. No books, papers or
agency reports are pinned in bulk. This brief also picks up two authoring aids ranked "annoying" in
`docs/briefs/2026-09-10/SMOKE-REPORT-3w.md` (A1, A5) because they sit in the same code.

Read first: `CLAUDE.md`; `docs/briefs/2026-09-08/COMMON.md` §3 and §6 (scratch subdirectory
`d2/`); `docs/PROVENANCE.md` (all of it — the fetcher now has PDF + Wayback support from the B3
commit); `src/prime_radiant/provenance/` (`fetch`, `store`, `verify`, `yaml_edit`, `citations`);
`scripts/pin_wikipedia_citations.py` (the proven pattern: parse → targeted line insertion →
`only_added_keys` proof); `scripts/gate_cards.py` (for A5); SMOKE-REPORT-3w §A1 and §A5.

## Commit 1 — pass (i): pin citations that already carry a URL or DOI

Write `scripts/pin_url_doi_citations.py` modelled on `pin_wikipedia_citations.py`: for every
citation whose `url`, `doi`, `wiki_path` (when it is a full non-Wikipedia URL) or `work`/`notes`
text contains a resolvable `https://` URL or a DOI, fetch + snapshot it through the provenance
package, and write `url`/`doi`, `archive_url` (if Wayback was used), `retrieved`,
`snapshot_sha256` back on the citation's own lines. `--dry-run` and `--limit` as in the Wikipedia
script. Rules: never guess; a fetch that fails after the Wayback fallback leaves the citation
untouched and is listed in the report with its HTTP status; only citation lines may change
(`only_added_keys` proof; `git diff --stat` shows additions only apart from rewritten flow
citations); every touched card round-trips. Own commit.

## Commit 2 — pass (ii): the 25 near-miss Wikipedia titles

`docs/PROVENANCE.md` §6 lists 25 citations whose `work` is a near-miss of a real article title
(e.g. `History of Coffee` → `History of coffee`, `William Farr (statistician)` → `William Farr`).
For each: resolve via the MediaWiki search API (`list=search`, top hit) **and** require the top hit's
title to match the cited work after case-folding and stripping a parenthetical qualifier, or to be
the redirect target of the cited title. Anything that does not meet that test is **skipped and
listed** — no judgement pins. Extend `pin_wikipedia_citations.py` with a `--near-miss` mode (or a
small sibling script) so the rule is code, not a one-off. Own commit; report resolved vs skipped
with the title pairs.

## Commit 3 — A1: line-break spans get a helpful `--verify` message

`verify_span`/`find_span`: when the strict and loose matches fail, test whether a
whitespace-collapsed prefix (first ~40 chars) of the span is found; if so, report "span crosses a
snapshot line break — pick a span on one line, or split the quote" instead of "not found verbatim".
Add the one-sentence rule to `docs/PROVENANCE.md` §3 and to the Live patches citations bullet in
`phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` (**not** the immutable guide). Tests.

## Commit 4 — A5: `gate_cards.py --targets <card-id>`

Print every on-disk card with `id`, `parent_machine` era, `t_active_start`/`t_active_end`, and for
the given card: cross-era- vs intra-era-eligible (§12.1.6), whether a co-liveness window exists
(two-sided, nulls open), and whether an inheritance-family kind would be required. Reuse the
structured checks in `src/prime_radiant/checks.py` / `_gate.py` where they fit; do not duplicate
the family-(2) allowlist. `--json` output too. Add a line to the supervisor template's pre-flight
step telling Tier-1 to run it. Tests in `tests/test_gate_cards.py`.

## Gates for every commit

`uv run pytest` with `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY=""
OPENAI_API_KEY=""` exported empty (baseline: main after B3 — read the tip's merge message);
`uv run python scripts/gate_cards.py --all` exit 0; `scripts/bootstrap_aliases.py` no drift;
`scripts/snapshot_sources.py --verify` over every card touched. `AGENT_STATE.md` per chunk, deleted
in the final commit. Do not push or merge. Never edit `schema.py`, the authoring guide, existing
card prose, or `pyproject.toml`. Fetches ≤1 req/s with the existing User-Agent.

## Report

Counts per pass (candidates / pinned / skipped with reason), snapshot store growth, the near-miss
title pairs resolved and skipped, and anything left for the remediation session.
