"""Negative tests for every §12.1 hard invariant + P29-aware enum-confusion
errors + the positive alias test.

Each test constructs a minimum card that violates exactly one rule and
asserts Pydantic raises. The helpers below provide a baseline valid card
that each test mutates by exactly one field.
"""

from __future__ import annotations

import warnings
from typing import Any

import pytest
from pydantic import ValidationError

from prime_radiant import (
    CrossCardValidationError,
    Machine,
    MachineCardWarning,
    SourceCitation,
    StateVariable,
    Throughput,
    validate_card_collection,
)


# --------------------------------------------------------------------------- #
# Helpers                                                                     #
# --------------------------------------------------------------------------- #


def _src(**over):
    base = {"author": "Test Author", "work": "Test Work"}
    base.update(over)
    return SourceCitation(**base)


def _sv(name="regime", value="chaotic", **over):
    base = {
        "name": name,
        "value": value,
        "canon_flag": "[CANON]",
        "sources": [_src()],
        "wave_source": "wave-test",
    }
    base.update(over)
    return StateVariable(**base)


def _tp(name="generic", flow_type="matter", **over):
    base = {
        "name": name,
        "flow_type": flow_type,
        "canon_flag": "[CANON]",
        "sources": [_src()],
    }
    base.update(over)
    return Throughput(**base)


def _mm_card(**over) -> dict[str, Any]:
    """A baseline MM card as a kwargs dict (so tests can mutate one field)."""
    d = {
        "id": "machine:test-mm",
        "name": "Test MM",
        "description": "test card",
        "lifecycle_status": "proposed",
        "wave_source": "test",
        "canon_flag": "[CANON]",
        "sources": [_src()],
        "machine_type": "corporeal",
        "substrate": ["social"],
        "plasticity": "rigid",
        "has_interiority": True,
        "actant_type": "organization",
        "parent_machine": "MM",
        "phase_in_parent": "day",
        "world_machine_phase": "day",
        "pace_layer": "commerce",
        "regime": "complicated",
        "machine_lifespan": 250,
        "motor": "pull",
        "t_active_start": 1500,
        "inputs": [_tp("in")],
        "outputs": [_tp("out")],
        "state_variables": [_sv()],
    }
    d.update(over)
    return d


def _lm_card(**over) -> dict[str, Any]:
    d = _mm_card()
    d.update(
        id="machine:test-lm",
        parent_machine="LM",
        phase_in_parent="dawn",
        world_machine_phase="dawn",
        pace_layer="nature",
        regime="chaotic",
        machine_lifespan=300,
        motor=None,
        t_active_start=2020,
    )
    d.update(over)
    return d


def _suppress_warns():
    warnings.simplefilter("ignore", MachineCardWarning)


def _build_card(d: dict[str, Any]) -> Machine:
    return Machine.model_validate(d)


# --------------------------------------------------------------------------- #
# §12.1 — Hard invariants (16 negative cases)                                 #
# --------------------------------------------------------------------------- #


def test_neg_01_lm_card_with_motor_push():
    """Rule §12.1.2 — LM cards MUST set motor=null."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"LM machines"):
        _build_card(_lm_card(motor="push"))


def test_neg_02_is_place_and_is_path_both_true():
    """Rule §12.1.1 — is_place XOR is_path."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"is_place=true AND is_path=true"):
        _build_card(_mm_card(is_place=True, is_path=True))


def test_neg_03_cross_era_coupling_between_two_mm():
    """Rule §12.1.6 (cross-card) — CrossEraCoupling target's parent_machine
    must differ from source's."""
    _suppress_warns()
    # Both cards MM. The intra-card validator can't catch this; the
    # cross-card validator does.
    mm_a = _build_card(
        _mm_card(
            id="machine:mm-a",
            cross_era_couplings=[
                {
                    "id": "cec:mm-a-to-mm-b",
                    "target_id": "machine:mm-b",
                    "kind": "substrate_provision",
                    "path_type": "semiotic",
                    "temporal_window": [1500, 1700],
                    "strength": 0.7,
                    "confidence": 0.7,
                    "canon_flag": "[CANON]",
                    "wave_source": "test",
                }
            ],
        )
    )
    mm_b = _build_card(_mm_card(id="machine:mm-b"))
    with pytest.raises(CrossCardValidationError, match=r"§12.1.6.*DIFFERENT parent_machine"):
        validate_card_collection([mm_a, mm_b])


def test_neg_04_cross_era_coupling_low_confidence_canon_flag():
    """Rule §12.1.7 — CrossEraCoupling.confidence < 0.5 ⟹ canon_flag must
    include [EXTRAP]."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"confidence=0.3.*§12.1.7"):
        _build_card(
            _mm_card(
                cross_era_couplings=[
                    {
                        "id": "cec:low-conf",
                        "target_id": "machine:dm-target",
                        "kind": "adapted_inheritance",
                        "path_type": "semiotic",
                        "temporal_window": [1900, 2000],
                        "strength": 0.5,
                        "confidence": 0.3,
                        "canon_flag": "[CANON]",
                        "wave_source": "test",
                    }
                ]
            )
        )


def test_neg_05_place_with_empty_flows_in():
    """Rule §12.1.9 — Place: flows_in non-empty (Massey identity-by-touch)."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"flows_in non-empty"):
        _build_card(
            _mm_card(
                is_place=True,
                flows_in=[],
                flows_out=["machine:downstream"],
                local_time_rate=1.0,
                place_subtype="polity",
            )
        )


def test_neg_06_place_with_empty_flows_out():
    """Rule §12.1.9 — Place: flows_out non-empty."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"flows_out non-empty"):
        _build_card(
            _mm_card(
                is_place=True,
                flows_in=["machine:upstream"],
                flows_out=[],
                local_time_rate=1.0,
                place_subtype="polity",
            )
        )


def test_neg_07_path_with_no_source_id():
    """Rule §12.1.10 — Path: source_id, target_id, path_type required."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"missing required field.*source_id"):
        _build_card(
            _mm_card(
                is_path=True,
                # source_id omitted; target_id and path_type set
                target_id="machine:somewhere",
                path_type="semiotic",
            )
        )


def test_neg_08_successor_of_without_identity_lineage_id():
    """Rule §12.1.11 — successor_of non-empty ⟹ 5 lineage fields required."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"successor_of.*identity_lineage_id"):
        _build_card(
            _mm_card(
                successor_of=["machine:predecessor"],
                # identity_lineage_id, succession_type, etc. all omitted
            )
        )


def test_neg_09_lineage_cycle_cross_card():
    """Rule §12.1.13 — DAG acyclicity. A→B→A successor edges."""
    _suppress_warns()
    a = _build_card(
        _mm_card(
            id="machine:a",
            t_active_start=1500,
            successor_of=["machine:b"],
            identity_lineage_id="cycle-test",
            succession_type="adaptation",
            succession_date_range=[1500, 1600],
            typology_break_pattern=["substrate_addition", "coupling_typology_shift"],
            lineage_substrate="hybrid",
        )
    )
    b = _build_card(
        _mm_card(
            id="machine:b",
            t_active_start=1500,
            successor_of=["machine:a"],
            identity_lineage_id="cycle-test",
            succession_type="adaptation",
            succession_date_range=[1500, 1600],
            typology_break_pattern=["substrate_addition", "coupling_typology_shift"],
            lineage_substrate="hybrid",
        )
    )
    with pytest.raises(CrossCardValidationError, match=r"DAG cycle"):
        validate_card_collection([a, b])


def test_class_card_false_without_class_parent_id_is_legal():
    """Rule §12.1.12, RELAXED 2026-09-10 (SMOKE-REPORT-3w §A3).

    This was `test_neg_10`: `class_card=false` used to require a
    `class_parent_id`. It forced an author with a singular machine and no class
    card on disk to write `class_card: true`, which made the field mean "has a
    class parent on disk" rather than "is a class". An instance with no parent
    is now the correct encoding for that case.
    """
    _suppress_warns()
    card = _build_card(_mm_card(class_card=False))
    assert card.class_card is False and card.class_parent_id is None
    # the back-reference still round-trips when the class card DOES exist
    parented = _build_card(_mm_card(class_card=False, class_parent_id="machine:x-class"))
    assert parented.class_parent_id == "machine:x-class"


def test_neg_11_state_variable_name_not_in_registry():
    """Rule §12.1.4 — StateVariable.name must be canonical or aliased."""
    with pytest.raises(ValidationError, match=r"is not in CANONICAL_STATE_VARIABLE_NAMES"):
        StateVariable(
            name="invented_metric",
            value=1.0,
            canon_flag="[CANON]",
            sources=[_src()],
            wave_source="test",
        )


def test_neg_12_temporal_rate_zero():
    """Rule §12.1.15 — temporal_rate > 0 if set."""
    _suppress_warns()
    # Pydantic Field(ge=0.001) raises an Annotated validation error rather than
    # the model_validator. Both are acceptable per the spec — the point is
    # that 0 is rejected.
    with pytest.raises(ValidationError):
        _build_card(_mm_card(temporal_rate=0))


def test_neg_13_t_active_end_before_t_active_start():
    """Rule §12.1.12/14 — t_active_end > t_active_start if both set."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"t_active_end.*must be > t_active_start"):
        _build_card(_mm_card(t_active_start=1500, t_active_end=1499))


def test_neg_14_cross_era_coupling_missing_path_type():
    """Rule §12.1.16 — CrossEraCoupling path_type AND kind both required."""
    _suppress_warns()
    # path_type missing → Pydantic field-level required error
    with pytest.raises(ValidationError, match=r"path_type"):
        _build_card(
            _mm_card(
                cross_era_couplings=[
                    {
                        "id": "cec:no-path",
                        "target_id": "machine:dm-target",
                        "kind": "substrate_provision",
                        # path_type omitted
                        "temporal_window": [1900, 2000],
                        "strength": 0.7,
                        "confidence": 0.7,
                        "canon_flag": "[CANON]",
                        "wave_source": "test",
                    }
                ]
            )
        )


def test_neg_15_p29_succession_value_on_cross_era_coupling_kind():
    """§3.4 — `substitution` is a SuccessionType (§11.20); on a
    CrossEraCoupling.kind it should raise with a P29-aware message."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"P29 pitfall.*SuccessionType.*CrossEraCouplingKind"):
        _build_card(
            _mm_card(
                cross_era_couplings=[
                    {
                        "id": "cec:p29-confusion",
                        "target_id": "machine:dm-target",
                        "kind": "substitution",  # WRONG enum
                        "path_type": "semiotic",
                        "temporal_window": [1900, 2000],
                        "strength": 0.7,
                        "confidence": 0.7,
                        "canon_flag": "[CANON]",
                        "wave_source": "test",
                    }
                ]
            )
        )


def test_neg_16_p29_cross_era_value_on_succession_type():
    """§3.4 — `sublimation_coupling` is a CrossEraCouplingKind (§11.19); on
    Machine.succession_type it should raise with a P29-aware message."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"P29 pitfall.*CrossEraCouplingKind.*SuccessionType"):
        _build_card(
            _mm_card(
                successor_of=["machine:predecessor"],
                identity_lineage_id="x",
                succession_type="sublimation_coupling",  # WRONG enum
                succession_date_range=[1500, 1600],
                typology_break_pattern=["substrate_addition"],
                lineage_substrate="hybrid",
            )
        )


def test_neg_17_gravitational_type_set_at_construction():
    """Rule §12.1.3 — gravitational_type cannot be author-set; derived only."""
    _suppress_warns()
    with pytest.raises(ValidationError, match=r"gravitational_type is DERIVED"):
        _build_card(_mm_card(gravitational_type="bright"))


# --------------------------------------------------------------------------- #
# Positive alias test                                                         #
# --------------------------------------------------------------------------- #


def test_pos_state_var_alias_cadastral_rewrites_to_cadastral_coverage():
    """Atlas alias `cadastral` should rewrite to canonical `cadastral_coverage`."""
    sv = StateVariable(
        name="cadastral",
        value=0.5,
        canon_flag="[CANON]",
        sources=[_src()],
        wave_source="test",
    )
    assert sv.name == "cadastral_coverage", (
        f"alias rewrite failed: got name={sv.name!r}"
    )
