# Phase −1 (residual) — Status

**Created**: 2026-05-24
**Phase brief**: `brief.md` (sibling)
**Closes when**: SYNTHESIS v2 commits. At that point rename directory to `phase-minus-1-DONE-research/`.
**Blocked by**: Phase 0 must commit implementation file before Wave 7 dispatches.

## Sub-phase checkboxes

### Wave 7 dispatch (3 parallel briefs)

- [x] Phase 0 closed (precondition) — 2026-05-25T07:19Z
- [x] `cross-era-validation-scorecard` brief + prompt drafted — 2026-05-25 (committed to `research/07-foresight-methodology/cross-era-validation-scorecard/{brief.md, prompt.md}` + copies in `prompts/`)
- [x] `phase-overlap-mechanics` brief + prompt drafted — 2026-05-25 (committed to `research/03-cyclical-dynamics/phase-overlap-mechanics/{brief.md, prompt.md}` + copies in `prompts/`)
- [x] `mesa-boundary-renegotiation` brief + prompt drafted — 2026-05-25 (committed to `research/08-agent-based/mesa-abm/{brief_v2.md, prompt_v2.md}` to preserve Wave 5 frozen findings; copies in `prompts/`)
- [x] All 3 agents dispatched in worktrees (claude processes verified live) — 2026-05-25T07:50Z
    - `agent/cross-era-validation-scorecard` — tab `DE9B1BDB-2FD0-49B9-A753-967B9E7A920D`, PID 74221
    - `agent/phase-overlap-mechanics` — tab `AF1078EA-05C9-4876-8190-1B61F8D77683`, PID 74371
    - `agent/mesa-boundary-renegotiation` — tab `6E220171-F352-4EFD-9F1E-22D749940F0C`, PID 74075
- [x] All 3 agents PASS §3.5 validation gate — 2026-05-25
    - mesa-boundary-renegotiation PASS (Option A picked; 4 first-principles arguments; Wave 5 preserved frozen)
    - cross-era-validation-scorecard PASS (10 items; aggregate PASS; v0.2 patch: H1/H4 substrate_jump misuse documented)
    - phase-overlap-mechanics PASS with word-budget exception (6782 vs 3500 ceiling — operationally dense, agent self-disclosed)
- [x] All 3 merged to main — 2026-05-25 (merge commits 8cc5537, 6a0449c, 59a2465)

### SYNTHESIS v2

- [x] Wave 7 fully merged (precondition) — 2026-05-25
- [x] Supervisor wrote SYNTHESIS v2 directly (no subagent dispatch — single integrative pass per brief §4 "equally valid" clause)
- [x] SYNTHESIS v2 drafted (11 sections per brief §4) — 2026-05-25
- [x] SYNTHESIS v2 committed to `research/SYNTHESIS.md` (commit 63a6a42; overwrites Venice-spec v1; 5574 words ≤7000 ceiling)

### Phase close

- [x] Consolidated user report produced (per brief §6) — inline in supervisor's session-end summary 2026-05-25
- [x] Phase −1 close: PROGRESS.md row appended + directory renamed `phase-minus-1-DONE-research/` — 2026-05-25

## Notes

(Append observations, blockers, decisions here as they arise.)
