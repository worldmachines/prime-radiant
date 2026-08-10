# Atlas Phase A — data contract (2026-08-08)

The interface between the Atlas exporter (`scripts/export_atlas.py`, reads the corpus DuckDB)
and the Atlas UI (`site/atlas/`, static, reads these files). Both sides build to THIS document;
neither imports the other. Plan: `PLAN_TRUNK_AND_HEADS.md` §9 (phase A), §15.5 (topography),
§17 (disclosure idiom).

All files live at `site/atlas/data/` and are committed (CF Pages serves them statically).
JSON, UTF-8, no NaN/Infinity (use null). Keep total payload lean: strings truncated as noted,
no full card payloads — the Atlas is a map, not a browser.

## meta.json
```json
{"generated": "2026-08-08", "corpus_cards": 255, "year_min": 1200, "year_max": 2400,
 "manifest_hash": "…|null", "counts": {"machines": 0, "couplings": 0, "tensions": 0,
 "movers": 0, "series": 0, "briefs": 0, "ledger": 0, "emergence": 0,
 "emergence_sealed": 0, "emergence_brief": 0}}
```
`year_max` is `max(data, generated_year + 100)` — plan §18.3, the map always reaches a
century past its own generation date. Emergence years count as data for this bound.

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

## emergence.json — predicted emergence (added 2026-08-10)
The only layer that can put a *new* machine in the future region. No card starts after the
generation year — a Machine Card documents a machine that exists — so without this file a
reader walking past `now` sees machines persist and never sees one arrive.

```json
[{"id": "emg:…", "label": "…", "year": 2040,
  "provenance": "sealed|brief", "status": "published|vaulted|unsealed",
  "kind": "prediction|prophecy|brief", "shape": "dated|conditional|null",
  "target": "machine:…|null", "claim": "≤200 chars", "trigger": "≤240 chars|null",
  "triggers": ["≤240 chars", … ≤6], "armed": 0.62, "prob": 0.55,
  "cards": ["machine:…", … ≤8], "tensions": ["tn:…", … ≤8],
  "source": "registry:<entry_id>|brief:<brief_id>", "derived": "horizon_year|window.<field>"}]
```

`year` is the year the candidate is claimed to arrive — **never inferred, only read**.
`derived` records which field it was read from, so a reader can audit it. `armed` is the
§15.2 armed fraction (`null` where the source records none — it is not 0). `target` is the
machine id the claim names, when it names one; the corpus usually has no card for it yet,
which is the point. Sorted by `(year, id)`.

Two sources, and only two:

- **`sealed`** — `data/ledger/registry.jsonl`. A `dated` shape yields `horizon_year`. A
  `conditional` shape (the §15.2 default) yields a year only when its `sidecar.window`
  names one explicitly (`year`/`opening_year`/`horizon_year`/`opens_by`, or a
  forward-looking year in `opening_signal`/`closing_condition`).
- **`brief`** — ledger `briefs` rows whose §15.1 `window` block names a forward-looking
  year in prose ("by 2034", "before 2040") later than the generation year.

Explicitly **not** sources, both by decision rather than omission:

- `briefs.horizon_options` — a *menu* of era-appropriate horizons (MM 25/60/150y, DM
  10/30/75y, LM 5/15/40y), i.e. a choice WS3 has not made. Turning a menu into a date
  would invent the one number this file exists to report honestly.
- `briefs.trigger_conditions` — inspected on the 2026-08-10 corpus: all three conditions
  naming a future year cite a *scheduled external event* as evidence (Brisbane 2032 having
  been awarded in 2021; Singapore's 2061 raw-water agreement), never a year a machine
  arrives. The `window` block is the narrower, correct field.

**Current yield (2026-08-10 corpus): 5 records, all `sealed`, years 2030–2040; 0 from
briefs.** Enriching it is a WS3/WS5 job, not an exporter job: seal conditional prophecies
with window years, or give briefs a dated window. The UI renders what exists and says so.

## UI obligations (for the exporter's awareness only)
The UI must load these nine with `fetch('./data/<name>.json')`, degrade gracefully per missing
file ("layer unavailable — not exported yet"), and never require any other data source. A
`?fixture=1` query param loads `site/atlas/fixture/*.json` (tiny hand-made dataset shipped by
the UI) so the page is verifiable before the real export lands.
