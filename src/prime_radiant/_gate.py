"""One import of ``scripts/gate_cards.py``, shared by :mod:`prime_radiant.checks`.

The family-(2) empty-window exemption exists in exactly one executable place —
``scripts.gate_cards.is_inheritance_family`` and its ``INHERITANCE_FAMILY_KINDS``
allowlist (WS-P2, 2026-09-08). The structured checks in
:mod:`prime_radiant.checks` claim to test the SAME rule the gate tests, so this
module **imports** that function instead of re-typing the allowlist. A re-typed
copy drifts: the gate's list already carries ``modelled_on`` (the British
spelling present in the corpus) that a from-memory copy would miss, and missing
it is exactly the false-negative the escalation was about.

``scripts/`` is not a package, so the module is loaded from its path, lazily and
memoised. Two details matter:

* ``gate_cards`` calls ``warnings.filterwarnings("ignore")`` at import time. That
  is right for a CLI and wrong for a library import inside a pytest session, so
  the filter stack is snapshotted and restored around the exec.
* If the file is absent (someone vendored ``src/`` alone), :func:`gate_module`
  raises but :func:`is_inheritance_family` falls back to
  :func:`mirror_is_inheritance_family` below, and ``tests/test_checks.py``
  asserts the two agree over every coupling kind the gate lists.

History: this module and :mod:`prime_radiant.checks` are what survived the WS-G
LadybugDB pilot (``docs/GRAPH_PILOT_DECISION.md`` §7; deleted per decision D1,
``docs/PLAN_PROVENANCE_AND_GRAPH.md`` §6). The mirror constants below were
carried over from the pilot's ``graph/ddl.py``.
"""

from __future__ import annotations

import importlib.util
import sys
import warnings
from pathlib import Path
from types import ModuleType
from typing import Iterable, Optional

#: ``src/prime_radiant/_gate.py`` → repo root.
REPO_ROOT = Path(__file__).resolve().parents[2]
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


# --------------------------------------------------------------------------- #
# Fallback mirror (used only when scripts/gate_cards.py is not on disk)        #
# --------------------------------------------------------------------------- #

#: Family (2a): kinds whose NAME carries one of these tokens.
DEFAULT_EXEMPT_TOKENS: tuple[str, ...] = ("inherit", "descend", "succeed", "successor")
#: Families (2b) and (2c): name-invisible template / membership / lineage kinds
#: and non-interacting kinds, plus the (2a) spellings the gate lists explicitly.
#: Mirrors ``gate_cards.INHERITANCE_FAMILY_KINDS`` exactly.
DEFAULT_EXEMPT_KINDS: tuple[str, ...] = (
    "adapted_inheritance",
    "hostile_inheritance",
    "template_inheritance",
    "weak_inheritance",
    "descends_from",
    "succeeded_by",
    "successor_to_in_spirit",
    "succeeds_in_practice",
    "modeled_on",
    "modelled_on",
    "tool_set_evolution_of",
    "instance_of",
    "structural_homology",  # (2c), 2026-09-10
)


def mirror_is_inheritance_family(
    kind: object,
    *,
    exempt_tokens: Iterable[str] = DEFAULT_EXEMPT_TOKENS,
    exempt_kinds: Iterable[str] = DEFAULT_EXEMPT_KINDS,
) -> bool:
    """Local mirror of ``gate_cards.is_inheritance_family`` (allowlist first,
    then the (2a) name-token rule). Used only when the gate file is absent."""
    k = str(getattr(kind, "value", kind)).strip()
    if k in set(exempt_kinds):
        return True
    lk = k.lower()
    return any(tok in lk for tok in exempt_tokens)


def is_inheritance_family(kind: object) -> bool:
    """The gate's family-(2) membership test, or the local mirror if the gate
    file is unavailable. This is the ONE definition the checks are built on."""
    gate = try_gate_module()
    if gate is not None:
        return bool(gate.is_inheritance_family(kind))
    return mirror_is_inheritance_family(kind)


__all__ = [
    "DEFAULT_EXEMPT_KINDS",
    "DEFAULT_EXEMPT_TOKENS",
    "GATE_PATH",
    "REPO_ROOT",
    "gate_module",
    "is_inheritance_family",
    "mirror_is_inheritance_family",
    "try_gate_module",
]
