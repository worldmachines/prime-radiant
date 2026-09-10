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

# --------------------------------------------------------------------------- #
# The family-(2) exemption — ONE definition, imported                         #
# --------------------------------------------------------------------------- #
# The authority is ``scripts/gate_cards.py`` (WS-P2, 2026-09-08):
# ``INHERITANCE_FAMILY_KINDS`` + ``is_inheritance_family``. The graph package
# imports it through :mod:`prime_radiant.graph._gate` rather than re-typing it,
# so the Cypher side and the Python side of the pilot cannot test different
# rules. The constants and :func:`mirror_is_inheritance_family` below are a
# FALLBACK for the case where ``scripts/`` is not on disk; ``tests/graph``
# asserts the mirror and the gate agree on every coupling kind in the corpus.

#: Family (2a): kinds whose NAME carries one of these tokens.
DEFAULT_EXEMPT_TOKENS: tuple[str, ...] = ("inherit", "descend", "succeed", "successor")
#: Family (2b): name-invisible template / membership / lineage kinds, plus the
#: (2a) spellings the gate lists explicitly. Mirrors
#: ``gate_cards.INHERITANCE_FAMILY_KINDS`` exactly.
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


def requires_co_liveness(
    kind: str | None,
    *,
    exempt_tokens: Iterable[str] | None = None,
    exempt_kinds: Iterable[str] | None = None,
) -> bool:
    """Does a coupling of this ``kind`` assert a period of co-liveness?

    True for family (1) — concurrent-interaction kinds, whose window must fall
    inside both endpoints' lifespans. False for family (2) — inheritance /
    succession / descent / template kinds, whose window marks the MOMENT of
    inheriting and may legitimately postdate the target's ``t_active_end``.
    A missing kind is family (1): the safe default is to check, since a false
    negative is exactly the escalation-#1 failure.

    With no explicit lists this delegates to the gate's own function (see the
    block above). Pass ``exempt_tokens`` / ``exempt_kinds`` only to test an
    alternative rule — the pipeline never does.
    """
    if kind is None or kind == "":
        return True
    if exempt_tokens is None and exempt_kinds is None:
        from ._gate import is_inheritance_family

        return not is_inheritance_family(kind)
    return not mirror_is_inheritance_family(
        kind,
        exempt_tokens=exempt_tokens if exempt_tokens is not None else DEFAULT_EXEMPT_TOKENS,
        exempt_kinds=exempt_kinds if exempt_kinds is not None else DEFAULT_EXEMPT_KINDS,
    )


__all__ = [
    "COUPLES_TO_DDL",
    "CROSS_ERA_COUPLES_TO_DDL",
    "DDL",
    "DEFAULT_EXEMPT_KINDS",
    "DEFAULT_EXEMPT_TOKENS",
    "MACHINE_DDL",
    "mirror_is_inheritance_family",
    "SUCCEEDS_DDL",
    "requires_co_liveness",
]
