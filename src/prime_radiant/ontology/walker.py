"""Path walker — executes a grammar against DuckDB and returns bound paths.

Plan §16.2.2: *executes a grammar against DuckDB. Fully deterministic (trunk
invariant §2.1): identical DB + grammar → identical bound paths, with a
deterministic ranking rule per grammar.*

This module is a **generic interpreter** for the seven hop kinds declared in
:mod:`prime_radiant.ontology.grammars`. It contains no knowledge of any
particular grammar: adding `causal_chain`-shaped or `topography`-shaped
traversals is a data change, never an edit here (§16.4).

How determinism is achieved
---------------------------

Three separate things could otherwise vary between runs, and each is pinned:

1. **Row order out of DuckDB.** Every fetch carries an ``ORDER BY`` on a unique
   key (``edge_id``, ``uri``, the table's primary key), so the database never
   gets to choose.
2. **Candidate order within a hop.** Ordering is applied *in Python* by
   :func:`_ordered`, using a dense rank over the distinct values actually
   present — which gives a total order for any value type in either direction,
   with missing values always last. The hop's ``max_branch`` cap is applied
   *after* that ordering, so the cap is reproducible too.
3. **Path order in the result.** :func:`_rank_paths` applies the grammar's
   ``rank_by`` as a chain of stable sorts over a base order of
   ``(node ids, edge ids)`` — so ties break on content, never on discovery
   order.

Traversal itself is depth-first in hop order. A hop whose ``anchor`` is not
bound is skipped (optionality cascades); a hop that binds nothing prunes the
branch when ``required``, and is skipped otherwise.

Graceful degradation
--------------------

A grammar declares ``requires=("ledger",)`` / ``("embeddings",)``. Unmet
capabilities are detected *before* walking: the walk returns an empty
:class:`WalkResult` carrying a human-readable reason in ``notes`` and
``degraded=True``. Nothing raises. This matters because embeddings need
Cloudflare credentials to regenerate, so a perfectly good corpus routinely has
no vectors in it — ``topography`` must decline, not crash.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping, Sequence

from .grammars import (
    EMBEDDING_CHANNELS,
    TABLE_KEYS,
    Filter,
    Grammar,
    Hop,
    split_field,
    split_order_key,
    validate_grammar,
)

#: Columns read off ``cards``. The five embedding vectors are excluded — the
#: walker never needs a 768-float column in memory, and the packer never shows
#: one. See :func:`_seed_projection` for how a grammar that *filters* on an
#: embedding column still works.
CARD_PROJECTION: tuple[str, ...] = (
    "id",
    "name",
    "description",
    "class_or_instance",
    "parent_machine",
    "phase_in_parent",
    "t_emerge",
    "t_active_start",
    "t_active_end",
    "succeeded_by",
    "succeeds",
    "identity_lineage_id",
    "currency_index",
    "is_currently_active",
    "payload",
)

#: Columns read off ``edges``.
EDGE_PROJECTION: tuple[str, ...] = (
    "edge_id",
    "src",
    "dst",
    "predicate",
    "kind",
    "weight",
    "t_from",
    "t_to",
    "attrs",
)

#: JSON-typed columns, per table — parsed into Python on read.
_JSON_COLUMNS: dict[str, frozenset[str]] = {
    "cards": frozenset({"payload"}),
    "edges": frozenset({"attrs", "strength_samples"}),
    "nodes": frozenset({"payload"}),
    "prime_movers": frozenset({"machine_ids", "sources"}),
    "tensions": frozenset({"machines"}),
    "briefs": frozenset(
        {"prime_movers", "tensions", "horizon_options", "window", "trigger_conditions"}
    ),
}

#: Ledger tables — their presence is the ``ledger`` capability.
_LEDGER_TABLES: tuple[str, ...] = ("prime_movers", "tensions", "briefs")


# --------------------------------------------------------------------------- #
# Result types                                                                 #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class BoundValue:
    """One binding: what a hop bound, and the row behind it."""

    binding: str
    #: ``row`` (a table row), ``node`` (a KG node, usually a card), ``edge``,
    #: or ``scalar`` (a readout).
    kind: str
    #: The node uri / row id / scalar value — the identity of this binding.
    key: str | None
    #: Full row behind the binding (card columns, edge columns, ledger row).
    row: Mapping[str, Any] = field(default_factory=dict)

    def get(self, field_name: str) -> Any:
        return self.row.get(field_name)


@dataclass(frozen=True)
class BoundPath:
    """One grammar instance bound against the corpus."""

    grammar: str
    grammar_version: str
    bindings: tuple[BoundValue, ...]

    @property
    def by_name(self) -> dict[str, BoundValue]:
        return {b.binding: b for b in self.bindings}

    @property
    def node_ids(self) -> tuple[str, ...]:
        """Bound node/card uris, in hop order (deduped, order preserved)."""
        out: dict[str, None] = {}
        for b in self.bindings:
            if b.kind in ("node", "scalar") and _is_uri(b.key):
                out.setdefault(str(b.key), None)
        return tuple(out)

    @property
    def edge_ids(self) -> tuple[str, ...]:
        return tuple(str(b.key) for b in self.bindings if b.kind == "edge" and b.key)

    @property
    def signature(self) -> tuple[tuple[str, str], ...]:
        """``((binding, key), …)`` — the path's identity, used for dedup."""
        return tuple((b.binding, str(b.key)) for b in self.bindings)

    def chain(self) -> str:
        """A readable one-line rendering: ``binding=key → binding=key → …``."""
        return " → ".join(
            f"{b.binding}={_short(b.key)}" for b in self.bindings if b.key is not None
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "grammar": self.grammar,
            "grammar_version": self.grammar_version,
            "bindings": [
                {"binding": b.binding, "kind": b.kind, "key": b.key}
                for b in self.bindings
            ],
            "node_ids": list(self.node_ids),
            "edge_ids": list(self.edge_ids),
        }


@dataclass(frozen=True)
class WalkResult:
    """Ranked bound paths plus why anything was skipped."""

    grammar: str
    grammar_version: str
    paths: tuple[BoundPath, ...] = ()
    #: Human-readable degradation / truncation notes.
    notes: tuple[str, ...] = ()
    #: True when a required capability was missing and no walk happened.
    degraded: bool = False
    stats: dict[str, Any] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.paths)

    @property
    def bound_nodes(self) -> tuple[str, ...]:
        """Every node bound by any path, deduped, in rank order."""
        out: dict[str, None] = {}
        for path in self.paths:
            for node_id in path.node_ids:
                out.setdefault(node_id, None)
        return tuple(out)


# --------------------------------------------------------------------------- #
# Entry point                                                                  #
# --------------------------------------------------------------------------- #


def walk(
    grammar: Grammar,
    db: Any,
    *,
    max_paths: int | None = None,
) -> WalkResult:
    """Execute ``grammar`` against ``db``. Never raises on a thin corpus.

    Returns at most ``max_paths`` (default: the grammar's own cap) paths in the
    grammar's documented rank order.
    """
    validate_grammar(grammar)
    limit = max_paths if max_paths is not None else grammar.max_paths
    notes: list[str] = []

    missing = _unmet_capabilities(grammar, db)
    if missing:
        return WalkResult(
            grammar=grammar.id,
            grammar_version=grammar.version,
            notes=tuple(missing),
            degraded=True,
            stats={"paths": 0, "expansions": 0, "capabilities_missing": True},
        )

    state = _WalkState(grammar=grammar, db=db, notes=notes)
    try:
        state.expand(0, {})
    except _ExpansionBudgetExceeded:
        notes.append(
            f"expansion budget of {grammar.max_expansions} partial paths reached — "
            "results are the deterministic prefix of the search, not exhaustive"
        )

    ranked = _rank_paths(state.paths, grammar)
    truncated = len(ranked) > limit
    if truncated:
        notes.append(f"{len(ranked)} paths bound; kept the top {limit} by rank")
    return WalkResult(
        grammar=grammar.id,
        grammar_version=grammar.version,
        paths=tuple(ranked[:limit]),
        notes=tuple(notes),
        stats={
            "paths_bound": len(ranked),
            "paths_returned": min(len(ranked), limit),
            "expansions": state.expansions,
            "truncated": truncated,
        },
    )


class _ExpansionBudgetExceeded(RuntimeError):
    """Internal: the DFS hit ``grammar.max_expansions``."""


# --------------------------------------------------------------------------- #
# Capability probes                                                            #
# --------------------------------------------------------------------------- #


def _table_exists(db: Any, table: str) -> bool:
    try:
        db.execute(f"SELECT 1 FROM {table} LIMIT 0")
    except Exception:  # noqa: BLE001 — a missing table is a fact, not an error
        return False
    return True


def _column_populated(db: Any, table: str, column: str) -> bool:
    """True when ``table.column`` exists *and* holds at least one non-NULL."""
    try:
        row = db.execute(
            f"SELECT 1 FROM {table} WHERE {column} IS NOT NULL LIMIT 1"
        ).fetchone()
    except Exception:  # noqa: BLE001
        return False
    return row is not None


def _unmet_capabilities(grammar: Grammar, db: Any) -> list[str]:
    """Reasons this grammar cannot run here — empty when it can."""
    reasons: list[str] = []
    for capability in grammar.requires:
        if capability == "ledger":
            absent = [t for t in _LEDGER_TABLES if not _table_exists(db, t)]
            if absent:
                reasons.append(
                    f"grammar {grammar.key!r} skipped: it anchors on the WS1 ledger "
                    f"but {', '.join(absent)} {'is' if len(absent) == 1 else 'are'} "
                    "not in this DB — run `uv run kedro run --pipeline=ledger`"
                )
        elif capability == "embeddings":
            channels = sorted(
                {h.channel for h in grammar.hops if h.channel} or EMBEDDING_CHANNELS
            )
            unpopulated = [
                c
                for c in channels
                if not _column_populated(db, "cards", EMBEDDING_CHANNELS[c][0])
            ]
            if unpopulated:
                columns = ", ".join(EMBEDDING_CHANNELS[c][0] for c in unpopulated)
                reasons.append(
                    f"grammar {grammar.key!r} skipped: no vectors in {columns} — the "
                    "embeddings pipeline needs CF_AI_TOKEN, so this corpus has none. "
                    "The purely symbolic grammars are unaffected."
                )
    return reasons


# --------------------------------------------------------------------------- #
# Walk state / DFS                                                             #
# --------------------------------------------------------------------------- #


@dataclass
class _WalkState:
    grammar: Grammar
    db: Any
    notes: list[str]
    paths: list[BoundPath] = field(default_factory=list)
    expansions: int = 0
    _seen: set[tuple[tuple[str, str], ...]] = field(default_factory=set)
    #: Ledger tables are tiny and re-read once per hop otherwise.
    _table_cache: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    # -- traversal ---------------------------------------------------------- #

    def expand(self, index: int, partial: dict[str, BoundValue]) -> None:
        if index >= len(self.grammar.hops):
            self._emit(partial)
            return
        hop = self.grammar.hops[index]

        # A hop whose anchor never got bound is skipped — this is how
        # ``required=False`` cascades down a chain without per-grammar logic.
        if any(a not in partial for a in hop.anchors):
            self.expand(index + 1, partial)
            return

        self.expansions += 1
        if self.expansions > self.grammar.max_expansions:
            raise _ExpansionBudgetExceeded

        candidates = self._candidates(hop, partial)
        if not candidates:
            if not hop.required:
                self.expand(index + 1, partial)
            return

        for bound in candidates:
            nxt = dict(partial)
            for value in bound:
                nxt[value.binding] = value
            self.expand(index + 1, nxt)

    def _emit(self, partial: dict[str, BoundValue]) -> None:
        ordered = _binding_order(self.grammar)
        bindings = tuple(partial[name] for name in ordered if name in partial)
        path = BoundPath(
            grammar=self.grammar.id,
            grammar_version=self.grammar.version,
            bindings=bindings,
        )
        if path.signature in self._seen:
            return
        self._seen.add(path.signature)
        self.paths.append(path)

    # -- candidate generation ------------------------------------------------ #

    def _candidates(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        """Ordered, capped candidate binding-groups for one hop.

        A group is usually one :class:`BoundValue`; an ``edge`` hop with
        ``binds_edge`` returns two (the far node and the edge that reached it).
        """
        producer: Callable[[Hop, dict[str, BoundValue]], list[tuple[BoundValue, ...]]] = {
            "seed": self._seed,
            "edge": self._edge,
            "ledger_join": self._ledger_join,
            "expand_list": self._expand_list,
            "shared_target": self._shared_target,
            "embed_neighbors": self._embed_neighbors,
            "readout": self._readout,
        }[hop.kind]
        groups = producer(hop, partial)

        kept = [
            group
            for group in groups
            if _passes(group[0].row, hop.filters, hop.filter_mode)
            and _passes_cross(group[0], hop, partial)
            and _passes_distinct(group[0], hop, partial)
        ]
        kept = _ordered(
            kept,
            hop.order_by,
            value_of=lambda group, f: _field_value(group[0].row, f),
            tiebreak=lambda group: _natural_key(group[0].key),
        )
        return kept[: hop.max_branch]

    # -- hop kinds ---------------------------------------------------------- #

    def _seed(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        table = str(hop.table)
        rows = self._table_rows(table, hop)
        key_column = TABLE_KEYS[table]
        return [
            (
                BoundValue(
                    binding=hop.binds,
                    kind="node" if table == "cards" else "row",
                    key=_as_str(row.get(key_column)),
                    row=row,
                ),
            )
            for row in rows
        ]

    def _edge(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        anchor = partial[str(hop.anchor)]
        if not anchor.key:
            return []
        rows = self._edge_rows(anchor.key, hop, partial)
        groups: list[tuple[BoundValue, ...]] = []
        for row in rows:
            node = BoundValue(
                binding=hop.binds,
                kind="node",
                key=_as_str(row.get("__far")),
                row=row,
            )
            if hop.binds_edge:
                edge_row = {k: row.get(k) for k in EDGE_PROJECTION}
                groups.append(
                    (
                        node,
                        BoundValue(
                            binding=hop.binds_edge,
                            kind="edge",
                            key=_as_str(row.get("edge_id")),
                            row=edge_row,
                        ),
                    )
                )
            else:
                groups.append((node,))
        return groups

    def _ledger_join(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        anchor = partial[str(hop.anchor)]
        if not anchor.key:
            return []
        table = str(hop.table)
        column = str(hop.column)
        out: list[tuple[BoundValue, ...]] = []
        for row in self._table_rows(table, hop):
            members = row.get(column)
            if isinstance(members, (list, tuple)) and anchor.key in [
                _as_str(m) for m in members
            ]:
                out.append(
                    (
                        BoundValue(
                            binding=hop.binds,
                            kind="row",
                            key=_as_str(row.get(TABLE_KEYS[table])),
                            row=row,
                        ),
                    )
                )
        return out

    def _expand_list(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        anchor = partial[str(hop.anchor)]
        raw = anchor.row.get(str(hop.column))
        if not isinstance(raw, (list, tuple)):
            return []
        out: list[tuple[BoundValue, ...]] = []
        for element in raw:  # list order is stored order — already deterministic
            value = _as_str(element)
            if value is None:
                continue
            row: dict[str, Any] = {"value": value}
            if hop.join_cards:
                card = self._card_row(value)
                if card is None:
                    continue  # free-text counterparty / unresolved forward ref
                row = dict(card)
            out.append(
                (BoundValue(binding=hop.binds, kind="node", key=value, row=row),)
            )
        return out

    def _shared_target(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        left = partial[str(hop.anchor)]
        right = partial[str(hop.anchor2)]
        if not left.key or not right.key:
            return []
        rows = self._shared_rows(left.key, right.key, hop)
        return [
            (
                BoundValue(
                    binding=hop.binds,
                    kind="node",
                    key=_as_str(row.get("uri")),
                    row=row,
                ),
            )
            for row in rows
        ]

    def _embed_neighbors(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        anchor = partial[str(hop.anchor)]
        if not anchor.key:
            return []
        column, dim = EMBEDDING_CHANNELS[str(hop.channel)]
        try:
            src = self.db.execute(
                f"SELECT {column} FROM cards WHERE id = ?", [anchor.key]
            ).fetchone()
        except Exception as exc:  # noqa: BLE001 — column absent on an old DB
            self._note(f"embedding channel {hop.channel!r} unavailable: {exc}")
            return []
        if src is None or src[0] is None:
            return []
        # Oversample so the cross-filters (e.g. "a different era") still leave
        # candidates after filtering; the cap is applied post-ordering anyway.
        k = max(hop.max_branch * 5, hop.max_branch)
        columns = ", ".join(f"c.{c}" for c in CARD_PROJECTION)
        try:
            rows = self.db.execute(
                f"""
                SELECT {columns},
                       array_cosine_distance(c.{column}, ?::FLOAT[{dim}]) AS distance
                FROM cards c
                WHERE c.id != ? AND c.{column} IS NOT NULL
                ORDER BY distance, c.id
                LIMIT ?
                """,
                [list(src[0]), anchor.key, k],
            ).fetchall()
        except Exception as exc:  # noqa: BLE001
            self._note(f"vector search on {column} failed: {exc}")
            return []
        names = (*CARD_PROJECTION, "distance")
        return [
            (
                BoundValue(
                    binding=hop.binds,
                    kind="node",
                    key=_as_str(row[0]),
                    row=_decode(dict(zip(names, row)), "cards"),
                ),
            )
            for row in rows
        ]

    def _readout(
        self, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[tuple[BoundValue, ...]]:
        anchor = partial[str(hop.anchor)]
        value = anchor.row.get(str(hop.column))
        if value is None or value == "":
            return []
        return [
            (
                BoundValue(
                    binding=hop.binds,
                    kind="scalar",
                    key=_as_str(value),
                    row={"value": value, "field": hop.column, "of": anchor.binding},
                ),
            )
        ]

    # -- SQL ----------------------------------------------------------------- #

    def _table_rows(self, table: str, hop: Hop) -> list[dict[str, Any]]:
        """Whole (small) table, projected and cached. Ordered by primary key."""
        projection = _seed_projection(table, hop)
        cache_key = f"{table}|{'|'.join(projection)}"
        cached = self._table_cache.get(cache_key)
        if cached is not None:
            return cached
        select = ", ".join(projection)
        try:
            rows = self.db.execute(
                f"SELECT {select} FROM {table} ORDER BY {TABLE_KEYS[table]}"
            ).fetchall()
        except Exception as exc:  # noqa: BLE001
            self._note(f"cannot read {table}: {exc}")
            self._table_cache[cache_key] = []
            return []
        names = _projection_names(projection)
        decoded = [_decode(dict(zip(names, row)), table) for row in rows]
        self._table_cache[cache_key] = decoded
        return decoded

    def _card_row(self, card_id: str) -> dict[str, Any] | None:
        by_id = self._cards_by_id()
        return by_id.get(card_id)

    def _cards_by_id(self) -> dict[str, dict[str, Any]]:
        cached = self._table_cache.get("__cards_by_id")
        if cached is not None:
            return cached  # type: ignore[return-value]
        rows = self._table_rows("cards", Hop(kind="seed", binds="_", table="cards"))
        index = {str(r["id"]): r for r in rows if r.get("id")}
        self._table_cache["__cards_by_id"] = index  # type: ignore[assignment]
        return index

    def _edge_rows(
        self, anchor_uri: str, hop: Hop, partial: dict[str, BoundValue]
    ) -> list[dict[str, Any]]:
        arms: list[str] = []
        params: list[Any] = []
        if hop.direction in ("out", "both"):
            arms.append(
                f"SELECT {', '.join(EDGE_PROJECTION)}, dst AS __far, 'out' AS __dir "
                "FROM edges WHERE src = ?"
            )
            params.append(anchor_uri)
        if hop.direction in ("in", "both"):
            arms.append(
                f"SELECT {', '.join(EDGE_PROJECTION)}, src AS __far, 'in' AS __dir "
                "FROM edges WHERE dst = ?"
            )
            params.append(anchor_uri)

        predicate_clause = ""
        if hop.predicates:
            placeholders = ", ".join("?" for _ in hop.predicates)
            predicate_clause = f" AND h.predicate IN ({placeholders})"
        kind_clause = ""
        if hop.edge_kinds:
            placeholders = ", ".join("?" for _ in hop.edge_kinds)
            kind_clause = f" AND h.kind IN ({placeholders})"

        join_cards = hop.join_cards or _references_card_row(hop)
        card_select = (
            ", " + ", ".join(f"c.{c} AS {c}" for c in CARD_PROJECTION)
            if join_cards
            else ""
        )
        card_join = "JOIN cards c ON c.id = h.__far" if join_cards else ""

        sql = f"""
            WITH h AS ({' UNION ALL '.join(arms)})
            SELECT {', '.join(f'h.{c}' for c in EDGE_PROJECTION)},
                   h.__far, h.__dir, n.kind AS __node_kind, n.payload AS __node_payload
                   {card_select}
            FROM h
            JOIN nodes n ON n.uri = h.__far
            {card_join}
            WHERE 1 = 1{predicate_clause}{kind_clause}
            ORDER BY h.edge_id
        """
        args = [*params, *hop.predicates, *hop.edge_kinds]
        try:
            rows = self.db.execute(sql, args).fetchall()
        except Exception as exc:  # noqa: BLE001
            self._note(f"edge hop {hop.binds!r} failed: {exc}")
            return []

        names = [*EDGE_PROJECTION, "__far", "__dir", "__node_kind", "__node_payload"]
        if join_cards:
            names += list(CARD_PROJECTION)
        out: list[dict[str, Any]] = []
        floor = _temporal_floor(hop, partial)
        for row in rows:
            record = _decode(dict(zip(names, row)), "edges")
            record["__node_payload"] = _maybe_json(record.get("__node_payload"))
            if hop.node_kinds and record.get("__node_kind") not in hop.node_kinds:
                continue
            if floor is not None:
                t_from = record.get("t_from")
                if t_from is not None and t_from < floor:
                    continue
            out.append(record)
        return out

    def _shared_rows(
        self, left: str, right: str, hop: Hop
    ) -> list[dict[str, Any]]:
        """Nodes reachable from *both* anchors by the hop's predicate chain.

        Both legs traverse outward (``src`` → ``dst``). ``via_predicates``, when
        given, inserts one intermediate hop — needed because era landmarks hang
        off snapshots, not off cards (``card -:hasSnapshot-> snap -:inLandmark->``).
        """
        reach, reach_args = _reach_subquery(hop)
        sql = f"""
            SELECT n.uri, n.kind AS __node_kind, n.payload AS __node_payload
            FROM nodes n
            WHERE n.uri IN ({reach})
              AND n.uri IN ({reach})
            ORDER BY n.uri
        """
        try:
            rows = self.db.execute(
                sql, [left, *reach_args, right, *reach_args]
            ).fetchall()
        except Exception as exc:  # noqa: BLE001
            self._note(f"shared_target hop {hop.binds!r} failed: {exc}")
            return []
        out: list[dict[str, Any]] = []
        for uri, node_kind, payload in rows:
            if hop.node_kinds and node_kind not in hop.node_kinds:
                continue
            out.append(
                {
                    "uri": uri,
                    "__node_kind": node_kind,
                    "__node_payload": _maybe_json(payload),
                }
            )
        return out

    def _note(self, message: str) -> None:
        if message not in self.notes:
            self.notes.append(message)


# --------------------------------------------------------------------------- #
# SQL helpers                                                                  #
# --------------------------------------------------------------------------- #


def _reach_subquery(hop: Hop) -> tuple[str, list[Any]]:
    """``(sql, args)`` for "nodes reachable from ? by this hop's predicates"."""
    preds = list(hop.predicates)
    pred_clause = ""
    if preds:
        pred_clause = f" AND e.predicate IN ({', '.join('?' for _ in preds)})"
    if hop.via_predicates:
        via = list(hop.via_predicates)
        via_clause = f" AND v.predicate IN ({', '.join('?' for _ in via)})"
        sql = (
            "SELECT e.dst FROM edges v JOIN edges e ON e.src = v.dst "
            f"WHERE v.src = ?{via_clause}{pred_clause}"
        )
        return sql, [*via, *preds]
    return f"SELECT e.dst FROM edges e WHERE e.src = ?{pred_clause}", [*preds]


def _seed_projection(table: str, hop: Hop) -> tuple[str, ...]:
    """Columns to select for a seed of ``table``.

    ``cards`` is projected to :data:`CARD_PROJECTION` — never the embedding
    vectors. A grammar that nonetheless *filters* on an embedding column (as
    ``topography`` does, to seed only cards that have vectors) gets a
    presence-only surrogate: ``NULLIF(col IS NOT NULL, false) AS col`` yields
    ``true`` or ``NULL``, so ``not_null`` / ``is_null`` mean exactly what they
    say without any 768-float column crossing the wire.
    """
    if table != "cards":
        return _LEDGER_PROJECTIONS[table]
    referenced = {
        split_field(f.field)[1] for f in hop.filters
    } | {split_field(split_order_key(o)[0])[1] for o in hop.order_by}
    extras = tuple(
        f"NULLIF({c} IS NOT NULL, false) AS {c}"
        for c in sorted(referenced)
        if c in _EMBEDDING_COLUMNS and c not in CARD_PROJECTION
    )
    return (*CARD_PROJECTION, *extras)


_EMBEDDING_COLUMNS: frozenset[str] = frozenset(
    column for column, _ in EMBEDDING_CHANNELS.values()
)

_LEDGER_PROJECTIONS: dict[str, tuple[str, ...]] = {
    "prime_movers": (
        "id",
        "var",
        "machine_ids",
        "trajectory_class",
        "integrable",
        "doubling_estimate",
        "limit_estimate",
        "confidence",
        "sources",
    ),
    "tensions": (
        "id",
        "machines",
        "kind",
        "claim",
        "rupture_signal",
        "phase",
        "source_card",
        "provenance",
    ),
    "briefs": (
        "id",
        "prime_movers",
        "tensions",
        "era_phase",
        "horizon_options",
        "question",
        '"window"',
        "trigger_conditions",
        "armed_fraction",
        "rank",
    ),
}


def _projection_names(projection: Sequence[str]) -> list[str]:
    """Column names a projection yields (``x AS y`` → ``y``, ``"w"`` → ``w``)."""
    names: list[str] = []
    for entry in projection:
        lowered = entry.lower()
        if " as " in lowered:
            names.append(entry[lowered.rindex(" as ") + 4 :].strip().strip('"'))
        else:
            names.append(entry.strip().strip('"'))
    return names


def _references_card_row(hop: Hop) -> bool:
    """Does any filter / order key / cross filter mention the ``card.`` row?"""
    fields = [f.field for f in hop.filters]
    fields += [c.field for c in hop.cross]
    fields += [split_order_key(o)[0] for o in hop.order_by]
    return any(split_field(f)[0] == "card" for f in fields)


def _temporal_floor(hop: Hop, partial: dict[str, BoundValue]) -> int | None:
    """Earliest ``t_from`` an edge may carry under ``temporal_monotone``."""
    if not hop.temporal_monotone or not hop.anchor:
        return None
    anchor = partial.get(hop.anchor)
    if anchor is None:
        return None
    for candidate in ("t_from", "t_active_start", "t_emerge"):
        value = anchor.row.get(candidate)
        if isinstance(value, (int, float)):
            return int(value)
    return None


def _decode(row: dict[str, Any], table: str) -> dict[str, Any]:
    """Parse the table's JSON columns into Python values."""
    json_columns = _JSON_COLUMNS.get(table, frozenset())
    for column in json_columns:
        if column in row:
            row[column] = _maybe_json(row[column])
    return row


def _maybe_json(value: Any) -> Any:
    if isinstance(value, (str, bytes, bytearray)):
        try:
            return json.loads(value)
        except (ValueError, TypeError):
            return value
    return value


# --------------------------------------------------------------------------- #
# Filtering                                                                    #
# --------------------------------------------------------------------------- #


def _field_value(row: Mapping[str, Any], field_name: str) -> Any:
    """Resolve a (possibly qualified) field against a flattened hop row.

    ``edge`` hops flatten three rows into one dict: edge columns keep their own
    names, card columns keep theirs, and node columns are prefixed ``__node_``.
    So ``edge.weight`` → ``weight``, ``card.parent_machine`` →
    ``parent_machine``, ``node.uri`` → ``__far`` / ``uri``, ``node.kind`` →
    ``__node_kind``.
    """
    prefix, column = split_field(field_name)
    if prefix == "node":
        if column == "uri":
            return row.get("__far", row.get("uri"))
        if column in ("kind", "payload"):
            return row.get(f"__node_{column}")
        return row.get(column)
    return row.get(column)


def _passes(
    row: Mapping[str, Any],
    filters: Sequence[Filter],
    mode: str,
) -> bool:
    if not filters:
        return True
    results = [_test(_field_value(row, f.field), f) for f in filters]
    return all(results) if mode == "all" else any(results)


def _test(value: Any, filt: Filter) -> bool:
    op = filt.op
    if op == "is_null":
        return value is None
    if op == "not_null":
        return value is not None
    if op == "eq":
        return _eq(value, filt.value)
    if op == "ne":
        return not _eq(value, filt.value)
    if op == "in":
        return any(_eq(value, v) for v in filt.value or ())
    if op == "not_in":
        return not any(_eq(value, v) for v in filt.value or ())
    if op == "contains":
        if isinstance(value, (list, tuple)):
            return any(_eq(v, filt.value) for v in value)
        return filt.value is not None and str(filt.value) in str(value or "")
    if value is None:
        return False
    try:
        left, right = float(value), float(filt.value)
    except (TypeError, ValueError):
        left, right = str(value), str(filt.value)  # type: ignore[assignment]
    return {
        "gt": left > right,
        "gte": left >= right,
        "lt": left < right,
        "lte": left <= right,
    }[op]


def _eq(left: Any, right: Any) -> bool:
    if left is None or right is None:
        return left is right
    if isinstance(left, bool) or isinstance(right, bool):
        return bool(left) == bool(right)
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return float(left) == float(right)
    return str(left) == str(right)


def _passes_cross(
    bound: BoundValue,
    hop: Hop,
    partial: dict[str, BoundValue],
) -> bool:
    for cross in hop.cross:
        other = partial.get(cross.other_binding)
        if other is None:
            continue
        mine = _field_value(bound.row, cross.field)
        theirs = other.row.get(cross.other_field)
        if cross.op == "eq" and not _eq(mine, theirs):
            return False
        if cross.op == "ne" and _eq(mine, theirs):
            return False
    return True


def _passes_distinct(
    bound: BoundValue, hop: Hop, partial: dict[str, BoundValue]
) -> bool:
    for name in hop.distinct_from:
        other = partial.get(name)
        if other is not None and other.key is not None and other.key == bound.key:
            return False
    return True


# --------------------------------------------------------------------------- #
# Deterministic ordering                                                       #
# --------------------------------------------------------------------------- #


def _natural_key(value: Any) -> tuple[int, float, str]:
    """A total order across mixed types: numbers before strings, None last."""
    if value is None:
        return (2, 0.0, "")
    if isinstance(value, bool):
        return (0, float(value), "")
    if isinstance(value, (int, float)):
        return (0, float(value), "")
    return (1, 0.0, str(value))


def _dense_rank(values: Sequence[Any], *, descending: bool) -> dict[tuple, int]:
    """Map each distinct value to its rank. Missing values always rank last.

    Ranking by dense index over the values actually present is what lets any
    value type — bool, float, string — sort in either direction without a
    per-type comparator, and keeps "absent sorts last" true in both directions.
    """
    distinct = sorted(
        {_natural_key(v) for v in values if v is not None},
        reverse=descending,
    )
    ranks = {key: index for index, key in enumerate(distinct)}
    ranks[_natural_key(None)] = len(distinct)
    return ranks


def _ordered(
    items: list[Any],
    order_by: Sequence[str],
    *,
    value_of: Callable[[Any, str], Any],
    tiebreak: Callable[[Any], Any],
) -> list[Any]:
    """Order ``items`` by ``order_by``, most significant key first.

    Implemented as a chain of stable sorts applied least-significant-first over
    a totally-ordered base, so the result is a deterministic function of the
    items alone.
    """
    out = sorted(items, key=tiebreak)
    for entry in reversed(list(order_by)):
        field_name, direction = split_order_key(entry)
        values = [value_of(item, field_name) for item in out]
        ranks = _dense_rank(values, descending=(direction == "desc"))
        out = sorted(
            out, key=lambda item: ranks[_natural_key(value_of(item, field_name))]
        )
    return out


def _binding_order(grammar: Grammar) -> tuple[str, ...]:
    """Binding names in hop order — the order a path renders in."""
    names: list[str] = []
    for hop in grammar.hops:
        names.append(hop.binds)
        if hop.binds_edge:
            names.append(hop.binds_edge)
    return tuple(names)


def _rank_paths(paths: Iterable[BoundPath], grammar: Grammar) -> list[BoundPath]:
    """Apply the grammar's documented ranking rule. Total and reproducible."""
    out = sorted(paths, key=lambda p: (p.node_ids, p.edge_ids, p.signature))
    for rank in reversed(list(grammar.rank_by)):

        def value_of(path: BoundPath, _rank: Any = rank) -> Any:
            bound = path.by_name.get(_rank.binding)
            return None if bound is None else bound.get(_rank.field)

        values = [value_of(p) for p in out]
        ranks = _dense_rank(values, descending=(rank.direction == "desc"))
        out = sorted(out, key=lambda p: ranks[_natural_key(value_of(p))])
    return out


# --------------------------------------------------------------------------- #
# Small helpers                                                                #
# --------------------------------------------------------------------------- #


def _as_str(value: Any) -> str | None:
    if value is None:
        return None
    return value if isinstance(value, str) else str(value)


def _is_uri(value: Any) -> bool:
    return isinstance(value, str) and (":" in value)


def _short(value: Any, limit: int = 48) -> str:
    text = "" if value is None else str(value)
    return text if len(text) <= limit else text[: limit - 1] + "…"


__all__ = [
    "CARD_PROJECTION",
    "EDGE_PROJECTION",
    "BoundPath",
    "BoundValue",
    "WalkResult",
    "walk",
]
