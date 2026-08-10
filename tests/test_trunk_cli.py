"""Tests for the ``ask`` CLI and the ``__main__`` dispatch.

``--dry-run`` runs the whole trunk loop offline against an on-disk copy of the
``seeded_duckdb`` fixture, which is the WS0 definition-of-done check that does
not need Cloudflare credentials.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest

import prime_radiant.__main__ as package_main
from prime_radiant.trunk import cli
from prime_radiant.trunk.api import HeadResult
from tests.conftest import _seed_duckdb

_CHURCH = "machine:catholic-church"


@pytest.fixture
def corpus_db(tmp_path) -> Path:
    """The fixture corpus, on disk, so the CLI can open it read-only."""
    path = tmp_path / "corpus.duckdb"
    conn = duckdb.connect(str(path))
    try:
        _seed_duckdb(conn)
    finally:
        conn.close()
    return path


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


# --- argument parsing ------------------------------------------------------- #


def test_parser_defaults_to_the_query_head() -> None:
    args = cli.build_parser().parse_args(["why did Venice decline?"])
    assert args.head == "query"
    assert args.question == "why did Venice decline?"
    assert args.register is None and args.dry_run is False


def test_parser_accepts_the_documented_flags() -> None:
    args = cli.build_parser().parse_args(
        [
            "q",
            "--head",
            "prophecy",
            "--register",
            "seldon",
            "--pivot-year",
            "1963",
            "--hearer",
            "a central banker",
            "--panel",
            "material,institutional",
        ]
    )
    assert args.head == "prophecy" and args.register == "seldon"
    assert args.pivot_year == 1963
    assert args.hearer == "a central banker"
    assert args.panel == "material,institutional"


def test_parser_rejects_an_unregistered_head() -> None:
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["q", "--head", "oracle"])


# --- rendering -------------------------------------------------------------- #


def test_render_lists_citations() -> None:
    result = HeadResult(
        head="query",
        text="Venice declined.",
        cited_card_ids=["machine:venice-1500-maritime-trade"],
        turn_count=3,
        provider="fake",
        model="fake-deterministic",
        trace_path="/tmp/t.jsonl",
    )
    out = cli.render(result)
    assert "Venice declined." in out
    assert "Citations (1):" in out
    assert "  - machine:venice-1500-maritime-trade" in out
    assert "trace: /tmp/t.jsonl" in out


def test_render_flags_an_uncited_answer() -> None:
    out = cli.render(HeadResult(head="query", text="No citations here."))
    assert "uncited" in out


# --- end-to-end (offline) --------------------------------------------------- #


def test_dry_run_completes_and_cites(sandbox, corpus_db, capsys) -> None:
    code = cli.main(
        [
            "Which machines are running now?",
            "--dry-run",
            "--db",
            str(corpus_db),
            "--trace-dir",
            str(sandbox / "traces"),
        ]
    )
    out = capsys.readouterr().out

    assert code == 0
    assert "[dry run] Wiring check passed" in out
    assert _CHURCH in out
    assert "Citations (1):" in out


def test_dry_run_writes_a_trace_jsonl(sandbox, corpus_db, capsys) -> None:
    cli.main(
        ["q", "--dry-run", "--db", str(corpus_db), "--trace-dir", str(sandbox / "traces")]
    )
    capsys.readouterr()

    traces = list((sandbox / "traces").glob("*.jsonl"))
    assert len(traces) == 1
    records = [json.loads(line) for line in traces[0].read_text().splitlines()]
    assert records[0]["record"] == "meta"
    assert [r["name"] for r in records if r["record"] == "tool_call"] == [
        "cards_active_at",
        "cite_machine",
    ]
    assert records[-1]["cited_card_ids"] == [_CHURCH]


def test_json_output_is_a_head_result(sandbox, corpus_db, capsys) -> None:
    cli.main(
        [
            "q",
            "--dry-run",
            "--json",
            "--db",
            str(corpus_db),
            "--trace-dir",
            str(sandbox / "traces"),
        ]
    )
    payload = json.loads(capsys.readouterr().out)

    assert payload["head"] == "query"
    assert payload["cited_card_ids"] == [_CHURCH]
    assert payload["context_assembler"] == "digest"
    assert {r["name"] for r in payload["trace"]} == {"cards_active_at", "cite_machine"}


def test_unbuilt_head_exits_three_with_the_dependency(
    sandbox, corpus_db, capsys, unbuilt_head
) -> None:
    """Exit 3 + the blocking workstream on stderr, with no provider contacted.

    The head is a fake spec injected into the registry (``unbuilt_head``). It
    used to be ``prediction``; when that head landed this test stopped raising
    and ran a live Gemma turn instead, because nothing here passes
    ``--dry-run``. A head that cannot ever be built keeps the assertion honest,
    and the suite-wide no-network guard catches the next version of the same
    mistake.
    """
    code = cli.main(["q", "--head", unbuilt_head, "--db", str(corpus_db)])
    assert code == 3
    assert "WS-NEVER" in capsys.readouterr().err


def test_missing_corpus_exits_two(sandbox, capsys) -> None:
    code = cli.main(["q", "--dry-run", "--db", str(sandbox / "absent.duckdb")])
    assert code == 2
    assert "corpus DuckDB not found" in capsys.readouterr().err


# --- __main__ dispatch ------------------------------------------------------ #


def test_ask_argv_bypasses_the_kedro_cli(monkeypatch, sandbox, corpus_db) -> None:
    def fail(*_args, **_kwargs):  # pragma: no cover — must not be reached
        raise AssertionError("kedro CLI should not run for `ask`")

    monkeypatch.setattr(package_main, "configure_project", fail)
    monkeypatch.setattr(package_main, "find_run_command", fail)
    monkeypatch.setattr(
        "sys.argv",
        ["prime_radiant", "ask", "q", "--dry-run", "--db", str(corpus_db),
         "--trace-dir", str(sandbox / "traces")],
    )

    with pytest.raises(SystemExit) as excinfo:
        package_main.main()
    assert excinfo.value.code == 0


def test_other_argv_still_reaches_the_kedro_cli(monkeypatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr(package_main, "configure_project", lambda name: calls.append(name))
    monkeypatch.setattr(package_main, "find_run_command", lambda name: (lambda: calls.append("run")))
    monkeypatch.setattr("sys.argv", ["prime_radiant", "run", "--pipeline=ingest_cards"])

    package_main.main()
    assert calls == ["prime_radiant", "run"]
