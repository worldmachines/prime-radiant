"""Shared pytest fixtures.

The ``seeded_duckdb`` fixture builds an in-memory DuckDB matching the schema
in ``docs/CARD_TO_KG.md`` §11 and seeds 5 cards plus snapshots / edges /
nodes that exercise every query-tool code path:

- 2 currently-active cards (catholic-church, joint-stock-co)
- 1 defunct card (venice, t_active_end=1797)
- 1 lineage-split card (federal-reserve-1913 has a forward successor)
- 1 successor card (central-bank-fiat-post-nixon-1971)

A direct coupling chain ``venice → joint-stock-co → federal-reserve-1913``
gives ``causal_path`` a 3-step monotone-time route to find.

Embeddings are dummy vectors from ``numpy.random.default_rng(42)`` — the
goal is API contract, not semantic correctness.
"""

from __future__ import annotations

import json
from typing import Any

import duckdb
import numpy as np
import pytest

from prime_radiant import cf_workers


def pytest_configure(config: Any) -> None:
    # Registered here rather than in pyproject.toml so the marker travels with
    # the guard that reads it.
    config.addinivalue_line(
        "markers",
        "live: this test performs a real provider call and is exempt from the "
        "no-network guard in tests/conftest.py",
    )


@pytest.fixture(autouse=True)
def _no_live_provider_calls(monkeypatch, request):
    """Fail loudly rather than quietly billing a provider mid-test-run.

    Learned the hard way: ``tests/test_trunk_cli.py`` asserted that
    ``--head prediction`` exits 3 with a "not built" message. The day the
    prediction head landed, that test stopped raising and instead ran a **live
    Gemma turn** over the real corpus — an assertion about the registry turned
    into a network call because nothing in the suite forbade one.

    So the suite forbids one. Every test runs with
    :func:`prime_radiant.cf_workers._post` replaced by a raiser; the whole
    reasoning and embedding surface funnels through it, so this one patch
    covers ``chat_with_tools``, ``embed_batch`` and anything built on them. A
    test that genuinely wants the live path marks itself ``@pytest.mark.live``.
    """
    if request.node.get_closest_marker("live"):
        return

    def _refuse(model: str, payload: dict, timeout: Any = None) -> dict:
        raise AssertionError(
            "a test tried to make a live Cloudflare Workers AI call "
            f"(model={model!r}). Use FakeAdapter, or mark the test "
            "@pytest.mark.live if it really must go out."
        )

    monkeypatch.setattr(cf_workers, "_post", _refuse)

# --- DDL (kept in sync with src/prime_radiant/kg/init_db.py) ---------------- #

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
  payload               JSON,
  semantic_emb          FLOAT[768],
  state_emb             FLOAT[53],
  triple_emb            FLOAT[128],
  graph_emb_now         FLOAT[64],
  graph_emb_causal      FLOAT[64]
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
  state                 JSON,
  state_emb             FLOAT[53]
);
"""

_EDGES_DDL = """
CREATE TABLE edges (
  edge_id               VARCHAR PRIMARY KEY,
  src                   VARCHAR,
  dst                   VARCHAR,
  predicate             VARCHAR,
  kind                  VARCHAR,
  weight                FLOAT,
  t_from                INTEGER,
  t_to                  INTEGER,
  strength_samples      JSON,
  attrs                 JSON
);
"""

_NODES_DDL = """
CREATE TABLE nodes (
  uri                   VARCHAR PRIMARY KEY,
  kind                  VARCHAR,
  payload               JSON
);
"""

# Card fixtures. Each entry is the column dict; embeddings are filled in
# below from a deterministic RNG.
_CARDS: list[dict[str, Any]] = [
    {
        "id": "machine:catholic-church",
        "name": "Catholic Church",
        "description": "Universal church bureaucracy.",
        "class_or_instance": "class",
        "parent_machine": "MM",
        "phase_in_parent": "day",
        "t_emerge": 100,
        "t_active_start": 300,
        "t_active_end": None,
        "succeeded_by": None,
        "succeeds": None,
        "identity_lineage_id": "lineage:catholic-church",
        "currency_index": 0.9,
        "is_currently_active": True,
    },
    {
        "id": "machine:venice-1500-maritime-trade",
        "name": "Venice Maritime Trade",
        "description": "Mediterranean entrepot.",
        "class_or_instance": "instance",
        "parent_machine": "MM",
        "phase_in_parent": "dusk",
        "t_emerge": 1000,
        "t_active_start": 1100,
        "t_active_end": 1797,
        "succeeded_by": None,
        "succeeds": None,
        "identity_lineage_id": "lineage:venetian-trade",
        "currency_index": 0.0,
        "is_currently_active": False,
    },
    {
        "id": "machine:joint-stock-co-1602",
        "name": "Joint-Stock Company",
        "description": "Tradeable equity vehicle.",
        "class_or_instance": "class",
        "parent_machine": "DM",
        "phase_in_parent": "dawn",
        "t_emerge": 1580,
        "t_active_start": 1602,
        "t_active_end": None,
        "succeeded_by": None,
        "succeeds": None,
        "identity_lineage_id": "lineage:corporate-finance",
        "currency_index": 0.85,
        "is_currently_active": True,
    },
    {
        "id": "machine:federal-reserve-1913",
        "name": "Federal Reserve (1913)",
        "description": "Original Fed system.",
        "class_or_instance": "instance",
        "parent_machine": "DM",
        "phase_in_parent": "day",
        "t_emerge": 1907,
        "t_active_start": 1913,
        "t_active_end": None,
        # Forward successor → is_currently_active=False per §8.2.
        "succeeded_by": "machine:central-bank-fiat-post-nixon-1971",
        "succeeds": None,
        "identity_lineage_id": "lineage:us-central-banking",
        "currency_index": 0.4,
        "is_currently_active": False,
    },
    {
        "id": "machine:central-bank-fiat-post-nixon-1971",
        "name": "Post-Nixon Fiat Central Banking",
        "description": "Successor regime to the 1913 Fed.",
        "class_or_instance": "class",
        "parent_machine": "DM",
        "phase_in_parent": "day",
        "t_emerge": 1971,
        "t_active_start": 1971,
        "t_active_end": None,
        "succeeded_by": None,
        "succeeds": "machine:federal-reserve-1913",
        "identity_lineage_id": "lineage:us-central-banking",
        "currency_index": 0.95,
        "is_currently_active": True,
    },
]

_CARD_PAYLOAD_EXTRAS: dict[str, dict[str, Any]] = {
    "machine:catholic-church": {
        "motor": "pull",
        "state_variables": [{"name": "legitimacy", "value": 0.9}],
    },
    "machine:venice-1500-maritime-trade": {
        "motor": "push",
        "state_variables": [{"name": "trade_volume", "value": 0.8}],
    },
    "machine:joint-stock-co-1602": {
        "motor": "push",
        "state_variables": [{"name": "capital_mobility", "value": 0.7}],
    },
    "machine:federal-reserve-1913": {
        "motor": "pull",
        "state_variables": [{"name": "monetary_authority", "value": 0.85}],
    },
    "machine:central-bank-fiat-post-nixon-1971": {
        "motor": "pull",
        "state_variables": [{"name": "monetary_authority", "value": 0.95}],
    },
}

_SNAPSHOTS: list[dict[str, Any]] = [
    {
        "id": ":snap-venice-mm-day-1300",
        "card_id": "machine:venice-1500-maritime-trade",
        "era": "MM",
        "phase": "day",
        "year_from": 1300,
        "year_to": 1500,
        "regime": "expansion",
        "state": {"trade_volume": 0.6},
    },
    {
        "id": ":snap-venice-mm-dusk-1500",
        "card_id": "machine:venice-1500-maritime-trade",
        "era": "MM",
        "phase": "dusk",
        "year_from": 1500,
        "year_to": 1797,
        "regime": "decline",
        "state": {"trade_volume": 0.8},
    },
    {
        "id": ":snap-catholic-mm-day-1000",
        "card_id": "machine:catholic-church",
        "era": "MM",
        "phase": "day",
        "year_from": 1000,
        "year_to": 1400,
        "regime": "consolidation",
        "state": {"legitimacy": 0.9},
    },
    {
        "id": ":snap-jsc-dm-dawn-1602",
        "card_id": "machine:joint-stock-co-1602",
        "era": "DM",
        "phase": "dawn",
        "year_from": 1602,
        "year_to": 1700,
        "regime": "emergence",
        "state": {"capital_mobility": 0.5},
    },
]

# Edges. Format: (src, dst, predicate, kind, weight, t_from, t_to, attrs).
_EDGES: list[tuple[str, str, str, str | None, float | None, int | None, int | None, dict | None]] = [
    # Coupling chain that gives causal_path a real route.
    ("machine:venice-1500-maritime-trade", "machine:joint-stock-co-1602",
     ":coupledTo", "organizational", 0.7, 1500, 1700, None),
    ("machine:joint-stock-co-1602", "machine:federal-reserve-1913",
     ":coupledTo", "material", 0.8, 1913, None, None),
    # Bidirectional coupling between venice and the church.
    ("machine:venice-1500-maritime-trade", "machine:catholic-church",
     ":coupledTo", "information", 0.5, 1300, 1500, None),
    ("machine:catholic-church", "machine:venice-1500-maritime-trade",
     ":coupledTo", "material", 0.6, 1300, 1500, None),
    # Cross-era coupling exercising the alternate predicate.
    ("machine:joint-stock-co-1602", "machine:catholic-church",
     ":crossEraCoupledTo", "legitimation", 0.4, 1602, 1700,
     {"path_type": "institutional", "observable_signal": "papal_charter"}),
    # Lineage links.
    ("machine:federal-reserve-1913", "machine:central-bank-fiat-post-nixon-1971",
     ":succeededBy", None, 1.0, 1971, None, {"succession_type": "policy_shift"}),
    ("machine:central-bank-fiat-post-nixon-1971", "machine:federal-reserve-1913",
     ":succeeds", None, 1.0, 1971, None, {"succession_type": "policy_shift"}),
    # Property edges (motor / place).
    ("machine:catholic-church", ":motor-pull", ":hasMotor", None, 1.0, None, None, None),
    ("machine:venice-1500-maritime-trade", ":motor-push", ":hasMotor", None, 1.0, None, None, None),
    ("machine:joint-stock-co-1602", ":motor-push", ":hasMotor", None, 1.0, None, None, None),
    ("machine:federal-reserve-1913", ":motor-pull", ":hasMotor", None, 1.0, None, None, None),
    ("machine:catholic-church", ":place-rome", ":hasPlace", None, 1.0, None, None, None),
    ("machine:venice-1500-maritime-trade", ":place-mediterranean", ":hasPlace", None, 1.0, None, None, None),
    ("machine:joint-stock-co-1602", ":place-amsterdam", ":hasPlace", None, 1.0, None, None, None),
]

_NODES: list[tuple[str, str, dict | None]] = [
    ("machine:catholic-church", "card", None),
    ("machine:venice-1500-maritime-trade", "card", None),
    ("machine:joint-stock-co-1602", "card", None),
    ("machine:federal-reserve-1913", "card", None),
    ("machine:central-bank-fiat-post-nixon-1971", "card", None),
    (":motor-pull", "property", None),
    (":motor-push", "property", None),
    (":place-rome", "place", None),
    (":place-mediterranean", "place", None),
    (":place-amsterdam", "place", None),
]


def _rand_vec(rng: np.random.Generator, n: int) -> list[float]:
    return rng.standard_normal(n).astype(float).tolist()


def _seed_duckdb(conn: "duckdb.DuckDBPyConnection") -> None:
    conn.execute("INSTALL vss;")
    conn.execute("LOAD vss;")
    for ddl in (_CARDS_DDL, _SNAPSHOTS_DDL, _EDGES_DDL, _NODES_DDL):
        conn.execute(ddl)

    rng = np.random.default_rng(42)
    for card in _CARDS:
        payload = {**card, **_CARD_PAYLOAD_EXTRAS.get(card["id"], {})}
        conn.execute(
            """
            INSERT INTO cards (
              id, name, description, class_or_instance, parent_machine,
              phase_in_parent, t_emerge, t_active_start, t_active_end,
              succeeded_by, succeeds, identity_lineage_id, currency_index,
              is_currently_active, payload, semantic_emb, state_emb,
              triple_emb, graph_emb_now, graph_emb_causal
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                card["id"], card["name"], card["description"],
                card["class_or_instance"], card["parent_machine"],
                card["phase_in_parent"], card["t_emerge"],
                card["t_active_start"], card["t_active_end"],
                card["succeeded_by"], card["succeeds"],
                card["identity_lineage_id"], card["currency_index"],
                card["is_currently_active"], json.dumps(payload),
                _rand_vec(rng, 768), _rand_vec(rng, 53),
                _rand_vec(rng, 128), _rand_vec(rng, 64),
                _rand_vec(rng, 64),
            ],
        )

    for snap in _SNAPSHOTS:
        conn.execute(
            """
            INSERT INTO snapshots (
              id, card_id, era, phase, year_from, year_to, regime, state, state_emb
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                snap["id"], snap["card_id"], snap["era"], snap["phase"],
                snap["year_from"], snap["year_to"], snap["regime"],
                json.dumps(snap["state"]), _rand_vec(rng, 53),
            ],
        )

    for i, (src, dst, predicate, kind, weight, t_from, t_to, attrs) in enumerate(_EDGES):
        conn.execute(
            """
            INSERT INTO edges (
              edge_id, src, dst, predicate, kind, weight, t_from, t_to,
              strength_samples, attrs
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                f"edge-{i:03d}", src, dst, predicate, kind, weight,
                t_from, t_to, None,
                json.dumps(attrs) if attrs is not None else None,
            ],
        )

    for uri, kind, payload in _NODES:
        conn.execute(
            "INSERT INTO nodes (uri, kind, payload) VALUES (?, ?, ?)",
            [uri, kind, json.dumps(payload) if payload is not None else None],
        )


#: Name of the fake head :func:`unbuilt_head` injects. Deliberately not a
#: plausible future head name — nothing should ever build it.
UNBUILT_HEAD_NAME = "_test_unbuilt"


@pytest.fixture
def unbuilt_head(monkeypatch) -> str:
    """Inject a permanently-unbuilt head into the registry, and yield its name.

    Tests about *how the trunk refuses an unbuilt head* must not use a real
    head as their example. Every real one lands eventually, and when it does
    the assertion silently inverts — ``prediction`` did exactly that, and the
    CLI test that named it went from asserting an exit code to making a live
    Gemma call. A fake spec cannot land.
    """
    from prime_radiant.trunk import heads as trunk_heads

    monkeypatch.setitem(
        trunk_heads.HEADS,
        UNBUILT_HEAD_NAME,
        trunk_heads.HeadSpec(
            name=UNBUILT_HEAD_NAME,
            summary="test double for an unbuilt head",
            missing_dependency=(
                "WS-NEVER — a workstream that exists only in tests/conftest.py"
            ),
        ),
    )
    return UNBUILT_HEAD_NAME


@pytest.fixture
def seeded_duckdb() -> "duckdb.DuckDBPyConnection":
    """In-memory DuckDB with 5 cards / 4 snapshots / 14 edges / 10 nodes seeded.

    Per-test instance — each test gets a fresh connection so writes don't
    leak between tests.
    """
    conn = duckdb.connect(":memory:")
    try:
        _seed_duckdb(conn)
        yield conn
    finally:
        conn.close()
