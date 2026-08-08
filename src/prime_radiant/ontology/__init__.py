"""WS7 — ontological paths: neurosymbolic context guidance (plan §16).

The trunk was already a hybrid — a neural reasoner calling deterministic
symbolic tools over a typed KG. WS7 adds the missing direction of control:
**the symbolic side steering the neural side's input**. Instead of stuffing a
flat corpus index into the window and hoping the model finds the relevant
cards, a versioned *path grammar* walks the KG, and only the card slices that
the walk actually binds are packed into the context.

Three modules, one seam:

- :mod:`~prime_radiant.ontology.grammars` — path grammars as inert data.
- :mod:`~prime_radiant.ontology.walker` — a generic, deterministic interpreter
  for the hop kinds; grammar in, ranked bound paths out.
- :mod:`~prime_radiant.ontology.packer` — :class:`PathContextAssembler`, the
  second implementation of :class:`prime_radiant.trunk.context.ContextAssembler`,
  which turns bound paths into a budgeted :class:`~prime_radiant.trunk.context.ContextBundle`.

Usage::

    from prime_radiant.ontology import PathContextAssembler, get_grammar
    from prime_radiant.trunk.api import ask

    result = ask(
        "What is loading under the joint-stock company?",
        head="query",
        context_assembler=PathContextAssembler(get_grammar("causal_chain")),
    )
    result.sidecar["ontological_path"]   # {'grammar': 'causal_chain@v1', 'bound_nodes': [...]}
"""

from .grammars import (
    GRAMMARS,
    CrossFilter,
    Filter,
    Grammar,
    GrammarError,
    Hop,
    RankKey,
    get_grammar,
    register_grammar,
    validate_grammar,
)
from .packer import PathContextAssembler
from .walker import BoundPath, BoundValue, WalkResult, walk

__all__ = [
    "GRAMMARS",
    "BoundPath",
    "BoundValue",
    "CrossFilter",
    "Filter",
    "Grammar",
    "GrammarError",
    "Hop",
    "PathContextAssembler",
    "RankKey",
    "WalkResult",
    "get_grammar",
    "register_grammar",
    "validate_grammar",
    "walk",
]
