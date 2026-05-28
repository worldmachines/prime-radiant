"""Unit tests for ``prime_radiant.tools.query``.

Each query function is exercised against the ``seeded_duckdb`` fixture from
``tests/conftest.py``. Tests assert API contract — return shape, cardinality,
error envelopes — not retrieval quality, since embeddings are dummy vectors
from ``numpy.random.default_rng(42)``.
"""

from __future__ import annotations

import pytest

from prime_radiant.tools import query
from prime_radiant.tools.dispatcher import ToolContext


_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"
_JSC = "machine:joint-stock-co-1602"
_FED = "machine:federal-reserve-1913"
_FED_SUCC = "machine:central-bank-fiat-post-nixon-1971"


@pytest.fixture
def ctx(seeded_duckdb) -> ToolContext:
    return ToolContext(duckdb_conn=seeded_duckdb, trace_id="test-trace", ref_year=2026)


# --- query_neighbors -------------------------------------------------------- #


def test_query_neighbors_one_hop_returns_card_summaries(ctx) -> None:
    out = query.query_neighbors(ctx, card_id=_VENICE, hops=1)
    ids = {c["id"] for c in out}
    assert _JSC in ids
    assert _CHURCH in ids
    # CardSummary shape:
    sample = out[0]
    for key in (
        "id", "name", "parent_machine", "phase_in_parent",
        "t_active_start", "t_active_end", "currency_index", "top_3_couplings",
    ):
        assert key in sample
    assert isinstance(sample["top_3_couplings"], list)


def test_query_neighbors_two_hops_expands_reachable_set(ctx) -> None:
    out = query.query_neighbors(ctx, card_id=_VENICE, hops=2)
    ids = {c["id"] for c in out}
    # Fed-1913 is reachable via venice → joint-stock-co → fed-1913.
    assert _FED in ids


def test_query_neighbors_unknown_card_returns_empty(ctx) -> None:
    out = query.query_neighbors(ctx, card_id="machine:nope", hops=1)
    assert out == []


def test_query_neighbors_kind_filter_restricts(ctx) -> None:
    out = query.query_neighbors(ctx, card_id=_VENICE, hops=1, kind="organizational")
    ids = {c["id"] for c in out}
    # Only the venice → joint-stock-co edge has kind='organizational'.
    assert ids == {_JSC}


def test_query_neighbors_caps_hops_to_four(ctx) -> None:
    # Passing hops=99 should be silently clamped, not raise.
    out = query.query_neighbors(ctx, card_id=_VENICE, hops=99)
    assert isinstance(out, list)


# --- query_by_property ------------------------------------------------------ #


def test_query_by_property_full_uri(ctx) -> None:
    out = query.query_by_property(ctx, predicate=":hasMotor", value=":motor-push")
    ids = {c["id"] for c in out}
    assert ids == {_VENICE, _JSC}


def test_query_by_property_bare_value_slug(ctx) -> None:
    out = query.query_by_property(ctx, predicate=":hasMotor", value="pull")
    ids = {c["id"] for c in out}
    assert ids == {_CHURCH, _FED}


def test_query_by_property_no_match_returns_empty(ctx) -> None:
    out = query.query_by_property(ctx, predicate=":hasMotor", value=":motor-coast")
    assert out == []


# --- causal_path ------------------------------------------------------------ #


def test_causal_path_finds_monotone_route(ctx) -> None:
    out = query.causal_path(ctx, src_id=_VENICE, dst_id=_FED)
    assert out is not None
    ids = [step["card_id"] for step in out]
    assert ids[0] == _VENICE
    assert ids[-1] == _FED
    # All step years monotone-non-decreasing.
    years = [step["year"] for step in out]
    assert years == sorted(years)


def test_causal_path_unreachable_returns_none(ctx) -> None:
    # Fed-1913 → Venice is backwards in time; no path exists.
    out = query.causal_path(ctx, src_id=_FED, dst_id=_VENICE)
    assert out is None


def test_causal_path_self_loop_returns_singleton(ctx) -> None:
    out = query.causal_path(ctx, src_id=_VENICE, dst_id=_VENICE)
    assert out is not None
    assert len(out) == 1
    assert out[0]["card_id"] == _VENICE


def test_causal_path_respects_max_hops(ctx) -> None:
    # max_hops=1: only direct neighbours of venice. venice→fed is two hops,
    # so we should get None when max_hops=1.
    out = query.causal_path(ctx, src_id=_VENICE, dst_id=_FED, max_hops=1)
    assert out is None


# --- cards_active_at -------------------------------------------------------- #


def test_cards_active_at_year_filter(ctx) -> None:
    out = query.cards_active_at(ctx, year=1500)
    ids = {c["id"] for c in out}
    assert ids == {_CHURCH, _VENICE}


def test_cards_active_at_excludes_defunct(ctx) -> None:
    out = query.cards_active_at(ctx, year=1900)
    ids = {c["id"] for c in out}
    # Venice's window closed 1797 — must be excluded.
    assert _VENICE not in ids
    assert _CHURCH in ids
    assert _JSC in ids
    assert _FED not in ids  # t_active_start=1913 > 1900


def test_cards_active_at_era_filter(ctx) -> None:
    out = query.cards_active_at(ctx, year=2000, era="DM")
    ids = {c["id"] for c in out}
    assert _JSC in ids
    assert _CHURCH not in ids  # MM era


def test_cards_active_at_place_filter_full_uri(ctx) -> None:
    out = query.cards_active_at(ctx, year=1500, place=":place-mediterranean")
    ids = {c["id"] for c in out}
    assert ids == {_VENICE}


def test_cards_active_at_no_results(ctx) -> None:
    out = query.cards_active_at(ctx, year=200)  # all cards start after 200.
    assert out == []


# --- retrieve_similar ------------------------------------------------------- #


def test_retrieve_similar_returns_k_cards(ctx) -> None:
    out = query.retrieve_similar(ctx, card_id=_VENICE, channel="semantic", k=3)
    assert isinstance(out, list)
    assert len(out) == 3
    ids = [c["id"] for c in out]
    assert _VENICE not in ids  # source card excluded
    # Distance attached for the model's benefit.
    assert all("distance" in c for c in out)
    # Distances monotone non-decreasing (nearest first).
    distances = [c["distance"] for c in out]
    assert distances == sorted(distances)


def test_retrieve_similar_each_channel_returns_results(ctx) -> None:
    for ch in ("semantic", "state", "triple", "graph_now", "graph_causal"):
        out = query.retrieve_similar(ctx, card_id=_CHURCH, channel=ch, k=2)
        assert isinstance(out, list), f"channel={ch} returned {out!r}"
        assert len(out) == 2


def test_retrieve_similar_unknown_card_error(ctx) -> None:
    out = query.retrieve_similar(ctx, card_id="machine:nope", channel="semantic", k=3)
    assert "error" in out
    assert out["error"]["code"] == "unknown_card"


def test_retrieve_similar_missing_embedding_error(ctx) -> None:
    # Seed an extra card with NULL semantic_emb to exercise the
    # "no vector yet" error path. UPDATE on an existing card trips
    # DuckDB's FK constraint on snapshots, so we INSERT instead.
    ctx.duckdb_conn.execute(
        """
        INSERT INTO cards (id, name, parent_machine, phase_in_parent,
                           t_active_start, currency_index, is_currently_active)
        VALUES ('machine:no-vector', 'Vectorless', 'DM', 'dawn', 2000, 0.5, true)
        """
    )
    out = query.retrieve_similar(
        ctx, card_id="machine:no-vector", channel="semantic", k=3
    )
    assert "error" in out
    assert out["error"]["code"] == "missing_embedding"


def test_retrieve_similar_unknown_channel_error(ctx) -> None:
    out = query.retrieve_similar(ctx, card_id=_VENICE, channel="bogus", k=3)
    assert "error" in out
    assert out["error"]["code"] == "unknown_channel"


# --- fetch_snapshot --------------------------------------------------------- #


def test_fetch_snapshot_at_or_before_year(ctx) -> None:
    out = query.fetch_snapshot(ctx, card_id=_VENICE, year=1450)
    assert "error" not in out
    # 1300–1500 snapshot is the at-or-before match for 1450 (not the 1500– one).
    assert out["year_from"] == 1300
    assert out["year_to"] == 1500
    assert out["era"] == "MM"
    assert out["state"] == {"trade_volume": 0.6}


def test_fetch_snapshot_picks_latest_at_or_before(ctx) -> None:
    out = query.fetch_snapshot(ctx, card_id=_VENICE, year=1600)
    assert out["year_from"] == 1500  # the latest year_from ≤ 1600


def test_fetch_snapshot_no_snapshot_returns_error(ctx) -> None:
    out = query.fetch_snapshot(ctx, card_id=_VENICE, year=800)
    assert out["error"]["code"] == "snapshot_not_found"


def test_fetch_snapshot_unknown_card_returns_error(ctx) -> None:
    out = query.fetch_snapshot(ctx, card_id="machine:nope", year=1500)
    assert "error" in out


# --- fetch_card_payload ----------------------------------------------------- #


def test_fetch_card_payload_returns_dict(ctx) -> None:
    out = query.fetch_card_payload(ctx, id=_VENICE)
    assert "error" not in out
    assert out["id"] == _VENICE
    assert out["name"] == "Venice Maritime Trade"
    # Payload carries the extra fields that aren't first-class columns.
    assert out.get("motor") == "push"


def test_fetch_card_payload_unknown_card_error(ctx) -> None:
    out = query.fetch_card_payload(ctx, id="machine:does-not-exist")
    assert "error" in out
    assert out["error"]["code"] == "unknown_card"
