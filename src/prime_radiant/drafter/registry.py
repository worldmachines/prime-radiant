"""Append-only registry of dispatched drafter subagents.

Records one JSON line per dispatch in `proposals/draft_registry.jsonl`. Writes
are guarded by an exclusive `fcntl.flock` on the registry file so concurrent
spawns from parallel tool calls don't interleave partial lines.

TODO: switch to the `filelock` package once Foundation adds it to
pyproject.toml — filelock is cross-platform and the preferred dep per
docs/CARD_TO_KG.md §13.3 implementation notes. fcntl is POSIX-only but
sufficient for the macOS/Linux dev targets.
"""

from __future__ import annotations

import fcntl
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

DraftStatus = Literal["drafting", "drafted", "failed"]

REPO_ROOT = Path(__file__).resolve().parents[3]  # src/prime_radiant/drafter/registry.py → repo root
REGISTRY_PATH = REPO_ROOT / "proposals" / "draft_registry.jsonl"


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _registry_path() -> Path:
    """Indirection so tests can monkeypatch."""
    return REGISTRY_PATH


def register_draft(
    draft_id: str,
    tab_id: str,
    seed_concept: str,
    parent_card_id: str | None,
    era: str,
    phase: str,
    constraints: dict[str, Any],
) -> None:
    """Append a new draft dispatch entry. Always written with status='drafting'."""
    entry = {
        "draft_id": draft_id,
        "tab_id": tab_id,
        "seed_concept": seed_concept,
        "parent_card_id": parent_card_id,
        "era": era,
        "phase": phase,
        "constraints": constraints,
        "status": "drafting",
        "registered_at": _utcnow_iso(),
        "updated_at": _utcnow_iso(),
    }
    path = _registry_path()
    _ensure_parent(path)
    with open(path, "a", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def _read_all_locked(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_SH)
        try:
            lines = fh.readlines()
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    out: list[dict[str, Any]] = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        out.append(json.loads(line))
    return out


def read_draft(draft_id: str) -> dict[str, Any] | None:
    """Return the most recent registry entry for draft_id, or None."""
    entries = _read_all_locked(_registry_path())
    matching = [e for e in entries if e.get("draft_id") == draft_id]
    if not matching:
        return None
    # Most-recent-wins across status updates.
    return matching[-1]


def update_draft_status(draft_id: str, status: DraftStatus) -> None:
    """Append a status-update record. The registry is append-only; read_draft
    returns the latest line for the draft_id."""
    if status not in ("drafting", "drafted", "failed"):
        raise ValueError(f"invalid draft status: {status!r}")
    existing = read_draft(draft_id)
    if existing is None:
        raise KeyError(f"draft_id {draft_id!r} not in registry")
    updated = dict(existing)
    updated["status"] = status
    updated["updated_at"] = _utcnow_iso()
    path = _registry_path()
    _ensure_parent(path)
    with open(path, "a", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.write(json.dumps(updated, sort_keys=True) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
