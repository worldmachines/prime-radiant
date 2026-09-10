"""A five-card fixture corpus for the graph pilot.

Why derive it from a real card instead of hand-writing one: ``Machine`` has
~70 fields with cross-field validators, so a from-scratch fixture would be a
second (wrong) copy of the schema. The fixture deep-copies one real card as a
template and overrides only the fields the structural checks read — ids,
lifespans, ``parent_machine``, lineage, ``successor_of``, and the two coupling
lists — which keeps it schema-valid for free and keeps the diff readable.

The corpus is deliberately DEFECTIVE: it is built so every constraint in the
suite fires at least once. That matters because on the real 420-card corpus six
of the eleven checks return zero rows on both sides, and agreement on an empty
set is not evidence of anything.

    fx-mm-alpha    MM 1000-1500  lineage:fx-a   the busy source card
    fx-mm-beta     MM 1200-1400  lineage:fx-b
    fx-dm-gamma    DM 1800-1900                 successor_of epsilon  (cycle)
    fx-dm-epsilon  DM 1850-1950                 successor_of gamma    (cycle)
    fx-lm-delta    LM 2000-None                 motor must be null for an LM card
"""

from __future__ import annotations

import copy
import warnings
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = REPO_ROOT / "data" / "01_raw" / "cards" / "venice-1500-maritime-trade.yaml"

MISSING_TARGET_INTRA = "machine:fx-missing-intra"
MISSING_TARGET_CROSS = "machine:fx-missing-cross"


def _coupling(cid, target, kind, window=None, **extra):
    c = {
        "id": cid,
        "target_id": target,
        "kind": kind,
        "strength": 0.5,
        "canon_flag": "[CANON]",
        "confidence": 0.8,
        "causal_kind": "structural",
        "wave_source": "fixture",
    }
    if window is not None:
        c["temporal_window"] = list(window)
    c.update(extra)
    return c


def _cec(cid, target, kind, path_type, window=None, **extra):
    c = {
        "id": cid,
        "target_id": target,
        "kind": kind,
        "path_type": path_type,
        "strength": 0.5,
        "canon_flag": "[CANON]",
        "confidence": 0.8,
        "causal_kind": "structural",
        "observable_signal": "fixture edge",
        "wave_source": "fixture",
    }
    if window is not None:
        c["temporal_window"] = list(window)
    c.update(extra)
    return c


def _base(template: dict, stem: str, name: str, era: str, start, end, **over) -> dict:
    card = copy.deepcopy(template)
    card.update({
        "id": f"machine:{stem}",
        "name": name,
        "parent_machine": era,
        "t_emerge": (start - 50) if start is not None else None,
        "t_active_start": start,
        "t_active_end": end,
        "identity_lineage_id": None,
        "successor_of": None,
        "couplings": [],
        "cross_era_couplings": [],
        "phase_snapshots": [],
        "notable_instances": [],
    })
    if era == "LM":
        # gate check 7: an LM card must have motor=null.
        card["motor"] = None
        card["phase_in_parent"] = "dawn"
        card["world_machine_phase"] = "dawn"
    card.update(over)
    return card


def build_fixture_cards() -> list[dict]:
    """The five defective cards, as raw YAML-shaped dicts."""
    template = yaml.safe_load(TEMPLATE.read_text(encoding="utf-8"))

    alpha = _base(template, "fx-mm-alpha", "Fixture Alpha (MM)", "MM", 1000, 1500,
                  identity_lineage_id="lineage:fx-a")
    beta = _base(template, "fx-mm-beta", "Fixture Beta (MM)", "MM", 1200, 1400,
                 identity_lineage_id="lineage:fx-b")
    # §12.1.11: successor_of drags in five lineage fields or the card will not
    # round-trip. The cycle gamma -> epsilon -> gamma is what validate_lineage_dag
    # and validate_lineage_temporal_order are here to catch.
    lineage = {
        "identity_lineage_id": "lineage:fx-dm",
        "succession_type": "adaptation",
        "typology_break_pattern": ["substrate_replacement"],
        "succession_date_range": [1840, 1860],
        "lineage_substrate": "institutional",
    }
    gamma = _base(template, "fx-dm-gamma", "Fixture Gamma (DM)", "DM", 1800, 1900,
                  successor_of=["machine:fx-dm-epsilon"], **lineage)
    epsilon = _base(template, "fx-dm-epsilon", "Fixture Epsilon (DM)", "DM", 1850, 1950,
                    successor_of=["machine:fx-dm-gamma"], **lineage)
    delta = _base(template, "fx-lm-delta", "Fixture Delta (LM)", "LM", 2000, None)

    alpha["couplings"] = [
        # check 2, both rules: 900 predates alpha's own start AND beta's.
        _coupling("coupling:fx-early", "machine:fx-mm-beta", "enables", (900, 1400)),
        # check 3, rule target_end: 1450 postdates beta's t_active_end (1400).
        # (1450 <= alpha's own end 1500, so `own_end` does not fire.)
        _coupling("coupling:fx-empty", "machine:fx-mm-beta", "enables", (1450, None)),
        # family (2): identical window, exempt kind — fires ONLY without the exemption.
        _coupling("coupling:fx-exempt", "machine:fx-mm-beta", "descends_from", (1450, None)),
        # check 4, rule intra_era_diff_parent: an MM card intra-coupling to a DM card.
        _coupling("coupling:fx-wrong-era", "machine:fx-dm-gamma", "enables", (1800, None)),
        # check 10, rule intra.
        _coupling("coupling:fx-dangling", MISSING_TARGET_INTRA, "enables", (1100, None)),
        # tool_set_evolution_of: target is NEWER (beta 1200 > alpha 1000) and does
        # not share alpha's identity_lineage_id -> two checks, one edge.
        _coupling("coupling:fx-tse", "machine:fx-mm-beta", "tool_set_evolution_of",
                  (1200, None)),
    ]
    beta["couplings"] = [
        # handoff_inverted_window: t_from 1400 > t_to 1300.
        _coupling("coupling:fx-inverted", "machine:fx-mm-alpha", "enables", (1400, 1300)),
    ]
    # check 4, rule cross_era_same_parent: DM -> DM across the cross-era list.
    # gamma therefore also has 0 cross-era couplings to MM -> check 6 dm_ge1_mm.
    gamma["cross_era_couplings"] = [
        _cec("cross-era:fx-same-parent", "machine:fx-dm-epsilon", "substrate_provision",
             "technological", (1850, None)),
    ]
    # epsilon: no cross-era couplings at all -> check 6 dm_ge1_mm as well.
    delta["cross_era_couplings"] = [
        # check 10, rule cross_era.
        _cec("cross-era:fx-dangling", MISSING_TARGET_CROSS, "substrate_provision",
             "technological", (2000, None)),
    ]
    # NOTE: no fixture card can exercise gate check 5. `CrossEraCoupling.kind` and
    # `.path_type` are NON-optional enums in schema.py, so a card missing either
    # fails the Pydantic round-trip (check 1) and never reaches check 5. The check
    # is therefore unreachable through the card path; `test_constraints.py` proves
    # both sides still implement it, on a synthetic graph built straight from
    # triples. Recorded in docs/GRAPH_PILOT_DECISION.md §5.
    # delta has 1 on-disk cross-era coupling -> check 6 lm_ge3_ondisk + lm_ge3_mm_dm.
    return [alpha, beta, gamma, epsilon, delta]


@pytest.fixture(scope="session")
def fixture_cards() -> list[dict]:
    return build_fixture_cards()


@pytest.fixture(scope="session")
def fixture_cards_dir(tmp_path_factory, fixture_cards) -> Path:
    """The fixture written out as a card directory the gate's loader can read."""
    d = tmp_path_factory.mktemp("fx-cards")
    for card in fixture_cards:
        stem = card["id"].split(":", 1)[1]
        (d / f"{stem}.yaml").write_text(
            yaml.safe_dump(card, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
    return d


@pytest.fixture(scope="session")
def fixture_triples(fixture_cards) -> list[tuple]:
    from prime_radiant.kg.shred import shred_cards_to_triples

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return shred_cards_to_triples(fixture_cards, alias_maps={})


@pytest.fixture(scope="session")
def fixture_index(fixture_cards_dir):
    from prime_radiant.graph import python_checks

    return python_checks.load_index(fixture_cards_dir)


@pytest.fixture(scope="session")
def fixture_graph(tmp_path_factory, fixture_triples):
    """``(db, conn)`` over a Ladybug graph built from the fixture shred."""
    ladybug = pytest.importorskip("ladybug")
    from prime_radiant.graph import connect
    from prime_radiant.graph.loader import build_graph

    db_path = tmp_path_factory.mktemp("fx-graph") / "fixture.lbug"
    build_graph(fixture_triples, db_path)
    db, conn = connect(db_path, read_only=True)
    assert ladybug.__version__
    yield conn
    conn.close()
    db.close()
