"""Tool-call parser + router for the Gemma 4 reasoning loop.

:func:`dispatch` is the callback handed to
:func:`prime_radiant.cf_workers.chat_with_tools`. It:

1.  Parses the ``{"name": ..., "arguments": ...}`` envelope.
2.  Validates ``arguments`` against the per-tool JSON Schema in
    :mod:`prime_radiant.tools.schemas`.
3.  Routes by name-prefix to citation / query / construction implementations.
4.  Formats the result as ``{"result": ...}`` or
    ``{"error": {"code": ..., "message": ...}}``.

The envelope is wrapped into ``<|tool_response|>`` upstream by
``chat_with_tools`` before being appended to the conversation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from . import citation, query
from .schemas import SCHEMAS_BY_NAME, TOOL_NAMES

try:  # owned by the Drafter subagent on a parallel branch; may not exist yet.
    from . import construction  # type: ignore[attr-defined]
except ImportError:  # pragma: no cover
    construction = None  # type: ignore[assignment]


@dataclass
class ToolContext:
    """Shared state every tool implementation needs.

    Attributes
    ----------
    duckdb_conn:
        Live DuckDB connection (already attached to the prime_radiant.duckdb
        file or an in-memory test instance).
    trace_id:
        UUID for the reasoning trace this loop belongs to; citations land
        in ``data/reasoning_traces/{trace_id}.jsonl``.
    ref_year:
        Reference year used by query tools that need a "now" (see §8 of
        docs/CARD_TO_KG.md). On a hindcast run the trunk sets this to the
        pivot year, so a tool's "now" is the year the run is standing in.
    redactor:
        Optional post-filter over query-tool responses, duck-typed as
        ``redact(tool_name, response) -> response``. ``None`` (the default) is
        the normal path and costs nothing. The trunk attaches
        :class:`prime_radiant.trunk.hindcast.HindcastRedactor` here when a run
        is a hindcast, which is how the pivot-year filter reaches the tools
        without ``prime_radiant.tools`` importing anything from the trunk.
    """

    duckdb_conn: Any
    trace_id: str
    ref_year: int = 2026
    redactor: Any = None


_CITE_PREFIX = "cite_"
_QUERY_PREFIXES = ("query_", "causal_", "cards_", "retrieve_", "fetch_")
_CONSTRUCTION_PREFIXES = ("propose_", "request_", "check_")


def _validate(name: str, args: dict) -> str | None:
    """Lightweight JSON Schema validation for tool arguments.

    Returns an error message string on failure, or None on success. Checks
    only what's reachable without an external jsonschema dep: required
    keys, top-level type per property, enum membership, and the
    ``additionalProperties: false`` constraint.
    """
    schema = SCHEMAS_BY_NAME.get(name)
    if schema is None:
        return f"unknown tool: {name}"
    if not isinstance(args, dict):
        return "arguments must be an object"
    required = schema.get("required") or []
    for key in required:
        if key not in args:
            return f"missing required argument: {key}"
    properties = schema.get("properties") or {}
    if schema.get("additionalProperties") is False:
        for key in args:
            if key not in properties:
                return f"unknown argument: {key}"
    for key, value in args.items():
        spec = properties.get(key)
        if not spec:
            continue
        err = _check_type(value, spec, key)
        if err:
            return err
    return None


def _check_type(value: Any, spec: dict, path: str) -> str | None:
    t = spec.get("type")
    allowed: list[str] = []
    if isinstance(t, str):
        allowed = [t]
    elif isinstance(t, list):
        allowed = list(t)
    if allowed:
        if value is None:
            if "null" not in allowed:
                return f"{path}: null not allowed"
        else:
            kind = _json_type(value)
            if kind not in allowed:
                return f"{path}: expected {allowed}, got {kind}"
    enum = spec.get("enum")
    if enum is not None and value not in enum:
        return f"{path}: {value!r} not in enum"
    if spec.get("type") == "array" and isinstance(value, list):
        item_spec = spec.get("items")
        if isinstance(item_spec, dict):
            for i, item in enumerate(value):
                err = _check_type(item, item_spec, f"{path}[{i}]")
                if err:
                    return err
    return None


def _json_type(value: Any) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    if value is None:
        return "null"
    return type(value).__name__


def _route(name: str):
    if name.startswith(_CITE_PREFIX):
        return getattr(citation, name, None)
    if name.startswith(_QUERY_PREFIXES):
        return getattr(query, name, None)
    if name.startswith(_CONSTRUCTION_PREFIXES):
        if construction is None:
            return None
        return getattr(construction, name, None)
    return None


def dispatch(tool_call: dict, context: ToolContext) -> dict:
    """Parse + validate + route a Gemma 4 tool call.

    ``tool_call`` is the post-parsing dict produced by
    :func:`prime_radiant.cf_workers._parse_tool_calls`:
    ``{"name": str, "arguments": dict}``.
    """
    name = tool_call.get("name")
    if not isinstance(name, str) or name not in TOOL_NAMES:
        return {
            "error": {
                "code": "unknown_tool",
                "message": f"tool {name!r} is not registered",
            }
        }

    args = tool_call.get("arguments")
    if args is None:
        args = {}
    if not isinstance(args, dict):
        return {
            "error": {
                "code": "bad_arguments",
                "message": "arguments must be an object",
            }
        }

    err = _validate(name, args)
    if err:
        return {"error": {"code": "schema_violation", "message": err}}

    impl = _route(name)
    if impl is None:
        return {
            "error": {
                "code": "not_implemented",
                "message": f"no implementation for {name}",
            }
        }

    try:
        result = impl(context=context, **args)
    except NotImplementedError as exc:
        return {"error": {"code": "not_implemented", "message": str(exc)}}
    except Exception as exc:  # noqa: BLE001 — surface anything to the model
        return {
            "error": {
                "code": "tool_runtime_error",
                "message": f"{type(exc).__name__}: {exc}",
            }
        }
    envelope = {"result": result}
    # A retrieval that reaches past the run's own horizon is filtered here, at
    # the one point every query passes through. ``cite_*`` is exempt: it logs a
    # claim about a card the model already named, and rewriting a citation
    # would falsify the trace rather than protect it.
    redactor = getattr(context, "redactor", None)
    if redactor is not None and not name.startswith(_CITE_PREFIX):
        envelope = redactor.redact(name, envelope)
    return envelope
