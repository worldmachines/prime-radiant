"""Query tools — KG retrieval surface for the Gemma 4 loop.

Spec: ``docs/CARD_TO_KG.md`` §13.2. Each function takes the dispatcher's
:class:`prime_radiant.tools.dispatcher.ToolContext` (which carries the live
DuckDB connection) and returns structured JSON. The dispatcher wraps the
return value as ``{"result": <return>}``; error envelopes are
``{"error": {"code": ..., "message": ...}}`` returned directly (matching
the construction-tools convention).

CardSummary shape (§13.2):

    {
        "id": str,
        "name": str,
        "parent_machine": str,           # 'MM' / 'DM' / 'LM'
        "phase_in_parent": str,
        "t_active_start": int,
        "t_active_end": int | None,
        "currency_index": float,
        "top_3_couplings": list[dict],   # [{target_id, kind, strength}, ...]
    }
"""

from __future__ import annotations

import json
from collections import deque
from typing import Any, Literal

from ..kg.shred import slugify as _kg_slugify

# Channel → (column name, expected dimension). HNSW indices exist for all
# five but we use brute-force ``array_cosine_distance`` so tests pass on
# in-memory DBs without HNSW too.
_CHANNEL_COLUMNS: dict[str, tuple[str, int]] = {
    "semantic": ("semantic_emb", 768),
    "state": ("state_emb", 53),
    "triple": ("triple_emb", 128),
    "graph_now": ("graph_emb_now", 64),
    "graph_causal": ("graph_emb_causal", 64),
}

_COUPLING_PREDICATES = (":coupledTo", ":crossEraCoupledTo")
_MAX_HOPS_CAP = 4
_CAUSAL_MAX_HOPS_CAP = 16


def _error(code: str, message: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": message}}


def _slugify(value: str) -> str:
    """Slug for closed-set property URIs, with ``"unknown"`` for an empty result.

    Delegates to the one implementation in ``kg.shred`` rather than repeating the
    regex. These URIs have to match the ones the shredder writes into the graph,
    and a second copy is a second thing to forget when the rule changes — it had
    already drifted on the empty-string case.
    """
    return _kg_slugify(value) or "unknown"


def _predicate_suffix(predicate: str) -> str:
    """Derive the value-URI prefix from a predicate name.

    ``:hasMotor`` → ``motor``, ``:hasPlace`` → ``place``. The convention in
    §3 is ``:<predicate-suffix>-<value-slug>``; only the suffix-after-``has``
    contributes (or the predicate body if it doesn't start with ``has``).
    """
    body = predicate.lstrip(":")
    if body.startswith("has") and len(body) > 3:
        body = body[3:]
    return _slugify(body)


def _resolve_value_uri(predicate: str, value: str) -> str:
    """Best-effort coercion of ``value`` into the URI form stored on the edge.

    Verbatim if the caller already passed a URI (``:motor-push``); else
    construct ``:<predicate-suffix>-<slug>`` per §3 so we can answer the
    common case of the model passing a bare value.
    """
    if value.startswith(":"):
        return value
    return f":{_predicate_suffix(predicate)}-{_slugify(value)}"


def _row_to_card_summary(conn, row: tuple) -> dict[str, Any]:
    """Materialize a CardSummary from a (id, name, parent_machine, phase_in_parent,
    t_active_start, t_active_end, currency_index) tuple.

    Top-3 couplings are pulled in a separate query so we don't have to encode
    a window function for every caller.
    """
    card_id = row[0]
    couplings = conn.execute(
        """
        SELECT dst, kind, weight
        FROM edges
        WHERE src = ?
          AND predicate IN (':coupledTo', ':crossEraCoupledTo')
        ORDER BY weight DESC NULLS LAST, dst
        LIMIT 3
        """,
        [card_id],
    ).fetchall()
    top3 = [
        {"target_id": dst, "kind": kind, "strength": strength}
        for dst, kind, strength in couplings
    ]
    return {
        "id": card_id,
        "name": row[1],
        "parent_machine": row[2],
        "phase_in_parent": row[3],
        "t_active_start": row[4],
        "t_active_end": row[5],
        "currency_index": row[6],
        "top_3_couplings": top3,
    }


def _card_summaries(conn, card_ids: list[str]) -> list[dict[str, Any]]:
    """Bulk-load CardSummaries preserving the input ordering."""
    if not card_ids:
        return []
    placeholders = ",".join(["?"] * len(card_ids))
    rows = conn.execute(
        f"""
        SELECT id, name, parent_machine, phase_in_parent,
               t_active_start, t_active_end, currency_index
        FROM cards
        WHERE id IN ({placeholders})
        """,
        card_ids,
    ).fetchall()
    by_id = {r[0]: r for r in rows}
    out: list[dict[str, Any]] = []
    for cid in card_ids:
        row = by_id.get(cid)
        if row is not None:
            out.append(_row_to_card_summary(conn, row))
    return out


def _is_card(conn, uri: str) -> bool:
    row = conn.execute("SELECT 1 FROM cards WHERE id = ? LIMIT 1", [uri]).fetchone()
    return row is not None


# --- Tool implementations --------------------------------------------------- #


def query_neighbors(
    context,
    *,
    card_id: str,
    hops: int = 1,
    kind: str | None = None,
) -> list[dict] | dict:
    """Cards within ``hops`` of ``card_id`` (BFS over edges).

    ``hops`` is clamped to [1, 4]. ``kind`` filters by the edge's ``kind``
    column (the coupling-kind enum) — passing it implicitly restricts the
    traversal to coupling edges since other edge kinds carry a NULL ``kind``.
    Non-card endpoints (property / place / snapshot URIs) are dropped from
    the result; we only summarise cards.
    """
    if hops < 1:
        hops = 1
    if hops > _MAX_HOPS_CAP:
        hops = _MAX_HOPS_CAP

    conn = context.duckdb_conn

    base_sql = (
        "SELECT src, dst FROM edges "
        "WHERE (src = ? OR dst = ?) "
    )
    params: list[Any]
    if kind is not None:
        base_sql += "AND kind = ?"

    visited: set[str] = {card_id}
    frontier: set[str] = {card_id}
    discovered_order: list[str] = []

    for _hop in range(hops):
        next_frontier: set[str] = set()
        for node in frontier:
            params = [node, node]
            if kind is not None:
                params.append(kind)
            rows = conn.execute(base_sql, params).fetchall()
            for src, dst in rows:
                other = dst if src == node else src
                if other in visited:
                    continue
                visited.add(other)
                next_frontier.add(other)
                discovered_order.append(other)
        if not next_frontier:
            break
        frontier = next_frontier

    card_neighbors = [c for c in discovered_order if _is_card(conn, c)]
    return _card_summaries(conn, card_neighbors)


def query_by_property(context, *, predicate: str, value: str) -> list[dict]:
    """Return cards whose ``(card, predicate, dst)`` edge has ``dst == value``.

    Per §3, property URIs are ``:<predicate-suffix>-<value-slug>``. Callers
    may pass either the fully-qualified URI (``:motor-push``) or a bare
    value (``push``); :func:`_resolve_value_uri` coerces accordingly.
    """
    conn = context.duckdb_conn
    dst_uri = _resolve_value_uri(predicate, value)
    rows = conn.execute(
        """
        SELECT DISTINCT src
        FROM edges
        WHERE predicate = ?
          AND dst = ?
          AND src IN (SELECT id FROM cards)
        ORDER BY src
        """,
        [predicate, dst_uri],
    ).fetchall()
    return _card_summaries(conn, [r[0] for r in rows])


def causal_path(
    context,
    *,
    src_id: str,
    dst_id: str,
    max_hops: int = 8,
) -> list[dict] | None:
    """Shortest temporally-monotone path from ``src_id`` to ``dst_id``.

    BFS over outgoing edges. Each step's ``t_from`` must be ≥ the prior
    step's recorded year (NULL t_from is treated as ≥ any prior year — a
    timeless edge — to keep the BFS forgiving for property edges).
    Returns a list of ``{card_id, year, edge_kind}`` dicts beginning with
    the source (year = src.t_active_start, edge_kind = None), or ``None``
    if no path within ``max_hops`` exists.
    """
    if max_hops < 1:
        max_hops = 1
    if max_hops > _CAUSAL_MAX_HOPS_CAP:
        max_hops = _CAUSAL_MAX_HOPS_CAP

    conn = context.duckdb_conn

    src_row = conn.execute(
        "SELECT t_active_start FROM cards WHERE id = ?", [src_id]
    ).fetchone()
    if src_row is None:
        return None
    start_year = src_row[0] if src_row[0] is not None else -10_000

    if src_id == dst_id:
        return [{"card_id": src_id, "year": start_year, "edge_kind": None}]

    # BFS state: (node, current_walk_year, path_so_far).
    initial_path = [{"card_id": src_id, "year": start_year, "edge_kind": None}]
    queue: deque[tuple[str, int, list[dict]]] = deque(
        [(src_id, start_year, initial_path)]
    )
    visited_best: dict[str, int] = {src_id: start_year}

    while queue:
        node, walk_year, path = queue.popleft()
        if len(path) - 1 >= max_hops:  # path length counts edges, not nodes
            continue

        rows = conn.execute(
            """
            SELECT dst, kind, t_from
            FROM edges
            WHERE src = ?
              AND (t_from IS NULL OR t_from >= ?)
            ORDER BY t_from NULLS FIRST
            """,
            [node, walk_year],
        ).fetchall()

        for dst, kind, t_from in rows:
            step_year = t_from if t_from is not None else walk_year
            if dst == dst_id:
                return path + [{"card_id": dst, "year": step_year, "edge_kind": kind}]
            prior = visited_best.get(dst)
            if prior is not None and prior <= step_year:
                continue
            visited_best[dst] = step_year
            queue.append(
                (dst, step_year, path + [{"card_id": dst, "year": step_year, "edge_kind": kind}])
            )

    return None


def cards_active_at(
    context,
    *,
    year: int,
    place: str | None = None,
    era: str | None = None,
) -> list[dict]:
    """Cards whose active window contains ``year``.

    A card is active at ``year`` iff
    ``t_active_start <= year AND (t_active_end IS NULL OR t_active_end >= year)``
    (§8.2 — the no-forward-successor clause is **not** applied here; it's
    a "currently active" notion, while this tool asks "active at year").
    Optional ``place`` filters by ``:hasPlace`` edge target; ``era`` filters
    by ``cards.parent_machine``.
    """
    conn = context.duckdb_conn
    sql = (
        "SELECT id, name, parent_machine, phase_in_parent, "
        "       t_active_start, t_active_end, currency_index "
        "FROM cards "
        "WHERE t_active_start <= ? "
        "  AND (t_active_end IS NULL OR t_active_end >= ?)"
    )
    params: list[Any] = [year, year]

    if era is not None:
        sql += " AND parent_machine = ?"
        params.append(era)

    if place is not None:
        place_uri = place if place.startswith(":") else f":place-{_slugify(place)}"
        sql += (
            " AND id IN ("
            "  SELECT src FROM edges WHERE predicate = ':hasPlace' AND dst = ?"
            ")"
        )
        params.append(place_uri)

    sql += " ORDER BY id"
    rows = conn.execute(sql, params).fetchall()
    return [_row_to_card_summary(conn, r) for r in rows]


def retrieve_similar(
    context,
    *,
    card_id: str,
    channel: Literal["semantic", "state", "triple", "graph_now", "graph_causal"],
    k: int = 5,
) -> list[dict] | dict:
    """``k`` nearest cards by cosine distance on the named embedding channel.

    Uses ``array_cosine_distance`` — DuckDB will use the HNSW index when
    present and fall back to a sequential scan otherwise. Returns an error
    envelope if the source card has no vector for that channel (Tier 2 not
    yet populated).
    """
    if channel not in _CHANNEL_COLUMNS:
        return _error(
            "unknown_channel",
            f"channel must be one of {sorted(_CHANNEL_COLUMNS)}, got {channel!r}",
        )
    if k < 1:
        k = 1
    if k > 50:
        k = 50

    column, dim = _CHANNEL_COLUMNS[channel]
    conn = context.duckdb_conn

    src_row = conn.execute(
        f"SELECT {column} FROM cards WHERE id = ?", [card_id]
    ).fetchone()
    if src_row is None:
        return _error("unknown_card", f"card {card_id!r} not found")
    src_vec = src_row[0]
    if src_vec is None:
        return _error(
            "missing_embedding",
            f"card {card_id!r} has no {channel} embedding yet",
        )

    rows = conn.execute(
        f"""
        SELECT id, array_cosine_distance({column}, ?::FLOAT[{dim}]) AS dist
        FROM cards
        WHERE id != ? AND {column} IS NOT NULL
        ORDER BY dist
        LIMIT ?
        """,
        [list(src_vec), card_id, k],
    ).fetchall()

    ordered_ids = [r[0] for r in rows]
    summaries = _card_summaries(conn, ordered_ids)
    # Splice the distance back in for the model's benefit.
    dist_by_id = {r[0]: float(r[1]) for r in rows}
    for s in summaries:
        s["distance"] = dist_by_id.get(s["id"])
    return summaries


def fetch_snapshot(context, *, card_id: str, year: int) -> dict:
    """Snapshot at-or-before ``year`` for ``card_id`` (largest ``year_from`` ≤ year)."""
    conn = context.duckdb_conn
    row = conn.execute(
        """
        SELECT id, card_id, era, phase, year_from, year_to, regime, state
        FROM snapshots
        WHERE card_id = ? AND year_from <= ?
        ORDER BY year_from DESC
        LIMIT 1
        """,
        [card_id, year],
    ).fetchone()
    if row is None:
        return _error(
            "snapshot_not_found",
            f"no snapshot at-or-before year={year} for card {card_id!r}",
        )
    state = row[7]
    if isinstance(state, str):
        try:
            state = json.loads(state)
        except json.JSONDecodeError:
            pass
    return {
        "id": row[0],
        "card_id": row[1],
        "era": row[2],
        "phase": row[3],
        "year_from": row[4],
        "year_to": row[5],
        "regime": row[6],
        "state": state,
    }


def fetch_card_payload(context, *, id: str) -> dict:
    """Full Pydantic-dump payload for ``id``, or an error envelope if absent."""
    conn = context.duckdb_conn
    row = conn.execute(
        "SELECT payload FROM cards WHERE id = ?", [id]
    ).fetchone()
    if row is None:
        return _error("unknown_card", f"card {id!r} not found")
    payload = row[0]
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            return _error(
                "payload_decode_error",
                f"card {id!r} payload is not valid JSON",
            )
    return payload if isinstance(payload, dict) else {"payload": payload}
