"""Path grammars — declarative traversal templates over the trunk's KG.

Plan §16.2.1: *declarative, versioned traversal templates over the KG's type
system … a grammar is a sequence of typed hops with binding constraints*, and
§16.4: *grammars are data, not code forks — adding a grammar must not touch
walker or packer logic.*

That constraint is what shapes this module. A :class:`Grammar` is inert data:
a versioned id, prose, an ordered tuple of :class:`Hop` records, and a ranking
rule. The walker (:mod:`prime_radiant.ontology.walker`) is an interpreter for
the **seven hop kinds** below and knows nothing about any particular grammar;
the packer (:mod:`prime_radiant.ontology.packer`) knows nothing about hops at
all. Registering a new grammar means appending to :data:`GRAMMARS`.

The seven hop kinds (the walker's whole vocabulary)
---------------------------------------------------

``seed``
    Start rows from one table (``cards``, ``prime_movers``, ``tensions``,
    ``briefs``). No anchor.
``edge``
    Traverse ``edges`` from an anchor binding's node uri. Constrained by
    predicate, edge kind, direction, far-endpoint node kind and (optionally)
    the far endpoint's ``cards`` row. Binds the far node, and optionally the
    edge itself.
``ledger_join``
    Ledger rows whose JSON list column *contains* the anchor's card id — how a
    machine reaches its tensions, which are ledger rows and **not** KG edges.
``expand_list``
    Fan a JSON list column of an anchor row out into one binding per element
    (``prime_movers.machine_ids`` → each machine).
``shared_target``
    Nodes reachable by the same predicate from **two** anchors — the "shared
    state variables" join.
``embed_neighbors``
    Vector k-NN from an anchor card on a named embedding channel. The only
    part-neural hop; degrades to "skipped, with a reason" when the channel is
    absent (see :mod:`prime_radiant.ontology.walker`).
``readout``
    Bind a scalar field of an already-bound row. Adds no node — it is how a
    path ends on a value like a tension's rupture signal.

Filter and ordering syntax
--------------------------

:class:`Filter` fields are plain column names on single-table hops
(``seed``, ``ledger_join``) and **qualified** on ``edge`` / ``embed_neighbors``
hops, where three rows are in scope: ``edge.<col>``, ``node.<col>``,
``card.<col>``. ``order_by`` entries are ``"<field>:asc"`` / ``"<field>:desc"``
strings in the same syntax. :class:`CrossFilter` compares a candidate against
an *earlier binding* in the same partial path (topography's "must be a
different era" constraint).

Optional hops
-------------

``Hop.required=False`` lets a path survive a hop that binds nothing. A hop
whose ``anchor`` never got bound is skipped regardless of ``required`` — so
optionality cascades down a chain without any special-casing per grammar.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

#: Tables a ``seed`` or ``ledger_join`` hop may read. Anything else is a
#: grammar-spec error, not a SQL error — identifiers reach SQL by
#: interpolation, so the allowlist is the injection boundary.
SEEDABLE_TABLES: tuple[str, ...] = ("cards", "prime_movers", "tensions", "briefs")

#: Primary key per seedable table — the deterministic ordering fallback.
TABLE_KEYS: dict[str, str] = {
    "cards": "id",
    "prime_movers": "id",
    "tensions": "id",
    "briefs": "id",
}

HOP_KINDS: tuple[str, ...] = (
    "seed",
    "edge",
    "ledger_join",
    "expand_list",
    "shared_target",
    "embed_neighbors",
    "readout",
)

#: Comparison operators available to :class:`Filter`.
FILTER_OPS: tuple[str, ...] = (
    "eq",
    "ne",
    "in",
    "not_in",
    "is_null",
    "not_null",
    "gt",
    "gte",
    "lt",
    "lte",
    "contains",
)

#: Operators available to :class:`CrossFilter` (candidate vs earlier binding).
CROSS_OPS: tuple[str, ...] = ("eq", "ne")

#: Row prefixes legal in a qualified field reference on an ``edge`` hop.
ROW_PREFIXES: tuple[str, ...] = ("edge", "node", "card")

#: Embedding channels the ``embed_neighbors`` hop understands, mapped to the
#: ``cards`` column and its declared dimension (mirrors
#: ``prime_radiant.tools.query._CHANNEL_COLUMNS``).
EMBEDDING_CHANNELS: dict[str, tuple[str, int]] = {
    "semantic": ("semantic_emb", 768),
    "state": ("state_emb", 53),
    "triple": ("triple_emb", 128),
    "graph_now": ("graph_emb_now", 64),
    "graph_causal": ("graph_emb_causal", 64),
}

#: Capability tokens a grammar may declare in ``requires``. The walker checks
#: them up front and degrades (records a reason, returns no paths) rather than
#: raising when one is unmet.
CAPABILITIES: tuple[str, ...] = ("ledger", "embeddings")

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class GrammarError(ValueError):
    """A grammar spec is malformed. Raised by :func:`validate_grammar`."""


# --------------------------------------------------------------------------- #
# Spec types                                                                   #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Filter:
    """One column predicate applied to a hop's candidate rows.

    ``field`` is a bare column on single-table hops and ``<row>.<col>`` on
    ``edge`` / ``embed_neighbors`` hops. ``contains`` tests membership in a
    JSON list column (the ledger's ``machines`` / ``machine_ids``).
    """

    field: str
    op: str = "eq"
    value: Any = None


@dataclass(frozen=True)
class CrossFilter:
    """Constrain a candidate against a value already bound earlier in the path.

    Example: topography's cross-era requirement is
    ``CrossFilter("card.parent_machine", "ne", "seed_machine", "parent_machine")``
    — the neighbour's era must differ from the seed's.
    """

    field: str
    op: str
    other_binding: str
    other_field: str


@dataclass(frozen=True)
class Hop:
    """One typed hop with its binding constraints.

    Only the fields meaningful to ``kind`` are read; the rest stay at their
    defaults. :func:`validate_grammar` enforces the per-kind requirements so a
    malformed grammar fails at import/registration time, not mid-walk.
    """

    kind: str
    #: Binding name for the row/node this hop produces. Unique within a grammar.
    binds: str
    #: Binding this hop starts from. ``None`` only for ``seed``.
    anchor: str | None = None
    #: Second anchor — ``shared_target`` only.
    anchor2: str | None = None
    #: Table for ``seed`` / ``ledger_join``.
    table: str | None = None
    #: JSON list column for ``expand_list`` / ``ledger_join``; scalar column
    #: for ``readout``.
    column: str | None = None
    #: Edge predicates this hop may traverse (empty = any).
    predicates: tuple[str, ...] = ()
    #: ``shared_target`` only: predicates for one intermediate hop taken before
    #: ``predicates``. Needed because era landmarks hang off snapshots rather
    #: than cards — ``card -:hasSnapshot-> snap -:inLandmark-> landmark``.
    via_predicates: tuple[str, ...] = ()
    #: Required ``edges.kind`` values (empty = any, including NULL).
    edge_kinds: tuple[str, ...] = ()
    #: ``out`` (src=anchor), ``in`` (dst=anchor) or ``both``.
    direction: str = "out"
    #: Required ``nodes.kind`` of the far endpoint (empty = any).
    node_kinds: tuple[str, ...] = ()
    #: Also bind the traversed edge under this name (``edge`` hops).
    binds_edge: str | None = None
    #: Join the far endpoint to its ``cards`` row. Implied by any ``card.``
    #: filter or ``order_by`` key; set explicitly to require the row exists.
    join_cards: bool = False
    #: Embedding channel for ``embed_neighbors``.
    channel: str | None = None
    #: Candidate filters.
    filters: tuple[Filter, ...] = ()
    #: ``all`` = every filter must hold; ``any`` = at least one must.
    filter_mode: str = "all"
    #: Constraints against earlier bindings.
    cross: tuple[CrossFilter, ...] = ()
    #: Candidate must not equal the value bound under these names (no cycles).
    distinct_from: tuple[str, ...] = ()
    #: ``"<field>:asc"`` / ``"<field>:desc"``. Always suffixed with the hop's
    #: unique key so the order is total.
    order_by: tuple[str, ...] = ()
    #: Deterministic fan-out cap, applied *after* ordering.
    max_branch: int = 6
    #: When ``False``, a path survives this hop binding nothing.
    required: bool = True
    #: ``edge`` hops: require the edge to start no earlier than the anchor
    #: edge's ``t_from`` (causal monotonicity, as in ``tools.query.causal_path``).
    temporal_monotone: bool = False

    @property
    def anchors(self) -> tuple[str, ...]:
        return tuple(a for a in (self.anchor, self.anchor2) if a)


@dataclass(frozen=True)
class RankKey:
    """One component of a grammar's ranking rule.

    ``binding``/``field`` name a value on a bound row; ``direction`` orders it.
    Ranking is by *dense index over the distinct values actually bound*, so any
    value type sorts in either direction, and absent values always sort last.
    """

    binding: str
    field: str
    direction: str = "desc"


@dataclass(frozen=True)
class Grammar:
    """A versioned ontological path: hops plus an explicit ranking rule."""

    id: str
    version: str
    description: str
    hops: tuple[Hop, ...]
    #: Ordered ranking components, most significant first. Ties break on the
    #: bound node ids, then edge ids — so ranking is total and reproducible.
    rank_by: tuple[RankKey, ...] = ()
    #: Prose statement of the ranking rule, surfaced in the packed context and
    #: in ``--explain`` output. Required by §16.2.2 ("documented ranking rule").
    ranking_note: str = ""
    #: Bindings that name KG nodes — these become the sidecar's ``bound_nodes``.
    node_bindings: tuple[str, ...] = ()
    #: Capability tokens (see :data:`CAPABILITIES`).
    requires: tuple[str, ...] = ()
    #: Cap on ranked paths returned.
    max_paths: int = 40
    #: Hard cap on partial paths explored, so a dense corpus cannot blow up.
    max_expansions: int = 20_000

    @property
    def key(self) -> str:
        """``id@version`` — how a grammar is named in provenance and sidecars."""
        return f"{self.id}@{self.version}"

    def hop_by_binding(self, name: str) -> Hop | None:
        """The hop that *produces* ``name``.

        Deliberately matches ``binds`` only, not ``binds_edge``: an edge
        binding is a by-product of its node hop, and callers that render one
        hop's worth of output per binding must not fire twice for it.
        """
        for hop in self.hops:
            if hop.binds == name:
                return hop
        return None

    @property
    def binding_names(self) -> tuple[str, ...]:
        """Every name this grammar can bind, in hop order (edges included)."""
        names: list[str] = []
        for hop in self.hops:
            names.append(hop.binds)
            if hop.binds_edge:
                names.append(hop.binds_edge)
        return tuple(names)


# --------------------------------------------------------------------------- #
# Validation                                                                   #
# --------------------------------------------------------------------------- #

#: Fields each hop kind must supply, beyond ``kind``/``binds``.
_REQUIRED_BY_KIND: dict[str, tuple[str, ...]] = {
    "seed": ("table",),
    "edge": ("anchor",),
    "ledger_join": ("anchor", "table", "column"),
    "expand_list": ("anchor", "column"),
    "shared_target": ("anchor", "anchor2"),
    "embed_neighbors": ("anchor", "channel"),
    "readout": ("anchor", "column"),
}

#: Hop kinds whose filters/order keys use ``<row>.<col>`` qualification.
_QUALIFIED_KINDS = frozenset({"edge", "shared_target", "embed_neighbors"})


def split_order_key(entry: str) -> tuple[str, str]:
    """``"weight:desc"`` → ``("weight", "desc")``; bare field defaults to asc."""
    field_name, _, direction = entry.partition(":")
    direction = (direction or "asc").lower()
    return field_name.strip(), direction


def split_field(field_name: str) -> tuple[str | None, str]:
    """``"card.parent_machine"`` → ``("card", "parent_machine")``."""
    if "." in field_name:
        prefix, _, column = field_name.partition(".")
        return prefix, column
    return None, field_name


def _check_identifier(where: str, name: str) -> None:
    if not _IDENT_RE.match(name):
        raise GrammarError(f"{where}: {name!r} is not a valid SQL identifier")


def _check_field(where: str, field_name: str, *, qualified: bool) -> None:
    prefix, column = split_field(field_name)
    if qualified:
        if prefix is None:
            raise GrammarError(
                f"{where}: field {field_name!r} must be qualified as "
                f"one of {ROW_PREFIXES} (e.g. 'card.parent_machine')"
            )
        if prefix not in ROW_PREFIXES:
            raise GrammarError(
                f"{where}: unknown row prefix {prefix!r}; expected one of {ROW_PREFIXES}"
            )
    elif prefix is not None:
        raise GrammarError(
            f"{where}: field {field_name!r} must be an unqualified column name"
        )
    _check_identifier(where, column)


def validate_grammar(grammar: Grammar) -> Grammar:
    """Check a grammar's shape. Raises :class:`GrammarError` on any problem.

    Structural rules enforced here (so the walker can assume all of them):

    1. hop kinds are known and carry the fields their kind requires;
    2. binding names are unique and every anchor refers to an **earlier** hop's
       binding — grammars are straight-line, never cyclic;
    3. table names come from :data:`SEEDABLE_TABLES` and every column-ish
       string is a bare SQL identifier (the injection boundary);
    4. filter/cross/order operators and directions are known;
    5. ``rank_by`` and ``node_bindings`` name real bindings.
    """
    if not grammar.id or not _IDENT_RE.match(grammar.id):
        raise GrammarError(f"grammar id {grammar.id!r} must be an identifier")
    if not grammar.version:
        raise GrammarError(f"grammar {grammar.id!r}: version is required")
    if not grammar.hops:
        raise GrammarError(f"grammar {grammar.id!r}: needs at least one hop")
    if not grammar.ranking_note:
        raise GrammarError(
            f"grammar {grammar.id!r}: ranking_note is required — §16.2.2 asks "
            "for a documented ranking rule per grammar"
        )
    for capability in grammar.requires:
        if capability not in CAPABILITIES:
            raise GrammarError(
                f"grammar {grammar.id!r}: unknown capability {capability!r}; "
                f"expected one of {CAPABILITIES}"
            )
    if grammar.hops[0].kind != "seed":
        raise GrammarError(f"grammar {grammar.id!r}: the first hop must be a 'seed'")

    seen: set[str] = set()
    for index, hop in enumerate(grammar.hops):
        where = f"grammar {grammar.id!r} hop {index} ({hop.binds!r})"
        if hop.kind not in HOP_KINDS:
            raise GrammarError(f"{where}: unknown hop kind {hop.kind!r}")
        if not hop.binds:
            raise GrammarError(f"{where}: 'binds' is required")
        _check_identifier(where, hop.binds)
        if hop.binds in seen:
            raise GrammarError(f"{where}: duplicate binding name {hop.binds!r}")

        for required_field in _REQUIRED_BY_KIND[hop.kind]:
            if getattr(hop, required_field) in (None, ""):
                raise GrammarError(
                    f"{where}: hop kind {hop.kind!r} requires {required_field!r}"
                )
        if hop.kind == "seed" and hop.anchor:
            raise GrammarError(f"{where}: a 'seed' hop takes no anchor")

        for anchor in hop.anchors:
            if anchor not in seen:
                raise GrammarError(
                    f"{where}: anchor {anchor!r} is not bound by an earlier hop"
                )
        for name in hop.distinct_from:
            if name not in seen:
                raise GrammarError(
                    f"{where}: distinct_from {name!r} is not bound by an earlier hop"
                )
        if hop.binds_edge:
            _check_identifier(where, hop.binds_edge)
            if hop.binds_edge in seen or hop.binds_edge == hop.binds:
                raise GrammarError(f"{where}: duplicate binding {hop.binds_edge!r}")
            if hop.kind != "edge":
                raise GrammarError(f"{where}: only 'edge' hops can bind an edge")

        if hop.table is not None and hop.table not in SEEDABLE_TABLES:
            raise GrammarError(
                f"{where}: table {hop.table!r} is not one of {SEEDABLE_TABLES}"
            )
        if hop.column is not None:
            _check_identifier(where, hop.column)
        if hop.channel is not None and hop.channel not in EMBEDDING_CHANNELS:
            raise GrammarError(
                f"{where}: unknown embedding channel {hop.channel!r}; "
                f"expected one of {sorted(EMBEDDING_CHANNELS)}"
            )
        if hop.direction not in ("out", "in", "both"):
            raise GrammarError(f"{where}: bad direction {hop.direction!r}")
        if hop.filter_mode not in ("all", "any"):
            raise GrammarError(f"{where}: bad filter_mode {hop.filter_mode!r}")
        if hop.max_branch < 1:
            raise GrammarError(f"{where}: max_branch must be >= 1")

        qualified = hop.kind in _QUALIFIED_KINDS
        for filt in hop.filters:
            if filt.op not in FILTER_OPS:
                raise GrammarError(f"{where}: unknown filter op {filt.op!r}")
            if filt.op in ("in", "not_in") and not isinstance(
                filt.value, (list, tuple, set, frozenset)
            ):
                raise GrammarError(f"{where}: op {filt.op!r} needs a sequence value")
            _check_field(where, filt.field, qualified=qualified)
        for cross in hop.cross:
            if cross.op not in CROSS_OPS:
                raise GrammarError(f"{where}: unknown cross op {cross.op!r}")
            if cross.other_binding not in seen:
                raise GrammarError(
                    f"{where}: cross filter references unbound {cross.other_binding!r}"
                )
            _check_field(where, cross.field, qualified=qualified)
            _check_identifier(where, cross.other_field)
        for entry in hop.order_by:
            field_name, direction = split_order_key(entry)
            if direction not in ("asc", "desc"):
                raise GrammarError(f"{where}: bad order direction in {entry!r}")
            _check_field(where, field_name, qualified=qualified)

        seen.add(hop.binds)
        if hop.binds_edge:
            seen.add(hop.binds_edge)

    for rank in grammar.rank_by:
        if rank.binding not in seen:
            raise GrammarError(
                f"grammar {grammar.id!r}: rank_by names unbound {rank.binding!r}"
            )
        if rank.direction not in ("asc", "desc"):
            raise GrammarError(
                f"grammar {grammar.id!r}: bad rank direction {rank.direction!r}"
            )
        _check_identifier(f"grammar {grammar.id!r} rank_by", rank.field)
    for name in grammar.node_bindings:
        if name not in seen:
            raise GrammarError(
                f"grammar {grammar.id!r}: node_bindings names unbound {name!r}"
            )
    return grammar


# --------------------------------------------------------------------------- #
# The shipped menu (plan §16.2.1)                                              #
# --------------------------------------------------------------------------- #

CAUSAL_CHAIN = Grammar(
    id="causal_chain",
    version="v1",
    description=(
        "The §15.3 intersection as a path: a prime mover, the machines it "
        "compounds in, the coupling that carries it downstream, and the "
        "loading tension the downstream machine is holding — ending on the "
        "rupture signal that would tell you the window is arming."
    ),
    hops=(
        Hop(
            kind="seed",
            binds="prime_mover",
            table="prime_movers",
            # Integrable movers first (§15.1: only an integrable quantity can
            # arm a window), then compounding ones, then by confidence.
            order_by=("integrable:desc", "confidence:desc", "id:asc"),
            max_branch=6,
        ),
        Hop(
            kind="expand_list",
            binds="mover_machine",
            anchor="prime_mover",
            column="machine_ids",
            join_cards=True,
            max_branch=4,
        ),
        Hop(
            kind="edge",
            binds="downstream_machine",
            binds_edge="coupling",
            anchor="mover_machine",
            predicates=(":coupledTo", ":crossEraCoupledTo"),
            direction="out",
            node_kinds=("card",),
            join_cards=True,
            distinct_from=("mover_machine",),
            order_by=("edge.weight:desc", "node.uri:asc"),
            max_branch=5,
        ),
        Hop(
            kind="ledger_join",
            binds="tension",
            anchor="downstream_machine",
            table="tensions",
            column="machines",
            filters=(Filter("phase", "eq", "loading"),),
            order_by=("id:asc",),
            max_branch=3,
        ),
        Hop(
            kind="readout",
            binds="rupture_signal",
            anchor="tension",
            column="rupture_signal",
            # A tension with no recorded signal still makes the path worth
            # showing; §15.1 just says it cannot arm a window.
            required=False,
        ),
    ),
    rank_by=(
        RankKey("prime_mover", "integrable", "desc"),
        RankKey("coupling", "weight", "desc"),
        RankKey("prime_mover", "confidence", "desc"),
    ),
    ranking_note=(
        "Integrable prime movers first; within those, the strongest coupling "
        "weight; then mover confidence. Ties break on bound node ids, then "
        "edge ids."
    ),
    node_bindings=("mover_machine", "downstream_machine"),
    requires=("ledger",),
)


TENSION_DIALECTIC = Grammar(
    id="tension_dialectic",
    version="v1",
    description=(
        "The dialectical neighbourhood of a contradiction: a tension, the "
        "counterparty machine it names, that counterparty's own tensions, and "
        "the era phase the two machines share."
    ),
    hops=(
        Hop(
            kind="seed",
            binds="tension",
            table="tensions",
            filters=(Filter("phase", "in", ("loading", "rupturing")),),
            order_by=("phase:asc", "id:asc"),
            max_branch=8,
        ),
        Hop(
            kind="readout",
            binds="source_machine",
            anchor="tension",
            column="source_card",
        ),
        Hop(
            kind="expand_list",
            binds="counterparty",
            anchor="tension",
            column="machines",
            join_cards=True,
            distinct_from=("source_machine",),
            max_branch=3,
        ),
        Hop(
            kind="ledger_join",
            binds="counter_tension",
            anchor="counterparty",
            table="tensions",
            column="machines",
            distinct_from=("tension",),
            order_by=("id:asc",),
            max_branch=3,
        ),
        Hop(
            kind="shared_target",
            binds="shared_era_phase",
            anchor="source_machine",
            anchor2="counterparty",
            via_predicates=(":hasSnapshot",),
            predicates=(":inLandmark",),
            node_kinds=("landmark",),
            # Two machines that never share an era landmark are still a valid
            # dialectic; the shared phase is a bonus, not a gate.
            required=False,
            max_branch=2,
        ),
    ),
    rank_by=(
        RankKey("tension", "phase", "asc"),
        RankKey("tension", "kind", "asc"),
    ),
    ranking_note=(
        "Tension phase ascending over the bound values ('loading' before "
        "'rupturing'), then tension kind alphabetically. Ties break on bound "
        "node ids, then edge ids."
    ),
    node_bindings=("source_machine", "counterparty", "shared_era_phase"),
    requires=("ledger",),
)


ERA_SUCCESSION = Grammar(
    id="era_succession",
    version="v1",
    description=(
        "Lineage as a path: a machine that records a succession, the machine "
        "on the other end of it, the era that successor sits in, and the other "
        "members of its identity lineage — the category-succession candidates."
    ),
    hops=(
        Hop(
            kind="seed",
            binds="machine",
            table="cards",
            # Only cards that actually record a succession are worth seeding.
            filters=(
                Filter("succeeds", "not_null"),
                Filter("succeeded_by", "not_null"),
            ),
            filter_mode="any",
            order_by=("currency_index:desc", "id:asc"),
            max_branch=8,
        ),
        Hop(
            kind="edge",
            binds="successor",
            binds_edge="succession",
            anchor="machine",
            # `:succeeds` = "comes after"; `:succeededBy` = "is followed by".
            # The shred layer spells the card fields `successor_of` /
            # `preceded_by` respectively — see kg/shred.py's docstring.
            predicates=(":succeeds", ":succeededBy"),
            direction="both",
            node_kinds=("card",),
            join_cards=True,
            distinct_from=("machine",),
            order_by=("edge.predicate:asc", "node.uri:asc"),
            max_branch=4,
        ),
        Hop(
            kind="edge",
            binds="successor_era",
            anchor="successor",
            predicates=(":holds-parent_machine",),
            direction="out",
            order_by=("node.uri:asc",),
            required=False,
            max_branch=1,
        ),
        Hop(
            kind="edge",
            binds="lineage",
            anchor="successor",
            predicates=(":hasLineage",),
            direction="out",
            node_kinds=("lineage",),
            order_by=("node.uri:asc",),
            required=False,
            max_branch=1,
        ),
        Hop(
            kind="edge",
            binds="category_candidate",
            anchor="lineage",
            predicates=(":hasLineage",),
            direction="in",
            node_kinds=("card",),
            join_cards=True,
            distinct_from=("machine", "successor"),
            order_by=("node.uri:asc",),
            required=False,
            max_branch=3,
        ),
    ),
    rank_by=(
        RankKey("machine", "currency_index", "desc"),
        RankKey("succession", "kind", "asc"),
    ),
    ranking_note=(
        "Seed machines by currency index descending (live lineages first), "
        "then succession type alphabetically. Ties break on bound node ids, "
        "then edge ids."
    ),
    node_bindings=("machine", "successor", "successor_era", "category_candidate"),
)


TOPOGRAPHY = Grammar(
    id="topography",
    version="v1",
    description=(
        "§15.5's Humboldt move as a path — the one part-neural grammar. The "
        "embedding neighbourhood proposes a candidate analog; the symbolic "
        "walk validates it by requiring a shared state variable and a "
        "different era. The neural map proposes, the walk disposes."
    ),
    hops=(
        Hop(
            kind="seed",
            binds="seed_machine",
            table="cards",
            filters=(Filter("semantic_emb", "not_null"),),
            order_by=("currency_index:desc", "id:asc"),
            max_branch=6,
        ),
        Hop(
            kind="embed_neighbors",
            binds="analog",
            anchor="seed_machine",
            channel="semantic",
            join_cards=True,
            cross=(
                CrossFilter("card.parent_machine", "ne", "seed_machine", "parent_machine"),
            ),
            distinct_from=("seed_machine",),
            max_branch=4,
        ),
        Hop(
            kind="shared_target",
            binds="shared_statevar",
            anchor="seed_machine",
            anchor2="analog",
            predicates=(":hasStateVar",),
            node_kinds=("statevar",),
            order_by=("node.uri:asc",),
            max_branch=3,
        ),
    ),
    rank_by=(
        RankKey("analog", "distance", "asc"),
        RankKey("seed_machine", "currency_index", "desc"),
    ),
    ranking_note=(
        "Nearest analog by cosine distance on the semantic channel first, then "
        "seed currency index descending. Ties break on bound node ids, then "
        "edge ids."
    ),
    node_bindings=("seed_machine", "analog", "shared_statevar"),
    requires=("embeddings",),
)


#: The shipped menu — the "several ontological paths" of §16.2.1, keyed by id.
GRAMMARS: dict[str, Grammar] = {
    g.id: validate_grammar(g)
    for g in (CAUSAL_CHAIN, TENSION_DIALECTIC, ERA_SUCCESSION, TOPOGRAPHY)
}


def get_grammar(name: str) -> Grammar:
    """Look up a grammar by id, or raise ``ValueError`` listing the menu."""
    grammar = GRAMMARS.get((name or "").strip().lower())
    if grammar is None:
        raise ValueError(
            f"unknown path grammar {name!r}; registered grammars: {sorted(GRAMMARS)}"
        )
    return grammar


def register_grammar(grammar: Grammar) -> Grammar:
    """Validate and add a grammar to the menu (tests, experiments, WS5 rounds)."""
    validate_grammar(grammar)
    GRAMMARS[grammar.id] = grammar
    return grammar


__all__ = [
    "CAPABILITIES",
    "CAUSAL_CHAIN",
    "CROSS_OPS",
    "EMBEDDING_CHANNELS",
    "ERA_SUCCESSION",
    "FILTER_OPS",
    "GRAMMARS",
    "HOP_KINDS",
    "ROW_PREFIXES",
    "SEEDABLE_TABLES",
    "TABLE_KEYS",
    "TENSION_DIALECTIC",
    "TOPOGRAPHY",
    "CrossFilter",
    "Filter",
    "Grammar",
    "GrammarError",
    "Hop",
    "RankKey",
    "get_grammar",
    "register_grammar",
    "split_field",
    "split_order_key",
    "validate_grammar",
]
