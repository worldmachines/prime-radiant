# AGENT_STATE — WS-P2 (CI / pre-commit)

1. **Mission**: make a card with a known structural defect uncommittable (fast offline pre-commit
   hook) and make `main` red on any corpus violation (GitHub Actions CI); add the family-(2)
   exemption + `--all` + `--json` to `scripts/gate_cards.py`; tests + `docs/CI.md`.
   Brief: `docs/briefs/2026-09-08/WS-P2-ci-precommit.md` (uncommitted in the main checkout).

2. **DONE**
   - `1f5e80e` open AGENT_STATE.
   - gate: family-(2) exemption, `--all`, `--json`, `--baseline` ratchet (`scripts/gate_cards_baseline.json`,
     397 waived legacy failures), C YAML loader (14 s → 1.8 s), intra-era window checks un-deadened.
     Before: 523 hard (126 EMPTY WINDOW). After exemption: 397 hard, 0 EMPTY WINDOW. With baseline: 0.

3. **IN PROGRESS**
   - Pre-commit hook script + `.pre-commit-config.yaml` (next chunk).
     Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/WS-P2/`
     Baseline pytest (no creds, env vars set EMPTY to defeat the parent-checkout `.env` leak via
     `load_dotenv()`): 1548 passed, 1 skipped, 1 xfailed (+1 more skip when both CF tests skip).

4. **NEXT** (in order)
   1. (done)
   2. `scripts/precommit_check_cards.py` + `.pre-commit-config.yaml` (offline; <15 s one-card).
   3. `.github/workflows/ci.yml` (setup-uv, py3.13, `uv sync --frozen`, pytest, gate `--all`,
      alias-bootstrap drift check, commented `graph` job for WS-G).
   4. `tests/test_gate_cards.py`.
   5. `docs/CI.md`.
   6. Full `uv run pytest` with no credentials; hook timing; final report; delete this file.

5. **HOW TO RESUME**
   - `cd` into this worktree; `uv sync` if `.venv` is missing.
   - `git log --oneline main..HEAD` to see landed chunks; read the brief above.
   - Owned files only: `.github/workflows/`, `.pre-commit-config.yaml`, `scripts/gate_cards.py`,
     `scripts/precommit_check_cards.py`, `tests/test_gate_cards.py`, `docs/CI.md`, `.gitignore`
     (additive). Never `pyproject.toml`, `uv.lock`, `schema.py`, or any card.
