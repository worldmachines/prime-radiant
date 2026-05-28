"""Spawn a drafter subagent in a new supacode tab.

`request_card_draft` (in `prime_radiant/tools/construction.py`) calls
`spawn_drafter` here. We:

1. Mint a uuid4 → draft_id.
2. Resolve the parent card YAML path (or null).
3. Render `prompt_template.md` with str.format and write to
   `/tmp/pr-draft-{draft_id}-prompt.txt`.
4. Shell out to `supacode tab new -i "claude --dangerously-skip-permissions ..."`.
   The supacode tab's shell substitutes `$(cat /tmp/...)` to pass the rendered
   prompt as a single argv element to claude. `--dangerously-skip-permissions`
   is mandatory: drafters run non-interactively and cannot answer permission
   prompts.
5. Capture the new tab UUID from supacode stdout, register the dispatch in
   `proposals/draft_registry.jsonl`, and return draft_id immediately. Polling
   the result is the caller's job (see `check_draft_status`).

The exact shell command is logged to `proposals/.spawn_commands.log` BEFORE
invocation so the operator can audit what was placed in their tabs.
"""

from __future__ import annotations

import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import registry

REPO_ROOT = Path(__file__).resolve().parents[3]  # src/prime_radiant/drafter/spawn.py → repo root
PROMPT_TEMPLATE_PATH = Path(__file__).parent / "prompt_template.md"
SPAWN_LOG_PATH = REPO_ROOT / "proposals" / ".spawn_commands.log"
TMP_DIR = Path("/tmp")


def _resolve_card_path(card_id: str | None) -> str | None:
    """Map a Machine Card id (e.g. `machine:venice-1500-maritime-trade`) to its
    YAML path under `data/01_raw/cards/`. Returns None for a null parent. Does
    not check existence — the spawned drafter will surface a missing file."""
    if card_id is None:
        return None
    slug = card_id.removeprefix("machine:") if card_id.startswith("machine:") else card_id
    return str(REPO_ROOT / "data" / "01_raw" / "cards" / f"{slug}.yaml")


def _render_prompt(
    *,
    draft_id: str,
    seed_concept: str,
    parent_card_id: str | None,
    parent_card_path: str | None,
    era: str,
    phase: str,
    constraints_json: str,
    nearest_card_paths_json: str,
) -> str:
    template = PROMPT_TEMPLATE_PATH.read_text(encoding="utf-8")
    return template.format(
        draft_id=draft_id,
        seed_concept=seed_concept,
        parent_card_id=parent_card_id if parent_card_id is not None else "null",
        parent_card_path=parent_card_path if parent_card_path is not None else "null",
        era=era,
        phase=phase,
        constraints_json=constraints_json,
        nearest_card_paths_json=nearest_card_paths_json,
    )


def _log_spawn_command(draft_id: str, shell_cmd: str) -> None:
    SPAWN_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open(SPAWN_LOG_PATH, "a", encoding="utf-8") as fh:
        fh.write(f"# {ts} draft_id={draft_id}\n{shell_cmd}\n\n")


def _build_shell_command(draft_id: str, prompt_file: Path) -> str:
    # Outer shell: subprocess.run(shell=True) → /bin/sh -c <this string>
    # Inner shell: the new supacode tab's shell runs the value of -i.
    # `\\"` escapes the inner double-quotes from the outer shell parse.
    # `\\$` defers the command substitution to the inner shell (the tab),
    #   where `$(cat /tmp/pr-draft-X-prompt.txt)` expands to the prompt body
    #   and is handed to claude as a single argv element.
    return (
        f'supacode tab new -i '
        f'"claude --dangerously-skip-permissions \\"\\$(cat {prompt_file})\\""'
    )


def spawn_drafter(
    seed_concept: str,
    parent_card_id: str | None,
    era: str,
    phase: str,
    constraints: dict[str, Any],
) -> str:
    """Spawn a drafter subagent and return its draft_id immediately.

    The function is non-blocking: it returns once supacode has confirmed the
    new tab. The drafter writes its output to
    `proposals/drafts/{draft_id}.yaml`; poll with `check_draft_status`.
    """
    import json as _json

    draft_id = str(uuid.uuid4())
    parent_card_path = _resolve_card_path(parent_card_id)
    nearest_card_paths: list[str] = []  # TODO(feat/foundation): wire to kg.temporal_walks

    constraints_json = _json.dumps(constraints, sort_keys=True)
    nearest_card_paths_json = _json.dumps(nearest_card_paths)

    rendered = _render_prompt(
        draft_id=draft_id,
        seed_concept=seed_concept,
        parent_card_id=parent_card_id,
        parent_card_path=parent_card_path,
        era=era,
        phase=phase,
        constraints_json=constraints_json,
        nearest_card_paths_json=nearest_card_paths_json,
    )

    prompt_file = TMP_DIR / f"pr-draft-{draft_id}-prompt.txt"
    prompt_file.write_text(rendered, encoding="utf-8")

    shell_cmd = _build_shell_command(draft_id, prompt_file)
    _log_spawn_command(draft_id, shell_cmd)

    result = subprocess.run(
        shell_cmd,
        shell=True,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"supacode spawn failed for draft_id={draft_id}: "
            f"rc={result.returncode} stderr={result.stderr.strip()!r}"
        )

    tab_id = result.stdout.strip().splitlines()[-1].strip() if result.stdout.strip() else ""
    if not tab_id:
        raise RuntimeError(
            f"supacode returned empty tab id for draft_id={draft_id}; "
            f"stdout={result.stdout!r}"
        )

    registry.register_draft(
        draft_id=draft_id,
        tab_id=tab_id,
        seed_concept=seed_concept,
        parent_card_id=parent_card_id,
        era=era,
        phase=phase,
        constraints=constraints,
    )

    return draft_id
