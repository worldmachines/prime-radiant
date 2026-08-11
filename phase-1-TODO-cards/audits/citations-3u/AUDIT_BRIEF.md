# Search-verified citation audit — session 3.s batch (§1.7.e)

**Why**: HANDOFF_2026-08-10 escalation #1 — no session has search-verified 3.s's ~93
citations; two prior sessions exhausted WebSearch budgets and fell back to
knowledge-only auditing. The single citation that WAS externally verified had a year
error, and 3.s itself caught two outright fabrications during authoring
(Common Ground Collective: "King" listed as a founder — not a founder; and
Dr Catherine Day listed as chair of the 2016–2018 Irish Citizens' Assembly when she
chaired the 2020–2021 successor). Calibrate your skepticism to that base rate.

## What to audit

For each assigned card in `data/01_raw/cards/<id>.yaml`:

1. Collect every entry in the `sources:` lists (they appear under multiple fields)
   whose `notes:` field marks it **CANON** (starts with "CANON" or contains
   "[CANON…]"). **Skip** entries whose notes carry `[STUB-citation]` / `[STUB]` —
   those are already flagged uncertain by design.
2. For each CANON source, verify with WebSearch (and WebFetch of an authoritative
   page when needed):
   - the work exists under approximately that title;
   - the author(s)/institution attribution is correct;
   - the `year` is correct;
   - the factual claim made in `notes:` is actually supported.
3. Also verify any **load-bearing named fact** in CANON-marked prose comments
   (founding years, named people/roles, headline figures) when you see one —
   people-and-role claims are where both known fabrications occurred.

## Verdicts (one per source entry)

- `VERIFIED` — all four checks pass; give the confirming URL.
- `MINOR-DISCREPANCY` — right work, small error (year off by one, title variant,
  co-author missing); state the correction + URL.
- `NOT-FOUND` — you could not locate the work after a genuine search; say what you
  searched.
- `CONTRADICTED` — the source exists but the claim in notes is wrong, or the work
  appears fabricated; state the correct fact + URL. **These are the defects that
  matter most.**

## Output discipline (token-wall protection — non-negotiable)

- Write your findings file **incrementally: append the completed card's section
  before starting the next card**. Never hold results only in memory.
- File format: one `## <card-id>` section per card; under it a table
  `| # | author | work | year | verdict | evidence URL | correction |`, then a
  one-line card summary (`N sources: V verified / M minor / X not-found / C contradicted`).
- End the file with `## SLICE SUMMARY` (totals + list of CONTRADICTED/NOT-FOUND
  items) and a `STATUS: COMPLETE` or `STATUS: PARTIAL (stopped after <card-id>)` line.
- If WebSearch quota runs out: write `STATUS: PARTIAL` with the exact stopping
  point and return immediately — a successor resumes from your file.

## Hard rules

- Do NOT edit any card YAML. Findings only — fixes happen at orchestrator merge duty.
- Do NOT run any git commands.
- Write ONLY to your own assigned findings file in this directory.

## 3.t-batch addendum (2026-08-10, supersedes conflicting lines above)

- **Scope**: the 25 §1.7.f cards (11 calendar/festival orphans from the earlier
  unrecorded 3.t attempt — NEVER audited or judge-checked; 14 authored in session
  3.t proper — judge fabrication-hunted on a 4-card sample only).
- **WebFetch fallback is first-class**: if WebSearch errors or its quota runs
  out, switch to WebFetch against `https://html.duckduckgo.com/html/?q=<query>`,
  Wikipedia, and primary sources at the same evidentiary bar. Do not stop.
- Already fixed this session — do NOT re-flag: nollywood McCall year (2004,
  *Transition*), Haynes & Okome (1995); the hijri/chinese-lunisolar coupling
  windows (structural, not citations).
- Religious/traditional-calendar subjects: distinguish the card's claims about
  the INSTITUTION (reform dates, administrative bodies, named astronomers/popes/
  committees) — verify those hard — from claims about tradition itself, where
  scholarly convention is the bar.

## 3.u-batch addendum (2026-08-11, supersedes conflicting lines above)

- **Scope**: the 15 §1.7.g care/reproduction cards (session 3.u). The in-session
  judge verified all 58 distinct source tuples knowledge-side and found zero
  fabrications — your job is the INDEPENDENT search-verified pass: confirm works
  exist, attributions and years hold, and headline statistics match their cited
  vintage (exam-taker counts, care-spending figures, remittance totals are the
  risk surface here).
- **WebSearch will likely be exhausted** — go straight to the fallback ladder
  that works: OpenLibrary JSON API (`openlibrary.org/search.json?q=`), direct
  Wikipedia, DuckDuckGo Lite (`lite.duckduckgo.com/lite/`), CrossRef
  (`api.crossref.org/works?query=`). DuckDuckGo HTML serves CAPTCHAs; skip it.
- Resolve exact filenames from `ls data/01_raw/cards/` if a seed id doesn't
  match (e.g. nhs card is `nhs-uk-national-health-service-1948.yaml`).
