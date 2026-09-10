"""v0.2 `relation_direction` — the coupling-direction disambiguation field.

Background. A coupling `kind` names a relation but not its direction, so authors
split into two coherent, incompatible conventions and the KG received the same
label pointing opposite ways. A 2026-08-27 audit over the 420-card corpus found
`substrate_provision` split 199 / 121 (+16 indeterminate) across 231 source
cards and `parasitic_extraction` split 48 / 65 (+3).

`relation_direction` names which ENDPOINT is the ACTIVE party in the relation,
independent of which card the edge is authored on. The load-bearing property
these tests protect: **correcting a mis-directed edge is a field write, never a
relocation of the edge to the other card.**

Coverage required by the change brief:
  1. field ABSENT   → still valid, but warns for direction-sensitive kinds
  2. both VALUES    → accepted, on both Coupling and CrossEraCoupling
  3. ROUND-TRIP     → YAML → model → dump is stable, with and without the field
  4. NON-REGRESSION → the whole 420-card corpus still loads and passes
                      `validate_card_collection` with unchanged YAML
"""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError

from prime_radiant import (
    COUPLING_KIND_ACTIVE_ROLE,
    DIRECTION_SENSITIVE_COUPLING_KINDS,
    Coupling,
    CrossEraCoupling,
    CrossEraCouplingKind,
    Machine,
    MachineCardWarning,
    RelationDirection,
    validate_card_collection,
)

CARDS_DIR = Path(__file__).resolve().parent.parent / "data" / "01_raw" / "cards"


# --------------------------------------------------------------------------- #
# Helpers                                                                     #
# --------------------------------------------------------------------------- #


def _cec(**over: Any) -> dict[str, Any]:
    base = {
        "id": "cross-era:test-edge",
        "target_id": "machine:mm-print-culture-1450",
        "kind": "substrate_provision",
        "path_type": "semiotic",
        "temporal_window": [2001, None],
        "strength": 0.8,
        "confidence": 0.8,
        "canon_flag": "[CANON]",
        "wave_source": "wave-test",
    }
    base.update(over)
    return base


def _cpl(**over: Any) -> dict[str, Any]:
    base = {
        "id": "coupling:test-edge",
        "target_id": "machine:some-peer",
        "kind": "substrate_provision",
        "canon_flag": "[CANON]",
        "wave_source": "wave-test",
    }
    base.update(over)
    return base


def _direction_warnings(recorded) -> list[str]:
    return [
        str(w.message)
        for w in recorded
        if issubclass(w.category, MachineCardWarning)
        and "relation_direction" in str(w.message)
    ]


# --------------------------------------------------------------------------- #
# 1. Field absent — valid, but warns for direction-sensitive kinds            #
# --------------------------------------------------------------------------- #


def test_absent_field_defaults_to_none_and_is_valid():
    """The field is optional with a default — this is what keeps every v0.1
    card valid, so it is a hard requirement, not a nicety."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        cec = CrossEraCoupling(**_cec())
        cpl = Coupling(**_cpl())
    assert cec.relation_direction is None
    assert cpl.relation_direction is None


@pytest.mark.parametrize("kind", sorted(DIRECTION_SENSITIVE_COUPLING_KINDS))
def test_absent_field_warns_for_every_direction_sensitive_kind(kind: str):
    """Soft signal, never an error — a hard rule would invalidate all 420 cards."""
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        CrossEraCoupling(**_cec(kind=kind))
    msgs = _direction_warnings(rec)
    assert len(msgs) == 1, f"expected exactly 1 direction warning for {kind}, got {msgs}"
    # The warning has to be actionable: it names the kind and the active role.
    assert kind in msgs[0]
    assert COUPLING_KIND_ACTIVE_ROLE[kind] in msgs[0]
    assert "source_to_target" in msgs[0] and "target_to_source" in msgs[0]


@pytest.mark.parametrize(
    "kind",
    ["mutualistic_coupling", "withholds_from", "tool_set_evolution_of"],
)
def test_absent_field_is_silent_for_kinds_that_do_not_need_it(kind: str):
    """`mutualistic_coupling` is symmetric; `withholds_from` and
    `tool_set_evolution_of` encode their own direction in the label. Warning on
    these would be noise, so the set deliberately excludes them."""
    assert kind not in DIRECTION_SENSITIVE_COUPLING_KINDS
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        CrossEraCoupling(**_cec(kind=kind))
    assert _direction_warnings(rec) == []


def test_intra_era_coupling_warns_on_shared_direction_sensitive_labels():
    """`Coupling.kind` is an open vocabulary, but 61 intra-era couplings reuse
    the enum-derived labels and carry the identical ambiguity."""
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        Coupling(**_cpl(kind="parasitic_extraction"))
    assert len(_direction_warnings(rec)) == 1


def test_intra_era_inverse_named_labels_do_not_warn():
    """The open vocabulary's own answer to direction is inverse-named labels
    (`substrate_for`, `instrumented_by`, `anchored_by`). Those are unambiguous."""
    for kind in ("substrate_for", "instrumented_by", "anchored_by", "precedes"):
        with warnings.catch_warnings(record=True) as rec:
            warnings.simplefilter("always")
            Coupling(**_cpl(kind=kind))
        assert _direction_warnings(rec) == [], f"{kind} should not warn"


# --------------------------------------------------------------------------- #
# 2. Both values present and valid                                            #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("value", ["source_to_target", "target_to_source"])
def test_both_values_accepted_on_cross_era_coupling(value: str):
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        cec = CrossEraCoupling(**_cec(relation_direction=value))
    assert cec.relation_direction == RelationDirection(value)
    assert _direction_warnings(rec) == [], "setting the field must silence the warning"


@pytest.mark.parametrize("value", ["source_to_target", "target_to_source"])
def test_both_values_accepted_on_intra_era_coupling(value: str):
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        cpl = Coupling(**_cpl(relation_direction=value))
    assert cpl.relation_direction == RelationDirection(value)
    assert _direction_warnings(rec) == []


def test_bogus_direction_value_is_rejected():
    """The vocabulary is closed — a typo must fail loudly, not sit in the KG."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        with pytest.raises(ValidationError):
            CrossEraCoupling(**_cec(relation_direction="source-to-target"))
        with pytest.raises(ValidationError):
            CrossEraCoupling(**_cec(relation_direction="forward"))


def test_direction_is_a_field_write_not_a_relocation():
    """THE POINT OF THE WHOLE CHANGE.

    The two authoring conventions for `substrate_provision` describe the SAME
    real relation. With `relation_direction` set, both spellings are recoverable
    to the same (provider, dependent) ordered pair without either edge moving to
    a different card.
    """
    # Guide convention: edge on the DEPENDENT, target is the older PROVIDER.
    on_dependent = CrossEraCoupling(
        **_cec(
            id="cross-era:wikipedia-substrate-print-culture",
            target_id="machine:mm-print-culture-1450",
            relation_direction="target_to_source",
        )
    )
    # The other convention: edge on the PROVIDER, target is the dependent.
    on_provider = CrossEraCoupling(
        **_cec(
            id="cross-era:grid-substrate-aws",
            target_id="machine:aws-cloud-infrastructure-2006",
            relation_direction="source_to_target",
        )
    )

    def provider_and_dependent(edge, source_card_id: str) -> tuple[str, str]:
        """Resolve the ordered (active, passive) pair from the field alone."""
        if edge.relation_direction == RelationDirection.source_to_target:
            return source_card_id, edge.target_id
        return edge.target_id, source_card_id

    assert provider_and_dependent(on_dependent, "machine:wikipedia-2001") == (
        "machine:mm-print-culture-1450",
        "machine:wikipedia-2001",
    )
    assert provider_and_dependent(
        on_provider, "machine:national-electrical-grid-insull-1882"
    ) == (
        "machine:national-electrical-grid-insull-1882",
        "machine:aws-cloud-infrastructure-2006",
    )

    # And the correction itself is a single field assignment — no card changes.
    before = on_provider.target_id
    on_provider.relation_direction = RelationDirection.target_to_source
    assert on_provider.target_id == before


# --------------------------------------------------------------------------- #
# 3. Round-trip stability                                                     #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("value", [None, "source_to_target", "target_to_source"])
def test_round_trip_stability(value):
    """model → dump → model must be a fixed point, and an unset field must not
    be injected into the dump (that is what would rewrite 420 YAML files)."""
    payload = _cec() if value is None else _cec(relation_direction=value)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        first = CrossEraCoupling(**payload)
        dumped = first.model_dump(mode="json", exclude_unset=True, exclude_none=False)
        second = CrossEraCoupling(**dumped)

    if value is None:
        assert "relation_direction" not in dumped
    else:
        assert dumped["relation_direction"] == value
    assert second.model_dump(mode="json", exclude_unset=True) == dumped


def test_round_trip_through_yaml_text():
    """A card author writes YAML, not Python — the value must survive that path
    as a plain string."""
    text = yaml.safe_dump(
        _cec(relation_direction="target_to_source"), sort_keys=False
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        edge = CrossEraCoupling(**yaml.safe_load(text))
    assert edge.relation_direction is RelationDirection.target_to_source
    assert (
        edge.model_dump(mode="json")["relation_direction"] == "target_to_source"
    )


# --------------------------------------------------------------------------- #
# 4. Corpus non-regression                                                     #
# --------------------------------------------------------------------------- #


def _corpus_paths() -> list[Path]:
    return sorted(CARDS_DIR.glob("*.yaml"))


@pytest.mark.skipif(not CARDS_DIR.exists(), reason="card corpus not present")
def test_no_card_yaml_needs_editing_for_this_change():
    """The change must be backward-compatible with UNCHANGED YAML. If this
    starts failing because cards now carry the field, that is the backfill
    landing — which is fine; the assertion to keep is the one below."""
    paths = _corpus_paths()
    assert len(paths) >= 420, f"expected the full corpus, found {len(paths)}"


@pytest.mark.skipif(not CARDS_DIR.exists(), reason="card corpus not present")
def test_whole_corpus_still_loads_and_round_trips():
    """Every card Pydantic-validates and dumps back to what the author wrote."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        for path in _corpus_paths():
            raw = yaml.safe_load(path.read_text())
            card = Machine.model_validate(raw)
            dumped = card.model_dump(
                mode="json", exclude_unset=True, exclude_none=False
            )
            # An unset optional must never appear in the dump — edge by edge,
            # so the field is only present where the author actually wrote it.
            for key in ("couplings", "cross_era_couplings"):
                raw_edges = raw.get(key) or []
                dumped_edges = dumped.get(key) or []
                assert len(raw_edges) == len(dumped_edges), f"{path.name}:{key}"
                for raw_edge, dumped_edge in zip(raw_edges, dumped_edges):
                    assert ("relation_direction" in dumped_edge) == (
                        "relation_direction" in raw_edge
                    ), (
                        f"{path.name}: relation_direction presence changed on "
                        f"edge {raw_edge.get('id')!r} across the round trip"
                    )


@pytest.mark.skipif(not CARDS_DIR.exists(), reason="card corpus not present")
def test_whole_corpus_still_passes_cross_card_validation():
    """`validate_card_collection` must not have gained a hard failure."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        cards = [
            Machine.model_validate(yaml.safe_load(p.read_text()))
            for p in _corpus_paths()
        ]
        validate_card_collection(cards)  # must not raise


# --------------------------------------------------------------------------- #
# Guard rails on the direction-sensitive set itself                           #
# --------------------------------------------------------------------------- #


def test_direction_sensitive_set_is_a_subset_of_the_kind_enum():
    valid = {k.value for k in CrossEraCouplingKind}
    assert DIRECTION_SENSITIVE_COUPLING_KINDS <= valid


def test_every_direction_sensitive_kind_has_a_named_active_role():
    """The warning is only actionable if it can name the active party."""
    assert set(COUPLING_KIND_ACTIVE_ROLE) == set(DIRECTION_SENSITIVE_COUPLING_KINDS)


def test_symmetric_kind_is_excluded_by_construction():
    """§B.3 calls `mutualistic_coupling` symmetric; direction is meaningless
    there and demanding it would be a false signal."""
    assert (
        CrossEraCouplingKind.mutualistic_coupling.value
        not in DIRECTION_SENSITIVE_COUPLING_KINDS
    )


def test_the_two_v0_2_kinds_are_classified_opposite_ways():
    """SMOKE-REPORT-3w §C3, added 2026-09-10 — and they are not the same shape.

    `structural_homology` is a resemblance between machines that never act on
    each other, so it is symmetric (direction meaningless) and exempt from the
    gate's co-liveness window check. `signal_arbitrage` is asymmetric (someone
    is the arbitrageur) and DOES require the signal to be live, so it is
    direction-sensitive and stays in family (1). Getting either backwards would
    silently reinstate the failure each kind was added to fix.
    """
    from prime_radiant._gate import is_inheritance_family

    homology = CrossEraCouplingKind.structural_homology.value
    arbitrage = CrossEraCouplingKind.signal_arbitrage.value

    assert homology not in DIRECTION_SENSITIVE_COUPLING_KINDS
    assert is_inheritance_family(homology) is True          # family (2c): exempt

    assert arbitrage in DIRECTION_SENSITIVE_COUPLING_KINDS
    assert "arbitrageur" in COUPLING_KIND_ACTIVE_ROLE[arbitrage]
    assert is_inheritance_family(arbitrage) is False        # family (1): co-liveness

    # the intra-era twin keeps its own classification
    assert is_inheritance_family("parallel_class") is False
