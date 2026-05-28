"""Tests for prime_radiant.drafter.registry."""

from __future__ import annotations

import json
import multiprocessing as mp
from pathlib import Path

import pytest

from prime_radiant.drafter import registry


@pytest.fixture
def tmp_registry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "proposals" / "draft_registry.jsonl"
    monkeypatch.setattr(registry, "_registry_path", lambda: path)
    return path


def test_register_and_read(tmp_registry: Path) -> None:
    registry.register_draft(
        draft_id="abc",
        tab_id="tab-1",
        seed_concept="Venice Arsenal",
        parent_card_id="machine:venice-1500-maritime-trade",
        era="MM",
        phase="day",
        constraints={"max_state_vars": 8},
    )

    entry = registry.read_draft("abc")
    assert entry is not None
    assert entry["draft_id"] == "abc"
    assert entry["tab_id"] == "tab-1"
    assert entry["status"] == "drafting"
    assert entry["constraints"] == {"max_state_vars": 8}
    assert "registered_at" in entry
    assert "updated_at" in entry


def test_read_returns_none_for_unknown(tmp_registry: Path) -> None:
    assert registry.read_draft("nope") is None


def test_update_status_writes_latest_line(tmp_registry: Path) -> None:
    registry.register_draft(
        draft_id="x",
        tab_id="t",
        seed_concept="X",
        parent_card_id=None,
        era="DM",
        phase="dusk",
        constraints={},
    )
    registry.update_draft_status("x", "drafted")

    entry = registry.read_draft("x")
    assert entry is not None
    assert entry["status"] == "drafted"

    # Both lines persisted (append-only log)
    lines = [ln for ln in tmp_registry.read_text().splitlines() if ln.strip()]
    assert len(lines) == 2
    assert json.loads(lines[0])["status"] == "drafting"
    assert json.loads(lines[1])["status"] == "drafted"


def test_update_unknown_draft_raises(tmp_registry: Path) -> None:
    with pytest.raises(KeyError):
        registry.update_draft_status("missing", "drafted")


def test_update_status_rejects_bad_value(tmp_registry: Path) -> None:
    registry.register_draft(
        draft_id="y",
        tab_id="t",
        seed_concept="Y",
        parent_card_id=None,
        era="LM",
        phase="dawn",
        constraints={},
    )
    with pytest.raises(ValueError):
        registry.update_draft_status("y", "exploded")  # type: ignore[arg-type]


# --- Concurrent-write filelock behavior -------------------------------------


def _child_register(path_str: str, draft_id: str) -> None:
    """Subprocess entry point — re-imports registry and writes under lock."""
    from prime_radiant.drafter import registry as _reg

    _reg._registry_path = lambda: Path(path_str)  # type: ignore[assignment]
    _reg.register_draft(
        draft_id=draft_id,
        tab_id=f"tab-{draft_id}",
        seed_concept=f"seed-{draft_id}",
        parent_card_id=None,
        era="MM",
        phase="day",
        constraints={"i": draft_id},
    )


def test_concurrent_writes_do_not_interleave(tmp_registry: Path) -> None:
    """Two parallel writers must produce two complete, parseable JSON lines."""
    ctx = mp.get_context("spawn")
    procs = [
        ctx.Process(target=_child_register, args=(str(tmp_registry), str(i)))
        for i in range(2)
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join(timeout=10)
        assert p.exitcode == 0, f"child {p.pid} exited with {p.exitcode}"

    raw_lines = [ln for ln in tmp_registry.read_text().splitlines() if ln.strip()]
    assert len(raw_lines) == 2

    parsed = [json.loads(ln) for ln in raw_lines]
    draft_ids = sorted(p["draft_id"] for p in parsed)
    assert draft_ids == ["0", "1"]
    for entry in parsed:
        assert entry["status"] == "drafting"
        assert entry["tab_id"].startswith("tab-")
