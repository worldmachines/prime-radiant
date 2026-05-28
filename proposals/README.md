# proposals/

Working directory for the Machine Card proposal lifecycle. See
`docs/CARD_TO_KG.md` §14 for the authoritative spec.

## Lifecycle states

A proposed machine moves through four states. The on-disk location *is* the
state — there is no central status DB.

| State | Where it lives | How it gets there |
|---|---|---|
| **proposed** | `stubs/{draft_id}.yaml` (with `stub_lifecycle: "proposed"`) | The Gemma reasoning loop calls `propose_machine_stub` mid-generation. The tool validates the minimum-required-fields subset (`id`, `name`, `class_or_instance`, `world_machine_phase`, ≥1 `state_variable`, and ≥1 `cross_era_coupling` when `cross_era_applicable: true`). |
| **drafting** | Registry entry in `draft_registry.jsonl` with `status: "drafting"`; no `drafts/{draft_id}.yaml` yet. | The reasoning loop calls `request_card_draft`, which spawns a drafter subagent in a new supacode tab. The drafter reads parent + nearest-5 cards and synthesizes a full Machine Card. |
| **drafted** | `drafts/{draft_id}.yaml` (with `lifecycle_status: "drafted"`, `stub_flag: false`). | The drafter writes the YAML and exits. `check_draft_status` returns `drafted` once the file appears (filesystem is authoritative; the registry is synced lazily). |
| **reviewed** | `reviewed/{draft_id}.yaml`; an entry in `review_log.jsonl` records sign-off. | Operator review (manual or via a review subagent). |
| **integrated** | `data/cards/{slug}.yaml` (with `lifecycle_status: "integrated"`). | Operator moves the reviewed YAML into the canonical card directory. Re-run the Kedro ingest pipeline to refresh the KG. |

## Files

- `draft_registry.jsonl` — append-only JSONL recording every
  `request_card_draft` dispatch (one line per `register_draft` /
  `update_draft_status` call). Reads return the most-recent line for a
  given `draft_id`. Writes use `fcntl.flock` for safety under
  concurrent spawns.
- `.spawn_commands.log` — diagnostic log of every shell command issued by
  `spawn_drafter`, written *before* the subprocess runs. Useful when the
  user wants to audit what landed in their tabs.
- `stubs/`, `drafts/`, `reviewed/` — one YAML per `draft_id`.
- `review_log.jsonl` — populated by the (not-yet-built) review pipeline.

## Lifecycle invariants

- A `draft_id` is a uuid4 minted in `spawn_drafter`. Stubs ingest the `id`
  field (with `machine:` prefix stripped) as their `draft_id` so repeated
  `propose_machine_stub` calls for the same machine collapse onto one
  file rather than scattering.
- The filesystem is authoritative for `drafted`. The registry is a write
  log, not a state store — `check_draft_status` re-syncs from disk when
  the two disagree.
- No state ever moves *backwards*. A failed drafter writes `failed` to
  the registry; recovering requires a fresh `request_card_draft` with a
  new `draft_id`.
