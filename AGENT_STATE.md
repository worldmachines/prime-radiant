# AGENT_STATE — session 3.w (provenance-tooling smoke test)

**Mission**: author 4 §1.7.i criminal/shadow-economy cards via Sonnet Tier-2 agents, run the full
gate incl. the new provenance tooling, and produce `docs/briefs/2026-09-10/SMOKE-REPORT-3w.md` —
the tooling-defect report is the primary deliverable.

## DONE
- (nothing committed yet)

## IN PROGRESS
- Orientation complete: brief, COMMON.md, meta-supervisor template + live patches, PROVENANCE.md,
  guide §B.4.1 all read. venv synced. 420 cards on disk; all 4 target ids ABSENT (good).
- Sibling era pre-flight re-verified from `parent_machine` on disk: all 15 match the brief's tags.

## NEXT
1. `uvx pre-commit install`; capture baseline gate timings.
2. Dispatch Tier-2 Sonnet: hawala (MM class) + offshore (DM class), max 2 concurrent.
3. Dispatch medellin (DM instance), then sinaloa (DM instance, inherits from medellin).
4. Full gate: round-trip, cross-card validators, Tensions grep, `snapshot_sources.py --verify`,
   `gate_cards.py`, `uvx pre-commit run --files ...`, `bootstrap_aliases.py`, `test_ingest_e2e`.
5. Commit cards + aliases + snapshots + STATUS/PROGRESS.
6. Write + commit `docs/briefs/2026-09-10/SMOKE-REPORT-3w.md`; delete this file in the final commit.

## HOW TO RESUME
- `git log --oneline worktree-agent-affbbb715c6cba0d4` for landed chunks.
- Brief: `docs/briefs/2026-09-10/SMOKE-cards-3w.md`. Findings log accumulates in
  `/private/tmp/claude-501/.../scratchpad/3w/findings.md`.
- Do NOT push, do NOT merge, do NOT fix tooling.
