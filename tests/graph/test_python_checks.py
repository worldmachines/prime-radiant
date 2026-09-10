"""The Python side of the pilot, over the five-card fixture corpus.

These assertions are the *specification* of the expected violations; the Cypher
suite is then held to the same list in ``test_constraints.py``. Nothing here
needs Ladybug, so the Python half of the pilot stays testable on a machine
where the wheel does not install.
"""

from __future__ import annotations

from prime_radiant.graph import python_checks
from prime_radiant.graph.compare import row_key

# (check name, rule, src, coupling_id, dst) — every violation the fixture holds.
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
    # check 5 sees it. test_constraints.py exercises both implementations on a
    # synthetic graph instead. See docs/GRAPH_PILOT_DECISION.md §5.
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


def _keys(rows):
    return {row_key(r) for r in rows}


def test_fixture_loads_five_cards(fixture_index):
    assert len(fixture_index) == 5


#: The one check no schema-valid card can trigger (see EXPECTED above).
UNREACHABLE_FROM_CARDS = {"gate_check5_cross_era_kind_path_type"}


def test_every_check_fires(fixture_index):
    """No check may be vacuous on the fixture — that is the fixture's whole job.

    Agreement on an empty set is not evidence, and on the real corpus six of the
    eleven checks are empty on both sides."""
    results = python_checks.run_python_checks(fixture_index)
    empty = {n for n, rows in results.items() if not rows}
    assert empty == UNREACHABLE_FROM_CARDS, f"fixture does not exercise: {sorted(empty)}"


def test_python_violations_are_exactly_expected(fixture_index):
    results = python_checks.run_python_checks(fixture_index)
    assert set(results) == set(EXPECTED)
    for name, expected in EXPECTED.items():
        assert _keys(results[name]) == expected, name


def test_exemption_is_the_gates_own_rule():
    """The family-(2) rule is imported, not re-typed — and the local fallback
    mirror agrees with it on every kind the gate lists plus the token rule."""
    from prime_radiant.graph._gate import gate_module, is_inheritance_family
    from prime_radiant.graph.ddl import mirror_is_inheritance_family

    gate = gate_module()
    kinds = set(gate.INHERITANCE_FAMILY_KINDS) | {
        "enables", "anchors", "precedes", "instrument_of", "modelled_on",
        "hostile_inheritance", "tool_set_evolution_of", "", "weak_inheritance",
    }
    for k in kinds:
        assert is_inheritance_family(k) == gate.is_inheritance_family(k)
        assert mirror_is_inheritance_family(k) == gate.is_inheritance_family(k), k


def test_exemption_changes_only_the_exempt_edge(fixture_index):
    on = python_checks.check3_empty_window(fixture_index, apply_exemption=True)
    off = python_checks.check3_empty_window(fixture_index, apply_exemption=False)
    assert _keys(off) - _keys(on) == {
        ("target_end", "machine:fx-mm-alpha", "coupling:fx-exempt", "machine:fx-mm-beta")
    }


def test_line_counts_cover_every_check():
    counts = python_checks.line_counts()
    assert set(counts) == set(python_checks.CHECKS)
    assert all(n > 0 for n in counts.values())
