"""Tests for scripts/trace_viewer.py — the stepped-disclosure trace renderer.

``docs/PLAN_TRUNK_AND_HEADS.md`` §17 defines four progressive-disclosure
levels over a trunk-API trace JSONL. These tests exercise ``render_trace()``
against the real committed query-head trace plus synthetic minimal/edge-case
traces built in-test. No network, no DuckDB — the viewer's whole contract is
"reads one JSONL file, never crashes, degrades honestly."
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.trace_viewer import render_trace  # noqa: E402

REAL_TRACE = (
    _REPO_ROOT / "data" / "08_reporting" / "traces" / "50331f3350754374abb2fd891d391fca.jsonl"
)


def _write_trace(path: Path, records: list[dict]) -> Path:
    path.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def real_trace_html() -> str:
    assert REAL_TRACE.is_file(), f"expected the committed trace fixture at {REAL_TRACE}"
    return render_trace(REAL_TRACE)


# --------------------------------------------------------------------------- #
# Real trace: data/08_reporting/traces/50331f3350754374abb2fd891d391fca.jsonl
# --------------------------------------------------------------------------- #


def test_output_is_valid_enough_html(real_trace_html: str) -> None:
    assert real_trace_html.count("<html") == 1
    assert real_trace_html.count("</html>") == 1
    assert "<details" in real_trace_html


def test_level0_contains_answer_text_fragment(real_trace_html: str) -> None:
    assert "Around 1650, the city of Amsterdam" in real_trace_html


def test_level2_lists_verified_cited_ids(real_trace_html: str) -> None:
    for cid in [
        "machine:dutch-republic-1581",
        "place:amsterdam-1650",
        "machine:central-bank-wisselbank-merchant-1609",
        "machine:joint-stock-company-mercantile-1602",
        "machine:amsterdam-bourse-1602",
        "machine:hanseatic-league-1356",
    ]:
        assert cid in real_trace_html


def test_real_trace_reports_no_unverified_markers(real_trace_html: str) -> None:
    # Every inline `[cite_coupling:...]` marker in the real trace resolves
    # within final.cited_card_ids, so the unverified section should say so
    # explicitly rather than silently omitting it.
    assert "No unverified or rejected citation markers in this trace." in real_trace_html


def test_level1_falls_back_to_context_provenance(real_trace_html: str) -> None:
    # WS7's ontological_path isn't built yet, so this trace has none —
    # Level 1 must degrade to the digest context-provenance labeling.
    assert "no ontological path recorded" in real_trace_html
    assert "digest:artifact:corpus_digest.jsonl" in real_trace_html


def test_level3_contains_raw_json_of_every_record(real_trace_html: str) -> None:
    record_count = sum(1 for line in REAL_TRACE.read_text().splitlines() if line.strip())
    assert real_trace_html.count('<div class="raw-record">') == record_count


# --------------------------------------------------------------------------- #
# Synthetic traces
# --------------------------------------------------------------------------- #


def test_unverified_citations_section_renders_when_present(tmp_path: Path) -> None:
    """A marker citing an id absent from cited_card_ids must render struck-through with a reason."""
    trace_path = _write_trace(
        tmp_path / "synthetic_unverified.jsonl",
        [
            {
                "record": "meta",
                "trace_id": "synthetic-unverified",
                "head": "query",
                "question": "Does the vault hold?",
                "model": "test-model",
                "context_assembler": "digest",
                "context_provenance": {"corpus_index": "digest:artifact:corpus_digest.jsonl"},
                "sidecar_keys": ["citations", "inline_citations"],
            },
            {
                "record": "final",
                "text": (
                    "The vault machine `machine:vault-1600` was coupled to a ghost "
                    "record [cite_coupling:machine:vault-1600, machine:phantom-9999]."
                ),
                "cited_card_ids": ["machine:vault-1600"],
                "turn_count": 1,
                "stop_reason": "final",
            },
        ],
    )

    out = render_trace(trace_path)

    assert "citation-list unverified" in out
    assert "machine:phantom-9999" in out
    assert "id(s) not in this trace" in out


def test_synthetic_minimal_trace_missing_sidecar_fields_renders_without_error(
    tmp_path: Path,
) -> None:
    """A near-empty trace (no tool calls, no sidecar-derived fields) must not crash."""
    trace_path = _write_trace(
        tmp_path / "synthetic_minimal.jsonl",
        [
            {"record": "meta", "trace_id": "synthetic-minimal", "head": "query"},
            {"record": "final", "text": "A bare answer with no citations at all."},
        ],
    )

    out = render_trace(trace_path)

    assert "<html" in out
    assert "A bare answer with no citations at all." in out
    assert "not recorded" in out  # honest degrade for the fields that are missing


def test_empty_trace_file_renders_without_error(tmp_path: Path) -> None:
    trace_path = tmp_path / "synthetic_empty.jsonl"
    trace_path.write_text("", encoding="utf-8")

    out = render_trace(trace_path)

    assert "<html" in out
    assert "not recorded" in out


def test_unknown_record_kind_lands_in_level3_only(tmp_path: Path) -> None:
    """A record kind this viewer doesn't know about must still show up raw."""
    trace_path = _write_trace(
        tmp_path / "synthetic_unknown_kind.jsonl",
        [
            {"record": "meta", "trace_id": "synthetic-unknown", "head": "query"},
            {"record": "sidecar_v2", "note": "a future record kind this viewer has never seen"},
            {"record": "final", "text": "Answer text."},
        ],
    )

    out = render_trace(trace_path)

    assert "unrecognized kind" in out
    assert "sidecar_v2" in out
    assert "a future record kind this viewer has never seen" in out


def test_ontological_path_renders_when_present(tmp_path: Path) -> None:
    """When a future WS7 trace carries an ontological_path, Level 1 must use it."""
    trace_path = _write_trace(
        tmp_path / "synthetic_ontological_path.jsonl",
        [
            {
                "record": "meta",
                "trace_id": "synthetic-path",
                "head": "prophecy",
                "context_assembler": "digest",
                "context_provenance": {},
                "ontological_path": {
                    "grammar": "causal_chain",
                    "bound_nodes": ["machine:prime-mover-x", "machine:coupled-y", "tension:z"],
                },
            },
            {"record": "final", "text": "A prophecy grounded in a walked path.", "cited_card_ids": []},
        ],
    )

    out = render_trace(trace_path)

    assert "causal_chain" in out
    assert "machine:prime-mover-x" in out
    assert "no ontological path recorded" not in out


def test_malformed_line_does_not_crash(tmp_path: Path) -> None:
    trace_path = tmp_path / "synthetic_malformed.jsonl"
    trace_path.write_text('{"record": "meta", "trace_id": "x"}\nnot json at all\n', encoding="utf-8")

    out = render_trace(trace_path)

    assert "<html" in out
    assert "unparsable" in out


def test_failed_tool_call_and_proposal_render(tmp_path: Path) -> None:
    trace_path = _write_trace(
        tmp_path / "synthetic_tool_calls.jsonl",
        [
            {"record": "meta", "trace_id": "synthetic-tools", "head": "query"},
            {
                "record": "tool_call",
                "turn": 1,
                "name": "fetch_card_payload",
                "arguments": {"id": "machine:nowhere"},
                "response": {"error": {"code": "unknown_card", "message": "not found"}},
                "call_id": "call_1",
            },
            {
                "record": "tool_call",
                "turn": 2,
                "name": "request_card_draft",
                "arguments": {"stub_id": "machine:new-thing"},
                "response": {"result": {"status": "queued"}},
                "call_id": "call_2",
            },
            {"record": "final", "text": "Answer with a failed lookup and a queued draft.", "cited_card_ids": []},
        ],
    )

    out = render_trace(trace_path)

    assert "fetch_card_payload" in out
    assert "badge fail" in out  # the failed tool call is marked failed
    assert "request_card_draft" in out  # shows up under Generated (proposal lifecycle)
    assert "No proposals" not in out
