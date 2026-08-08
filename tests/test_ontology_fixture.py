"""Synthetic KG fixture for the WS7 ontology tests, plus its own sanity checks.

``tests/conftest.py``'s ``seeded_duckdb`` covers the query tools but has no
ledger tables and none of the edge shapes the path grammars traverse
(``:hasLineage``, ``:hasStateVar``, ``:hasSnapshot`` → ``:inLandmark``). This
module extends that seed rather than replacing it — same 5 cards, same DDL,
same deterministic RNG — and adds exactly what the four shipped grammars need:

- the three **ledger tables** with prime movers and tensions in several phases;
- a **lineage cluster** (``:hasLineage``) with a third member, so
  ``era_succession`` has a category-succession candidate to find;
- a **shared state variable** across two eras, so ``topography`` has something
  for the symbolic leg to validate;
- **snapshot → landmark** edges, so ``tension_dialectic``'s shared-era-phase
  hop has a two-leg route to walk.

Fixtures here are imported by the other ``test_ontology_*`` modules; pytest
resolves a fixture that has been imported into a test module's namespace.
"""

from __future__ import annotations

import json
from typing import Any

import duckdb
import pytest

from prime_radiant.ledger.duckdb_io import LEDGER_DDL
from tests.conftest import _seed_duckdb

# Card ids, so the tests read as prose rather than string soup.
CHURCH = "machine:catholic-church"
VENICE = "machine:venice-1500-maritime-trade"
JSC = "machine:joint-stock-co-1602"
FED = "machine:federal-reserve-1913"
CENTRAL_BANK = "machine:central-bank-fiat-post-nixon-1971"
BOE = "machine:bank-of-england-1694"

LINEAGE = ":lineage-us-central-banking"
STATEVAR = ":statevar-trade-volume"
LANDMARK_MM_DAY = ":landmark-MM-day"

#: (uri, kind) nodes added on top of the shared fixture's 10.
_EXTRA_NODES: list[tuple[str, str]] = [
    (BOE, "card"),
    (LINEAGE, "lineage"),
    (STATEVAR, "statevar"),
    (LANDMARK_MM_DAY, "landmark"),
    (":landmark-DM-dawn", "landmark"),
    (":era-mm", "property"),
    (":era-dm", "property"),
    (":snap-venice-mm-day-1300", "snapshot"),
    (":snap-catholic-mm-day-1000", "snapshot"),
    (":snap-jsc-dm-dawn-1602", "snapshot"),
]

#: (src, dst, predicate, kind, weight, t_from, t_to, attrs)
_EXTRA_EDGES: list[tuple[str, str, str, str | None, float | None, int | None, int | None, dict | None]] = [
    # --- lineage cluster: three cards hanging off one lineage node --------- #
    (CENTRAL_BANK, LINEAGE, ":hasLineage", None, 1.0, None, None, None),
    (FED, LINEAGE, ":hasLineage", None, 1.0, None, None, None),
    (BOE, LINEAGE, ":hasLineage", None, 1.0, None, None, None),
    # --- era property edges ------------------------------------------------ #
    (CHURCH, ":era-mm", ":holds-parent_machine", "parent_machine", 1.0, None, None, None),
    (VENICE, ":era-mm", ":holds-parent_machine", "parent_machine", 1.0, None, None, None),
    (JSC, ":era-dm", ":holds-parent_machine", "parent_machine", 1.0, None, None, None),
    (FED, ":era-dm", ":holds-parent_machine", "parent_machine", 1.0, None, None, None),
    (CENTRAL_BANK, ":era-dm", ":holds-parent_machine", "parent_machine", 1.0, None, None, None),
    (BOE, ":era-dm", ":holds-parent_machine", "parent_machine", 1.0, None, None, None),
    # --- a state variable shared across the MM/DM boundary ----------------- #
    (VENICE, STATEVAR, ":hasStateVar", None, 0.8, 1100, 1797, None),
    (JSC, STATEVAR, ":hasStateVar", None, 0.5, 1602, None, None),
    # --- snapshots and the era landmarks they sit in ----------------------- #
    (VENICE, ":snap-venice-mm-day-1300", ":hasSnapshot", None, 1.0, 1300, 1500, None),
    (CHURCH, ":snap-catholic-mm-day-1000", ":hasSnapshot", None, 1.0, 1000, 1400, None),
    (JSC, ":snap-jsc-dm-dawn-1602", ":hasSnapshot", None, 1.0, 1602, 1700, None),
    (":snap-venice-mm-day-1300", LANDMARK_MM_DAY, ":inLandmark", None, 1.0, 1300, 1500, None),
    (":snap-catholic-mm-day-1000", LANDMARK_MM_DAY, ":inLandmark", None, 1.0, 1000, 1400, None),
    (":snap-jsc-dm-dawn-1602", ":landmark-DM-dawn", ":inLandmark", None, 1.0, 1602, 1700, None),
]

PRIME_MOVERS: list[dict[str, Any]] = [
    {
        "id": "pm:trade_volume:compounding",
        "var": "trade_volume",
        "machine_ids": [VENICE, JSC],
        "trajectory_class": "compounding",
        "integrable": True,
        "doubling_estimate": 42.0,
        "limit_estimate": None,
        "confidence": 0.8,
        "sources": ["fixture"],
    },
    {
        "id": "pm:legitimacy:saturating",
        "var": "legitimacy",
        "machine_ids": [CHURCH],
        "trajectory_class": "saturating",
        "integrable": False,
        "doubling_estimate": None,
        "limit_estimate": 1.0,
        "confidence": 0.5,
        "sources": ["fixture"],
    },
]

TENSIONS: list[dict[str, Any]] = [
    {
        "id": "tn:venice:0001",
        "machines": [VENICE, CHURCH],
        "kind": "legitimacy_debt",
        "claim": "Venetian trade wealth outruns the legitimacy the Church can lend it.",
        "rupture_signal": "The Doge is deposed by a papal interdict.",
        "phase": "loading",
        "source_card": VENICE,
        "provenance": "card_heading",
    },
    {
        # Deliberately has no rupture signal — exercises the optional readout
        # hop at the end of causal_chain (§15.1: cannot arm a window).
        "id": "tn:jsc:0002",
        "machines": [JSC, FED],
        "kind": "coupling_divergence",
        "claim": "Equity liquidity diverges from the settlement layer beneath it.",
        "rupture_signal": None,
        "phase": "loading",
        "source_card": JSC,
        "provenance": "card_heading",
    },
    {
        "id": "tn:catholic:0003",
        "machines": [CHURCH, VENICE],
        "kind": "zombie_load_bearing",
        "claim": "Canon law still bears weight it no longer has the reach to carry.",
        "rupture_signal": "Open defiance of an interdict by a major republic.",
        "phase": "rupturing",
        "source_card": CHURCH,
        "provenance": "card_heading",
    },
    {
        # `latent` — must NOT be seeded by tension_dialectic, which filters to
        # loading|rupturing, nor joined by causal_chain, which wants loading.
        "id": "tn:fed:0004",
        "machines": [FED],
        "kind": "telos_flow_contradiction",
        "claim": "Price stability and full employment cannot both be the telos.",
        "rupture_signal": "A dual-mandate revision bill reaches the floor.",
        "phase": "latent",
        "source_card": FED,
        "provenance": "card_heading",
    },
]

BRIEFS: list[dict[str, Any]] = [
    {
        "id": "brief:DM:trade_volume:compounding",
        "prime_movers": ["pm:trade_volume:compounding"],
        "tensions": ["tn:jsc:0002"],
        "era_phase": "DM:dawn",
        "horizon_options": [10, 30, 75],
        "question": "What arms when tradeable equity outruns settlement?",
        "window": {"open": 2026, "close": 2056},
        "trigger_conditions": ["settlement latency exceeds trade latency"],
        "armed_fraction": 0.5,
        "rank": 1,
    },
]


def build_ontology_db(
    conn: duckdb.DuckDBPyConnection,
    *,
    with_ledger: bool = True,
    with_embeddings: bool = True,
) -> duckdb.DuckDBPyConnection:
    """Seed one connection with the shared corpus plus the WS7 additions.

    ``with_ledger=False`` and ``with_embeddings=False`` produce the two
    degradation cases the walker must survive without raising.
    """
    _seed_duckdb(conn)

    conn.execute(
        """
        INSERT INTO cards (
          id, name, description, class_or_instance, parent_machine,
          phase_in_parent, t_emerge, t_active_start, t_active_end,
          succeeded_by, succeeds, identity_lineage_id, currency_index,
          is_currently_active, payload
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            BOE,
            "Bank of England (1694)",
            "Chartered note-issuing bank; the lineage's first member.",
            "instance",
            "DM",
            "dawn",
            1690,
            1694,
            None,
            None,
            None,
            "lineage:us-central-banking",
            0.3,
            True,
            json.dumps({"id": BOE, "motor": "pull"}),
        ],
    )
    for uri, kind in _EXTRA_NODES:
        conn.execute(
            "INSERT INTO nodes (uri, kind, payload) VALUES (?, ?, ?)", [uri, kind, None]
        )
    for i, (src, dst, predicate, kind, weight, t_from, t_to, attrs) in enumerate(
        _EXTRA_EDGES
    ):
        conn.execute(
            """
            INSERT INTO edges (
              edge_id, src, dst, predicate, kind, weight, t_from, t_to,
              strength_samples, attrs
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                f"onto-edge-{i:03d}",
                src,
                dst,
                predicate,
                kind,
                weight,
                t_from,
                t_to,
                None,
                json.dumps(attrs) if attrs is not None else None,
            ],
        )

    if with_ledger:
        for ddl in LEDGER_DDL.values():
            conn.execute(ddl)
        _insert_ledger(conn, "prime_movers", PRIME_MOVERS, {"machine_ids", "sources"})
        _insert_ledger(conn, "tensions", TENSIONS, {"machines"})
        _insert_ledger(
            conn,
            "briefs",
            BRIEFS,
            {"prime_movers", "tensions", "horizon_options", "window", "trigger_conditions"},
        )

    if not with_embeddings:
        _strip_embeddings(conn)
    return conn


#: ``snapshots`` column order, for the round-trip in :func:`_strip_embeddings`.
_SNAPSHOT_COLUMNS = (
    "id",
    "card_id",
    "era",
    "phase",
    "year_from",
    "year_to",
    "regime",
    "state",
    "state_emb",
)


def _strip_embeddings(conn: duckdb.DuckDBPyConnection) -> None:
    """NULL out every vector column.

    DuckDB refuses to ``UPDATE`` a table referenced by a foreign key
    (``snapshots.card_id`` → ``cards.id``), so the snapshots are lifted out
    and put back around the update rather than the FK being dropped — the
    fixture stays schema-faithful.
    """
    saved = conn.execute(
        f"SELECT {', '.join(_SNAPSHOT_COLUMNS)} FROM snapshots ORDER BY id"
    ).fetchall()
    conn.execute("DELETE FROM snapshots")
    conn.execute(
        "UPDATE cards SET semantic_emb = NULL, state_emb = NULL, "
        "triple_emb = NULL, graph_emb_now = NULL, graph_emb_causal = NULL"
    )
    placeholders = ", ".join("?" for _ in _SNAPSHOT_COLUMNS)
    for row in saved:
        values = list(row)
        values[-1] = None  # snapshots.state_emb
        conn.execute(
            f"INSERT INTO snapshots ({', '.join(_SNAPSHOT_COLUMNS)}) "
            f"VALUES ({placeholders})",
            values,
        )


def _insert_ledger(
    conn: duckdb.DuckDBPyConnection,
    table: str,
    rows: list[dict[str, Any]],
    json_columns: set[str],
) -> None:
    if not rows:
        return
    columns = list(rows[0])
    quoted = ", ".join(f'"{c}"' for c in columns)
    placeholders = ", ".join("?" for _ in columns)
    for row in rows:
        conn.execute(
            f"INSERT INTO {table} ({quoted}) VALUES ({placeholders})",
            [
                json.dumps(row[c]) if c in json_columns else row[c]
                for c in columns
            ],
        )


# --------------------------------------------------------------------------- #
# Fixtures                                                                     #
# --------------------------------------------------------------------------- #


@pytest.fixture
def ontology_db():
    """The full synthetic corpus: cards + KG + ledger + embeddings."""
    conn = duckdb.connect(":memory:")
    try:
        yield build_ontology_db(conn)
    finally:
        conn.close()


@pytest.fixture
def ontology_db_twin():
    """A second, independently built copy — the determinism comparison target."""
    conn = duckdb.connect(":memory:")
    try:
        yield build_ontology_db(conn)
    finally:
        conn.close()


@pytest.fixture
def ontology_db_no_ledger():
    """Same KG, no ledger tables — the WS1-not-run degradation case."""
    conn = duckdb.connect(":memory:")
    try:
        yield build_ontology_db(conn, with_ledger=False)
    finally:
        conn.close()


@pytest.fixture
def ontology_db_no_embeddings():
    """Same KG, no vectors — the no-CF-credentials degradation case."""
    conn = duckdb.connect(":memory:")
    try:
        yield build_ontology_db(conn, with_embeddings=False)
    finally:
        conn.close()


# --------------------------------------------------------------------------- #
# Sanity checks on the fixture itself                                          #
# --------------------------------------------------------------------------- #


def test_fixture_has_the_shapes_the_grammars_need(ontology_db) -> None:
    counts = dict(
        ontology_db.execute(
            "SELECT predicate, count(*) FROM edges GROUP BY predicate"
        ).fetchall()
    )
    assert counts[":hasLineage"] == 3
    assert counts[":hasStateVar"] == 2
    assert counts[":hasSnapshot"] == 3
    assert counts[":inLandmark"] == 3
    assert counts[":coupledTo"] >= 4


def test_fixture_ledger_is_populated(ontology_db) -> None:
    assert ontology_db.execute("SELECT count(*) FROM prime_movers").fetchone()[0] == 2
    assert ontology_db.execute("SELECT count(*) FROM tensions").fetchone()[0] == 4
    phases = dict(
        ontology_db.execute("SELECT phase, count(*) FROM tensions GROUP BY 1").fetchall()
    )
    assert phases == {"loading": 2, "rupturing": 1, "latent": 1}


def test_degradation_fixtures_really_are_thin(
    ontology_db_no_ledger, ontology_db_no_embeddings
) -> None:
    with pytest.raises(duckdb.Error):
        ontology_db_no_ledger.execute("SELECT count(*) FROM tensions")
    populated = ontology_db_no_embeddings.execute(
        "SELECT count(*) FROM cards WHERE semantic_emb IS NOT NULL"
    ).fetchone()[0]
    assert populated == 0
