"""Construction tools — propose new machines into the lifecycle.

Implements the three tools listed in docs/CARD_TO_KG.md §13.3:

- ``propose_machine_stub`` — validate the minimum-required-fields subset
  and persist as ``proposals/stubs/{draft_id}.yaml`` with
  ``stub_lifecycle: "proposed"``.
- ``request_card_draft`` — spawn a drafter subagent (see
  :mod:`prime_radiant.drafter.spawn`) and return the dispatch id.
- ``check_draft_status`` — return current lifecycle for a draft, syncing
  the registry from disk truth (the YAML's existence under
  ``proposals/drafts/``) when they disagree.

The minimum-required-fields list comes from CARD_TO_KG.md §14.1 (the Phase 0
stub-validity gradient). A stub passes if it carries `id`, `name`,
`class_or_instance`, `world_machine_phase`, at least one `state_variable`,
and at least one `cross_era_coupling` *if* it claims cross-era applicability
(`cross_era_applicable: true`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

try:
    from .dispatcher import ToolContext
except ImportError:  # pragma: no cover - cross-branch coordination shim
    # TODO(feat/drafter): remove once feat/ai-interfaces has merged.
    ToolContext = "Any"  # type: ignore[misc,assignment]

from ..drafter import registry, spawn

REPO_ROOT = Path(__file__).resolve().parents[2]
PROPOSALS_DIR = REPO_ROOT / "proposals"
STUBS_DIR = PROPOSALS_DIR / "stubs"
DRAFTS_DIR = PROPOSALS_DIR / "drafts"

_STUB_REQUIRED_FIELDS = (
    "id",
    "name",
    "class_or_instance",
    "world_machine_phase",
)


def _error(code: str, message: str, **extras: Any) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, **extras}}


def _stub_path(draft_id: str) -> Path:
    return STUBS_DIR / f"{draft_id}.yaml"


def _draft_path(draft_id: str) -> Path:
    return DRAFTS_DIR / f"{draft_id}.yaml"


def _validate_stub(stub: dict[str, Any]) -> dict[str, Any] | None:
    """Return None if stub passes the minimum gradient, else an error dict."""
    if not isinstance(stub, dict):
        return _error("invalid_stub_type", "stub must be a JSON object")

    missing = [f for f in _STUB_REQUIRED_FIELDS if f not in stub or stub[f] in (None, "", [])]
    if missing:
        return _error(
            "missing_required_fields",
            f"stub missing required fields: {', '.join(missing)}",
            missing=missing,
        )

    state_vars = stub.get("state_variables")
    if not isinstance(state_vars, list) or len(state_vars) < 1:
        return _error(
            "missing_state_variables",
            "stub must include at least one state_variable",
        )

    if stub.get("cross_era_applicable") is True:
        cross = stub.get("cross_era_couplings")
        if not isinstance(cross, list) or len(cross) < 1:
            return _error(
                "missing_cross_era_couplings",
                "stub claims cross_era_applicable=true but has no "
                "cross_era_couplings; supply at least one",
            )

    return None


def propose_machine_stub(stub: dict[str, Any], context: "ToolContext") -> dict[str, Any]:
    """Validate the stub against the minimum-required-fields subset and
    persist it. Returns ``{"draft_id": ..., "lifecycle": "proposed"}`` on
    success or ``{"error": {...}}`` on validation failure.

    The stub_id is taken from the stub's ``id`` field with the
    ``machine:`` prefix stripped — this lets multiple `propose_machine_stub`
    calls for the same conceptual machine collapse onto the same on-disk
    stub file rather than scattering duplicates.
    """
    err = _validate_stub(stub)
    if err is not None:
        return err

    raw_id = str(stub["id"])
    draft_id = raw_id.removeprefix("machine:") if raw_id.startswith("machine:") else raw_id

    payload = dict(stub)
    payload["stub_lifecycle"] = "proposed"

    STUBS_DIR.mkdir(parents=True, exist_ok=True)
    path = _stub_path(draft_id)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(payload, fh, sort_keys=True, allow_unicode=True)

    return {"draft_id": draft_id, "lifecycle": "proposed"}


def request_card_draft(
    seed_concept: str,
    parent_card_id: str | None,
    era: str,
    phase: str,
    constraints: dict[str, Any],
    context: "ToolContext",
) -> dict[str, Any]:
    """Spawn a drafter subagent. Returns immediately with the draft_id; the
    caller polls via :func:`check_draft_status`."""
    draft_id = spawn.spawn_drafter(
        seed_concept=seed_concept,
        parent_card_id=parent_card_id,
        era=era,
        phase=phase,
        constraints=constraints,
    )
    return {"draft_id": draft_id, "lifecycle": "drafting"}


def check_draft_status(draft_id: str, context: "ToolContext") -> dict[str, Any]:
    """Return the current lifecycle for a draft.

    Filesystem is authoritative: if `proposals/drafts/{draft_id}.yaml` exists,
    the lifecycle is `drafted` regardless of the registry. The registry is
    updated to match (idempotent — repeated calls won't append duplicate
    `drafted` lines once the latest line already says drafted).
    """
    yaml_path = _draft_path(draft_id)
    entry = registry.read_draft(draft_id)

    if yaml_path.exists():
        if entry is not None and entry.get("status") != "drafted":
            try:
                registry.update_draft_status(draft_id, "drafted")
            except KeyError:
                pass
        return {"lifecycle": "drafted", "card_yaml_path": str(yaml_path)}

    if entry is None:
        return _error(
            "unknown_draft_id",
            f"no registry entry for draft_id={draft_id!r}",
        )

    status = entry.get("status", "drafting")
    if status not in ("drafting", "drafted", "failed"):
        status = "drafting"
    return {"lifecycle": status, "card_yaml_path": None}
