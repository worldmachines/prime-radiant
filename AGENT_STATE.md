# AGENT_STATE — Remediation R1 (schema-side + mechanical)

**Mission**: deliver the four commits of `docs/briefs/2026-09-10/REMEDIATION-R1.md` — §9.2 step A
(`unit` prose → `note`), §9.2 step B (`StateVariableUnit` enum), §9.4 (`energy_rate_density` split),
item-7 schema calls (lifespan floor, `class_card: false`, two `CrossEraCouplingKind`s, `psi` block,
v0.2-surfaces entries).

Branch: `worktree-agent-a05b0a1b66b63e089` (base `cdcf1fb`).

## Worktree baseline (measure deltas against THIS, not the brief's line)

`1836 passed, 3 skipped, 1 xfailed`. The brief's `1837 passed, 2 skipped` was measured with the
derived DuckDB/embeddings present; this worktree has none (gitignored, regenerable), so
`tests/jepa/test_baseline.py::test_run_baseline_on_real_db` skips instead of passing. Everything
else matches.

Commands (always with credentials blanked):

```sh
export CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY=""
uv run pytest -q
uv run python scripts/gate_cards.py --all          # must exit 0
uv run python scripts/bootstrap_aliases.py         # must leave conf/ unchanged
```

## DONE

- `a9e93b1` — Commit 1, §9.2 step A: `StateVariable.note`, the generalised `yaml_edit`
  (`find_mapping_nodes` / value spans / `replace_scalar` / `insert_fields(after=)`),
  `scripts/migrate_state_variable_units.py`, 467 entries in 85 cards migrated.
  `1836 passed, 3 skipped, 1 xfailed`.
- `4f9f161` — Commit 2, §9.2 step B: `StateVariableUnit`, `unit` typed by it, the domain table and
  `gen_state_variable_domains.py` carry the enum, Live patches updated.
  `1847 passed, 3 skipped, 1 xfailed`.
- Commit 3, §9.4: `throughput_intensity_index` in the registry + dictionary, 35 entries re-pointed
  (19 units too), `energy_rate_density` entry updated, domain table regenerated (57 rows),
  `ledger/registry.py` classification, split guard test. `1848 passed, 3 skipped, 1 xfailed`.

## NEXT

1. Commit 4 — lifespan floor 1 (+ Medellín 17), `class_card: false` legal, two new
   `CrossEraCouplingKind`s, `psi` Live patch, `v0.2-surfaces.md` resolutions. Delete this file.

## HOW TO RESUME

`git log --oneline cdcf1fb..HEAD`, then read the brief and this file's NEXT. The migration script is
idempotent (`--dry-run` first); `tests/test_migrate_state_variable_units.py::test_corpus_on_disk_is_already_migrated`
tells you whether step A has run.
