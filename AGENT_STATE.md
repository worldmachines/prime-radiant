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

## IN PROGRESS
- Session setup complete. Disk grep confirms **none of the 15 seed ids exist** and no
  near-duplicate covers them. Nearest on-disk neighbours identified (see below).
- Shared authoring brief written (NOT in git — scratchpad):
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

## NEXT
1. Dispatch SB1 (4 exam cards) → gate → commit.
2. Dispatch SB2 (4) → gate → commit.
3. Dispatch SB3 (4) → gate → commit.
4. Dispatch SB4 (3) → gate → commit.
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
