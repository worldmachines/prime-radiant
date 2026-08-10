"""HTTP surface for the trunk API — ``POST /api/ask``.

Plan §18.1(a): *wire ``inquiry/`` to a Gemma-backed ``ask()`` endpoint with
``atlas_view`` links in answers.* This is that endpoint. It is the same
:func:`prime_radiant.trunk.api.ask` the CLI drives; nothing about heads,
citation or context assembly lives here. The module's whole job is to turn one
JSON request into one ``ask()`` call and one ``HeadResult`` back out.

**Stdlib only, deliberately.** It matches the POC's
``containers/server/container/serve_app.py`` pattern — ``ThreadingHTTPServer``
plus a ``BaseHTTPRequestHandler`` — so the container image needs no web
framework, and no new dependency enters ``pyproject.toml``.

Run it::

    uv run python -m prime_radiant.trunk.server --port 8787

The wire contract (stable — the in-Atlas ask surface is built against it):

``POST /api/ask``
    Request  ``{"question": str, "head"?: str, "register"?: str,
    "pivot_year"?: int, "hearer"?: str, "panel"?: list[str] | str,
    "include_trace"?: bool}``

    ``panel`` (WS6, plan §11) runs the head once per lens and answers with the
    divergence synthesis; the branch map is in ``sidecar.panel``. It accepts a
    list or a comma-separated string, and the lens roster plus the cap are
    advertised by ``/api/health`` so a client never hardcodes them.

    Response ``200`` — the ``HeadResult`` model dumped to JSON, verbatim:
    ``head``, ``text``, ``cited_card_ids``, ``trace``, ``sidecar`` (including
    ``sidecar.atlas_view``), ``trace_id``, ``trace_path``, ``turn_count``,
    ``stop_reason``, ``provider``, ``model``, ``corpus_manifest_hash``,
    ``context_assembler``, ``context_provenance``.

    ``include_trace: false`` is the one optional deviation: it drops the
    ``trace`` array (which carries full card payloads and can run to hundreds
    of kilobytes) for callers that only render the prose plus the sidecar.
    Every other key is always present.

``GET /api/health``
    Corpus stats + what this server can serve: card/node/edge counts, the
    corpus manifest hash, the head registry (each head's ``accepts`` says
    whether it takes a ``panel``), the story narrators, the WS6 lens roster
    with its cap, and the configured model.

Errors are ``{"error": {"code": …, "message": …, "request_id": …}}`` with a
4xx/5xx status.

**Correlation id.** Every request carries an ``X-PR-Request-Id``: the caller's
if it sent one (the Pages Function mints it with ``crypto.randomUUID()`` and
the Worker forwards it), otherwise one minted here. It is echoed on every
response header, embedded in every error body, and stamped on every log line —
so one id greps the whole path browser → Pages fn → Worker → container. See
``docs/SERVING_LOGS.md``.

**Logs** are one JSON object per line on stderr, which is where ``wrangler
tail`` and the container log stream pick them up. Two lines per request:
``request.start`` (before the head runs — this is the line that survives when
a long run is killed upstream) and ``request.end``.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

from . import config as trunk_config
from .api import HeadResult, TrunkError, ask
from .heads import HEADS, IMPLEMENTED_HEADS
from .panel import LENS_ALIASES, MIN_LENSES, panel_lens_catalogue
from .story import STORY_NARRATORS

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8787

#: Cap on request bodies — a question, not an upload.
MAX_BODY_BYTES = 256 * 1024

#: The correlation-id header, shared by all three hops. Lower-cased on the
#: wire by HTTP/2 and by the Workers runtime; ``email.message.Message`` lookups
#: (what ``self.headers`` is) are case-insensitive, so this spelling is only
#: what we *send*.
REQUEST_ID_HEADER = "X-PR-Request-Id"

#: An id arrives from outside, so it is treated as untrusted text: it lands in
#: log lines and in a response header, and neither wants a newline in it.
_ID_SAFE = re.compile(r"[^A-Za-z0-9._:-]")
_MAX_ID_LEN = 200

logger = logging.getLogger("prime_radiant.trunk.server")

#: Keys ``/api/ask`` accepts. Anything else is a client error rather than a
#: silently ignored typo (``pivot`` vs ``pivot_year`` should not fail quietly).
_ASK_KEYS = {
    "question",
    "head",
    "register",
    "pivot_year",
    "hearer",
    "panel",
    "include_trace",
}

AskFn = Callable[..., HeadResult]
HealthFn = Callable[[], dict[str, Any]]

#: Sentinel for "not computed yet" where ``None`` is a real answer.
_UNSET = object()


class RequestError(Exception):
    """A client error, carrying the status and code to report."""

    def __init__(self, message: str, *, status: int = 400, code: str = "bad_request"):
        super().__init__(message)
        self.status = status
        self.code = code


# --------------------------------------------------------------------------- #
# Observability — one JSON object per line, on stderr                          #
# --------------------------------------------------------------------------- #


def configure_logging(level: int = logging.INFO, stream: Any = None) -> None:
    """Send this module's log lines to stderr, one raw JSON object per line.

    Called by :func:`main` and by the container entrypoint
    (``containers/server/container/serve_trunk.py``). Importing the module
    never configures logging — a library that shouts on import is a library
    that cannot be embedded.
    """
    handler = logging.StreamHandler(stream or sys.stderr)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.handlers = [handler]
    logger.setLevel(level)
    logger.propagate = False


def clean_request_id(raw: str | None) -> str:
    """A caller's correlation id, sanitised — or a fresh one if it sent none."""
    if raw:
        cleaned = _ID_SAFE.sub("", raw.strip())[:_MAX_ID_LEN]
        if cleaned:
            return cleaned
    return f"pr-{uuid.uuid4().hex[:16]}"


def log_event(event: str, **fields: Any) -> None:
    """Emit one structured line. Never raises — logging must not break a reply."""
    record: dict[str, Any] = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "svc": "trunk",
        "event": event,
    }
    record.update({k: v for k, v in fields.items() if v is not None})
    try:
        line = json.dumps(record, ensure_ascii=False, default=str)
    except Exception:  # noqa: BLE001 — a log line is never worth a 500
        line = json.dumps({"ts": record["ts"], "svc": "trunk", "event": event})
    logger.info(line)


# --------------------------------------------------------------------------- #
# Request handling — pure, so it can be tested without a socket                #
# --------------------------------------------------------------------------- #


def parse_ask_request(payload: Any) -> dict[str, Any]:
    """Validate a ``/api/ask`` body into ``ask()`` keyword arguments."""
    if not isinstance(payload, Mapping):
        raise RequestError("request body must be a JSON object")

    unknown = set(payload) - _ASK_KEYS
    if unknown:
        raise RequestError(
            f"unknown field(s): {', '.join(sorted(unknown))}; "
            f"accepted: {', '.join(sorted(_ASK_KEYS))}"
        )

    question = payload.get("question")
    if not isinstance(question, str) or not question.strip():
        raise RequestError("'question' is required and must be a non-empty string")

    head = payload.get("head") or "query"
    if not isinstance(head, str):
        raise RequestError("'head' must be a string")
    if head not in HEADS:
        raise RequestError(
            f"unknown head {head!r}; registered: {sorted(HEADS)}", code="unknown_head"
        )

    register = payload.get("register")
    if register is not None and not isinstance(register, str):
        raise RequestError("'register' must be a string")

    hearer = payload.get("hearer")
    if hearer is not None and not isinstance(hearer, str):
        raise RequestError("'hearer' must be a string")

    # The year arrives from an HTML number input, so "" means "not set" and
    # "1650" must be accepted as readily as 1650.
    pivot_year = payload.get("pivot_year")
    if isinstance(pivot_year, str):
        pivot_year = pivot_year.strip() or None
        if pivot_year is not None:
            try:
                pivot_year = int(pivot_year)
            except ValueError:
                raise RequestError("'pivot_year' must be an integer") from None
    elif isinstance(pivot_year, bool) or (
        pivot_year is not None and not isinstance(pivot_year, int)
    ):
        raise RequestError("'pivot_year' must be an integer")

    # A panel arrives either as a list (JSON client) or as a comma-separated
    # string (an HTML form or a URL), and an empty one means "no panel" rather
    # than "a panel of nothing".
    panel = payload.get("panel")
    if isinstance(panel, str):
        panel = [name.strip() for name in panel.split(",") if name.strip()]
    elif isinstance(panel, (list, tuple)):
        if not all(isinstance(name, str) for name in panel):
            raise RequestError("'panel' must be a list of lens names")
        panel = [name.strip() for name in panel if name.strip()]
    elif panel is not None:
        raise RequestError(
            "'panel' must be a list of lens names or a comma-separated string"
        )

    include_trace = payload.get("include_trace", True)
    if not isinstance(include_trace, bool):
        raise RequestError("'include_trace' must be a boolean")

    return {
        "question": question.strip(),
        "head": head,
        "register": (register or None) or None,
        "pivot_year": pivot_year,
        "hearer": (hearer or None) or None,
        "panel": panel or None,
        "include_trace": include_trace,
    }


def run_ask(
    payload: Any, ask_fn: AskFn, *, request_id: str | None = None
) -> tuple[int, dict[str, Any]]:
    """One ``/api/ask`` round trip: validate, run the head, serialise."""
    args = parse_ask_request(payload)
    include_trace = args.pop("include_trace")
    try:
        result = ask_fn(**args)
    except NotImplementedError as exc:
        return 501, _error("head_not_built", str(exc), request_id)
    except (TrunkError, ValueError) as exc:
        return 400, _error("bad_request", str(exc), request_id)

    body = result.model_dump(mode="json")
    if not include_trace:
        body.pop("trace", None)
    return 200, body


def _error(code: str, message: str, request_id: str | None = None) -> dict[str, Any]:
    """The error envelope. ``request_id`` is what the reader is asked to quote."""
    err: dict[str, Any] = {"code": code, "message": message}
    if request_id:
        err["request_id"] = request_id
    return {"error": err}


# --------------------------------------------------------------------------- #
# The corpus-backed defaults                                                   #
# --------------------------------------------------------------------------- #


class Corpus:
    """A shared read-only DuckDB instance, handing out a cursor per request.

    One connection is opened for the process; each request gets its own cursor
    off it. DuckDB cursors are independent connections to the same instance, so
    concurrent requests do not serialise on a single connection or re-open the
    50 MB file per call.
    """

    def __init__(self, db_path: Path, root: Path) -> None:
        import duckdb

        if not db_path.is_file():
            raise TrunkError(
                f"corpus DuckDB not found at {db_path}. Build it with "
                "`uv run kedro run --pipeline=ingest_cards` (offline)."
            )
        self.db_path = db_path
        self.root = root
        self._conn = duckdb.connect(str(db_path), read_only=True)
        try:
            self._conn.execute("LOAD vss;")
        except Exception:  # noqa: BLE001 — only retrieve_similar needs it
            pass
        self._lock = threading.Lock()
        self._manifest: str | None | object = _UNSET

    def manifest_hash(self) -> str | None:
        """Corpus version stamp (invariant 3), computed once and cached.

        Prefers the baked ``corpus_digest.jsonl``; falls back to hashing
        digests built off the ``cards`` table — the same precedence
        :class:`~prime_radiant.trunk.context.DigestContextAssembler` applies,
        so ``/api/health`` reports the same stamp the answers carry.
        """
        if self._manifest is not _UNSET:
            return self._manifest  # type: ignore[return-value]
        self._manifest = None
        try:
            _, jsonl = trunk_config.digest_paths(self.root)
            if jsonl.is_file():
                head = jsonl.read_text(encoding="utf-8").splitlines()[:1]
                if head:
                    self._manifest = json.loads(head[0]).get("corpus_manifest_hash")
            if not self._manifest:
                from .context import _card_rows
                from .digest import build_corpus_digest, corpus_manifest_hash

                cur = self.cursor()
                try:
                    digests = build_corpus_digest(_card_rows(cur))
                finally:
                    cur.close()
                self._manifest = corpus_manifest_hash(digests) if digests else None
        except Exception:  # noqa: BLE001 — health must never fail on this
            self._manifest = None
        return self._manifest  # type: ignore[return-value]

    def cursor(self) -> Any:
        with self._lock:
            return self._conn.cursor()

    def close(self) -> None:
        self._conn.close()

    def stats(self) -> dict[str, int]:
        cur = self.cursor()
        try:
            counts = {}
            for table in ("cards", "nodes", "edges"):
                try:
                    counts[table] = cur.execute(
                        f"SELECT count(*) FROM {table}"  # noqa: S608 — fixed names
                    ).fetchone()[0]
                except Exception:  # noqa: BLE001 — a missing table is a 0, not a 500
                    counts[table] = 0
            return counts
        finally:
            cur.close()


def make_ask_fn(corpus: Corpus, *, adapter: Any | None = None, **ask_kwargs: Any) -> AskFn:
    """An ``ask()`` bound to one corpus, with a fresh cursor per request."""

    def _ask(**kwargs: Any) -> HeadResult:
        cur = corpus.cursor()
        try:
            return ask(
                conn=cur, adapter=adapter, root=corpus.root, **ask_kwargs, **kwargs
            )
        finally:
            cur.close()

    return _ask


def make_health_fn(corpus: Corpus) -> HealthFn:
    """Corpus stats + the capability surface the UI builds its controls from."""

    def _health() -> dict[str, Any]:
        stats = corpus.stats()
        reasoning = trunk_config.reasoning_config(corpus.root)
        return {
            "ok": True,
            "cards": stats["cards"],
            "nodes": stats["nodes"],
            "edges": stats["edges"],
            "corpus_manifest_hash": corpus.manifest_hash(),
            "ref_year": trunk_config.ref_year(corpus.root),
            "heads": {
                name: {
                    "summary": spec.summary,
                    "implemented": spec.implemented,
                    "accepts": list(spec.accepts),
                    "registers": list(spec.registers),
                }
                for name, spec in HEADS.items()
            },
            "implemented_heads": list(IMPLEMENTED_HEADS),
            "narrators": list(STORY_NARRATORS),
            # WS6: the lens roster and the budget cap, so a client builds its
            # panel selector from the registry rather than from a copy of it.
            # A head takes a panel when its `accepts` above lists "panel".
            "lenses": panel_lens_catalogue(),
            "panel": {
                "max_lenses": trunk_config.panel_config(corpus.root)["max_lenses"],
                "min_lenses": MIN_LENSES,
                "aliases": dict(LENS_ALIASES),
            },
            "provider": reasoning["provider"],
            "model": reasoning["model"],
        }

    return _health


# --------------------------------------------------------------------------- #
# The HTTP layer                                                               #
# --------------------------------------------------------------------------- #


def make_handler(
    *, ask_fn: AskFn, health_fn: HealthFn, cors_origin: str = "*"
) -> type[BaseHTTPRequestHandler]:
    """A handler class closed over the two functions it serves."""

    class TrunkHandler(BaseHTTPRequestHandler):
        server_version = "PrimeRadiantTrunk/1.0"
        protocol_version = "HTTP/1.1"

        #: Set at the top of every do_* method; read by _send_json and by the
        #: log lines. A default keeps a malformed request from AttributeError.
        request_id = "pr-unset"

        def log_request(self, *args: Any) -> None:  # noqa: D102
            # The structured request.end line below is the access log; the
            # stdlib's would only duplicate it in a shape nothing can grep.
            pass

        def log_message(self, fmt: str, *args: Any) -> None:
            # Reached by log_error() for protocol-level trouble (a malformed
            # request line, a client that hung up mid-body).
            log_event(
                "http.error",
                request_id=getattr(self, "request_id", None),
                peer=self.address_string(),
                detail=fmt % args,
            )

        # -- plumbing ------------------------------------------------------- #

        def _begin(self) -> tuple[str, str, float]:
            """Per-request preamble: id, path, clock. Every do_* starts here."""
            self.request_id = clean_request_id(self.headers.get(REQUEST_ID_HEADER))
            path = urlparse(self.path).path.rstrip("/") or "/"
            return self.request_id, path, time.monotonic()

        def _cors(self) -> None:
            self.send_header("Access-Control-Allow-Origin", cors_origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header(
                "Access-Control-Allow-Headers", f"Content-Type, {REQUEST_ID_HEADER}"
            )
            # Same-origin in production, cross-origin in local dev — without
            # this the page cannot read the id it is told to quote.
            self.send_header("Access-Control-Expose-Headers", REQUEST_ID_HEADER)
            self.send_header("Access-Control-Max-Age", "86400")

        def _send_json(self, status: int, body: Any) -> None:
            raw = json.dumps(body, ensure_ascii=False, default=str).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header(REQUEST_ID_HEADER, self.request_id)
            self._cors()
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> Any:
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise RequestError("invalid Content-Length") from None
            if length <= 0:
                raise RequestError("empty request body")
            if length > MAX_BODY_BYTES:
                raise RequestError(
                    f"request body too large ({length} > {MAX_BODY_BYTES} bytes)",
                    status=413,
                    code="payload_too_large",
                )
            try:
                return json.loads(self.rfile.read(length))
            except json.JSONDecodeError as exc:
                raise RequestError(f"invalid JSON: {exc}") from None

        # -- routes --------------------------------------------------------- #

        def do_OPTIONS(self) -> None:  # noqa: N802 — BaseHTTPRequestHandler naming
            self._begin()
            self.send_response(204)
            self.send_header(REQUEST_ID_HEADER, self.request_id)
            self._cors()
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self) -> None:  # noqa: N802
            rid, path, started = self._begin()
            if path == "/api/health":
                try:
                    body, status = health_fn(), 200
                except Exception as exc:  # noqa: BLE001
                    body, status = _error("health_failed", str(exc), rid), 500
                    log_event(
                        "request.end",
                        request_id=rid, method="GET", path=path, status=status,
                        duration_ms=_ms(started),
                        error_class=type(exc).__name__, error_message=str(exc),
                    )
                else:
                    log_event(
                        "request.end",
                        request_id=rid, method="GET", path=path, status=status,
                        duration_ms=_ms(started), cards=body.get("cards"),
                    )
                self._send_json(status, body)
                return
            log_event(
                "request.end",
                request_id=rid, method="GET", path=path, status=404,
                duration_ms=_ms(started),
            )
            self._send_json(
                404,
                _error(
                    "not_found",
                    "no such endpoint; this server serves POST /api/ask and "
                    "GET /api/health",
                    rid,
                ),
            )

        def do_POST(self) -> None:  # noqa: N802
            rid, path, started = self._begin()
            if path != "/api/ask":
                log_event(
                    "request.end",
                    request_id=rid, method="POST", path=path, status=404,
                    duration_ms=_ms(started),
                )
                self._send_json(404, _error("not_found", "no such endpoint", rid))
                return

            asked: dict[str, Any] = {}
            try:
                payload = self._read_json()
                # Logged before the head runs: a story run can outlast the
                # proxy in front of it, and when it is killed this is the only
                # line that says what was being asked.
                asked = _ask_log_fields(payload)
                log_event(
                    "request.start",
                    request_id=rid, method="POST", path=path, **asked,
                )
                status, body = run_ask(payload, ask_fn, request_id=rid)
            except RequestError as exc:
                log_event(
                    "request.end",
                    request_id=rid, method="POST", path=path, status=exc.status,
                    duration_ms=_ms(started), **asked,
                    error_class=type(exc).__name__, error_message=str(exc),
                )
                self._send_json(exc.status, _error(exc.code, str(exc), rid))
                return
            except Exception as exc:  # noqa: BLE001 — never leak a traceback
                log_event(
                    "request.end",
                    request_id=rid, method="POST", path=path, status=500,
                    duration_ms=_ms(started), **asked,
                    error_class=type(exc).__name__, error_message=str(exc),
                )
                self._send_json(
                    500, _error("ask_failed", f"{type(exc).__name__}: {exc}", rid)
                )
                return

            err = body.get("error") if isinstance(body, dict) else None
            log_event(
                "request.end",
                request_id=rid, method="POST", path=path, status=status,
                duration_ms=_ms(started), **asked,
                turns=body.get("turn_count") if isinstance(body, dict) else None,
                stop_reason=body.get("stop_reason") if isinstance(body, dict) else None,
                cited=(
                    len(body.get("cited_card_ids") or [])
                    if isinstance(body, dict) and status == 200
                    else None
                ),
                error_class=(err or {}).get("code") if err else None,
                error_message=(err or {}).get("message") if err else None,
            )
            self._send_json(status, body)

    return TrunkHandler


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _ask_log_fields(payload: Any) -> dict[str, Any]:
    """The few request fields worth a log line — never the question's text."""
    if not isinstance(payload, Mapping):
        return {}
    panel = payload.get("panel")
    if isinstance(panel, (list, tuple)):
        panel = ",".join(str(name) for name in panel) or None
    question = payload.get("question")
    return {
        "head": payload.get("head") or "query",
        "register": payload.get("register"),
        "pivot_year": payload.get("pivot_year"),
        "panel": panel,
        "question_chars": len(question) if isinstance(question, str) else None,
    }


def create_server(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    *,
    ask_fn: AskFn | None = None,
    health_fn: HealthFn | None = None,
    db_path: str | Path | None = None,
    root: str | Path | None = None,
    adapter: Any | None = None,
    cors_origin: str = "*",
) -> ThreadingHTTPServer:
    """Build (but do not start) the server.

    ``ask_fn`` / ``health_fn`` are the test seam: pass them and no corpus is
    opened at all. Otherwise a read-only :class:`Corpus` is opened from
    ``db_path`` and both functions are bound to it.
    """
    if ask_fn is None or health_fn is None:
        root_path = Path(root) if root else trunk_config.project_root()
        path = Path(db_path) if db_path else trunk_config.duckdb_path(root_path)
        corpus = Corpus(path, root_path)
        ask_fn = ask_fn or make_ask_fn(corpus, adapter=adapter)
        health_fn = health_fn or make_health_fn(corpus)

    handler = make_handler(ask_fn=ask_fn, health_fn=health_fn, cors_origin=cors_origin)
    return ThreadingHTTPServer((host, port), handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m prime_radiant.trunk.server",
        description="Serve the Prime Radiant trunk API (POST /api/ask).",
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"(default: {DEFAULT_HOST})")
    parser.add_argument(
        "--port", type=int, default=DEFAULT_PORT, help=f"(default: {DEFAULT_PORT})"
    )
    parser.add_argument("--db", default=None, help="corpus DuckDB (default: configured)")
    parser.add_argument("--root", default=None, help="project root (default: detected)")
    parser.add_argument(
        "--cors-origin", default="*", help="Access-Control-Allow-Origin (default: *)"
    )
    args = parser.parse_args(argv)

    configure_logging()

    try:
        httpd = create_server(
            args.host, args.port, db_path=args.db, root=args.root,
            cors_origin=args.cors_origin,
        )
    except TrunkError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    host, port = httpd.server_address[:2]
    print(
        f"[trunk] serving POST http://{host}:{port}/api/ask "
        f"and GET http://{host}:{port}/api/health",
        flush=True,
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[trunk] stopped", flush=True)
    finally:
        httpd.server_close()
    return 0


__all__ = [
    "Corpus",
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "REQUEST_ID_HEADER",
    "RequestError",
    "clean_request_id",
    "configure_logging",
    "create_server",
    "log_event",
    "main",
    "make_ask_fn",
    "make_handler",
    "make_health_fn",
    "parse_ask_request",
    "run_ask",
]


if __name__ == "__main__":
    raise SystemExit(main())
