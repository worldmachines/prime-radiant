# Research phase — PROGRESS log

Supervisor: Claude Opus 4.7 (1M context), session started 2026-05-23.
Mode: supacode-based worktrees + headless `claude --print` agents per brief.
Worktrees live at `~/.supacode/repos/prime-radiant/agent/<brief-name>/` on
branches `agent/<brief-name>`. Each agent writes `findings.md` + `STATUS.md`
in its own brief folder and commits before exiting.

Scope agreed with user:
- Pilot 3 first (Wave 0 + 2 Wave-1 briefs) → review → proceed with Waves 1–5.
- Briefs / canonical docs committed to main at 376653c (this is the base).
- A parallel MVP_PLAN.md was added in 0146708 by the user; the research
  phase continues independently per their direction.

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
