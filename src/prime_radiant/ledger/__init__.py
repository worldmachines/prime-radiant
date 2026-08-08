"""WS1 — the Potentials & Tension Ledger.

The two derived corpora the prophecy head feeds on, plus the standing briefs
that join them. Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §6, §15.

* :mod:`~prime_radiant.ledger.prime_movers` — trajectory classification over the
  canonical state-variable registry (``compounding | linear | saturating |
  decaying``), with the §15.3 ``integrable`` flag.
* :mod:`~prime_radiant.ledger.tensions` — lenient parser for the ``## Tensions``
  card heading, plus a flag-gated model miner over coupled headingless pairs.
* :mod:`~prime_radiant.ledger.briefs` — prime movers × tensions × era context →
  standing prophecy briefs with window blocks and trigger sets.
* :mod:`~prime_radiant.ledger.registry` — the curated ``integrable`` mapping.
* :mod:`~prime_radiant.ledger.duckdb_io` — DDL + Kedro dataset for the three
  tables.

Everything here is deterministic (trunk invariant 1). The single exception is
the tension miner, which is **disabled by default** and must be switched on in
``conf/base/parameters_ledger.yml``.
"""

from __future__ import annotations

from .briefs import build_briefs
from .duckdb_io import LedgerTableDataset, init_ledger_schema
from .prime_movers import build_prime_movers, classify_trajectory
from .registry import INTEGRABLE_BY_VARIABLE, is_integrable
from .tensions import build_tensions, mine_tensions

__all__ = [
    "INTEGRABLE_BY_VARIABLE",
    "LedgerTableDataset",
    "build_briefs",
    "build_prime_movers",
    "build_tensions",
    "classify_trajectory",
    "init_ledger_schema",
    "is_integrable",
    "mine_tensions",
]
