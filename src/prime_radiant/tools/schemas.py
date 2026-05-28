"""JSON Schemas for every Gemma 4 tool defined in ``docs/CARD_TO_KG.md`` §13.

Three families: citation (log a claim, return ack), query (retrieve KG
context), construction (propose / draft / poll new machines). Schemas are
plain dicts (Draft-7 compatible) so they can be forwarded to CF Workers AI
as the ``tools`` list and validated locally without an extra dependency.
"""

from __future__ import annotations

CHANNEL_ENUM = ["semantic", "state", "triple", "graph_now", "graph_causal"]
ERA_ENUM = ["MM", "DM", "LM"]
PHASE_ENUM = ["dawn", "day", "dusk"]


def _tool(name: str, description: str, parameters: dict) -> dict:
    """Build a CF Workers AI / OpenAI-style function-tool envelope."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": parameters,
        },
    }


# ---------------------------------------------------------------------------
# Citation tools (§13.1)
# ---------------------------------------------------------------------------

CITE_MACHINE = _tool(
    "cite_machine",
    "Log a claim referencing an existing Machine Card by id.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "id": {"type": "string", "description": "Card URI, e.g. machine:venice-1500-maritime-trade"},
            "year": {"type": ["integer", "null"]},
        },
        "required": ["id"],
    },
)

CITE_COUPLING = _tool(
    "cite_coupling",
    "Log a claim referencing a coupling between two Machine Cards.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "src": {"type": "string"},
            "dst": {"type": "string"},
            "kind": {"type": "string"},
            "year": {"type": ["integer", "null"]},
        },
        "required": ["src", "dst", "kind"],
    },
)

CITE_SIGNAL = _tool(
    "cite_signal",
    "Log a numeric signal observed on a card (state-variable assertion).",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "metric": {"type": "string"},
            "card_id": {"type": "string"},
            "value": {"type": "number"},
            "year": {"type": ["integer", "null"]},
        },
        "required": ["metric", "card_id", "value"],
    },
)

CITE_STRESS = _tool(
    "cite_stress",
    "Log a stress / landscape-pressure assertion on a card.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "kind": {"type": "string"},
            "card_id": {"type": "string"},
        },
        "required": ["kind", "card_id"],
    },
)

CITE_TRANSITION = _tool(
    "cite_transition",
    "Log a transition (succession or substitution) between two cards.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "src": {"type": "string"},
            "dst": {"type": "string"},
            "year": {"type": "integer"},
        },
        "required": ["src", "dst", "year"],
    },
)

CITE_TRACE = _tool(
    "cite_trace",
    "Log a phase trace for one card: ordered (phase, year) pairs.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "card_id": {"type": "string"},
            "phases": {
                "type": "array",
                "items": {
                    "type": "array",
                    "prefixItems": [
                        {"type": "string"},
                        {"type": "integer"},
                    ],
                    "minItems": 2,
                    "maxItems": 2,
                },
            },
        },
        "required": ["card_id", "phases"],
    },
)

CITE_DIFFUSION = _tool(
    "cite_diffusion",
    "Log a diffusion path: parallel arrays of card ids and years.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "path": {"type": "array", "items": {"type": "string"}, "minItems": 2},
            "years": {"type": "array", "items": {"type": "integer"}, "minItems": 2},
        },
        "required": ["path", "years"],
    },
)


# ---------------------------------------------------------------------------
# Query tools (§13.2)
# ---------------------------------------------------------------------------

QUERY_NEIGHBORS = _tool(
    "query_neighbors",
    "Return CardSummary neighbors of a card up to ``hops`` away, optionally filtered by edge kind.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "card_id": {"type": "string"},
            "hops": {"type": "integer", "minimum": 1, "maximum": 4, "default": 1},
            "kind": {"type": ["string", "null"]},
        },
        "required": ["card_id"],
    },
)

QUERY_BY_PROPERTY = _tool(
    "query_by_property",
    "Return cards holding ``predicate = value`` (e.g. predicate=':hasMotor', value=':motor-push').",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "predicate": {"type": "string"},
            "value": {"type": "string"},
        },
        "required": ["predicate", "value"],
    },
)

CAUSAL_PATH = _tool(
    "causal_path",
    "Return a temporally monotone causal path between two cards, or null if none.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "src_id": {"type": "string"},
            "dst_id": {"type": "string"},
            "max_hops": {"type": "integer", "minimum": 1, "maximum": 16, "default": 8},
        },
        "required": ["src_id", "dst_id"],
    },
)

CARDS_ACTIVE_AT = _tool(
    "cards_active_at",
    "Return cards active at ``year``, optionally filtered by place or era.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "year": {"type": "integer"},
            "place": {"type": ["string", "null"]},
            "era": {"type": ["string", "null"], "enum": [*ERA_ENUM, None]},
        },
        "required": ["year"],
    },
)

RETRIEVE_SIMILAR = _tool(
    "retrieve_similar",
    "Return ``k`` nearest cards to ``card_id`` in the selected embedding channel.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "card_id": {"type": "string"},
            "channel": {"type": "string", "enum": CHANNEL_ENUM},
            "k": {"type": "integer", "minimum": 1, "maximum": 50, "default": 5},
        },
        "required": ["card_id", "channel"],
    },
)

FETCH_SNAPSHOT = _tool(
    "fetch_snapshot",
    "Return the snapshot at-or-before ``year`` for ``card_id``.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "card_id": {"type": "string"},
            "year": {"type": "integer"},
        },
        "required": ["card_id", "year"],
    },
)

FETCH_CARD_PAYLOAD = _tool(
    "fetch_card_payload",
    "Return the full Machine Card payload (Pydantic JSON dump) for ``id``.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "id": {"type": "string"},
        },
        "required": ["id"],
    },
)


# ---------------------------------------------------------------------------
# Construction tools (§13.3)
# ---------------------------------------------------------------------------

PROPOSE_MACHINE_STUB = _tool(
    "propose_machine_stub",
    "Persist a minimum-required-fields stub to proposals/stubs/{draft_id}.yaml.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "stub": {
                "type": "object",
                "description": "Partial Machine Card matching the Phase 0 stub-validity gradient.",
            },
        },
        "required": ["stub"],
    },
)

REQUEST_CARD_DRAFT = _tool(
    "request_card_draft",
    "Spawn a drafter subagent to author a full Machine Card.",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "seed_concept": {"type": "string"},
            "parent_card_id": {"type": ["string", "null"]},
            "era": {"type": "string", "enum": ERA_ENUM},
            "phase": {"type": "string", "enum": PHASE_ENUM},
            "constraints": {"type": "object"},
        },
        "required": ["seed_concept", "era", "phase", "constraints"],
    },
)

CHECK_DRAFT_STATUS = _tool(
    "check_draft_status",
    "Poll the lifecycle of a draft by id (proposed | drafting | drafted | failed).",
    {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "draft_id": {"type": "string"},
        },
        "required": ["draft_id"],
    },
)


TOOL_SCHEMAS: list[dict] = [
    CITE_MACHINE,
    CITE_COUPLING,
    CITE_SIGNAL,
    CITE_STRESS,
    CITE_TRANSITION,
    CITE_TRACE,
    CITE_DIFFUSION,
    QUERY_NEIGHBORS,
    QUERY_BY_PROPERTY,
    CAUSAL_PATH,
    CARDS_ACTIVE_AT,
    RETRIEVE_SIMILAR,
    FETCH_SNAPSHOT,
    FETCH_CARD_PAYLOAD,
    PROPOSE_MACHINE_STUB,
    REQUEST_CARD_DRAFT,
    CHECK_DRAFT_STATUS,
]

TOOL_NAMES: list[str] = [s["function"]["name"] for s in TOOL_SCHEMAS]

SCHEMAS_BY_NAME: dict[str, dict] = {
    s["function"]["name"]: s["function"]["parameters"] for s in TOOL_SCHEMAS
}
