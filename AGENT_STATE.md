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

   - Successor (this agent) reviewed the orchestrator's WIP checkpoint commit `ec1b01e`
     (`.github/workflows/ci.yml`, `.gitignore` +4 lines, `scripts/gate_cards.py` warnings-suppression
     diff, `tests/test_gate_cards.py` 709 lines) — all correct and consistent with what was already
     committed in `9adc6bb` (`scripts/precommit_check_cards.py`, `.pre-commit-config.yaml`). Verified:
     `tests/test_gate_cards.py` → 70 passed; `.github/workflows/ci.yml` parses as valid YAML and every
     step command runs clean by hand (`uv sync --frozen`, `gate_cards.py --all --json` exit 0 ~1.8 s,
     `--quiet-soft` exit 0, `precommit_check_cards.py --check-aliases` exit 0 ~2.0 s,
     `pytest tests/test_schema_invariants.py tests/test_gate_cards.py -q` passes); one-card hook
     timing `time uvx pre-commit run --files <card>` → **4.6 s** (well under 15 s budget); manual
     defect demo (broken YAML in a scratch copy, deleted after) → hook exits 1, commit blocked.
     No code changes needed to any of the WIP files.
   - `docs/CI.md` written (this chunk) — full commands table, family-(2) exemption + baseline
     ratchet explanation, timing table, "how to add a check", "no bypass" section.

3. **IN PROGRESS**: none — writing this state file before the commit that lands `docs/CI.md`.

4. **NEXT** (in order)
   1. Commit `docs/CI.md`.
   2. Full `uv run pytest` from repo root with ALL credential env vars set to `""` (defeats the
      parent-checkout `.env` leak via `load_dotenv()` — see prior note; worktree itself has no
      `.env`, but python-dotenv's `find_dotenv()` walks parent directories and would otherwise pick
      up the real secrets from `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.env`).
      Record the exact `N passed, M xfailed/skipped` line.
   3. Final report per COMMON.md format; delete this file in the final commit.

5. **HOW TO RESUME**
   - `cd` into this worktree; `uv sync` if `.venv` is missing.
   - `git log --oneline main..HEAD` to see landed chunks; read the brief above.
   - Owned files only: `.github/workflows/`, `.pre-commit-config.yaml`, `scripts/gate_cards.py`,
     `scripts/precommit_check_cards.py`, `tests/test_gate_cards.py`, `docs/CI.md`, `.gitignore`
     (additive). Never `pyproject.toml`, `uv.lock`, `schema.py`, or any card.
