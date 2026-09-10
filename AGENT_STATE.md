# AGENT_STATE - session 3.w (provenance-tooling smoke test)

**Mission**: author 4 s1.7.i criminal/shadow-economy cards via Sonnet Tier-2 agents, run the full
gate incl. the new provenance tooling, produce `docs/briefs/2026-09-10/SMOKE-REPORT-3w.md`.

## DONE
- 23d0dd1 AGENT_STATE opened
- 52b6296 chunk 1: hawala-islamic-financial-network-class (MM class) + 28 snapshots. Gate PASS 0/0.
- cfae290 chunk 2: offshore-tax-haven-cayman-bvi-class (DM class) + snapshots. Gate PASS after a
  supervisor-added DISTINCT FROM banner (author had no way to know that rule).
- 4ec74cf chunk 3: medellin-cartel-pablo-escobar-1976 (DM, 1976-1993). Gate PASS 0/0. 16/16 spans.
- Aliases bootstrapped for the 3 landed cards (+4 authors, +11 tools) - NOT yet committed.
- pre-commit hooks run by hand on the 3 cards + aliases: all 4 hooks Passed, 5.0 s.
- tests/pipelines/test_ingest_e2e.py: 7 passed in 121.60s (with the 3 landed cards).

## IN PROGRESS
- Tier-2 Sonnet authoring `sinaloa-cartel-narcotraffic-1989` (last card; must carry the
  hostile_inheritance edge back to Medellin - the family-(2) exemption test).
- Uncommitted: conf/base/aliases/authors.yaml, conf/base/aliases/tools.yaml.

## NEXT
1. When sinaloa lands: gate_cards.py + --verify + DISTINCT FROM check + family-(2) edge check.
2. Re-run bootstrap_aliases.py, pre-commit on all 4, test_ingest_e2e.
3. Commit card + aliases + snapshots; append STATUS.md / research/PROGRESS.md rows.
4. Write + commit docs/briefs/2026-09-10/SMOKE-REPORT-3w.md (blocks / annoying / cosmetic).
5. Delete this file in the final commit. DO NOT PUSH, DO NOT MERGE, DO NOT FIX TOOLING.

## FINDINGS SO FAR (raw material for the report - do not lose)
- F1 BLOCKS: core.hooksPath in the shared .git/config points at
  /Users/aneeshsathe/Code/prime-radiant/.git/hooks, which does not exist (pre-move path).
  `uvx pre-commit install` refuses ("Cowardly refusing to install hooks with core.hooksPath set");
  every commit in this repo therefore runs ZERO hooks. The WS-P2 gate is dead on the real commit
  path. Workaround used: `uvx pre-commit run --files ...` by hand.
- F2 BLOCKS: gate_cards.py check 9 hard-fails a missing `DISTINCT FROM` banner, but that rule
  appears ONLY in docs/CI.md, the HANDOFFs, STATUS.md and the gate source - NOT in
  card-authoring-guide.md, NOT in the meta-supervisor template, NOT in the Live patches. Natural
  experiment this session: hawala PASSED (its exemplar opium-bengal carries the banner 8x, so the
  author imitated it); offshore HARD-FAILED (its exemplars stablecoin-issuer-class and
  swift-network-1973 carry 0). Only 69/420 pre-session cards carry the banner, so 84% of possible
  exemplars teach the wrong thing.
- F3 BLOCKS: snapshot_sources.py --url cannot fetch PDFs at all (refuses on content-type
  application/pdf) and gets HTTP 403 from fatf-gafi.org, oecd.org and the QJE DOI landing page.
  PROVENANCE.md s7 recommends pinning org/agency reports at authoring time - those are exactly the
  sources that are PDF-only or bot-blocked. --wikipedia was 100% reliable (16/16 titles).
- F4 ANNOYING: machine_lifespan is Field(ge=25) - a 17-year machine (Medellin 1976-1993) cannot be
  stated honestly; the author floored it at 25 and flagged [EXTRAP] SCHEMA-FLOOR ARTIFACT in-file.
- F5 ANNOYING: s12.1.12 makes class_card=false require class_parent_id; with no drug-cartel class
  card on disk the author had to set class_card=true on a single-org instance card. 42/423 cards
  use class_card=false, so the flag no longer tracks the class/instance distinction.
- F6 ANNOYING: --url captures only the landing page of a multi-page document (IMF OP 222: got the
  overview, not the chapters the ToC lists). The author noted the gap in `notes` rather than citing
  content it did not have - correct behaviour, but silent truncation is a trap.
- F7 ANNOYING: the extractor emits one block element per line, so a quoted_span straddling a line
  break silently fails --verify. Two of three authors hit this and worked around it by testing the
  substring in Python first. Not documented in guide B.4.1 or PROVENANCE.md.
- F8 COSMETIC: guide B.8 and phase-0-DONE-schema/outputs/schema_v0.1.md line 513 both say the
  state-variable registry is "51 names"; CANONICAL_STATE_VARIABLE_NAMES ships 56, and the current
  authority is docs/DATA_DICTIONARY.md, which neither doc points at.
- F9 COSMETIC: --verify with no card ids scans the whole corpus in ~13 s and reported
  "verified 0/0 quoted spans" before this session - 702 pinned citations, zero quoted_spans. The
  span-matching path had never run against real data until these 4 cards.
- F10 COSMETIC: CrossEraCouplingKind (10 values) has no member for "older machine arbitrages
  against a pricing signal the newer regime emits without depending on it"; the hawala author
  declined a central-bank-fiat edge rather than force a wrong kind.
- F11 COSMETIC: no tool dumps "eligible coupling targets + their t_active windows". Every author
  hand-runs a yaml.safe_load per target. Cheap Tier-0 helper / WS-N check candidate.
- F12 COSMETIC: 2 of 4 authors overshot the 650-900 line budget (1035, 1047 trimmed to 896, 803).
  The exemplars themselves are over budget (opium-bengal 1143), so the budget is unenforced.

## HOW TO RESUME
- Inspect the branch history on worktree-agent-affbbb715c6cba0d4.
- Brief: docs/briefs/2026-09-10/SMOKE-cards-3w.md. Tier-2 common prompt lives at
  scratchpad/3w/tier2-common.txt under the session scratch directory.
