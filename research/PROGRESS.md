# Research phase — PROGRESS log

Supervisor: Claude Opus 4.7 (1M context), v2 supervisor restart 2026-05-23T05:46Z.
Mode: supacode worktrees + interactive `claude` agents (no `--print`); per-brief `prompt.md` committed to main before dispatch; per-brief `STATUS.md` polled for completion.
Worktrees live at `~/.supacode/repos/prime-radiant/agent/<brief-name>/` on
branches `agent/<brief-name>`. Each agent writes `findings.md` + `STATUS.md` +
`notes/<topic>.md` files in its own brief folder and commits before exiting.

Scope agreed with user:
- Pilot 3 done (Wave 0 + 2 Wave-1 pilots merged into main, but Wave 1 pilots
  predate v2 methodology — see redispatch rows below).
- Briefs / canonical docs committed to main at 376653c (this is the base).
- A parallel MVP_PLAN.md was added in 0146708 by the user; the research
  phase continues independently per their direction.
- v2 supervisor restart 2026-05-23T05:46Z: redispatching Bryant + Pearl
  under v2 methodology (§3 of SUPERVISOR_PROMPT.md) + dispatching the rest
  of Wave 1 (braudel, smil, dator, tetlock) under v2.

Status legend: `dispatched` / `running` / `completed` / `rejected-retrying`
/ `accepted` / `blocked`.

## Log

| Timestamp (UTC)         | Brief                                     | Wave | Status     | Notes |
|-------------------------|-------------------------------------------|------|------------|-------|
| 2026-05-23T04:26:12Z    | (supervisor init)                         | —    | —          | Initial commit 376653c includes 23 briefs; user added MVP_PLAN.md in 0146708 |
| 2026-05-23T04:29:30Z    | 00-world-machines-eras                    | 0    | dispatched | supacode worktree `agent/world-machines-eras`, tab `7DD4F09E…`, model `claude-sonnet-4-6`, budget cap $3, prompt /tmp/pr-wave0-prompt.txt, DONE marker /tmp/pr-wave0-DONE (HEADLESS — superseded) |
| 2026-05-23T04:36:00Z    | 00-world-machines-eras                    | 0    | redispatched-interactive | User asked to switch from headless `claude --print` to interactive claude in the supacode tab so the work is visible. Headless attempt killed. Saved feedback memory `feedback-supacode-interactive-agents`. |
| 2026-05-23T04:38:30Z    | 00-world-machines-eras                    | 0    | running    | New supacode tab `4BE8A034…`, interactive `claude` (no `--print`), model `claude-sonnet-4-6`, budget cap $3. Polling target: worktree `STATUS.md` file existence + commit on branch `agent/world-machines-eras`. |
| 2026-05-23T04:40:08Z    | 00-world-machines-eras                    | 0    | accepted   | Self-PASS all 6; supervisor-validated PASS (structure, 20 typed state vars, 9 mechanisms with observable signals, inline citations, MM+DM+LM addressed). 4383 words. Commit `43ff425`. Merged to main as `9ddd377`. |
| 2026-05-23T04:54:00Z    | 00-world-machines-eras                    | 0    | refined    | Wave 0 agent did a 2nd commit `e89ca18` after the merge — refined to 8 MM + 8 DM + 7 LM state vars (+1/+1/+1), added explicit `regime` field requirement, `machine_lifespan` for non-stationary cycle time, and [CANON]/[EXTRAP] inline flags throughout LM. Re-merged to main as `1456d7f`. Bryant/Pearl have stale (initial) Wave 0; not material since both prompts already required `regime`. |
| 2026-05-23T04:48:00Z    | bryant-onto-cartography                   | 1    | dispatched | Branch `agent/bryant-onto-cartography` from main (sees Wave 0). Supacode tab `35040A0F…`. Sonnet 4.6, $3 cap. Deliverables: findings.md + schema.py (Venice 1500 example must instantiate). |
| 2026-05-23T04:48:00Z    | pearl-causal-dag                          | 1    | dispatched | Branch `agent/pearl-causal-dag` from main (sees Wave 0 + Bryant brief). Supacode tab `577E58D8…`. Sonnet 4.6, $4 cap. Deliverables: findings.md + dag.py (or dag_design.md); Turchin time-unrolled DAG worked example is load-bearing. |
| 2026-05-23T04:50:00Z    | bryant-onto-cartography                   | 1    | accepted-pilot-merged | Pilot under v1 prompt. findings.md (2743 words) + schema.py + STATUS.md merged into main at `90c97ad`. Pre-v2 violation: schema.py exists and findings punts the worked example to it. Flagged for redispatch under §4.1. |
| 2026-05-23T04:52:00Z    | pearl-causal-dag                          | 1    | accepted-pilot-merged | Pilot under v1 prompt. findings.md (3649 words; substantively strong) + dag.py + STATUS.md merged into main at `102ea12`. Pre-v2 violation: dag.py exists. Minor Wave 0 variable-name slippage (`capture_resistance_rate` should be `capture_resistance_index`). Flagged for redispatch under §4.1. |
| 2026-05-23T05:46:27Z    | (v2 supervisor restart)                    | —    | —          | Applying §3.5 gate to merged pilots. Bryant FAIL (findings depend on schema.py; thin Venice 1500 example). Pearl FAIL on methodology spot-check (dag.py exists). Both redispatch under v2 per §4.1. Additional Wave 1 dispatches: braudel, smil, dator, tetlock. Six total v2 dispatches incoming. |
| 2026-05-23T05:46:27Z    | bryant-onto-cartography (v2 redispatch)   | 1    | prompt-drafted | `research/01-ontology/bryant-onto-cartography/prompt.md` written. §4.1 included: agent reads pilot findings/schema.py/STATUS.md, refines findings into fully-tabulated markdown schema + tabular Venice 1500 worked example, deletes schema.py before commit. Target branch: `agent/bryant-onto-cartography-v2`. |
| 2026-05-23T05:46:27Z    | pearl-causal-dag (v2 redispatch)          | 1    | prompt-drafted | `research/02-causal-substrate/pearl-causal-dag/prompt.md` updated. §4.1 included: agent reads pilot findings/dag.py/STATUS.md, refines + fixes Wave 0 name slippage + adds [CANON]/[EXTRAP] flags + deletes dag.py. Target branch: `agent/pearl-causal-dag-v2`. |
| 2026-05-23T05:46:27Z    | braudel-longue-duree                       | 1    | prompt-drafted | `research/03-cyclical-dynamics/braudel-longue-duree/prompt.md` written. Load-bearing: sampling-rate mapping, anti-market hub inventory typed against Bryant schema, mentalité_index proxy. Target branch: `agent/braudel-longue-duree`. |
| 2026-05-23T05:46:27Z    | smil-energy-materials                      | 1    | prompt-drafted | `research/04-physical-substrate/smil-energy-materials/prompt.md` written. Load-bearing: Throughput schema fragment (markdown), Northern Italy 1500 throughput table, conservation_check predicate pseudocode. Target branch: `agent/smil-energy-materials`. |
| 2026-05-23T05:46:27Z    | dator-four-archetypes                      | 1    | prompt-drafted | `research/07-foresight-methodology/dator-four-archetypes/prompt.md` written. Load-bearing: classifier rubric grounded on Wave 0 state variables, US 1950–2026 trace, archetype-shift-as-WM-transition mapping. Target branch: `agent/dator-four-archetypes`. |
| 2026-05-23T05:46:27Z    | tetlock-superforecasting                   | 1    | prompt-drafted | `research/07-foresight-methodology/tetlock-superforecasting/prompt.md` written. Load-bearing: Brier protocol for the PRD spike 5-item scorecard, fox/hedgehog ensemble composition with concrete prompt snippets, pre-mortem/red-team template. Target branch: `agent/tetlock-superforecasting`. |
| 2026-05-23T05:48:00Z    | bryant-onto-cartography-v2                 | 1    | dispatched | Branch `agent/bryant-onto-cartography-v2`, supacode tab `34DDDFC4-B442-404E-8217-EBDD636AED89`, interactive claude-sonnet-4-6. Polling: git commit with "Wave 1 findings (v2)" on agent branch. |
| 2026-05-23T05:48:00Z    | pearl-causal-dag-v2                        | 1    | dispatched | Branch `agent/pearl-causal-dag-v2`, supacode tab `78813D1B-88AD-404D-8579-4DE87578C2E1`, interactive claude-sonnet-4-6. Polling: git commit with "Wave 1 findings (v2)" on agent branch. |
| 2026-05-23T05:48:00Z    | braudel-longue-duree                       | 1    | dispatched | Branch `agent/braudel-longue-duree`, supacode tab `8CA6248A-0E30-4CDD-B7AF-7EC37E82D7A0`, interactive claude-sonnet-4-6. Polling: git commit with "Wave 1 findings (v2)" on agent branch. |
| 2026-05-23T05:48:00Z    | smil-energy-materials                      | 1    | dispatched | Branch `agent/smil-energy-materials`, supacode tab `63094044-E3A0-442B-BEF3-1E66983319F6`, interactive claude-sonnet-4-6. Polling: git commit with "Wave 1 findings (v2)" on agent branch. |
| 2026-05-23T05:48:00Z    | dator-four-archetypes                      | 1    | dispatched | Branch `agent/dator-four-archetypes`, supacode tab `28A6B79B-1CA3-4F64-8511-D540F8A1CC92`, interactive claude-sonnet-4-6. Polling: git commit with "Wave 1 findings (v2)" on agent branch. |
| 2026-05-23T05:48:00Z    | tetlock-superforecasting                   | 1    | dispatched | Branch `agent/tetlock-superforecasting`, supacode tab `AD9461D6-E09C-4AB3-87BD-6DB3543F7D5F`, interactive claude-sonnet-4-6. Polling: git commit with "Wave 1 findings (v2)" on agent branch. |
