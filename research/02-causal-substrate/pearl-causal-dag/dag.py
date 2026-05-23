"""
dag.py — Causal spine for the Prime Radiant simulator.

Structural Causal Model (SCM) built over Bryant schema nodes. Nodes are
typed state variables from the Wave 0 inventory; edges are direct causal
influences. The time_unroll() function resolves cyclic feedback (Turchin /
Geels / Meadows) into a valid DAG by copying nodes across timesteps and
redirecting feedback edges forward in time.

Pearl's operational rule (2024-26 CausalLens interview): LLMs populate
structural equations and propose edits; this module validates structural
validity. LLMs do not perform causal inference; the DAG topology is
hand-authored from theoretical priors.

Pure stdlib implementation — no networkx required. For production, replace
_SimpleGraph with nx.DiGraph and wire do() into dowhy.CausalModel for the
Identify/Estimate/Refute steps.

Passes: python -c "import dag; print(dag.__all__)"
"""

from __future__ import annotations

import copy
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

__all__ = [
    "StructuralCausalModel",
    "add_node",
    "delete_edge",
    "add_edge",
    "merge_nodes",
    "split_node",
    "do",
    "time_unroll",
    "is_valid_edit",
    "populate_equations",
    "EditType",
]

# ---------------------------------------------------------------------------
# Minimal directed-graph backend (stdlib-only)
# ---------------------------------------------------------------------------

class _SimpleGraph:
    """Minimal directed graph: adjacency dicts for successors and predecessors."""

    def __init__(self):
        self._succ: Dict[str, Set[str]] = {}  # node -> {children}
        self._pred: Dict[str, Set[str]] = {}  # node -> {parents}

    def add_node(self, n: str) -> None:
        if n not in self._succ:
            self._succ[n] = set()
            self._pred[n] = set()

    def remove_node(self, n: str) -> None:
        for child in list(self._succ.get(n, [])):
            self._pred[child].discard(n)
        for parent in list(self._pred.get(n, [])):
            self._succ[parent].discard(n)
        self._succ.pop(n, None)
        self._pred.pop(n, None)

    def add_edge(self, u: str, v: str) -> None:
        self.add_node(u)
        self.add_node(v)
        self._succ[u].add(v)
        self._pred[v].add(u)

    def remove_edge(self, u: str, v: str) -> None:
        self._succ[u].discard(v)
        self._pred[v].discard(u)

    def has_edge(self, u: str, v: str) -> bool:
        return v in self._succ.get(u, set())

    def has_node(self, n: str) -> bool:
        return n in self._succ

    def nodes(self) -> List[str]:
        return list(self._succ.keys())

    def successors(self, n: str) -> List[str]:
        return list(self._succ.get(n, []))

    def predecessors(self, n: str) -> List[str]:
        return list(self._pred.get(n, []))

    def edges(self) -> List[Tuple[str, str]]:
        return [(u, v) for u, vs in self._succ.items() for v in vs]

    def is_dag(self) -> bool:
        """DFS-based cycle detection (Kahn's algorithm on a copy)."""
        in_degree: Dict[str, int] = {n: len(self._pred[n]) for n in self._succ}
        queue = [n for n, d in in_degree.items() if d == 0]
        count = 0
        while queue:
            u = queue.pop()
            count += 1
            for v in self._succ[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)
        return count == len(self._succ)

    def __deepcopy__(self, memo):
        new = _SimpleGraph()
        new._succ = {k: set(v) for k, v in self._succ.items()}
        new._pred = {k: set(v) for k, v in self._pred.items()}
        return new


# ---------------------------------------------------------------------------
# Core SCM container
# ---------------------------------------------------------------------------

class StructuralCausalModel:
    """
    A Structural Causal Model wrapping a _SimpleGraph.

    Nodes are named state variables (str). Each node carries:
      - equation: callable f(parents_dict, noise) -> float, or None (stub)
      - node_type: Bryant category ("machine" | "place" | "path" | "throughput")
      - machine_era: "MM" | "DM" | "LM" | "cross"
      - phase: "dawn" | "day" | "dusk"
      - intervened: bool (set by do())

    Bryant schema alignment:
      - machine nodes map to Bryant's universal machines (any entity operating
        on inputs to produce outputs — corporeal/incorporeal, heavy/light, etc.)
      - place nodes map to Bryant's chora (containers with emergent properties)
      - path nodes map to Bryant's topological path-machines (constrain motion)
      - throughput nodes map to Smil-style energy/material flow scalars
    """

    def __init__(self):
        self._g = _SimpleGraph()
        self._equations: Dict[str, Optional[Callable]] = {}
        self._meta: Dict[str, Dict[str, Any]] = {}

    @property
    def graph(self) -> _SimpleGraph:
        return self._g

    def nodes(self) -> List[str]:
        return self._g.nodes()

    def edges(self) -> List[Tuple[str, str]]:
        return self._g.edges()

    def __deepcopy__(self, memo):
        new = StructuralCausalModel()
        new._g = copy.deepcopy(self._g)
        new._equations = dict(self._equations)
        new._meta = {k: dict(v) for k, v in self._meta.items()}
        return new


# ---------------------------------------------------------------------------
# API functions
# ---------------------------------------------------------------------------

def add_node(
    scm: StructuralCausalModel,
    name: str,
    parents: List[str],
    equation: Optional[Callable] = None,
    node_type: str = "machine",
    machine_era: str = "MM",
    phase: str = "day",
) -> StructuralCausalModel:
    """
    Add a node to the SCM and wire its parent edges.

    Well-formedness checks:
      - name must not already exist
      - all parents must already exist
      - adding (parent → name) edges must not create a cycle

    Fails if: name collision; unknown parent; cycle introduced.
    If any check fails, the SCM is left unchanged (atomic rollback).
    """
    if scm.graph.has_node(name):
        raise ValueError(f"Node '{name}' already exists. Use add_edge or edit equation.")
    for p in parents:
        if not scm.graph.has_node(p):
            raise ValueError(f"Parent '{p}' not in SCM. Add it first.")

    scm.graph.add_node(name)
    scm._equations[name] = equation
    scm._meta[name] = {
        "node_type": node_type,
        "machine_era": machine_era,
        "phase": phase,
        "intervened": False,
    }
    for p in parents:
        scm.graph.add_edge(p, name)

    if not scm.graph.is_dag():
        # Rollback
        scm.graph.remove_node(name)
        del scm._equations[name]
        del scm._meta[name]
        raise ValueError(
            f"Adding node '{name}' with parents {parents} would create a cycle. "
            "Use time_unroll() to handle feedback: feedback edges must point "
            "to the next timestep copy of the target variable, not the current one."
        )
    return scm


def delete_edge(
    scm: StructuralCausalModel,
    parent: str,
    child: str,
) -> StructuralCausalModel:
    """
    Remove a directed edge from parent to child.

    Always structurally valid: removing an edge cannot create a cycle.
    The child's structural equation becomes stale after deletion; call
    populate_equations() on the child to re-fit.

    Fails if: edge does not exist in the SCM.
    Bryant analogue: severing a path between two machines.
    """
    if not scm.graph.has_edge(parent, child):
        raise ValueError(f"Edge {parent} → {child} not found in SCM.")
    scm.graph.remove_edge(parent, child)
    return scm


def add_edge(
    scm: StructuralCausalModel,
    parent: str,
    child: str,
) -> StructuralCausalModel:
    """
    Add a directed edge from parent to child.

    Acyclicity check: if adding (parent → child) closes a cycle, raises
    ValueError and leaves the SCM unchanged.

    Fails if: either node does not exist; or edge would violate acyclicity.
    In the time-unrolled setting, all edges from variable_tN to variable_tM
    where N < M are automatically safe; only add_edge between same-timestep
    nodes or same-variable copies requires the cycle check.
    """
    if not scm.graph.has_node(parent):
        raise ValueError(f"Parent node '{parent}' not in SCM.")
    if not scm.graph.has_node(child):
        raise ValueError(f"Child node '{child}' not in SCM.")
    scm.graph.add_edge(parent, child)
    if not scm.graph.is_dag():
        scm.graph.remove_edge(parent, child)
        raise ValueError(
            f"Edge {parent} → {child} would create a cycle. "
            "If this is feedback (e.g. Turchin pop→...→pop), use time_unroll() "
            "and target the next-timestep copy of the child."
        )
    return scm


def merge_nodes(
    scm: StructuralCausalModel,
    n1: str,
    n2: str,
    merged_name: str,
    merged_equation: Optional[Callable] = None,
) -> StructuralCausalModel:
    """
    Merge nodes n1 and n2 into a single node merged_name.

    Identifiability check (no-common-children condition):
      The merge is identifiable iff Children(n1) ∩ Children(n2) = ∅.
      A common child Y means post-merge we cannot attribute Y's variance to
      the pre-merge components — the individual effects become non-identifiable,
      equivalent to an uncontrolled confounder. Exception: if the caller
      supplies an instrument (a variable that affects n1 but not n2 or vice
      versa), the merge may still be identifiable, but this requires
      specialized treatment outside this function.

    Fails if: n1 or n2 not in SCM; merged_name already exists; common children
    detected; or the resulting graph is not a DAG (can occur if n1 and n2 are
    mutual ancestors — i.e., n1 was a cause of n2 or vice versa).
    Bryant analogue: assembling two machines into one assemblage.
    """
    for n in (n1, n2):
        if not scm.graph.has_node(n):
            raise ValueError(f"Node '{n}' not in SCM.")
    if scm.graph.has_node(merged_name):
        raise ValueError(f"Merged name '{merged_name}' already exists in SCM.")

    children_n1 = set(scm.graph.successors(n1))
    children_n2 = set(scm.graph.successors(n2))
    common = children_n1 & children_n2
    if common:
        raise ValueError(
            f"Cannot identifiably merge {n1} and {n2}: they share downstream "
            f"children {common}. Individual effects on shared children cannot "
            "be recovered post-merge without an instrumental variable."
        )

    parents_n1 = list(scm.graph.predecessors(n1))
    parents_n2 = list(scm.graph.predecessors(n2))
    all_children = list(children_n1 | children_n2)

    scm.graph.add_node(merged_name)
    scm._meta[merged_name] = dict(scm._meta.get(n1, {}))
    scm._equations[merged_name] = merged_equation

    for p in set(parents_n1 + parents_n2):
        if p not in (n1, n2):
            scm.graph.add_edge(p, merged_name)
    for c in all_children:
        if c not in (n1, n2):
            scm.graph.add_edge(merged_name, c)

    scm.graph.remove_node(n1)
    scm.graph.remove_node(n2)
    scm._equations.pop(n1, None)
    scm._equations.pop(n2, None)
    scm._meta.pop(n1, None)
    scm._meta.pop(n2, None)

    if not scm.graph.is_dag():
        raise ValueError(
            f"Merging {n1} and {n2} produced a cycle — one was an ancestor "
            "of the other. Merging causally-ordered nodes is structurally unsafe."
        )
    return scm


def split_node(
    scm: StructuralCausalModel,
    n: str,
    into: Tuple[str, str],
    partition_parents: Optional[Tuple[List[str], List[str]]] = None,
    equations: Optional[Tuple[Optional[Callable], Optional[Callable]]] = None,
) -> StructuralCausalModel:
    """
    Split node n into two nodes into=(n1, n2).

    Identifiability check:
      The split is identifiable only if parents can be partitioned so that
      each subset preferentially drives one child (instrument-like structure).
      Supply partition_parents=([parents_for_n1], [parents_for_n2]) when an
      instrument exists. Without a partition, both children inherit all parents
      (conservative: structurally safe but under-identified — the individual
      structural equations cannot be distinguished from the merged equation).

    Fails if: n not in SCM; n1 or n2 already exist; resulting graph not a DAG.
    Bryant analogue: decomposing a machine into sub-machines.
    """
    if not scm.graph.has_node(n):
        raise ValueError(f"Node '{n}' not in SCM.")
    n1, n2 = into
    for new_name in (n1, n2):
        if scm.graph.has_node(new_name):
            raise ValueError(f"Node '{new_name}' already exists in SCM.")

    parents = list(scm.graph.predecessors(n))
    children = list(scm.graph.successors(n))

    if partition_parents is None:
        parents1, parents2 = parents, parents  # under-identified but safe
    else:
        parents1, parents2 = partition_parents

    eq1 = equations[0] if equations else None
    eq2 = equations[1] if equations else None

    scm.graph.add_node(n1)
    scm.graph.add_node(n2)
    scm._equations[n1] = eq1
    scm._equations[n2] = eq2
    scm._meta[n1] = copy.copy(scm._meta.get(n, {}))
    scm._meta[n2] = copy.copy(scm._meta.get(n, {}))

    for p in parents1:
        scm.graph.add_edge(p, n1)
    for p in parents2:
        scm.graph.add_edge(p, n2)
    for c in children:
        scm.graph.add_edge(n1, c)
        scm.graph.add_edge(n2, c)

    scm.graph.remove_node(n)
    scm._meta.pop(n, None)
    scm._equations.pop(n, None)

    if not scm.graph.is_dag():
        raise ValueError("split_node produced a cycle. Check for circular dependencies.")
    return scm


def do(
    scm: StructuralCausalModel,
    var: str,
    value: Any,
) -> StructuralCausalModel:
    """
    Pearl do-operator: do(var = value).

    Returns a new MUTILATED SCM — original is unchanged.
    The mutilated graph has all incoming edges to `var` severed, and `var`
    is fixed to a constant value (structural equation replaced with a
    constant function). Downstream propagation reflects the post-intervention
    distribution.

    In the time-unrolled setting: do(MM_active_t25 = 0) only affects
    MM_active at timestep t25 and its descendants. MM_active_t0 is
    unaffected — this is the correct semantics for "MM turns off at step 25,
    not retroactively."

    Fails if: var not in SCM.

    Example:
        mutilated = do(scm, "fiat_progress_credibility_t25", 0.0)
        # Severs legibility_coverage_t0, class_agency_ratio_t0,
        # print_titles_per_capita_t0 as parents of FPC_t25.
        # DM_active_t50 now computed without the MM-suppression term.
    """
    if not scm.graph.has_node(var):
        raise ValueError(f"Variable '{var}' not in SCM.")
    mutilated = copy.deepcopy(scm)
    for p in list(mutilated.graph.predecessors(var)):
        mutilated.graph.remove_edge(p, var)
    fixed_value = value
    mutilated._equations[var] = lambda _parents, _noise: fixed_value
    mutilated._meta[var]["intervened"] = True
    mutilated._meta[var]["intervention_value"] = value
    return mutilated


def time_unroll(
    scm: StructuralCausalModel,
    n_steps: int,
    step_yr: int = 25,
    feedback_edges: Optional[List[Tuple[str, str]]] = None,
    start_yr: int = 0,
) -> StructuralCausalModel:
    """
    Produce a time-unrolled DAG from a synchronic SCM that may contain cycles.

    Each node X becomes X_t<year> for years start_yr, start_yr+step_yr, ...
    Example: population → population_t0, population_t25, ..., population_t100.

    Ordinary edges (X → Y, not in feedback_edges) become contemporaneous:
      X_tk → Y_tk (same timestep)

    Feedback edges listed in feedback_edges (edges that would close cycles in
    the synchronic model, e.g. INST → POP in Turchin) become cross-step:
      X_tk → Y_{tk+step_yr}  (always one step forward, resolving the cycle)

    Persistence edges (X_tk → X_{tk+step_yr}) are auto-added for all nodes.

    Turchin secular cycle example:
      feedback_edges=[("INST", "POP")]  →  INST_t75 → POP_t100
      (not INST → POP at same timestep, which would be harmless but
       semantically wrong — the cycle resolves across timesteps, not within.)

    Fails if: n_steps < 1; or (pathologically) result is not a DAG after
    unrolling. If the latter occurs, a feedback edge was missed — add it to
    feedback_edges and retry.
    """
    if n_steps < 1:
        raise ValueError("n_steps must be >= 1.")
    feedback_set: Set[Tuple[str, str]] = set(feedback_edges) if feedback_edges else set()
    unrolled = StructuralCausalModel()
    years = [start_yr + i * step_yr for i in range(n_steps + 1)]
    labels = [f"t{yr}" for yr in years]

    # Add all time-indexed copies of every node
    for label in labels:
        for node in scm.nodes():
            uname = f"{node}_{label}"
            unrolled.graph.add_node(uname)
            unrolled._equations[uname] = scm._equations.get(node)
            meta = copy.copy(scm._meta.get(node, {}))
            meta["timestep"] = label
            meta["original_node"] = node
            unrolled._meta[uname] = meta

    # Add causal edges (contemporaneous) and feedback edges (cross-step)
    for i, label in enumerate(labels):
        # Ordinary causal edges in the synchronic SCM become contemporaneous
        for (u, v) in scm.edges():
            u_t = f"{u}_{label}"
            v_t = f"{v}_{label}"
            unrolled.graph.add_edge(u_t, v_t)

        # Feedback edges become cross-step (one timestep forward).
        # These may or may not be in scm.edges() — callers typically omit them
        # from the synchronic SCM to avoid triggering the acyclicity check there.
        if i < n_steps:
            next_label = labels[i + 1]
            for (u, v) in feedback_set:
                if scm.graph.has_node(u) and scm.graph.has_node(v):
                    u_t = f"{u}_{label}"
                    v_next = f"{v}_{next_label}"
                    unrolled.graph.add_edge(u_t, v_next)

        # Persistence edges: every node persists to next step
        if i < n_steps:
            next_label = labels[i + 1]
            for node in scm.nodes():
                unrolled.graph.add_edge(f"{node}_{label}", f"{node}_{next_label}")

    if not unrolled.graph.is_dag():
        raise ValueError(
            "Time-unrolled graph is not acyclic. A feedback edge was not listed "
            "in feedback_edges. All edges that form cycles in the synchronic SCM "
            "must be included. Re-check the original graph for cycles and add "
            "the offending edge(s) to feedback_edges."
        )
    return unrolled


def is_valid_edit(edit: Dict[str, Any], scm: StructuralCausalModel) -> bool:
    """
    Predicate: returns True iff the proposed edit is structurally valid on scm.

    edit dict format:
      {"type": EditType.ADD_NODE, "name": str, "parents": [...], ...}
      {"type": EditType.DELETE_EDGE, "parent": str, "child": str}
      {"type": EditType.ADD_EDGE, "parent": str, "child": str}
      {"type": EditType.MERGE_NODES, "n1": str, "n2": str, "merged_name": str}
      {"type": EditType.SPLIT_NODE, "n": str, "into": (str, str)}
      {"type": EditType.DO, "var": str, "value": Any}

    Does NOT mutate scm. All validation errors are caught and return False.
    Used by the ensemble debate validator to prune LLM proposals before commit.

    Fails gracefully on: KeyError (missing field), ValueError (structural
    violation), TypeError (wrong type) — all return False.
    """
    try:
        test_scm = copy.deepcopy(scm)
        t = edit.get("type")
        if t == EditType.ADD_NODE:
            add_node(test_scm, edit["name"], edit.get("parents", []), edit.get("equation"))
        elif t == EditType.DELETE_EDGE:
            delete_edge(test_scm, edit["parent"], edit["child"])
        elif t == EditType.ADD_EDGE:
            add_edge(test_scm, edit["parent"], edit["child"])
        elif t == EditType.MERGE_NODES:
            merge_nodes(test_scm, edit["n1"], edit["n2"], edit["merged_name"])
        elif t == EditType.SPLIT_NODE:
            split_node(test_scm, edit["n"], edit["into"])
        elif t == EditType.DO:
            do(test_scm, edit["var"], edit["value"])
        else:
            return False
        return True
    except (ValueError, KeyError, TypeError):
        return False


def populate_equations(
    scm: StructuralCausalModel,
    llm: Any,
    node_names: Optional[List[str]] = None,
) -> StructuralCausalModel:
    """
    LLM-as-functional-approximator interface stub.

    For each target node, calls llm.complete(prompt) with a structured prompt
    that includes: node name, machine_era, phase, parent list, and theoretical
    context from the World Machines framework. The LLM returns a specification
    of the structural equation f(parents, noise) in natural language; this
    function stores it as the equation value.

    Pearl's 2024-26 rule: the LLM does not perform causal inference. It
    approximates the functional form from pretraining priors. The DAG topology
    is hand-authored; the LLM only fills in the equations.

    Causal Parrots caveat (Zecevic et al. 2023): equation specs returned by
    LLMs may reflect training-data correlations rather than genuine causal
    mechanisms. All LLM-populated equations should be reviewed by a domain
    expert before the structural equation is treated as authoritative.

    Interface contract for llm object: must expose .complete(prompt: str) -> str.
    If llm is None (stub mode), equations remain None. Nodes without equations
    will raise NotImplementedError on evaluation.

    Fails if: llm is not None but lacks .complete method.
    """
    targets = node_names if node_names is not None else scm.nodes()
    if llm is None:
        return scm

    for node in targets:
        meta = scm._meta.get(node, {})
        parents = scm.graph.predecessors(node)
        prompt = (
            f"You are encoding a structural equation for the Prime Radiant simulator.\n"
            f"Node: {node}\n"
            f"Bryant node_type: {meta.get('node_type', 'machine')}\n"
            f"Machine era: {meta.get('machine_era', 'unknown')}\n"
            f"Phase: {meta.get('phase', 'unknown')}\n"
            f"Parents (direct causal inputs): {parents}\n\n"
            f"Specify the structural equation: how do the parent variables causally "
            f"determine {node}? State: (1) direction and sign of each parent's effect, "
            f"(2) approximate magnitude relative to the dominant term, "
            f"(3) any threshold or nonlinearity. Use the World Machines theoretical "
            f"context (Rao/Turchin/Geels/Smil) to justify functional form choices.\n"
            f"Output format: f({', '.join(parents)}, noise) = ..."
        )
        spec = llm.complete(prompt)
        scm._equations[node] = spec
    return scm


# ---------------------------------------------------------------------------
# Edit type constants
# ---------------------------------------------------------------------------

class EditType:
    """String constants for edit dict 'type' field."""
    ADD_NODE = "add_node"
    DELETE_EDGE = "delete_edge"
    ADD_EDGE = "add_edge"
    MERGE_NODES = "merge_nodes"
    SPLIT_NODE = "split_node"
    DO = "do"


# ---------------------------------------------------------------------------
# Example: Turchin secular cycle unrolled (runnable demo)
# ---------------------------------------------------------------------------

def _turchin_demo() -> StructuralCausalModel:
    """
    Build and time-unroll the Turchin secular cycle SCM.

    Synchronic cycle (invalid in Pearl SCM):
      POP → EOVR → FSCL → INST → POP

    After time_unroll(n_steps=4, step_yr=25, feedback_edges=[("INST","POP")]):
      INST_t75 → POP_t100  (forward edge, not a cycle)

    Wave 0 variable mappings:
      EOVR ↔ excess_complexity_index
      FSCL ↔ legibility_overhead (when overhead > coordination yield)
      INST ↔ fiat_progress_credibility (inversely)
    """
    base = StructuralCausalModel()
    add_node(base, "POP",  [], machine_era="MM", node_type="throughput")
    add_node(base, "EOVR", ["POP"],  machine_era="MM", node_type="machine")
    add_node(base, "FSCL", ["EOVR"], machine_era="MM", node_type="machine")
    add_node(base, "INST", ["FSCL"], machine_era="MM", node_type="machine")
    # NOTE: Cannot add INST → POP here — it creates a cycle in the synchronic SCM.
    # time_unroll handles it by redirecting INST_tk → POP_{tk+25}.
    return time_unroll(
        base,
        n_steps=4,
        step_yr=25,
        feedback_edges=[("INST", "POP")],
    )


if __name__ == "__main__":
    scm = _turchin_demo()
    nodes = scm.nodes()
    edges = scm.edges()
    print(f"Turchin unrolled: {len(nodes)} nodes, {len(edges)} edges")
    feedback = [(u, v) for u, v in edges if "INST" in u and "POP" in v]
    print(f"Feedback edge (formerly cyclic, now forward): {feedback}")
    print("Is DAG:", scm.graph.is_dag())
