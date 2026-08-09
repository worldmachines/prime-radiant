"""Tests for scripts/export_atlas.py — the Atlas Phase A data exporter.

Builds a small fixture DuckDB (cards + snapshots + the three WS1 ledger
tables) matching the schema in ``docs/CARD_TO_KG.md`` §11 /
``src/prime_radiant/ledger/duckdb_io.py``, runs the exporter against it, and
checks every file in ``docs/ATLAS_DATA_CONTRACT.md`` for: field presence and
type, truncation limits, STUB coupling dropping, series sort/norm-scaling,
and byte-identical determinism across two runs. No network, no dependency on
the real corpus DB.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.export_atlas import export_atlas  # noqa: E402

from prime_radiant.ledger.duckdb_io import LEDGER_DDL  # noqa: E402

# --------------------------------------------------------------------------- #
# Fixture DB                                                                   #
# --------------------------------------------------------------------------- #

_CARDS_DDL = """
CREATE TABLE cards (
  id                    VARCHAR PRIMARY KEY,
  name                  VARCHAR,
  description           VARCHAR,
  class_or_instance     VARCHAR,
  parent_machine        VARCHAR,
  phase_in_parent       VARCHAR,
  t_emerge              INTEGER,
  t_active_start        INTEGER,
  t_active_end          INTEGER,
  succeeded_by          VARCHAR,
  succeeds              VARCHAR,
  identity_lineage_id   VARCHAR,
  currency_index        FLOAT,
  is_currently_active   BOOLEAN,
  payload               JSON
);
"""

_SNAPSHOTS_DDL = """
CREATE TABLE snapshots (
  id                    VARCHAR PRIMARY KEY,
  card_id               VARCHAR REFERENCES cards(id),
  era                   VARCHAR,
  phase                 VARCHAR,
  year_from             INTEGER,
  year_to               INTEGER,
  regime                VARCHAR,
  state                 JSON
);
"""

_NODES_DDL = """
CREATE TABLE nodes (
  uri                   VARCHAR PRIMARY KEY,
  kind                  VARCHAR,
  payload               JSON
);
"""

# Two real cards + one dangling coupling target (STUB — no card on disk) so
# the drop rule has something to catch.
_VENICE = {
    "id": "machine:venice-1500-maritime-trade",
    "name": "Venice Maritime Trade",
    "description": (
        "Mediterranean entrepot.\n\n## Tensions\n"
        "- kind: legitimacy_debt\n"
        "  counterparty: machine:catholic-church\n"
        "  claim: Venice's mercantile pragmatism erodes papal moral authority "
        "over commerce, a claim well past the two-hundred-and-forty character "
        "truncation boundary this test deliberately pads out with filler "
        "words so the exporter's _truncate helper actually has something to "
        "cut down to size rather than passing through untouched, which would "
        "leave this assertion vacuous.\n"
        "  rupture_signal: Doge publicly rejects an interdict, and the signal "
        "text is likewise padded well past the two-hundred-and-forty "
        "character limit so the export path that truncates rupture_signal "
        "into the tensions.json 'signal' field is actually exercised by this "
        "fixture rather than trivially satisfied by a short string.\n"
        "  phase: loading\n"
    ),
    "parent_machine": "MM",
    "phase_in_parent": "dusk",
    "t_emerge": 1000,
    "t_active_start": 1100,
    "t_active_end": 1797,
    "is_place": False,
    "wallerstein_position_geographic": "core",
    "machine_type": "corporeal",
    "pace_layer": "commerce",
    "motor": "push",
    "gravitational_weight": 0.6,
    "target": "Move Mediterranean trade goods between East and West.",
    "couplings": [
        {
            "id": "cpl:venice-church",
            "target_id": "machine:catholic-church",
            "kind": "legitimation",
            "strength": 0.5,
            "temporal_window": [1300, 1500],
            "canon_flag": "[CANON]",
            "wave_source": "test",
        },
        {
            "id": "cpl:venice-stub",
            "target_id": "machine:some-unwritten-machine",
            "kind": "trade_dependency",
            "strength": 0.4,
            "temporal_window": [1200, None],
            "canon_flag": "[CANON]",
            "wave_source": "test",
        },
    ],
    "cross_era_couplings": [],
}

_CHURCH = {
    "id": "machine:catholic-church",
    "name": "Catholic Church",
    "description": "Universal church bureaucracy.",
    "parent_machine": "MM",
    "phase_in_parent": "day",
    "t_emerge": 100,
    "t_active_start": 300,
    "t_active_end": None,
    "is_place": False,
    "wallerstein_position_geographic": None,
    "machine_type": "incorporeal",
    "pace_layer": "culture",
    "motor": "pull",
    "gravitational_weight": None,  # exercise the null -> 0.3 default
    "target": "Legitimate temporal power through spiritual authority.",
    "couplings": [],
    "cross_era_couplings": [],
}

_CARDS = [_VENICE, _CHURCH]

_SNAPSHOTS = [
    {
        "id": ":snap-venice-mm-day-1300",
        "card_id": "machine:venice-1500-maritime-trade",
        "era": "MM",
        "phase": "day",
        "year_from": 1300,
        "year_to": 1300,
        "state": {
            "state_variables": [
                {
                    "name": "gravitational_weight",
                    "value": 0.4,
                    "confidence": 0.8,
                    "normalization_range": [0.0, 1.0],
                }
            ]
        },
    },
    {
        "id": ":snap-venice-mm-dusk-1500",
        "card_id": "machine:venice-1500-maritime-trade",
        "era": "MM",
        "phase": "dusk",
        "year_from": 1500,
        "year_to": 1500,
        "state": {
            "state_variables": [
                {
                    "name": "gravitational_weight",
                    "value": 0.7,
                    "confidence": 0.9,
                    "normalization_range": [0.0, 1.0],
                }
            ]
        },
    },
    # Single-point series for a variable — must be excluded from series.json
    # ("only variables with >=2 points").
    {
        "id": ":snap-church-mm-day-1000",
        "card_id": "machine:catholic-church",
        "era": "MM",
        "phase": "day",
        "year_from": 1000,
        "year_to": 1000,
        "state": {
            "state_variables": [
                {"name": "legibility_coverage", "value": 0.5, "confidence": 0.7}
            ]
        },
    },
]

_PRIME_MOVERS = [
    {
        "id": "pm:gravitational_weight:compounding",
        "var": "gravitational_weight",
        "machine_ids": ["machine:venice-1500-maritime-trade"],
        "trajectory_class": "compounding",
        "integrable": False,
        "doubling_estimate": None,
        "limit_estimate": 1.0,
        "confidence": 0.72,
        "sources": ["machine:venice-1500-maritime-trade"],
    }
]

_TENSIONS = [
    {
        "id": "tn:machine:venice-1500-maritime-trade:abcd1234",
        "machines": [
            "machine:venice-1500-maritime-trade",
            "machine:catholic-church",
        ],
        "kind": "legitimacy_debt",
        "claim": "x" * 300,  # exercise 240-char truncation directly
        "rupture_signal": "y" * 300,
        "phase": "loading",
        "source_card": "machine:venice-1500-maritime-trade",
        "provenance": "card_heading",
    }
]

_BRIEFS = [
    {
        "id": "brief:MM:gravitational_weight:compounding",
        "prime_movers": ["pm:gravitational_weight:compounding"],
        "tensions": ["tn:machine:venice-1500-maritime-trade:abcd1234"],
        "era_phase": "MM:dusk",
        "horizon_options": [25, 60, 150],
        "question": "In the Modernity era, does gravitational_weight keep compounding?",
        "window": {
            "opening_signal": None,
            "opening_signal_source": None,
            "matched_intervention": None,
            "closing_condition": None,
            "counterfactual_discriminator": None,
        },
        "trigger_conditions": [],
        "armed_fraction": 0.5,
        "rank": 1,
    }
]

_REGISTRY_ENTRIES = [
    {
        "entry_id": "holdout:p1-test",
        "kind": "prediction",
        "status": "published",
        "horizon_year": 2030,
        "review_date": "2030-12-31",
        "text": "z" * 250,  # exercise 200-char truncation directly
        "seq": 2,
    },
    {
        "entry_id": "holdout:p0-test",
        "kind": "prophecy",
        "status": "vaulted",
        "horizon_year": 2040,
        "review_date": None,
        "text": "An earlier-sealed, later-in-file entry to check seq-based sorting.",
        "seq": 1,
    },
]


def _seed_db(db_path: Path, *, with_ledger: bool = True) -> None:
    conn = duckdb.connect(str(db_path))
    try:
        conn.execute(_CARDS_DDL)
        conn.execute(_SNAPSHOTS_DDL)
        conn.execute(_NODES_DDL)
        for card in _CARDS:
            conn.execute(
                "INSERT INTO cards (id, name, description, payload) VALUES (?, ?, ?, ?)",
                [card["id"], card["name"], card["description"], json.dumps(card)],
            )
            conn.execute(
                "INSERT INTO nodes (uri, kind, payload) VALUES (?, ?, ?)",
                [card["id"], "card", json.dumps(card)],
            )
        for snap in _SNAPSHOTS:
            conn.execute(
                "INSERT INTO snapshots (id, card_id, era, phase, year_from, year_to, state) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    snap["id"], snap["card_id"], snap["era"], snap["phase"],
                    snap["year_from"], snap["year_to"], json.dumps(snap["state"]),
                ],
            )
        if with_ledger:
            for ddl in LEDGER_DDL.values():
                conn.execute(ddl)
            for row in _PRIME_MOVERS:
                conn.execute(
                    'INSERT INTO prime_movers ("id","var","machine_ids","trajectory_class",'
                    '"integrable","doubling_estimate","limit_estimate","confidence","sources") '
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [
                        row["id"], row["var"], json.dumps(row["machine_ids"]),
                        row["trajectory_class"], row["integrable"],
                        row["doubling_estimate"], row["limit_estimate"],
                        row["confidence"], json.dumps(row["sources"]),
                    ],
                )
            for row in _TENSIONS:
                conn.execute(
                    'INSERT INTO tensions ("id","machines","kind","claim","rupture_signal",'
                    '"phase","source_card","provenance") VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                    [
                        row["id"], json.dumps(row["machines"]), row["kind"],
                        row["claim"], row["rupture_signal"], row["phase"],
                        row["source_card"], row["provenance"],
                    ],
                )
            for row in _BRIEFS:
                conn.execute(
                    'INSERT INTO briefs ("id","prime_movers","tensions","era_phase",'
                    '"horizon_options","question","window","trigger_conditions",'
                    '"armed_fraction","rank") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    [
                        row["id"], json.dumps(row["prime_movers"]),
                        json.dumps(row["tensions"]), row["era_phase"],
                        json.dumps(row["horizon_options"]), row["question"],
                        json.dumps(row["window"]), json.dumps(row["trigger_conditions"]),
                        row["armed_fraction"], row["rank"],
                    ],
                )
    finally:
        conn.close()


def _write_registry(path: Path, entries: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8"
    )


@pytest.fixture
def fixture_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "fixture.duckdb"
    _seed_db(db_path)
    return db_path


@pytest.fixture
def registry_file(tmp_path: Path) -> Path:
    path = tmp_path / "registry.jsonl"
    _write_registry(path, _REGISTRY_ENTRIES)
    return path


def _load(out_dir: Path, name: str):
    return json.loads((out_dir / f"{name}.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# File presence + basic shape                                                 #
# --------------------------------------------------------------------------- #


def test_export_writes_every_contract_file(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    for name in (
        "meta", "machines", "couplings", "tensions", "movers", "series",
        "briefs", "ledger",
    ):
        assert (out_dir / f"{name}.json").exists(), f"missing {name}.json"


def test_meta_fields_and_counts(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file, generated="2026-08-08")
    meta = _load(out_dir, "meta")
    assert meta["generated"] == "2026-08-08"
    assert meta["corpus_cards"] == 2
    assert isinstance(meta["year_min"], int) and isinstance(meta["year_max"], int)
    assert meta["year_min"] <= meta["year_max"]
    assert isinstance(meta["manifest_hash"], str) and len(meta["manifest_hash"]) == 64
    counts = meta["counts"]
    for key in (
        "machines", "couplings", "dropped_couplings", "tensions", "movers",
        "series", "briefs", "ledger",
    ):
        assert key in counts, f"counts missing {key}"
    assert counts["machines"] == 2
    assert counts["dropped_couplings"] == 1
    assert counts["couplings"] == 1
    assert counts["ledger"] == 2


# --------------------------------------------------------------------------- #
# machines.json                                                               #
# --------------------------------------------------------------------------- #


def test_machines_fields_and_types(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    machines = _load(out_dir, "machines")
    assert [m["id"] for m in machines] == sorted(m["id"] for m in machines)
    by_id = {m["id"]: m for m in machines}

    venice = by_id["machine:venice-1500-maritime-trade"]
    assert venice["name"] == "Venice Maritime Trade"
    assert venice["era"] == "MM"
    assert venice["phase"] == "dusk"
    assert venice["t0"] == 1100
    assert venice["t1"] == 1797
    assert venice["emerge"] == 1000
    assert venice["pace_layer"] == "commerce"
    assert venice["motor"] == "push"
    assert venice["weight"] == pytest.approx(0.6)
    assert venice["place"] is False
    assert venice["geo"] == "core"
    assert venice["type"] == "corporeal"
    assert venice["line"] == "Move Mediterranean trade goods between East and West."
    assert len(venice["line"]) <= 140

    church = by_id["machine:catholic-church"]
    # null gravitational_weight -> 0.3 default, per contract.
    assert church["weight"] == pytest.approx(0.3)
    assert church["t1"] is None


def test_line_is_truncated_to_140_chars(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    # Reseed with a card whose target is long enough to force truncation.
    db_path = tmp_path / "long.duckdb"
    long_card = dict(_CHURCH)
    long_card = {**_CHURCH, "target": "T" * 300}
    conn = duckdb.connect(str(db_path))
    conn.execute(_CARDS_DDL)
    conn.execute(_SNAPSHOTS_DDL)
    conn.execute(_NODES_DDL)
    conn.execute(
        "INSERT INTO cards (id, name, description, payload) VALUES (?, ?, ?, ?)",
        [long_card["id"], long_card["name"], long_card["description"], json.dumps(long_card)],
    )
    conn.close()
    export_atlas(db_path, out_dir, registry_path=registry_file)
    machines = _load(out_dir, "machines")
    assert len(machines) == 1
    assert len(machines[0]["line"]) <= 140
    assert machines[0]["line"].endswith("…")


# --------------------------------------------------------------------------- #
# couplings.json — STUB drop rule                                             #
# --------------------------------------------------------------------------- #


def test_stub_couplings_are_dropped_and_counted(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    couplings = _load(out_dir, "couplings")
    meta = _load(out_dir, "meta")

    # Only the on-disk-target coupling survives; the stub target is dropped.
    assert len(couplings) == 1
    assert couplings[0]["dst"] == "machine:catholic-church"
    assert all(c["dst"] != "machine:some-unwritten-machine" for c in couplings)
    assert meta["counts"]["dropped_couplings"] == 1

    row = couplings[0]
    assert row["src"] == "machine:venice-1500-maritime-trade"
    assert row["kind"] == "legitimation"
    assert row["xera"] is False
    assert row["strength"] == pytest.approx(0.5)
    assert row["t0"] == 1300
    assert row["t1"] == 1500


def test_couplings_sorted_by_src_dst_kind(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    couplings = _load(out_dir, "couplings")
    keys = [(c["src"], c["dst"], c["kind"] or "") for c in couplings]
    assert keys == sorted(keys)


# --------------------------------------------------------------------------- #
# tensions.json                                                               #
# --------------------------------------------------------------------------- #


def test_tensions_shape_and_truncation(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    tensions = _load(out_dir, "tensions")
    assert len(tensions) == 1
    t = tensions[0]
    assert t["card"] == "machine:venice-1500-maritime-trade"
    assert t["counterparty"] == "machine:catholic-church"
    assert t["kind"] == "legitimacy_debt"
    assert t["phase"] == "loading"
    assert len(t["claim"]) <= 240
    assert t["claim"].endswith("…")
    assert len(t["signal"]) <= 240
    assert t["signal"].endswith("…")


def test_tensions_absent_ledger_table_yields_empty(registry_file: Path, tmp_path: Path) -> None:
    db_path = tmp_path / "no_ledger.duckdb"
    _seed_db(db_path, with_ledger=False)
    out_dir = tmp_path / "out"
    meta = export_atlas(db_path, out_dir, registry_path=registry_file)
    assert _load(out_dir, "tensions") == []
    assert _load(out_dir, "movers") == []
    assert _load(out_dir, "briefs") == []
    assert meta["counts"]["tensions"] == 0
    assert meta["counts"]["movers"] == 0
    assert meta["counts"]["briefs"] == 0


# --------------------------------------------------------------------------- #
# movers.json                                                                 #
# --------------------------------------------------------------------------- #


def test_movers_shape(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    movers = _load(out_dir, "movers")
    assert len(movers) == 1
    m = movers[0]
    assert m["var"] == "gravitational_weight"
    assert m["cls"] == "compounding"
    assert m["integrable"] is False
    assert m["machines"] == ["machine:venice-1500-maritime-trade"]
    assert m["conf"] == pytest.approx(0.72)


# --------------------------------------------------------------------------- #
# series.json                                                                 #
# --------------------------------------------------------------------------- #


def test_series_points_sorted_and_norm_scaled(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    series = _load(out_dir, "series")

    # Only the 2-point venice series survives; the 1-point church series is excluded.
    assert len(series) == 1
    row = series[0]
    assert row["var"] == "gravitational_weight"
    assert row["machine"] == "machine:venice-1500-maritime-trade"
    points = row["points"]
    assert len(points) == 2
    years = [p[0] for p in points]
    assert years == sorted(years)
    # [year, value, norm] with normalization_range [0,1] -> norm == value.
    assert points[0] == [1300, pytest.approx(0.4), pytest.approx(0.4)]
    assert points[1] == [1500, pytest.approx(0.7), pytest.approx(0.7)]


def test_series_excludes_single_point_variables(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    series = _load(out_dir, "series")
    assert not any(s["var"] == "legibility_coverage" for s in series)


# --------------------------------------------------------------------------- #
# briefs.json                                                                 #
# --------------------------------------------------------------------------- #


def test_briefs_shape(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    briefs = _load(out_dir, "briefs")
    assert len(briefs) == 1
    b = briefs[0]
    assert b["era"] == "MM"
    assert b["movers"] == ["gravitational_weight"]
    assert b["armed"] == pytest.approx(0.5)
    assert b["rank"] == 1
    assert len(b["tension_claims"]) == 1
    assert len(b["tension_claims"][0]) <= 160


# --------------------------------------------------------------------------- #
# ledger.json                                                                 #
# --------------------------------------------------------------------------- #


def test_ledger_shape_truncation_and_seq_ordering(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    ledger = _load(out_dir, "ledger")
    assert len(ledger) == 2
    # seq=1 entry (p0) sorts before seq=2 (p1) even though p1 appears first in the file.
    assert [e["id"] for e in ledger] == ["holdout:p0-test", "holdout:p1-test"]
    p1 = next(e for e in ledger if e["id"] == "holdout:p1-test")
    assert len(p1["text"]) <= 200
    assert p1["text"].endswith("…")
    assert p1["verdict"] is None
    assert p1["horizon"] == 2030
    assert p1["review"] == "2030-12-31"
    p0 = next(e for e in ledger if e["id"] == "holdout:p0-test")
    assert p0["review"] is None


def test_ledger_absent_registry_yields_empty(fixture_db: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    missing_registry = tmp_path / "does-not-exist.jsonl"
    meta = export_atlas(fixture_db, out_dir, registry_path=missing_registry)
    assert _load(out_dir, "ledger") == []
    assert meta["counts"]["ledger"] == 0


# --------------------------------------------------------------------------- #
# Determinism                                                                 #
# --------------------------------------------------------------------------- #


def test_export_is_byte_identical_across_two_runs(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_a = tmp_path / "out_a"
    out_b = tmp_path / "out_b"
    export_atlas(fixture_db, out_a, registry_path=registry_file, generated="2026-08-08")
    export_atlas(fixture_db, out_b, registry_path=registry_file, generated="2026-08-08")
    for name in (
        "meta", "machines", "couplings", "tensions", "movers", "series",
        "briefs", "ledger",
    ):
        a = (out_a / f"{name}.json").read_bytes()
        b = (out_b / f"{name}.json").read_bytes()
        assert a == b, f"{name}.json differs between identical runs"


def test_compact_files_have_no_indentation_meta_is_pretty(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    machines_text = (out_dir / "machines.json").read_text(encoding="utf-8")
    assert "\n" not in machines_text.strip("\n")  # single line, no pretty-printing
    meta_text = (out_dir / "meta.json").read_text(encoding="utf-8")
    assert "\n" in meta_text  # indent=2 produces multiple lines


def test_json_is_valid_utf8_no_nan_or_infinity(fixture_db: Path, registry_file: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    export_atlas(fixture_db, out_dir, registry_path=registry_file)
    for name in (
        "meta", "machines", "couplings", "tensions", "movers", "series",
        "briefs", "ledger",
    ):
        text = (out_dir / f"{name}.json").read_text(encoding="utf-8")
        assert "NaN" not in text
        assert "Infinity" not in text
        json.loads(text)  # round-trips as standard JSON


# --------------------------------------------------------------------------- #
# Missing DB                                                                  #
# --------------------------------------------------------------------------- #


def test_missing_db_raises_clear_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        export_atlas(tmp_path / "nope.duckdb", tmp_path / "out")
