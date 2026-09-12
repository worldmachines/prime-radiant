"""``prime_radiant.trunk.server`` — the HTTP surface for ``ask()``.

Real requests over a real socket, but entirely in-process: the server binds
port 0 on localhost in a background thread, and the ``ask`` it serves is bound
to the in-memory ``seeded_duckdb`` fixture with a
:class:`~prime_radiant.reasoning.adapter.FakeAdapter`. No provider is
contacted and no corpus file is read.
"""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk.api import TrunkError, ask
from prime_radiant.trunk.server import (
    REQUEST_ID_HEADER,
    RequestError,
    create_server,
    parse_ask_request,
    run_ask,
)

_VENICE = "machine:venice-1500-maritime-trade"


# --- request validation (no socket) ----------------------------------------- #


def test_question_is_required() -> None:
    with pytest.raises(RequestError, match="'question' is required"):
        parse_ask_request({"head": "query"})
    with pytest.raises(RequestError, match="'question' is required"):
        parse_ask_request({"question": "   "})


def test_body_must_be_an_object() -> None:
    with pytest.raises(RequestError, match="must be a JSON object"):
        parse_ask_request(["question"])


def test_defaults_are_filled_in() -> None:
    args = parse_ask_request({"question": " Why? "})
    assert args == {
        "question": "Why?",
        "head": "query",
        "register": None,
        "pivot_year": None,
        "hearer": None,
        "panel": None,
        "include_trace": True,
    }


def test_pivot_year_accepts_the_html_number_input_shapes() -> None:
    assert parse_ask_request({"question": "q", "pivot_year": "1650"})["pivot_year"] == 1650
    assert parse_ask_request({"question": "q", "pivot_year": ""})["pivot_year"] is None
    assert parse_ask_request({"question": "q", "pivot_year": 1650})["pivot_year"] == 1650


def test_pivot_year_rejects_nonsense() -> None:
    with pytest.raises(RequestError, match="must be an integer"):
        parse_ask_request({"question": "q", "pivot_year": "sixteen fifty"})
    with pytest.raises(RequestError, match="must be an integer"):
        parse_ask_request({"question": "q", "pivot_year": 16.5})


def test_a_misspelled_field_is_an_error_not_a_silent_default() -> None:
    with pytest.raises(RequestError, match="unknown field"):
        parse_ask_request({"question": "q", "pivot": 1650})


def test_unknown_head_is_rejected_before_the_corpus_opens() -> None:
    with pytest.raises(RequestError, match="unknown head"):
        parse_ask_request({"question": "q", "head": "oracle"})


def test_an_unbuilt_head_is_a_501() -> None:
    def boom(**kwargs: Any):
        raise NotImplementedError("the 'prophecy' head is not built yet: WS1 ledger briefs")

    status, body = run_ask({"question": "q", "head": "prophecy"}, boom)
    assert status == 501
    assert body["error"]["code"] == "head_not_built"
    assert "WS1 ledger briefs" in body["error"]["message"]


def test_a_trunk_error_is_a_400() -> None:
    def boom(**kwargs: Any):
        raise TrunkError("unknown register 'seldon' for head 'story'")

    status, body = run_ask({"question": "q", "head": "story", "register": "seldon"}, boom)
    assert status == 400
    assert "seldon" in body["error"]["message"]


# --- a live server ---------------------------------------------------------- #


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


class _Server:
    def __init__(self, httpd) -> None:
        self.httpd = httpd
        host, port = httpd.server_address[:2]
        self.base = f"http://{host}:{port}"

    def post(
        self, path: str, payload: Any, headers: dict[str, str] | None = None
    ) -> tuple[int, dict[str, Any], dict[str, str]]:
        req = urllib.request.Request(
            self.base + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", **(headers or {})},
            method="POST",
        )
        return self._send(req)

    def get(
        self, path: str, headers: dict[str, str] | None = None
    ) -> tuple[int, dict[str, Any], dict[str, str]]:
        return self._send(
            urllib.request.Request(self.base + path, headers=headers or {}, method="GET")
        )

    def options(self, path: str) -> tuple[int, Any, dict[str, str]]:
        return self._send(urllib.request.Request(self.base + path, method="OPTIONS"))

    @staticmethod
    def _send(req) -> tuple[int, Any, dict[str, str]]:
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw else None), dict(resp.headers)
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            return exc.code, (json.loads(raw) if raw else None), dict(exc.headers)


def _serve(**kwargs) -> _Server:
    httpd = create_server("127.0.0.1", 0, **kwargs)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return _Server(httpd)


@pytest.fixture
def server(sandbox, seeded_duckdb):
    """A server whose ask() runs the real trunk against the fixture corpus."""
    scripts: list[FakeAdapter] = []

    def ask_fn(**kwargs: Any):
        adapter = scripts.pop(0) if scripts else FakeAdapter([final_turn("no script")])
        return ask(conn=seeded_duckdb, adapter=adapter, root=sandbox, **kwargs)

    def health_fn() -> dict[str, Any]:
        return {"ok": True, "cards": 5, "nodes": 10, "edges": 14, "narrators": ["wanderer"]}

    srv = _serve(ask_fn=ask_fn, health_fn=health_fn)
    srv.scripts = scripts  # type: ignore[attr-defined]
    try:
        yield srv
    finally:
        srv.httpd.shutdown()
        srv.httpd.server_close()


def _cited_script() -> FakeAdapter:
    return FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 1500}, call_id="c1"),
            final_turn(f"Venice ran the galley system. [cite_machine:{_VENICE}]"),
        ]
    )


def test_health_reports_corpus_stats(server) -> None:
    status, body, _ = server.get("/api/health")
    assert status == 200
    assert body["ok"] is True and body["cards"] == 5


def test_ask_returns_the_full_headresult_shape(server) -> None:
    server.scripts.append(_cited_script())
    status, body, headers = server.post("/api/ask", {"question": "What was Venice doing?"})

    assert status == 200
    assert headers["Content-Type"].startswith("application/json")
    # The wire contract the in-Atlas ask surface is built against.
    for key in (
        "head", "text", "cited_card_ids", "trace", "sidecar", "trace_id",
        "trace_path", "turn_count", "stop_reason", "provider", "model",
        "corpus_manifest_hash", "context_assembler", "context_provenance",
    ):
        assert key in body, key

    assert body["head"] == "query"
    assert body["cited_card_ids"] == [_VENICE]
    assert body["sidecar"]["atlas_view"].startswith("/atlas/?")
    assert _VENICE in body["sidecar"]["atlas_view"]


def test_story_head_over_http(server) -> None:
    server.scripts.append(
        FakeAdapter(
            [
                tool_turn("cards_active_at", {"year": 1650}, call_id="c1"),
                final_turn(f"The wharf smelled of tar. [cite_machine:{_VENICE}]"),
            ]
        )
    )
    status, body, _ = server.post(
        "/api/ask",
        {
            "question": "Tell the story of a rope-maker.",
            "head": "story",
            "register": "wanderer",
            "pivot_year": 1650,
        },
    )

    assert status == 200
    assert body["head"] == "story"
    assert body["sidecar"]["narrator"]["key"] == "wanderer"
    assert body["sidecar"]["register"] == "wanderer"
    assert "constraints" in body["sidecar"] and "cited_cards" in body["sidecar"]
    assert "y=1650" in body["sidecar"]["atlas_view"]


def test_include_trace_false_drops_only_the_trace(server) -> None:
    server.scripts.append(_cited_script())
    _, body, _ = server.post(
        "/api/ask", {"question": "q", "include_trace": False}
    )
    assert "trace" not in body
    assert body["sidecar"]["atlas_view"]
    assert body["text"]


def test_bad_register_surfaces_as_a_400(server) -> None:
    status, body, _ = server.post(
        "/api/ask", {"question": "q", "head": "story", "register": "seldon"}
    )
    assert status == 400
    assert "seldon" in body["error"]["message"]


def test_missing_question_is_a_400(server) -> None:
    status, body, _ = server.post("/api/ask", {"head": "query"})
    assert status == 400
    assert body["error"]["code"] == "bad_request"


def test_malformed_json_is_a_400(server) -> None:
    req = urllib.request.Request(
        server.base + "/api/ask",
        data=b"{not json",
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    status, body, _ = server._send(req)
    assert status == 400
    assert "invalid JSON" in body["error"]["message"]


def test_unknown_route_is_a_404(server) -> None:
    assert server.get("/api/nope")[0] == 404
    assert server.post("/api/retrieve", {})[0] == 404


def test_cors_headers_are_present_on_every_response(server) -> None:
    server.scripts.append(_cited_script())
    for _status, _, headers in (
        server.get("/api/health"),
        server.post("/api/ask", {"question": "q"}),
        server.get("/api/nope"),
    ):
        assert headers["Access-Control-Allow-Origin"] == "*"


def test_preflight_is_answered(server) -> None:
    status, _, headers = server.options("/api/ask")
    assert status == 204
    assert "POST" in headers["Access-Control-Allow-Methods"]
    # The correlation header has to survive preflight or the browser strips it
    # from the request, and the whole three-hop trace loses its thread.
    assert "Content-Type" in headers["Access-Control-Allow-Headers"]
    assert REQUEST_ID_HEADER in headers["Access-Control-Allow-Headers"]
    assert headers["Access-Control-Expose-Headers"] == REQUEST_ID_HEADER


# --- the correlation id (docs/SERVING_LOGS.md) ------------------------------ #


def test_the_callers_request_id_is_echoed_on_the_answer(server) -> None:
    server.scripts.append(_cited_script())
    status, body, headers = server.post(
        "/api/ask",
        {"question": "What was Venice doing?"},
        headers={REQUEST_ID_HEADER: "0f9c1d2e-aaaa-bbbb-cccc-1234567890ab"},
    )
    assert status == 200
    assert headers[REQUEST_ID_HEADER] == "0f9c1d2e-aaaa-bbbb-cccc-1234567890ab"
    # A 200 carries the id in the header only — the body is the HeadResult.
    assert "error" not in body


def test_a_request_without_an_id_is_given_one(server) -> None:
    server.scripts.append(_cited_script())
    _, _, headers = server.post("/api/ask", {"question": "q"})
    assert headers[REQUEST_ID_HEADER].startswith("pr-")


def test_health_echoes_the_request_id_too(server) -> None:
    _, _, headers = server.get("/api/health", headers={REQUEST_ID_HEADER: "rid-health"})
    assert headers[REQUEST_ID_HEADER] == "rid-health"


def test_an_error_body_carries_the_id_the_reader_is_asked_to_quote(server) -> None:
    status, body, headers = server.post(
        "/api/ask", {"head": "query"}, headers={REQUEST_ID_HEADER: "rid-bad-request"}
    )
    assert status == 400
    assert body["error"]["request_id"] == "rid-bad-request"
    assert headers[REQUEST_ID_HEADER] == "rid-bad-request"


def test_a_hostile_request_id_cannot_inject_a_header_or_a_log_line() -> None:
    from prime_radiant.trunk.server import clean_request_id

    assert clean_request_id("abc\r\nX-Evil: 1") == "abcX-Evil:1"
    assert clean_request_id("  ") .startswith("pr-")
    assert len(clean_request_id("x" * 500)) == 200


def test_log_lines_are_one_json_object_each(server) -> None:
    """Structured, greppable by id — the whole point of docs/SERVING_LOGS.md."""
    import io
    import json as _json

    from prime_radiant.trunk import server as srv

    stream = io.StringIO()
    srv.configure_logging(stream=stream)
    try:
        server.scripts.append(_cited_script())
        server.post("/api/ask", {"question": "q", "head": "query"},
                    headers={REQUEST_ID_HEADER: "rid-logged"})
    finally:
        srv.logger.handlers = []

    lines = [_json.loads(line) for line in stream.getvalue().splitlines() if line.strip()]
    events = {line["event"]: line for line in lines}
    assert "request.start" in events and "request.end" in events
    assert all(line["request_id"] == "rid-logged" for line in lines)
    assert events["request.start"]["head"] == "query"
    end = events["request.end"]
    assert end["status"] == 200 and isinstance(end["duration_ms"], int)
    assert end["path"] == "/api/ask" and end["method"] == "POST"


def test_a_failed_ask_logs_its_error_class(server) -> None:
    import io
    import json as _json

    from prime_radiant.trunk import server as srv

    stream = io.StringIO()
    srv.configure_logging(stream=stream)
    try:
        status, body, _ = server.post(
            "/api/ask", {"question": "q", "head": "story", "register": "seldon"}
        )
    finally:
        srv.logger.handlers = []

    assert status == 400
    end = [
        _json.loads(line)
        for line in stream.getvalue().splitlines()
        if line.strip() and _json.loads(line)["event"] == "request.end"
    ][0]
    assert end["error_class"] and "seldon" in end["error_message"]


def test_a_missing_corpus_is_a_clear_startup_error(tmp_path) -> None:
    with pytest.raises(TrunkError, match="corpus DuckDB not found"):
        create_server("127.0.0.1", 0, db_path=tmp_path / "nope.duckdb", root=tmp_path)
