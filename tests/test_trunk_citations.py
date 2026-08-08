"""Inline-citation extraction + symbolic verification (trunk/citations.py)."""
from __future__ import annotations

import duckdb
import pytest

from prime_radiant.trunk.citations import (
    extract_inline_citations,
    verify_inline_citations,
)


@pytest.fixture()
def kg_conn():
    conn = duckdb.connect(":memory:")
    conn.execute("CREATE TABLE nodes (uri VARCHAR, kind VARCHAR, payload VARCHAR)")
    conn.execute(
        "CREATE TABLE edges (edge_id VARCHAR, src VARCHAR, dst VARCHAR, "
        "predicate VARCHAR)"
    )
    conn.execute(
        "INSERT INTO nodes VALUES "
        "('machine:dutch-republic-1581', 'card', '{}'), "
        "('machine:amsterdam-bourse-1602', 'card', '{}'), "
        "('place:amsterdam-1650', 'card', '{}')"
    )
    conn.execute(
        "INSERT INTO edges VALUES "
        "('coupling:bourse-chartered-by-republic', "
        "'machine:amsterdam-bourse-1602', 'machine:dutch-republic-1581', "
        "'chartered_by')"
    )
    yield conn
    conn.close()


def test_extract_finds_markers_and_ids() -> None:
    text = (
        "The Bourse [cite_machine:machine:amsterdam-bourse-1602] was chartered "
        "[cite_coupling:machine:amsterdam-bourse-1602, machine:dutch-republic-1581, chartered]."
    )
    found = extract_inline_citations(text)
    assert [c.tool for c in found] == ["cite_machine", "cite_coupling"]
    assert found[0].ids == ["machine:amsterdam-bourse-1602"]
    assert found[1].ids == [
        "machine:amsterdam-bourse-1602",
        "machine:dutch-republic-1581",
    ]


def test_extract_function_call_style_marker() -> None:
    text = (
        'Clearing [cite_coupling(src="machine:central-bank-wisselbank-merchant-1609", '
        'dst="machine:joint-stock-company-mercantile-1602", kind="clears_for")].'
    )
    found = extract_inline_citations(text)
    assert [c.tool for c in found] == ["cite_coupling"]
    assert found[0].ids == [
        "machine:central-bank-wisselbank-merchant-1609",
        "machine:joint-stock-company-mercantile-1602",
    ]


def test_bare_marker_binds_to_nearest_preceding_id(kg_conn) -> None:
    text = (
        "**The Bourse** (`machine:amsterdam-bourse-1602`): the world's first "
        "stock exchange [cite_machine]. It was chartered by the Republic "
        "(`machine:dutch-republic-1581`) [cite_coupling]."
    )
    found = extract_inline_citations(text)
    assert found[0].ids == ["machine:amsterdam-bourse-1602"]
    # cite_coupling takes the last TWO ids in its window; the window resets at
    # the previous marker, so only the Republic id is available here — the
    # verifier then falls back to node-existence only.
    assert "machine:dutch-republic-1581" in found[1].ids

    report = verify_inline_citations(text, kg_conn)
    assert report.citations[0].verified is True
    assert "machine:amsterdam-bourse-1602" in report.verified_card_ids


def test_bare_marker_with_no_preceding_id_is_unverifiable(kg_conn) -> None:
    report = verify_inline_citations("The Bourse was first [cite_machine].", kg_conn)
    assert report.citations[0].verified is False


def test_extract_on_markerless_text_is_empty() -> None:
    assert extract_inline_citations("no citations here") == []
    assert extract_inline_citations("") == []


def test_verify_known_node_marker(kg_conn) -> None:
    report = verify_inline_citations(
        "[cite_machine:machine:dutch-republic-1581]", kg_conn
    )
    assert [c.verified for c in report.citations] == [True]
    assert report.verified_card_ids == ["machine:dutch-republic-1581"]


def test_verify_rejects_unknown_node(kg_conn) -> None:
    report = verify_inline_citations(
        "[cite_machine:machine:fabricated-machine-1900]", kg_conn
    )
    assert report.verified == []
    assert "unknown id" in report.citations[0].reason


def test_verify_coupling_pair_requires_edge(kg_conn) -> None:
    ok = verify_inline_citations(
        "[cite_coupling:machine:amsterdam-bourse-1602, machine:dutch-republic-1581, chartered]",
        kg_conn,
    )
    assert ok.citations[0].verified is True

    # Both nodes exist, but no edge couples them.
    bad = verify_inline_citations(
        "[cite_coupling:place:amsterdam-1650, machine:dutch-republic-1581, contains]",
        kg_conn,
    )
    assert bad.citations[0].verified is False
    assert "no edge between" in bad.citations[0].reason


def test_verify_coupling_by_edge_id(kg_conn) -> None:
    report = verify_inline_citations(
        "[cite_coupling:coupling:bourse-chartered-by-republic]", kg_conn
    )
    assert report.citations[0].verified is True
    # Edge ids are not card ids.
    assert report.verified_card_ids == []


def test_marker_without_ids_is_unverifiable(kg_conn) -> None:
    report = verify_inline_citations("[cite_machine:the Dutch Republic]", kg_conn)
    assert report.citations[0].verified is False
    assert report.citations[0].reason == "no id-shaped tokens in marker"


def test_sidecar_entry_shape(kg_conn) -> None:
    report = verify_inline_citations(
        "[cite_machine:machine:dutch-republic-1581] "
        "[cite_machine:machine:fabricated-machine-1900]",
        kg_conn,
    )
    entry = report.sidecar_entry()
    assert entry["verified"] == [
        {"tool": "cite_machine", "ids": ["machine:dutch-republic-1581"]}
    ]
    assert entry["unverified"][0]["tool"] == "cite_machine"
    assert "unknown id" in entry["unverified"][0]["reason"]


def test_verified_card_ids_deduped_across_markers(kg_conn) -> None:
    report = verify_inline_citations(
        "[cite_machine:machine:dutch-republic-1581] and again "
        "[cite_machine:machine:dutch-republic-1581]",
        kg_conn,
    )
    assert report.verified_card_ids == ["machine:dutch-republic-1581"]
