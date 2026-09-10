# AGENT_STATE.md — WS-P5 (state-variable data dictionary)

## 1. Mission

Close escalation #3 ("same-named state variables with divergent semantics / normalization"):
audit every state-variable occurrence in the 420-card corpus, write `docs/DATA_DICTIONARY.md`
with one full-template entry per registry name, and add `tests/test_data_dictionary.py` that keeps
the dictionary and `CANONICAL_STATE_VARIABLE_NAMES` in sync. Never edit `schema.py`,
`pyproject.toml`, or any card.

## 2. DONE

- 90f1404 AGENT_STATE.md initial
- 81fe9c8 / 17f1203 scripts/audit_state_variables.py + committed audit
- 0116430 audit extended to scaling_state; 17509 occurrences
- f999033 (orchestrator rescue) drafts + research extractions into docs/_ws-p5-drafts/
- (this commit) successor: wrote the 21 missing entries (part4 §7 Sassen/Massey/Castells,
  part5 §8 Hidalgo/Chaisson/Tainter/Turchin/Perez/Brander), §9 proposed schema follow-ups
  (part6), status roll-up, and assembled `docs/DATA_DICTIONARY.md` — 56/56 entries, all ten
  template fields present on every entry.

## 3. IN PROGRESS

- Nothing uncommitted.

## 4. NEXT

1. `tests/test_data_dictionary.py` — bidirectional sync with CANONICAL_STATE_VARIABLE_NAMES,
   plus per-entry template-field presence and status-vocabulary checks.
2. Full `uv run pytest` with empty credentials.
3. Delete `docs/_ws-p5-drafts/` and this file in the final commit; write the report.

## 5. HOW TO RESUME

- Worktree `.claude/worktrees/agent-a13174db0debd002b`, branch
  `worktree-agent-a13174db0debd002b`. `uv sync` if `.venv` missing.
- Briefs are in git on this branch: `docs/briefs/2026-09-08/{COMMON,WS-P5-data-dictionary}.md`.
- Evidence: `data/02_intermediate/state_variable_audit/` (summary.json / occurrences.csv).
  Regenerate with `uv run python scripts/audit_state_variables.py`.
- Drafts that produced the dictionary are still at `docs/_ws-p5-drafts/` — delete them last.
