#!/usr/bin/env python
"""Read-only corpus audit of every state-variable occurrence.

Usage: uv run python scripts/audit_state_variables.py [--cards DIR] [--out DIR]

Evidence generator for ``docs/DATA_DICTIONARY.md`` (WS-P5, plan
``docs/PLAN_PROVENANCE_AND_GRAPH.md`` §3). It never writes to a card and never
imports the Pydantic ``Machine`` model, so it sees the *raw* YAML names before the
``StateVariable._alias_and_validate_name`` rewrite in ``schema.py`` maps atlas
shorthand (``cadastral`` -> ``cadastral_coverage``) onto registry names. Both the
raw and the rewritten name are recorded, so silent alias traffic is visible.

Where a registry name can occur (all are scanned):

  card_sv         card-level ``state_variables[]`` entries
  snapshot_sv     ``phase_snapshots[].state_variables[]`` entries
  card_field      top-level Machine fields that share a registry name
                  (``delanda_territorialization``, ``opp_strength``, ``regime``,
                  ``machine_lifespan``, the Sassen Place fields, ...)
  snapshot_field  MachineSnapshot fields that share a registry name (``regime``,
                  ``class_agency_delta``, ``pace_layer_mismatch_stress``,
                  ``regime_fragility_counter``)
  scaling_state   ``scaling_state.eci`` / ``product_diversity`` / ``density_frontier``
  throughput      ``energy_rate_density`` on an input/output Throughput

Outputs (deterministic; committed under ``data/02_intermediate/state_variable_audit/``):

  occurrences.csv        one row per occurrence
  summary.json           per-variable statistics, scale classes, extremes, flags
  summary.csv            the same, flattened, one row per variable
  non_registry_names.json raw names that are not registry names (alias traffic +
                          anything the validator would reject)
  README.md              column key + regeneration command

Scale classes are mechanical: ``unit_interval`` for 0 <= v <= 1, ``gt_1_le_100``,
``gt_100``, ``negative``. A variable is flagged ``mixed_scale`` when its numeric
values fall into more than one class, and ``mixed_range`` when more than one
distinct ``normalization_range`` is declared for it. Interpretation belongs to the
dictionary, not to this script.
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import statistics
import sys
from collections import Counter, defaultdict
from typing import Any

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from prime_radiant.schema import (  # noqa: E402
    CANONICAL_STATE_VARIABLE_NAMES,
    STATE_VAR_ALIAS_MAP,
)

DEFAULT_CARDS = "data/01_raw/cards"
DEFAULT_OUT = "data/02_intermediate/state_variable_audit"

# Machine fields that reuse a registry name (schema.py §3.11, §7, and the
# card-level regime / lifespan / gravitational_weight).
CARD_FIELDS: tuple[str, ...] = (
    "regime",
    "machine_lifespan",
    "gravitational_weight",
    "delanda_territorialization",
    "delanda_coding",
    "black_box_depth",
    "purification_index",
    "double_click_error",
    "opp_strength",
    "proletarianization_risk",
    "local_time_rate",
    "command_function_density",
    "headquarters_count",
    "business_services_share",
    "financial_services_share",
    "network_centrality",
    "labour_polarization_index",
    "aps_export_orientation",
    "expulsion_index_city",
)
SNAPSHOT_FIELDS: tuple[str, ...] = (
    "regime",
    "class_agency_delta",
    "pace_layer_mismatch_stress",
    "regime_fragility_counter",
)
# ScalingState (schema.py §9.7) fields that reuse a registry name.
SCALING_FIELDS: tuple[str, ...] = ("eci", "product_diversity", "density_frontier")

OCCURRENCE_COLUMNS: tuple[str, ...] = (
    "card_id",
    "location",
    "snapshot_id",
    "era",
    "phase",
    "year_from",
    "year_to",
    "raw_name",
    "name",
    "in_registry",
    "value",
    "value_type",
    "numeric_value",
    "unit",
    "range_lo",
    "range_hi",
    "time_window",
    "pearl_rung",
    "canon_flag",
    "confidence",
    "context",
)


def _num(value: Any) -> float | None:
    """Numeric view of a value: bool -> 0/1, int/float as-is, else None."""
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _scale_class(v: float) -> str:
    if v < 0:
        return "negative"
    if v <= 1.0:
        return "unit_interval"
    if v <= 100.0:
        return "gt_1_le_100"
    return "gt_100"


def _unit_is_prose(unit: str) -> bool:
    """True when a ``unit`` string is a sentence, not a unit (authors use it as a note)."""
    return len(unit) > 40 or " -- " in unit or ": " in unit or ";" in unit


def _short(value: Any) -> str:
    s = json.dumps(value, sort_keys=True, default=str) if isinstance(value, (dict, list)) else str(value)
    return s if len(s) <= 120 else s[:117] + "..."


def _context(sv: dict[str, Any]) -> str:
    """Surrounding text an author left: note-like keys, else first source."""
    for key in ("note", "notes", "rationale", "comment", "description"):
        if isinstance(sv.get(key), str):
            return sv[key][:160]
    srcs = sv.get("sources") or []
    if srcs and isinstance(srcs[0], dict):
        s = srcs[0]
        bits = [str(s.get(k)) for k in ("author", "work", "year") if s.get(k) is not None]
        return " | ".join(bits)[:160]
    return ""


def _row(
    *,
    card_id: str,
    location: str,
    raw_name: str,
    value: Any,
    snapshot: dict[str, Any] | None = None,
    sv: dict[str, Any] | None = None,
    context: str = "",
) -> dict[str, Any]:
    name = STATE_VAR_ALIAS_MAP.get(raw_name, raw_name)
    rng = (sv or {}).get("normalization_range")
    lo = hi = None
    if isinstance(rng, (list, tuple)) and len(rng) == 2:
        lo, hi = rng[0], rng[1]
    yr = (snapshot or {}).get("year_range")
    year_from = year_to = None
    if isinstance(yr, (list, tuple)) and len(yr) == 2:
        year_from, year_to = yr
    return {
        "card_id": card_id,
        "location": location,
        "snapshot_id": (snapshot or {}).get("id"),
        "era": (snapshot or {}).get("era"),
        "phase": (snapshot or {}).get("phase"),
        "year_from": year_from,
        "year_to": year_to,
        "raw_name": raw_name,
        "name": name,
        "in_registry": name in CANONICAL_STATE_VARIABLE_NAMES,
        "value": _short(value),
        "value_type": type(value).__name__,
        "numeric_value": _num(value),
        "unit": (sv or {}).get("unit"),
        "range_lo": lo,
        "range_hi": hi,
        "time_window": (sv or {}).get("time_window"),
        "pearl_rung": (sv or {}).get("pearl_rung"),
        "canon_flag": (sv or {}).get("canon_flag"),
        "confidence": (sv or {}).get("confidence"),
        "context": context or ((_context(sv)) if sv else ""),
    }


def collect_occurrences(cards_dir: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted(glob.glob(os.path.join(cards_dir, "*.yaml"))):
        with open(path, encoding="utf-8") as fh:
            card = yaml.safe_load(fh)
        if not isinstance(card, dict):
            continue
        card_id = str(card.get("id") or os.path.basename(path))

        for sv in card.get("state_variables") or []:
            if isinstance(sv, dict) and isinstance(sv.get("name"), str):
                rows.append(_row(card_id=card_id, location="card_sv", raw_name=sv["name"], value=sv.get("value"), sv=sv))

        for snap in card.get("phase_snapshots") or []:
            if not isinstance(snap, dict):
                continue
            for sv in snap.get("state_variables") or []:
                if isinstance(sv, dict) and isinstance(sv.get("name"), str):
                    rows.append(
                        _row(card_id=card_id, location="snapshot_sv", raw_name=sv["name"], value=sv.get("value"), snapshot=snap, sv=sv)
                    )
            for field in SNAPSHOT_FIELDS:
                if snap.get(field) is not None:
                    rows.append(
                        _row(
                            card_id=card_id,
                            location="snapshot_field",
                            raw_name=field,
                            value=snap[field],
                            snapshot=snap,
                            context=f"MachineSnapshot.{field}",
                        )
                    )

        for field in CARD_FIELDS:
            if card.get(field) is not None:
                rows.append(_row(card_id=card_id, location="card_field", raw_name=field, value=card[field], context=f"Machine.{field}"))

        scaling = card.get("scaling_state")
        if isinstance(scaling, dict):
            for field in SCALING_FIELDS:
                if scaling.get(field) is not None:
                    rows.append(
                        _row(
                            card_id=card_id,
                            location="scaling_state",
                            raw_name=field,
                            value=scaling[field],
                            context=f"Machine.scaling_state.{field} (era={scaling.get('scaling_era')}, proxy={scaling.get('pre_1962_proxy')})",
                        )
                    )

        for side in ("inputs", "outputs"):
            for tp in card.get(side) or []:
                if isinstance(tp, dict) and tp.get("energy_rate_density") is not None:
                    rows.append(
                        _row(
                            card_id=card_id,
                            location="throughput",
                            raw_name="energy_rate_density",
                            value=tp["energy_rate_density"],
                            context=f"{side}[{tp.get('name')}] unit={tp.get('unit')}",
                        )
                    )
    return rows


def _extremes(rows: list[dict[str, Any]], key: str, n: int, reverse: bool) -> list[dict[str, Any]]:
    numeric = [r for r in rows if r["numeric_value"] is not None]
    numeric.sort(key=lambda r: (r["numeric_value"], r["card_id"], r["location"], str(r["snapshot_id"])), reverse=reverse)
    out = []
    for r in numeric[:n]:
        out.append(
            {
                "card_id": r["card_id"],
                "location": r["location"],
                "snapshot_id": r["snapshot_id"],
                "value": r["numeric_value"],
                "unit": r["unit"],
                "range": [r["range_lo"], r["range_hi"]] if r["range_lo"] is not None else None,
            }
        )
    return out


def summarise(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_name[r["name"]].append(r)

    summary: dict[str, dict[str, Any]] = {}
    for name in sorted(CANONICAL_STATE_VARIABLE_NAMES | set(by_name)):
        occ = by_name.get(name, [])
        sv_occ = [r for r in occ if r["location"] in ("card_sv", "snapshot_sv")]
        nums = [r["numeric_value"] for r in sv_occ if r["numeric_value"] is not None]
        scale_classes = Counter(_scale_class(v) for v in nums)
        units = Counter(str(r["unit"]) for r in sv_occ if r["unit"] is not None)
        ranges = Counter(f"[{r['range_lo']}, {r['range_hi']}]" for r in sv_occ if r["range_lo"] is not None)
        value_types = Counter(r["value_type"] for r in sv_occ)
        locations = Counter(r["location"] for r in occ)
        raw_names = Counter(r["raw_name"] for r in occ if r["raw_name"] != name)
        str_values = Counter(r["value"] for r in sv_occ if r["value_type"] == "str")
        flags: list[str] = []
        if len(scale_classes) > 1:
            flags.append("mixed_scale")
        if len(ranges) > 1:
            flags.append("mixed_range")
        short_units = Counter(u for u in units.elements() if not _unit_is_prose(u))
        prose_units = sum(c for u, c in units.items() if _unit_is_prose(u))
        if len(short_units) > 1:
            flags.append("mixed_unit")
        if prose_units:
            flags.append("unit_is_prose")
        if sv_occ and len(units) == 0:
            flags.append("no_unit_ever")
        if len(value_types) > 1:
            flags.append("mixed_value_type")
        if name not in CANONICAL_STATE_VARIABLE_NAMES:
            flags.append("not_in_registry")
        if raw_names:
            flags.append("alias_traffic")
        if not occ:
            flags.append("unused")

        summary[name] = {
            "in_registry": name in CANONICAL_STATE_VARIABLE_NAMES,
            "count_total": len(occ),
            "count_by_location": dict(sorted(locations.items())),
            "count_state_variable_entries": len(sv_occ),
            "cards": len({r["card_id"] for r in occ}),
            "cards_as_state_variable": len({r["card_id"] for r in sv_occ}),
            "numeric_n": len(nums),
            "min": min(nums) if nums else None,
            "max": max(nums) if nums else None,
            "mean": round(statistics.fmean(nums), 6) if nums else None,
            "median": statistics.median(nums) if nums else None,
            "scale_classes": dict(sorted(scale_classes.items())),
            "value_types": dict(sorted(value_types.items())),
            "units": dict(sorted(short_units.items())),
            "units_prose_count": prose_units,
            "normalization_ranges": dict(sorted(ranges.items())),
            "string_values": dict(sorted(str_values.items())) if str_values else {},
            "raw_name_aliases": dict(sorted(raw_names.items())),
            "extremes_low": _extremes(sv_occ, "numeric_value", 3, reverse=False),
            "extremes_high": _extremes(sv_occ, "numeric_value", 3, reverse=True),
            "flags": flags,
        }
    return summary


def write_outputs(rows: list[dict[str, Any]], summary: dict[str, dict[str, Any]], out_dir: str, cards_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(out_dir, "occurrences.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=OCCURRENCE_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in OCCURRENCE_COLUMNS})

    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
        fh.write("\n")

    flat_cols = (
        "name",
        "in_registry",
        "count_total",
        "count_state_variable_entries",
        "cards",
        "numeric_n",
        "min",
        "max",
        "mean",
        "median",
        "scale_classes",
        "value_types",
        "units",
        "normalization_ranges",
        "raw_name_aliases",
        "flags",
    )
    with open(os.path.join(out_dir, "summary.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(flat_cols)
        for name, s in summary.items():
            w.writerow(
                [
                    name,
                    s["in_registry"],
                    s["count_total"],
                    s["count_state_variable_entries"],
                    s["cards"],
                    s["numeric_n"],
                    s["min"],
                    s["max"],
                    s["mean"],
                    s["median"],
                    json.dumps(s["scale_classes"], sort_keys=True),
                    json.dumps(s["value_types"], sort_keys=True),
                    json.dumps(s["units"], sort_keys=True),
                    json.dumps(s["normalization_ranges"], sort_keys=True),
                    json.dumps(s["raw_name_aliases"], sort_keys=True),
                    ";".join(s["flags"]),
                ]
            )

    non_registry: dict[str, Any] = {
        "alias_rewritten": sorted(
            {
                json.dumps({"raw_name": r["raw_name"], "name": r["name"], "card_id": r["card_id"]}, sort_keys=True)
                for r in rows
                if r["raw_name"] != r["name"]
            }
        ),
        "not_in_registry": sorted(
            {
                json.dumps({"raw_name": r["raw_name"], "card_id": r["card_id"], "location": r["location"]}, sort_keys=True)
                for r in rows
                if not r["in_registry"]
            }
        ),
        "registry_size": len(CANONICAL_STATE_VARIABLE_NAMES),
        "registry_names_unused_as_state_variable": sorted(
            n for n, s in summary.items() if s["in_registry"] and s["count_state_variable_entries"] == 0
        ),
        "registry_names_unused_anywhere": sorted(n for n, s in summary.items() if s["in_registry"] and s["count_total"] == 0),
    }
    non_registry["alias_rewritten"] = [json.loads(x) for x in non_registry["alias_rewritten"]]
    non_registry["not_in_registry"] = [json.loads(x) for x in non_registry["not_in_registry"]]
    with open(os.path.join(out_dir, "non_registry_names.json"), "w", encoding="utf-8") as fh:
        json.dump(non_registry, fh, indent=2, sort_keys=True)
        fh.write("\n")

    n_cards = len(glob.glob(os.path.join(cards_dir, "*.yaml")))
    flagged = {n: s["flags"] for n, s in summary.items() if s["flags"]}
    readme = f"""# State-variable audit

Generated by `uv run python scripts/audit_state_variables.py` over {n_cards} cards in
`{cards_dir}`. Read-only evidence for `docs/DATA_DICTIONARY.md` (WS-P5). Regenerate after any
card change; the output is deterministic for a given corpus.

Registry size: {len(CANONICAL_STATE_VARIABLE_NAMES)} names (`CANONICAL_STATE_VARIABLE_NAMES`).
Occurrences: {len(rows)} ({sum(1 for r in rows if r['location'] in ('card_sv', 'snapshot_sv'))} as
`state_variables[]` entries, the rest as same-named Machine / MachineSnapshot / Throughput fields).

## Files

- `occurrences.csv` — one row per occurrence. Columns: `card_id`, `location`
  (`card_sv` | `snapshot_sv` | `card_field` | `snapshot_field` | `scaling_state` | `throughput`), `snapshot_id`,
  `era`, `phase`, `year_from`, `year_to`, `raw_name` (as written in YAML), `name` (after the
  alias rewrite in `schema.py`), `in_registry`, `value` (repr, truncated at 120 chars),
  `value_type`, `numeric_value` (bool -> 0/1; non-numeric blank), `unit`, `range_lo`, `range_hi`
  (declared `normalization_range`), `time_window`, `pearl_rung`, `canon_flag`, `confidence`,
  `context` (author note if any, else first source).
- `summary.json` / `summary.csv` — per variable: counts by location, numeric min/max/mean/median
  over `state_variables[]` entries only, mechanical scale classes (`unit_interval` 0..1,
  `gt_1_le_100`, `gt_100`, `negative`), distinct short units (`units`) and the number of
  occurrences whose `unit` is prose rather than a unit (`units_prose_count`), distinct declared ranges, value types,
  string values, alias traffic, the three lowest and highest occurrences, and flags.
- `non_registry_names.json` — raw names rewritten by the alias map, raw names outside the
  registry, and registry names never used.

## Flags

`mixed_scale` values in more than one scale class · `mixed_range` more than one declared
`normalization_range` · `mixed_unit` more than one short unit string · `unit_is_prose` at least one
occurrence uses `unit` as a free-text note (> 40 chars or sentence punctuation) · `no_unit_ever` no occurrence
declares a unit · `mixed_value_type` · `alias_traffic` reached the registry name via the alias map
· `not_in_registry` · `unused`.

Flagged variables ({len(flagged)}):

"""
    for n, f in sorted(flagged.items()):
        readme += f"- `{n}`: {', '.join(f)}\n"
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cards", default=DEFAULT_CARDS)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args(argv)

    rows = collect_occurrences(args.cards)
    summary = summarise(rows)
    write_outputs(rows, summary, args.out, args.cards)

    n_sv = sum(1 for r in rows if r["location"] in ("card_sv", "snapshot_sv"))
    print(f"registry: {len(CANONICAL_STATE_VARIABLE_NAMES)} names")
    print(f"occurrences: {len(rows)} total, {n_sv} as state_variables[] entries")
    print(f"non-registry raw names: {sum(1 for r in rows if not r['in_registry'])}")
    print(f"alias-rewritten occurrences: {sum(1 for r in rows if r['raw_name'] != r['name'])}")
    for name, s in summary.items():
        if s["flags"]:
            print(f"  {name}: {', '.join(s['flags'])}")
    print(f"wrote {args.out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
