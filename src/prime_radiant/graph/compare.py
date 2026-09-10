"""Python-vs-Cypher comparison harness — the evidence the decision memo is
written from (``docs/GRAPH_PILOT_DECISION.md``).

Both sides run over the same corpus and emit the same normalised row shape, so
a violation is comparable by the tuple ``(rule, src, coupling_id, dst)``. The
harness reports, per check:

* ``python_only`` / ``cypher_only`` / ``both`` counts and the actual keys, so a
  disagreement can be read off rather than re-derived;
* the line count of each side (Cypher: non-blank non-``//`` lines of the
  ``.cypher`` file; Python: non-blank non-``#`` lines of the check function);
* a ``gate_crosscheck`` block proving the structured Python port did not drift
  from the REAL ``scripts/gate_cards.py`` — it runs the gate corpus-wide with no
  baseline and compares its raw message counts per signature against the
  structured row counts. If that block is not ``agree``, the whole comparison is
  worthless and the report says so.

Nothing here mutates the graph; it only reads the Cypher results a previous node
produced plus the cards on disk.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from . import python_checks
from .runner import NO_EXEMPTION_SUFFIX, constraint_line_counts

Row = dict[str, Any]
Key = tuple[Any, Any, Any, Any]

#: The columns that identify a violation on both sides. Everything else a row
#: carries (kind, t_from, parents, counts, ...) is diagnostic, not identity.
KEY_COLUMNS = ("rule", "src", "coupling_id", "dst")


def row_key(row: Row) -> Key:
    return tuple(row.get(c) for c in KEY_COLUMNS)  # type: ignore[return-value]


def _keyset(rows: Iterable[Row]) -> set[Key]:
    return {row_key(r) for r in rows}


def diff_check(python_rows: list[Row], cypher_rows: list[Row]) -> dict[str, Any]:
    """Diff one check's violation sets."""
    py, cy = _keyset(python_rows), _keyset(cypher_rows)
    only_py, only_cy = sorted(py - cy), sorted(cy - py)
    return {
        "python_rows": len(python_rows),
        "cypher_rows": len(cypher_rows),
        "python_keys": len(py),
        "cypher_keys": len(cy),
        "both": len(py & cy),
        "python_only": [list(k) for k in only_py],
        "cypher_only": [list(k) for k in only_cy],
        "agree": not only_py and not only_cy,
    }


def compare(
    cypher_results: dict[str, list[Row]],
    python_results: dict[str, list[Row]],
) -> dict[str, Any]:
    """Diff every check present on either side."""
    names = sorted(set(cypher_results) | set(python_results))
    per_check = {
        name: diff_check(python_results.get(name, []), cypher_results.get(name, []))
        for name in names
    }
    return {
        "checks": per_check,
        "agree": all(d["agree"] for d in per_check.values()),
        "disagreeing_checks": sorted(n for n, d in per_check.items() if not d["agree"]),
    }


def line_count_table() -> dict[str, dict[str, int | None]]:
    """``{check: {"cypher": n, "python": m}}`` for the memo's §4 table.

    The exemption variants (``*__no_exemption``) are the same source text run
    with a different parameter, so they carry no separate line count.
    """
    cypher = constraint_line_counts()
    python = python_checks.line_counts()
    return {
        name: {"cypher": cypher.get(name), "python": python.get(name)}
        for name in sorted(set(cypher) | set(python))
    }


def gate_crosscheck(
    python_results: dict[str, list[Row]], cards_dir: str | Path
) -> dict[str, Any]:
    """Prove the structured Python port matches the real gate's own output."""
    gate = python_checks.gate_message_counts(cards_dir)
    structured = python_checks.structured_counts_by_signature(python_results)
    mismatches = {
        k: {"gate_messages": gate[k], "structured_rows": structured.get(k)}
        for k in gate
        if gate[k] != structured.get(k)
    }
    return {
        "gate_message_counts": gate,
        "structured_row_counts": structured,
        "mismatches": mismatches,
        "agree": not mismatches,
    }


def compare_corpus(
    cypher_results: dict[str, list[Row]],
    *,
    cards_dir: str | Path = "data/01_raw/cards",
) -> dict[str, Any]:
    """Full harness: load the cards, run the Python suite, diff, cross-check.

    ``cypher_results`` is what ``runner.run_constraints`` returned (the
    ``results`` block of ``graph_constraint_report``).
    """
    index = python_checks.load_index(cards_dir)
    python_results = python_checks.run_python_checks(index)
    report = compare(cypher_results, python_results)
    report["cards"] = len(index)
    report["cards_dir"] = str(cards_dir)
    report["line_counts"] = line_count_table()
    report["gate_crosscheck"] = gate_crosscheck(python_results, cards_dir)
    report["python_row_counts"] = {k: len(v) for k, v in python_results.items()}
    report["cypher_row_counts"] = {k: len(v) for k, v in cypher_results.items()}
    # The un-exempted variant is the interesting "how much does the family-(2)
    # exemption actually waive" number the memo quotes.
    exempt_name = "gate_check3_empty_window"
    report["exemption_effect"] = {
        "cypher_with_exemption": len(cypher_results.get(exempt_name, [])),
        "cypher_without_exemption": len(
            cypher_results.get(exempt_name + NO_EXEMPTION_SUFFIX, [])
        ),
        "python_with_exemption": len(python_results.get(exempt_name, [])),
        "python_without_exemption": len(
            python_results.get(exempt_name + NO_EXEMPTION_SUFFIX, [])
        ),
    }
    report["verdict"] = (
        "AGREE" if report["agree"] and report["gate_crosscheck"]["agree"] else "DISAGREE"
    )
    return report


__all__ = [
    "KEY_COLUMNS",
    "compare",
    "compare_corpus",
    "diff_check",
    "gate_crosscheck",
    "line_count_table",
    "row_key",
]
