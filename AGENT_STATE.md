# AGENT_STATE — card session 3.u (§1.7.g care / reproduction / household)

## Mission
Author the 15 §1.7.g care/reproduction/household Machine Cards into `data/01_raw/cards/`,
taking the corpus 385 → 400/500. STOP after §1.7.g; the orchestrator merges.
Branch: `worktree-agent-a550d6cf9c85b5f33`, based on `7ecb584`.

## DONE
- `bd4d438` — this state file (session plan).
- **SB1 (4 exam cards) — gate PASS, 0 hard.** gaokao / jee-iit / grandes-ecoles / hagwon.
  Corpus 385 → **389**. Supervisor edit at gate: removed 2 cross-national
  `parasitic_extraction` cross-era couplings from the gaokao card (gaokao→hagwon, gaokao→juku)
  — the kind asserts a value flow that does not exist between Chinese and Korean/Japanese
  institutions; CrossEraCouplingKind has no cross-era homology value (v0.2 surface).

- **SB2 (3 of 4) — gate PASS, 0 hard.** juku / hindu-marriage-act / gay-marriage.
  Corpus 389 → **392**. Supervisor fixes at gate: added missing `temporal_window` to the two
  intra-era mobilisation couplings on the gay-marriage card (meta 2004, x-twitter 2006).
  **`dowry-system-south-asia-class` was NOT written** — its sub-agent died at the 5-hour wall
  before writing the file. Re-dispatched in SB3.

- **SB3 (4) — gate PASS, 0 hard.** dowry / nhs / pflegeversicherung / cuban-medical.
  Corpus 392 → **396**. No supervisor edits needed. All 6 soft warnings are SB4 siblings.
  Flag for the close judge: `cuban-medical-internationalism-class` is the batch's
  highest-statistics-density card (export-earnings, barrels/day, wage-split figures) — sample it.

- **SB4 (4) — gate PASS, 0 hard, 0 SOFT.** medisave / filipina-ofw / aanganwadi / ivf.
  Corpus 396 → **400/500**. §1.7.g CLOSED at 15/15. Every session sibling reference now
  resolves on disk — the batch has no dangling [STUB-target]s at all.
  Era split at 400: MM 199 / DM 115 / LM 86. Tensions heading: 400/400 corpus-wide.

## IN PROGRESS — session close
- Remaining: Opus judge spot-check (3–5 cards), STATUS.md + PROGRESS.md rows, final commit
  that DELETES this file.
- Shared authoring brief (NOT in git — scratchpad, survived the wall):
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/800a5fe2-1f2a-47a4-8d30-10640cd8b6e5/scratchpad/pr-author-common-3u.md`
  It carries the supervisor-verified era/lifespan tables, citation discipline, schema-gap
  workarounds, Tensions spec, and DISTINCT-FROM rule. **Recreate from this file's tables if lost.**

## Pre-declared session card table (FIXED — do not re-derive)
| id | era | t_active_start | sub-batch |
|---|---|---|---|
| gaokao-chinese-college-exam-1952 | MM | 1952 | SB1 |
| jee-iit-indian-engineering-exam-1961 | MM | 1961 | SB1 |
| grandes-ecoles-concours-france-1794 | MM | 1794 | SB1 |
| hagwon-korean-cram-school-class | DM | 1980 | SB1 |
| juku-japanese-cram-school-class | DM | 1965 | SB2 |
| dowry-system-south-asia-class | MM | 1860 | SB2 |
| hindu-marriage-act-india-1955 | MM | 1955 | SB2 |
| gay-marriage-legalization-2015-class | DM | 2001 | SB2 |
| nhs-uk-national-health-service-1948 | MM | 1948 | SB3 |
| bismarckian-pflegeversicherung-1995 | DM | 1995 | SB3 |
| cuban-medical-internationalism-class | DM | 1963 | SB3 |
| singaporean-medisave-1984 | DM | 1984 | SB3 |
| filipina-ofw-domestic-worker-network-1974 | DM | 1974 | SB4 |
| indian-aanganwadi-childcare-1975 | DM | 1975 | SB4 |
| ivf-clinic-reproductive-economy-class | DM | 1978 | SB4 |

## NEXT (re-planned after the wall — SB3/SB4 regrouped to absorb the dowry re-dispatch)
1. ~~SB1~~ done `5ebb082`. 2. ~~SB2 (3)~~ done.
3. **SB3 (4)**: `dowry-system-south-asia-class` [MM 1860] (RE-DISPATCH),
   `nhs-uk-national-health-service-1948` [MM 1948],
   `bismarckian-pflegeversicherung-1995` [DM 1995],
   `cuban-medical-internationalism-class` [DM 1963] → gate → commit.
4. **SB4 (4)**: `singaporean-medisave-1984` [DM 1984],
   `filipina-ofw-domestic-worker-network-1974` [DM 1974],
   `indian-aanganwadi-childcare-1975` [DM 1975],
   `ivf-clinic-reproductive-economy-class` [DM 1978] → gate → commit.
5. Session close: full-collection `validate_card_collection`, §8.1 + §12.1.6 sweeps, Tensions
   parse, Opus judge on 3–5 cards, STATUS.md + PROGRESS.md rows, final commit **deletes this file**.

## HOW TO RESUME
```sh
cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a550d6cf9c85b5f33
ls data/01_raw/cards/ | wc -l          # 385 + however many 3.u cards have landed
git log --oneline -5
```
Then: for each id in the table above not yet on disk, dispatch a Sonnet sub-agent (Agent tool,
`model: sonnet`, ≤4 concurrent) whose prompt = "read the shared brief at <scratchpad path>, then
author `<id>`". Gate per sub-batch, `git checkout -- conf/base/aliases/` before every commit.
Never push, never merge to main, never run kedro.
