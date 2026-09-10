"""The Python side of the Python-vs-Cypher harness: the same structural checks,
executed over the Pydantic card objects, emitting the SAME normalised rows the
Cypher suite emits.

Why not just parse ``scripts/gate_cards.py``'s messages? Because the gate emits
prose (``"{cid}: §8.1 coupling t_from 1300 < own start 1450"``) and the harness
needs a set it can diff. So each check here is a faithful port of the gate's
logic — not of its formatting — over ``prime_radiant.schema.Machine`` objects,
producing ``{src, coupling_id, dst, rule, ...}`` dicts keyed exactly like
``constraints/<same name>.cypher``.

"Faithful" is load-bearing and is *tested*, not asserted: :func:`gate_message_counts`
runs the real gate over the same corpus and counts its raw messages by signature so
:mod:`prime_radiant.graph.compare` can assert the structured Python rows and the
real gate agree before either is compared with Cypher. And the family-(2)
empty-window exemption is not re-typed at all — it is *imported* from
``scripts/gate_cards.py`` (see :mod:`prime_radiant.graph._gate`), so the two sides
of the comparison cannot drift.

Checks ported
-------------
``gate_check2_arrow_of_time``      gate check 2 (§8.1, both endpoints)
``gate_check3_empty_window``       gate check 3 (two-sided, family-(2) exempt)
``gate_check4_parent_machine``     gate check 4 (§12.1.6) + ``_validate_cross_era_targets``
``gate_check5_cross_era_kind_path_type``  gate check 5
``gate_check6_density``            gate check 6 (§B.3) + ``_validate_dm_cross_era_to_mm``
                                   + ``_validate_lm_cross_era_to_mm_dm``
``gate_check10_dangling_targets``  gate check 10 (soft)
``validate_lineage_dag``           ``validators._validate_lineage_dag``
``validate_lineage_temporal_order``  ``validators._validate_lineage_temporal_order``
``validate_tool_set_evolution_targets``  ``validators._validate_tool_set_evolution_targets``
``handoff_inverted_window``        HANDOFF_2026-08-27 open item 1 (no Python check exists)
``handoff_tool_set_evolution_newer_target``  HANDOFF_2026-08-27 finding (ditto)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from ._gate import gate_module, is_inheritance_family

Row = dict[str, Any]

#: The graph's stub-Machine rule, in Python terms: a target id that is not a card.
#: Both sides must skip the same edges, so this predicate is shared by every check.


def _v(x: Any) -> Any:
    """Enum → its value; everything else unchanged (None stays None)."""
    return getattr(x, "value", x)


def _s(x: Any) -> str | None:
    v = _v(x)
    return None if v is None else str(v)


def _tw0(c: Any) -> int | None:
    tw = getattr(c, "temporal_window", None)
    if tw and tw[0] is not None:
        return int(tw[0])
    return None


def _tw1(c: Any) -> int | None:
    tw = getattr(c, "temporal_window", None)
    if tw and len(tw) >= 2 and tw[1] is not None:
        return int(tw[1])
    return None


def _edges(m: Any) -> list[tuple[str, Any]]:
    """Every coupling on a card as ``(family, coupling)``, family matching the
    Cypher rel-table name. Couplings with an empty ``target_id`` are dropped —
    ``kg/shred.py`` drops them too, so the graph never sees them."""
    out: list[tuple[str, Any]] = []
    for c in m.couplings or []:
        if c.target_id:
            out.append(("COUPLES_TO", c))
    for c in m.cross_era_couplings or []:
        if c.target_id:
            out.append(("CROSS_ERA_COUPLES_TO", c))
    return out


# --------------------------------------------------------------------------- #
# The checks                                                                  #
# --------------------------------------------------------------------------- #


def check2_arrow_of_time(index: dict[str, Any]) -> list[Row]:
    """§8.1 both directions: a window may not open before either endpoint's
    ``t_active_start``. Dangling targets are skipped, as the gate does."""
    rows: list[Row] = []
    for m in index.values():
        for family, c in _edges(m):
            t = index.get(c.target_id)
            if t is None:
                continue
            t0 = _tw0(c)
            if t0 is None:
                continue
            for rule, other in (("own_start", m), ("target_start", t)):
                if other.t_active_start is not None and t0 < other.t_active_start:
                    rows.append({
                        "src": m.id, "coupling_id": c.id, "dst": t.id, "rule": rule,
                        "family": family, "kind": _s(c.kind), "t_from": t0,
                    })
    return rows


def check3_empty_window(index: dict[str, Any], *, apply_exemption: bool = True) -> list[Row]:
    """Two-sided empty-window scan. The family-(2) exemption is the gate's own
    :func:`~scripts.gate_cards.is_inheritance_family`, imported, not re-typed."""
    rows: list[Row] = []
    for m in index.values():
        for family, c in _edges(m):
            t = index.get(c.target_id)
            if t is None:
                continue
            t0 = _tw0(c)
            if t0 is None:
                continue
            co_liveness_required = not is_inheritance_family(c.kind)
            if apply_exemption and not co_liveness_required:
                continue
            for rule, other in (("target_end", t), ("own_end", m)):
                if other.t_active_end is not None and t0 > other.t_active_end:
                    rows.append({
                        "src": m.id, "coupling_id": c.id, "dst": t.id, "rule": rule,
                        "family": family, "kind": _s(c.kind), "t_from": t0,
                        "co_liveness_required": co_liveness_required,
                    })
    return rows


def check4_parent_machine(index: dict[str, Any]) -> list[Row]:
    """§12.1.6 both directions: cross-era targets must differ in
    ``parent_machine``, intra-era targets must match."""
    rows: list[Row] = []
    for m in index.values():
        pm = _s(m.parent_machine)
        for family, c in _edges(m):
            t = index.get(c.target_id)
            if t is None:
                continue
            tpm = _s(t.parent_machine)
            if family == "CROSS_ERA_COUPLES_TO" and tpm == pm:
                rule = "cross_era_same_parent"
            elif family == "COUPLES_TO" and tpm != pm:
                rule = "intra_era_diff_parent"
            else:
                continue
            rows.append({
                "src": m.id, "coupling_id": c.id, "dst": t.id, "rule": rule,
                "src_parent": pm, "dst_parent": tpm,
            })
    return rows


def check5_cross_era_kind_path_type(index: dict[str, Any]) -> list[Row]:
    """Every cross-era coupling carries a ``kind`` and a ``path_type``. Runs
    before the dangling-target skip in the gate, so stub targets count here."""
    rows: list[Row] = []
    for m in index.values():
        for c in m.cross_era_couplings or []:
            if not c.target_id:
                continue
            for rule, val in (("missing_kind", c.kind), ("missing_path_type", c.path_type)):
                if not _v(val):
                    rows.append({
                        "src": m.id, "coupling_id": c.id, "dst": c.target_id, "rule": rule,
                    })
    return rows


def check6_density(index: dict[str, Any]) -> list[Row]:
    """§B.3 density floors — the gate's two rules plus the validators' MM/DM
    variant of the LM rule (they differ only when an LM card cross-era-couples
    to another LM card, itself a check-4 violation)."""
    rows: list[Row] = []
    for m in index.values():
        pm = _s(m.parent_machine)
        cec = [c for c in (m.cross_era_couplings or []) if c.target_id]
        targets = [index.get(c.target_id) for c in cec]
        on_disk = [t for t in targets if t is not None]
        n_mm = sum(1 for t in on_disk if _s(t.parent_machine) == "MM")
        n_disk = len(on_disk)
        n_mm_dm = sum(1 for t in on_disk if _s(t.parent_machine) in ("MM", "DM"))
        if pm == "DM" and n_mm < 1:
            rows.append({"src": m.id, "coupling_id": None, "dst": None,
                         "rule": "dm_ge1_mm", "count": n_mm})
        if pm == "LM" and n_disk < 3:
            rows.append({"src": m.id, "coupling_id": None, "dst": None,
                         "rule": "lm_ge3_ondisk", "count": n_disk})
        if pm == "LM" and n_mm_dm < 3:
            rows.append({"src": m.id, "coupling_id": None, "dst": None,
                         "rule": "lm_ge3_mm_dm", "count": n_mm_dm})
    return rows


def check10_dangling_targets(index: dict[str, Any]) -> list[Row]:
    """Gate check 10 (soft): a ``target_id`` with no card behind it."""
    rows: list[Row] = []
    for m in index.values():
        for family, c in _edges(m):
            if index.get(c.target_id) is None:
                rows.append({
                    "src": m.id, "coupling_id": c.id, "dst": c.target_id,
                    "rule": "intra" if family == "COUPLES_TO" else "cross_era",
                    "kind": _s(c.kind),
                })
    return rows


def validate_lineage_dag(index: dict[str, Any]) -> list[Row]:
    """``validators._validate_lineage_dag`` (§12.1.13), but returning EVERY node
    on a cycle rather than raising on the first one — the Cypher does the same."""
    succ_to_pred: dict[str, set[str]] = {}
    nodes: set[str] = set()
    for c in index.values():
        nodes.add(c.id)
        for pred in c.successor_of or []:
            pid = pred if str(pred).startswith("machine:") else f"machine:{pred}"
            succ_to_pred.setdefault(c.id, set()).add(pid)
            nodes.add(pid)

    # Tarjan-free: a node is on a cycle iff it is reachable from itself.
    on_cycle: set[str] = set()
    for start in nodes:
        seen = {start}
        stack = list(succ_to_pred.get(start, ()))
        while stack:
            n = stack.pop()
            if n == start:
                on_cycle.add(start)
                break
            if n in seen:
                continue
            seen.add(n)
            stack.extend(succ_to_pred.get(n, ()))
    return [
        {"src": n, "coupling_id": None, "dst": n, "rule": "lineage_cycle"}
        for n in sorted(on_cycle)
    ]


def validate_lineage_temporal_order(index: dict[str, Any]) -> list[Row]:
    """``validators._validate_lineage_temporal_order``: a predecessor may not
    start after its successor. Missing predecessors are skipped (as upstream)."""
    rows: list[Row] = []
    for c in index.values():
        for pred_id in c.successor_of or []:
            pid = pred_id if str(pred_id).startswith("machine:") else f"machine:{pred_id}"
            pred = index.get(pid)
            if pred is None:
                continue
            if pred.t_active_start is not None and c.t_active_start is not None \
                    and pred.t_active_start > c.t_active_start:
                rows.append({
                    "src": c.id, "coupling_id": None, "dst": pred.id,
                    "rule": "lineage_temporal_order",
                    "succ_start": c.t_active_start, "pred_start": pred.t_active_start,
                })
    return rows


def validate_tool_set_evolution_targets(index: dict[str, Any]) -> list[Row]:
    """``validators._validate_tool_set_evolution_targets`` (§12.2.7): the target
    of a ``tool_set_evolution_of`` coupling must share the source's
    ``identity_lineage_id``. A missing SOURCE lineage is itself a violation."""
    rows: list[Row] = []
    for m in index.values():
        for family, c in _edges(m):
            if _s(c.kind) != "tool_set_evolution_of":
                continue
            t = index.get(c.target_id)
            if t is None:
                continue
            if not m.identity_lineage_id or m.identity_lineage_id != t.identity_lineage_id:
                rows.append({
                    "src": m.id, "coupling_id": c.id, "dst": t.id,
                    "rule": "lineage_mismatch", "family": family,
                    "src_lineage": m.identity_lineage_id,
                    "dst_lineage": t.identity_lineage_id,
                })
    return rows


def handoff_inverted_window(index: dict[str, Any]) -> list[Row]:
    """HANDOFF_2026-08-27 open item 1: ``t_from > t_to``. No gate check exists."""
    rows: list[Row] = []
    for m in index.values():
        for family, c in _edges(m):
            t0, t1 = _tw0(c), _tw1(c)
            if t0 is not None and t1 is not None and t0 > t1:
                rows.append({
                    "src": m.id, "coupling_id": c.id, "dst": c.target_id,
                    "rule": "inverted_window", "family": family,
                    "kind": _s(c.kind), "t_from": t0, "t_to": t1,
                })
    return rows


def handoff_tool_set_evolution_newer_target(index: dict[str, Any]) -> list[Row]:
    """HANDOFF_2026-08-27: ``tool_set_evolution_of`` pointing at a NEWER target."""
    rows: list[Row] = []
    for m in index.values():
        for family, c in _edges(m):
            if _s(c.kind) != "tool_set_evolution_of":
                continue
            t = index.get(c.target_id)
            if t is None or t.t_active_start is None or m.t_active_start is None:
                continue
            if t.t_active_start > m.t_active_start:
                rows.append({
                    "src": m.id, "coupling_id": c.id, "dst": t.id,
                    "rule": "target_newer_than_source", "family": family,
                    "src_start": m.t_active_start, "dst_start": t.t_active_start,
                })
    return rows


# --------------------------------------------------------------------------- #
# Suite                                                                       #
# --------------------------------------------------------------------------- #

#: ``{constraint name (== the .cypher file stem): callable(index) -> rows}``
CHECKS = {
    "gate_check2_arrow_of_time": check2_arrow_of_time,
    "gate_check3_empty_window": check3_empty_window,
    "gate_check4_parent_machine": check4_parent_machine,
    "gate_check5_cross_era_kind_path_type": check5_cross_era_kind_path_type,
    "gate_check6_density": check6_density,
    "gate_check10_dangling_targets": check10_dangling_targets,
    "handoff_inverted_window": handoff_inverted_window,
    "handoff_tool_set_evolution_newer_target": handoff_tool_set_evolution_newer_target,
    "validate_lineage_dag": validate_lineage_dag,
    "validate_lineage_temporal_order": validate_lineage_temporal_order,
    "validate_tool_set_evolution_targets": validate_tool_set_evolution_targets,
}


def run_python_checks(
    index: dict[str, Any], *, apply_exemption: bool = True
) -> dict[str, list[Row]]:
    """Run every check over a ``{card id: Machine}`` index.

    The exemption-aware check is run twice, mirroring
    :func:`prime_radiant.graph.runner.run_constraints`: once as intended and once
    under ``<name>__no_exemption`` with the family-(2) exemption switched off.
    """
    out: dict[str, list[Row]] = {}
    for name, fn in CHECKS.items():
        if name == "gate_check3_empty_window":
            out[name] = check3_empty_window(index, apply_exemption=apply_exemption)
            out[name + "__no_exemption"] = check3_empty_window(index, apply_exemption=False)
        else:
            out[name] = fn(index)
    return out


def load_index(cards_dir: str | Path) -> dict[str, Any]:
    """``{card id: Machine}`` via the gate's own loader — one parse, one index,
    so the Python side of the harness sees exactly the corpus the gate sees."""
    return gate_module().load_all(Path(cards_dir)).index


#: Message-signature → the structured check whose rows it should match, used by
#: :mod:`~prime_radiant.graph.compare` to prove the port did not drift from the
#: real gate. Each value is ``(check name, substring test)``.
GATE_SIGNATURES: dict[str, tuple[str, str]] = {
    "check2": ("gate_check2_arrow_of_time", "§8.1 "),
    "check3": ("gate_check3_empty_window", "EMPTY WINDOW "),
    "check4_cross": ("gate_check4_parent_machine", "§12.1.6 cross-era coupling"),
    "check4_intra": ("gate_check4_parent_machine", "intra-era coupling to "),
    "check5_kind": ("gate_check5_cross_era_kind_path_type", "missing kind"),
    "check5_path": ("gate_check5_cross_era_kind_path_type", "missing path_type"),
    "check6_dm": ("gate_check6_density", "DM card needs >=1"),
    "check6_lm": ("gate_check6_density", "LM card needs >=3"),
    "check10_intra": ("gate_check10_dangling_targets", "dangling coupling target"),
    "check10_cross": ("gate_check10_dangling_targets", "dangling cross-era target"),
}


def gate_message_counts(cards_dir: str | Path) -> dict[str, int]:
    """Run the REAL ``scripts/gate_cards.py`` over the corpus (no baseline) and
    count its raw hard+soft messages per signature in :data:`GATE_SIGNATURES`."""
    gate = gate_module()
    corpus = gate.load_all(Path(cards_dir))
    report = gate.run_gate([], cards_dir=Path(cards_dir), all_cards=True,
                           baseline=None, corpus=corpus)
    msgs = list(report.hard) + list(report.waived) + list(report.soft)
    return {k: sum(1 for m in msgs if sig in m) for k, (_, sig) in GATE_SIGNATURES.items()}


def structured_counts_by_signature(results: dict[str, list[Row]]) -> dict[str, int]:
    """The same counts, computed from the structured Python rows."""
    rule_of = {
        "check2": ("gate_check2_arrow_of_time", {"own_start", "target_start"}),
        "check3": ("gate_check3_empty_window", {"target_end", "own_end"}),
        "check4_cross": ("gate_check4_parent_machine", {"cross_era_same_parent"}),
        "check4_intra": ("gate_check4_parent_machine", {"intra_era_diff_parent"}),
        "check5_kind": ("gate_check5_cross_era_kind_path_type", {"missing_kind"}),
        "check5_path": ("gate_check5_cross_era_kind_path_type", {"missing_path_type"}),
        "check6_dm": ("gate_check6_density", {"dm_ge1_mm"}),
        "check6_lm": ("gate_check6_density", {"lm_ge3_ondisk"}),
        "check10_intra": ("gate_check10_dangling_targets", {"intra"}),
        "check10_cross": ("gate_check10_dangling_targets", {"cross_era"}),
    }
    return {
        key: sum(1 for r in results.get(check, []) if r["rule"] in rules)
        for key, (check, rules) in rule_of.items()
    }


def line_counts(module_path: Path | None = None) -> dict[str, int]:
    """Non-blank, non-comment, non-docstring lines of each check function body
    (plus its ``def`` line) — the memo's Python-side line-count metric."""
    import ast

    path = module_path or Path(__file__)
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    lines = src.splitlines()
    out: dict[str, int] = {}
    fn_to_check = {fn.__name__: name for name, fn in CHECKS.items()}
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or node.name not in fn_to_check:
            continue
        body = node.body
        if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
            body = body[1:]  # drop the docstring
        if not body:
            out[fn_to_check[node.name]] = 1
            continue
        lo = min(b.lineno for b in body)
        hi = max(getattr(b, "end_lineno", b.lineno) for b in body)
        n = sum(
            1
            for ln in lines[lo - 1: hi]
            if ln.strip() and not ln.strip().startswith("#")
        )
        out[fn_to_check[node.name]] = n + 1  # + the `def` line
    return out


__all__ = [
    "CHECKS",
    "GATE_SIGNATURES",
    "gate_message_counts",
    "line_counts",
    "load_index",
    "run_python_checks",
    "structured_counts_by_signature",
]
