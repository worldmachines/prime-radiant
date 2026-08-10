"""Atlas Phase A data exporter — DuckDB corpus → static JSON for the Atlas UI.

Implements the exporter side of ``docs/ATLAS_DATA_CONTRACT.md`` (binding
interface; read it before touching this file). The UI (``site/atlas/``) is
built by a separate agent against the same contract — neither side imports
the other.

Sources, all read-only:

* the corpus DuckDB (``cards``, ``snapshots`` tables — always present; the
  ``prime_movers`` / ``tensions`` / ``briefs`` ledger tables — present only
  after ``uv run kedro run --pipeline=ledger`` has run at least once);
* ``data/ledger/registry.jsonl`` (sealed Divergence Ledger entries; absent
  before WS3's first seal).

CLI:    uv run python scripts/export_atlas.py [--db PATH] [--out DIR]
Import: from scripts.export_atlas import export_atlas

Determinism (plan invariant, restated in the contract): identical DB +
registry in -> byte-identical JSON out. Every array is explicitly sorted
before serialization (DB row order is not a guarantee); every object is
written with ``sort_keys=True``; floats are NaN/Infinity-sanitized to
``null`` before ``json.dump(..., allow_nan=False)`` so a bad value fails
loudly instead of emitting non-standard JSON. The one intentionally
wall-clock field is ``meta.json["generated"]`` (a UTC date stamp, day
granularity) — every other byte is a pure function of the DB + registry
content.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

from prime_radiant.trunk.digest import (
    build_corpus_digest,
    corpus_manifest_hash,
    one_line_function,
)

DEFAULT_DB_PATH = "data/08_reporting/prime_radiant.duckdb"
DEFAULT_OUT_DIR = "site/atlas/data"
DEFAULT_REGISTRY_PATH = "data/ledger/registry.jsonl"

MAX_LINE_CHARS = 140
MAX_TENSION_TEXT_CHARS = 240
MAX_TENSION_CLAIM_IN_BRIEF_CHARS = 160
MAX_LEDGER_TEXT_CHARS = 200
DEFAULT_GRAVITATIONAL_WEIGHT = 0.3

MAX_EMERGENCE_CLAIM_CHARS = 200
MAX_EMERGENCE_TRIGGER_CHARS = 240
MAX_EMERGENCE_TRIGGERS = 6
MAX_EMERGENCE_CARDS = 8
MAX_EMERGENCE_TENSIONS = 8
MAX_EMERGENCE_FORMED_ON = 8
MAX_DISCRIMINATOR_CHARS = 240
MAX_SUCCESSOR_CHARS = 160

# The Atlas is a prophecy instrument: the map reaches this far past its own
# generation date whatever the data says, so a deep-future claim has somewhere
# to land and the walk has somewhere to go. Raised from 100 (2026-08-11) when
# the ledger began sealing candidates out to the 2500s.
FUTURE_HORIZON_YEARS = 500

# Registry `kind`s. The first two are Divergence Ledger entries and belong on
# the axis rail as horizon pins; the last two are map claims — an arrival and a
# death — and belong in their own layers, not among the pins.
LEDGER_KINDS = ("prediction", "prophecy")
EMERGENCE_KIND = "emergence"
TERMINATION_KIND = "termination"

EMERGENCE_DOMAINS = ("tech", "politics", "economy", "ecology", "culture")
TERMINATION_MODES = ("sublimation", "zombie", "succession", "rupture")

_LEDGER_TABLES = ("prime_movers", "tensions", "briefs")


# --------------------------------------------------------------------------- #
# Small coercion helpers (mirrors the coercion style used throughout
# prime_radiant.ledger / prime_radiant.trunk.digest — no surprises here)
# --------------------------------------------------------------------------- #


def _enum_value(v: Any) -> Any:
    """Unwrap a StrEnum-ish value. DB JSON payloads are already plain
    strings, but this stays defensive/consistent with the rest of the
    codebase (e.g. ``prime_radiant.trunk.digest._enum_value``)."""
    if v is None:
        return None
    return v.value if hasattr(v, "value") else v


def _to_int(v: Any) -> int | None:
    if v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _to_float(v: Any) -> float | None:
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _truncate(text: Any, max_chars: int) -> str | None:
    if text is None:
        return None
    s = str(text)
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 1].rstrip() + "…"


def _clean(obj: Any) -> Any:
    """Recursively replace NaN/Infinity floats with ``None`` (JSON has no
    such literals; the contract requires ``null`` instead)."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def _load_json_col(value: Any) -> Any:
    """DuckDB JSON columns come back as raw JSON text via this codebase's
    duckdb client version (see ``prime_radiant.ledger.duckdb_io.LedgerTableDataset._load``,
    which does the same ``json.loads`` on a string). Handle both that and an
    already-materialized dict defensively."""
    if isinstance(value, str) and value:
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return value


# --------------------------------------------------------------------------- #
# DuckDB access                                                               #
# --------------------------------------------------------------------------- #


def _table_exists(conn: "duckdb.DuckDBPyConnection", name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM information_schema.tables WHERE table_name = ? LIMIT 1",
        [name],
    ).fetchone()
    return row is not None


def load_cards(conn: "duckdb.DuckDBPyConnection") -> list[dict[str, Any]]:
    """One dict per on-disk card: the full card JSON, keyed by its DB ``id``.

    The ``cards`` table is the ingest pipeline's canonical one-row-per-card
    table (``prime_radiant.pipelines.ingest_cards.nodes.extract_card_rows``);
    unlike the ``nodes`` table's ``kind='card'`` rows it never contains
    synthetic stub rows for unresolved forward references, so membership in
    this list is exactly "on-disk card" — the set the contract's STUB-drop
    rule needs.
    """
    rows = conn.execute("SELECT id, payload FROM cards").fetchall()
    cards: list[dict[str, Any]] = []
    for db_id, payload in rows:
        body = _load_json_col(payload)
        if not isinstance(body, dict):
            body = {}
        body = dict(body)
        body["id"] = db_id  # DB row id wins over whatever the payload carries
        cards.append(body)
    return cards


def load_snapshots(conn: "duckdb.DuckDBPyConnection") -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT card_id, era, phase, year_from, year_to, state FROM snapshots"
    ).fetchall()
    out: list[dict[str, Any]] = []
    for card_id, era, phase, year_from, year_to, state in rows:
        state_dict = _load_json_col(state)
        out.append(
            {
                "card_id": card_id,
                "era": era,
                "phase": phase,
                "year_from": year_from,
                "year_to": year_to,
                "state": state_dict if isinstance(state_dict, dict) else {},
            }
        )
    return out


def load_ledger_table(conn: "duckdb.DuckDBPyConnection", table: str) -> list[dict[str, Any]]:
    """Rows of a WS1 ledger table, JSON columns parsed. ``[]`` if the table
    doesn't exist yet (the ``ledger`` Kedro pipeline hasn't run on this DB)."""
    if not _table_exists(conn, table):
        return []
    from prime_radiant.ledger.duckdb_io import LEDGER_JSON_COLS

    cols_rows = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    cols = [r[1] for r in cols_rows]
    json_cols = LEDGER_JSON_COLS.get(table, set())
    rows = conn.execute(f'SELECT * FROM "{table}"').fetchall()
    out: list[dict[str, Any]] = []
    for row in rows:
        d = dict(zip(cols, row))
        for jc in json_cols:
            d[jc] = _load_json_col(d.get(jc))
        out.append(d)
    return out


def load_registry(registry_path: Path) -> list[dict[str, Any]]:
    """Sealed Divergence Ledger entries from ``data/ledger/registry.jsonl``.

    ``[]`` if the file doesn't exist (WS3 hasn't sealed anything against this
    corpus checkout yet) — matches the contract's "absent registry.jsonl"
    clause. A line that fails to parse is skipped rather than crashing the
    export; malformed hash-chain entries are WS3's problem to surface, not
    this exporter's to choke on.
    """
    if not registry_path.exists():
        return []
    entries: list[dict[str, Any]] = []
    for line in registry_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            entries.append(record)
    return entries


# --------------------------------------------------------------------------- #
# machines.json                                                               #
# --------------------------------------------------------------------------- #


def build_machines(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for card in cards:
        card_id = card.get("id")
        if not card_id:
            continue
        weight = _to_float(card.get("gravitational_weight"))
        out.append(
            {
                "id": card_id,
                "name": card.get("name"),
                "era": _enum_value(card.get("parent_machine")),
                "phase": _enum_value(card.get("phase_in_parent")),
                "t0": _to_int(card.get("t_active_start")),
                "t1": _to_int(card.get("t_active_end")),
                "emerge": _to_int(card.get("t_emerge")),
                "pace_layer": _enum_value(card.get("pace_layer")),
                "motor": _enum_value(card.get("motor")),
                "weight": weight if weight is not None else DEFAULT_GRAVITATIONAL_WEIGHT,
                "place": bool(card.get("is_place", False)),
                "geo": _enum_value(card.get("wallerstein_position_geographic")),
                "type": _enum_value(card.get("machine_type")),
                "line": one_line_function(card, max_chars=MAX_LINE_CHARS),
            }
        )
    out.sort(key=lambda m: m["id"])
    return out


# --------------------------------------------------------------------------- #
# couplings.json                                                              #
# --------------------------------------------------------------------------- #


def build_couplings(
    cards: list[dict[str, Any]], known_ids: set[str]
) -> tuple[list[dict[str, Any]], int]:
    """Returns ``(rows, dropped_count)``."""
    rows: list[dict[str, Any]] = []
    dropped = 0
    for card in cards:
        src = card.get("id")
        if not src:
            continue
        for key, xera in (("couplings", False), ("cross_era_couplings", True)):
            for entry in card.get(key) or []:
                if not isinstance(entry, dict):
                    continue
                dst = entry.get("target_id")
                if not dst:
                    continue
                if dst not in known_ids:
                    dropped += 1
                    continue
                window = entry.get("temporal_window")
                t0 = t1 = None
                if isinstance(window, (list, tuple)):
                    if len(window) >= 1:
                        t0 = _to_int(window[0])
                    if len(window) >= 2:
                        t1 = _to_int(window[1])
                rows.append(
                    {
                        "src": src,
                        "dst": dst,
                        "kind": _enum_value(entry.get("kind")),
                        "xera": xera,
                        "strength": _to_float(entry.get("strength")),
                        "t0": t0,
                        "t1": t1,
                    }
                )
    rows.sort(
        key=lambda c: (
            c["src"],
            c["dst"],
            c["kind"] or "",
            c["t0"] if c["t0"] is not None else -(10**9),
            c["t1"] if c["t1"] is not None else -(10**9),
        )
    )
    return rows, dropped


# --------------------------------------------------------------------------- #
# tensions.json                                                               #
# --------------------------------------------------------------------------- #


def build_tensions_export(tension_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """From the ledger ``tensions`` table — already the output of
    ``prime_radiant.ledger.tensions.build_tensions`` (parser reused via its
    result, not re-run here; the ledger pipeline is the parser's one caller
    of record so this is the single source of truth for parsed tensions)."""
    out: list[dict[str, Any]] = []
    for row in tension_rows:
        machines = row.get("machines") or []
        counterparty = machines[1] if len(machines) >= 2 else None
        out.append(
            {
                "_id": row.get("id") or "",  # sort key only, stripped below
                "card": row.get("source_card"),
                "counterparty": counterparty,
                "kind": row.get("kind"),
                "phase": row.get("phase"),
                "claim": _truncate(row.get("claim"), MAX_TENSION_TEXT_CHARS),
                "signal": _truncate(row.get("rupture_signal"), MAX_TENSION_TEXT_CHARS),
            }
        )
    out.sort(key=lambda t: t["_id"])
    for row in out:
        del row["_id"]
    return out


# --------------------------------------------------------------------------- #
# movers.json                                                                 #
# --------------------------------------------------------------------------- #


def build_movers(prime_mover_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for row in prime_mover_rows:
        out.append(
            {
                "var": row.get("var"),
                "cls": row.get("trajectory_class"),
                "integrable": bool(row.get("integrable")),
                "machines": sorted(row.get("machine_ids") or []),
                "conf": _to_float(row.get("confidence")),
            }
        )
    out.sort(key=lambda m: (m["var"] or "", m["cls"] or ""))
    return out


# --------------------------------------------------------------------------- #
# series.json                                                                 #
# --------------------------------------------------------------------------- #


def build_series(snapshots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Topography raw material: per-(machine, variable) snapshot trajectories.

    Reuses ``prime_radiant.ledger.prime_movers.extract_series`` for point
    extraction/dedup/sort (same canonical-registry restriction the movers
    pipeline applies, so series.json's variable set lines up with
    movers.json's) rather than re-implementing snapshot walking here.
    """
    from prime_radiant.ledger.prime_movers import extract_series

    series = extract_series(snapshots, restrict_to_registry=True)
    out: list[dict[str, Any]] = []
    for (machine_id, var), points in series.items():
        if len(points) < 2:
            continue
        rendered: list[list[Any]] = []
        for p in points:
            norm: float | None = None
            if p.normalization_range is not None:
                lo, hi = p.normalization_range
                if hi > lo:
                    norm = max(0.0, min(1.0, (p.value - lo) / (hi - lo)))
            rendered.append([round(p.year), p.value, norm])
        out.append({"var": var, "machine": machine_id, "points": rendered})
    out.sort(key=lambda s: (s["var"], s["machine"]))
    return out


# --------------------------------------------------------------------------- #
# briefs.json                                                                 #
# --------------------------------------------------------------------------- #


def build_briefs_export(
    brief_rows: list[dict[str, Any]], tension_claim_by_id: dict[str, str]
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for row in brief_rows:
        era_phase = row.get("era_phase") or ""
        era = era_phase.split(":", 1)[0] if era_phase else None
        movers = []
        for pm_id in row.get("prime_movers") or []:
            parts = str(pm_id).split(":", 2)
            movers.append(parts[1] if len(parts) >= 2 else pm_id)
        claims = []
        for tid in row.get("tensions") or []:
            claim = tension_claim_by_id.get(tid)
            if claim:
                claims.append(_truncate(claim, MAX_TENSION_CLAIM_IN_BRIEF_CHARS))
        out.append(
            {
                "id": row.get("id"),
                "era": era,
                "question": row.get("question"),
                "movers": movers,
                "tension_claims": claims,
                "armed": _to_float(row.get("armed_fraction")) or 0.0,
                "rank": _to_int(row.get("rank")),
            }
        )
    out.sort(key=lambda b: (b["rank"] if b["rank"] is not None else 10**9, b["id"] or ""))
    return out


# --------------------------------------------------------------------------- #
# ledger.json                                                                 #
# --------------------------------------------------------------------------- #


def build_ledger_export(registry_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Divergence Ledger entries only.

    ``registry.jsonl`` also carries ``emergence`` and ``termination`` seals —
    map claims, exported to their own layers below. They are not ledger entries
    and must not become horizon pins: the axis rail holds a handful of sealed
    horizons a reader can actually click, and forty more diamonds would turn it
    into a picket fence. An entry with no recognised ``kind`` is kept, because
    the registry predates the field and every legacy row must still render.
    """
    out: list[dict[str, Any]] = []
    for entry in registry_entries:
        kind = _enum_value(entry.get("kind"))
        if kind in (EMERGENCE_KIND, TERMINATION_KIND):
            continue
        out.append(
            {
                "_seq": _to_int(entry.get("seq")) or 0,  # sort key only
                "id": entry.get("entry_id"),
                "kind": entry.get("kind"),
                "status": entry.get("status"),
                "horizon": _to_int(entry.get("horizon_year")),
                "review": entry.get("review_date"),
                "text": _truncate(entry.get("text"), MAX_LEDGER_TEXT_CHARS),
                # Phase A ships no verdict wiring (verdicts live in the
                # separate WS3 verdicts.jsonl, out of this contract's scope
                # per docs/ATLAS_DATA_CONTRACT.md's own example) — always null.
                "verdict": None,
            }
        )
    out.sort(key=lambda e: (e["_seq"], e["id"] or ""))
    for row in out:
        del row["_seq"]
    return out


# --------------------------------------------------------------------------- #
# emergence.json                                                              #
# --------------------------------------------------------------------------- #

"""Predicted emergence — the only thing that can populate the future region.

No card in the corpus starts after the generation year (every ``t_active_start``
is historical by construction: a Machine Card documents a machine that exists).
So a reader walking past ``now`` sees machines *persist* and never sees one
*arrive*. The honest source for arrivals is the Divergence Ledger, which is
where the project already commits to dated claims.

Two sources, and only two:

(a) **sealed** — entries in ``data/ledger/registry.jsonl``. A ``dated`` shape
    carries its year in ``horizon_year``. A ``conditional`` shape (the §15.2
    default) carries no year *by design*; it contributes only when its window
    block names one explicitly.
(b) **brief** — rows of the ledger ``briefs`` table whose §15.1 ``window``
    block names a forward-looking year in prose ("by 2034", "before 2040").

Deliberately NOT a source: ``briefs.horizon_options``. Those are a *menu* of
horizons the era makes available (MM 25/60/150y, DM 10/30/75y, LM 5/15/40y) —
a choice WS3 has not made. Turning a menu into a date would be inventing the
one number this file exists to report honestly.

Also deliberately not a source: ``briefs.trigger_conditions``. Inspection of
the 2026-08-10 corpus found three trigger conditions naming a future year, and
all three name a *scheduled external event* cited as evidence (Brisbane 2032
having been awarded in 2021; Singapore's 2061 raw-water agreement), never the
year a machine would arrive. The window block is the narrower, correct field.
"""

# "by 2034", "before the year 2040", "no later than 2031" — a year the text
# points forward to, not a year it merely mentions.
_FORWARD_YEAR_RE = re.compile(
    r"\b(?:by|before|until|no later than|not later than|ahead of)\s+"
    r"(?:the\s+(?:year|end\s+of)\s+)?"
    r"((?:19|20|21)\d{2})\b",
    re.IGNORECASE,
)

_BRIEF_WINDOW_FIELDS = (
    "opening_signal",
    "matched_intervention",
    "closing_condition",
    "counterfactual_discriminator",
)


def _forward_year(text: Any) -> int | None:
    if not text:
        return None
    m = _FORWARD_YEAR_RE.search(str(text))
    return int(m.group(1)) if m else None


def _sidecar_of(entry: dict[str, Any]) -> dict[str, Any]:
    sidecar = entry.get("sidecar")
    return sidecar if isinstance(sidecar, dict) else {}


def _pick(entry: dict[str, Any], *keys: str) -> Any:
    """First non-empty value among ``keys``, looked up at the top level of the
    seal and then inside its ``sidecar``.

    WS3 seals the new fields; whether a given field lands beside ``entry_id`` or
    inside ``sidecar`` is the sealer's business and has moved once already. This
    exporter reads both rather than pinning a shape it does not own.
    """
    sidecar = _sidecar_of(entry)
    for src in (entry, sidecar):
        for key in keys:
            v = src.get(key)
            if v is not None and v != "" and v != []:
                return v
    return None


def _window_of(entry: dict[str, Any]) -> dict[str, Any]:
    w = _pick(entry, "window")
    return w if isinstance(w, dict) else {}


def _one_of(value: Any, allowed: tuple[str, ...]) -> str | None:
    """A declared enum value, or ``None``. An unrecognised string is dropped
    rather than passed through: the UI draws a lane per domain and a glyph per
    mode, and inventing either from a typo would draw a claim nobody sealed."""
    v = _enum_value(value)
    if v is None:
        return None
    v = str(v).strip().lower()
    return v if v in allowed else None


def _normalize_formed_on(value: Any) -> list[str]:
    """Rewrite ``formed_on`` references into the Atlas id space.

    A seal names its parents as ``machine:<card-id>`` (a surveyed machine) or
    ``candidate:<seal-entry-id>`` (another candidate — this is what makes a
    chain). Candidates are exported as ``emg:<entry_id>``, so the second form is
    rewritten here; doing it in the UI would leave two id spaces on one map.
    """
    if not isinstance(value, (list, tuple)):
        return []
    out: list[str] = []
    for raw in value:
        if not raw:
            continue
        ref = str(raw).strip()
        if ref.startswith("candidate:"):
            ref = "emg:" + ref[len("candidate:"):]
        elif ref.startswith("emergence:"):
            ref = "emg:" + ref[len("emergence:"):]
        if ref and ref not in out:
            out.append(ref)
    return out[:MAX_EMERGENCE_FORMED_ON]


def _triggers_of(entry: dict[str, Any]) -> list[str]:
    raw = _pick(entry, "triggers", "resolution_criteria") or []
    if not isinstance(raw, (list, tuple)):
        raw = [raw]
    out: list[str] = []
    for t in raw:
        if not t:
            continue
        text = _truncate(t if isinstance(t, str) else str(t), MAX_EMERGENCE_TRIGGER_CHARS)
        if text:
            out.append(text)
    return out[:MAX_EMERGENCE_TRIGGERS]


def _sealed_emergence_year(entry: dict[str, Any]) -> tuple[int | None, str | None]:
    """``(year, how_it_was_derived)`` for one sealed registry entry."""
    horizon = _to_int(entry.get("horizon_year"))
    shape = _enum_value(entry.get("shape"))

    # A window block wins over the horizon: the 2026-08-11 emergence seal states
    # its arrival as `window.opens_by` and carries no horizon at all.
    window = _window_of(entry)
    if window:
        for key in ("opens_by", "year", "opening_year", "horizon_year"):
            y = _to_int(window.get(key))
            if y is not None:
                return y, f"window.{key}"

    if shape == "dated" and horizon is not None:
        return horizon, "horizon_year"

    if window:
        for key in ("opening_signal", "closing_condition"):
            y = _forward_year(window.get(key))
            if y is not None:
                return y, f"window.{key}"

    # A conditional entry with no window year contributes nothing — that is the
    # §15.2 shape working as designed, not a gap to paper over.
    if horizon is not None:
        return horizon, "horizon_year"
    review = str(entry.get("review_date") or "")[:4]
    if review.isdigit():
        return int(review), "review_date"
    return None, None


def _emergence_from_sealed(entry: dict[str, Any]) -> dict[str, Any] | None:
    entry_id = entry.get("entry_id")
    if not entry_id:
        return None
    year, derived = _sealed_emergence_year(entry)
    if year is None:
        return None

    sidecar = _sidecar_of(entry)
    window = _window_of(entry)
    triggers = _triggers_of(entry)
    summary = window.get("opening_signal") or (triggers[0] if triggers else None)

    closes = _to_int(window.get("closes_by"))
    # A window that shuts before it opens is a bad seal, not a zero-width claim.
    if closes is not None and closes <= year:
        closes = None

    return {
        "id": f"emg:{entry_id}",
        "label": _pick(entry, "label", "title") or entry_id,
        "year": year,
        "closes": closes,
        "domain": _one_of(_pick(entry, "domain"), EMERGENCE_DOMAINS),
        "formed_on": _normalize_formed_on(_pick(entry, "formed_on")),
        "provenance": "sealed",
        "status": entry.get("status") or "published",
        "kind": entry.get("kind"),
        "shape": _enum_value(entry.get("shape")),
        "target": _pick(entry, "target_machine_id", "target_card_id"),
        "claim": _truncate(_pick(entry, "claim", "text"), MAX_EMERGENCE_CLAIM_CHARS),
        "trigger": _truncate(summary, MAX_EMERGENCE_TRIGGER_CHARS),
        "triggers": triggers,
        "discriminator": _truncate(
            _pick(entry, "discriminator", "counterfactual_discriminator"),
            MAX_DISCRIMINATOR_CHARS,
        ),
        "armed": _to_float(_pick(entry, "armed_fraction")),
        "prob": _to_float(_pick(entry, "probability")),
        "cards": sorted({str(c) for c in (entry.get("cited_card_ids") or []) if c})[
            :MAX_EMERGENCE_CARDS
        ],
        "tensions": [],
        "atlas_view": _pick(entry, "atlas_view"),
        "source": f"registry:{entry_id}",
        "derived": derived,
    }


# --------------------------------------------------------------------------- #
# terminations.json                                                           #
# --------------------------------------------------------------------------- #

"""Predicted ends — the other half of a populated future.

``emergence.json`` puts arrivals in the prophecy zone; without this layer every
machine alive at the generation year runs open-ended to the right edge of the
map forever, which is a claim in itself and not one the corpus makes. A
``termination`` seal names a card, a window it is claimed to end inside, and the
*mode* of that ending — which is the part worth drawing, since a machine that
sublimates into its substrate and one that ruptures leave very different worlds
behind them.

Nothing here is a record. The UI draws all of it in the dashed, hollow grammar
it reserves for predictions, and the exporter never manufactures a window: a
seal with no ``opens_by`` contributes nothing.
"""


def _termination_from_sealed(entry: dict[str, Any]) -> dict[str, Any] | None:
    entry_id = entry.get("entry_id")
    if not entry_id:
        return None
    target = _pick(entry, "target_card_id", "target_machine_id", "target")
    if not target:
        return None

    window = _window_of(entry)
    opens = _to_int(window.get("opens_by"))
    if opens is None:
        opens = _to_int(window.get("year")) or _to_int(entry.get("horizon_year"))
    if opens is None:
        return None
    closes = _to_int(window.get("closes_by"))
    if closes is not None and closes <= opens:
        closes = None

    return {
        "id": f"trm:{entry_id}",
        "target": str(target),
        "opens": opens,
        "closes": closes,
        "mode": _one_of(_pick(entry, "mode"), TERMINATION_MODES),
        "successor": _truncate(
            _pick(entry, "successor_hint", "successor"), MAX_SUCCESSOR_CHARS
        ),
        "claim": _truncate(_pick(entry, "claim", "text"), MAX_EMERGENCE_CLAIM_CHARS),
        "discriminator": _truncate(
            _pick(entry, "discriminator", "counterfactual_discriminator"),
            MAX_DISCRIMINATOR_CHARS,
        ),
        "triggers": _triggers_of(entry),
        "prob": _to_float(_pick(entry, "probability")),
        "armed": _to_float(_pick(entry, "armed_fraction")),
        "status": entry.get("status") or "published",
        "atlas_view": _pick(entry, "atlas_view"),
        "source": f"registry:{entry_id}",
    }


def build_terminations(registry_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One row per sealed ``termination``, sorted by ``(opens, id)``.

    A card named by two termination seals keeps only the first by that order —
    a machine has one predicted end, and drawing two contradictory ones on the
    same bar would say the corpus believes both.
    """
    out: list[dict[str, Any]] = []
    for entry in registry_entries:
        if _enum_value(entry.get("kind")) != TERMINATION_KIND:
            continue
        rec = _termination_from_sealed(entry)
        if rec is not None:
            out.append(rec)
    out.sort(key=lambda r: (r["opens"], r["id"]))

    seen: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for rec in out:
        if rec["target"] in seen:
            continue
        seen.add(rec["target"])
        deduped.append(rec)
    return deduped


def _emergence_from_brief(
    row: dict[str, Any],
    machines_by_mover: dict[str, list[str]],
    floor_year: int,
) -> dict[str, Any] | None:
    brief_id = row.get("id")
    if not brief_id:
        return None
    window = row.get("window") if isinstance(row.get("window"), dict) else {}
    year = derived = None
    for field in _BRIEF_WINDOW_FIELDS:
        y = _forward_year(window.get(field))
        if y is not None and y > floor_year:
            year, derived = y, f"window.{field}"
            break
    if year is None:
        return None

    cards: list[str] = []
    for pm_id in row.get("prime_movers") or []:
        for mid in machines_by_mover.get(str(pm_id), []):
            if mid not in cards:
                cards.append(mid)
    triggers = [
        _truncate(t.get("condition"), MAX_EMERGENCE_TRIGGER_CHARS)
        for t in (row.get("trigger_conditions") or [])[:MAX_EMERGENCE_TRIGGERS]
        if isinstance(t, dict) and t.get("condition")
    ]
    era_phase = str(row.get("era_phase") or "")

    return {
        "id": f"emg:{brief_id}",
        "label": f"{era_phase or 'brief'} — window opens",
        "year": year,
        "closes": None,
        "domain": None,
        "formed_on": [],
        "discriminator": _truncate(
            window.get("counterfactual_discriminator"), MAX_DISCRIMINATOR_CHARS
        ),
        "atlas_view": None,
        "provenance": "brief",
        "status": "unsealed",
        "kind": "brief",
        "shape": "conditional",
        "target": None,
        "claim": _truncate(row.get("question"), MAX_EMERGENCE_CLAIM_CHARS),
        "trigger": _truncate(window.get("opening_signal"), MAX_EMERGENCE_TRIGGER_CHARS),
        "triggers": triggers,
        "armed": _to_float(row.get("armed_fraction")),
        "prob": None,
        "cards": sorted(cards)[:MAX_EMERGENCE_CARDS],
        "tensions": [str(t) for t in (row.get("tensions") or [])][
            :MAX_EMERGENCE_TENSIONS
        ],
        "source": f"brief:{brief_id}",
        "derived": derived,
    }


def build_emergence(
    registry_entries: list[dict[str, Any]],
    brief_rows: list[dict[str, Any]],
    prime_mover_rows: list[dict[str, Any]],
    *,
    floor_year: int,
) -> list[dict[str, Any]]:
    machines_by_mover: dict[str, list[str]] = {}
    for pm in prime_mover_rows:
        pm_id = pm.get("id")
        if pm_id:
            machines_by_mover[str(pm_id)] = [
                str(m) for m in (pm.get("machine_ids") or [])
            ]

    out: list[dict[str, Any]] = []
    for entry in registry_entries:
        # a termination is a claim about an existing card's end, not an arrival
        if _enum_value(entry.get("kind")) == TERMINATION_KIND:
            continue
        rec = _emergence_from_sealed(entry)
        if rec is not None:
            out.append(rec)
    for row in brief_rows:
        rec = _emergence_from_brief(row, machines_by_mover, floor_year)
        if rec is not None:
            out.append(rec)

    out.sort(key=lambda r: (r["year"], r["id"]))
    return out


# --------------------------------------------------------------------------- #
# meta.json                                                                   #
# --------------------------------------------------------------------------- #


def build_meta(
    cards: list[dict[str, Any]],
    machines: list[dict[str, Any]],
    counts: dict[str, int],
    *,
    generated: str | None = None,
    extra_years: list[int] | None = None,
) -> dict[str, Any]:
    years: list[int] = list(extra_years or [])
    for m in machines:
        for key in ("t0", "t1", "emerge"):
            v = m.get(key)
            if v is not None:
                years.append(v)
    manifest_hash: str | None = None
    if cards:
        digests = build_corpus_digest(cards)
        manifest_hash = corpus_manifest_hash(digests) if digests else None
    generated_str = generated or datetime.now(timezone.utc).date().isoformat()
    # The Atlas is a prophecy instrument, not a chronicle: the map must reach
    # FUTURE_HORIZON_YEARS past the generation date (user direction 2026-08-09,
    # widened 2026-08-11) so ledger horizon pins, emergence windows and
    # termination windows all have somewhere to live. Data may push it further.
    generated_year = int(generated_str[:4])
    future_floor = generated_year + FUTURE_HORIZON_YEARS
    data_max = max(years) if years else None
    return {
        "generated": generated_str,
        "corpus_cards": len(cards),
        "year_min": min(years) if years else None,
        "year_max": max(data_max, future_floor) if data_max is not None else future_floor,
        "manifest_hash": manifest_hash,
        "counts": counts,
    }


# --------------------------------------------------------------------------- #
# Orchestration                                                               #
# --------------------------------------------------------------------------- #


def export_atlas(
    db_path: str | Path = DEFAULT_DB_PATH,
    out_dir: str | Path = DEFAULT_OUT_DIR,
    *,
    registry_path: str | Path = DEFAULT_REGISTRY_PATH,
    generated: str | None = None,
) -> dict[str, Any]:
    """Run the full export. Returns the ``meta.json`` dict (also written to
    disk) so callers/tests can inspect counts without re-reading files."""
    db_path = Path(db_path)
    out_dir = Path(out_dir)
    registry_path = Path(registry_path)

    if not db_path.exists():
        raise FileNotFoundError(
            f"Corpus DuckDB not found at {db_path} — run "
            "`uv run kedro run --pipeline=ingest_cards` first."
        )

    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        cards = load_cards(conn)
        snapshots = load_snapshots(conn)
        known_ids = {c["id"] for c in cards if c.get("id")}

        prime_mover_rows = load_ledger_table(conn, "prime_movers")
        tension_rows = load_ledger_table(conn, "tensions")
        brief_rows = load_ledger_table(conn, "briefs")
    finally:
        conn.close()

    registry_entries = load_registry(registry_path)

    machines = build_machines(cards)
    couplings, dropped_couplings = build_couplings(cards, known_ids)
    tensions = build_tensions_export(tension_rows)
    movers = build_movers(prime_mover_rows)
    series = build_series(snapshots)
    tension_claim_by_id = {
        row.get("id"): row.get("claim") for row in tension_rows if row.get("id")
    }
    briefs = build_briefs_export(brief_rows, tension_claim_by_id)
    ledger = build_ledger_export(registry_entries)

    generated_str = generated or datetime.now(timezone.utc).date().isoformat()
    emergence = build_emergence(
        registry_entries,
        brief_rows,
        prime_mover_rows,
        floor_year=int(generated_str[:4]),
    )
    terminations = build_terminations(registry_entries)

    chained = sum(1 for e in emergence if e.get("formed_on"))
    counts = {
        "machines": len(machines),
        "couplings": len(couplings),
        "dropped_couplings": dropped_couplings,
        "tensions": len(tensions),
        "movers": len(movers),
        "series": len(series),
        "briefs": len(briefs),
        "ledger": len(ledger),
        "emergence": len(emergence),
        "emergence_sealed": sum(1 for e in emergence if e["provenance"] == "sealed"),
        "emergence_brief": sum(1 for e in emergence if e["provenance"] == "brief"),
        "emergence_chained": chained,
        "terminations": len(terminations),
    }
    # Any year a claim names must widen the map, or the record would be pinned
    # to the right edge with nowhere to sit — window closings included.
    horizon_years: list[int] = []
    for e in emergence:
        horizon_years.append(e["year"])
        if e.get("closes") is not None:
            horizon_years.append(e["closes"])
    for t in terminations:
        horizon_years.append(t["opens"])
        if t.get("closes") is not None:
            horizon_years.append(t["closes"])
    meta = build_meta(
        cards, machines, counts,
        generated=generated_str,
        extra_years=horizon_years,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    _write_compact(out_dir / "machines.json", machines)
    _write_compact(out_dir / "couplings.json", couplings)
    _write_compact(out_dir / "tensions.json", tensions)
    _write_compact(out_dir / "movers.json", movers)
    _write_compact(out_dir / "series.json", series)
    _write_compact(out_dir / "briefs.json", briefs)
    _write_compact(out_dir / "ledger.json", ledger)
    _write_compact(out_dir / "emergence.json", emergence)
    _write_compact(out_dir / "terminations.json", terminations)
    _write_pretty(out_dir / "meta.json", meta)

    return meta


def _write_compact(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(
            _clean(data), f,
            sort_keys=True, ensure_ascii=False, allow_nan=False,
            separators=(",", ":"),
        )


def _write_pretty(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(
            _clean(data), f,
            sort_keys=True, ensure_ascii=False, allow_nan=False,
            indent=2,
        )
        f.write("\n")


# --------------------------------------------------------------------------- #
# CLI                                                                         #
# --------------------------------------------------------------------------- #


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export the Atlas Phase A static JSON data from the corpus DuckDB.",
    )
    parser.add_argument("--db", default=DEFAULT_DB_PATH, help=f"corpus DuckDB path (default: {DEFAULT_DB_PATH})")
    parser.add_argument("--out", default=DEFAULT_OUT_DIR, help=f"output directory (default: {DEFAULT_OUT_DIR})")
    parser.add_argument(
        "--registry", default=DEFAULT_REGISTRY_PATH,
        help=f"Divergence Ledger registry.jsonl path (default: {DEFAULT_REGISTRY_PATH})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    meta = export_atlas(args.db, args.out, registry_path=args.registry)
    print(f"Atlas export written to {args.out}")
    print(json.dumps(meta, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
