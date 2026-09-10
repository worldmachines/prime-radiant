"""Execute the Cypher constraint suite; one violation per returned row.

Every file in ``constraints/`` is one check, named after the Python check it
ports (``gate_check<N>_*`` for ``scripts/gate_cards.py``, ``validate_*`` for
``prime_radiant.validators``, ``handoff_*`` for the two 2026-08-27 handoff
findings). Each returns at least the columns ``src``, ``coupling_id``,
``dst``, ``rule``; extra diagnostic columns are allowed.

A file that mentions ``$apply_exemption`` is run TWICE — once with the
inheritance-family exemption on (the intended check) and once with it off,
under the key ``<name>__no_exemption`` — so the harness can compare against
the un-exempted reference gate and show the split.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

CONSTRAINTS_DIR = Path(__file__).resolve().parent / "constraints"

#: Suffix for the un-exempted variant of an exemption-aware check.
NO_EXEMPTION_SUFFIX = "__no_exemption"


def list_constraints(directory: Path | None = None) -> list[Path]:
    """All ``*.cypher`` files, sorted by name (deterministic run order)."""
    d = directory or CONSTRAINTS_DIR
    return sorted(d.glob("*.cypher"))


def cypher_line_count(text: str) -> int:
    """Non-blank, non-comment (``//``) lines — the memo's line-count metric."""
    return sum(
        1
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("//")
    )


def run_one(conn: Any, text: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Run one constraint and return its rows as dicts."""
    result = conn.execute(text, parameters or None)
    if isinstance(result, list):  # multi-statement — not used, but be safe
        result = result[-1]
    return result.rows_as_dict().get_all()


def run_constraints(
    conn: Any,
    *,
    directory: Path | None = None,
    apply_exemption: bool = True,
) -> dict[str, list[dict[str, Any]]]:
    """Run every constraint file. Returns ``{check_name: [violation rows]}``."""
    out: dict[str, list[dict[str, Any]]] = {}
    for path in list_constraints(directory):
        text = path.read_text(encoding="utf-8")
        name = path.stem
        if "$apply_exemption" in text:
            out[name] = run_one(conn, text, {"apply_exemption": apply_exemption})
            out[name + NO_EXEMPTION_SUFFIX] = run_one(
                conn, text, {"apply_exemption": False}
            )
        else:
            out[name] = run_one(conn, text)
    return out


def constraint_line_counts(directory: Path | None = None) -> dict[str, int]:
    """``{check_name: cypher_line_count}`` for the memo table."""
    return {
        p.stem: cypher_line_count(p.read_text(encoding="utf-8"))
        for p in list_constraints(directory)
    }


__all__ = [
    "CONSTRAINTS_DIR",
    "NO_EXEMPTION_SUFFIX",
    "constraint_line_counts",
    "cypher_line_count",
    "list_constraints",
    "run_constraints",
    "run_one",
]
