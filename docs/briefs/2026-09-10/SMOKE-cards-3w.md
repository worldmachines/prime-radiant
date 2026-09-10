# Session 3.w — provenance-tooling smoke test: 4 cards from §1.7.i

**Purpose (user directive 2026-09-10):** exercise the newly landed tooling — WS-P1 source pinning
(`scripts/snapshot_sources.py`, guide §B.4.1), WS-P2 pre-commit hook + `scripts/gate_cards.py`,
the supervisor prompt's PROVENANCE PIN GATE — on a *small* real authoring batch, so that tooling
defects surface now and get fixed by follow-up agents before the corpus resumes at scale.
**The cards are real and will be merged if they pass; the tooling report is the primary deliverable.**

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.i Criminal / shadow-economy** (seed list
`phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7.i, line ~577). Author exactly these four:

| id | era | note |
|---|---|---|
| `machine:hawala-islamic-financial-network-class` | MM | classes-first; pre-modern + persistent |
| `machine:offshore-tax-haven-cayman-bvi-class` | DM | classes-first; secrecy jurisdictions |
| `machine:medellin-cartel-pablo-escobar-1976` | DM | instance; cocaine origin-flow |
| `machine:sinaloa-cartel-narcotraffic-1989` | DM | instance; author AFTER medellin — it inherits |

Two MM/DM classes and a two-card DM lineage: enough to exercise §12.1.6 in both directions, the
inheritance family in the gate, and the pin gate on both Wikipedia-heavy and report-heavy sourcing.

## Pre-flighted cross-era sibling targets (era read from `parent_machine` on disk — trust these)

MM: `bretton-woods-system-1944`, `container-shipping-sealand-1956`,
`italian-city-state-banking-medici-1397`, `opium-bengal-china-trade-class`,
`rothschild-banking-house-instance-1798`, `us-new-deal-admin-state-1933`,
`path:silk-spice-route-eastward-1500`.
DM: `swift-network-1973`, `central-bank-fiat-post-nixon-1971`, `federal-reserve-qe-2008`,
`coinbase-crypto-exchange-2012`, `aws-cloud-infrastructure-2006`,
`cloudflare-internet-middleware-2010`, `amazon-commerce-platform-1994`, `place:dubai-2000-2020`.
Skip any id already on disk (`ls data/01_raw/cards/`). Verify any *other* target's era from its
file, never from the date suffix.

## How to run it

Follow `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` — the Tier-1 worktree-supervisor
template (§"Dispatch prompt", lines ~270–400) and its **Live patches** block — with these
adjustments:

- You ARE the Tier-1 supervisor, running in a worktree the orchestrator created for you. Dispatch
  Tier-2 Sonnet sub-subagents via the Agent tool, `model: sonnet`, **at most 2 concurrently**
  (session-budget rule, 2026-09-09). Medellín before Sinaloa.
- Every Sonnet dispatch gets the guide verbatim, the live patches verbatim, the sibling list above,
  and the pin instructions: fetch every citation with `scripts/snapshot_sources.py` and write
  `url`/`oldid`/`retrieved`/`snapshot_sha256` (+ `quoted_span` on `[CANON]` person/date/statistic
  claims). A book with no URL/DOI leaves the pin fields unset and says so in `notes`.
- Run the full lightweight gate from the template (round-trip, cross-card validators, Tensions
  grep, **PROVENANCE PIN GATE** via `snapshot_sources.py --verify`, `bootstrap_aliases.py`,
  `test_ingest_e2e`), then also: `uv run python scripts/gate_cards.py <ids>` and
  `uvx pre-commit run --files data/01_raw/cards/<id>.yaml ...` (install with `uvx pre-commit install`
  first so the real commit path is exercised).
- Commit on your branch: cards, `conf/base/aliases/`, `data/02_intermediate/source_snapshots/`,
  STATUS/PROGRESS rows. **Do not push, do not merge.** No sentinel file — the Agent tool notifies.
- Maintain `AGENT_STATE.md` per COMMON.md rules (`docs/briefs/2026-09-08/COMMON.md` §3); delete it
  in the final commit.

## The deliverable that matters: `docs/briefs/2026-09-10/SMOKE-REPORT-3w.md` (committed)

For each tool touched, record: what you ran, what happened, wall-clock, and whether an author could
have done it unaided from the guide + prompt alone. Specifically:

1. `snapshot_sources.py` — did `--wikipedia`/`--url`/`--doi` resolve what authors needed? Any
   title that failed to resolve? Extraction quality (did `quoted_span`s match verbatim first try)?
   How many fetches per card; total time. Any rate-limit or retry behaviour observed.
2. `--verify` — false negatives (a real quote that failed span match: whitespace, dashes, quotes,
   footnote markers)? False positives?
3. Sonnet's behaviour under the pin rule — did it fabricate identifiers, leave fields unset
   honestly, or refuse? How many citations per card ended up pinned / unpinned-with-reason?
4. `gate_cards.py` and the pre-commit hook — any false hard failure on the new cards? Timing?
   Did the family-(2) exemption behave on the medellin→sinaloa inheritance edge?
5. `bootstrap_aliases.py` + `test_ingest_e2e` — anything new cards broke.
6. Prompt/guide defects — anything in §B.4.1 / the live patches that was ambiguous, contradictory
   or wrong in practice (quote the line).
7. Schema gaps hit (v0.2-surfaces style), and anything that should become a Tier-0 WS-N check.

Rank the findings: **blocks authoring at scale / annoying / cosmetic**. Do not fix tooling yourself
— you own cards, aliases, snapshots, STATUS/PROGRESS and the report only. Tooling fixes are
dispatched by the orchestrator from your report.

## Hard constraints

Never modify `schema.py`, `card-authoring-guide.md`, `brief.md`, any `findings.md`, any script,
or any existing card. Never `uv add`. This brief, the supervisor prompt and any agent message are
**not citable sources**. If a Sonnet author cannot pin a citation, it says so — it never invents an
`oldid`, DOI or hash.
