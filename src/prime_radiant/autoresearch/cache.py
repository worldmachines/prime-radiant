"""Content-addressed cache — the reason a re-run costs nothing.

Both expensive halves of a tournament (the Gemma ``ask()`` call and the Opus
judge call) are keyed on a hash that covers *everything that could change the
answer*: the cell, the corpus manifest, the model ids, the prompt text, the
rubric text. So:

- re-running an unchanged tournament re-spends **zero** API calls;
- adding an arm re-spends only that arm;
- changing the corpus or the judge model invalidates cleanly and visibly,
  because the key changes rather than the file being silently stale.

The store is a flat directory of JSON files named by key. Flat on purpose:
``ls`` over it is the run ledger, and a stale entry is deleted by deleting a
file. No index, no database, nothing to keep in sync.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


class JsonCache:
    """A namespaced directory of ``<key>.json`` blobs.

    Parameters
    ----------
    root:
        Base directory. Created on first write, never on read.
    namespace:
        Subdirectory — ``runs`` and ``judgments`` in practice, so the two
        budgets can be inspected and cleared independently.
    enabled:
        ``False`` turns every read into a miss and every write into a no-op,
        which is how tests get a live-looking harness with no filesystem.
    """

    def __init__(
        self, root: str | Path, namespace: str = "", *, enabled: bool = True
    ) -> None:
        self.root = Path(root)
        self.namespace = namespace
        self.enabled = enabled

    @property
    def directory(self) -> Path:
        return self.root / self.namespace if self.namespace else self.root

    def path_for(self, key: str) -> Path:
        return self.directory / f"{key}.json"

    def get(self, key: str) -> dict[str, Any] | None:
        """Cached payload for ``key``, or ``None``.

        A corrupt entry is treated as a miss rather than an error — a
        half-written file from an interrupted run must not wedge the pipeline.
        """
        if not self.enabled:
            return None
        path = self.path_for(key)
        if not path.is_file():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def put(self, key: str, payload: dict[str, Any]) -> None:
        """Write ``payload`` atomically so a crash cannot leave a torn entry."""
        if not self.enabled:
            return
        self.directory.mkdir(parents=True, exist_ok=True)
        blob = json.dumps(payload, ensure_ascii=False, indent=2, default=str)
        fd, tmp = tempfile.mkstemp(dir=str(self.directory), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(blob)
            os.replace(tmp, self.path_for(key))
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise

    def keys(self) -> list[str]:
        if not self.enabled or not self.directory.is_dir():
            return []
        return sorted(p.stem for p in self.directory.glob("*.json"))

    def __len__(self) -> int:
        return len(self.keys())


__all__ = ["JsonCache"]
