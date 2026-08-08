"""The ``ledger`` Kedro pipeline: wiring, DuckDB round-trip, node integration.

No network. The DuckDB work runs against ``tmp_path``, never the real corpus
artifact.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest
import yaml

from prime_radiant.ledger.duckdb_io import (
    LEDGER_COLUMNS,
    LedgerTableDataset,
    init_ledger_schema,
)
from prime_radiant.pipelines.ledger import create_pipeline
from prime_radiant.pipelines.ledger import nodes

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG_LEDGER = REPO_ROOT / "conf" / "base" / "catalog_ledger.yml"
PARAMETERS_LEDGER = REPO_ROOT / "conf" / "base" / "parameters_ledger.yml"
CATALOG_MAIN = REPO_ROOT / "conf" / "base" / "catalog.yml"


@pytest.fixture(scope="module")
def ledger_params() -> dict:
    """The shipped parameters, so tests exercise the real defaults."""
    return yaml.safe_load(PARAMETERS_LEDGER.read_text())["ledger"]


# --------------------------------------------------------------------------- #
# Config + wiring                                                              #
# --------------------------------------------------------------------------- #


def test_config_lives_in_new_files_only() -> None:
    """WS1 owns *_ledger.yml; the shared catalog/parameters belong to WS0."""
    assert CATALOG_LEDGER.exists()
    assert PARAMETERS_LEDGER.exists()
    main_catalog = yaml.safe_load(CATALOG_MAIN.read_text())
    assert not any(k.startswith("ledger_") for k in main_catalog)


def test_config_files_match_kedro_default_patterns() -> None:
    """`catalog*` / `parameters*` are picked up without a settings change."""
    assert CATALOG_LEDGER.name.startswith("catalog")
    assert PARAMETERS_LEDGER.name.startswith("parameters")


def test_pipeline_has_the_expected_nodes() -> None:
    names = {n.name for n in create_pipeline().nodes}
    assert names == {
        "fit_prime_mover_series",
        "aggregate_prime_mover_rows",
        "parse_tension_headings",
        "mine_tension_candidates",
        "merge_tension_rows",
        "assemble_briefs",
        "prime_movers_parquet",
        "tensions_parquet",
        "briefs_parquet",
        "summarize_ledger",
    }


def test_pipeline_reads_the_kg_tables_the_ingest_pipeline_writes() -> None:
    """The ledger derives from the trunk, not from raw YAML."""
    free = create_pipeline().inputs()
    assert "db_cards" in free
    assert "db_snapshots" in free
    main_catalog = yaml.safe_load(CATALOG_MAIN.read_text())
    assert {"db_cards", "db_snapshots"} <= set(main_catalog)


def test_every_persisted_dataset_is_declared_in_the_ledger_catalog() -> None:
    catalog = yaml.safe_load(CATALOG_LEDGER.read_text())
    pipeline = create_pipeline()
    # Everything the pipeline names, minus its free inputs and params, must be
    # either a declared dataset or an intentional in-memory hand-off.
    in_memory = {
        "prime_mover_fits",
        "tension_heading_rows",
        "tension_heading_failures",
        "tension_mined_rows",
        "tension_mined_failures",
    }
    produced = set(pipeline.outputs()) | {
        name
        for node in pipeline.nodes
        for name in node.inputs
        if not name.startswith("params:")
    }
    produced -= {"db_cards", "db_snapshots"}
    undeclared = {n for n in produced if n not in catalog and n not in in_memory}
    assert undeclared == set(), f"datasets with no catalog entry: {undeclared}"


def test_the_three_tables_are_declared_against_the_corpus_duckdb() -> None:
    catalog = yaml.safe_load(CATALOG_LEDGER.read_text())
    for name, table in [
        ("ledger_prime_movers", "prime_movers"),
        ("ledger_tensions", "tensions"),
        ("ledger_briefs", "briefs"),
    ]:
        entry = catalog[name]
        assert entry["type"].endswith("LedgerTableDataset")
        assert entry["table"] == table
        assert entry["filepath"] == "data/08_reporting/prime_radiant.duckdb"


def test_miner_ships_disabled(ledger_params: dict) -> None:
    """Trunk invariant 1: the pipeline is deterministic out of the box."""
    assert ledger_params["miner"]["enabled"] is False


def test_shipped_parameters_cover_every_documented_knob(ledger_params: dict) -> None:
    assert set(ledger_params["trajectory"]) == {
        "flat_fraction", "ceiling_fraction", "accel_ratio", "decel_ratio",
        "n2_compounding_ratio", "default_point_confidence",
    }
    assert set(ledger_params["briefs"]["horizon_options"]) == {"MM", "DM", "LM"}


# --------------------------------------------------------------------------- #
# LedgerTableDataset                                                           #
# --------------------------------------------------------------------------- #


def _db(tmp_path: Path) -> str:
    return str(tmp_path / "ledger.duckdb")


def test_schema_bootstrap_creates_all_three_tables(tmp_path: Path) -> None:
    path = _db(tmp_path)
    init_ledger_schema(path)
    conn = duckdb.connect(path)
    try:
        names = {
            r[0] for r in conn.execute(
                "SELECT table_name FROM information_schema.tables"
            ).fetchall()
        }
    finally:
        conn.close()
    assert {"prime_movers", "tensions", "briefs"} <= names


def test_prime_movers_round_trip(tmp_path: Path) -> None:
    rows = [{
        "id": "pm:heretic_density:compounding",
        "var": "heretic_density",
        "machine_ids": ["m:a", "m:b"],
        "trajectory_class": "compounding",
        "integrable": True,
        "doubling_estimate": 42.5,
        "limit_estimate": 1.0,
        "confidence": 0.48,
        "sources": ["m:a", "m:b"],
    }]
    ds = LedgerTableDataset(_db(tmp_path), "prime_movers")
    ds.save(rows)
    loaded = ds.load()
    assert loaded == rows


def test_briefs_round_trip_including_the_reserved_window_column(tmp_path: Path) -> None:
    """`window` is a SQL keyword — the dataset must quote every identifier."""
    rows = [{
        "id": "brief:MM:heretic_density:compounding",
        "prime_movers": ["pm:heretic_density:compounding"],
        "tensions": [],
        "era_phase": "MM:day",
        "horizon_options": [25, 60, 150],
        "question": "What proper prophecies are suggested by this trend?",
        "window": {
            "opening_signal": "A rival body is chartered.",
            "opening_signal_source": "tension_rupture_signal",
            "matched_intervention": None,
            "closing_condition": None,
            "counterfactual_discriminator": None,
        },
        "trigger_conditions": [
            {"condition": "x", "kind": "rupture_signal", "source": "tn:1",
             "currently_armed": None},
        ],
        "armed_fraction": 0.0,
        "rank": 1,
    }]
    ds = LedgerTableDataset(_db(tmp_path), "briefs")
    ds.save(rows)
    loaded = ds.load()
    assert loaded == rows
    assert loaded[0]["window"]["opening_signal"] == "A rival body is chartered."


def test_tensions_round_trip(tmp_path: Path) -> None:
    rows = [{
        "id": "tn:machine:a:deadbeef",
        "machines": ["machine:a", "machine:b"],
        "kind": "legitimacy_debt",
        "claim": "A claim.",
        "rupture_signal": None,
        "phase": "loading",
        "source_card": "machine:a",
        "provenance": "card_heading",
    }]
    ds = LedgerTableDataset(_db(tmp_path), "tensions")
    ds.save(rows)
    assert ds.load() == rows


def test_save_replaces_rather_than_upserts(tmp_path: Path) -> None:
    """A derived table must not accumulate rows from a previous corpus state."""
    ds = LedgerTableDataset(_db(tmp_path), "tensions")
    first = [
        {"id": "tn:1", "machines": ["m:a"], "kind": "legitimacy_debt",
         "claim": "one", "rupture_signal": None, "phase": None,
         "source_card": "m:a", "provenance": "card_heading"},
        {"id": "tn:2", "machines": ["m:b"], "kind": "legitimacy_debt",
         "claim": "two", "rupture_signal": None, "phase": None,
         "source_card": "m:b", "provenance": "card_heading"},
    ]
    ds.save(first)
    assert len(ds.load()) == 2
    ds.save(first[:1])
    remaining = ds.load()
    assert [r["id"] for r in remaining] == ["tn:1"]


def test_saving_an_empty_ledger_clears_the_table(tmp_path: Path) -> None:
    ds = LedgerTableDataset(_db(tmp_path), "tensions")
    ds.save([{"id": "tn:1", "machines": [], "kind": "legitimacy_debt",
              "claim": "one", "rupture_signal": None, "phase": None,
              "source_card": "m:a", "provenance": "card_heading"}])
    ds.save([])
    assert ds.load() == []


def test_unknown_table_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unknown ledger table"):
        LedgerTableDataset(_db(tmp_path), "cards")


def test_loading_a_fresh_database_returns_no_rows(tmp_path: Path) -> None:
    assert LedgerTableDataset(_db(tmp_path), "briefs").load() == []


# --------------------------------------------------------------------------- #
# Node-level integration (the full DAG, no Kedro session)                      #
# --------------------------------------------------------------------------- #


def _corpus() -> tuple[list[dict], list[dict]]:
    """A three-machine, three-era synthetic corpus with one authored tension."""
    tension_md = """\
## Tensions
- kind: heretic_incubation
  counterparty: machine:b
  claim: The heretics have their own funding now.
  rupture_signal: A rival standard body is chartered.
  phase: loading
"""
    cards = [
        {"id": "machine:a", "name": "A", "description": tension_md},
        {"id": "machine:b", "name": "B", "description": "No heading."},
        {"id": "machine:c", "name": "C", "description": "No heading."},
    ]

    def snap(card_id, y0, y1, era, phase, variables):
        return {
            "id": f"{card_id}:{y0}",
            "card_id": card_id,
            "era": era,
            "phase": phase,
            "year_from": y0,
            "year_to": y1,
            "state": {
                "state_variables": [
                    {"name": n, "value": v, "normalization_range": [0.0, 1.0],
                     "confidence": 0.7}
                    for n, v in variables.items()
                ]
            },
        }

    snapshots = [
        # machine:a — heretic_density compounding in MM.
        snap("machine:a", 1800, 1850, "MM", "day", {"heretic_density": 0.10}),
        snap("machine:a", 1850, 1900, "MM", "day", {"heretic_density": 0.15}),
        snap("machine:a", 1900, 1950, "MM", "day", {"heretic_density": 0.40}),
        # machine:b — heretic_density decaying in DM (the control group).
        snap("machine:b", 1900, 1950, "DM", "dawn", {"heretic_density": 0.80}),
        snap("machine:b", 1950, 2000, "DM", "dawn", {"heretic_density": 0.20}),
        # machine:c — narrative_coherence linear in LM.
        snap("machine:c", 2000, 2010, "LM", "dawn", {"narrative_coherence": 0.30}),
        snap("machine:c", 2010, 2020, "LM", "dawn", {"narrative_coherence": 0.45}),
        # A single-point series, which must be skipped with a reason.
        snap("machine:c", 2020, 2026, "LM", "dawn", {"opp_strength": 0.5}),
    ]
    return cards, snapshots


def _run_dag(cards: list[dict], snapshots: list[dict], params: dict) -> dict:
    fits, skips = nodes.fit_prime_mover_series(snapshots, params)
    pm_rows = nodes.aggregate_prime_mover_rows(fits)
    heading_rows, heading_failures = nodes.parse_tension_headings(cards)
    mined_rows, mined_failures = nodes.mine_tension_candidates(cards, params)
    tension_rows, failures = nodes.merge_tension_rows(
        heading_rows, mined_rows, heading_failures, mined_failures
    )
    brief_rows = nodes.assemble_briefs(pm_rows, fits, tension_rows, params)
    manifest = nodes.summarize_ledger(pm_rows, tension_rows, brief_rows, skips, failures)
    return {
        "prime_movers": pm_rows,
        "tensions": tension_rows,
        "briefs": brief_rows,
        "skips": skips,
        "failures": failures,
        "manifest": manifest,
    }


def test_dag_produces_all_three_tables(ledger_params: dict) -> None:
    cards, snapshots = _corpus()
    out = _run_dag(cards, snapshots, ledger_params)
    assert out["prime_movers"], "expected prime movers"
    assert len(out["tensions"]) == 1
    assert out["briefs"], "expected briefs"
    assert out["manifest"]["tensions_rows"] == 1
    assert out["manifest"]["series_skipped"] == 1


def test_dag_covers_every_era_present_in_the_corpus(ledger_params: dict) -> None:
    """Plan §6 done-when: at least one brief per era."""
    cards, snapshots = _corpus()
    out = _run_dag(cards, snapshots, ledger_params)
    assert set(out["manifest"]["briefs_per_era"]) == {"MM", "DM", "LM"}
    assert all(n >= 1 for n in out["manifest"]["briefs_per_era"].values())


def test_dag_ranks_the_integrable_loading_pair_first(ledger_params: dict) -> None:
    """§15.3 end-to-end: heretic_density is integrable and carries a loading tension."""
    cards, snapshots = _corpus()
    out = _run_dag(cards, snapshots, ledger_params)
    top = out["briefs"][0]
    assert top["rank"] == 1
    assert top["id"] == "brief:MM:heretic_density:compounding"
    assert top["tensions"], "the top brief should be paired with its tension"
    assert top["window"]["opening_signal"] == "A rival standard body is chartered."


def test_dag_is_deterministic(ledger_params: dict) -> None:
    cards, snapshots = _corpus()
    first = _run_dag(cards, snapshots, ledger_params)
    second = _run_dag(list(reversed(cards)), list(reversed(snapshots)), ledger_params)
    assert first["prime_movers"] == second["prime_movers"]
    assert first["tensions"] == second["tensions"]
    assert first["briefs"] == second["briefs"]
    assert first["manifest"] == second["manifest"]


def test_dag_survives_a_corpus_with_no_tension_headings(ledger_params: dict) -> None:
    """Today's real state — the pipeline must stay alive pre-augmentation."""
    cards, snapshots = _corpus()
    cards = [{**c, "description": "No heading."} for c in cards]
    out = _run_dag(cards, snapshots, ledger_params)
    assert out["tensions"] == []
    assert out["failures"] == []
    assert out["briefs"], "briefs must still generate from prime movers alone"
    assert all(b["tensions"] == [] for b in out["briefs"])


def test_dag_survives_an_entirely_empty_corpus(ledger_params: dict) -> None:
    out = _run_dag([], [], ledger_params)
    assert out["prime_movers"] == []
    assert out["tensions"] == []
    assert out["briefs"] == []
    assert out["manifest"]["briefs_per_era"] == {}


def test_dag_output_persists_through_duckdb(tmp_path: Path, ledger_params: dict) -> None:
    """The rows the nodes emit survive the real storage layer unchanged."""
    cards, snapshots = _corpus()
    out = _run_dag(cards, snapshots, ledger_params)
    path = _db(tmp_path)
    for table, rows in [
        ("prime_movers", out["prime_movers"]),
        ("tensions", out["tensions"]),
        ("briefs", out["briefs"]),
    ]:
        ds = LedgerTableDataset(path, table)
        ds.save(rows)
        assert ds.load() == rows


# --------------------------------------------------------------------------- #
# Parquet twins                                                                #
# --------------------------------------------------------------------------- #


def test_parquet_twins_mirror_the_table_columns(ledger_params: dict) -> None:
    cards, snapshots = _corpus()
    out = _run_dag(cards, snapshots, ledger_params)
    for fn, table, rows in [
        (nodes.prime_movers_parquet, "prime_movers", out["prime_movers"]),
        (nodes.tensions_parquet, "tensions", out["tensions"]),
        (nodes.briefs_parquet, "briefs", out["briefs"]),
    ]:
        frame = fn(rows)
        assert list(frame.columns) == LEDGER_COLUMNS[table]
        assert len(frame) == len(rows)


def test_parquet_twin_json_encodes_nested_columns(ledger_params: dict) -> None:
    cards, snapshots = _corpus()
    out = _run_dag(cards, snapshots, ledger_params)
    frame = nodes.briefs_parquet(out["briefs"])
    window = frame.iloc[0]["window"]
    assert isinstance(window, str)
    assert "opening_signal" in json.loads(window)


def test_parquet_twins_handle_empty_tables() -> None:
    frame = nodes.tensions_parquet([])
    assert list(frame.columns) == LEDGER_COLUMNS["tensions"]
    assert frame.empty
