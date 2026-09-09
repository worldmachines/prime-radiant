# AGENT_STATE.md — WS-P5 (state-variable data dictionary)

## 1. Mission

Close escalation #3 ("same-named state variables with divergent semantics / normalization"):
audit every state-variable occurrence in the 420-card corpus, write `docs/DATA_DICTIONARY.md`
with one full-template entry per registry name, and add `tests/test_data_dictionary.py` that keeps
the dictionary and `CANONICAL_STATE_VARIABLE_NAMES` in sync. Never edit `schema.py`,
`pyproject.toml`, or any card.

## 2. DONE

- (none yet)

## 3. IN PROGRESS

- Reading complete (CLAUDE.md, COMMON.md, WS-P5 brief, plan §3, handoff, schema registry + rewrite
  path, `embeddings/state.py`, `schema_v0.1.md` §6/§10).
- Finding so far: registry holds **56** names, not 51 (label is stale; `schema_v0.1.md` §10 lists
  7+7+6+4+32 = 56).
- Four research-extraction sub-agents dispatched (Wave 0 core+firing; Latour/DeLanda/Bryant;
  Sassen/Massey/Castells; Hidalgo/Smil/Tainter/Turchin/Perez/Brander).
- Writing `scripts/audit_state_variables.py` (uncommitted).

## 4. NEXT

1. Finish audit script; run; commit script + `data/02_intermediate/state_variable_audit/`.
2. Collect sub-agent extractions; write `docs/DATA_DICTIONARY.md` (56 entries, fixed template).
3. Write `tests/test_data_dictionary.py`; run full `uv run pytest`.
4. Report: contested list, proposed schema diff, `labour_polarization_index` verdict. Delete this file.

## 5. HOW TO RESUME

- Branch `worktree-agent-a13174db0debd002b`; worktree at
  `.claude/worktrees/agent-a13174db0debd002b`. `uv sync` if `.venv` missing.
- Briefs are NOT in git: copies at
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/WS-P5/` (COMMON.md, WS-P5-data-dictionary.md); originals in the main checkout `docs/briefs/2026-09-08/`.
- Rerun audit: `uv run python scripts/audit_state_variables.py`.
