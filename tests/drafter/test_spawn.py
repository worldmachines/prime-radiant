"""Tests for prime_radiant.drafter.spawn — mocks subprocess.run so no real
supacode invocation happens."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pytest

from prime_radiant.drafter import registry, spawn


@pytest.fixture
def isolated_runtime(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    """Redirect spawn's filesystem writes (prompt file, spawn log, registry)
    into tmp_path so tests don't touch the real /tmp or proposals/."""
    tmp_dir = tmp_path / "tmp"
    tmp_dir.mkdir()
    monkeypatch.setattr(spawn, "TMP_DIR", tmp_dir)

    spawn_log = tmp_path / "proposals" / ".spawn_commands.log"
    monkeypatch.setattr(spawn, "SPAWN_LOG_PATH", spawn_log)

    registry_path = tmp_path / "proposals" / "draft_registry.jsonl"
    monkeypatch.setattr(registry, "_registry_path", lambda: registry_path)

    return {"tmp_dir": tmp_dir, "spawn_log": spawn_log, "registry_path": registry_path}


def _fake_completed(stdout: str, returncode: int = 0, stderr: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(args="<mocked>", returncode=returncode, stdout=stdout, stderr=stderr)


def test_spawn_drafter_writes_prompt_logs_command_and_registers(
    isolated_runtime: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, Any] = {}

    def fake_run(cmd, **kwargs):  # noqa: ANN001
        captured["cmd"] = cmd
        captured["kwargs"] = kwargs
        return _fake_completed("11111111-2222-3333-4444-555555555555\n")

    monkeypatch.setattr(spawn.subprocess, "run", fake_run)

    draft_id = spawn.spawn_drafter(
        seed_concept="Venice Arsenal",
        parent_card_id="machine:venice-1500-maritime-trade",
        era="MM",
        phase="day",
        constraints={"max_state_vars": 8},
    )

    # Returned id is a uuid4-shaped string
    assert isinstance(draft_id, str)
    assert len(draft_id) == 36

    # Prompt file rendered
    prompt_file = isolated_runtime["tmp_dir"] / f"pr-draft-{draft_id}-prompt.txt"
    assert prompt_file.exists()
    body = prompt_file.read_text()
    assert "Venice Arsenal" in body
    assert "machine:venice-1500-maritime-trade" in body
    assert draft_id in body
    assert "MM" in body
    assert "day" in body
    # constraints rendered as JSON literal
    assert '"max_state_vars": 8' in body or "'max_state_vars': 8" in body

    # spawn log written BEFORE invocation
    log_content = isolated_runtime["spawn_log"].read_text()
    assert "supacode tab new" in log_content
    assert str(prompt_file) in log_content
    assert "--dangerously-skip-permissions" in log_content
    assert draft_id in log_content

    # Shell command matches the documented template
    assert captured["kwargs"].get("shell") is True
    assert captured["kwargs"].get("capture_output") is True
    cmd = captured["cmd"]
    assert cmd.startswith("supacode tab new -i ")
    assert "--dangerously-skip-permissions" in cmd
    # The inner $(cat ...) substitution must be escaped so the supacode tab
    # expands it (not our outer subprocess shell).
    assert "\\$(cat" in cmd
    assert str(prompt_file) in cmd

    # Registry entry persisted
    entry = registry.read_draft(draft_id)
    assert entry is not None
    assert entry["tab_id"] == "11111111-2222-3333-4444-555555555555"
    assert entry["seed_concept"] == "Venice Arsenal"
    assert entry["status"] == "drafting"


def test_spawn_drafter_raises_on_nonzero_returncode(
    isolated_runtime: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        spawn.subprocess,
        "run",
        lambda *a, **kw: _fake_completed("", returncode=2, stderr="boom"),
    )
    with pytest.raises(RuntimeError, match="supacode spawn failed"):
        spawn.spawn_drafter(
            seed_concept="x",
            parent_card_id=None,
            era="DM",
            phase="dawn",
            constraints={},
        )


def test_spawn_drafter_raises_on_empty_stdout(
    isolated_runtime: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        spawn.subprocess,
        "run",
        lambda *a, **kw: _fake_completed("", returncode=0),
    )
    with pytest.raises(RuntimeError, match="empty tab id"):
        spawn.spawn_drafter(
            seed_concept="x",
            parent_card_id=None,
            era="DM",
            phase="dawn",
            constraints={},
        )


def test_spawn_drafter_handles_null_parent(
    isolated_runtime: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        spawn.subprocess,
        "run",
        lambda *a, **kw: _fake_completed("tab-abc\n"),
    )
    draft_id = spawn.spawn_drafter(
        seed_concept="x",
        parent_card_id=None,
        era="DM",
        phase="dawn",
        constraints={},
    )
    body = (isolated_runtime["tmp_dir"] / f"pr-draft-{draft_id}-prompt.txt").read_text()
    assert "null" in body  # parent_card_path and parent_card_id rendered as 'null'


def test_resolve_card_path_strips_machine_prefix() -> None:
    p = spawn._resolve_card_path("machine:venice-1500-maritime-trade")
    assert p is not None
    assert p.endswith("data/01_raw/cards/venice-1500-maritime-trade.yaml")
    assert spawn._resolve_card_path(None) is None
    # Plain slug also works
    p2 = spawn._resolve_card_path("amsterdam-bourse-1602")
    assert p2 is not None
    assert p2.endswith("data/01_raw/cards/amsterdam-bourse-1602.yaml")
