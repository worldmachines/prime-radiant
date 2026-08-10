# Atlas Phase A — data contract (2026-08-08, deep future added 2026-08-11)

The interface between the Atlas exporter (`scripts/export_atlas.py`, reads the corpus DuckDB)
and the Atlas UI (`site/atlas/`, static, reads these files). Both sides build to THIS document;
neither imports the other. Plan: `PLAN_TRUNK_AND_HEADS.md` §9 (phase A), §15.5 (topography),
§17 (disclosure idiom).

All files live at `site/atlas/data/` and are committed (CF Pages serves them statically).
JSON, UTF-8, no NaN/Infinity (use null). Keep total payload lean: strings truncated as noted,
no full card payloads — the Atlas is a map, not a browser.

**Ten layers.** `machines`, `couplings`, `tensions`, `movers`, `series`, `briefs`, `ledger`,
`emergence`, `terminations`, plus `meta`. Every one degrades on its own.

## meta.json
```json
{"generated": "2026-08-08", "corpus_cards": 255, "year_min": 1200, "year_max": 2526,
 "manifest_hash": "…|null", "counts": {"machines": 0, "couplings": 0, "tensions": 0,
 "movers": 0, "series": 0, "briefs": 0, "ledger": 0, "emergence": 0,
 "emergence_sealed": 0, "emergence_brief": 0, "emergence_chained": 0,
 "terminations": 0}}
```
`year_max` is `max(data, generated_year + 500)` — plan §18.3, widened from +100 on
2026-08-11 when the ledger began sealing candidates into the 2200s and beyond. Emergence
windows (both ends) and termination windows (both ends) count as data for this bound.
`counts.emergence_chained` is how many candidates name at least one `formed_on` parent.

## machines.json — one row per card
```json
[{"id": "machine:…", "name": "…", "era": "MM|DM|LM", "phase": "dawn|day|dusk|…|null",
  "t0": 1602, "t1": null, "emerge": 1598,
  "pace_layer": "…|null", "motor": "…|null", "weight": 0.78,
  "place": false, "geo": "core|semi_periphery|periphery|null", "type": "…|null",
  "line": "one-line function, ≤140 chars, from the corpus digest"}]
```
`t0`=`t_active_start`, `t1`=`t_active_end` (null = still alive), `emerge`=`t_emerge`.
`weight`=`gravitational_weight` (null→0.3).

## couplings.json — semantic couplings only (from cards' `couplings` + `cross_era_couplings`),
NOT the shredded KG property edges.
```json
[{"src": "machine:…", "dst": "machine:…", "kind": "chartered_by|…", "xera": false,
  "strength": 0.8, "t0": 1602, "t1": null}]
```
Drop couplings whose `dst` is not an on-disk card (STUB targets) — count them in meta under
`counts.dropped_couplings`.

## tensions.json — parsed `## Tensions` items (reuse `prime_radiant.ledger.tensions` parser)
```json
[{"card": "machine:…", "counterparty": "machine:…-or-free-text", "kind": "legitimacy_debt|…",
  "phase": "latent|loading|rupturing|resolved", "claim": "≤240 chars", "signal": "≤240 chars"}]
```

## movers.json — from the ledger `prime_movers` table
```json
[{"var": "…", "cls": "compounding|linear|saturating|decaying", "integrable": true,
  "machines": ["machine:…"], "conf": 0.7}]
```

## series.json — topography raw material: per-variable per-machine snapshot trajectories
```json
[{"var": "…", "machine": "machine:…", "points": [[1602, 0.4, 0.4], [1650, 0.7, 0.7]]}]
```
`points` = [year, value, norm] sorted by year; `year` = snapshot `year_range` midpoint
(rounded); `norm` = value scaled into [0,1] by the variable's `normalization_range` when
declared, else null. Only variables with ≥2 points.

## briefs.json — from the ledger `briefs` table
```json
[{"id": "…", "era": "MM|DM|LM", "question": "…", "movers": ["var", …],
  "tension_claims": ["≤160 chars", …], "armed": 0.0, "rank": 1}]
```

## ledger.json — sealed Divergence Ledger entries (from `data/ledger/registry.jsonl`)
```json
[{"id": "…", "kind": "prediction|prophecy", "status": "published|vaulted",
  "horizon": 2040, "review": "2031-01-01|null", "text": "≤200 chars", "verdict": null}]
```
The registry also carries `emergence` and `termination` seals; **those two kinds are
excluded here** and exported to their own layers below. They are map claims, not ledger
entries, and the axis rail holds a handful of clickable horizon pins — forty more diamonds
would turn it into a picket fence. An entry whose `kind` is unrecognised is kept, because
the registry predates the field.

## emergence.json — predicted emergence (added 2026-08-10)
The only layer that can put a *new* machine in the future region. No card starts after the
generation year — a Machine Card documents a machine that exists — so without this file a
reader walking past `now` sees machines persist and never sees one arrive.

```json
[{"id": "emg:…", "label": "…", "year": 2040, "closes": 2062,
  "domain": "tech|politics|economy|ecology|culture|null",
  "formed_on": ["machine:…", "emg:…", … ≤8],
  "provenance": "sealed|brief", "status": "published|vaulted|unsealed",
  "kind": "emergence|prediction|prophecy|brief", "shape": "dated|conditional|null",
  "target": "machine:…|null", "claim": "≤200 chars", "trigger": "≤240 chars|null",
  "triggers": ["≤240 chars", … ≤6], "discriminator": "≤240 chars|null",
  "armed": 0.62, "prob": 0.55,
  "cards": ["machine:…", … ≤8], "tensions": ["tn:…", … ≤8], "atlas_view": "/atlas/?…|null",
  "source": "registry:<entry_id>|brief:<brief_id>", "derived": "horizon_year|window.<field>"}]
```

`year` is the year the candidate is claimed to arrive — **never inferred, only read**.
`derived` records which field it was read from, so a reader can audit it. `closes` is
`window.closes_by`, dropped when it is not strictly later than `year`. `armed` is the
§15.2 armed fraction (`null` where the source records none — it is not 0). `target` is the
machine id the claim names, when it names one; the corpus usually has no card for it yet,
which is the point. Sorted by `(year, id)`.

**`formed_on` is rewritten into the Atlas id space.** A seal names its parents as
`machine:<card-id>` (a surveyed machine) or `candidate:<seal-entry-id>` (another candidate —
this is what makes a chain); candidates export as `emg:<entry_id>`, so the second form is
rewritten to `emg:…` here. Leaving two id spaces on one map would be the UI's problem to
solve twice. Self-references and duplicates are dropped; the UI is still expected to
tolerate a parent id the corpus does not hold (it italicises rather than links it).

Every new field is **optional on read**: legacy records carry none of them and must still
render. The exporter emits `closes: null`, `domain: null`, `formed_on: []` for those.

**Where the exporter looks.** For the fields below it reads the seal's top level first and
its `sidecar` second — whether a given field lands beside `entry_id` or inside `sidecar` is
WS3's business and has moved once already: `label`/`title`, `claim`/`text`, `window`,
`domain`, `formed_on`, `triggers`/`resolution_criteria`, `discriminator`,
`armed_fraction`, `probability`, `atlas_view`, `target_machine_id`/`target_card_id`.

Three sources, and only three:

- **`emergence`** (2026-08-11) — registry entries with `kind: "emergence"`. `year` is
  `window.opens_by`; the window block wins over `horizon_year`, since these seals carry no
  horizon at all.
- **`sealed`** — other `data/ledger/registry.jsonl` entries. A `dated` shape yields
  `horizon_year`. A `conditional` shape (the §15.2 default) yields a year only when its
  window names one explicitly, or a forward-looking year appears in
  `opening_signal`/`closing_condition`.
- **`brief`** — ledger `briefs` rows whose §15.1 `window` block names a forward-looking
  year in prose ("by 2034", "before 2040") later than the generation year.

`kind: "termination"` entries are excluded here — they are ends, not arrivals.

## terminations.json — predicted ends (added 2026-08-11)
The other half of a populated future. Without it every machine alive at the generation year
runs open-ended to the right edge of the map forever, which is a claim in itself and not one
the corpus makes.

```json
[{"id": "trm:…", "target": "machine:…", "opens": 2062, "closes": 2100,
  "mode": "sublimation|zombie|succession|rupture|null",
  "successor": "≤160 chars|null", "claim": "≤200 chars",
  "discriminator": "≤240 chars|null", "triggers": ["≤240 chars", … ≤6],
  "prob": 0.4, "armed": 0.3, "status": "published|vaulted",
  "atlas_view": "/atlas/?…|null", "source": "registry:<entry_id>"}]
```

One row per registry entry with `kind: "termination"`, read the same top-level-then-sidecar
way. `opens` is `window.opens_by` (falling back to `window.year`, then `horizon_year`); a
seal with no opening year contributes nothing — the exporter never manufactures a window.
`closes` is dropped when it is not strictly later than `opens`. `mode` outside the four
values is dropped rather than passed through: the UI draws a glyph per mode and inventing
one from a typo would draw a claim nobody sealed.

Sorted by `(opens, id)`, then **deduplicated by `target`, first wins** — a machine has one
predicted end, and two contradictory ones on one bar would say the corpus believes both.

The UI draws these only against a card whose `t1` is null. A card with a recorded close
already has an end on the record, and the record wins.

Explicitly **not** emergence sources, both by decision rather than omission:

- `briefs.horizon_options` — a *menu* of era-appropriate horizons (MM 25/60/150y, DM
  10/30/75y, LM 5/15/40y), i.e. a choice WS3 has not made. Turning a menu into a date
  would invent the one number this file exists to report honestly.
- `briefs.trigger_conditions` — inspected on the 2026-08-10 corpus: all three conditions
  naming a future year cite a *scheduled external event* as evidence (Brisbane 2032 having
  been awarded in 2021; Singapore's 2061 raw-water agreement), never a year a machine
  arrives. The `window` block is the narrower, correct field.

**Current yield (2026-08-10 corpus): 5 emergence records, all legacy `sealed` predictions,
years 2030–2040, none chained; 0 from briefs; 0 terminations.** Enriching it is a WS3/WS5
job, not an exporter job: seal `emergence` and `termination` entries in the shapes above.
The UI renders what exists and says so — the exporter has been run against a 65-seal
synthetic registry in both shapes and the layers come out clean.

## The line that separates record from claim
Everything in `emergence.json` and `terminations.json` is a claim, and the UI is obliged to
draw all of it in the dashed, hollow grammar it reserves for predictions — never the solid
bar, never the greyed-out styling that means *spent*. A machine that read as dead because
someone predicted its death would be the map lying in its own voice.

## UI obligations (for the exporter's awareness only)
The UI must load these ten with `fetch('./data/<name>.json')`, degrade gracefully per missing
file ("layer unavailable — not exported yet"), and never require any other data source. Two
committed fixtures stand in before an export lands:

- `?fixture=1` → `site/atlas/fixture/*.json` — the frozen 14-card set every check written
  before 2026-08-11 is asserted against. Deliberately unchanged.
- `?fixture=deep` → `site/atlas/fixture/deep/*.json` — 30 cards, 45 candidates across five
  domains and three bands, 20 predicted ends across all four modes, and formation chains
  three candidates deep. Generated by running a synthetic registry through this exporter's
  own `build_emergence` / `build_terminations`, so it cannot drift from this document.
