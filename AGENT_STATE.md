# AGENT_STATE — WS-P2 (CI / pre-commit)

1. **Mission**: make a card with a known structural defect uncommittable (fast offline pre-commit
   hook) and make `main` red on any corpus violation (GitHub Actions CI); add the family-(2)
   exemption + `--all` + `--json` to `scripts/gate_cards.py`; tests + `docs/CI.md`.
   Brief: `docs/briefs/2026-09-08/WS-P2-ci-precommit.md` (uncommitted in the main checkout).

2. **DONE**
   - (nothing committed yet)

3. **IN PROGRESS**
   - Baseline measurements (pre-fix corpus-wide gate count; full pytest with no credentials).
     Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/WS-P2/`

4. **NEXT** (in order)
   1. `scripts/gate_cards.py`: family-(2) allowlist exemption for check 3; `--all`; `--json`;
      argparse; importable `run_gate()`; keep positional card-id CLI working.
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
