"""WS-G — LadybugDB pilot: an embedded property graph of the corpus, built
ALONGSIDE the DuckDB store from the same shred, with the structural-constraint
checks ported to Cypher.

This package is a reversible experiment (docs/PLAN_PROVENANCE_AND_GRAPH.md §3
"WS-G"). Its verdict is written in ``docs/GRAPH_PILOT_DECISION.md``; if the
verdict is "Python", the whole package is deleted at no loss — the cards are
the source of truth and every store is derived.

Modules
-------
ddl        Cypher DDL for the ``Machine`` node table and the ``COUPLES_TO`` /
           ``CROSS_ERA_COUPLES_TO`` / ``SUCCEEDS`` rel tables, plus the
           co-liveness family rule the empty-window check depends on.
loader     triples (the ingest_cards shred) → pyarrow tables → LadybugDB.
runner     executes every ``constraints/*.cypher`` file, one violation per row.
compare    Python-vs-Cypher harness: runs the real ``scripts/gate_cards.py``
           and ``prime_radiant.validators`` as the Python side and diffs the
           violation sets against the Cypher suite.

``ladybug`` is imported lazily inside the functions that need it so the rest
of the package (and its tests) can skip cleanly where the wheel is absent.
"""

# Only ``compare_corpus`` is re-exported: binding the name ``compare`` here
# would shadow the ``prime_radiant.graph.compare`` SUBMODULE on the package.
from .compare import compare_corpus
from .ddl import DDL, requires_co_liveness
from .loader import build_graph, connect, rows_from_triples
from .python_checks import run_python_checks
from .runner import list_constraints, run_constraints

__all__ = [
    "DDL",
    "compare_corpus",
    "build_graph",
    "connect",
    "list_constraints",
    "requires_co_liveness",
    "rows_from_triples",
    "run_constraints",
    "run_python_checks",
]
