"""Tests for prime_radiant.tools.construction."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
import yaml

from prime_radiant.drafter import registry
from prime_radiant.tools import construction


@pytest.fixture
def isolated_proposals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    stubs = tmp_path / "proposals" / "stubs"
    drafts = tmp_path / "proposals" / "drafts"
    stubs.mkdir(parents=True)
    drafts.mkdir(parents=True)
    monkeypatch.setattr(construction, "STUBS_DIR", stubs)
    monkeypatch.setattr(construction, "DRAFTS_DIR", drafts)

    registry_path = tmp_path / "proposals" / "draft_registry.jsonl"
    monkeypatch.setattr(registry, "_registry_path", lambda: registry_path)
    return {"stubs": stubs, "drafts": drafts, "registry_path": registry_path}


def _ctx() -> Any:
    return MagicMock(spec=construction.ToolContext) if hasattr(construction.ToolContext, "_fields") else MagicMock()


# --- propose_machine_stub --------------------------------------------------


def _valid_stub() -> dict[str, Any]:
    return {
        "id": "machine:test-stub-1500",
        "name": "Test Stub Machine",
        "class_or_instance": "class",
        "world_machine_phase": "day",
        "state_variables": [{"name": "opp_strength", "value": 0.5}],
    }


def test_propose_machine_stub_valid_returns_proposed_and_writes_yaml(
    isolated_proposals: dict[str, Path],
) -> None:
    res = construction.propose_machine_stub(_valid_stub(), _ctx())

    assert res == {"draft_id": "test-stub-1500", "lifecycle": "proposed"}
    yaml_path = isolated_proposals["stubs"] / "test-stub-1500.yaml"
    assert yaml_path.exists()

    with open(yaml_path) as fh:
        data = yaml.safe_load(fh)
    assert data["stub_lifecycle"] == "proposed"
    assert data["id"] == "machine:test-stub-1500"
    assert data["name"] == "Test Stub Machine"


@pytest.mark.parametrize(
    "drop_field",
    ["id", "name", "class_or_instance", "world_machine_phase"],
)
def test_propose_machine_stub_missing_required_field_returns_error(
    isolated_proposals: dict[str, Path], drop_field: str
) -> None:
    stub = _valid_stub()
    del stub[drop_field]

    res = construction.propose_machine_stub(stub, _ctx())
    assert "error" in res
    assert res["error"]["code"] == "missing_required_fields"
    assert drop_field in res["error"]["missing"]


def test_propose_machine_stub_no_state_vars_fails(
    isolated_proposals: dict[str, Path],
) -> None:
    stub = _valid_stub()
    stub["state_variables"] = []

    res = construction.propose_machine_stub(stub, _ctx())
    assert "error" in res
    assert res["error"]["code"] == "missing_state_variables"


def test_propose_machine_stub_cross_era_applicable_requires_couplings(
    isolated_proposals: dict[str, Path],
) -> None:
    stub = _valid_stub()
    stub["cross_era_applicable"] = True

    res = construction.propose_machine_stub(stub, _ctx())
    assert "error" in res
    assert res["error"]["code"] == "missing_cross_era_couplings"


def test_propose_machine_stub_cross_era_with_couplings_passes(
    isolated_proposals: dict[str, Path],
) -> None:
    stub = _valid_stub()
    stub["cross_era_applicable"] = True
    stub["cross_era_couplings"] = [{"target_id": "machine:other", "kind": "adapted_inheritance"}]

    res = construction.propose_machine_stub(stub, _ctx())
    assert res.get("lifecycle") == "proposed"


def test_propose_machine_stub_non_dict_input_fails(
    isolated_proposals: dict[str, Path],
) -> None:
    res = construction.propose_machine_stub("not a dict", _ctx())  # type: ignore[arg-type]
    assert "error" in res
    assert res["error"]["code"] == "invalid_stub_type"


# --- check_draft_status -----------------------------------------------------


def test_check_draft_status_unknown_id_returns_error(
    isolated_proposals: dict[str, Path],
) -> None:
    res = construction.check_draft_status("never-registered", _ctx())
    assert "error" in res
    assert res["error"]["code"] == "unknown_draft_id"


def test_check_draft_status_drafting_then_drafted_after_yaml_appears(
    isolated_proposals: dict[str, Path],
) -> None:
    draft_id = "abc-123"
    registry.register_draft(
        draft_id=draft_id,
        tab_id="tab-x",
        seed_concept="seed",
        parent_card_id=None,
        era="MM",
        phase="day",
        constraints={},
    )

    res1 = construction.check_draft_status(draft_id, _ctx())
    assert res1 == {"lifecycle": "drafting", "card_yaml_path": None}

    # Simulate the drafter finishing — write a YAML to drafts/
    yaml_path = isolated_proposals["drafts"] / f"{draft_id}.yaml"
    yaml_path.write_text("id: machine:abc\nname: Done\n")

    res2 = construction.check_draft_status(draft_id, _ctx())
    assert res2["lifecycle"] == "drafted"
    assert res2["card_yaml_path"] == str(yaml_path)

    # Registry should now reflect drafted (synced from disk)
    entry = registry.read_draft(draft_id)
    assert entry is not None
    assert entry["status"] == "drafted"


def test_check_draft_status_drafted_without_prior_registry_entry(
    isolated_proposals: dict[str, Path],
) -> None:
    """If a drafter writes its YAML out-of-band (e.g., manual operator
    intervention), the presence of the file still reports drafted."""
    draft_id = "orphan-draft"
    (isolated_proposals["drafts"] / f"{draft_id}.yaml").write_text("id: machine:orphan\n")

    res = construction.check_draft_status(draft_id, _ctx())
    assert res["lifecycle"] == "drafted"
    assert res["card_yaml_path"].endswith(f"{draft_id}.yaml")


# --- request_card_draft -----------------------------------------------------


def test_request_card_draft_delegates_to_spawn(
    isolated_proposals: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The construction tool just forwards to drafter.spawn.spawn_drafter."""
    from prime_radiant.drafter import spawn as spawn_module

    called: dict[str, Any] = {}

    def fake_spawn(**kwargs):  # noqa: ANN001
        called.update(kwargs)
        return "fake-draft-uuid"

    monkeypatch.setattr(spawn_module, "spawn_drafter", fake_spawn)
    # The construction module imported the symbol; patch the binding it sees.
    monkeypatch.setattr(construction.spawn, "spawn_drafter", fake_spawn)

    res = construction.request_card_draft(
        seed_concept="X",
        parent_card_id="machine:parent",
        era="DM",
        phase="dusk",
        constraints={"k": 1},
        context=_ctx(),
    )

    assert res == {"draft_id": "fake-draft-uuid", "lifecycle": "drafting"}
    assert called["seed_concept"] == "X"
    assert called["parent_card_id"] == "machine:parent"
    assert called["era"] == "DM"
    assert called["phase"] == "dusk"
    assert called["constraints"] == {"k": 1}
