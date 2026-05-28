"""Round-trip validation tests for the 6 worked-example Machine cards.

For each card:
  YAML load → Pydantic validate → re-serialize → diff
And the full collection:
  load all → validate_card_collection (cross-card pass)
"""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any

import pytest
import yaml
from deepdiff import DeepDiff

from prime_radiant import (
    Machine,
    MachineCardWarning,
    validate_card_collection,
)


CARDS_DIR = Path(__file__).resolve().parent.parent / "data" / "01_raw" / "cards"

CARD_IDS = [
    "venice-1500-maritime-trade",
    "joint-stock-company-mercantile-1602",
    "joint-stock-company-industrial-1850",
    "joint-stock-company-platform-1980",
    "wikipedia-2001",
    "bioregional-rewilding-2020",
]


def _strip_none(obj: Any) -> Any:
    """Recursively drop keys whose value is None / empty collections.

    Pydantic's `model_dump(exclude_unset=True)` drops fields the author
    didn't explicitly set. To compare against a raw YAML that also lacks
    those keys, we normalize the raw side identically.
    """
    if isinstance(obj, dict):
        return {k: _strip_none(v) for k, v in obj.items() if v is not None}
    if isinstance(obj, list):
        return [_strip_none(x) for x in obj]
    return obj


def _load_raw(card_id: str) -> dict[str, Any]:
    path = CARDS_DIR / f"{card_id}.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def _load_card(card_id: str) -> Machine:
    raw = _load_raw(card_id)
    return Machine.model_validate(raw)


@pytest.fixture
def silence_soft_warnings():
    """Silence MachineCardWarning so it doesn't drown out test signal."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        yield


@pytest.mark.parametrize("card_id", CARD_IDS)
def test_card_loads(card_id: str, silence_soft_warnings):
    """Every card must Pydantic-validate without raising."""
    card = _load_card(card_id)
    assert card.id == f"machine:{card_id}"
    assert card.schema_version == "v0.1"


@pytest.mark.parametrize("card_id", CARD_IDS)
def test_card_round_trip(card_id: str, silence_soft_warnings):
    """YAML → Pydantic → dump → diff. Author-set fields must survive."""
    raw = _load_raw(card_id)
    card = Machine.model_validate(raw)
    # exclude_unset=True so Pydantic-applied defaults aren't injected into
    # the dump; exclude_none=False so explicit null entries (e.g.,
    # `t_active_end: null`) are preserved.
    dumped = card.model_dump(mode="json", exclude_unset=True, exclude_none=False)
    raw_norm = _strip_none(raw)
    dumped_norm = _strip_none(dumped)

    diff = DeepDiff(
        raw_norm,
        dumped_norm,
        ignore_order=False,
        # Pydantic tuples dump as JSON lists; raw YAML loads sequences as
        # lists; treat list-vs-tuple as equivalent if the issue ever recurs.
        # int → float on Optional[float] fields is a numeric coercion
        # (e.g., `quantity: 40` → 40.0); not a semantic mutation.
        ignore_type_in_groups=[(tuple, list), (int, float)],
    )
    assert not diff, (
        f"Round-trip diff for '{card_id}':\n{diff.pretty()}"
    )


def test_collection_cross_card_pass(silence_soft_warnings):
    """Cross-card pass: DAG acyclicity + cross-era target era + lineage temporal."""
    cards = [_load_card(cid) for cid in CARD_IDS]
    # Should not raise. Soft warnings silenced via fixture.
    validate_card_collection(cards)


def test_jsc_lineage_chain_coherence(silence_soft_warnings):
    """The 3 JSC cards share identity_lineage_id; lineage chain is intact."""
    mm = _load_card("joint-stock-company-mercantile-1602")
    dm_industrial = _load_card("joint-stock-company-industrial-1850")
    dm_platform = _load_card("joint-stock-company-platform-1980")

    expected = "jsc-lineage-cluster-1602"
    assert mm.identity_lineage_id == expected, (
        f"Card 2 (mercantile) identity_lineage_id={mm.identity_lineage_id!r}"
    )
    assert dm_industrial.identity_lineage_id == expected, (
        f"Card 3 (industrial) identity_lineage_id={dm_industrial.identity_lineage_id!r}"
    )
    assert dm_platform.identity_lineage_id == expected, (
        f"Card 4 (platform) identity_lineage_id={dm_platform.identity_lineage_id!r}"
    )

    assert dm_industrial.successor_of == [
        "machine:joint-stock-company-mercantile-1602"
    ]
    assert dm_platform.successor_of == [
        "machine:joint-stock-company-industrial-1850"
    ]
