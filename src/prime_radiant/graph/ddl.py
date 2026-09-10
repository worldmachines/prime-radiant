"""Cypher DDL for the pilot graph, and the one data-model rule it bakes in.

The graph is deliberately narrow: only what the structural-constraint suite
needs. ``Machine`` nodes carry the lifespan + era fields the checks read;
the two coupling rel tables carry EVERY coupling attribute the shredder emits
(``docs/CARD_TO_KG.md`` §2) — including the v0.2 ``relation_direction`` that
``kg/shred.py`` dropped until 2026-09-08 — plus one derived boolean.

That boolean, ``co_liveness_required``, is how the inheritance-family
exemption of the empty-window check is expressed: as a per-edge PROPERTY set
at load time from ``parameters_graph.yml``, never as a string test inside a
query. The rule itself is :func:`requires_co_liveness`, mirroring the family-(2)
block above ``class Coupling`` in ``schema.py``.
"""

from __future__ import annotations

from typing import Iterable

MACHINE_DDL = """
CREATE NODE TABLE Machine(
    id                  STRING PRIMARY KEY,
    name                STRING,
    parent_machine      STRING,
    phase_in_parent     STRING,
    t_emerge            INT64,
    t_active_start      INT64,
    t_active_end        INT64,
    identity_lineage_id STRING,
    is_stub             BOOLEAN
)
""".strip()

# Column order matters: COPY FROM a parquet file maps by position, and the
# first two rel-table columns are always FROM / TO.
COUPLES_TO_DDL = """
CREATE REL TABLE COUPLES_TO(
    FROM Machine TO Machine,
    coupling_id          STRING,
    kind                 STRING,
    strength             DOUBLE,
    t_from               INT64,
    t_to                 INT64,
    causal_kind          STRING,
    confidence           DOUBLE,
    relation_direction   STRING,
    co_liveness_required BOOLEAN
)
""".strip()

CROSS_ERA_COUPLES_TO_DDL = """
CREATE REL TABLE CROSS_ERA_COUPLES_TO(
    FROM Machine TO Machine,
    coupling_id          STRING,
    kind                 STRING,
    path_type            STRING,
    strength             DOUBLE,
    t_from               INT64,
    t_to                 INT64,
    observable_signal    STRING,
    causal_kind          STRING,
    confidence           DOUBLE,
    relation_direction   STRING,
    co_liveness_required BOOLEAN
)
""".strip()

# (successor)-[:SUCCEEDS]->(predecessor), from the shredder's ``:succeeds``
# triples (``successor_of`` on the card) — the edge set validators.py's
# lineage-DAG and temporal-order checks read.
SUCCEEDS_DDL = """
CREATE REL TABLE SUCCEEDS(
    FROM Machine TO Machine,
    succession_type STRING
)
""".strip()

DDL: tuple[str, ...] = (MACHINE_DDL, COUPLES_TO_DDL, CROSS_ERA_COUPLES_TO_DDL, SUCCEEDS_DDL)

#: Family (2a): kinds whose NAME carries one of these tokens.
DEFAULT_EXEMPT_TOKENS: tuple[str, ...] = ("inherit", "descend", "succeed", "successor")
#: Family (2b): name-invisible template / membership / lineage kinds.
DEFAULT_EXEMPT_KINDS: tuple[str, ...] = ("modeled_on", "tool_set_evolution_of", "instance_of")


def requires_co_liveness(
    kind: str | None,
    *,
    exempt_tokens: Iterable[str] = DEFAULT_EXEMPT_TOKENS,
    exempt_kinds: Iterable[str] = DEFAULT_EXEMPT_KINDS,
) -> bool:
    """Does a coupling of this ``kind`` assert a period of co-liveness?

    True for family (1) — concurrent-interaction kinds, whose window must fall
    inside both endpoints' lifespans. False for family (2) — inheritance /
    succession / descent / template kinds, whose window marks the MOMENT of
    inheriting and may legitimately postdate the target's ``t_active_end``.
    An unknown or missing kind is treated as family (1): the safe default is
    to check, since a false negative is exactly the escalation-#1 failure.
    """
    if not kind:
        return True
    k = str(kind).lower()
    if k in {x.lower() for x in exempt_kinds}:
        return False
    return not any(tok.lower() in k for tok in exempt_tokens)


__all__ = [
    "COUPLES_TO_DDL",
    "CROSS_ERA_COUPLES_TO_DDL",
    "DDL",
    "DEFAULT_EXEMPT_KINDS",
    "DEFAULT_EXEMPT_TOKENS",
    "MACHINE_DDL",
    "SUCCEEDS_DDL",
    "requires_co_liveness",
]
