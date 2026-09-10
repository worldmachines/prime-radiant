"""`prime_radiant.checks` over a five-card defective fixture corpus.

Salvaged from the WS-G LadybugDB pilot's `tests/graph/` when the pilot was
deleted (decision D1, `docs/PLAN_PROVENANCE_AND_GRAPH.md` §6): the fixture and
the expected-violation list are the only corpus in the repo that exercises
every structural rule, so they outlive the experiment that produced them. The
Cypher-side tests were dropped with the pilot.

Why derive the fixture from a real card instead of hand-writing one: ``Machine``
has ~70 fields with cross-field validators, so a from-scratch fixture would be a
second (wrong) copy of the schema. The fixture deep-copies one real card as a
template and overrides only the fields the structural checks read — ids,
lifespans, ``parent_machine``, lineage, ``successor_of``, and the two coupling
lists — which keeps it schema-valid for free and keeps the diff readable.

The corpus is deliberately DEFECTIVE: it is built so every check fires at least
once. That matters because on the real 420-card corpus six of the eleven checks
return zero rows, and a green run over an empty set is not evidence of anything.

    fx-mm-alpha    MM 1000-1500  lineage:fx-a   the busy source card
    fx-mm-beta     MM 1200-1400  lineage:fx-b
    fx-dm-gamma    DM 1800-1900                 successor_of epsilon  (cycle)
    fx-dm-epsilon  DM 1850-1950                 successor_of gamma    (cycle)
    fx-lm-delta    LM 2000-None                 motor must be null for an LM card
"""

from __future__ import annotations

import copy
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from prime_radiant import checks
from prime_radiant.checks import row_key

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = REPO_ROOT / "data" / "01_raw" / "cards" / "venice-1500-maritime-trade.yaml"

MISSING_TARGET_INTRA = "machine:fx-missing-intra"
MISSING_TARGET_CROSS = "machine:fx-missing-cross"


# --------------------------------------------------------------------------- #
# The fixture corpus                                                           #
# --------------------------------------------------------------------------- #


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
    # is therefore unreachable through the card path;
    # `test_check5_fires_on_synthetic_objects` exercises it directly instead.
    # delta has 1 on-disk cross-era coupling -> check 6 lm_ge3_ondisk + lm_ge3_mm_dm.
    return [alpha, beta, gamma, epsilon, delta]


@pytest.fixture(scope="module")
def fixture_cards() -> list[dict]:
    return build_fixture_cards()


@pytest.fixture(scope="module")
def fixture_cards_dir(tmp_path_factory, fixture_cards) -> Path:
    """The fixture written out as a card directory the gate's loader can read."""
    d = tmp_path_factory.mktemp("fx-cards")
    for card in fixture_cards:
        stem = card["id"].split(":", 1)[1]
        (d / f"{stem}.yaml").write_text(
            yaml.safe_dump(card, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
    return d


@pytest.fixture(scope="module")
def fixture_index(fixture_cards_dir):
    return checks.load_index(fixture_cards_dir)


# --------------------------------------------------------------------------- #
# The expected violations — the specification of what the checks must find     #
# --------------------------------------------------------------------------- #

# (rule, src, coupling_id, dst) — every violation the fixture holds.
EXPECTED = {
    "gate_check2_arrow_of_time": {
        ("own_start", "machine:fx-mm-alpha", "coupling:fx-early", "machine:fx-mm-beta"),
        ("target_start", "machine:fx-mm-alpha", "coupling:fx-early", "machine:fx-mm-beta"),
    },
    "gate_check3_empty_window": {
        ("target_end", "machine:fx-mm-alpha", "coupling:fx-empty", "machine:fx-mm-beta"),
        # the wrong-era edge is dated 1800, after alpha's OWN t_active_end (1500):
        # the second side of the two-sided scan, which the 3.v gate never ran.
        ("own_end", "machine:fx-mm-alpha", "coupling:fx-wrong-era", "machine:fx-dm-gamma"),
    },
    "gate_check3_empty_window__no_exemption": {
        ("target_end", "machine:fx-mm-alpha", "coupling:fx-empty", "machine:fx-mm-beta"),
        ("own_end", "machine:fx-mm-alpha", "coupling:fx-wrong-era", "machine:fx-dm-gamma"),
        ("target_end", "machine:fx-mm-alpha", "coupling:fx-exempt", "machine:fx-mm-beta"),
    },
    "gate_check4_parent_machine": {
        ("intra_era_diff_parent", "machine:fx-mm-alpha", "coupling:fx-wrong-era",
         "machine:fx-dm-gamma"),
        ("cross_era_same_parent", "machine:fx-dm-gamma", "cross-era:fx-same-parent",
         "machine:fx-dm-epsilon"),
    },
    # Unreachable from a card: `kind` / `path_type` are non-optional enums, so a
    # cross-era coupling missing either fails the Pydantic round-trip long before
    # check 5 sees it. test_check5_fires_on_synthetic_objects covers it.
    "gate_check5_cross_era_kind_path_type": set(),
    "gate_check6_density": {
        ("dm_ge1_mm", "machine:fx-dm-gamma", None, None),
        ("dm_ge1_mm", "machine:fx-dm-epsilon", None, None),
        ("lm_ge3_ondisk", "machine:fx-lm-delta", None, None),
        ("lm_ge3_mm_dm", "machine:fx-lm-delta", None, None),
    },
    "gate_check10_dangling_targets": {
        ("intra", "machine:fx-mm-alpha", "coupling:fx-dangling", "machine:fx-missing-intra"),
        ("cross_era", "machine:fx-lm-delta", "cross-era:fx-dangling",
         "machine:fx-missing-cross"),
    },
    "handoff_inverted_window": {
        ("inverted_window", "machine:fx-mm-beta", "coupling:fx-inverted",
         "machine:fx-mm-alpha"),
    },
    "handoff_tool_set_evolution_newer_target": {
        ("target_newer_than_source", "machine:fx-mm-alpha", "coupling:fx-tse",
         "machine:fx-mm-beta"),
    },
    "validate_lineage_dag": {
        ("lineage_cycle", "machine:fx-dm-gamma", None, "machine:fx-dm-gamma"),
        ("lineage_cycle", "machine:fx-dm-epsilon", None, "machine:fx-dm-epsilon"),
    },
    "validate_lineage_temporal_order": {
        ("lineage_temporal_order", "machine:fx-dm-gamma", None, "machine:fx-dm-epsilon"),
    },
    "validate_tool_set_evolution_targets": {
        ("lineage_mismatch", "machine:fx-mm-alpha", "coupling:fx-tse",
         "machine:fx-mm-beta"),
    },
}

#: The one check no schema-valid card can trigger (see EXPECTED above).
UNREACHABLE_FROM_CARDS = {"gate_check5_cross_era_kind_path_type"}


def _keys(rows):
    return {row_key(r) for r in rows}


# --------------------------------------------------------------------------- #
# Tests                                                                        #
# --------------------------------------------------------------------------- #


def test_fixture_loads_five_cards(fixture_index):
    assert len(fixture_index) == 5


def test_every_check_fires(fixture_index):
    """No check may be vacuous on the fixture — that is the fixture's whole job.

    Agreement on an empty set is not evidence, and on the real corpus six of the
    eleven checks are empty."""
    results = checks.run_python_checks(fixture_index)
    empty = {n for n, rows in results.items() if not rows}
    assert empty == UNREACHABLE_FROM_CARDS, f"fixture does not exercise: {sorted(empty)}"


def test_violations_are_exactly_expected(fixture_index):
    results = checks.run_python_checks(fixture_index)
    assert set(results) == set(EXPECTED)
    for name, expected in EXPECTED.items():
        assert _keys(results[name]) == expected, name


def test_exemption_is_the_gates_own_rule():
    """The family-(2) rule is imported, not re-typed — and the local fallback
    mirror agrees with it on every kind the gate lists plus the token rule."""
    from prime_radiant._gate import (
        gate_module,
        is_inheritance_family,
        mirror_is_inheritance_family,
    )

    gate = gate_module()
    kinds = set(gate.INHERITANCE_FAMILY_KINDS) | {
        "enables", "anchors", "precedes", "instrument_of", "modelled_on",
        "hostile_inheritance", "tool_set_evolution_of", "", "weak_inheritance",
    }
    for k in kinds:
        assert is_inheritance_family(k) == gate.is_inheritance_family(k)
        assert mirror_is_inheritance_family(k) == gate.is_inheritance_family(k), k


def test_exemption_changes_only_the_exempt_edge(fixture_index):
    on = checks.check3_empty_window(fixture_index, apply_exemption=True)
    off = checks.check3_empty_window(fixture_index, apply_exemption=False)
    assert _keys(off) - _keys(on) == {
        ("target_end", "machine:fx-mm-alpha", "coupling:fx-exempt", "machine:fx-mm-beta")
    }


def test_check5_fires_on_synthetic_objects():
    """Gate check 5 is unreachable through a card (``kind`` / ``path_type`` are
    non-optional enums, so the round-trip rejects the card first). The check is
    still exercised here, on objects built by hand."""
    cec = SimpleNamespace(id="cross-era:x", target_id="machine:b", kind=None, path_type=None)
    card = SimpleNamespace(id="machine:a", couplings=[], cross_era_couplings=[cec])
    rows = checks.check5_cross_era_kind_path_type({"machine:a": card})
    assert _keys(rows) == {
        ("missing_kind", "machine:a", "cross-era:x", "machine:b"),
        ("missing_path_type", "machine:a", "cross-era:x", "machine:b"),
    }


def test_structured_rows_agree_with_the_real_gate(fixture_cards_dir, fixture_index):
    """The port must not drift from ``scripts/gate_cards.py``: the real gate's raw
    message counts per signature must equal the structured rows' counts."""
    results = checks.run_python_checks(fixture_index)
    assert (
        checks.structured_counts_by_signature(results)
        == checks.gate_message_counts(fixture_cards_dir)
    )
