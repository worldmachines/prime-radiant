# Remediation R1 — schema-side + mechanical (user-approved 2026-09-10)

Approved as-is by the user from `docs/HANDOFF_2026-09-10.md` §"The remediation session"; the
item-7 schema calls were taken by the orchestrator with these defaults (veto pending): lifespan
floor 25 → 1; `class_card: false` legal without a parent; add the missing cross-era kind(s); `psi`
/ `triple_alignment_flag` stay blocked. R1 covers items 1, 2 and 7; R2 (a later agent) covers 3–6.

Read first: `CLAUDE.md`; `docs/briefs/2026-09-08/COMMON.md` §3 (AGENT_STATE.md discipline) and §6
(scratch subdirectory `r1/`); `docs/DATA_DICTIONARY.md` §9.2, §9.4, §9.7; `SMOKE-REPORT-3w.md`
§A2, §A3, §C3; `src/prime_radiant/schema.py` (`StateVariable` ~line 1040, `STATE_VARIABLE_DOMAINS`
~775, `machine_lifespan` ~1516, §12.1.12 instance rule ~1792, `CrossEraCouplingKind`);
`src/prime_radiant/provenance/yaml_edit.py` (the proven style-preserving editor — reuse it for
every bulk card write); `scripts/gen_state_variable_domains.py`; `phase-1-TODO-cards/outputs/v0.2-surfaces.md`.

Baseline on main (`f21e39b`), credentials blanked: 1837 passed, 2 skipped, 1 xfailed. Every commit
below: full `uv run pytest` green (export `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID=""
ANTHROPIC_API_KEY="" OPENAI_API_KEY=""`), `gate_cards.py --all` exit 0, every touched card
round-trips, `bootstrap_aliases.py` no drift, `git diff` on cards shows only the intended lines.
You may edit `schema.py` — you are the only agent doing so. Never edit card prose.

## Commit 1 — §9.2 step A: migrate prose out of `unit` into `note` (cards + a script)

`scripts/migrate_state_variable_units.py`: for every `StateVariable` entry whose `unit` is not one
of the closed vocabulary values (`fraction`, `normalized_index`, `count`, `bits`, `years`,
`erg/s/g`, `multiplier`, `signed_score`, `sigma`, `simplex`, `bool`, `enum` — per §9.2), move the
string to `note` and set `unit` from `STATE_VARIABLE_DOMAINS`' unit for that variable name (the
dictionary's unit is authoritative; where an entry's prose plainly contradicts the dictionary unit,
keep the prose in `note`, set the dictionary unit, and list the card in the report). First add the
optional `note: Optional[str] = None` field to `StateVariable` so the migrated cards validate
(commit that schema line together with the migration). `--dry-run` with counts first; report the
546-entry figure vs what you found. Style-preserving edits only.

## Commit 2 — §9.2 step B: the `StateVariableUnit` enum lands

`unit: Optional[StateVariableUnit]`; the dictionary's per-variable unit must be a member; update
`gen_state_variable_domains.py`/its test so the table carries the enum; the whole corpus validates.
Update the authoring-prompt Live patches (`meta-supervisor-prompt.md`, NOT the immutable guide)
with the closed vocabulary and the `note` field.

## Commit 3 — §9.4: split `energy_rate_density`

Add `throughput_intensity_index` to `CANONICAL_STATE_VARIABLE_NAMES` (unit `normalized_index`,
[0,1]); re-point the 35 `[0,1]` `energy_rate_density` `StateVariable` uses to it (rename on the
`name` line only; the `Throughput.energy_rate_density` field is untouched); `energy_rate_density`
in the domain table becomes `erg/s/g`, ≥ 0, open above; regenerate the domain table; add the new
name's entry to `docs/DATA_DICTIONARY.md` (copy the template; you may edit the dictionary for
THIS entry and for updating the `energy_rate_density` entry's "known conflicting uses" to say the
split happened). Update the sync tests.

## Commit 4 — item 7 schema calls

- `machine_lifespan`: `Field(ge=1, le=100_000)`; domain table row `("years", 1.0, 100000.0)`; then
  fix `medellin-cartel-pablo-escobar-1976` to its true lifespan (17; the `[EXTRAP]` flag in the
  card says it was floored — remove that flag text ONLY if it is a machine-readable marker, else
  leave prose and report).
- §12.1.12 instance rule: `class_card: false` with `class_parent_id: null` becomes legal; add a
  Live-patch line saying instances without an on-disk class card set `class_card: false` and no
  parent. Do NOT bulk-flip existing cards' `class_card` — report how many are candidates.
- `CrossEraCouplingKind`: add the two kinds the reports name — a cross-era twin of intra-era
  `parallel_class` (structural homology, non-interacting) and an "arbitrages against a signal
  without depending on it" kind (3.w hawala → post-Nixon fiat). Name them in the schema's style,
  document them in the kind block, add them to the family classification comment above
  `class Coupling` (they are family (1)? — decide from the co-liveness requirement and say why),
  wire them into `gate_cards.py`/`checks.py` allowlists if kind-dependent, and add a Live-patch
  line. Do NOT author the declined edges themselves — list them for R2.
- `psi` / `triple_alignment_flag`: add a Live-patch line saying they are blocked pending a polity
  PSI-peak field (§9.7); no schema change.
- Append each surface's resolution to `phase-1-TODO-cards/outputs/v0.2-surfaces.md`.

Report (COMMON.md format): commit hashes, test line after each, migration counts, the
contradiction list from commit 1, `class_card` candidate count, the two new kind names, and the
declined-edge list handed to R2.
