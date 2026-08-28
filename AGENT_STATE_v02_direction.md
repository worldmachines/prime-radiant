# AGENT_STATE — v0.2 coupling direction field

> **Filename note**: the base commit 2f9ea50 already tracks an `AGENT_STATE.md`
> belonging to the concurrent card-authoring agent. Writing to that path clobbers
> their state file, so this agent's state lives here instead. Deleted in the final
> commit of this branch.

## Mission
Add an explicit, optional direction field to couplings so that correcting a
mis-directed `substrate_provision` / `parasitic_extraction` edge is a FIELD WRITE,
not a relocation of the edge to another card. Plus tests, guide update, and a
written-but-unrun backfill script.

Base branch: `worktree-agent-ab9ed7ac1d8b19f86` @ 2f9ea50 (NOT main).

## DONE
- `b563220` — schema.py + __init__.py: RelationDirection enum,
  DIRECTION_SENSITIVE_COUPLING_KINDS, COUPLING_KIND_ACTIVE_ROLE, field on both
  Coupling and CrossEraCoupling, soft warning. Verified 420/420 load, 0 errors,
  0 round-trip diffs, validate_card_collection unchanged (51 warnings).
- `8915403` — tests/test_coupling_direction.py (29 tests), all passing.
- Guide §B.3.1 + worked examples + pitfalls + system-prompt template — commit pending.

## IN PROGRESS
- Audit reproduced and confirmed on the 420-card corpus:
  - cross-era `substrate_provision`: 199 target-older / 121 target-newer / 16 indeterminate (336 total, 231 source cards)
  - cross-era `parasitic_extraction`: 48 / 65 / 3 (116 total)
  - baseline: 420/420 cards load, 0 errors, 507 load warnings, 51 collection warnings
- Design settled: `relation_direction: Optional[RelationDirection] = None` on BOTH
  `Coupling` and `CrossEraCoupling` (intra-era carries 61 direction-sensitive edges).

## NEXT
1. scripts/backfill_coupling_direction.py + `--dry-run` output (NEVER --apply this session).
2. Full `uv run pytest`; delete this state file in the final commit.

## BASELINE (measured on clean base 2f9ea50, before any of this work)
`uv run pytest -q` → **1498 passed, 1 skipped, 1 xfailed, 7 errors**.
The 7 errors are all `tests/pipelines/test_ingest_e2e.py`, from
`UnknownAliasError: Unknown authors '92 unresolved entries'` — the concurrent card
agent added sources whose authors are not in `conf/base/aliases/`. PRE-EXISTING and
NOT this agent's to fix (aliases are explicitly out of scope). The same 7 errors and
the same 1498/1/1 counts appear with this branch's changes applied → zero regression.

## HOW TO RESUME
    cd <worktree>; git log --oneline -5   # expect base 2f9ea50 underneath
    uv run pytest -q
Scratch audit scripts live in the session scratchpad (audit.py / audit2.py / audit3.py /
baseline.py); they are reproducible from the notes above.

## CONSTRAINTS (do not violate)
- Do NOT edit anything under `data/01_raw/cards/` — a concurrent agent owns it.
- Do NOT touch `conf/base/aliases/`.
- Backfill script is `--dry-run` ONLY this session. Never `--apply`.
