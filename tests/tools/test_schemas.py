"""Schema sanity tests for prime_radiant.tools.schemas."""

from __future__ import annotations

import json

from prime_radiant.tools.schemas import (
    SCHEMAS_BY_NAME,
    TOOL_NAMES,
    TOOL_SCHEMAS,
)

VALID_JSON_TYPES = {"object", "array", "string", "integer", "number", "boolean", "null"}


def test_tool_names_unique_and_complete() -> None:
    assert len(TOOL_NAMES) == len(set(TOOL_NAMES)), "duplicate tool name"
    # docs/CARD_TO_KG.md §13: 7 cite + 7 query + 3 construction = 17 tools.
    assert len(TOOL_SCHEMAS) == 17


def test_every_schema_is_valid_json() -> None:
    for schema in TOOL_SCHEMAS:
        serialized = json.dumps(schema)
        roundtripped = json.loads(serialized)
        assert roundtripped == schema


def test_function_envelope_shape() -> None:
    for schema in TOOL_SCHEMAS:
        assert schema["type"] == "function"
        fn = schema["function"]
        assert isinstance(fn["name"], str) and fn["name"]
        assert isinstance(fn["description"], str) and fn["description"]
        params = fn["parameters"]
        assert params["type"] == "object"
        assert isinstance(params.get("properties"), dict)


def _walk_types(spec: dict) -> None:
    t = spec.get("type")
    if isinstance(t, str):
        assert t in VALID_JSON_TYPES, f"bad type: {t}"
    elif isinstance(t, list):
        for tt in t:
            assert tt in VALID_JSON_TYPES, f"bad type in union: {tt}"
    for child in (spec.get("properties") or {}).values():
        _walk_types(child)
    items = spec.get("items")
    if isinstance(items, dict):
        _walk_types(items)


def test_property_types_are_valid() -> None:
    for params in SCHEMAS_BY_NAME.values():
        _walk_types(params)


def test_three_families_routable_by_prefix() -> None:
    cite = [n for n in TOOL_NAMES if n.startswith("cite_")]
    query = [
        n
        for n in TOOL_NAMES
        if n.startswith(("query_", "causal_", "cards_", "retrieve_", "fetch_"))
    ]
    construction = [
        n for n in TOOL_NAMES if n.startswith(("propose_", "request_", "check_"))
    ]
    assert len(cite) == 7
    assert len(query) == 7
    assert len(construction) == 3
    assert set(cite) | set(query) | set(construction) == set(TOOL_NAMES)
