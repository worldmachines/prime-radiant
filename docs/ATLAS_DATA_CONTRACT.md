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
 "movers": 0, "series": 0, "briefs": 0, "ledger": 0}}
```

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

## UI obligations (for the exporter's awareness only)
The UI must load these with `fetch('./data/<name>.json')`, degrade gracefully per missing
file ("layer unavailable — not exported yet"), and never require any other data source. A
`?fixture=1` query param loads `site/atlas/fixture/*.json` (tiny hand-made dataset shipped by
the UI) so the page is verifiable before the real export lands.
