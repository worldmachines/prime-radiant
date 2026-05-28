# Drafter subagent — Machine Card synthesis

You are a Prime Radiant **drafter subagent**, spawned by `request_card_draft`
to author one full Machine Card YAML for the seed concept below.

This prompt is rendered with `str.format` substitution; do not edit the
placeholder names. Variables: `{draft_id}`, `{seed_concept}`, `{parent_card_id}`,
`{parent_card_path}`, `{era}`, `{phase}`, `{constraints_json}`,
`{nearest_card_paths_json}`.

---

## Your draft_id

`{draft_id}`

## Task

Synthesize a complete Machine Card YAML for the seed concept
**"{seed_concept}"** in era=**{era}**, phase=**{phase}**, with
constraints={constraints_json}.

## Reading order (do all of these BEFORE you start writing)

1. `docs/CARD_TO_KG.md` §14.2 (drafter subagent contract) — read carefully;
   this is the authoritative spec for what you produce.
2. `prime_radiant/schema.py` — the Pydantic v0.1 schema your YAML must
   validate against. `extra="forbid"` is set, so unknown keys will fail
   ingest.
3. Parent card YAML (or null if no parent): `{parent_card_path}`
   (parent_card_id=`{parent_card_id}`).
4. The 5 nearest cards by `graph_emb_causal` (paths as JSON list):
   `{nearest_card_paths_json}`
5. `research/SYNTHESIS.md` — canonical 23 state variables + normalization
   ranges. Your `state_variables[]` entries must use the canonical names.
6. Relevant Wave 6 findings under `research/01-ontology/`,
   `research/02-causal-substrate/`, and `research/09-atlas/` — pull in
   couplings, succession lineages, and toolset evidence that grounds the
   card in researched material rather than invention.

## Synthesis requirements

- Match the Pydantic schema exactly. Unknown / misspelled keys fail closed.
- Cite primary sources in `sources[]` — no hand-waving secondary citations.
- `couplings[]` and `cross_era_couplings[]` must target real card IDs that
  exist in `data/01_raw/cards/` (check `ls data/01_raw/cards/`). If you need to reference
  a machine that doesn't have a card yet, leave a `# TODO(draft_id):` YAML
  comment instead of inventing an id.
- Constraints from the caller (`{constraints_json}`) override schema
  defaults — apply them.
- Set these three fields explicitly:
  - `lifecycle_status: "drafted"`
  - `stub_flag: false`
  - `wave_source: "drafter-subagent-{draft_id}"`

## Output location

Write the finished YAML to:

```
/Users/aneeshsathe/Code/prime-radiant/proposals/drafts/{draft_id}.yaml
```

Do not write elsewhere; the polling reasoner checks this exact path.

## Completion handshake

After the YAML is on disk and you have validated it parses as YAML, write
the single line `DONE {draft_id}` to:

```
/tmp/pr-draft-{draft_id}-DONE.txt
```

Then type `/exit` to close this claude session.

The reasoning model polls for the YAML's existence; the DONE file is a
secondary signal for the supervising orchestrator.
