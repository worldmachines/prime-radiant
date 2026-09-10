"""One import of ``scripts/gate_cards.py``, shared by the whole graph package.

The family-(2) empty-window exemption exists in exactly one executable place —
``scripts.gate_cards.is_inheritance_family`` and its ``INHERITANCE_FAMILY_KINDS``
allowlist (WS-P2, 2026-09-08). The pilot's whole claim is that the Cypher suite
and the Python suite test the SAME rule, so the graph package **imports** that
function instead of re-typing the allowlist. A re-typed copy drifts: the gate's
list already carries ``modelled_on`` (the British spelling present in the
corpus) that a from-memory copy would miss, and missing it is exactly the
false-negative the escalation was about.

``scripts/`` is not a package, so the module is loaded from its path, lazily and
memoised. Two details matter:

* ``gate_cards`` calls ``warnings.filterwarnings("ignore")`` at import time. That
  is right for a CLI and wrong for a library import inside a pytest session, so
  the filter stack is snapshotted and restored around the exec.
* If the file is absent (someone vendored ``src/`` alone), :func:`gate_module`
  raises but :func:`is_inheritance_family` falls back to the local mirror in
  :mod:`prime_radiant.graph.ddl`, and ``tests/graph`` asserts the two agree over
  every coupling kind in the corpus.
"""

from __future__ import annotations

import importlib.util
import sys
import warnings
from pathlib import Path
from types import ModuleType
from typing import Optional

#: ``src/prime_radiant/graph/_gate.py`` → repo root.
REPO_ROOT = Path(__file__).resolve().parents[3]
GATE_PATH = REPO_ROOT / "scripts" / "gate_cards.py"

_MODULE: Optional[ModuleType] = None
_TRIED = False


def gate_module() -> ModuleType:
    """Import (once) and return ``scripts/gate_cards.py``."""
    global _MODULE, _TRIED
    if _MODULE is not None:
        return _MODULE
    if not GATE_PATH.exists():
        raise ModuleNotFoundError(f"gate_cards.py not found at {GATE_PATH}")
    spec = importlib.util.spec_from_file_location("pr_gate_cards", GATE_PATH)
    if spec is None or spec.loader is None:  # pragma: no cover — defensive
        raise ImportError(f"cannot load {GATE_PATH}")
    module = importlib.util.module_from_spec(spec)
    saved = warnings.filters[:]
    try:
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
    except Exception:  # pragma: no cover — defensive
        sys.modules.pop(spec.name, None)
        raise
    finally:
        _TRIED = True
        warnings.filters[:] = saved
    _MODULE = module
    return module


def try_gate_module() -> Optional[ModuleType]:
    """:func:`gate_module`, or ``None`` if it cannot be imported."""
    try:
        return gate_module()
    except Exception:  # noqa: BLE001 — availability probe
        return None


def is_inheritance_family(kind: object) -> bool:
    """The gate's family-(2) membership test, or the local mirror if the gate
    file is unavailable. This is the ONE definition both suites are built on."""
    gate = try_gate_module()
    if gate is not None:
        return bool(gate.is_inheritance_family(kind))
    from .ddl import mirror_is_inheritance_family

    return mirror_is_inheritance_family(kind)


__all__ = ["GATE_PATH", "REPO_ROOT", "gate_module", "is_inheritance_family", "try_gate_module"]
